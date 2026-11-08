# Video 52 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/v/1DANcEqDz2/
- Canonical reel: https://www.facebook.com/reel/893416328381821
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Source codec is VP9 (720x1278, not exactly 720x1280). OpenCV read all 2154 frames from the original VP9 file, so NO H.264 working copy was made and tracking ran on the original v052.mp4.

## File (verified)
- v52.mp4 — 16323554 B, VP9, 720×1278, 29.997 fps, 71.808333 s, 2154 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `b11b859335e0cef22181deadf17c5d1d29c284f98b50b5e7bf19164af72aeded`
- Tracker: track52.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v52.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman with long curly hair, in a pink and black lingerie-style dress, dancing in what looks like a restaurant/bar interior, facing the camera with side and front views, arm and hand gestures, and turns. A music sticker is visible at the bottom of the frames. Clothed throughout; no other person in focus.

## Tracks (every frame at source fps; counts are detected frames out of 2154)
- Pose, 33 landmarks: v52_pose.csv — **2047/2154**
- Face mesh, 478 landmarks: v52_face_mesh.csv — **1276/2154**
- Face blendshapes, 52 categories: v52_face_blendshapes.csv — **1276/2154**
- Eyes/lips derived table: v52_eyes_lips.csv — **1276/2154**
- Hands, 2×21: v52_hands.csv — **1565/2154** frames with at least one hand
- Silhouette + body parameters: v52_body_params.csv — **2154/2154** rows; segmentation present on 2154 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 2047/2047 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.3146, "hip_width_pose_norm_median": 0.2051, "hip_cx_median": 0.4889, "hip_cy_median": 0.6771, "hip_cx_range": [0.2285, 1.3781], "hip_cy_range": [0.5044, 1.9443]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 327.0, hip_px: 366.0, waist_px: 326.0, chest_px: 366.0, thigh_px: 366.0, calf_px: 341.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0173, "shoulder_width_sd": 0.0237, "hip_cy_sd": 0.0087} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in side/back turns, clothed; any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 1671/2047 pose-detected frames, right knee 1582/2047.

## Blender / gameplay lessons (only what is visible)
- Front-facing dance with turns and arm/hand gestures in an indoor public space — a reference for front dance and turn transitions, NOT a walk or a poke reference.
- Full body is in frame for most of the clip, so this is a cleaner full-body dance reference than the close-camera clips in this batch.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
