# Data & AI Animated Reels Engine (@dataaimentor)

100% open-source, zero-cost automated pipeline that turns **Data Engineering, AI Engineering, MCP, APIs, Gen AI, and AI Agents** topics into crisp **1080×1920 (9:16)** animated motion-graphic Reels (`reel.mp4`) with neural voiceover and warm ambient audio.

## Open-Source Stack ($0)
* **Storyboard & Code:** deterministic local Python synthesizer (no hosted LLM API)
* **Motion Graphics:** HTML5 / SVG / CSS deterministic animation rendered frame-by-frame via **Playwright (Chromium)**
* **Voiceover & Audio:** **Kokoro-82M ONNX** local neural narration + procedural Python ambient chord bed, encoded with **FFmpeg** (`imageio-ffmpeg`)
* **Automation & Hosting:** **GitHub Actions** + **GitHub Releases** (connect to **Zapier → Publish Reel** or optionally **Meta Graph API** directly via `src/publish_instagram.py`), storing published Reels (`reel.mp4`, `cover.jpg`, `spec.json`, `caption.txt`) in `archive/<date>-<slug>/` alongside `history.json` and `latest_post.json`.

## Setup
1. No AI inference secrets are required. Storyboards use deterministic local synthesis and voiceovers use Kokoro ONNX on the runner.
2. **Workflow permissions:** **Settings → Actions → General → Workflow permissions → Read and write**.
3. **Preview test:** **Actions → Daily Data & AI Animated Reels → Run workflow** (`publish` off) → download `reel-preview` artifact (`reel.mp4`, `cover.jpg`, `caption.txt`).
4. **Connect Publishing (choose either):**
   * **Option A — Zapier (no Meta developer app needed):**
     * Trigger: **GitHub → New Release** (`dataaimentor/instagram-reels-engine`)
     * Action: **Instagram for Business → Publish Reel** (or **Publish Video**) on `@dataaimentor`
     * **Video:** Release `Assets Browser Download Url` (`reel.mp4`) | **Caption:** Release `Body`
   * **Option B — 100% Open-Source Direct Graph API (zero Zapier):**
     * Add secrets `IG_USER_ID` & `IG_ACCESS_TOKEN`, and variable `DIRECT_IG_PUBLISH` = `true`.
5. **Turn on daily schedule:** Add repository variable `AUTO_PUBLISH` = `true` (runs daily at `01:30 UTC` / **7:00 AM IST**).

## Local Usage
```bash
pip install -r requirements.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
python src/generate.py --spec sample/mcp-explained.json
```
