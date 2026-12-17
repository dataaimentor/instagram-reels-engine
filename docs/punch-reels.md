# Punch reels

A second reel style, built for reach: the first frame is the cover (giant
hook, one highlighted word, the presenter and the logo), beats cut every 2 to
4 seconds with a punch-in, and the spoken words pop up as big captions.
It is modelled on the guides lessons that reached the most people
(for example "Batch is cheaper? Think again.").

It adds files only. The daily pipeline (`src/generate.py`, `daily-reels.yml`)
is unchanged.

## Make one

1. Write `drafts/<slug>/punch.json` on a `drafts/*` branch:

```json
{
  "slug": "sql-not-in-null-trap",
  "title": "This SQL query returns nothing",
  "voice": "am_michael",
  "speed": 1.18,
  "caption": "Post caption ...",
  "beats": [
    {"type": "cover", "kicker": "SQL INTERVIEW TRAP", "lines": ["THIS QUERY", "RETURNS", "{NOTHING}."],
     "sticker": "Interview favourite", "say": "This SQL query returns nothing."},
    {"type": "code", "title": "THE QUERY", "lines": ["SELECT name", "FROM users"], "marks": [1],
     "result": "0 rows", "say": "..."},
    {"type": "cta", "lines": ["{SEND THIS}", "TO YOUR", "SQL FRIEND"], "follow": "Follow for daily data traps",
     "say": "Send this to ..."}
  ]
}
```

2. Push. `render-drafts.yml` renders it and commits `drafts/<slug>/preview/`
   (reel.mp4, cover.jpg, caption.txt, post.json) to the branch. Nothing posts.
3. Once approved, copy the preview into `queue/<order>-<slug>/` with a
   `post_after` time; `post-queue.yml` posts it.

Locally: `python -m src.punch.render --spec drafts/<slug>/punch.json --out output --previews 1`
(`--silent` skips the voice for a quick layout check).

## Beat types

| type | fields |
| --- | --- |
| cover (first) | kicker, lines (2 to 4, one `{word}` highlighted), sticker, say |
| big | kicker, lines, sub, say |
| vs | title, left {label, value, note}, right {...}, sub, say |
| code | title, lines (30 chars max), marks (line numbers to highlight), result, result_ok, say |
| list | title, items [{text, ok}], say |
| stamp | kicker, text (use \n for two lines), color red/yellow/green, sub, say |
| cta (last) | lines, follow, say |

Each `say` is up to 160 characters. Fonts are Archivo, Outfit and JetBrains
Mono (SIL OFL, licences in `assets/fonts`).
