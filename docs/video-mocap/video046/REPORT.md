# Video 046 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1FFTZLSoQA/
- Canonical reel: https://www.facebook.com/reel/865640553077419
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (cannot_parse_data; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v046.mp4 — 3,235,391 B, VP9, 1080×1920, 30 fps, 6.9 s (ffprobe), 207 frames tracked (OpenCV read).
- SHA-256: `a59892a9e6aa99acfee5348e40e032556d37550ec42fe3d9198d1833c845a81e`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track046.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman with reddish curly hair in a red tank top and black shorts, indoors by a white door, with on-screen text 'When you know who's behind them fake pages'. First half: a face close-up to camera, lip-syncing with changing expressions. Second half: she turns and bends over with her back to the camera. Single subject, very close framing throughout (1080x1920).

## Tracks (every frame at source fps; counts are detected frames out of 207)
- Pose, 33 landmarks: v046_pose.csv — **200/207**
- Face mesh, 478 landmarks: v046_face_mesh.csv — **112/207**
- Face blendshapes, 52 categories: v046_face_blendshapes.csv — **112/207**
- Eyes/lips derived table: v046_eyes_lips.csv — **112/207**
- Hands, 2×21: v046_hands.csv — **69/207** frames with at least one hand (2 with both hands)
- Silhouette + body parameters: v046_body_params.csv — **207/207** rows (207 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 139/207 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.7643, hip width 0.5725 (upright filter); hip centre median (all pose frames) cx 0.6334, cy 1.1772, cx range [0.1801, 0.7868], cy range [0.6639, 1.6158]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 978.5, hip_px: 882.0, waist_px: 911.5, chest_px: 919.0, thigh_px: 922.0, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0304, "shoulder_width_sd": 0.0477, "hip_cy_sd": 0.0158} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the final bent-over section (clothed); no 3D depth claimed.
- Thigh gap: Thigh gap NOT MEASURABLE as a standing figure (only 36/207 rows have a thigh row; the clip is mostly a face close-up, then bent over — no gap figure reported).
- Knees: left knee visibility ≥0.5 on 61/207 frames, right knee 47/207. Hands: 69/207 frames. Segmentation frames 207/207. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Face-to-camera expression clip: the strongest face layer in this batch so far (112/207 with all 52 blendshapes) — a usable lip-sync/expression reference for the first half.
- Two-part clip warning: face close-up then bent-over back view — medians mix two very different framings, so use the face from the first half and the hip pose from the second, never the blended medians as one pose.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
