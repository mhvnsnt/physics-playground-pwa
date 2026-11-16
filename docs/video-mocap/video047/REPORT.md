# Video 047 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/murdamurda.williams.2025/videos/1625948772130944/?mibextid=9drbnH&s=yWDuG2&fs=e
- Canonical reel: https://www.facebook.com/murdamurda.williams.2025/videos/1625948772130944
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (cannot_parse_data; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v047.mp4 — 10,594,869 B, VP9, 720×1280, 29.97 fps, 31.33 s (ffprobe), 939 frames tracked (OpenCV read).
- SHA-256: `01136331d9536053238e70d414c49c13f7c48c1efaa52e90592c21ca8a7f815a`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track047.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a colourful patterned outfit and a black head covering, on hands and knees on a blue rug in a pink room (arched mirror, painting, hair dryer visible), back to a low camera, dancing with rhythmic hip movement for the whole clip. Single subject, crouched wide stance, head down throughout.

## Tracks (every frame at source fps; counts are detected frames out of 939)
- Pose, 33 landmarks: v047_pose.csv — **348/939**
- Face mesh, 478 landmarks: v047_face_mesh.csv — **1/939**
- Face blendshapes, 52 categories: v047_face_blendshapes.csv — **1/939**
- Eyes/lips derived table: v047_eyes_lips.csv — **1/939**
- Hands, 2×21: v047_hands.csv — **450/939** frames with at least one hand (13 with both hands)
- Silhouette + body parameters: v047_body_params.csv — **939/939** rows (939 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 143/939 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.1366, hip width 0.07 (upright filter); hip centre median (all pose frames) cx 0.5457, cy 0.4522, cx range [0.2072, 0.7554], cy range [0.1947, 0.632]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 268.0, hip_px: 669.5, waist_px: 552.5, chest_px: 475.0, thigh_px: 707.0, calf_px: 719.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.035, "shoulder_width_sd": 0.0601, "hip_cy_sd": 0.049} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the all-fours dance pose (clothed); no 3D depth claimed.
- Thigh gap: Thigh gap NOT MEASURABLE as a standing figure (only 75/939 rows have a thigh row; the crouched all-fours stance foreshortens the legs — no gap figure reported).
- Knees: left knee visibility ≥0.5 on 256/939 frames, right knee 82/939. Hands: 450/939 frames. Segmentation frames 939/939. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- All-fours dance pose: the upright pose model struggles with this posture (348/939), so the track is partial — use it as an all-fours hip-rhythm reference, not a full-body trajectory.
- Hand layer is comparatively strong (450/939, hands on the floor) and pairs with the hip rhythm for a hands-and-knees dance reference.
- Face is absent (1/939, head down throughout); that layer must come from elsewhere.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
