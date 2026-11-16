# Video 11 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/18gvwTU3MU/
- Canonical reel: https://www.facebook.com/reel/1129657642937575
- Owner/caption: Melissa Coleman / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v011.mp4 — 1457459 B, H.264, 720x1280, 30 fps, 9.285 s (ffprobe), 275 frames (tracker rows).
- SHA-256: `687de31a7ae62e9a483abfd65063dd6bb9ccea73e66cc3b1ad7afa114a73826e`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track011.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v011.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a home gym (dumbbells, resistance bands, exercise balls, blue mat) doing bent-over dumbbell work, wearing a loose blue sweatshirt and light pants, barefoot. She looks toward the camera during the move. On-screen text reads 'WHEW'. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v011_pose.csv — **275/275**
- Face mesh, 478 landmarks: v011_face_mesh.csv — **0/275**
- Face blendshapes, 52 categories: v011_face_blendshapes.csv — **0/275**
- Eyes/lips derived table: v011_eyes_lips.csv — **0/275**
- Hands, 2x21: v011_hands.csv — **275/275** frames with at least one hand (495 hand instances total)
- Silhouette + body parameters: v011_body_params.csv — **275** rows, segmentation on 275 frames

## Body parameters (honesty rules)
- Filter: Bent-over (neither fully upright nor horizontal); filter adapted — pose-detected frames used as-is, hip/shoulder vertical order not assumed. Upright frames (hip below shoulders in image coords) 0/275 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2143, "hip_width_pose_norm_median": 0.1316, "hip_cx_median": 0.4628, "hip_cy_median": 0.5018, "hip_cx_range": [0.2481, 0.6439], "hip_cy_range": [0.4596, 0.5921]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 346.0, "hip_width_mask_px": 250.0, "waist_width_mask_px": 288.0, "chest_width_mask_px": 307.0, "thigh_width_mask_px": 304.0, "calf_width_mask_px": 361.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0105, "shoulder_width_sd": 0.0185, "hip_cy_sd": 0.0099} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, bent-over rear/side view at times; NOT MEASURED as 3D depth from 2D video; no depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Bent-over hip-hinge posture with arm reach to a dumbbell — a reference for bent-over exercise poses.
- Face layer is absent in this track (0/275 face frames — face angled/small in frame for the detector); expression data must come from another source.
- No poke/press/contact appears — teaches no dent or press timing.
- Pose widths are 2D projection spans in a bent-over posture, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
