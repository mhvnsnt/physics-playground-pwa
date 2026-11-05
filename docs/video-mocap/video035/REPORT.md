# Video 035 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/reel/1240589228184482/?mibextid=9drbnH&s=yWDuG2&fs=e
- Canonical reel: https://www.facebook.com/reel/1240589228184482
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (cannot_parse_data; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v035.mp4 — 7,547,336 B, VP9, 720×1280, 30 fps, 41.33 s (ffprobe), 1240 frames tracked (OpenCV read).
- SHA-256: `e426792d856d6a2f83f965887e6c288835ea4d81be33a20ea88b8f71d17c2f72`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track035.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman dancing with her back to the camera in a bedroom (bed with patterned cover, wall lamps visible), filmed close and handheld: the camera rotates sideways at times, shakes, and at the end pushes into a blurred close-up. She moves her hips rhythmically throughout. Clothed, single subject, back-to-camera for nearly the whole clip; the face is almost never toward the camera.

## Tracks (every frame at source fps; counts are detected frames out of 1240)
- Pose, 33 landmarks: v035_pose.csv — **863/1240**
- Face mesh, 478 landmarks: v035_face_mesh.csv — **31/1240**
- Face blendshapes, 52 categories: v035_face_blendshapes.csv — **31/1240**
- Eyes/lips derived table: v035_eyes_lips.csv — **31/1240**
- Hands, 2×21: v035_hands.csv — **16/1240** frames with at least one hand (0 with both hands)
- Silhouette + body parameters: v035_body_params.csv — **1240/1240** rows (1234 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 556/1240 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.1118, hip width 0.0606 (upright filter); hip centre median (all pose frames) cx 0.4643, cy 0.582, cx range [-1.0967, 1.2144], cy range [-0.7162, 2.1947]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 591.0, hip_px: 435.0, waist_px: 481.0, chest_px: 508.0, thigh_px: 416.0, calf_px: 301.5}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0568, "shoulder_width_sd": 0.0884, "hip_cy_sd": 0.084} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind throughout the back-to-camera dance (clothed); no 3D depth claimed.
- Thigh gap: Thigh-gap rows 450/1240, median 0 px (thighs together where measurable); legs frequently out of frame in the close handheld shots, so this is not a clean standing figure.
- Knees: left knee visibility ≥0.5 on 617/1240 frames, right knee 472/1240. Hands: 16/1240 frames. Segmentation frames 1234/1240. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Close handheld back-view dance: hip-rhythm timing is the usable layer, but the trajectory is camera-contaminated (shake, rotation, push-ins) — use as a rhythm reference only, not a clean hip path.
- Pose drops (863/1240) track the blur/close-up sections; face (31/1240) and hands (16/1240) are essentially absent, so those layers must come from elsewhere.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
