# Video 144 — full deeper mocap + study

## Source
- Share link (verbatim, from task): https://www.facebook.com/share/r/1EmCxgEBsV/
- Canonical reel: https://www.facebook.com/reel/3747944782026953
- Owner/caption: **Inari Kira** — caption from metadata: "Moving how the music makes me feel"
- No re-download by this job — files below were already on disk and verified.

## File (verified)
- Original: `v144.mp4` — 11,523,333 B, AV1, 1440×2560, 30 fps, 44.767 s, 1343 frames (ffprobe).
- SHA-256 (original): `cd94bb5487bcd579f67d977e39b55ad23d9daa45106e589d7e53a7d0171476ea`
- Tracking input (H.264 working copy, as instructed): `v144-h264.mp4` — 21,281,184 B, H.264, 1440×2560, 30 fps, 44.767 s.
- SHA-256 (H.264 copy): `c5bb5a2f4063f9e4733a3008b1ab10d58f88f24a0611ca47b48d2fb25a516118`
- Tracker: `track144.py` (copied from video142's `track142.py`, v142→v144, input changed to `v144-h264.mp4`; buttock/view notes corrected to this single-subject video — the video142 group note was NOT carried over). MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL. Model files copied into this folder from video142 / video-mocap: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite`; pose model at `~/workspace/video-mocap/pose_landmarker.task`.
- Frame checks: `frames/check_1.jpg` (frame 0) … `frames/check_5.jpg` (frame 1342).

## Content (frame-checked)
One woman alone in a blue-lit living room, dancing around a standing dance pole to music. She wears a long-sleeve crop top and black shorts, barefoot. The dance is mostly standing: hip sway, steps and turns around the pole, hands gripping the pole, then kneeling poses and leg lifts/extensions, ending leaning back with legs around the pole. Clothed throughout. No other person appears in any frame check, and the tracker is single-subject (one pose, lead/only subject). No poke, press, or contact on her body by another person appears anywhere — the only contact is her own hands gripping the pole.

## Tracks (every frame at 30 fps; counts are detected frames out of 1343)
- Pose, 33 landmarks: `v144_pose.csv` — **1323/1343**
- Face mesh, 478 landmarks: `v144_face_mesh.csv` — **0/1343**
- Face blendshapes, 52 categories: `v144_face_blendshapes.csv` — **0/1343**
- Eyes/lips derived table: `v144_eyes_lips.csv` — **0/1343**
- Hands, 2×21: `v144_hands.csv` — **283/1343** frames with at least one hand (always exactly 1 hand in those frames, never 2; hand0 labels: Right 205, Left 78)
- Silhouette + body parameters: `v144_body_params.csv` — **1343/1343** rows, segmentation detected on 1343/1343

## Body parameters (honesty rules)
- Filter: **upright filter is the primary filter, 1068/1343 pass** — subject is mostly standing/dancing upright, so the upright test (both shoulders and both hips visible ≥ 0.5, coordinates inside 0–1, hip centre at least 0.1 below shoulder centre in image y) fits most of the clip. Horizontal-adapted filter (same visibility/coordinate tests, but shoulder–hip centre distance ≥ 0.15 with no vertical test) passes 1288/1343 — it also keeps the kneeling/leaning-back end section where the hip is no longer 0.1 below the shoulder. Medians below are from the upright-filter frames.
- Pose medians, upright filter (normalised, NOT cm): {"shoulder_width_pose_norm_median_upright": 0.1048, "hip_width_pose_norm_median_upright": 0.0885, "hip_cx_median_upright": 0.5249, "hip_cy_median_upright": 0.5349, "hip_cx_range_upright": [0.1176, 0.9325], "hip_cy_range_upright": [0.3982, 0.7863]}
- Projection caveat (important): she turns side-on to the camera for much of the dance, so the left–right distance between shoulders/hips in the image is foreshortened — these normalised widths are NOT frontal shoulder/hip widths, and they are NOT cm.
- Silhouette row widths at landmark rows, upright-filter medians, pixels only (NOT anatomical widths — silhouette/projection spans, and the pole, spread legs, and couch in frame widen some rows): {"shoulder_px": 385.0, "hip_px": 487.0, "waist_px": 418.0, "chest_px": 419.0, "thigh_px": 502.5, "calf_px": 542.0}. Ranges are very wide (for example hip row 49–1349 px), so these are the weakest numbers in this report — use medians only, with caution. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised, upright-filter series): {"hip_width_sd": 0.0155, "shoulder_width_sd": 0.0204, "hip_cy_sd": 0.0036} — motion-dominated by dance turns, steps, and pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: visible in side/back views, clothed in shorts; lobe separation / crack line NOT VISIBLE as a separation line; no 3D depth claimed.
- Thigh gap: NOT MEASURABLE as a frontal gap (side-profile turns, legs wrapped around / spread around the pole — mask thigh-row intervals are not a frontal thigh gap, so no gap figure is reported; thigh-gap rows were present in 1186/1343 body-param rows, median 0 px, but that number is not a frontal gap). Knee visibility (all pose-detected frames): left knee ≥ 0.5 on 1233/1323 frames, right knee 1275/1323. Hands: 283/1343 frames, one hand at a time, mostly gripping the pole. Segmentation frames 1343/1343. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi × row width, pixels only, NOT cm, NOT tape.
- Face: 0 face frames even though her face is visible in some checks (for example the half-way check) — the face landmarker found nothing across the whole clip, most likely the dark blue lighting plus frequent side-profile turns. Face, eye, and lip layers must come from another source; nothing about expressions is claimed from this video.

## Blender / gameplay lessons (only what is visible)
- Pole-dance movement reference: standing hip sway and weight shift, steps and turns around a pole, one-hand pole grips, kneeling poses, and leg lifts/extensions — a reference for dance/idle motion and pole-grip hand poses, NOT a walk and NOT a poke reference.
- Hip-centre travel is wide (hip_cx range 0.1176–0.9325 in upright frames) because she circles the pole — use it as a guide for how far a dancing character's hips travel around a fixed prop, not as a straight-line walk path.
- No poke/press/contact on the body appears — teaches no dent or press timing; do not use for belly-poke parameters. The only contact timing this video can teach is hand-to-pole grip timing.
- Face layer must come from another source (0 face frames — dark blue light, side-profile turns).

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Private only, nothing pushed.
