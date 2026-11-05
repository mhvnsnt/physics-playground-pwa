# Video 120 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1F1NCvnYxm/
- Canonical reel: https://www.facebook.com/reel/28754778424150337
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)** — TikTok watermark '@daphaneytheestallion' visible (watermark text only, not confirmed owner)
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 120 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v120.mp4](sandbox://workspace/video-mocap/video120/v120.mp4) — 593479 B, H.264, 720×1280, 29.997 fps, 7.034 s, 211 frames (ffprobe/tracker).
- SHA-256: `88064a6081634d4adb64f940c3f47c776e2a2924f8aa3a7da12d204116a090ba`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track120.py](sandbox://workspace/video-mocap/video120/track120.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman seen from behind, wearing a jack-o'-lantern pumpkin head covering and a thong-style bottom with pumpkin-face body paint, standing still in a room with a pink floral backdrop. TikTok watermark '@daphaneytheestallion' is visible on screen (watermark text only — not confirmed as the reel owner). Bare back visible; no other person.

## Tracks (every frame at 29.997 fps; counts below are detected frames out of 211)
- Pose, 33 landmarks: [v120_pose.csv](sandbox://workspace/video-mocap/video120/v120_pose.csv) — **0/211**
- Face mesh, 478 landmarks: [v120_face_mesh.csv](sandbox://workspace/video-mocap/video120/v120_face_mesh.csv) — **0/211**
- Face blendshapes, 52 categories: [v120_face_blendshapes.csv](sandbox://workspace/video-mocap/video120/v120_face_blendshapes.csv) — **0/211**
- Eyes/lips derived table: [v120_eyes_lips.csv](sandbox://workspace/video-mocap/video120/v120_eyes_lips.csv) — **0/211**
- Hands, 2×21: [v120_hands.csv](sandbox://workspace/video-mocap/video120/v120_hands.csv) — **0/211** frames with at least one hand
- Silhouette + body parameters: [v120_body_params.csv](sandbox://workspace/video-mocap/video120/v120_body_params.csv) — **211/211** rows

## Body parameters (honesty rules)
- Filter: upright filter 0/211 pass (shoulders above hips in image); horizontal-adapted medians use all 0 pose-detected frames
- Pose medians (normalised, NOT cm): {"shoulder_width": null, "hip_width": null, "hip_cx": null, "hip_cy": null, "hip_cx_range": [null, null], "hip_cy_range": [null, null]}
- Pose medians, upright subset only (normalised, NOT cm): {"shoulder_width": null, "hip_width": null, "hip_cx": null, "hip_cy": null}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder": null, "hip": null, "waist": null, "chest": null, "thigh": null, "calf": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": null, "shoulder_width_sd": null, "hip_cy_sd": null} — no pose detections, so no proxies exist; nothing to use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in rear view with body paint over them; paint pattern, not anatomy — no anatomical separation measured from 2D video; no 3D depth claimed.
- Thigh gap NOT MEASURABLE (rear view, no pose detections at all — 0 mask thigh-gap rows in 211 frames, so no gap figure is reported). Knee visibility: left knee >=0.5 on 0/211 frames, right knee 0/211. Segmentation frames 211/211. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- No pose reference at all — pose, face, and hands all read 0/211, so this clip teaches no motion timing; do NOT use it for any pose, walk, or poke parameter.
- Tracking-failure note: back view plus pumpkin head covering defeats pose detection entirely in this clip, where the same subject in v119 still read 150/300 pose frames — head/face visibility matters to the pose tracker here.
- Segmentation still fires (211/211 rows) but with no pose landmarks there are no anchor rows, so every silhouette width is null — segmentation alone is not a measurement.
- Face layer must come from another source (0 face frames — head is covered by the pumpkin).

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
