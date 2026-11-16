# Video 17 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/18pz6pA87D/
- Canonical reel: https://www.facebook.com/reel/1782113012955625
- Owner/caption: unknown (not in failed-list record; not invented) / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v017.mp4 — 5279345 B, H.264, 720x1280, 30 fps, 57.967 s (ffprobe), 1739 frames (tracker rows).
- SHA-256: `9f1fa5d93aae7dfc5687b250175b9f1a9f660ff1a0430ee9d6ae61c2aeb`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track017.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v017.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman on the floor indoors (tiled floor, window with curtains) in a hands-and-knees / crouched stretch, head down, back to the camera, wearing a tan top. She holds and shifts a low crouched position. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v017_pose.csv — **1730/1739**
- Face mesh, 478 landmarks: v017_face_mesh.csv — **184/1739**
- Face blendshapes, 52 categories: v017_face_blendshapes.csv — **184/1739**
- Eyes/lips derived table: v017_eyes_lips.csv — **184/1739**
- Hands, 2x21: v017_hands.csv — **1035/1739** frames with at least one hand (1201 hand instances total)
- Silhouette + body parameters: v017_body_params.csv — **1739** rows, segmentation on 1739 frames

## Body parameters (honesty rules)
- Filter: Horizontal/crouched (hands-and-knees); horizontal-adapted filter — pose-detected frames used as-is. Upright frames (hip below shoulders in image coords) 372/1730 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.3217, "hip_width_pose_norm_median": 0.1889, "hip_cx_median": 0.5314, "hip_cy_median": 0.4369, "hip_cx_range": [0.2438, 0.6921], "hip_cy_range": [0.1537, 0.6762]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 401.0, "hip_width_mask_px": 376.0, "waist_width_mask_px": 388.0, "chest_width_mask_px": 392.0, "thigh_width_mask_px": 439.0, "calf_width_mask_px": 515.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0197, "shoulder_width_sd": 0.0299, "hip_cy_sd": 0.0098} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, rear view in a crouched position; lobe separation / crack line NOT MEASURED as 3D depth from 2D video; no depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Hands-and-knees / crouched floor range of motion — a reference for quadruped and floor poses, NOT a walk or a poke reference.
- Horizontal/crouched posture: the upright filter does not apply; widths are projection spans.
- Face is thin here (184/1739 face frames — head mostly down, with occasional turns); expression data mostly needs another source.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
