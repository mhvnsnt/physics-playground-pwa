# Video 7 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/19mM1N9zJU/
- Canonical reel: https://www.facebook.com/reel/1264619046745775
- Owner/caption: Calypsodreamsss / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v007.mp4 — 1563860 B, H.264, 720x1280, 30 fps, 9.8 s, 294 frames (ffprobe + tracker rows).
- SHA-256: `af298b20759f10f1cc84d661fa2b3490947e505e8456862a5be6b2fca4bb9e16`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track007.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v007.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman dancing and posing facing the camera in a bedroom (bed, shoe shelf, leopard-print curtain), wearing a dark lace snakeskin-pattern long-sleeve bodysuit, barefoot. Upright and full-body for most of the clip. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v007_pose.csv — **294/294**
- Face mesh, 478 landmarks: v007_face_mesh.csv — **0/294**
- Face blendshapes, 52 categories: v007_face_blendshapes.csv — **0/294**
- Eyes/lips derived table: v007_eyes_lips.csv — **0/294**
- Hands, 2x21: v007_hands.csv — **289/294** frames with at least one hand (297 hand instances total)
- Silhouette + body parameters: v007_body_params.csv — **294** rows, segmentation on 294 frames

## Body parameters (honesty rules)
- Filter: Upright, frontal, full-body; standard upright filter applies. Upright frames (hip below shoulders in image coords) 294/294 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.1681, "hip_width_pose_norm_median": 0.1137, "hip_cx_median": 0.461, "hip_cy_median": 0.6182, "hip_cx_range": [0.3933, 0.4735], "hip_cy_range": [0.6069, 0.6365]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 181.0, "hip_width_mask_px": 220.5, "waist_width_mask_px": 258.0, "chest_width_mask_px": 259.0, "thigh_width_mask_px": 188.0, "calf_width_mask_px": 154.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0018, "shoulder_width_sd": 0.0022, "hip_cy_sd": 0.0044} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, frontal view for most of the clip; rear profile NOT MEASURED; no 3D depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Upright dance arm movement and hip sway facing the camera — usable dance-motion reference.
- Face layer is absent in this track (0/294 face frames — face too small/distant in frame for the detector); expression data must come from another source.
- No poke/press/contact appears — teaches no dent or press timing.
- Pose widths are 2D projection spans, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
