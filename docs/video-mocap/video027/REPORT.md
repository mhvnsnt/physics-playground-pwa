# Video 27 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1D9z6qB5dH/
- Canonical reel: https://www.facebook.com/reel/1087746660515924
- Owner/caption: unknown (not in failed-list record; not invented) / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v027.mp4 — 2064778 B, H.264, 720x1280, 30 fps, 9.2 s (ffprobe), 276 frames (tracker rows).
- SHA-256: `a01cfa3a43929679b80a97a9e08112323650a553dfd75860ea4227aca142505a`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track027.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v027.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman dancing facing the camera in a doorway indoors, wearing a green cheerleader-style top and skirt with red/yellow trim, long braided reddish hair. The skirt flares with her movement. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v027_pose.csv — **276/276**
- Face mesh, 478 landmarks: v027_face_mesh.csv — **273/276**
- Face blendshapes, 52 categories: v027_face_blendshapes.csv — **273/276**
- Eyes/lips derived table: v027_eyes_lips.csv — **273/276**
- Hands, 2x21: v027_hands.csv — **197/276** frames with at least one hand (340 hand instances total)
- Silhouette + body parameters: v027_body_params.csv — **276** rows, segmentation on 276 frames

## Body parameters (honesty rules)
- Filter: Upright, frontal, full-body; standard upright filter applies. Upright frames (hip below shoulders in image coords) 276/276 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.3008, "hip_width_pose_norm_median": 0.2351, "hip_cx_median": 0.4295, "hip_cy_median": 0.7157, "hip_cx_range": [0.374, 0.5558], "hip_cy_range": [0.6407, 0.7348]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 289.0, "hip_width_mask_px": 411.0, "waist_width_mask_px": 315.5, "chest_width_mask_px": 313.5, "thigh_width_mask_px": 374.5}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0074, "shoulder_width_sd": 0.0138, "hip_cy_sd": 0.008} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, frontal view; rear profile NOT MEASURED; no 3D depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Upright frontal dance with skirt flare — a reference for dance motion plus skirt secondary motion.
- Face is near-full here (273/276 face frames — frontal throughout), so the face/eye/lip layer is well covered.
- No poke/press/contact appears — teaches no dent or press timing.
- Pose widths are 2D projection spans, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
