# Video 112 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1F5BX2R5GB/
- Canonical reel: https://www.facebook.com/reel/1126034766576225
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)**
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 112 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v112.mp4](sandbox://workspace/video-mocap/video112/v112.mp4) — 3883330 B, H.264, 720×1280, 30 fps, 19.6 s, 588 frames (ffprobe/tracker).
- SHA-256: `220b35b9fda8edea5c2a6392a611062abe0df9e5529ef6bdbac6c79fa8738d7d`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track112.py](sandbox://workspace/video-mocap/video112/track112.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman with heavily tattooed legs in a black long-sleeve top and red shorts, dancing in a room with her back mostly to the camera: hip dancing with weight shifts, bending forward and looking back at the camera. Clothed throughout, no other person.

## Tracks (every frame at 30 fps; counts below are detected frames out of 588)
- Pose, 33 landmarks: [v112_pose.csv](sandbox://workspace/video-mocap/video112/v112_pose.csv) — **525/588**
- Face mesh, 478 landmarks: [v112_face_mesh.csv](sandbox://workspace/video-mocap/video112/v112_face_mesh.csv) — **58/588**
- Face blendshapes, 52 categories: [v112_face_blendshapes.csv](sandbox://workspace/video-mocap/video112/v112_face_blendshapes.csv) — **58/588**
- Eyes/lips derived table: [v112_eyes_lips.csv](sandbox://workspace/video-mocap/video112/v112_eyes_lips.csv) — **58/588**
- Hands, 2×21: [v112_hands.csv](sandbox://workspace/video-mocap/video112/v112_hands.csv) — **184/588** frames with at least one hand
- Silhouette + body parameters: [v112_body_params.csv](sandbox://workspace/video-mocap/video112/v112_body_params.csv) — **588/588** rows

## Body parameters (honesty rules)
- Filter: upright filter 384/588 pass (shoulders above hips in image); horizontal-adapted medians use all 525 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.168, "hip_width": 0.1336, "hip_cx": 0.4218, "hip_cy": 0.469, "hip_cx_range": [-0.9394, 3.4516], "hip_cy_range": [-2.3606, 0.9416]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.1516, "hip_width": 0.1552, "hip_cx": 0.4008, "hip_cy": 0.5215}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 383.0, "hip": 428.0, "waist": 410.0, "chest": 408.0, "thigh": 442.0, "calf": 572.5}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0467, "shoulder_width_sd": 0.0691, "hip_cy_sd": 0.0901} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in rear view, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap NOT MEASURABLE as a frontal gap (rear view throughout; mask thigh-row intervals are rear-view limb spans, not a frontal gap, so no gap figure is reported). Knee visibility: left knee >=0.5 on 356/588 frames, right knee 366/588. Segmentation frames 547/588. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Rear hip-dance with weight shifts and forward bends — a reference for hip sway/bounce timing and bend transitions, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Hip centre ranges run far beyond the frame in close bend frames — partial out-of-frame poses; pose medians are projection-affected, do NOT use as body measurements.
- Face layer is sparse (58/588 face frames — face mostly away from camera); face must come from another source.
- Jiggle proxies are large — motion-dominated by dance/bend transitions, NOT tissue jiggle.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
