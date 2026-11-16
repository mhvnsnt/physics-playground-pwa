# Video 99 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1Fx1QPPjnD/
- Canonical reel: https://www.facebook.com/reel/28969319499330908
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)**
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 99 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v99.mp4](sandbox://workspace/video-mocap/video099/v99.mp4) — 11136405 B, H.264, 720×1280, 30 fps, 51.467 s, 1544 frames (ffprobe/tracker).
- SHA-256: `82ce40b1df3ae338f771bfd03d7da814dbd7db338dc754dd116d62858c536b9f`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track99.py](sandbox://workspace/video-mocap/video099/track99.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a white top and light-coloured shorts, filmed close from behind, dancing with rhythmic hip movement in a room with a pink floral backdrop; her face is turned away for most of the clip and the framing is very close, so she is often partly out of frame. Clothed throughout, no other person.

## Tracks (every frame at 30 fps; counts below are detected frames out of 1544)
- Pose, 33 landmarks: [v99_pose.csv](sandbox://workspace/video-mocap/video099/v99_pose.csv) — **985/1544**
- Face mesh, 478 landmarks: [v99_face_mesh.csv](sandbox://workspace/video-mocap/video099/v99_face_mesh.csv) — **3/1544**
- Face blendshapes, 52 categories: [v99_face_blendshapes.csv](sandbox://workspace/video-mocap/video099/v99_face_blendshapes.csv) — **3/1544**
- Eyes/lips derived table: [v99_eyes_lips.csv](sandbox://workspace/video-mocap/video099/v99_eyes_lips.csv) — **3/1544**
- Hands, 2×21: [v99_hands.csv](sandbox://workspace/video-mocap/video099/v99_hands.csv) — **125/1544** frames with at least one hand
- Silhouette + body parameters: [v99_body_params.csv](sandbox://workspace/video-mocap/video099/v99_body_params.csv) — **1544/1544** rows

## Body parameters (honesty rules)
- Filter: upright filter 474/1544 pass (shoulders above hips in image); horizontal-adapted medians use all 985 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.4158, "hip_width": 0.2634, "hip_cx": 0.4783, "hip_cy": 0.3407, "hip_cx_range": [-1.5029, 1.5092], "hip_cy_range": [-0.2811, 0.9266]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.3235, "hip_width": 0.2161, "hip_cx": 0.4509, "hip_cy": 0.5614}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 555.0, "hip": 616.0, "waist": 578.0, "chest": 563.5, "thigh": 607.0, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0614, "shoulder_width_sd": 0.0925, "hip_cy_sd": 0.0727} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in rear close-up, clothed; garment centre seam visible but no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap NOT MEASURABLE as a frontal gap (rear close-up, subject cropped by the frame — only 21 mask thigh-gap rows in 1544 frames, so no gap figure is reported). Knee visibility: left knee >=0.5 on 325/1544 frames, right knee 26/1544. Segmentation frames 1531/1544. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Close-up rear hip-dance motion — a reference for rhythmic hip sway/bounce timing and hip secondary motion, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Pose widths are projection-affected by extreme close framing and partial out-of-frame poses (hip centre range spans beyond the frame) — do NOT use these as body measurements.
- Face layer must come from another source (only 3 face frames — face is turned away for most of the clip).
- Jiggle proxies are large because the subject moves in and out of close framing — motion-dominated, NOT tissue jiggle.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
