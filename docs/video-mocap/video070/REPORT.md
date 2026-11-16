# Video 70 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1Ch58rrL6r/
- Canonical reel: https://www.facebook.com/reel/1130322939383143
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Actual pixels 480x992, NOT the 720P label FDown showed. Tracker ran on the original H.264 file.

## File (verified)
- v70.mp4 — 654067 B, H.264, 480×992, 30.0 fps, 8.822177 s, 259 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `7c2f1174df713d9e705193263f3c6697d01ad9b63409d6f58e792f7737cb22fa`
- Tracker: track70.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v70.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman in a white crop top and blue mini skirt, standing in a room with her hands on her head/hair, swaying her hips with small movements. Front view throughout; the five frame checks look very similar because the movement is subtle. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 259)
- Pose, 33 landmarks: v70_pose.csv — **259/259**
- Face mesh, 478 landmarks: v70_face_mesh.csv — **259/259**
- Face blendshapes, 52 categories: v70_face_blendshapes.csv — **259/259**
- Eyes/lips derived table: v70_eyes_lips.csv — **259/259**
- Hands, 2×21: v70_hands.csv — **187/259** frames with at least one hand
- Silhouette + body parameters: v70_body_params.csv — **259/259** rows; segmentation present on 259 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 259/259 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.4222, "hip_width_pose_norm_median": 0.314, "hip_cx_median": 0.5119, "hip_cy_median": 0.6421, "hip_cx_range": [0.4939, 0.5272], "hip_cy_range": [0.6324, 0.6499]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 342.0, hip_px: 296.0, waist_px: 217.0, chest_px: 208.0, thigh_px: 317.0, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0005, "shoulder_width_sd": 0.0014, "hip_cy_sd": 0.0006} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in front view only as clothed hips; back view NOT VISIBLE in the frame checks, so no back-view figure is claimed; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 118/259 pose-detected frames, right knee 61/259.

## Blender / gameplay lessons (only what is visible)
- Low-amplitude hip sway with hands-on-head arm pose — a reference for subtle idle sway, NOT a vigorous dance, NOT a walk or a poke reference.
- Because movement is small, this clip is better for idle/sway timing than for large dance motion; do NOT stretch its small hip movement into a big dance.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
