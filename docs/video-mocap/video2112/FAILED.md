# Video 2112 — FAILED (could not download)

- Share link (verbatim, as sent by Jay): https://www.facebook.com/share/r/1F32LeNjym/
- Canonical reel URL: https://www.facebook.com/reel/2865309770534531
- Reel ID: 2865309770534531
- Share code: 1F32LeNjym
- Date: 2026-11-07 ~19:56 CST
- Number: 2112 (next free after video2111; the Melanin Beauties pull used 905–914, the recovery sweep's Yeahimtyeshae grid pull used 2100–2109, video 2110 took the first Jay-sent video of the evening, video 2111 the second)

## Duplicate check

- Share code 1F32LeNjym: 0 hits in MASTER-INDEX.json and all video*/INDEX-UPDATE.md + FAILED.md files.
- Reel ID 2865309770534531: 0 hits in the same files.
- NOT a duplicate. New video.

## Download attempts (pinned yt-dlp route only)

All via `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`:

1. Share link `https://www.facebook.com/share/r/1F32LeNjym/` — FAILED: `ERROR: [facebook] 2865309770534531: Cannot parse data`
2. Canonical `https://www.facebook.com/reel/2865309770534531` — FAILED: same `Cannot parse data`
3. m form `https://m.facebook.com/watch/?v=2865309770534531` — FAILED: same `Cannot parse data`

## mdown check

`download.py browser-info` on the canonical URL: **reel is age-gated (18+)** — Facebook requires a login to view it; no video is served to a logged-out browser.

## Signed-in browser check — 2026-11-07 ~20:06 (task ccdf37a4, 8:02–8:06 PM)
- **Loads + plays fine signed in. NO gate, NO login wall.** Uploader: **Mum Liam** (verified, Following; 11.3K reactions).
- Content: one woman dancing outdoors on a grassy field (soccer goalpost + trees, dusky sky), long braided hair, light pink/white long-sleeve crop top + matching wide-leg pants, back mostly to camera, swaying + arms moving, ~8 s looping; a second person fleetingly in the background for one frame. **IS a mocap clip.**
- NO Download option — remaining route is Jay takeover (reel left open in tab t1) or Jay sends the file. Recovery sweep: Mum Liam grid pull ordered (coordinator, ~02:08 UTC) — if the 2112 reel is in the grid and still fails yt-dlp, it is takeover-only.
- Do NOT re-try gallery-dl / FDown / mdown authenticated mode on this reel.

## Recovery — GetFVid — 2026-11-07 ~22:27
- **RECOVERED via GetFVid** (https://getfvid.io/facebook-reels-downloader) on Jay's order "find a different site" — first link, HD 720p MP4, no login/account/install.
- File: `v2112.mp4` — 1,285,338 B, SHA256 `8a9bb8a6503e3b7ec897910e93e944a0d61d67ba97acee4eee3f5ee590340001`; H.264 632×1278, 28.575 fps, 278 frames, 9.797 s.
- **Mocap DONE (full v3, 2026-11-08 ~05:22 UTC): FAIL/FAIL — thin, near-miss. NOT a retarget source as-is.** Gate FAIL flicker-only (l_heel 0.061, 17 toggles); viewer FAIL (l_heel flicker 17 + heel–foot bone cv 0.63/0.68). Legs/hips/torso stable where drawn (worst median 1.4, teleports 0, ok-rate 0.628); arms never drawn when raised; face 10/278; hands 0/278. RTMW candidate. Full report: `ROLLOUT-2112-2026-11-07.md`; index: `INDEX-UPDATE.md`.
- Status: RECOVERED + MOCAPPED. No longer takeover-only. The "Do NOT re-try" note above is superseded by the GetFVid recovery — yt-dlp forms still fail on this reel, GetFVid is the working route.

## Status (pre-recovery, kept for the record)

- No mp4, no mocap. Uploader and content UNKNOWN (no video was served logged-out).
- NOT private — age-gated means a login is needed, which we have. Remaining route: signed-in browser check (if it plays signed in, Jay takeover / right-click save, or Jay sends the file), or the failed-video recovery sweep picks it up once the poster is known.
- Joins the authenticated run list.

## Recovery sweep retry — 2026-11-07 ~20:10 (Mum Liam grid pull)
- Retried ONCE via pinned route (venv yt-dlp, canonical reel URL): FAILED again, same error — `ERROR: [facebook] 2865309770534531: Cannot parse data`.
- Grid pull of Mum Liam's reels tab (logged-out) found only 3 reels; 2112 (2865309770534531) is NOT in that grid — absence proves nothing, the grid is a capped/partial logged-out view.
- **Status: TAKEOVER-ONLY.** Reel is open in a signed-in browser tab (t1) for Jay; no Download option. Remaining route: Jay takeover / right-click save, or Jay sends the file. Do NOT retry yt-dlp forms on this reel.
