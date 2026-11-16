# Video 89 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/19dUf6WV5c/
- Canonical reel: https://www.facebook.com/reel/1712752400462329
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Tracker ran on the original H.264 file (no working copy needed).

## File (verified)
- v89.mp4 — 1502652 B, H.264, 720×1280, 30.0 fps, 6.523401 s, 191 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `0c818c1c5a7349d9bb5841134571d9073984a85b70a5e22b4fcbe9e87b8c9839`
- Tracker: track89.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v89.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman with blonde hair, in a red and white polka-dot crop top and red pants, dancing and turning in a bathroom with a glass shower behind her — front, side and back views, with arm extensions and reaches. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 191)
- Pose, 33 landmarks: v89_pose.csv — **191/191**
- Face mesh, 478 landmarks: v89_face_mesh.csv — **83/191**
- Face blendshapes, 52 categories: v89_face_blendshapes.csv — **83/191**
- Eyes/lips derived table: v89_eyes_lips.csv — **83/191**
- Hands, 2×21: v89_hands.csv — **111/191** frames with at least one hand
- Silhouette + body parameters: v89_body_params.csv — **191/191** rows; segmentation present on 191 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 191/191 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2805, "hip_width_pose_norm_median": 0.19, "hip_cx_median": 0.6098, "hip_cy_median": 0.741, "hip_cx_range": [0.459, 0.6901], "hip_cy_range": [0.7033, 0.7795]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 305.0, hip_px: 366.0, waist_px: 286.0, chest_px: 377.0, thigh_px: 392.5, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0193, "shoulder_width_sd": 0.0172, "hip_cy_sd": 0.005} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in back-view turns, clothed (pants); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 191/191 pose-detected frames, right knee 57/191.

## Blender / gameplay lessons (only what is visible)
- Turning dance with arm extensions/reaches in a bathroom setting — a reference for turn transitions and arm-reach timing, NOT a walk or a poke reference.
- Full body in frame for most of the short clip, front/side/back — a compact turning-dance reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
