# Video 26 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1B8cTft2Ee/
- Canonical reel: https://www.facebook.com/reel/1417578293571570
- Owner/caption: unknown (not in failed-list record; not invented) / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v026.mp4 — 5762613 B, H.264, 576x1024, 30 fps, 27.585 s (ffprobe), 823 frames (tracker rows).
- SHA-256: `4cce5f60c8c822d962cf1a5d64fc97ffc5e2674e457f20a70a0aebfd84ed7bc3`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track026.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v026.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
GROUP VIDEO — two women dancing indoors (wooden floor, doorway, bottled water packs). Front/lead woman in a black top and patterned pants dances facing the camera; a second woman with red hair, light blue top and pink pants, dances behind her. The tracker runs one pose only, so ONLY the lead woman is tracked — the second woman's motion is NOT in the CSVs. Clothed throughout.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v026_pose.csv — **812/823**
- Face mesh, 478 landmarks: v026_face_mesh.csv — **38/823**
- Face blendshapes, 52 categories: v026_face_blendshapes.csv — **38/823**
- Eyes/lips derived table: v026_eyes_lips.csv — **38/823**
- Hands, 2x21: v026_hands.csv — **438/823** frames with at least one hand (548 hand instances total)
- Silhouette + body parameters: v026_body_params.csv — **823** rows, segmentation on 823 frames

## Body parameters (honesty rules)
- Filter: Upright group dance, frontal; lead-subject-only filter (num_poses=1). Upright frames (hip below shoulders in image coords) 812/812 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.1653, "hip_width_pose_norm_median": 0.1132, "hip_cx_median": 0.354, "hip_cy_median": 0.6227, "hip_cx_range": [0.1739, 0.8337], "hip_cy_range": [0.5327, 0.7449]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 377.0, "hip_width_mask_px": 347.0, "waist_width_mask_px": 385.0, "chest_width_mask_px": 392.0, "thigh_width_mask_px": 336.0, "calf_width_mask_px": 236.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0203, "shoulder_width_sd": 0.0357, "hip_cy_sd": 0.02} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Lead subject clothed, frontal view; second subject not tracked; NOT MEASURED as 3D depth from 2D video.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Lead-subject-only group dance: use these CSVs for the front woman's dance motion only; never read them as two-person interaction data.
- The second woman will confuse single-pose tracking when she crosses in front; treat frames where the lead is occluded as unreliable.
- No poke/press/contact appears — teaches no dent or press timing.
- Pose widths are 2D projection spans, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
