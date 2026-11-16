# Video 111 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1CrJr67a3n/
- Canonical reel: https://www.facebook.com/reel/1417213137274107
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)** — On-screen text: 'Wannnaaa play ????'
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 111 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v111.mp4](sandbox://workspace/video-mocap/video111/v111.mp4) — 3748474 B, H.264, 720×1280, 30 fps, 12.533 s, 376 frames (ffprobe/tracker).
- SHA-256: `bd2dec7712746402734382c728008fd88170a92c320a4efdeadf49c7a67eee25`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track111.py](sandbox://workspace/video-mocap/video111/track111.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman with long red hair in a striped long-sleeve top and blue overalls-style bodysuit (horror-doll costume style), posing indoors beside a doll: side pose, then turning to face the camera, looking at the lens, with one fast camera move (motion-blurred frame). On-screen text: 'Wannnaaa play ????'. Clothed throughout, no other person.

## Tracks (every frame at 30 fps; counts below are detected frames out of 376)
- Pose, 33 landmarks: [v111_pose.csv](sandbox://workspace/video-mocap/video111/v111_pose.csv) — **373/376**
- Face mesh, 478 landmarks: [v111_face_mesh.csv](sandbox://workspace/video-mocap/video111/v111_face_mesh.csv) — **353/376**
- Face blendshapes, 52 categories: [v111_face_blendshapes.csv](sandbox://workspace/video-mocap/video111/v111_face_blendshapes.csv) — **353/376**
- Eyes/lips derived table: [v111_eyes_lips.csv](sandbox://workspace/video-mocap/video111/v111_eyes_lips.csv) — **353/376**
- Hands, 2×21: [v111_hands.csv](sandbox://workspace/video-mocap/video111/v111_hands.csv) — **264/376** frames with at least one hand
- Silhouette + body parameters: [v111_body_params.csv](sandbox://workspace/video-mocap/video111/v111_body_params.csv) — **376/376** rows

## Body parameters (honesty rules)
- Filter: upright filter 373/376 pass (shoulders above hips in image); horizontal-adapted medians use all 373 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.1797, "hip_width": 0.0912, "hip_cx": 0.3456, "hip_cy": 0.7344, "hip_cx_range": [-0.5932, 0.4395], "hip_cy_range": [0.4668, 0.8315]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.1797, "hip_width": 0.0912, "hip_cx": 0.3456, "hip_cy": 0.7344}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 415.0, "hip": 375.0, "waist": 408.0, "chest": 437.0, "thigh": 262.5, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0216, "shoulder_width_sd": 0.0357, "hip_cy_sd": 0.0158} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in side pose, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap NOT MEASURABLE as a clean frontal gap (legs together in the front poses; side profile for the rest — mask thigh-row intervals mix limbs, so no gap figure is reported). Knee visibility: left knee >=0.5 on 100/376 frames, right knee 268/376. Segmentation frames 356/376. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Standing pose-turn reference — side-to-front turns, gaze-to-camera and hand-to-face posing for character-select / idle posing, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Strong face layer (353/376 face frames) — usable as an expression/gaze reference, unlike the face-away clips.
- Hip centre range extends beyond the frame during the turn — partial framing, so pose medians are projection-affected; do NOT use as body measurements.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
