# Video 59 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/19e7Jx8LVQ/
- Canonical reel: https://www.facebook.com/reel/1072109028837727
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Tracker ran on the original H.264 file (no working copy needed).

## File (verified)
- v59.mp4 — 2377822 B, H.264, 720×1280, 30.0 fps, 15.13941 s, 450 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `13bb4caec9c67f48b9dc7517f35b29a2bfbe9b95af4d1ae0dbefb71c9c8955eb`
- Tracker: track59.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v59.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman with long braids, in a light blue cropped zip top, pink shorts and red shoes, dancing in a living room — stepping, bending forward, swinging her hair and gesturing with her arms. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 450)
- Pose, 33 landmarks: v59_pose.csv — **450/450**
- Face mesh, 478 landmarks: v59_face_mesh.csv — **0/450**
- Face blendshapes, 52 categories: v59_face_blendshapes.csv — **0/450**
- Eyes/lips derived table: v59_eyes_lips.csv — **0/450**
- Hands, 2×21: v59_hands.csv — **378/450** frames with at least one hand
- Silhouette + body parameters: v59_body_params.csv — **450/450** rows; segmentation present on 450 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 450/450 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2138, "hip_width_pose_norm_median": 0.1375, "hip_cx_median": 0.5779, "hip_cy_median": 0.5918, "hip_cx_range": [0.4971, 0.6279], "hip_cy_range": [0.5746, 0.6377]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 243.0, hip_px: 255.0, waist_px: 252.0, chest_px: 265.0, thigh_px: 241.0, calf_px: 243.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0018, "shoulder_width_sd": 0.0025, "hip_cy_sd": 0.0026} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in back turns, clothed (shorts); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 450/450 pose-detected frames, right knee 450/450.

## Blender / gameplay lessons (only what is visible)
- Casual living-room dance with hair/head swing on forward bends — a reference for hair-swing timing with head movement, NOT a walk or a poke reference.
- Full body in frame, front view for most of the clip — a usable full-body dance reference at this batch's scale.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
