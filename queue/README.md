# Reel queue

Drop a finished reel here as its own folder, for example `queue/001-sql-count-trap/`:

- `reel.mp4` (9:16 video)
- `caption.txt` (Instagram caption)
- `post.json` with `{"title": "...", "post_after": "2026-12-18T11:00:00+05:30"}` (`post_after` is optional)
- `cover.jpg` (optional)

`.github/workflows/post-queue.yml` runs at 11:00, 17:00 and 21:00 IST. Each run turns the first
due folder (by name) into a GitHub Release with `reel.mp4` attached; the Zapier zap on New Release
posts it to Instagram with the release notes as the caption. The folder then moves to
`archive/queue/`. An empty queue posts nothing.

To stop posting, set the repository variable `QUEUE_PUBLISH` to `false`.
