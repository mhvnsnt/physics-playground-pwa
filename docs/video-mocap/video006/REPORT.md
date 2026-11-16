# Video 6 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/19cRHmRgeg/
- Canonical reel: https://www.facebook.com/reel/1590163615644842
- Owner/caption: Daphaney Ramera / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v006.mp4 — 6271613 B, H.264, 720x1280, 30 fps, 64.0 s, 1920 frames (ffprobe + tracker rows).
- SHA-256: `768b7eb2f13ed10d193b537b0e1b19d26e2ec63778b349b9f8fea751345a64f3`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track006.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v006.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman dancing in a gym/studio (GTX sign, exercise mat on a wooden floor), orange t-shirt and white knee-high socks. The camera sits low on the floor: the clip opens on a close leg/thigh framing, moves to full-body dancing mid-clip, and ends with her kneeling as an Instagram outro (@DAPHANEYGOD) fades in. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v006_pose.csv — **1874/1920**
- Face mesh, 478 landmarks: v006_face_mesh.csv — **3/1920**
- Face blendshapes, 52 categories: v006_face_blendshapes.csv — **3/1920**
- Eyes/lips derived table: v006_eyes_lips.csv — **3/1920**
- Hands, 2x21: v006_hands.csv — **18/1920** frames with at least one hand (18 hand instances total)
- Silhouette + body parameters: v006_body_params.csv — **1920** rows, segmentation on 1920 frames

## Body parameters (honesty rules)
- Filter: Mostly upright dancing, with a low camera and close framing at the start; upright filter applies to full-body frames, close frames are partial-body. Upright frames (hip below shoulders in image coords) 1411/1874 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.1437, "hip_width_pose_norm_median": 0.0935, "hip_cx_median": 0.1211, "hip_cy_median": 0.4482, "hip_cx_range": [-0.9945, 0.5287], "hip_cy_range": [-0.2287, 0.8553]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 149.0, "hip_width_mask_px": 155.0, "waist_width_mask_px": 147.0, "chest_width_mask_px": 148.0, "thigh_width_mask_px": 155.0, "calf_width_mask_px": 121.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.018, "shoulder_width_sd": 0.0256, "hip_cy_sd": 0.0401} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, visible in some full-body frames; lobe separation / crack line NOT MEASURED as 3D depth from 2D video; no depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Low-angle dance footwork and weight shift in a gym setting — a reference for dance idle/movement, not a walk cycle.
- Close leg framing on early frames limits full-body pose there; only full-body frames carry usable whole-body data.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Pose widths are 2D projection spans, NOT anatomical widths; do not use them as body measurements.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
