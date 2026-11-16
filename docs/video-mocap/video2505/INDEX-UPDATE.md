# Video 2505 — INDEX-UPDATE

- **Share link (verbatim):** https://www.facebook.com/share/r/1FUthFZEC5/
- **Canonical reel:** https://www.facebook.com/reel/1446125364033395
- **Reel ID:** 1446125364033395
- **Uploader:** UNKNOWN
- **File:** video2505/v2505.mp4 — H.264 1440×2560, 30 fps, 262 frames, 8.733 s, 7,543,470 B, SHA256 44b83f254e38bd3e15b9e59bc621facdc027432cecbeba3e62ec9d2c8812ef5d
- **Recovery:** yt-dlp (share + canonical) + mdown all FAILED ("Cannot parse data", age-gated 18+); recovered via GetFVid browser task 2026-11-08 ~09:42 (1440p).
- **Content:** one woman in a kitchen, back to camera, dancing/twerking in a black mesh outfit; on-screen text "Dancing makes the food taste better try it 😂😂😂😂"; head turns to profile ~t=5. Clothed dance clip — IS a mocap clip.
- **Mocap:** v3 pipeline run 2026-11-08 — see ROLLOUT-2505-2026-11-08.md. Gate FAIL flicker-only (l_elbow 0.069), viewer FAIL flicker; ok-rate 0.659, pose 255/262, face 0/262, hands 0/262. NOT a retarget source as-is — RTMW candidate (thin back-view family: face joints hallucinated onto her back, legs below knee never drawn).
- **Mocap RTMW re-track (proof clip) 2026-11-08 — see ROLLOUT-2505-RTMW-2026-11-08.md. VERDICT: FAIL, rollout on hold.** RTMW-X-L performance/CPU/1 person, 262/262, 1810.5 s (6.91 s/f). Gate PASS (ok-rate 0.707 vs bar 0.6; worst median 9.9 px/f l_hip; flicker worst body l_hip 0.038; teleports 0). Viewer FAIL — sole reason l_heel–l_foot bone cv 0.629 vs bar 0.5 (11 frames, mean 17.4 px). Face defect REDUCED: face-68 median SimCC 5.99 (no threshold separates it) but face cluster sits on the head in 0/262 frames below shoulders; NO face drawn anywhere in the watched overlay. Legs NOT held: raw leg points teleport (r_heel p95 749 px/f), cleaner drops knees/ankles entirely, overlay draws ~8.7 joints/frame, torso-up only. Watched: torso/arms/hips stick and follow the twerk, no flicker visible, no face on back — but no legs in any frame. NOT a retarget source as-is (upper-body + hip/twerk motion only). Parent decides next: SDPose/ViTPose-H second opinion on free GPU, or one probe of 904 (different, flicker-only family).
