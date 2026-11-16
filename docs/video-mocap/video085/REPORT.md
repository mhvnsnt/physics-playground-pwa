# Video 85 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1DrPUnbgwk/
- Canonical reel: https://www.facebook.com/reel/2288844618622801
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Tracker ran on the original H.264 file (no working copy needed).

## File (verified)
- v85.mp4 — 2437941 B, H.264, 720×1280, 30.0 fps, 9.122585 s, 272 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `3b50cc885db2fdff1e47ba48416da7d990e435142faa1e94f17968d80cf8fe25`
- Tracker: track85.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v85.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman in a white polka-dot jumpsuit, posing and slowly turning in a room with a treadmill — front, back and side views, hand on hip and on stomach, showing the outfit. An on-screen comment ('Love your outfit where did you get it up??') is visible in the first frame check. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 272)
- Pose, 33 landmarks: v85_pose.csv — **272/272**
- Face mesh, 478 landmarks: v85_face_mesh.csv — **88/272**
- Face blendshapes, 52 categories: v85_face_blendshapes.csv — **88/272**
- Eyes/lips derived table: v85_eyes_lips.csv — **88/272**
- Hands, 2×21: v85_hands.csv — **224/272** frames with at least one hand
- Silhouette + body parameters: v85_body_params.csv — **272/272** rows; segmentation present on 272 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 272/272 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.3201, "hip_width_pose_norm_median": 0.2067, "hip_cx_median": 0.5114, "hip_cy_median": 0.6237, "hip_cx_range": [0.3987, 0.5898], "hip_cy_range": [0.5953, 0.663]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 334.0, hip_px: 363.5, waist_px: 321.0, chest_px: 404.0, thigh_px: 377.0, calf_px: 197.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.018, "shoulder_width_sd": 0.0205, "hip_cy_sd": 0.0023} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in back-view turns, clothed (jumpsuit); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 252/272 pose-detected frames, right knee 269/272.

## Blender / gameplay lessons (only what is visible)
- Slow outfit-showcase turning sequence (front/back/side posing) — a reference for turn-around posing, NOT a dance, NOT a walk or a poke reference.
- Turning is slow and controlled, so this is a good reference for pose-turn timing rather than dance timing.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
