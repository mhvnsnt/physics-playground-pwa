# Video 119 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1A1K9fPQUD/
- Canonical reel: https://www.facebook.com/reel/914326901646400
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)**
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 119 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v119.mp4](sandbox://workspace/video-mocap/video119/v119.mp4) — 746013 B, H.264, 720×1280, 30 fps, 10.0 s, 300 frames (ffprobe/tracker).
- SHA-256: `26fef854e3677a7221b924023cec1411da92c541d2c1bea377e03d350f7fec94`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track119.py](sandbox://workspace/video-mocap/video119/track119.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman filmed close from behind, wearing a jack-o'-lantern pumpkin head covering, a colourful bikini top and grey bottoms, with pumpkin-face body paint, standing mostly still with only slight shifts, in a room with a pink floral backdrop. Clothed (swimwear-style) throughout, no other person.

## Tracks (every frame at 30 fps; counts below are detected frames out of 300)
- Pose, 33 landmarks: [v119_pose.csv](sandbox://workspace/video-mocap/video119/v119_pose.csv) — **150/300**
- Face mesh, 478 landmarks: [v119_face_mesh.csv](sandbox://workspace/video-mocap/video119/v119_face_mesh.csv) — **0/300**
- Face blendshapes, 52 categories: [v119_face_blendshapes.csv](sandbox://workspace/video-mocap/video119/v119_face_blendshapes.csv) — **0/300**
- Eyes/lips derived table: [v119_eyes_lips.csv](sandbox://workspace/video-mocap/video119/v119_eyes_lips.csv) — **0/300**
- Hands, 2×21: [v119_hands.csv](sandbox://workspace/video-mocap/video119/v119_hands.csv) — **0/300** frames with at least one hand
- Silhouette + body parameters: [v119_body_params.csv](sandbox://workspace/video-mocap/video119/v119_body_params.csv) — **300/300** rows

## Body parameters (honesty rules)
- Filter: upright filter 0/300 pass (shoulders above hips in image); horizontal-adapted medians use all 150 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.2091, "hip_width": 0.1124, "hip_cx": 0.6004, "hip_cy": 0.224, "hip_cx_range": [0.5342, 0.6362], "hip_cy_range": [0.1778, 0.3394]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": null, "hip_width": null, "hip_cx": null, "hip_cy": null}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 662.0, "hip": 325.0, "waist": 491.0, "chest": 568.0, "thigh": 343.5, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0657, "shoulder_width_sd": 0.1242, "hip_cy_sd": 0.016} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in rear close-up with body paint over them; paint pattern, not anatomy — no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap NOT MEASURABLE (rear close-up, subject cropped by the frame — only 4 mask thigh-gap rows in 300 frames, 0 nonzero, so no gap figure is reported). Knee visibility: left knee >=0.5 on 6/300 frames, right knee 86/300. Segmentation frames 300/300. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Static rear costume pose — a reference for rear standing poses and body-paint/costume presentation, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Tracking failure note: pose reads only 150/300 and face 0/300 — the extreme close framing crops the body, and the pumpkin head covering defeats face tracking (face is covered, not merely turned away).
- Jiggle proxies are large (hip 0.0657, shoulder 0.1242) even though the subject is nearly still — tracker instability on cropped close framing, NOT tissue motion; do not use these proxies.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
