import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import post_queue  # noqa: E402


def make(queue: Path, name: str, post_after: str = "", size: int = 60_000) -> Path:
    folder = queue / name
    folder.mkdir(parents=True)
    (folder / "reel.mp4").write_bytes(b"0" * size)
    (folder / "caption.txt").write_text("caption", encoding="utf-8")
    (folder / "post.json").write_text(json.dumps({"title": name, "post_after": post_after}), encoding="utf-8")
    return folder


class PickTest(unittest.TestCase):
    def test_empty_queue_picks_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(post_queue.pick(queue=Path(tmp)))

    def test_first_due_by_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp)
            make(q, "002-b")
            make(q, "001-a", post_after="2030-01-01T11:00:00+05:30")
            make(q, "003-c", size=10)
            now = datetime(2026, 12, 18, tzinfo=timezone.utc)
            self.assertEqual(post_queue.pick(now=now, queue=q).name, "002-b")

    def test_naive_time_is_ist(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp)
            make(q, "001-a", post_after="2026-12-18T11:00:00")
            before = datetime(2026, 12, 18, 5, 29, tzinfo=timezone.utc)
            after = datetime(2026, 12, 18, 5, 30, tzinfo=timezone.utc)
            self.assertIsNone(post_queue.pick(now=before, queue=q))
            self.assertEqual(post_queue.pick(now=after, queue=q).name, "001-a")

    def test_slug(self):
        self.assertEqual(post_queue.slug_of(Path("007-sql-count")), "sql-count")


if __name__ == "__main__":
    unittest.main()
