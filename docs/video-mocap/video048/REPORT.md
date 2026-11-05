# Video 48 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1LReJP36n6/
- Canonical reel: https://www.facebook.com/reel/2576833822705709
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- 360P only — the only direct download FDown offered for this video; recorded plainly. Tracker ran on the original H.264 file (no working copy needed).

## File (verified)
- v48.mp4 — 1732557 B, H.264, 360×640, 29.986 fps, 46.553152 s, 1393 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `1bb6091e916c134809c98b7eb926bbb6773f8504abb49f88a72cee58b1493258`
- Tracker: track48.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v48.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman with red curly hair, in a white T-shirt and light-coloured underwear, dancing in a bedroom with purple LED strip lights. Mostly back view with hip/shake movement, turning to face the camera smiling at the start and end. Clothed throughout; no other person; camera is very close for much of the clip.

## Tracks (every frame at source fps; counts are detected frames out of 1393)
- Pose, 33 landmarks: v48_pose.csv — **990/1393**
- Face mesh, 478 landmarks: v48_face_mesh.csv — **710/1393**
- Face blendshapes, 52 categories: v48_face_blendshapes.csv — **710/1393**
- Eyes/lips derived table: v48_eyes_lips.csv — **710/1393**
- Hands, 2×21: v48_hands.csv — **330/1393** frames with at least one hand
- Silhouette + body parameters: v48_body_params.csv — **1393/1393** rows; segmentation present on 1393 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 945/990 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.5669, "hip_width_pose_norm_median": 0.3396, "hip_cx_median": 0.4789, "hip_cy_median": 0.8342, "hip_cx_range": [-1.068, 0.9543], "hip_cy_range": [-1.0752, 1.7022]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 274.0, hip_px: 288.0, waist_px: 261.0, chest_px: 274.0, thigh_px: 327.5, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0478, "shoulder_width_sd": 0.0645, "hip_cy_sd": 0.0454} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in back view, clothed (underwear); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 263/990 pose-detected frames, right knee 110/990.

## Blender / gameplay lessons (only what is visible)
- Back-view hip/shake dance timing and turn-to-camera transitions — a reference for hip dance movement, NOT a walk or a poke reference.
- Close camera means pose landmarks run out of frame at times (hip ranges include out-of-frame values) — do NOT use this clip as a clean full-body reference or as body measurements.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
