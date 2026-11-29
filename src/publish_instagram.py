"""Optional 100% open-source direct Meta Instagram Graph API Reel publisher.

Requires GitHub Secrets (when DIRECT_IG_PUBLISH=true):
  IG_USER_ID       - Instagram Professional / Business account numeric ID
  IG_ACCESS_TOKEN  - Long-lived Meta Graph API user/page token with instagram_content_publish
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH = "https://graph.facebook.com/v22.0"


def _post_form(url: str, data: dict) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)


def publish_reel(video_url: str, caption: str, cover_url: str | None = None) -> str:
    ig_user_id = os.environ.get("IG_USER_ID", "").strip()
    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not ig_user_id or not token:
        raise RuntimeError("IG_USER_ID and IG_ACCESS_TOKEN must be set for direct Graph API publishing")

    params = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "share_to_feed": "true",
        "access_token": token,
    }
    if cover_url:
        params["cover_url"] = cover_url

    container = _post_form(f"{GRAPH}/{ig_user_id}/media", params)
    creation_id = container["id"]

    # Poll until Instagram finishes downloading & transcoding the MP4
    for _ in range(30):
        status = _get_json(
            f"{GRAPH}/{creation_id}?fields=status_code,status&access_token={urllib.parse.quote(token)}"
        )
        code = status.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram media container failed: {status}")
        time.sleep(5)
    else:
        raise TimeoutError("Timed out waiting for Instagram to process Reel container")

    published = _post_form(
        f"{GRAPH}/{ig_user_id}/media_publish",
        {"creation_id": creation_id, "access_token": token},
    )
    return published["id"]


def main() -> int:
    repo = os.environ["GITHUB_REPOSITORY"]
    meta = json.loads((ROOT / "output" / "post.json").read_text(encoding="utf-8"))
    caption = (ROOT / "output" / "caption.txt").read_text(encoding="utf-8")
    tag = meta["tag"]
    video_url = f"https://github.com/{repo}/releases/download/{tag}/reel.mp4"
    cover_url = f"https://github.com/{repo}/releases/download/{tag}/cover.jpg"
    media_id = publish_reel(video_url, caption, cover_url)
    print(f"Published Instagram Reel directly via Graph API: media_id={media_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
