# Video 899 — FAILED (age-gated 18+)

- **Share link (verbatim):** https://www.facebook.com/share/r/1DXxssbZDc/
- **Share code:** 1DXxssbZDc
- **Reel ID:** 1412515050357148
- **Canonical reel URL:** https://www.facebook.com/reel/1412515050357148
- **Assigned:** 2026-11-07 ~17:41, subagent (parent task)
- **Uploader:** Yeahimtyeshae (confirmed by the signed-in browser check 17:53 — the reel plays fine signed in, NO gate)

## Duplicate check
- Share code 1DXxssbZDc: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder's INDEX-UPDATE.md / FAILED.md.
- Reel ID 1412515050357148: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder's INDEX-UPDATE.md / FAILED.md.
- No video899 folder existed before assignment (folders ran to video897; siblings claimed 898/900/901/902). Not a duplicate.

## Download attempts (all failed)
All three yt-dlp forms (venv python `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`):
1. Share link `https://www.facebook.com/share/r/1DXxssbZDc/` → resolved to reel 1412515050357148 → **ERROR: [facebook] 1412515050357148: Cannot parse data**
2. Canonical reel URL `https://www.facebook.com/reel/1412515050357148` → **ERROR: [facebook] 1412515050357148: Cannot parse data**
3. mbasic form `https://mbasic.facebook.com/reel/1412515050357148` (yt-dlp redirects to m.facebook.com/watch/?v=1412515050357148) → **ERROR: [facebook] 1412515050357148: Cannot parse data**

## Age-gate check
`~/workspace/mdown/download.py browser-info https://www.facebook.com/reel/1412515050357148` (2026-11-07 ~17:46):
> `[mdown] FAILED: reel is age-gated (18+): Facebook requires a login to view it — no video is served to a logged-out browser`

## Status
**FAILED — age-gated 18+. No mp4 on disk. No file downloaded. No mocap run (nothing to track).** Joins the authenticated run list (signed-in live browser route, per Jay's 2026-11-07 ~09:50 correction that the age gate is past via the signed-in browser). Do NOT retry the same yt-dlp forms. Do NOT guess a URL. Do NOT use a third-party downloader. Do NOT arrange any session export.

## Another-way attempt — gallery-dl (2026-11-07 ~17:52, agent 76803553, Jay: "Try them another way")

Local tool gallery-dl 1.32.19 (`~/workspace/video-mocap/venv/bin/gallery-dl --no-check-certificate`, logged-out, no cookies). All 4 URL forms tried, no mp4:
1. Share link `https://www.facebook.com/share/r/1DXxssbZDc/` → `[gallery-dl][error] Unsupported URL`
2. Canonical reel `https://www.facebook.com/reel/1412515050357148` → `[gallery-dl][error] Unsupported URL`
3. m.facebook reel `https://m.facebook.com/reel/1412515050357148` → `[gallery-dl][error] Unsupported URL`
4. Watch form `https://www.facebook.com/watch/?v=1412515050357148` → FacebookVideoExtractor matched, page fetched (HTTP 200), `[facebook][info] No results` — no video data on the logged-out page (consistent with the age gate: nothing served logged-out).

gallery-dl has no extractor for Facebook /reel/ or /share/r/ URLs; the only form it accepts (watch?v=) finds nothing because the video is not served logged-out. No third-party downloader site used, no URLs guessed. Remaining route: the signed-in browser (Jay takeover / send the file).

## Page-pull attempt — Yeahimtyeshae grid pull 2026-11-07 ~19:45–20:00
- Pulled her full reels grid (logged out, mdown browser plumbing, same as Boujee/Melanin pulls): profile 61574856196124, reels tab.
- Grid surfaced ONLY 10 reels (940707195586433, 956792807191719, 976393905025462, 993456020480094, 994679027013164, 1140636422280105, 1171609918623873, 1794675328495404, 1825736138764920, 39768511946096343) — then no new reels over 4 idle scrolls (scrollHeight stuck at 12555). Same logged-out 10-reel cap seen on the Melanin Beauties pull.
- Reel 1412515050357148 (899) was NOT in the grid. But reel 1433248378297372 (902, already downloaded as video902) was ALSO not in the grid, even though it is a confirmed Yeahimtyeshae reel — so the grid is PARTIAL and 899's absence does NOT prove it is not on her page. A signed-in listing would settle the full grid.
- facebook_cli profile info / timeline fetch both 403 "Profile Not Accessible" (poster is not the user's friend).
- The 10 grid reels all downloaded fine (videos 2100–2109). 899 was NOT retried via yt-dlp (same three forms already failed; no new URL from the grid). Status remains FAILED.
- Remaining route for 899: Jay takeover / signed-in browser (reel open in tab t1), or Jay sends the file. Grid file: ~/workspace/video-mocap/yeahimtyeshae-grid/reels-grid-full.txt

## RECOVERED — GetFVid (2026-11-08 ~04:51 UTC)

- Route: GetFVid (different downloader site, per Jay's 2026-11-07 ~22:23 order
  "find a different site to get all the failed ones") — HD 720p MP4, no login.
- File: v899.mp4 — 3,981,151 B, SHA256 482b7df281040fc50f428e830b05bca31a9bb94f05632dadfbc718f250a87f88,
  H.264 720x1280, 30 fps, AAC, 450 frames, 15.000 s. SHA verified on disk.
- This FAILED record is now historical: the video was recovered and run through
  the full v3 mocap pipeline. Result: gate FAIL (pose ok-rate 0.357 < 0.60),
  viewer PASS (vacuous — almost nothing drawn), honestly THIN, not a retarget
  source as-is. Full numbers: INDEX-UPDATE.md + ROLLOUT-899-2026-11-07.md.
  Face 0/450; face-crop recovery retry queued in background (recover_waiter.sh).
