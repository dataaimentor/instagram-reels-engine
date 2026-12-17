"""Punch reels: fast, caption-led 9:16 reels whose first frame is the cover.

A spec is a short list of beats. Each beat has its own spoken line (Kokoro
voice) and one visual. Beats cut hard every 2 to 4 seconds with a punch-in,
words pop in as they are spoken, and frame 0 is a finished cover (giant hook,
highlighted word, the presenter and the logo), saved as cover.jpg too.

    python -m src.punch.render --spec drafts/<slug>/punch.json --out output/

Pure Python (Pillow + numpy + ffmpeg), so it renders the same locally and in
GitHub Actions. It never posts anything.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "assets" / "fonts"
W, H, FPS = 1080, 1920, 30

BG = (13, 24, 28)
GRID = (26, 40, 46)
WHITE = (245, 246, 248)
MUTED = (150, 168, 176)
CORAL = (242, 107, 91)
YELLOW = (255, 214, 64)
GREEN = (61, 220, 151)
RED = (255, 77, 77)
CARD = (22, 38, 44)
INK = (12, 14, 16)

SAFE_X = 60  # side margin
CAPTION_Y = 1245  # centre line of the spoken-word captions
LOGO_BOX = (W - 60 - 150, 120, W - 60, 270)


# ---------------------------------------------------------------- fonts
@lru_cache(maxsize=64)
def head(size: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / "Archivo.ttf"), size)
    f.set_variation_by_axes([850, 100])
    return f


@lru_cache(maxsize=64)
def body(size: int, weight: int = 600) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / "Outfit.ttf"), size)
    f.set_variation_by_axes([weight])
    return f


@lru_cache(maxsize=16)
def mono(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / "JetBrainsMono-Regular.ttf"), size)


def tw(font, text: str) -> int:
    l, _, r, _ = font.getbbox(text)
    return r - l


# ---------------------------------------------------------------- sprites
def parse_marked(line: str) -> list[tuple[str, bool]]:
    """'BATCH IS {CHEAPER}?' -> [('BATCH IS ', False), ('CHEAPER', True), ('?', False)]."""
    parts, out = re.split(r"(\{[^}]*\})", line), []
    for p in parts:
        if not p:
            continue
        out.append((p[1:-1], True) if p.startswith("{") else (p, False))
    return out


def headline(lines: list[str], max_size: int = 150, max_w: int = W - 2 * SAFE_X, hl=CORAL,
             hl_ink=INK, color=WHITE, align="center") -> Image.Image:
    """Giant stacked headline. Text in {braces} sits on a coloured block."""
    size = max_size
    while size > 50:
        f = head(size)
        if all(tw(f, "".join(t for t, _ in parse_marked(ln))) + (40 if "{" in ln else 0) <= max_w for ln in lines):
            break
        size -= 4
    f = head(size)
    asc, desc = f.getmetrics()
    lh = int(size * 0.98)
    pad_x, pad_y = int(size * 0.12), int(size * 0.06)
    img = Image.new("RGBA", (max_w, lh * len(lines) + pad_y * 2 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        segs = parse_marked(ln)
        total = sum(tw(f, t) for t, _ in segs) + sum(2 * pad_x for t, h in segs if h)
        x = (max_w - total) // 2 if align == "center" else 0
        y = pad_y + i * lh
        for t, is_hl in segs:
            wdt = tw(f, t)
            if is_hl:
                d.rounded_rectangle((x, y + int(size * 0.08), x + wdt + 2 * pad_x, y + int(size * 0.98)),
                                    radius=int(size * 0.12), fill=hl)
                d.text((x + pad_x, y), t, font=f, fill=hl_ink)
                x += wdt + 2 * pad_x
            else:
                d.text((x, y), t, font=f, fill=color)
                x += wdt
    return img


def pill(text: str, size: int = 40, fill=CARD, ink=WHITE, pad=(30, 14), outline=None, weight=600) -> Image.Image:
    f = body(size, weight)
    w, h = tw(f, text) + 2 * pad[0], size + 2 * pad[1] + 6
    img = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w, h), radius=h // 2, fill=fill, outline=outline, width=3 if outline else 0)
    d.text((pad[0], pad[1] - 2), text, font=f, fill=ink)
    return img


def sticker(text: str, size: int = 54, angle: float = -3) -> Image.Image:
    f = body(size, 800)
    w, h = tw(f, text) + 64, size + 44
    img = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 16, w + 10, h + 16), radius=18, fill=(250, 250, 250))
    d.rounded_rectangle((0, 0, w, h), radius=18, fill=CORAL)
    d.text((32, 14), text, font=f, fill=INK)
    return img.rotate(angle, resample=Image.BICUBIC, expand=True)


def para(text: str, size: int = 50, color=MUTED, max_w: int = W - 2 * SAFE_X, weight=500, align="center") -> Image.Image:
    f = body(size, weight)
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if tw(f, trial) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    lh = int(size * 1.3)
    img = Image.new("RGBA", (max_w, lh * len(lines) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        x = (max_w - tw(f, ln)) // 2 if align == "center" else 0
        d.text((x, i * lh), ln, font=f, fill=color)
    return img


def mark_icon(ok: bool, size: int = 70) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = GREEN if ok else RED
    d.ellipse((0, 0, size - 1, size - 1), fill=col)
    s, k = size, max(6, size // 9)
    if ok:
        d.line([(s * .27, s * .52), (s * .44, s * .68), (s * .74, s * .34)], fill=INK, width=k, joint="curve")
    else:
        d.line([(s * .32, s * .32), (s * .68, s * .68)], fill=INK, width=k)
        d.line([(s * .68, s * .32), (s * .32, s * .68)], fill=INK, width=k)
    return img


def card(w: int, h: int, fill=CARD, outline=None, radius=36) -> Image.Image:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=fill,
                                          outline=outline, width=4 if outline else 0)
    return img


def code_box(lines: list[str], marks: list[int], title: str | None = None) -> Image.Image:
    size = 48
    while size > 26 and max(tw(mono(size), ln) for ln in lines) > W - 2 * SAFE_X - 80:
        size -= 2
    f, lh = mono(size), int(size * 1.55)
    w, h = W - 2 * SAFE_X, lh * len(lines) + 120
    img = card(w, h, fill=(10, 16, 20), outline=(40, 60, 66))
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(255, 95, 87), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((36 + i * 38, 30, 60 + i * 38, 54), fill=c)
    if title:
        d.text((170, 26), title, font=body(30, 500), fill=MUTED)
    kw = r"\b(?:SELECT|FROM|WHERE|NOT|IN|NULL|LEFT|JOIN|ON|AND|OR|IS|GROUP|BY|COUNT|INNER|AS|EXISTS|import|def|return|for|if)\b"
    for i, ln in enumerate(lines):
        y = 84 + i * lh
        if i in marks:
            d.rounded_rectangle((18, y - 8, w - 18, y + lh - 14), radius=12, fill=(70, 56, 20))
            d.rectangle((18, y - 8, 26, y + lh - 14), fill=YELLOW)
        x = 44
        for tok in re.split(r"(" + kw + r"|'[^']*'|\d+)", ln):
            if not tok:
                continue
            if re.fullmatch(kw, tok):
                col = (255, 123, 114)
            elif tok.startswith("'"):
                col = (165, 214, 255)
            elif tok.isdigit():
                col = (121, 192, 255)
            else:
                col = (225, 230, 235)
            d.text((x, y), tok, font=f, fill=col)
            x += tw(f, tok) if tok.strip() else int(f.getlength(tok))
    return img


# ---------------------------------------------------------------- beats
class Beat:
    """A beat = sprites [(image, cx, top, delay)] + flags."""

    def __init__(self, spec: dict):
        self.spec = spec
        self.type = spec["type"]
        self.sprites: list[tuple[Image.Image, int, int, float]] = []
        self.avatar = spec.get("avatar", "small")
        self.shake = False
        self.captions = self.type not in ("cover",)
        getattr(self, "build_" + self.type)(spec)
        if self.type != "cover":
            self.fit(300, 1110)

    def fit(self, top: int, bottom: int) -> None:
        """Scale the stack down if it is too tall, then centre it between top and bottom,
        so it never runs into the captions."""
        lo = min(t for _, _, t, _ in self.sprites)
        hi = max(t + im.height for im, _, t, _ in self.sprites)
        k = min(1.0, (bottom - top) / max(1, hi - lo))
        out = []
        for im, cx, t, dl in self.sprites:
            if k < 1:
                im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
                cx = int(W / 2 + (cx - W / 2) * k)
                t = int(lo + (t - lo) * k)
            out.append((im, cx, t, dl))
        hi = lo + (hi - lo) * k
        shift = int(top + ((bottom - top) - (hi - lo)) / 2 - lo)
        self.sprites = [(im, cx, t + shift, dl) for im, cx, t, dl in out]

    def add(self, img, cx, top, delay=0.0):
        self.sprites.append((img, cx, top, delay))
        return top + img.height

    def build_cover(self, s):
        y = 360
        if s.get("kicker"):
            y = self.add(pill(s["kicker"], 38, fill=(28, 48, 54)), W // 2, y) + 40
        y = self.add(headline(s["lines"], max_size=s.get("size", 168)), W // 2, y) + 30
        if s.get("sticker"):
            self.add(sticker(s["sticker"]), W // 2, y)
        self.avatar = "big"

    def build_big(self, s):
        y = s.get("top", 400)
        if s.get("kicker"):
            y = self.add(pill(s["kicker"], 38, fill=CORAL, ink=INK, weight=700), W // 2, y) + 46
        y = self.add(headline(s["lines"], max_size=s.get("size", 150), hl=s.get("hl", "yellow") == "coral" and CORAL or YELLOW),
                     W // 2, y, 0.06) + 40
        if s.get("sub"):
            self.add(para(s["sub"], 54, color=WHITE, weight=500), W // 2, y, 0.22)

    def build_vs(self, s):
        y = 340
        if s.get("title"):
            y = self.add(headline([s["title"]], max_size=120), W // 2, y) + 60
        cw, ch = 455, 520
        for i, side in enumerate((s["left"], s["right"])):
            ok = i == 1
            c = card(cw, ch, fill=CARD, outline=GREEN if ok else (90, 60, 60))
            d = ImageDraw.Draw(c)
            lab = side["label"]
            f = body(44, 600)
            d.text(((cw - tw(f, lab)) // 2, 56), lab, font=f, fill=MUTED)
            val = side["value"]
            vs = 170
            while tw(head(vs), val) > cw - 50:
                vs -= 4
            d.text(((cw - tw(head(vs), val)) // 2, 170 + (170 - vs) // 2), val, font=head(vs), fill=GREEN if ok else WHITE)
            if side.get("note"):
                nf = body(38, 500)
                d.text(((cw - tw(nf, side["note"])) // 2, 410), side["note"], font=nf, fill=MUTED)
            cx = SAFE_X + cw // 2 if i == 0 else W - SAFE_X - cw // 2
            self.add(c, cx, y, 0.05 + 0.35 * i)
            self.add(mark_icon(ok, 84), cx + cw // 2 - 30, y - 30, 0.25 + 0.35 * i)
        arrow = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
        ImageDraw.Draw(arrow).polygon([(10, 25), (60, 25), (60, 5), (88, 45), (60, 85), (60, 65), (10, 65)], fill=YELLOW)
        self.add(arrow, W // 2, y + ch // 2 - 45, 0.3)
        if s.get("sub"):
            self.add(para(s["sub"], 50, color=WHITE, weight=600), W // 2, y + ch + 50, 0.6)

    def build_code(self, s):
        y = 330
        if s.get("title"):
            y = self.add(headline([s["title"]], max_size=110), W // 2, y) + 50
        y = self.add(code_box(s["lines"], s.get("marks", []), s.get("file")), W // 2, y, 0.05) + 44
        if s.get("result"):
            ok = s.get("result_ok", False)
            self.add(pill(s["result"], 50, fill=GREEN if ok else RED, ink=INK, weight=800, pad=(36, 18)), W // 2, y, 0.45)

    def build_list(self, s):
        y = 340
        if s.get("title"):
            y = self.add(headline([s["title"]], max_size=124), W // 2, y) + 60
        for i, it in enumerate(s["items"]):
            ok = it.get("ok", True)
            c = card(W - 2 * SAFE_X, 180, fill=CARD, outline=(46, 70, 76))
            d = ImageDraw.Draw(c)
            c.alpha_composite(mark_icon(ok, 92), (36, 44))
            f = body(56, 650)
            t = it["text"]
            while tw(f, t) > W - 2 * SAFE_X - 190:
                f = body(f.size - 2, 650)
            d.text((156, 90 - f.size // 2 - 6), t, font=f, fill=WHITE)
            y = self.add(c, W // 2, y, 0.1 + 0.3 * i) + 30

    def build_stamp(self, s):
        lines = s["text"].split("\n")
        f = head(s.get("size", 200))
        while max(tw(f, t) for t in lines) > W - 240:
            f = head(f.size - 6)
        col = {"red": RED, "green": GREEN, "yellow": YELLOW}.get(s.get("color", "red"), RED)
        lh = int(f.size * 1.02)
        w, h = max(tw(f, t) for t in lines) + 110, lh * len(lines) + 90
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((6, 6, w - 6, h - 6), radius=30, outline=col, width=14)
        for i, t in enumerate(lines):
            d.text(((w - tw(f, t)) // 2, 30 + i * lh), t, font=f, fill=col)
        img = img.rotate(s.get("angle", -7), resample=Image.BICUBIC, expand=True)
        y = 420
        if s.get("kicker"):
            y = self.add(headline([s["kicker"]], max_size=100), W // 2, y) + 70
        y = self.add(img, W // 2, y, 0.05) + 60
        if s.get("sub"):
            self.add(para(s["sub"], 54, color=WHITE, weight=600), W // 2, y, 0.3)
        self.shake = True

    def build_cta(self, s):
        y = 330
        y = self.add(headline(s["lines"], max_size=s.get("size", 160), hl=YELLOW), W // 2, y) + 50
        if s.get("follow"):
            self.add(pill(s["follow"], 44, fill=CORAL, ink=INK, weight=800, pad=(40, 20)), W // 2, y, 0.35)
        self.avatar = "big"


# ---------------------------------------------------------------- audio
def ffmpeg_exe() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


SR = 24000


def tts_lines(lines: list[str], voice: str, speed: float, work: Path) -> list[np.ndarray]:
    import os
    from kokoro_onnx import Kokoro
    kdir = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro")).expanduser()
    if not (kdir / "kokoro-v1.0.onnx").exists():
        from src import audio as A  # downloads the model files the same way the main engine does
        A.KOKORO_DIR = kdir
        A._ensure_kokoro_models()
    k = Kokoro(str(kdir / "kokoro-v1.0.onnx"), str(kdir / "voices-v1.0.bin"))
    out = []
    for ln in lines:
        spoken = re.sub(r"@?dataaimentor", "Data A.I. Mentor", ln, flags=re.I)
        s, sr = k.create(spoken, voice=voice, speed=speed, lang="en-us")
        s = np.asarray(s, np.float32)
        if sr != SR:
            raise RuntimeError(f"unexpected sample rate {sr}")
        # trim leading/trailing silence so the cuts stay tight
        nz = np.where(np.abs(s) > 0.01)[0]
        if len(nz) < SR * 0.3:
            raise RuntimeError("Kokoro produced silent audio")
        s = s[max(0, nz[0] - int(0.02 * SR)): nz[-1] + int(0.06 * SR)]
        out.append(s)
    return out


def music_bed(total: float, bpm: float = 104, seed: int = 0) -> np.ndarray:
    """Quiet procedural beat: kick, off-beat hats and a low pad, so cuts have a pulse."""
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    beat = 60 / bpm
    kick_len = int(0.18 * SR)
    kt = np.arange(kick_len) / SR
    kick = (np.sin(2 * np.pi * (50 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 16)).astype(np.float32)
    hat_len = int(0.05 * SR)
    hat = (rng.standard_normal(hat_len) * np.exp(-np.arange(hat_len) / SR * 90)).astype(np.float32)
    hat = np.diff(hat, prepend=0) * 0.5
    b = 0
    while b * beat < total:
        i = int(b * beat * SR)
        if b % 4 in (0, 2) or b % 8 == 7:
            seg = kick[: max(0, min(kick_len, n - i))]
            out[i:i + len(seg)] += seg * 0.9
        j = int((b + 0.5) * beat * SR)
        seg = hat[: max(0, min(hat_len, n - j))]
        out[j:j + len(seg)] += seg * 0.35
        b += 1
    roots = [55.0, 55.0, 43.65, 49.0]
    pad = np.zeros(n, np.float32)
    bar = beat * 4
    for k, r in enumerate(roots * int(total / bar / 4 + 2)):
        a, z = int(k * bar * SR), int((k + 1) * bar * SR)
        if a >= n:
            break
        z = min(z, n)
        tt = t[a:z] - t[a]
        env = np.minimum(1, tt / 0.3) * np.minimum(1, (bar - tt) / 0.3)
        pad[a:z] = env * (np.sin(2 * np.pi * r * tt) + 0.4 * np.sin(2 * np.pi * r * 2 * tt) + 0.25 * np.sin(2 * np.pi * r * 3 * tt))
    out += pad * 0.12
    fade = np.minimum(1, np.minimum(t / 0.4, (total - t) / 0.8)).astype(np.float32)
    return out * fade


def whoosh(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(0.28 * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    # crude rising band-pass: difference of two moving averages that shrink
    out = np.zeros(n, np.float32)
    for k, w in enumerate(np.linspace(18, 3, 8).astype(int)):
        a, z = k * n // 8, (k + 1) * n // 8
        seg = noise[a:z]
        out[a:z] = seg - np.convolve(seg, np.ones(w) / w, mode="same")
    return out * env * 0.5


def pop(seed: int) -> np.ndarray:
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (220 + 600 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 28)).astype(np.float32) * 0.8


# ---------------------------------------------------------------- timeline
def build_timeline(beats_spec: list[dict], voice: str, speed: float, work: Path, silent: bool = False):
    lines = [b["say"] for b in beats_spec]
    if silent:
        clips = [np.zeros(int(SR * max(1.2, len(l.split()) / 3.1)), np.float32) for l in lines]
    else:
        clips = tts_lines(lines, voice, speed, work)
    lead, gap, tail = 0.05, 0.14, 0.9
    voice_track, timings, cur = [np.zeros(int(lead * SR), np.float32)], [], lead
    for i, (c, b) in enumerate(zip(clips, beats_spec)):
        d = len(c) / SR
        hold = float(b.get("hold", 0))
        start = 0.0 if i == 0 else cur
        cur_end = cur + d + gap + hold
        timings.append({"start": round(start, 3), "speech": [round(cur, 3), round(cur + d, 3)], "end": round(cur_end, 3)})
        voice_track += [c, np.zeros(int((gap + hold) * SR), np.float32)]
        cur = cur_end
    voice_track.append(np.zeros(int(tail * SR), np.float32))
    v = np.concatenate(voice_track)
    total = len(v) / SR
    timings[-1]["end"] = round(total, 3)
    return v, timings, total


def word_times(text: str, speech: tuple[float, float]) -> list[tuple[str, float, float]]:
    words = text.split()
    weights = [len(re.sub(r"[^\w]", "", w)) + 2 + (3 if re.search(r"[.,!?;:]$", w) else 0) for w in words]
    tot = sum(weights)
    a, d = speech[0], speech[1] - speech[0]
    out, c = [], 0
    for w, k in zip(words, weights):
        s = a + d * c / tot
        c += k
        out.append((w, s, a + d * c / tot))
    return out


def chunks(words: list[tuple[str, float, float]], max_words: int = 3, max_chars: int = 16):
    out, cur = [], []
    for w in words:
        cur.append(w)
        text = " ".join(x[0] for x in cur)
        if len(cur) >= max_words or len(text) >= max_chars or re.search(r"[.,!?;:]$", w[0]):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- drawing per frame
def ease_out_back(x: float) -> float:
    c1, c3 = 1.70158, 2.70158
    x = min(1.0, max(0.0, x))
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_out(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def make_background() -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    step = 90
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=GRID, width=2)
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=GRID, width=2)
    vign = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vign).ellipse((-400, -300, W + 400, H + 300), fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new("RGB", (W, H), (6, 10, 12))
    return Image.composite(img, dark, vign)


def make_glow(color, r=520) -> Image.Image:
    g = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((r // 2, r // 2, r * 3 // 2, r * 3 // 2), fill=color + (70,))
    return g.filter(ImageFilter.GaussianBlur(r // 4))


def logo_badge(path: Path, size=150) -> Image.Image:
    lg = Image.open(path).convert("RGBA").resize((size - 10, size - 10), Image.LANCZOS)
    m = Image.new("L", lg.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, lg.width - 1, lg.height - 1), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size - 1, size - 1), fill=(250, 250, 250))
    out.paste(lg, (5, 5), m)
    return out


def caption_sprite(words: list[str], active: int) -> Image.Image:
    words = [w.upper() for w in words]
    f = head(92)
    text_w = sum(int(f.getlength(w)) for w in words) + 28 * (len(words) - 1)
    while text_w > W - 140:
        f = head(f.size - 4)
        text_w = sum(int(f.getlength(w)) for w in words) + 28 * (len(words) - 1)
    img = Image.new("RGBA", (text_w + 60, f.size + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 30
    for i, w in enumerate(words):
        col = YELLOW if i == active else WHITE
        d.text((x, 14), w, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))
        x += int(f.getlength(w)) + 28
    return img


def scaled(img: Image.Image, k: float) -> Image.Image:
    if abs(k - 1) < 1e-3:
        return img
    return img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.BICUBIC)


def render(spec: dict, out_dir: Path, silent: bool = False, preview_every: float = 0) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    work = out_dir / "_work"
    work.mkdir(exist_ok=True)
    beats_spec = spec["beats"]
    validate(spec)
    v, timings, total = build_timeline(beats_spec, spec.get("voice", "am_michael"), float(spec.get("speed", 1.1)), work, silent)
    beats = [Beat(b) for b in beats_spec]

    bg = make_background()
    glow_a, glow_b = make_glow(CORAL), make_glow((40, 140, 160))
    logo = logo_badge(ROOT / "assets" / "logo.png")
    mascot = Image.open(ROOT / "assets" / "mascot" / "presenter.png").convert("RGBA")
    m_big = scaled(mascot, 1.25)
    m_small = scaled(mascot, 0.72)

    # voice envelope for the presenter's bob
    hop = SR // FPS
    rms = np.array([float(np.sqrt(np.mean(v[i:i + hop] ** 2))) for i in range(0, len(v), hop)] + [0.0])
    env = np.clip(rms / (np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1), 0, 1)

    caps = []
    for b, tm in zip(beats_spec, timings):
        wt = word_times(b["say"], tm["speech"])
        caps.append(chunks(wt))

    frames = int(math.ceil(total * FPS))
    ff = ffmpeg_exe()
    video_only, final = work / "video.mp4", out_dir / "reel.mp4"
    enc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                            "-pix_fmt", "yuv420p", "-profile:v", "high", str(video_only)], stdin=subprocess.PIPE)
    rng = random.Random(spec.get("slug", "x"))
    shake = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(frames)]
    previews = []
    bi = 0
    for fi in range(frames):
        t = fi / FPS
        while bi < len(timings) - 1 and t >= timings[bi + 1]["start"]:
            bi += 1
        beat, tm = beats[bi], timings[bi]
        lt = t - tm["start"]
        frame = bg.copy().convert("RGBA")
        # drifting glows
        gx = int(W * 0.75 + 140 * math.sin(t * 0.6))
        gy = int(H * 0.30 + 160 * math.cos(t * 0.45))
        frame.alpha_composite(glow_a, (gx - glow_a.width // 2, gy - glow_a.height // 2))
        frame.alpha_composite(glow_b, (int(W * 0.2 + 120 * math.cos(t * 0.5)) - glow_b.width // 2,
                                       int(H * 0.72 + 120 * math.sin(t * 0.4)) - glow_b.height // 2))

        # beat layer: sprites pop in, the whole layer punches in on the cut
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        first_frame_cover = bi == 0
        for img, cx, top, delay in beat.sprites:
            if first_frame_cover:
                k, alpha = 1.0, 1.0
            else:
                p = (lt - delay) / 0.22
                if p <= 0:
                    continue
                k, alpha = 0.55 + 0.45 * ease_out_back(p), min(1.0, p * 2)
            s = scaled(img, k)
            if alpha < 1:
                s = s.copy() if s is img else s
                a = s.getchannel("A").point(lambda x, al=alpha: int(x * al))
                s.putalpha(a)
            layer.alpha_composite(s, (int(cx - s.width / 2), int(top + img.height / 2 - s.height / 2)))
        if bi == 0:
            zoom = 1.0 + 0.035 * ease_out(t / max(0.1, tm["end"]))
        else:
            zoom = 1.0 + 0.10 * (1 - ease_out(lt / 0.2)) + 0.02 * (lt / max(0.1, tm["end"] - tm["start"]))
        if abs(zoom - 1) > 1e-3:
            z = scaled(layer, zoom)
            layer = z.crop(((z.width - W) // 2, (z.height - H) // 2, (z.width - W) // 2 + W, (z.height - H) // 2 + H))
        frame.alpha_composite(layer)

        # presenter
        e = float(env[min(fi, len(env) - 1)])
        bob = int(-10 * e + 4 * math.sin(t * 2.2))
        if beat.avatar == "big":
            frame.alpha_composite(m_big, (-30, H - m_big.height - 150 + bob))
        elif beat.avatar == "small":
            frame.alpha_composite(m_small, (-10, H - m_small.height - 190 + bob))

        # spoken-word captions
        if beat.captions:
            for ch in caps[bi]:
                if ch[0][1] - 0.04 <= t < ch[-1][2] + 0.05:
                    active = max(i for i, w in enumerate(ch) if w[1] - 0.04 <= t) if any(w[1] - 0.04 <= t for w in ch) else 0
                    cs = caption_sprite([w[0] for w in ch], active)
                    pk = 1.0 + 0.18 * (1 - ease_out((t - ch[0][1]) / 0.12))
                    cs = scaled(cs, pk)
                    frame.alpha_composite(cs, (W // 2 - cs.width // 2, CAPTION_Y - cs.height // 2))
                    break

        frame.alpha_composite(logo, (LOGO_BOX[0], LOGO_BOX[1]))
        # progress bar
        ImageDraw.Draw(frame).rectangle((0, 0, int(W * t / total), 10), fill=CORAL)

        if beat.shake and lt < 0.35:
            amp = 18 * (1 - lt / 0.35)
            dx, dy = shake[fi]
            frame = frame.transform(frame.size, Image.AFFINE, (1, 0, dx * amp, 0, 1, dy * amp), resample=Image.BILINEAR)
        rgb = frame.convert("RGB")
        if fi == 0:
            rgb.save(out_dir / "cover.jpg", quality=92)
        if preview_every and (fi % int(preview_every * FPS) == 0):
            p = out_dir / f"frame_{t:05.2f}.jpg"
            rgb.save(p, quality=80)
            previews.append(str(p))
        enc.stdin.write(rgb.tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("ffmpeg video encode failed")

    # mix: voice + quiet beat + whoosh on each cut + pop on stamps
    n = len(v)
    mix = v * 1.0 + music_bed(total, seed=len(spec.get("slug", "")))[:n] * 0.12
    for i, tm in enumerate(timings[1:], start=1):
        a = int(max(0, tm["start"] - 0.12) * SR)
        w = whoosh(i)[: max(0, n - a)]
        mix[a:a + len(w)] += w * 0.5
        if beats_spec[i]["type"] in ("stamp", "vs"):
            p = pop(i)
            b0 = int((tm["start"] + 0.05) * SR)
            p = p[: max(0, n - b0)]
            mix[b0:b0 + len(p)] += p * 0.5
    import soundfile as sf
    raw = work / "mix.wav"
    sf.write(raw, np.clip(mix, -1, 1), SR)
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(video_only), "-i", str(raw),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", str(final)], check=True)
    meta = {"duration": round(total, 2), "frames": frames, "timings": timings, "previews": previews}
    (out_dir / "render.json").write_text(json.dumps(meta, indent=2))
    return meta


# ---------------------------------------------------------------- spec checks
LIMITS = {"say": 160, "line": 22}


def validate(spec: dict) -> None:
    beats = spec.get("beats") or []
    if not 4 <= len(beats) <= 10:
        raise ValueError("a punch reel needs 4 to 10 beats")
    if beats[0]["type"] != "cover":
        raise ValueError("beat 1 must be the cover (it is also the thumbnail)")
    if beats[-1]["type"] != "cta":
        raise ValueError("the last beat must be the cta")
    for i, b in enumerate(beats):
        if b["type"] not in ("cover", "big", "vs", "code", "list", "stamp", "cta"):
            raise ValueError(f"beat {i}: unknown type {b['type']}")
        if not b.get("say") or len(b["say"]) > LIMITS["say"]:
            raise ValueError(f"beat {i}: 'say' must be 1 to {LIMITS['say']} characters")
        limit = 30 if b["type"] == "code" else LIMITS["line"]
        for ln in b.get("lines", []):
            if len(re.sub(r"[{}]", "", ln)) > limit:
                raise ValueError(f"beat {i}: line '{ln}' is longer than {limit} characters")
    cover = beats[0]
    if not 2 <= len(cover.get("lines", [])) <= 4 or not any("{" in ln for ln in cover["lines"]):
        raise ValueError("the cover needs 2 to 4 lines with one {highlighted} word")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", default="output")
    ap.add_argument("--silent", action="store_true", help="skip the voice (layout checks only)")
    ap.add_argument("--previews", type=float, default=0, help="save a still every N seconds")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    out = Path(a.out)
    meta = render(spec, out, silent=a.silent, preview_every=a.previews)
    if spec.get("caption"):
        (out / "caption.txt").write_text(spec["caption"].strip() + "\n")
    if spec.get("title"):
        (out / "post.json").write_text(json.dumps({"title": spec["title"]}, indent=2) + "\n")
    print(json.dumps({"duration": meta["duration"], "frames": meta["frames"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
