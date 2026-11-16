# Video 2504 — FAILED (could not download)

- **Sent by:** Jay, 2026-11-07 ~22:41 (group video — multiple people in it)
- **Share link (verbatim):** https://www.facebook.com/share/r/1dpJHxp8aB/
- **Reel ID:** 1581365837081942 (resolved from the share link by yt-dlp before the parse failure)
- **Canonical URL:** https://www.facebook.com/reel/1581365837081942
- **Duplicate check:** CLEAN — reel ID 1581365837081942: 0 matches in ~/workspace/mocap-library/MASTER-INDEX.json; share code 1dpJHxp8aB: no match in MASTER-INDEX; no matches for either identifier in any existing video folder's text files (md/txt/json/jsonl). Not a duplicate of any video in the library.
- **Numbering:** next free number after video2503 → 2504.

## Download attempts (pinned route only)

Tool: `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`

| Form | URL | Result |
|---|---|---|
| share | https://www.facebook.com/share/r/1dpJHxp8aB/ | FAILED — `ERROR: [facebook] 1581365837081942: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U` |
| canonical | https://www.facebook.com/reel/1581365837081942 | FAILED — same "Cannot parse data" error |
| m | https://m.facebook.com/reel/1581365837081942 | FAILED — same "Cannot parse data" error |
| watch | https://www.facebook.com/watch/?v=1581365837081942 | FAILED — same "Cannot parse data" error |

All 4 forms failed with the identical error. No mp4 on disk, no mocap run.

## Uploader / content

UNKNOWN — yt-dlp failed before any metadata was served; no signed-in browser check was run for this video (not in this task's scope).

## Remaining route

- GetFVid (the new working route — it recovered 2110 on the first link, 2026-11-07 ~22:27): parent runs it next on this reel. Do NOT retry yt-dlp, FDown, gallery-dl, or any session export.
- Joins the authenticated run list if GetFVid also fails (signed-in browser check / Jay takeover / Jay sends the file).

## RECOVERED — 2026-11-07 ~23:20 (GetFVid)
- Site stated 1:05, HD 720p MP4. File: H.264 720x1280, 30 fps, AAC, 65.756 s, 13,097,196 B, SHA a94b0874cfdfe554db4840f67d30f223c38d992658f22664acae1d1fe7a9e590 → video2504/v2504.mp4.
- Parent-verified content from frames at t=10 s and t=40 s: three women squatting/crouching outdoors on concrete, looking at a frog on the ground. GROUP video — per-person tracking required.
- Note: share-link HD download failed 3x and the 1080p render stalled at 18% (~4 min); canonical-URL HD download succeeded on retry. An SD 360p file (2,177,423 B) was also downloaded during diagnosis — it is NOT the deliverable; the HD file is.
- Mocap agent spawned ~23:27.
