# Video 904 — FAILED ("Cannot parse data" on all yt-dlp forms)

- **Share link (verbatim):** https://www.facebook.com/share/r/1EvQTmaqCN/
- **Share code:** 1EvQTmaqCN
- **Reel ID:** 1117235380908053
- **Canonical reel URL:** https://www.facebook.com/reel/1117235380908053
- **Assigned:** 2026-11-07 ~19:22 CST, subagent (parent task)
- **Uploader / content:** UNKNOWN — no video was served by any form, so nothing about the clip is known.

## Duplicate check
- Share code 1EvQTmaqCN: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder's INDEX-UPDATE.md / FAILED.md.
- Reel ID 1117235380908053: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder's INDEX-UPDATE.md / FAILED.md.
- No video904 folder existed before assignment (folders ran to video903). Not a duplicate.

## Download attempts (all failed)
All three yt-dlp forms (venv python `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`):
1. Share link `https://www.facebook.com/share/r/1EvQTmaqCN/` → resolved to reel 1117235380908053 → **ERROR: [facebook] 1117235380908053: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U**
2. Canonical reel URL `https://www.facebook.com/reel/1117235380908053` → (yt-dlp redirects to m.facebook.com/watch/?v=1117235380908053) → **ERROR: [facebook] 1117235380908053: Cannot parse data** (same full text)
3. m form `https://m.facebook.com/reel/1117235380908053` → (yt-dlp redirects to m.facebook.com/watch/?v=1117235380908053) → **ERROR: [facebook] 1117235380908053: Cannot parse data** (same full text)

## Status
**FAILED — "Cannot parse data" on all 3 yt-dlp forms. No mp4 on disk. No file downloaded. No mocap run (nothing to track).** Whether the reel is age-gated was NOT established for 904 (no mdown browser-info check was run — the task was yt-dlp forms only, then stop). Do NOT retry the same yt-dlp forms. Do NOT guess a URL. Do NOT use a third-party downloader. Remaining routes (parent's call, same family as 899/901): the signed-in live browser (Jay takeover / send the file), or a separate mdown/gallery-dl attempt if the parent orders it.

## Signed-in browser check — 2026-11-07 ~19:32 (browser task 2336c38a, 7:29–7:32 PM)
- **Loads + plays signed in. NO login wall, NO age gate.** Reel left open in the tab.
- **Uploader: "Melanin Beauties"** (verified, shown as Following; audio credited as "Melanin Beauties · Original audio").
- **Clip watermark: "@SHANTHESIREN"** (Instagram) + on-screen song text "42 Dugg, Kash Doll - Thick One (feat. ...)".
- **Content:** a woman in a black bikini poses and turns for the camera in a bedroom, looking back over her shoulder.
- **Length:** Facebook shows no total duration; slider cycled 1–6 s and reset — short looping clip, roughly ~10 s (estimate, not Facebook-stated).
- **Engagement:** 1.1K reactions, 27 comments, 33 shares.
- **Download option: NONE.** The "More options" (…) menu lists only: Interested, Not interested, Unsave reel, Copy link, Report reel, Playback speed, Something isn't working, Embed, Audio and language. No Download option; no download attempted.
- **Route left:** Jay takeover (right-click save in that open tab) or Jay sends the file. NOT private — same as 899/901.

## RECOVERED — GetFVid route, 2026-11-08 ~04:56 UTC

- **Recovered via GetFVid HD 720p MP4** (browser task, Jay-ordered "different site" — his words: "find a different site to get all the failed ones from, the failure is a lie and a malfunction"). FDown, yt-dlp (all 3 forms) and mdown had all failed on this reel.
- File: `v904.mp4` 984,042 B, SHA `1b647068afa4cb906134af55a98fa36d9d627bbe52d7e4ae423720650c38ec60`, H.264 720×1280, 30 fps, 214 frames, 7.243 s. SHA verified on disk after download.
- **Mocap DONE after recovery** (full v3 run, 2026-11-08 ~05:15–05:31 UTC; restart after a runtime fault — see ROLLOUT-904-2026-11-07.md). Gate FAIL on flicker only (r_pinky 0.052, 11 toggles — 1 over the limit); everything else passes (ok-rate 0.828, worst 4.9, teleports 0, face 214/214). Viewer FAIL on the same flicker only. NOT a retarget source as-is (feet never drawn, arms partial) — RTMW candidate. Overlay `v904_overlay_v2.mp4` 3,928,175 B, SHA `db1cd646ed9a405abca22cf206291c8a98b8d213b23ac26288d7eaba1d582fe7`.
- This FAILED.md is kept as the recovery record; the video is no longer failed. See INDEX-UPDATE.md + ROLLOUT-904-2026-11-07.md.
