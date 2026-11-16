# Video 16 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1M4fDqKGX6/
- Canonical reel: https://www.facebook.com/reel/1040538555493062
- Owner/caption: unknown (not in failed-list record; not invented) / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v016.mp4 — 10676892 B, H.264, 720x1280, 30 fps, 71.909 s (ffprobe), 2154 frames (tracker rows).
- SHA-256: `7b4863d4d7ef48bdd89e39d9f3029592be3351967586516f3723a7a1d0ebfd64`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track016.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v016.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman posing and dancing indoors in a loose grey t-shirt dress, seen mostly from the side/back, turning her face toward the camera at times. On-screen text reads 'THAT ONE T-SHIRT YOU PUT ON WHEN YOU FIN...'. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v016_pose.csv — **2154/2154**
- Face mesh, 478 landmarks: v016_face_mesh.csv — **1961/2154**
- Face blendshapes, 52 categories: v016_face_blendshapes.csv — **1961/2154**
- Eyes/lips derived table: v016_eyes_lips.csv — **1961/2154**
- Hands, 2x21: v016_hands.csv — **251/2154** frames with at least one hand (256 hand instances total)
- Silhouette + body parameters: v016_body_params.csv — **2154** rows, segmentation on 2154 frames

## Body parameters (honesty rules)
- Filter: Upright, mostly side/back view; upright filter applies, with face intermittent. Upright frames (hip below shoulders in image coords) 2154/2154 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2379, "hip_width_pose_norm_median": 0.1713, "hip_cx_median": 0.4938, "hip_cy_median": 0.6735, "hip_cx_range": [0.3389, 0.6795], "hip_cy_range": [0.6138, 0.8941]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 252.0, "hip_width_mask_px": 329.0, "waist_width_mask_px": 320.0, "chest_width_mask_px": 337.0, "thigh_width_mask_px": 317.0, "calf_width_mask_px": 147.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0142, "shoulder_width_sd": 0.0197, "hip_cy_sd": 0.0115} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed under a loose dress, side/back view; NOT MEASURED as 3D depth from 2D video; no depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Upright side/back posing and hip sway in a loose dress — a reference for dress drape and side-profile sway.
- Face is strong here (1961/2154 face frames — she turns to the camera often), so the face/eye/lip layer is well covered, unlike the face-down clips.
- No poke/press/contact appears — teaches no dent or press timing.
- Pose widths are 2D projection spans, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
