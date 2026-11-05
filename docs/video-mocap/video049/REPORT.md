# Video 49 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1CZhGjbJuu/
- Canonical reel: https://www.facebook.com/reel/2011705146085502
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Tracker ran on the original H.264 file (no working copy needed). On-screen handle @KAYMONROE is observed in the frames; no other owner/caption metadata was returned.

## File (verified)
- v49.mp4 — 2583999 B, H.264, 720×1280, 30.0 fps, 18.156599 s, 537 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `bae87cec2f1854054c529f0c3f14d22ebf8ae86d32bab53fa5ffa34a9fb09f89`
- Tracker: track49.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v49.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman in an orange bikini bottom and blue bikini top, leaning out of a car sunroof beside a lake, posing and moving to the camera in selfie style. Mostly back view, turning to face the camera. On-screen Instagram handle @KAYMONROE is visible in the frames. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 537)
- Pose, 33 landmarks: v49_pose.csv — **537/537**
- Face mesh, 478 landmarks: v49_face_mesh.csv — **536/537**
- Face blendshapes, 52 categories: v49_face_blendshapes.csv — **536/537**
- Eyes/lips derived table: v49_eyes_lips.csv — **536/537**
- Hands, 2×21: v49_hands.csv — **0/537** frames with at least one hand
- Silhouette + body parameters: v49_body_params.csv — **537/537** rows; segmentation present on 537 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 22/537 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2818, "hip_width_pose_norm_median": 0.1389, "hip_cx_median": 0.9838, "hip_cy_median": 0.429, "hip_cx_range": [0.7214, 2.043], "hip_cy_range": [0.329, 0.6666]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 682.0, hip_px: 201.0, waist_px: 414.0, chest_px: 460.0, thigh_px: None, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0153, "shoulder_width_sd": 0.0279, "hip_cy_sd": 0.0123} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in back view, clothed (swimwear); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 0/537 pose-detected frames, right knee 251/537.

## Blender / gameplay lessons (only what is visible)
- Leaning-out-of-sunroof posing and back-view hip movement in a selfie-held shot — a reference for leaning poses, NOT a walk or a poke reference.
- Selfie camera moves with the subject, so hip-centre movement mixes camera motion with body motion — do NOT read hip_cx/cy drift as pure body travel.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
