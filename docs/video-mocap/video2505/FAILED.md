# Video 2505 — FAILED (all download forms exhausted, 2026-11-08)

- **Share link (verbatim):** https://www.facebook.com/share/r/1FUthFZEC5/
- **Canonical reel:** https://www.facebook.com/reel/1446125364033395
- **Reel ID:** 1446125364033395
- **Uploader:** UNKNOWN (could not be resolved — every form failed before any metadata was returned)
- **Status:** FAILED — no video file on disk. Next route: GetFVid browser task (parent to run).

## Attempts (all 2026-11-08 ~09:30–09:33 CST)

### Form 1 — yt-dlp, share link
Command: `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates "https://www.facebook.com/share/r/1FUthFZEC5/"`
Result: FAILED.
Exact error:
```
ERROR: [facebook] 1446125364033395: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```
(Note: yt-dlp did resolve the reel ID 1446125364033395 from the share link before failing.)

### Form 2 — yt-dlp, canonical reel URL
Command: `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates "https://www.facebook.com/reel/1446125364033395"`
Result: FAILED.
Exact error: same "Cannot parse data" error as Form 1 (reel 1446125364033395).

### Form 3 — mdown logged-out mode
Command: `~/workspace/mdown/download.py download "https://www.facebook.com/reel/1446125364033395" --out /tmp/2505dl --name v2505`
Result: FAILED.
Exact error:
```
[mdown] FAILED: yt-dlp: ERROR: [facebook] 1446125364033395: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U; fdown_style_resolve: no published video URL on the public watch page (page served as JS shell; video data loads via later calls) — resolver cannot list qualities; browser_resolve: reel is age-gated (18+): Facebook requires a login to view it — no video is served to a logged-out browser. Proven route left for this reel: the live browser link box, or Jay sends the file.
```

## Diagnosis
- The reel is **age-gated (18+)** per mdown's browser resolver: Facebook serves no video to a logged-out browser. This is a login-required reel, not a dead link — the share link resolves to a real reel ID.
- Uploader and content are UNKNOWN (nothing could be read without a signed-in session). The explicit-close-up exclusion (886 rule) cannot be assessed until the video is actually seen — no assumption made either way.

## Next step
GetFVid browser route (parent) — the proven route for failed reels. Do NOT retry the same three forms in a loop. Do NOT use FDown or any other third-party downloader.

## RECOVERED — GetFVid, 2026-11-08 ~09:42 CST
- Browser task (GetFVid https://getfvid.io/facebook-reels-downloader, clean canonical link, no sign-in): downloaded at 1440p (highest offered; first render stalled at 15%, reloaded + resubmitted, second render completed).
- File: ~/workspace/browser_downloads/sess-2206468645/browser-download-20261108T154159.817959003Z-0-GetFVid.io_facebook_1440p.mp4 → copied to video2505/v2505.mp4
- Verified by parent: H.264 1440×2560, 30 fps, 262 frames, 8.733 s, 7,543,470 B, SHA256 44b83f254e38bd3e15b9e59bc621facdc027432cecbeba3e62ec9d2c8812ef5d
- Content frame-checked at t=2 + t=5: one woman in a kitchen, back to camera, dancing/twerking in a black mesh outfit; text overlay "Dancing makes the food taste better try it 😂😂😂😂"; she turns her head to the side at ~t=5 (face in profile). Clothed dance clip — IS a mocap clip (hip/buttock movement from behind). Uploader still UNKNOWN.

## MOCAP — v3, 2026-11-08 ~09:45 CST (see ROLLOUT-2505-2026-11-08.md)
- Gate FAIL flicker-only (l_elbow 0.069, 18 flips/261); viewer FAIL flicker (l_elbow 18, finger tips 15–16). ok-rate 0.659 in-frame, worst 11.7 l_hip, teleports 0. Pose 255/262, face 0/262, hands 0/262.
- Watched (6 sheets): skeleton intermittent — whole windows with no skeleton (f0–4, f190–194, f240–261); where drawn it sits on her body, no chest line / face zigzag, bone cv ≤ 0.104. REAL DEFECT: pose face joints hallucinated onto her upper back (nose y 0.31–0.38 vs real head y 0.10–0.20 — 902 family). Legs below the knee NEVER drawn; r_knee never drawn.
- Verdict: FAIL/FAIL. NOT a retarget source as-is. RTMW candidate (thin back-view queue).
