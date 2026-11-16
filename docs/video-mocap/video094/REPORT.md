# Video 94 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1FHisv1PVp/
- Canonical reel: https://www.facebook.com/reel/4504925726392306
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Tracker ran on the original H.264 file (no working copy needed).

## File (verified)
- v94.mp4 — 1113814 B, H.264, 720×1280, 30.0 fps, 7.801905 s, 230 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `5e75cadd7e920181d51fba55d21e782de350ce6a003e3243bc6cef722824a292`
- Tracker: track94.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v94.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
One woman with a long braid, cow-ear headband and cow face paint/filter, in a black tank top and white pants, dancing in a living room near stairs — arms out, head movements, stepping. Clothed throughout; no other person.

## Tracks (every frame at source fps; counts are detected frames out of 230)
- Pose, 33 landmarks: v94_pose.csv — **229/230**
- Face mesh, 478 landmarks: v94_face_mesh.csv — **44/230**
- Face blendshapes, 52 categories: v94_face_blendshapes.csv — **44/230**
- Eyes/lips derived table: v94_eyes_lips.csv — **44/230**
- Hands, 2×21: v94_hands.csv — **188/230** frames with at least one hand
- Silhouette + body parameters: v94_body_params.csv — **230/230** rows; segmentation present on 230 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 229/229 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2077, "hip_width_pose_norm_median": 0.1393, "hip_cx_median": 0.6052, "hip_cy_median": 0.7458, "hip_cx_range": [0.4577, 0.7905], "hip_cy_range": [0.7296, 1.0101]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 191.0, hip_px: 272.0, waist_px: 246.0, chest_px: 237.0, thigh_px: 242.0, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0056, "shoulder_width_sd": 0.0115, "hip_cy_sd": 0.0024} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Back view NOT VISIBLE in the frame checks (front/side dance only), so no back-view figure is claimed; no 3D depth claimed.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 155/229 pose-detected frames, right knee 141/229.

## Blender / gameplay lessons (only what is visible)
- Playful costume dance with wide arm poses and head movement — a reference for wide-arm dance posing, NOT a walk or a poke reference.
- Face paint/filter may reduce face-track reliability — check the face frame count before using this clip as a face reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
