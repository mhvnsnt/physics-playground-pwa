# Video 121 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1bkBhne9tU/
- Canonical reel: https://www.facebook.com/reel/4276275436017171
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)** — On-screen text: 'Itscalypsobitch'
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 121 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v121.mp4](sandbox://workspace/video-mocap/video121/v121.mp4) — 2259938 B, H.264, 720×1280, 30 fps, 10.5 s, 315 frames (ffprobe/tracker).
- SHA-256: `d6bba041b6ffb299c83b9f64abf874de64422dc3afc21ea35da4719e35ad5717`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track121.py](sandbox://workspace/video-mocap/video121/track121.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a striped long-sleeve top and blue bodysuit (horror-doll costume style), dancing facing the camera in a carpeted room: arm gestures, weight shifts and posing, holding a costume prop knife in one hand in later frames. On-screen text: 'Itscalypsobitch'. Clothed throughout, no other person.

## Tracks (every frame at 30 fps; counts below are detected frames out of 315)
- Pose, 33 landmarks: [v121_pose.csv](sandbox://workspace/video-mocap/video121/v121_pose.csv) — **315/315**
- Face mesh, 478 landmarks: [v121_face_mesh.csv](sandbox://workspace/video-mocap/video121/v121_face_mesh.csv) — **0/315**
- Face blendshapes, 52 categories: [v121_face_blendshapes.csv](sandbox://workspace/video-mocap/video121/v121_face_blendshapes.csv) — **0/315**
- Eyes/lips derived table: [v121_eyes_lips.csv](sandbox://workspace/video-mocap/video121/v121_eyes_lips.csv) — **0/315**
- Hands, 2×21: [v121_hands.csv](sandbox://workspace/video-mocap/video121/v121_hands.csv) — **312/315** frames with at least one hand
- Silhouette + body parameters: [v121_body_params.csv](sandbox://workspace/video-mocap/video121/v121_body_params.csv) — **315/315** rows

## Body parameters (honesty rules)
- Filter: upright filter 315/315 pass (shoulders above hips in image); horizontal-adapted medians use all 315 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.2365, "hip_width": 0.1571, "hip_cx": 0.5934, "hip_cy": 0.4806, "hip_cx_range": [0.4922, 0.6417], "hip_cy_range": [0.47, 0.4914]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.2365, "hip_width": 0.1571, "hip_cx": 0.5934, "hip_cy": 0.4806}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 222.0, "hip": 256.0, "waist": 276.0, "chest": 279.0, "thigh": 274.0, "calf": 303.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0012, "shoulder_width_sd": 0.0017, "hip_cy_sd": 0.0019} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: NOT VISIBLE (front view throughout; no rear view in the frame checks).
- Thigh gap not reported as a stable figure (front stance with legs apart varies through the dance; only 18/315 mask thigh-gap rows are nonzero, so no gap figure is reported). Knee visibility: left knee >=0.5 on 315/315 frames, right knee 315/315. Segmentation frames 315/315. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Frontal dance/pose with arm gestures — a strong arm/hand reference (hands 312/315, both hands in most frames) with weight shifts, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Hips are nearly static vertically (hip_cy range 0.4700–0.4914) — the motion is arms/upper body and weight shift, not hip bounce; jiggle proxies are tiny (0.001–0.002).
- Face-layer anomaly flagged: face reads 0/315 even though a frontal face is visible in the frame checks — tracker miss, reason not established from the CSVs; face layer must come from another source.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
