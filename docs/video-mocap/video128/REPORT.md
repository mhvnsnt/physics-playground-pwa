# Video 128 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1CuGqvmZoZ/
- Canonical reel: https://www.facebook.com/reel/4601740230147509
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)**
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 128 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v128.mp4](sandbox://workspace/video-mocap/video128/v128.mp4) — 2275974 B, H.264, 720×1280, 29.97 fps, 11.712 s, 351 frames (ffprobe/tracker).
- SHA-256: `c6fae8c783f9fec014f03fa6adc377fcac87c449aeccaa430171ae051b712356`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track128.py](sandbox://workspace/video-mocap/video128/track128.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a light t-shirt and light shorts dancing in a dim bedroom with shifting coloured LED lighting, turning between back view (hip dancing) and front view (facing the camera, smiling and gesturing). Low light with some motion blur. Clothed throughout, no other person.

## Tracks (every frame at 29.97 fps; counts below are detected frames out of 351)
- Pose, 33 landmarks: [v128_pose.csv](sandbox://workspace/video-mocap/video128/v128_pose.csv) — **256/351**
- Face mesh, 478 landmarks: [v128_face_mesh.csv](sandbox://workspace/video-mocap/video128/v128_face_mesh.csv) — **135/351**
- Face blendshapes, 52 categories: [v128_face_blendshapes.csv](sandbox://workspace/video-mocap/video128/v128_face_blendshapes.csv) — **135/351**
- Eyes/lips derived table: [v128_eyes_lips.csv](sandbox://workspace/video-mocap/video128/v128_eyes_lips.csv) — **135/351**
- Hands, 2×21: [v128_hands.csv](sandbox://workspace/video-mocap/video128/v128_hands.csv) — **33/351** frames with at least one hand
- Silhouette + body parameters: [v128_body_params.csv](sandbox://workspace/video-mocap/video128/v128_body_params.csv) — **351/351** rows

## Body parameters (honesty rules)
- Filter: upright filter 254/351 pass (shoulders above hips in image); horizontal-adapted medians use all 256 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.6321, "hip_width": 0.333, "hip_cx": 0.5354, "hip_cy": 0.7835, "hip_cx_range": [0.2116, 0.8887], "hip_cy_range": [0.4223, 1.0113]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.6334, "hip_width": 0.3333, "hip_cx": 0.5361, "hip_cy": 0.7838}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 569.0, "hip": 548.0, "waist": 598.0, "chest": 612.0, "thigh": 517.0, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0254, "shoulder_width_sd": 0.0371, "hip_cy_sd": 0.0248} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in rear segments, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap NOT MEASURABLE (dance framing varies front/rear; 52 mask thigh-gap rows, 0 nonzero, so no gap figure is reported). Knee visibility: left knee >=0.5 on 63/351 frames, right knee 52/351. Segmentation frames 301/351. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Low-light dance with back-to-front turns — a reference for hip-dance timing plus front-facing expressive segments, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Pose reads only 256/351 and hands only 33/351 — low light and motion blur drop tracking; face is partial (135/351, front segments only).
- Pose widths are very wide (shoulder median 0.6321) — extreme close framing artefact, NOT anatomical widths.
- Jiggle proxies are motion-dominated by dance turns and blur; do NOT use as tissue jiggle.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
