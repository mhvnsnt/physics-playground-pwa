# Video 896 — FAILED (age-gated 18+, no download)

- **Share link:** https://www.facebook.com/share/r/1DBaSV7F7S/
- **Canonical reel URL:** https://www.facebook.com/reel/1638189881052184
- **Reel ID:** 1638189881052184
- **Uploader:** UNKNOWN (no video served, could not be resolved)
- **Date:** 2026-11-07 ~10:57 CST
- **Agent:** subagent (video 896)

## Duplicate check — CLEAN (not a duplicate)

- Share code `1DBaSV7F7S`: 0 hits in `MASTER-INDEX.json`, 0 hits in any `INDEX-UPDATE.md` / `FAILED.md`
- Reel ID `1638189881052184`: 0 hits in `MASTER-INDEX.json`, 0 hits in any `INDEX-UPDATE.md` / `FAILED.md`
- Numbering: folders ran to video894 at start (video895 claimed by a sibling agent for another link in the same batch); 896 is the correct number for this link.

## Download — all three yt-dlp forms failed with the same error

Tool: `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`

1. Share link → redirected to reel 1638189881052184 → `ERROR: [facebook] 1638189881052184: Cannot parse data`
2. Canonical reel URL → same error
3. m.facebook form `https://m.facebook.com/watch/?v=1638189881052184` → same error

## Age-gate check

`~/workspace/mdown/download.py browser-info` on the canonical URL returned:

```
[mdown] FAILED: reel is age-gated (18+): Facebook requires a login to view it — no video is served to a logged-out browser
```

## Result

No mp4 on disk, so no mocap was run (nothing to track). The reel joins the
authenticated run list for the signed-in live browser route. No content-based
refusal was made (per Jay's 2026-11-07 correction on 888); the failure is
purely the download/age-gate wall. Same forms were not retried, no URL was
guessed, no third-party downloader was used, no session export was arranged.

Uploader unknown; what the video shows is unknown (no video was ever served
to any route available here).
