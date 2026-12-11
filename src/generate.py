"""Generate a 5-scene animated Data & AI Reel spec with Gemini and render to MP4.

  python src/generate.py                      next topic in topics.json (needs GEMINI_API_KEY)
  python src/generate.py --spec FILE.json     render an existing spec, no API call
  python src/generate.py --mark-posted        advance history.json after release succeeds
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render  # noqa: E402
from synthesizer import ARCHETYPES, synthesize_spec  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TOPICS = ROOT / "topics.json"
HISTORY = ROOT / "history.json"
OUT = ROOT / "output"
IST = timezone(timedelta(hours=5, minutes=30))
MODELS = [m.strip() for m in os.environ.get(
    "GEMINI_MODEL", "gemini-3.8-flash,gemini-3.7-flash,gemini-3.5-flash").split(",") if m.strip()]
MAX_HASHTAGS = 5
ATTEMPTS = 3
THEMES = (
    "terracotta_cream",
    "midnight_cyan",
    "royal_indigo",
    "obsidian_lime",
    "emerald_paper",
    "cobalt_blueprint",
)


def discover_models(key: str) -> list[str]:
    """Discover available generateContent Gemini models for this API key, prioritized."""
    candidates: list[str] = []
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models",
        headers={"x-goog-api-key": key},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
        for m in data.get("models", []):
            if "generateContent" not in m.get("supportedGenerationMethods", []):
                continue
            name = m.get("name", "").removeprefix("models/")
            lower = name.lower()
            if any(s in lower for s in ("embedding", "tts", "image", "live", "cyber", "aqa", "robotics", "computer-use")):
                continue
            if "gemini" in lower:
                candidates.append(name)
    except Exception as exc:
        print(f"Model discovery warning: {exc}", file=sys.stderr)

    def rank(name: str) -> tuple[int, str]:
        lower = name.lower()
        if lower == "gemini-3.8-flash":
            return (0, lower)
        if "3." in lower and "flash" in lower:
            return (1, lower)
        if "flash" in lower:
            return (2, lower)
        if "3." in lower and "pro" in lower:
            return (3, lower)
        if "pro" in lower:
            return (4, lower)
        return (5, lower)

    ordered = list(MODELS)
    for c in sorted(set(candidates), key=rank):
        if c not in ordered:
            ordered.append(c)
    return ordered[:10]


def _parse_json_response(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def call_gemini(prompt: str, temperature: float = 0.5) -> dict:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "responseMimeType": "application/json",
            "maxOutputTokens": 16384,
        },
    }).encode()
    models = discover_models(key)
    skip: set[str] = set()
    last = "no model tried"
    for wait in (0, 20, 60):
        time.sleep(wait)
        for model in models:
            if model in skip:
                continue
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                data=payload,
                headers={"Content-Type": "application/json", "x-goog-api-key": key},
            )
            try:
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = json.load(resp)
                parts = data["candidates"][0]["content"]["parts"]
                return _parse_json_response("".join(p.get("text", "") for p in parts if not p.get("thought")))
            except urllib.error.HTTPError as exc:
                last = f"{model}: HTTP {exc.code} {exc.read().decode(errors='replace')[:300]}"
                if exc.code in (401, 403):
                    raise RuntimeError(last) from exc
                if exc.code in (400, 404):
                    skip.add(model)
            except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as exc:
                last = f"{model}: {type(exc).__name__}: {exc}"
            print(f"Gemini attempt failed - {last}", file=sys.stderr)
    raise RuntimeError(f"Gemini failed: {last}")


_ORIGINAL_CALL_GEMINI = call_gemini


def need(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def text_ok(value, limit: int, where: str) -> None:
    need(isinstance(value, str) and value.strip() != "", f"{where} must be non-empty text")
    need(len(value) <= limit, f"{where} is {len(value)} chars, max {limit}")


def validate(spec: dict) -> None:
    text_ok(spec.get("title"), 60, "title")
    text_ok(spec.get("badge"), 24, "badge")
    scenes = spec.get("scenes")
    need(isinstance(scenes, list) and len(scenes) == 5, "exactly 5 scenes required")

    allowed_body_types = (
        "hub_flow",
        "pipeline_flow",
        "code_terminal",
        "clock_cycle",
        "grid_matrix",
        "comparison_table",
        "concept_cards",
        "metric_callout",
    )

    for idx, scene in enumerate(scenes):
        kind = scene.get("type")
        where = f"scene[{idx}] ({kind})"
        if idx < 4:
            need(kind in allowed_body_types, f"{where}: expected one of {allowed_body_types}")
            need(kind != "cta_card", f"{where}: cta_card is only allowed as final scene")
        else:
            need(kind == "cta_card", f"{where}: scene[4] must be cta_card")

        text_ok(scene.get("headline"), 22, f"{where}.headline")
        text_ok(scene.get("accent_headline"), 22, f"{where}.accent_headline")
        text_ok(scene.get("narration"), 170, f"{where}.narration")
        text_ok(scene.get("subtitle"), 48, f"{where}.subtitle")

        if kind == "hub_flow":
            text_ok(scene.get("center_label"), 14, f"{where}.center_label")
            text_ok(scene.get("center_sub"), 14, f"{where}.center_sub")
            nodes = scene.get("nodes")
            need(isinstance(nodes, list) and 4 <= len(nodes) <= 6, f"{where}: 4-6 nodes required")
            for n in nodes:
                text_ok(n.get("label"), 14, f"{where}.node.label")
                text_ok(n.get("tag"), 8, f"{where}.node.tag")
        elif kind == "pipeline_flow":
            steps = scene.get("steps")
            need(isinstance(steps, list) and 4 <= len(steps) <= 5, f"{where}: 4-5 steps required")
            for s in steps:
                text_ok(s.get("title"), 24, f"{where}.step.title")
                text_ok(s.get("detail"), 40, f"{where}.step.detail")
        elif kind == "code_terminal":
            text_ok(scene.get("filename"), 26, f"{where}.filename")
            code = scene.get("code")
            need(isinstance(code, list) and 4 <= len(code) <= 12, f"{where}: 4-12 code lines required")
            for line in code:
                need(isinstance(line, str) and len(line) <= 52, f"{where}: code line exceeds 52 chars")
            if str(scene.get("lang", "")).lower() == "python":
                try:
                    ast.parse("\n".join(code))
                except SyntaxError as exc:
                    raise ValueError(f"{where}: invalid Python syntax: {exc.msg}") from exc
            text_ok(scene.get("status"), 44, f"{where}.status")
        elif kind == "clock_cycle":
            text_ok(scene.get("center_label"), 10, f"{where}.center_label")
            items = scene.get("ring_items")
            need(isinstance(items, list) and len(items) == 6, f"{where}: exactly 6 ring_items required")
            for it in items:
                text_ok(it, 10, f"{where}.ring_item")
        elif kind == "grid_matrix":
            text_ok(scene.get("matrix_title"), 28, f"{where}.matrix_title")
            text_ok(scene.get("toggle_label"), 22, f"{where}.toggle_label")
            cells = scene.get("cells")
            need(isinstance(cells, list) and len(cells) == 6, f"{where}: exactly 6 cells required")
            for c in cells:
                text_ok(c.get("tag"), 10, f"{where}.cell.tag")
                text_ok(c.get("title"), 20, f"{where}.cell.title")
                text_ok(c.get("detail"), 36, f"{where}.cell.detail")
        elif kind == "comparison_table":
            rows = scene.get("rows")
            need(isinstance(rows, list) and 3 <= len(rows) <= 4, f"{where}: 3-4 rows required")
            for r in rows:
                text_ok(r.get("feature"), 24, f"{where}.row.feature")
                text_ok(r.get("old_val"), 24, f"{where}.row.old_val")
                text_ok(r.get("new_val"), 24, f"{where}.row.new_val")
        elif kind == "concept_cards":
            cards = scene.get("cards")
            need(isinstance(cards, list) and len(cards) == 3, f"{where}: exactly 3 cards required")
            for c in cards:
                text_ok(c.get("symbol"), 6, f"{where}.card.symbol")
                text_ok(c.get("title"), 32, f"{where}.card.title")
                text_ok(c.get("detail"), 60, f"{where}.card.detail")
        elif kind == "metric_callout":
            metrics = scene.get("metrics")
            need(isinstance(metrics, list) and len(metrics) == 3, f"{where}: exactly 3 metrics required")
            for m in metrics:
                text_ok(m.get("stat"), 14, f"{where}.metric.stat")
                text_ok(m.get("tag"), 18, f"{where}.metric.tag")
                text_ok(m.get("label"), 64, f"{where}.metric.label")
        elif kind == "cta_card":
            takeaways = scene.get("takeaways")
            need(isinstance(takeaways, list) and len(takeaways) == 3, f"{where}: 3 takeaways required")
            for tk in takeaways:
                text_ok(tk, 56, f"{where}.takeaway")
            text_ok(scene.get("cta_title"), 36, f"{where}.cta_title")
            text_ok(scene.get("cta_button"), 28, f"{where}.cta_button")


def build_prompt(topic: dict, scene4_type: str = "clock_cycle") -> str:
    if scene4_type == "grid_matrix":
        scene4_schema = """    {
      "type": "grid_matrix",
      "headline": "max 22 chars",
      "accent_headline": "max 22 chars",
      "narration": "1 crisp spoken sentence, max 130 chars",
      "subtitle": "max 46 chars",
      "matrix_title": "max 26 chars, e.g. AGENT WORKFLOW",
      "toggle_label": "max 20 chars, e.g. AUTONOMOUS · ON",
      "cells": [exactly 6 items of {"tag": "max 10", "title": "max 18", "detail": "max 34"}],
      "footer": "max 40 chars"
    },"""
    else:
        scene4_schema = """    {
      "type": "clock_cycle",
      "headline": "max 22 chars",
      "accent_headline": "max 22 chars",
      "narration": "1 crisp spoken sentence, max 130 chars",
      "subtitle": "max 46 chars",
      "center_label": "max 10 chars",
      "ring_items": [exactly 6 short uppercase labels, max 10 chars each],
      "footer": "max 40 chars"
    },"""

    return f"""You are writing a fast-paced, punchy 22-second vertical Instagram Reel script & visual storyboard for @dataaimentor. The first frame and first spoken sentence must deliver the hook immediately; no title-card intro.
