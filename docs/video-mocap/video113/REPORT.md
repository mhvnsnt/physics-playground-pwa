# Video 113 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1Cgov41whe/
- Canonical reel: https://www.facebook.com/reel/3700306950138753
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)** — On-screen text: 'Stretch Your Spine and make space for: Breathing, Inner Stability, Emotional Release'
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 113 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v113.mp4](sandbox://workspace/video-mocap/video113/v113.mp4) — 1156107 B, H.264, 720×1280, 30 fps, 11.833 s, 355 frames (ffprobe/tracker).
- SHA-256: `b4bf81be48742dd127d1a00e0b195903e8ba71d3ed75d16641c29b569351bccb`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track113.py](sandbox://workspace/video-mocap/video113/track113.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman on a mat in a room holding a static extended spine stretch (child's-pose-like: arms stretched forward on the mat, hips back over her knees), wearing a black top and yellow shorts. On-screen text: 'Stretch Your Spine and make space for: Breathing, Inner Stability, Emotional Release'. The pose is held almost unchanged through the clip. Clothed throughout, no other person.

## Tracks (every frame at 30 fps; counts below are detected frames out of 355)
- Pose, 33 landmarks: [v113_pose.csv](sandbox://workspace/video-mocap/video113/v113_pose.csv) — **355/355**
- Face mesh, 478 landmarks: [v113_face_mesh.csv](sandbox://workspace/video-mocap/video113/v113_face_mesh.csv) — **0/355**
- Face blendshapes, 52 categories: [v113_face_blendshapes.csv](sandbox://workspace/video-mocap/video113/v113_face_blendshapes.csv) — **0/355**
- Eyes/lips derived table: [v113_eyes_lips.csv](sandbox://workspace/video-mocap/video113/v113_eyes_lips.csv) — **0/355**
- Hands, 2×21: [v113_hands.csv](sandbox://workspace/video-mocap/video113/v113_hands.csv) — **0/355** frames with at least one hand
- Silhouette + body parameters: [v113_body_params.csv](sandbox://workspace/video-mocap/video113/v113_body_params.csv) — **355/355** rows

## Body parameters (honesty rules)
- Filter: upright filter 0/355 pass (shoulders above hips in image); horizontal-adapted medians use all 355 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.0054, "hip_width": 0.0124, "hip_cx": 0.5536, "hip_cy": 0.555, "hip_cx_range": [0.5464, 0.5878], "hip_cy_range": [0.5471, 0.5853]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": null, "hip_width": null, "hip_cx": null, "hip_cy": null}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 274.0, "hip": 102.0, "waist": 121.0, "chest": 139.0, "thigh": null, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0012, "shoulder_width_sd": 0.0011, "hip_cy_sd": 0.0022} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in side/back profile in the kneeling stretch, clothed; lobe separation / crack line NOT VISIBLE as a separation line in this pose; no 3D depth claimed.
- Thigh gap NOT MEASURABLE (kneeling side profile, legs folded — 0 mask thigh-gap rows in 355 frames, so no gap figure is reported). Knee visibility: left knee >=0.5 on 355/355 frames, right knee 0/355. Segmentation frames 355/355. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Held kneeling spine-stretch / child's-pose hold — a reference for static stretch poses and spine-extension lines, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Static hold gives near-zero jiggle proxies (0.001–0.002) — a stillness baseline, NOT tissue jiggle; do not read stillness as stiffness.
- Pose widths collapse in distant side profile (shoulder median 0.0054, hip 0.0124 normalised) — projection/distance artefacts, NOT anatomical widths.
- Face layer must come from another source (0 face frames — face is down toward the mat) and hands read 0/355 (hands flat on the mat at the frame edge, too small/distant for the hand tracker).

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
