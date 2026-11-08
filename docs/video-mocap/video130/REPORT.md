# Video 130 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1DsLTdsscA/
- Canonical reel: https://www.facebook.com/reel/2146447042923797
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)** — On-screen: 'Deliadental International Clinic' logo and '72H Magic FOR YOUR SMILE'
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 130 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v130.mp4](sandbox://workspace/video-mocap/video130/v130.mp4) — 1847681 B, H.264, 720×1280, 30 fps, 12.667 s, 380 frames (ffprobe/tracker).
- SHA-256: `9b679678c5c23e434302e4e7ddc8d9f2f1af199c58bcc0bb300b9ec84c34d97f`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track130.py](sandbox://workspace/video-mocap/video130/track130.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a dental-clinic advertisement (Deliadental logo on screen), showing her smile to the camera: pointing at her teeth, smiling broadly, turning her head slightly, changing from a white top with headscarf to a pink top. On-screen text: '72H Magic FOR YOUR SMILE'. Upper-body close-up throughout; no other person.

## Tracks (every frame at 30 fps; counts below are detected frames out of 380)
- Pose, 33 landmarks: [v130_pose.csv](sandbox://workspace/video-mocap/video130/v130_pose.csv) — **379/380**
- Face mesh, 478 landmarks: [v130_face_mesh.csv](sandbox://workspace/video-mocap/video130/v130_face_mesh.csv) — **373/380**
- Face blendshapes, 52 categories: [v130_face_blendshapes.csv](sandbox://workspace/video-mocap/video130/v130_face_blendshapes.csv) — **373/380**
- Eyes/lips derived table: [v130_eyes_lips.csv](sandbox://workspace/video-mocap/video130/v130_eyes_lips.csv) — **373/380**
- Hands, 2×21: [v130_hands.csv](sandbox://workspace/video-mocap/video130/v130_hands.csv) — **190/380** frames with at least one hand
- Silhouette + body parameters: [v130_body_params.csv](sandbox://workspace/video-mocap/video130/v130_body_params.csv) — **380/380** rows

## Body parameters (honesty rules)
- Filter: upright filter 379/380 pass (shoulders above hips in image); horizontal-adapted medians use all 379 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.7315, "hip_width": 0.5278, "hip_cx": 0.524, "hip_cy": 1.2178, "hip_cx_range": [0.1573, 0.9851], "hip_cy_range": [0.9733, 1.9001]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.7315, "hip_width": 0.5278, "hip_cx": 0.524, "hip_cy": 1.2178}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 672.0, "hip": null, "waist": null, "chest": null, "thigh": null, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0207, "shoulder_width_sd": 0.0326, "hip_cy_sd": 0.017} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: NOT VISIBLE (upper-body close-up; lower body out of frame).
- Thigh gap NOT MEASURABLE (lower body out of frame — 0 mask thigh-gap rows in 380 frames, so no gap figure is reported). Knee visibility: left knee >=0.5 on 0/380 frames, right knee 0/380. Segmentation frames 378/380. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Best face layer in this batch (373/380 face frames with 52 blendshapes) — a smile/expression reference (mouthSmile, jawOpen, lip shapes) for face work, NOT a body-motion reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Upper-body close-up breaks lower-body values: hip centre median sits beyond the frame (hip_cy 1.2178) and knees read 0/380 — do NOT use any hip/knee/silhouette-below-shoulder figure from this clip.
- Hand-to-face gestures read on 190/380 frames — a hand-near-face gesture reference.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
