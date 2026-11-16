# Video 12 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/v/19hfbEfmLL/
- Canonical reel: https://www.facebook.com/reel/2034997660513504
- Owner/caption: Daphaney Ramera / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v012.mp4 — 14398645 B, H.264, 720x1280, 30 fps, 161.9 s (ffprobe), 4857 frames (tracker rows).
- SHA-256: `016484202f125ae4d4613ad027b0ff9bbb3e1e47461bd67ef7101bdae7aa00e8`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track012.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v012.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman on a pink mat indoors (living room, marble-look floor) doing an inverted pose: the clip opens with her setting the camera down close-up, then she holds a headstand/shoulder-stand with legs raised vertically, wearing a white long-sleeve top and white knee-high socks. Inverted for much of the long clip. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v012_pose.csv — **4780/4857**
- Face mesh, 478 landmarks: v012_face_mesh.csv — **94/4857**
- Face blendshapes, 52 categories: v012_face_blendshapes.csv — **94/4857**
- Eyes/lips derived table: v012_eyes_lips.csv — **94/4857**
- Hands, 2x21: v012_hands.csv — **880/4857** frames with at least one hand (1040 hand instances total)
- Silhouette + body parameters: v012_body_params.csv — **4857** rows, segmentation on 4857 frames

## Body parameters (honesty rules)
- Filter: Inverted (headstand/shoulder-stand); inverted-adapted filter — pose-detected frames used as-is, upright assumption reversed. Upright frames (hip below shoulders in image coords) 1140/4780 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2454, "hip_width_pose_norm_median": 0.158, "hip_cx_median": 0.4888, "hip_cy_median": 0.4172, "hip_cx_range": [0.0967, 1.3151], "hip_cy_range": [0.2437, 0.709]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 294.0, "hip_width_mask_px": 234.0, "waist_width_mask_px": 245.0, "chest_width_mask_px": 245.0, "thigh_width_mask_px": 281.0, "calf_width_mask_px": 241.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0195, "shoulder_width_sd": 0.033, "hip_cy_sd": 0.0074} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, inverted view; NOT MEASURED as 3D depth from 2D video; no depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Inverted balance pose with vertical leg line — a reference for headstand/inversion poses only, NOT a walk, dance, or poke reference.
- Inverted posture: the upright filter is invalid here (hips above shoulders is expected); widths are inverted-projection spans.
- Face appears on only 94/4857 frames (mostly the opening camera-setup); the inverted section carries almost no face data.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
