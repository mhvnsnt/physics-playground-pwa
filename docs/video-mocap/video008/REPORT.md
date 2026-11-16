# Video 8 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/14vT9bsKy1i/
- Canonical reel: https://www.facebook.com/reel/1396628965729038
- Owner/caption: Sasha Yogasha / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v008.mp4 — 3576254 B, H.264, 720x1280, 30 fps, 26.218 s (ffprobe), 781 frames (tracker rows).
- SHA-256: `35fbabb1ae8db6c242655b89355e21a11c7d6fafb8500ec9310a15059bcf1f66`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track008.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v008.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman doing a long yoga-style stretch on a mat indoors (window blinds, plant, wooden floor), wearing a white floral wrap. She holds an extended prone stretch, arms reaching forward, face down toward the mat. On-screen text carries a quote about letting people be who they want to be. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v008_pose.csv — **781/781**
- Face mesh, 478 landmarks: v008_face_mesh.csv — **0/781**
- Face blendshapes, 52 categories: v008_face_blendshapes.csv — **0/781**
- Eyes/lips derived table: v008_eyes_lips.csv — **0/781**
- Hands, 2x21: v008_hands.csv — **62/781** frames with at least one hand (64 hand instances total)
- Silhouette + body parameters: v008_body_params.csv — **781** rows, segmentation on 386 frames

## Body parameters (honesty rules)
- Filter: Horizontal (prone stretch, side profile); horizontal-adapted filter — pose-detected frames used as-is, no upright assumption. Upright frames (hip below shoulders in image coords) 308/781 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.0112, "hip_width_pose_norm_median": 0.0084, "hip_cx_median": 0.351, "hip_cy_median": 0.6066, "hip_cx_range": [0.3212, 0.448], "hip_cy_range": [0.5701, 0.633]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 103.5, "hip_width_mask_px": 125.0, "waist_width_mask_px": 105.0, "chest_width_mask_px": 101.0, "thigh_width_mask_px": 120.0, "calf_width_mask_px": 97.5}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0037, "shoulder_width_sd": 0.004, "hip_cy_sd": 0.0034} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, side profile in a prone stretch; lobe separation / crack line NOT VISIBLE as a separation line in side profile; no 3D depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Spine extension / prone stretch range of motion — a reference for stretch and floor poses, NOT a walk or a poke reference.
- Horizontal posture: the upright filter does not apply; widths are side-profile projection spans.
- Face is down/away, so the face layer must come from another source if face frames are near zero.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
