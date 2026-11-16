# Video 98 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1LufuqBzKZ/
- Canonical reel: https://www.facebook.com/reel/1647423987394831
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Actual pixels 576x1024, NOT the 720P label FDown showed. Tracker ran on the original H.264 file. This link was also one of the two links Jay re-sent on 2026-11-03 as a video-study addition; it is the same video 98, not an extra video.

## File (verified)
- v98.mp4 — 1298635 B, H.264, 576×1024, 30.0 fps, 10.774059 s, 319 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `d1271fe4b5ac45be1b70080bcbac57cc706f6f5af11748655baaf0c9130271a4`
- Tracker: track98.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v98.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman with long bright red hair, in a grey crop top and brown shorts, dancing and posing in a room — hands on her hair/head, hip movement, front view throughout. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 319)
- Pose, 33 landmarks: v98_pose.csv — **319/319**
- Face mesh, 478 landmarks: v98_face_mesh.csv — **307/319**
- Face blendshapes, 52 categories: v98_face_blendshapes.csv — **307/319**
- Eyes/lips derived table: v98_eyes_lips.csv — **307/319**
- Hands, 2×21: v98_hands.csv — **235/319** frames with at least one hand
- Silhouette + body parameters: v98_body_params.csv — **319/319** rows; segmentation present on 319 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 319/319 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.3643, "hip_width_pose_norm_median": 0.2642, "hip_cx_median": 0.5775, "hip_cy_median": 0.8813, "hip_cx_range": [0.5004, 0.7236], "hip_cy_range": [0.8482, 0.9282]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 340.0, hip_px: 302.0, waist_px: 283.0, chest_px: 276.0, thigh_px: 326.0, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0031, "shoulder_width_sd": 0.0049, "hip_cy_sd": 0.003} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Back view NOT VISIBLE in the frame checks (front view only), so no back-view figure is claimed; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 121/319 pose-detected frames, right knee 81/319.

## Blender / gameplay lessons (only what is visible)
- Front-view dance with hands-in-hair arm pose and hip sway — a reference for hands-on-hair posing with hip movement, NOT a walk or a poke reference.
- Arms are up on the head for much of the clip, so hand tracking is limited while the arms are raised — use the pose track, not the hands, for the arm pose.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
