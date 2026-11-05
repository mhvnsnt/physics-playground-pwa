# Video 126 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/19qPTYjV7s/
- Canonical reel: https://www.facebook.com/reel/1586461559152700
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)**
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 126 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v126.mp4](sandbox://workspace/video-mocap/video126/v126.mp4) — 735298 B, H.264, 480×854, 30 fps, 3.567 s, 107 frames (ffprobe/tracker).
- SHA-256: `b53b6cffb1c0ef2d4aa27c79720e8bc1cf2299845e1ac910f49c6ece2f581967`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track126.py](sandbox://workspace/video-mocap/video126/track126.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a black swimsuit crouching on a sandy beach, seen from behind, with a young child beside her playing in the sand. Very short clip (3.6 s), mostly a held crouch with slight shifts. Clothed (swimwear) throughout.

## Tracks (every frame at 30 fps; counts below are detected frames out of 107)
- Pose, 33 landmarks: [v126_pose.csv](sandbox://workspace/video-mocap/video126/v126_pose.csv) — **104/107**
- Face mesh, 478 landmarks: [v126_face_mesh.csv](sandbox://workspace/video-mocap/video126/v126_face_mesh.csv) — **0/107**
- Face blendshapes, 52 categories: [v126_face_blendshapes.csv](sandbox://workspace/video-mocap/video126/v126_face_blendshapes.csv) — **0/107**
- Eyes/lips derived table: [v126_eyes_lips.csv](sandbox://workspace/video-mocap/video126/v126_eyes_lips.csv) — **0/107**
- Hands, 2×21: [v126_hands.csv](sandbox://workspace/video-mocap/video126/v126_hands.csv) — **2/107** frames with at least one hand
- Silhouette + body parameters: [v126_body_params.csv](sandbox://workspace/video-mocap/video126/v126_body_params.csv) — **107/107** rows

## Body parameters (honesty rules)
- Filter: upright filter 103/107 pass (shoulders above hips in image); horizontal-adapted medians use all 104 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.196, "hip_width": 0.1121, "hip_cx": 0.4757, "hip_cy": 0.4024, "hip_cx_range": [0.4096, 0.5948], "hip_cy_range": [0.2421, 0.4241]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.1962, "hip_width": 0.1122, "hip_cx": 0.4756, "hip_cy": 0.4033}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 126.5, "hip": 165.0, "waist": 177.0, "chest": 151.0, "thigh": null, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0069, "shoulder_width_sd": 0.0092, "hip_cy_sd": 0.0097} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in rear crouch, clothed (swimsuit); no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap NOT MEASURABLE (rear crouch — 0 mask thigh-gap rows in 107 frames, so no gap figure is reported). Knee visibility: left knee >=0.5 on 0/107 frames, right knee 0/107. Segmentation frames 107/107. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Deep crouch/squat hold on sand — a reference for crouch poses, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Actual pixels are 480×854, NOT the 720p in the FDown filename — recorded plainly; do not trust the filename label for resolution.
- Face layer must come from another source (0 face frames — back view) and hands read only 2/107 (hands in the sand, occluded).
- Very short clip (107 frames) — a pose hold only, no motion arc to learn timing from.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
