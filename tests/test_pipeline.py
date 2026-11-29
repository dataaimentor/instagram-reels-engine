"""Offline tests for the Data & AI Reels pipeline."""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import audio  # noqa: E402
import generate  # noqa: E402

SAMPLE = json.loads((ROOT / "sample" / "mcp-explained.json").read_text(encoding="utf-8"))
TOPICS = json.loads((ROOT / "topics.json").read_text(encoding="utf-8"))["topics"]


class ReelsPipelineTest(unittest.TestCase):
    def test_sample_spec_validates_and_builds_caption(self):
        generate.validate(SAMPLE)
        caption = generate.caption_for(SAMPLE, TOPICS[0])
        self.assertLessEqual(len(caption), 2200)
        self.assertLessEqual(caption.count("#"), 5)

    def test_topics_unique_and_data_ai_focused(self):
        slugs = [t["slug"] for t in TOPICS]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertGreaterEqual(len(TOPICS), 15)

    def test_rejects_broken_python_in_code_terminal(self):
        bad = copy.deepcopy(SAMPLE)
        bad["scenes"][2]["code"] = ["def broken(:"]
        with self.assertRaises(ValueError):
            generate.validate(bad)

    def test_rejects_invalid_scene_order(self):
        bad = copy.deepcopy(SAMPLE)
        bad["scenes"][0]["type"] = "cta_card"
        with self.assertRaises(ValueError):
            generate.validate(bad)

    def test_generation_with_retry_mocked(self):
        calls = {"n": 0}

        def fake_gemini(prompt, temperature=0.5):
            calls["n"] += 1
            if calls["n"] == 1:
                return {"scenes": []}
            return copy.deepcopy(SAMPLE)

        with mock.patch.object(generate, "call_gemini", fake_gemini):
            spec = generate.generate_spec(TOPICS[0])
        generate.validate(spec)
        self.assertEqual(calls["n"], 2)

    def test_procedural_audio_builds_master_wav(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav, timings = audio.build_audio_track(SAMPLE["scenes"], Path(tmp), use_tts=False, intro_sec=1.6)
            self.assertTrue(wav.exists())
            self.assertGreater(wav.stat().st_size, 50_000)
            self.assertEqual(len(timings), 5)
            self.assertAlmostEqual(timings[0]["start"], 1.6, places=2)

    def test_mark_posted_wraps_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "history.json").write_text('{"next_topic_index": 0, "posted": []}')
            (tmp / "post.json").write_text('{"date": "2026-11-29", "slug": "s", "tag": "t"}')
            with mock.patch.object(generate, "HISTORY", tmp / "history.json"), mock.patch.object(generate, "OUT", tmp):
                generate.mark_posted()
                _, nxt = generate.next_topic()
                self.assertEqual(nxt["slug"], TOPICS[1]["slug"])

    def test_theme_rotation_and_grid_matrix_validation(self):
        themes = [generate.theme_for_index(i) for i in range(len(generate.THEMES))]
        self.assertEqual(len(set(themes)), len(generate.THEMES))
        spec = copy.deepcopy(SAMPLE)
        spec["theme"] = "midnight_cyan"
        spec["scenes"][3] = {
            "type": "grid_matrix",
            "headline": "AUTONOMOUS",
            "accent_headline": "AGENT FLOW.",
            "narration": "Each node runs safely in sequence.",
            "subtitle": "AUTOMATED MULTI-STAGE WORKFLOW",
            "matrix_title": "AGENT PIPELINE",
            "toggle_label": "AUTONOMOUS · ON",
            "cells": [
                {"tag": "01", "title": "PLAN", "detail": "Break task into steps"},
                {"tag": "02", "title": "SEARCH", "detail": "Query vector store"},
                {"tag": "03", "title": "TOOL", "detail": "Call MCP endpoint"},
                {"tag": "04", "title": "CHECK", "detail": "Validate JSON schema"},
                {"tag": "05", "title": "SAVE", "detail": "Write to lakehouse"},
                {"tag": "06", "title": "SHIP", "detail": "Send alert summary"},
            ],
            "footer": "ZERO MANUAL INTERVENTION",
        }
        generate.validate(spec)


if __name__ == "__main__":
    unittest.main()