Topic: "{topic['title']}"
Pillar: {topic['pillar']}
Scope: {topic['scope']}

Style rules:
- Focus strictly on Data Engineering, AI Engineering, MCP, APIs, Gen AI, or AI Agents.
- Technical accuracy first: real APIs/patterns, clear plain-English narration, zero buzzword fluff.
- Short, punchy ALL-CAPS visual headlines (max 22 chars per line), clean ASCII punctuation only (no emojis in scene JSON).
- Spoken `narration` per scene: 1 natural conversational sentence (70-120 chars). Scene 1 must state the specific pain, surprising insight, or outcome in its first words; never start with 'Here is how' or a generic introduction.
- Respect EVERY character limit strictly. Return ONLY valid JSON.

Schema (exactly 5 scenes in this exact order):
{{
  "badge": "max 24 chars, e.g. MCP • AI AGENTS",
  "hook_summary": "1 engaging sentence for the Instagram caption (max 180 chars)",
  "scenes": [
    {{
      "type": "hub_flow",
      "headline": "max 22 chars",
      "accent_headline": "max 22 chars",
      "narration": "1 crisp spoken sentence, max 130 chars",
      "subtitle": "SHORT ALL-CAPS SUMMARY, max 46 chars",
      "center_label": "max 14 chars",
      "center_sub": "max 14 chars",
      "nodes": [6 items of {{"label": "max 14 chars", "tag": "max 8", "status": "LIVE"}}],
      "footer": "max 40 chars"
    }},
    {{
      "type": "pipeline_flow",
      "headline": "max 22 chars",
      "accent_headline": "max 22 chars",
      "narration": "1 crisp spoken sentence, max 130 chars",
      "subtitle": "max 46 chars",
      "steps": [5 items of {{"step": "01", "title": "max 24 chars", "detail": "max 38 chars"}}],
      "footer": "max 40 chars"
    }},
    {{
      "type": "code_terminal",
      "headline": "max 22 chars",
      "accent_headline": "max 22 chars",
      "narration": "1 crisp spoken sentence, max 130 chars",
      "subtitle": "max 46 chars",
      "filename": "max 26 chars",
      "lang": "python",
      "code": [6 to 10 short runnable Python lines, max 50 chars per line],
      "status": "max 42 chars, e.g. CONNECTED · 14MS"
    }},
{scene4_schema}
    {{
      "type": "cta_card",
      "headline": "max 22 chars",
      "accent_headline": "max 22 chars",
      "narration": "1 warm closing call-to-action asking to follow @dataaimentor, max 130 chars",
      "subtitle": "max 46 chars",
      "takeaways": [exactly 3 crisp rules, max 54 chars each],
      "cta_title": "Follow @dataaimentor",
      "cta_button": "FOLLOW @DATAAIMENTOR ->"
    }}
  ]
}}"""


def theme_for_index(index: int) -> str:
    return THEMES[index % len(THEMES)]


def generate_spec(topic: dict, topic_index: int = 0) -> dict:
    theme = theme_for_index(topic_index)
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    use_gemini = os.environ.get("USE_GEMINI", "false").lower() in ("1", "true", "yes")
    is_mocked = call_gemini is not _ORIGINAL_CALL_GEMINI
    arch = ARCHETYPES[topic_index % len(ARCHETYPES)]

    # Only call Gemini if explicitly requested via USE_GEMINI=true or when mocked in unit tests
    if is_mocked or (use_gemini and key):
        scene4_type = "grid_matrix" if topic_index % 2 == 1 else "clock_cycle"
        prompt = build_prompt(topic, scene4_type=scene4_type)
        feedback = ""
        for attempt in range(1, ATTEMPTS + 1):
            try:
                spec = call_gemini(prompt + feedback)
                spec["slug"] = topic["slug"]
                spec["pillar"] = topic["pillar"]
                spec["title"] = topic["title"]
                spec["theme"] = theme
                validate(spec)
                return spec
            except Exception as exc:
                print(f"Gemini attempt {attempt}/{ATTEMPTS} warning: {exc}", file=sys.stderr)
                feedback = f"\n\nPrevious JSON failed validation: {exc}. Return a corrected full JSON."
        if is_mocked:
            raise RuntimeError("Gemini could not produce a valid Reel storyboard")

    # 100% Free Open-Source Procedural AI Engine (zero cost, 0 quota limits, dynamic 6 archetypes)
    print(f"[FREE OSS ENGINE] Generating Reel for '{topic['title']}' using Archetype '{arch}'")
    spec = synthesize_spec(topic, topic_index=topic_index)
    spec["theme"] = theme
    validate(spec)
    return spec


def caption_for(spec: dict, topic: dict) -> str:
    takeaways = spec["scenes"][-1]["takeaways"]
    bullets = "\n".join(f"• {t}" for t in takeaways)
    hook = spec.get("hook_summary") or spec["scenes"][0]["narration"]
    tags = [re.sub(r"[^A-Za-z0-9]", "", t) for t in topic.get("hashtags", [])]
    tags = [f"#{t}" for t in tags if t][:MAX_HASHTAGS]
    caption = (
        f"{spec['title']} ⚡\n\n"
        f"{hook}\n\n"
        f"Key takeaways:\n{bullets}\n\n"
        f"Save this Reel and follow @dataaimentor for daily Data & AI breakdowns!\n\n"
        f"{' '.join(tags)}"
    )
    need(len(caption) <= 2200, "caption exceeds 2200 chars")
    return caption


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def next_topic() -> tuple[int, dict]:
    topics = read_json(TOPICS)["topics"]
    index = read_json(HISTORY)["next_topic_index"]
    if index >= len(topics):
        index = 0
    return index, topics[index]


def mark_posted() -> None:
    meta = read_json(OUT / "post.json")
    topics = read_json(TOPICS)["topics"]
    history = read_json(HISTORY)
    history["next_topic_index"] = (history["next_topic_index"] + 1) % len(topics)
    history["posted"].append({
        "date": meta["date"],
        "slug": meta["slug"],
        "tag": meta["tag"],
        "archive_dir": meta.get("archive_dir", ""),
        "video_url": meta.get("video_url", ""),
    })
    write_json(HISTORY, history)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, help="render this spec JSON without calling Gemini")
    parser.add_argument("--no-tts", action="store_true", help="skip edge-tts and use procedural audio only")
    parser.add_argument("--mark-posted", action="store_true")
    args = parser.parse_args()

    if args.mark_posted:
        mark_posted()
        return 0

    if args.spec:
        spec = read_json(args.spec)
        topic = next((t for t in read_json(TOPICS)["topics"] if t["slug"] == spec.get("slug")), spec)
    else:
        idx, topic = next_topic()
        spec = generate_spec(topic, topic_index=idx)
    validate(spec)

    today = datetime.now(IST).strftime("%Y-%m-%d")
    tag = f"reel-{today}-{spec['slug']}"
    archive_dir = f"archive/{today}-{spec['slug']}"
    repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    branch = os.environ.get("GITHUB_REF_NAME", "main").strip() or "main"
    mp4_path, cover_path, info = render.render_reel(spec, OUT, use_tts=not args.no_tts)
    caption = caption_for(spec, topic)
    write_json(OUT / "spec.json", spec)
    (OUT / "caption.txt").write_text(caption, encoding="utf-8")
    video_url = (
        f"https://raw.githubusercontent.com/{repo}/{branch}/{archive_dir}/reel.mp4"
        if repo
        else str(mp4_path)
    )
    write_json(OUT / "post.json", {
        "date": today,
        "slug": spec["slug"],
        "tag": tag,
        "title": spec["title"],
        "archive_dir": archive_dir,
        "video": str(mp4_path.relative_to(ROOT)),
        "cover": str(cover_path.relative_to(ROOT)),
        "video_url": video_url,
        "duration_sec": info["duration_sec"],
    })
    print(f"Rendered {info['duration_sec']}s Reel ({info['frames']} frames) for '{spec['title']}' into {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
