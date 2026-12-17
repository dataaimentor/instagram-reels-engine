import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.punch import render as P  # noqa: E402


def spec():
    return {
        "slug": "t",
        "beats": [
            {"type": "cover", "lines": ["THIS QUERY", "RETURNS {NOTHING}"], "say": "This query returns nothing."},
            {"type": "code", "title": "THE QUERY", "lines": ["SELECT 1", "FROM t"], "marks": [0], "result": "0 rows", "say": "Look."},
            {"type": "stamp", "text": "ONE NULL", "say": "One null."},
            {"type": "list", "title": "WHO", "items": [{"text": "a"}, {"text": "b", "ok": False}], "say": "Two."},
            {"type": "cta", "lines": ["{SEND THIS}", "TO A FRIEND"], "say": "Send this."},
        ],
    }


class PunchSpecTests(unittest.TestCase):
    def test_valid_spec_passes(self):
        P.validate(spec())

    def test_cover_must_come_first_and_have_a_highlight(self):
        s = spec()
        s["beats"][0]["lines"] = ["NO", "HIGHLIGHT"]
        with self.assertRaises(ValueError):
            P.validate(s)
        s = spec()
        s["beats"].insert(0, s["beats"].pop(1))
        with self.assertRaises(ValueError):
            P.validate(s)

    def test_cta_must_be_last(self):
        s = spec()
        s["beats"].append({"type": "big", "lines": ["X"], "say": "x"})
        with self.assertRaises(ValueError):
            P.validate(s)

    def test_long_lines_are_rejected(self):
        s = spec()
        s["beats"][4]["lines"] = ["THIS LINE IS FAR TOO LONG TO FIT"]
        with self.assertRaises(ValueError):
            P.validate(s)

    def test_word_times_cover_the_speech_in_order(self):
        wt = P.word_times("Use NOT EXISTS, not NOT IN.", (1.0, 3.0))
        self.assertAlmostEqual(wt[0][1], 1.0)
        self.assertAlmostEqual(wt[-1][2], 3.0)
        self.assertTrue(all(a[2] <= b[1] + 1e-9 for a, b in zip(wt, wt[1:])))

    def test_caption_chunks_break_at_punctuation(self):
        wt = P.word_times("Zero rows. And it is not a bug.", (0, 2))
        ch = P.chunks(wt)
        self.assertEqual([w[0] for w in ch[0]], ["Zero", "rows."])
        self.assertTrue(all(len(c) <= 3 for c in ch))

    def test_beats_stay_clear_of_the_captions(self):
        for b in spec()["beats"][1:]:
            beat = P.Beat(b)
            bottom = max(t + im.height for im, _, t, _ in beat.sprites)
            self.assertLessEqual(bottom, 1112, b["type"])


if __name__ == "__main__":
    unittest.main()
