# Video 124 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1EEtJuWxiY/
- Canonical reel: https://www.facebook.com/reel/2288308415238571
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)**
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 124 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v124.mp4](sandbox://workspace/video-mocap/video124/v124.mp4) — 4341641 B, H.264, 720×1280, 30 fps, 27.067 s, 812 frames (ffprobe/tracker).
- SHA-256: `7d016f787fd5f58ca4b062c1f2d5ac4969ecc01b0505f75f11e8b4eccf9f74d7`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track124.py](sandbox://workspace/video-mocap/video124/track124.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
Behind the scenes in a photo studio: a woman with long curly red hair in a black outfit and heels posing on a white backdrop while a second woman (white top, black trousers) does her makeup and adjusts her pose. Studio softbox, backdrop and props are visible. Lead subject only is tracked (single-pose tracker); the second person is present but not tracked separately. Clothed throughout.

## Tracks (every frame at 30 fps; counts below are detected frames out of 812)
- Pose, 33 landmarks: [v124_pose.csv](sandbox://workspace/video-mocap/video124/v124_pose.csv) — **809/812**
- Face mesh, 478 landmarks: [v124_face_mesh.csv](sandbox://workspace/video-mocap/video124/v124_face_mesh.csv) — **0/812**
- Face blendshapes, 52 categories: [v124_face_blendshapes.csv](sandbox://workspace/video-mocap/video124/v124_face_blendshapes.csv) — **0/812**
- Eyes/lips derived table: [v124_eyes_lips.csv](sandbox://workspace/video-mocap/video124/v124_eyes_lips.csv) — **0/812**
- Hands, 2×21: [v124_hands.csv](sandbox://workspace/video-mocap/video124/v124_hands.csv) — **383/812** frames with at least one hand
- Silhouette + body parameters: [v124_body_params.csv](sandbox://workspace/video-mocap/video124/v124_body_params.csv) — **812/812** rows

## Body parameters (honesty rules)
- Filter: upright filter 809/812 pass (shoulders above hips in image); horizontal-adapted medians use all 809 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": 0.0831, "hip_width": 0.0597, "hip_cx": 0.5258, "hip_cy": 0.5673, "hip_cx_range": [0.4269, 0.9682], "hip_cy_range": [0.5081, 0.6264]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": 0.0831, "hip_width": 0.0597, "hip_cx": 0.5258, "hip_cy": 0.5673}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": 170.0, "hip": 189.0, "waist": 148.0, "chest": 162.0, "thigh": 174.0, "calf": 152.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0089, "shoulder_width_sd": 0.0126, "hip_cy_sd": 0.0013} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in rear/side poses, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap not reported as a stable figure (rear/side views dominate; only 82/723 mask thigh-gap rows are nonzero, so no gap figure is reported). Knee visibility: left knee >=0.5 on 776/812 frames, right knee 749/812. Segmentation frames 812/812. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Studio behind-the-scenes posing — standing pose holds on a backdrop with a makeup-touchup interaction; a two-person interaction reference for posing, with only the lead subject tracked, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Pose widths are small because the subject is distant in the frame (silhouette widths about 150–190 px) — distance artefact, NOT anatomical widths.
- Face layer must come from another source (0 face frames — lead face is away, in profile, or distant in the frame checks).

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
