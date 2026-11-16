# Video 034 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1CWkJoWdqS/
- Canonical reel: https://www.facebook.com/reel/2977444842597724
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (remote_end_closed; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v034.mp4 — 2,541,021 B, H.264, 720×1280, 30 fps, 9.83 s (ffprobe), 292 frames tracked (OpenCV read).
- SHA-256: `dd7739c77ae82f3d6e734226983469d600a9da73734cec8a568f46bb4de02261`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track034.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman with curly dark hair, wearing a striped off-shoulder long-sleeve top and black leggings, filmed front-facing in a bathroom (mirror framing, bathtub visible behind her). She holds both hands up at her sides, sways her hips gently side to side, and moves her mouth as if lip-syncing. Clothed throughout, single subject, upright and facing the camera for the whole clip. The frame cuts off below the knees.

## Tracks (every frame at source fps; counts are detected frames out of 292)
- Pose, 33 landmarks: v034_pose.csv — **292/292**
- Face mesh, 478 landmarks: v034_face_mesh.csv — **292/292**
- Face blendshapes, 52 categories: v034_face_blendshapes.csv — **292/292**
- Eyes/lips derived table: v034_eyes_lips.csv — **292/292**
- Hands, 2×21: v034_hands.csv — **290/292** frames with at least one hand (248 with both hands)
- Silhouette + body parameters: v034_body_params.csv — **292/292** rows (292 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 292/292 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.3963, hip width 0.2812 (upright filter); hip centre median (all pose frames) cx 0.4611, cy 0.7974, cx range [0.3988, 0.5416], cy range [0.7516, 0.818]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 430.5, hip_px: 475.0, waist_px: 401.0, chest_px: 572.0, thigh_px: 497.0, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0031, "shoulder_width_sd": 0.0048, "hip_cy_sd": 0.0036} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: NOT VISIBLE — front-facing throughout, back never shown; no 3D depth claimed.
- Thigh gap: Thigh gap NOT MEASURABLE as a full-clip figure (only 58/292 rows have a thigh row, knees mostly below frame; those rows median 0 px — thighs together where measurable).
- Knees: left knee visibility ≥0.5 on 79/292 frames, right knee 58/292. Hands: 290/292 frames. Segmentation frames 292/292. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Front-facing mirror-selfie sway + lip-sync: a reference for a subtle standing idle/sway with hands raised at the sides and continuous mouth movement — face layer is complete (292/292), so the lip-sync timing is usable as a face reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Not a walk reference: feet/knees are out of frame and the subject stays in place.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
