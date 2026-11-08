# Video 29 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1DfwBbEQtn/
- Canonical reel: not recorded in failed-list entry
- Owner/caption: unknown (not in failed-list record; not invented) / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v029.mp4 — 1726300 B, H.264, 720x1280, 30 fps, 8.846 s (ffprobe), 265 frames (tracker rows).
- SHA-256: `3352f5027515c491ed40cd6f1905afb3f5a692ff8dee0080eadf444fae537c6d`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track029.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v029.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a bathroom (shower curtain, plant, wall art) talking and gesturing to the camera, wearing a white tank top. On-screen text reads 'Dear Millennials, How's your mental health? (GIFs only)'. Upper body and face fill the frame; lower body is mostly out of frame. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v029_pose.csv — **255/265**
- Face mesh, 478 landmarks: v029_face_mesh.csv — **225/265**
- Face blendshapes, 52 categories: v029_face_blendshapes.csv — **225/265**
- Eyes/lips derived table: v029_eyes_lips.csv — **225/265**
- Hands, 2x21: v029_hands.csv — **250/265** frames with at least one hand (328 hand instances total)
- Silhouette + body parameters: v029_body_params.csv — **265** rows, segmentation on 262 frames

## Body parameters (honesty rules)
- Filter: Upright upper-body, frontal; partial-body (upper only) — filter adapted to detected landmarks only. Upright frames (hip below shoulders in image coords) 255/255 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.4315, "hip_width_pose_norm_median": 0.3054, "hip_cx_median": 0.5148, "hip_cy_median": 0.8878, "hip_cx_range": [0.2293, 0.9945], "hip_cy_range": [0.6363, 0.9231]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 439.0, "hip_width_mask_px": 445.5, "waist_width_mask_px": 331.0, "chest_width_mask_px": 344.0, "thigh_width_mask_px": 449.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0147, "shoulder_width_sd": 0.0236, "hip_cy_sd": 0.0157} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: NOT VISIBLE (lower body out of frame); NOT MEASURED.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Upper-body talking gestures with a strong frontal face (225/265 face frames) — the face/lip layer is well covered and is the main value here.
- Lower body is out of frame, so no full-body measurements or leg motion can be taken from this clip.
- No poke/press/contact appears — teaches no dent or press timing.
- Pose widths are upper-body projection spans, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
