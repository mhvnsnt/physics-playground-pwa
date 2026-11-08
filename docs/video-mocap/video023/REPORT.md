# Video 23 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1EECR6gXxE/
- Canonical reel: https://www.facebook.com/reel/1406876701350483
- Owner/caption: unknown (not in failed-list record; not invented) / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v023.mp4 — 1222843 B, H.264, 720x1280, 24.063 fps, 12.758 s (ffprobe), 307 frames (tracker rows).
- SHA-256: `b4005c15b998d5ef1e7773a7cc698d7dab29f032c3402a17d349220907e0b3f5`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track023.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v023.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman doing a standing leg stretch in a doorway indoors, wearing a white top and dark patterned pants: one leg raised high against the door frame while she holds the frame for balance. The picture itself is letterboxed with black bars top and bottom. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v023_pose.csv — **307/307**
- Face mesh, 478 landmarks: v023_face_mesh.csv — **0/307**
- Face blendshapes, 52 categories: v023_face_blendshapes.csv — **0/307**
- Eyes/lips derived table: v023_eyes_lips.csv — **0/307**
- Hands, 2x21: v023_hands.csv — **202/307** frames with at least one hand (233 hand instances total)
- Silhouette + body parameters: v023_body_params.csv — **307** rows, segmentation on 307 frames

## Body parameters (honesty rules)
- Filter: Upright standing stretch, side view; upright filter applies to the standing leg frames. Upright frames (hip below shoulders in image coords) 307/307 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.0362, "hip_width_pose_norm_median": 0.0151, "hip_cx_median": 0.4705, "hip_cy_median": 0.5952, "hip_cx_range": [0.3878, 0.5266], "hip_cy_range": [0.5812, 0.621]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 219.0, "hip_width_mask_px": 149.0, "waist_width_mask_px": 188.0, "chest_width_mask_px": 192.0, "thigh_width_mask_px": 145.0, "calf_width_mask_px": 134.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0075, "shoulder_width_sd": 0.0098, "hip_cy_sd": 0.0044} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, side/back view during the stretch; NOT MEASURED as 3D depth from 2D video; no depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Single-leg balance with a high raised leg against a support — a reference for standing-split / high leg-raise stretch range.
- Her own hand on the door frame is support contact, NOT a poke or press on another person — teaches no poke timing.
- Letterbox bars shrink the usable picture area; landmark rows are still valid but silhouette rows include the bars' edges as background.
- Pose widths are 2D projection spans, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
