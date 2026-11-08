# Video 888 — FAILED (age-gated 18+)

- **Share link (verbatim):** https://www.facebook.com/share/r/1CSo5hzHCa/
- **Share code:** 1CSo5hzHCa
- **Reel ID:** 1909453307105168
- **Canonical reel URL:** https://www.facebook.com/reel/1909453307105168
- **Assigned:** 2026-11-07 ~10:10, agent 238f2d85
- **Uploader:** UNKNOWN (could not be resolved — no video served)

## Duplicate check
- Share code 1CSo5hzHCa: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder.
- Reel ID 1909453307105168: 0 hits in MASTER-INDEX.json, 0 hits in any existing video folder.
- No video888 folder existed before assignment. Not a duplicate.

## Download attempts (all failed)
All three yt-dlp forms (venv python `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`):
1. Share link `https://www.facebook.com/share/r/1CSo5hzHCa/` → redirected to reel 1909453307105168 → **ERROR: [facebook] 1909453307105168: Cannot parse data**
2. Canonical reel URL `https://www.facebook.com/reel/1909453307105168` → **ERROR: [facebook] 1909453307105168: Cannot parse data**
3. m.facebook form `https://m.facebook.com/watch/?v=1909453307105168` → **ERROR: [facebook] 1909453307105168: Cannot parse data**

## Age-gate check
`~/workspace/mdown/download.py browser-info https://www.facebook.com/reel/1909453307105168` (2026-11-07 ~10:12):
> `[mdown] FAILED: reel is age-gated (18+): Facebook requires a login to view it — no video is served to a logged-out browser`

## Status
**FAILED — age-gated 18+.** No mp4 on disk. No file downloaded. Joins the authenticated run list (signed-in live browser route, per Jay's 2026-11-07 ~09:50 correction that the age gate is past via the signed-in browser). Do NOT retry the same yt-dlp forms. Do NOT guess a URL.

## Recovery attempt — poster page pull (2026-11-07 ~19:39–19:50 CST, agent 69ff3faa)
- Poster CONFIRMED: Pia Pear, profile id 100011427111052, vanity catlife1026
  (facebook-cli post read on the reel: owner Pia Pear, posted 2026-11-05
  11:55 CST, caption "👋🏻🖤", visibility public, verified, 2 comments).
  Poster ID is correct — this is not a wrong-poster case.
- Grid pull FAILED logged-out: 0 reels on all four URL forms
  (profile.php?id=...&sk=reels_tab, catlife1026/reels_tab, catlife1026/,
  catlife1026/videos_tab) — page shows a login prompt, scrollHeight stuck
  at viewport, no reel links. facebook-cli profile/timeline: HTTP 403
  "Profile Not Accessible — only readable for the viewer or the viewer's
  friends". social.search for Pia Pear videos: 0 results.
  Grid membership of this reel is therefore UNVERIFIED, not absent.
- mdown full-chain download re-attempted on the canonical reel URL:
  yt-dlp "Cannot parse data"; fdown_style "no published video URL on the
  public watch page (page served as JS shell)"; browser_resolve "reel is
  age-gated (18+): Facebook requires a login to view it — no video is
  served to a logged-out browser".
- Status UNCHANGED: FAILED. No mp4 on disk. Remaining route: signed-in
  live browser (Jay takeover) or Jay sends the file. Grid file:
  ~/workspace/video-mocap/pia-pear-grid/reels-grid-full.txt

## RECOVERED — GetFVid (2026-11-08 ~05:07 UTC)

- **RECOVERED.** GetFVid (https://getfvid.io/facebook-reels-downloader) pulled the
  HD 720p MP4 on the first try — paste link, pick HD, download. No login, no
  account, no install. First of the long-failed reels recovered through a
  third-party downloader site (FDown had said "private"; yt-dlp "Cannot parse
  data" on all forms; mdown age-gated; signed-in browser had no download
  option).
- File: `v888.mp4` — 5,282,068 B, SHA256
  `8c70afd11fe7b9e9b99bb896d6ceb96c9517916999c68077a67990ae3cb31565`,
  H.264 720x1280, 30 fps, AAC, 12.677 s, 380 frames.
- **Tracked with full v3 mocap 2026-11-08 ~05:20-05:45 UTC: gate FAIL
  (pose ok-rate 0.18 < 0.60), viewer PASS (near-vacuous). NOT a retarget
  source as-is — honestly thin, same family as 902/2111; RTMW candidate.**
  Full numbers: `ROLLOUT-888-2026-11-07.md`, `INDEX-UPDATE.md`,
  `v888_gate_v2.json`. Overlay `v888_overlay_v2.mp4` 20,880,859 B,
  SHA `57fb9a9035de32b197e42c747bfe2e5683e0b9f750ff5fa9404a3022c7dd2e83`.
- Pipeline incident: run died twice in `ensure_h264` on transient "Disk
  quota exceeded" (btrfs subvolume quota, df showed 47 GB free). Freed
  383 MB by deleting two regenerable h264 working copies
  (`video030/v030_h264.mp4`, `video470/v470_h264.mp4`); no source data
  deleted. Run then completed cleanly.
