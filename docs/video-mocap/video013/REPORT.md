# Video 13 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1A1pWrfqoM/
- Canonical reel: https://www.facebook.com/reel/1510582674212967
- Owner/caption: Daphaney Ramera / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v013.mp4 — 7914767 B, H.264, 720x1280, 30 fps, 43.967 s (ffprobe), 1319 frames (tracker rows).
- SHA-256: `4248ab0f02db41d3a2e725bd7f4e6f9febffab40f2898f3123e80b63ee336ba7`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track013.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v013.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
Close rear view of one woman dancing indoors, wearing a white tank top, with a towel wrapped on her head. The camera stays close behind her for most of the clip, so framing is tight and partial. Clothed throughout, single subject.

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v013_pose.csv — **1218/1319**
- Face mesh, 478 landmarks: v013_face_mesh.csv — **65/1319**
- Face blendshapes, 52 categories: v013_face_blendshapes.csv — **65/1319**
- Eyes/lips derived table: v013_eyes_lips.csv — **65/1319**
- Hands, 2x21: v013_hands.csv — **669/1319** frames with at least one hand (943 hand instances total)
- Silhouette + body parameters: v013_body_params.csv — **1319** rows, segmentation on 1319 frames

## Body parameters (honesty rules)
- Filter: Close rear view, upright dancing; partial-body frames common — filter adapted to detected landmarks only. Upright frames (hip below shoulders in image coords) 984/1218 pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.3802, "hip_width_pose_norm_median": 0.2474, "hip_cx_median": 0.5008, "hip_cy_median": 0.6411, "hip_cx_range": [-0.1671, 0.7126], "hip_cy_range": [-0.4108, 0.7914]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {"shoulder_width_mask_px": 457.0, "hip_width_mask_px": 622.0, "waist_width_mask_px": 581.0, "chest_width_mask_px": 587.0, "thigh_width_mask_px": 676.0, "calf_width_mask_px": 583.0}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0646, "shoulder_width_sd": 0.0983, "hip_cy_sd": 0.0843} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Clothed, close rear view; lobe separation / crack line NOT MEASURED as 3D depth from 2D video; no depth claimed.
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
- Rear-view hip movement in a close dance framing — a reference for rear dance motion only.
- Close framing means legs and face are often out of frame; only frames with detected landmarks carry data, and no frontal measurements can be taken.
- No poke/press/contact appears — teaches no dent or press timing.
- Pose widths are close-projection spans, NOT anatomical widths.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
