"""Post the next reel waiting in queue/.

Each reel is a folder queue/<order>-<slug>/ holding:
  reel.mp4     the video (9:16)
  caption.txt  the Instagram caption (becomes the GitHub Release notes)
  post.json    {"title": "...", "post_after": "2026-12-18T11:00:00+05:30"}  (post_after optional)
  cover.jpg    optional

The next due folder (sorted by name, post_after in the past or missing) becomes a
GitHub Release with reel.mp4 attached. The existing Zapier zap (GitHub -> New Release
-> Instagram Publish Reel) posts it, caption from the release notes. The folder then
moves to archive/queue/<date>-<slug>/.

  python src/post_queue.py --pick         print the next due folder (or nothing)
  python src/post_queue.py --release DIR  create the release and archive DIR
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "queue"
ARCHIVE = ROOT / "archive" / "queue"
IST = timezone(timedelta(hours=5, minutes=30))
REQUIRED = ("reel.mp4", "caption.txt", "post.json")


def _post_after(folder: Path) -> datetime | None:
    meta = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    raw = (meta.get("post_after") or "").strip()
    if not raw:
        return None
    when = datetime.fromisoformat(raw)
    return when if when.tzinfo else when.replace(tzinfo=IST)


def problems(folder: Path) -> list[str]:
    out = [f"missing {name}" for name in REQUIRED if not (folder / name).is_file()]
    if not out:
        meta = json.loads((folder / "post.json").read_text(encoding="utf-8"))
        if not str(meta.get("title", "")).strip():
            out.append("post.json has no title")
        caption = (folder / "caption.txt").read_text(encoding="utf-8")
        if not caption.strip() or len(caption) > 2200:
            out.append("caption.txt empty or over 2200 characters")
        if (folder / "reel.mp4").stat().st_size < 50_000:
            out.append("reel.mp4 is too small to be a real video")
    return out


def pick(now: datetime | None = None, queue: Path = QUEUE) -> Path | None:
    now = now or datetime.now(timezone.utc)
    if not queue.is_dir():
        return None
    for folder in sorted(p for p in queue.iterdir() if p.is_dir()):
        bad = problems(folder)
        if bad:
            print(f"skipping {folder.name}: {', '.join(bad)}", file=sys.stderr)
            continue
        when = _post_after(folder)
        if when is None or when <= now:
            return folder
    return None


def slug_of(folder: Path) -> str:
    return re.sub(r"^\d+[-_]", "", folder.name)[:50] or folder.name[:50]


def release(folder: Path) -> str:
    meta = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    stamp = datetime.now(IST)
    tag = f"reel-{stamp:%Y-%m-%d-%H%M}-{slug_of(folder)}"
    subprocess.run(
        ["gh", "release", "create", tag, str(folder / "reel.mp4"),
         "--title", meta["title"][:120], "--notes-file", str(folder / "caption.txt")],
        check=True,
    )
    dest = ARCHIVE / f"{stamp:%Y-%m-%d}-{slug_of(folder)}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(folder), str(dest))
    meta.update({"tag": tag, "released_at": stamp.isoformat(timespec="seconds")})
    (dest / "post.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return tag


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pick", action="store_true")
    parser.add_argument("--release", type=Path)
    args = parser.parse_args()
    if args.pick:
        folder = pick()
        print(folder.relative_to(ROOT) if folder else "")
        return 0
    if args.release:
        print(release(ROOT / args.release))
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
