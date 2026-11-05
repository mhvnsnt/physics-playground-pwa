# Video 045 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1FVzUB6qZH/
- Canonical reel: https://www.facebook.com/reel/3081168382086204
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (cannot_parse_data; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v045.mp4 — 1,696,362 B, H.264, 720×1280, 30 fps, 12.7 s (ffprobe), 381 frames tracked (OpenCV read).
- SHA-256: `03a2894dcc1daa109c299e3edf5778b51bc399d2a8011f43bf35c806e12f0234`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track045.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a white long-sleeve mini dress, hair in two buns, wearing sunglasses, dancing in a living room (sofa, ceiling fan, blinds). She turns through the clip — back to camera, then side, then front — with her arms raised and moving, ending facing the camera smiling. Single subject, full body in frame, legs cut off below the knee in the low framing.

## Tracks (every frame at source fps; counts are detected frames out of 381)
- Pose, 33 landmarks: v045_pose.csv — **381/381**
- Face mesh, 478 landmarks: v045_face_mesh.csv — **17/381**
- Face blendshapes, 52 categories: v045_face_blendshapes.csv — **17/381**
- Eyes/lips derived table: v045_eyes_lips.csv — **17/381**
- Hands, 2×21: v045_hands.csv — **265/381** frames with at least one hand (81 with both hands)
- Silhouette + body parameters: v045_body_params.csv — **381/381** rows (381 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 381/381 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.2688, hip width 0.2032 (upright filter); hip centre median (all pose frames) cx 0.4146, cy 0.7662, cx range [0.3196, 0.5043], cy range [0.7403, 0.909]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 261.0, hip_px: 313.0, waist_px: 257.0, chest_px: 310.0, thigh_px: 348.0, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.019, "shoulder_width_sd": 0.0263, "hip_cy_sd": 0.0035} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the opening back-view section (clothed in the dress); no 3D depth claimed.
- Thigh gap: Thigh-gap rows 347/381, median 0 px; the legs do open in the dance stance, but the measured thigh row sits high where the thighs meet under the dress hem, so this is not a clean standing gap figure.
- Knees: left knee visibility ≥0.5 on 347/381 frames, right knee 347/381. Hands: 265/381 frames. Segmentation frames 381/381. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Full turning dance (back to side to front) with raised arms: a strong pose reference (381/381) with a good hand layer (265/381) for arm-raise dance timing.
- Face layer is thin (17/381) even though she ends facing the camera — sunglasses, turning and motion blur limit it; use pose/hands from this clip, face from elsewhere.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
