"""Fully local Kokoro ONNX voiceover and smooth procedural ambient audio mixer."""

from __future__ import annotations

import math
import os
import urllib.request
from functools import lru_cache
import re
import struct
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg

VOICE = os.environ.get("REEL_VOICE", "af_heart")
KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro"))
KOKORO_BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
KOKORO_FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")
SAMPLE_RATE = 44100


def ffmpeg_exe() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def probe_duration(audio_path: Path) -> float:
    """Measure audio duration in seconds using ffmpeg stderr output."""
    proc = subprocess.run(
        [ffmpeg_exe(), "-i", str(audio_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def _normalize_tts_text(text: str) -> str:
    """Ensure handle names and acronyms are pronounced clearly by TTS."""
    return re.sub(r"@?dataaimentor", "Data A.I. Mentor", text, flags=re.IGNORECASE)


def _ensure_kokoro_models() -> Path:
    KOKORO_DIR.mkdir(parents=True, exist_ok=True)
    for name in KOKORO_FILES:
        path = KOKORO_DIR / name
        if not path.exists() or path.stat().st_size < 1_000_000:
            tmp = path.with_suffix(path.suffix + ".part")
            urllib.request.urlretrieve(KOKORO_BASE + name, tmp)
            tmp.replace(path)
    return KOKORO_DIR


@lru_cache(maxsize=1)
def _kokoro_engine():
    from kokoro_onnx import Kokoro
    folder = _ensure_kokoro_models()
    return Kokoro(str(folder / KOKORO_FILES[0]), str(folder / KOKORO_FILES[1]))


def _synthesize_local_tts(text: str, out_wav: Path) -> None:
    import numpy as np
    import soundfile as sf
    spoken_text = _normalize_tts_text(text)
    samples, sample_rate = _kokoro_engine().create(spoken_text, voice=VOICE, speed=1.02, lang="en-us")
    samples = np.asarray(samples, dtype=np.float32)
    if samples.size < sample_rate * 0.5 or float(np.abs(samples).max()) < 0.01:
        raise RuntimeError(f"Kokoro produced empty or silent audio for voice {VOICE}")
    sf.write(out_wav, samples, sample_rate)


def generate_ambient_bed(duration_sec: float, out_wav: Path) -> Path:
    """Generate a soft, warm ambient chord pad without harsh harmonics."""
    total_samples = max(1, int(duration_sec * SAMPLE_RATE))
    chords = [
        (146.83, 220.00, 261.63, 329.63),
        (130.81, 196.00, 246.94, 293.66),
        (110.00, 164.81, 220.00, 261.63),
        (116.54, 174.61, 220.00, 293.66),
    ]
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    frames = bytearray()
    fade_samples = int(0.8 * SAMPLE_RATE)

    for i in range(total_samples):
        t = i / SAMPLE_RATE
        chord_idx = int(t // 6.0) % len(chords)
        freqs = chords[chord_idx]
        chord_pos = t % 6.0
        chord_env = min(1.0, chord_pos / 0.35, (6.0 - chord_pos) / 0.35)
        lfo = 0.80 + 0.20 * math.sin(2 * math.pi * 0.22 * t)
        pad = sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs)
        env = 1.0
        if i < fade_samples:
            env = i / fade_samples
        elif i > total_samples - fade_samples:
            env = max(0.0, (total_samples - i) / fade_samples)
        sample = max(-1.0, min(1.0, pad * lfo * chord_env * 0.16 * env))
        frames.extend(struct.pack("<h", int(sample * 32767)))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(bytes(frames))
    return out_wav


def build_audio_track(
    scenes: list[dict],
    work_dir: Path,
    use_tts: bool = True,
    intro_sec: float = 0.0,
) -> tuple[Path, list[dict]]:
    """Create smooth per-scene voiceovers + gentle background bed.

    Returns (master_audio_path, scene_timings).
    """
    work_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg = ffmpeg_exe()
    clip_paths: list[Path] = []
    timings: list[dict] = []
    cursor = max(0.0, float(intro_sec))
    pad_between = 0.22

    if cursor > 0.0:
        intro_wav = work_dir / "voice_intro.wav"
        subprocess.run(
            [
                ffmpeg, "-y", "-f", "lavfi",
                "-i", f"anullsrc=r={SAMPLE_RATE}:cl=mono",
                "-t", f"{cursor:.3f}",
                str(intro_wav),
            ],
            check=True,
            capture_output=True,
        )
        clip_paths.append(intro_wav)

    for idx, scene in enumerate(scenes):
        narration = str(scene.get("narration", "")).strip()
        tts_wav = work_dir / f"voice_{idx}_raw.wav"
        padded_wav = work_dir / f"voice_{idx}.wav"

        dur = 0.0
        if use_tts and narration:
            try:
                _synthesize_local_tts(narration, tts_wav)
                raw_dur = probe_duration(tts_wav)
                if raw_dur > 0.3:
                    dur = max(3.0, raw_dur + pad_between)
                    subprocess.run(
                        [
                            ffmpeg, "-y", "-i", str(tts_wav),
                            "-af",
                            f"aresample={SAMPLE_RATE},afade=t=in:st=0:d=0.04,apad=whole_dur={dur:.3f}",
                            "-ac", "1", "-ar", str(SAMPLE_RATE),
                            str(padded_wav),
                        ],
                        check=True,
                        capture_output=True,
                    )
                    clip_paths.append(padded_wav)
            except Exception as exc:
                raise RuntimeError(f"Local Kokoro TTS failed for scene {idx}: {exc}") from exc

        if dur <= 0.0:
            words = max(8, len(narration.split()))
            dur = max(3.4, min(5.5, words * 0.32 + 0.6))
            subprocess.run(
                [
                    ffmpeg, "-y", "-f", "lavfi",
                    "-i", f"anullsrc=r={SAMPLE_RATE}:cl=mono",
                    "-t", f"{dur:.3f}",
                    str(padded_wav),
                ],
                check=True,
                capture_output=True,
            )
            clip_paths.append(padded_wav)

        timings.append({"index": idx, "start": cursor, "duration": dur, "end": cursor + dur})
        cursor += dur

    total_duration = max(1.0, cursor + 0.3)
    concat_list = work_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in clip_paths),
        encoding="utf-8",
    )
    voice_master = work_dir / "voice_master.wav"
    subprocess.run(
        [
            ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-af", f"apad=whole_dur={total_duration:.3f}",
            "-ac", "1", "-ar", str(SAMPLE_RATE),
            str(voice_master),
        ],
        check=True,
        capture_output=True,
    )

    bed_wav = generate_ambient_bed(total_duration, work_dir / "ambient_bed.wav")
    master_wav = work_dir / "master_audio.wav"
    subprocess.run(
        [
            ffmpeg, "-y",
            "-i", str(voice_master),
            "-i", str(bed_wav),
            "-filter_complex",
            "[0:a]highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=180,volume=1.15[v];"
            "[1:a]lowpass=f=480,volume=0.18[b];"
            "[v][b]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]",
            "-map", "[aout]",
            "-ac", "2", "-ar", str(SAMPLE_RATE),
            str(master_wav),
        ],
        check=True,
        capture_output=True,
    )
    return master_wav, timings
