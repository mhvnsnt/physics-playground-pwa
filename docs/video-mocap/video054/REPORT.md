# Video 54 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1DfGBXvD34/
- Canonical reel: https://www.facebook.com/reel/2545098445947587
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Downloaded once only — the source list noted a duplicate row for video 54 (same link/error in two result files); it is counted once in this batch. Tracker ran on the original H.264 file.

## File (verified)
- v54.mp4 — 2015851 B, H.264, 720×1280, 30.0 fps, 15.138005 s, 450 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `8c30de84b378e97f046524685cd9879ed9623ad3b8a52f228e1b826a1015031f`
- Tracker: track54.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v54.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman in light-coloured swimwear, bent forward at the waist with hands on the floor in a hallway in front of a blue door and brick wall, moving her hips. Wide shot — the subject is small in the frame. A TikTok watermark is visible but its handle is not legible in the frame checks, so no handle is claimed. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 450)
- Pose, 33 landmarks: v54_pose.csv — **448/450**
- Face mesh, 478 landmarks: v54_face_mesh.csv — **0/450**
- Face blendshapes, 52 categories: v54_face_blendshapes.csv — **0/450**
- Eyes/lips derived table: v54_eyes_lips.csv — **0/450**
- Hands, 2×21: v54_hands.csv — **48/450** frames with at least one hand
- Silhouette + body parameters: v54_body_params.csv — **450/450** rows; segmentation present on 450 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 28/448 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2125, "hip_width_pose_norm_median": 0.1172, "hip_cx_median": 0.5613, "hip_cy_median": 0.7316, "hip_cx_range": [0.4968, 0.6033], "hip_cy_range": [0.6578, 0.8321]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 227.0, hip_px: 171.5, waist_px: 194.0, chest_px: 201.0, thigh_px: 196.0, calf_px: 322.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0034, "shoulder_width_sd": 0.0063, "hip_cy_sd": 0.0036} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in bent-forward back view, clothed (swimwear); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 75/448 pose-detected frames, right knee 253/448.

## Blender / gameplay lessons (only what is visible)
- Bent-forward hip movement in a wide hallway shot — a reference for bent-forward hip motion, NOT a walk or a poke reference.
- Subject is small in the frame, so pose resolution is low — do NOT use this clip for fine detail (hands, face, small joints).
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
