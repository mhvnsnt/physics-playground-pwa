# Video 57 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1A7RyNaJjK/
- Canonical reel: https://www.facebook.com/reel/683417310993857
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Actual pixels 576x1024, NOT the 720P label FDown showed. Tracker ran on the original H.264 file.

## File (verified)
- v57.mp4 — 1415773 B, H.264, 576×1024, 30.0 fps, 8.634966 s, 255 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `8cca4d523bb5c32410f87d934d19fe29f36e514e47e024bc55eedbded67352c0`
- Tracker: track57.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v57.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman with long dark hair and a tattooed arm, in a black and white bodysuit, dancing and posing indoors by a window, crouching and raising her arms. The footage has a strong green tint/filter, so her skin appears green in the frames — that is a colour filter, not claimed as body paint. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 255)
- Pose, 33 landmarks: v57_pose.csv — **236/255**
- Face mesh, 478 landmarks: v57_face_mesh.csv — **0/255**
- Face blendshapes, 52 categories: v57_face_blendshapes.csv — **0/255**
- Eyes/lips derived table: v57_eyes_lips.csv — **0/255**
- Hands, 2×21: v57_hands.csv — **0/255** frames with at least one hand
- Silhouette + body parameters: v57_body_params.csv — **255/255** rows; segmentation present on 255 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 228/236 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.1109, "hip_width_pose_norm_median": 0.0725, "hip_cx_median": 0.4739, "hip_cy_median": 0.8472, "hip_cx_range": [0.4017, 0.5482], "hip_cy_range": [0.4583, 0.9091]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 250.0, hip_px: 267.0, waist_px: 266.5, chest_px: 260.5, thigh_px: None, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0168, "shoulder_width_sd": 0.0236, "hip_cy_sd": 0.0132} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in back/side turns, clothed (bodysuit); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 12/236 pose-detected frames, right knee 219/236.

## Blender / gameplay lessons (only what is visible)
- Crouch-to-stand posing and arm-raise dance movement — a reference for crouch poses and arm timing, NOT a walk or a poke reference.
- Green colour filter means skin/texture colour in this clip is NOT a usable colour reference for a model.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
