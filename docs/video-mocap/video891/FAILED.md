# Video 891 — FAILED (age-gated 18+)

- **Share link (verbatim):** https://www.facebook.com/share/r/1CkBBgTVm1/
- **Share code:** 1CkBBgTVm1
- **Reel ID:** 1752488512520346
- **Canonical reel URL:** https://www.facebook.com/reel/1752488512520346
- **Assigned:** 2026-11-07 ~10:50, subagent (parent task)
- **Uploader:** UNKNOWN (could not be resolved — no video served)

## Duplicate check
- Share code 1CkBBgTVm1: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder's INDEX-UPDATE.md / FAILED.md.
- Reel ID 1752488512520346: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder's INDEX-UPDATE.md / FAILED.md.
- No video891 folder existed before assignment (folders ran to video890). Not a duplicate.

## Download attempts (all failed)
All three yt-dlp forms (venv python `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`):
1. Share link `https://www.facebook.com/share/r/1CkBBgTVm1/` → resolved to reel 1752488512520346 → **ERROR: [facebook] 1752488512520346: Cannot parse data**
2. Canonical reel URL `https://www.facebook.com/reel/1752488512520346` → **ERROR: [facebook] 1752488512520346: Cannot parse data**
3. m.facebook form `https://m.facebook.com/watch/?v=1752488512520346` → **ERROR: [facebook] 1752488512520346: Cannot parse data**

## Age-gate check
`~/workspace/mdown/download.py browser-info https://www.facebook.com/reel/1752488512520346` (2026-11-07 ~10:51):
> `[mdown] FAILED: reel is age-gated (18+): Facebook requires a login to view it — no video is served to a logged-out browser`

## Status
**FAILED — age-gated 18+. No mp4 on disk. No file downloaded. No mocap run (nothing to track).** Joins the authenticated run list (signed-in live browser route, per Jay's 2026-11-07 ~09:50 correction that the age gate is past via the signed-in browser). Do NOT retry the same yt-dlp forms. Do NOT guess a URL. Do NOT use a third-party downloader. Do NOT arrange any session export.
