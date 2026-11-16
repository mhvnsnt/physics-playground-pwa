# Video 136 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1A1WdyKrtA/
- Canonical reel: https://www.facebook.com/reel/1489495192724219
- Owner/caption: **Monique Allen** — I'm a little afraid (on-screen text: 'When you finally let the guy who has the biggest crush on you hit it')
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 136 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v136.mp4](sandbox://workspace/video-mocap/video136/v136.mp4) — 1,165,800 B, H.264, 720×1280, 30 fps, 7.433 s, 223 frames (ffprobe).
- SHA-256: `4b8d9f575980a53968d90ae60a8f739da5b725456e22394f33275c003e985f97`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track136.py](sandbox://workspace/video-mocap/video136/track136.py) (adapted from track137.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman with red braids, green top, lying on a bed on her side/stomach, face to camera, expressive face (eyes mostly closed/squinting, grimace/smile expression). On-screen caption text as above. Clothed, no other person visible, no dance or exercise movement — a lying reaction/face clip.

## Tracks (every frame at 30 fps; CSV row counts include header in the tracker printout — counts below are detected frames out of 223)
- Pose, 33 landmarks: [v136_pose.csv](sandbox://workspace/video-mocap/video136/v136_pose.csv) — **222/223**
- Face mesh, 478 landmarks: [v136_face_mesh.csv](sandbox://workspace/video-mocap/video136/v136_face_mesh.csv) — **223/223**
- Face blendshapes, 52 categories: [v136_face_blendshapes.csv](sandbox://workspace/video-mocap/video136/v136_face_blendshapes.csv) — **223/223**
- Eyes/lips derived table: [v136_eyes_lips.csv](sandbox://workspace/video-mocap/video136/v136_eyes_lips.csv) — **223/223**
- Hands, 2×21: [v136_hands.csv](sandbox://workspace/video-mocap/video136/v136_hands.csv) — **135/223** frames with at least one hand
- Silhouette + body parameters: [v136_body_params.csv](sandbox://workspace/video-mocap/video136/v136_body_params.csv) — **223/223** rows

## Body parameters (honesty rules)
- Filter: upright filter 97/223 pass; horizontal-adapted filter 210/223 — subject is lying on a bed, so pose widths are projection-affected and hip-centre extremes include mis-assigned frames (hip_cx range -0.2647 to 0.4632)
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median_upright": 0.3824, "hip_width_pose_norm_median_upright": 0.2034, "shoulder_width_pose_norm_median_horiz": 0.2058, "hip_width_pose_norm_median_horiz": 0.1332, "hip_cx_median_horiz": 0.1128, "hip_cy_median_horiz": 0.666}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder_px": 670.5, "hip_px": 555.0, "waist_px": 574.5, "chest_px": 631.5, "thigh_px": null, "calf_px": null}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0233, "shoulder_width_sd": 0.027, "hip_cy_sd": 0.0119} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: NOT VISIBLE as a separation line (lying side pose, clothed, legs mostly out of frame); no 3D depth claimed.
- Face: 223/223 frames, 3 blink events (eyeBlinkLeft rising edges), eye-open median 0.2422 (eyes mostly closed/squinting), jaw-open median 0.0019 (blendshape), mouth-pucker median 0.0089 / max 0.5819, gaze centre-to-down/left (2D iris estimate, medians dx -0.0432, dy -0.0478). Legs mostly out of frame: left knee >=0.5 on 0/223 frames, right knee 34/223 — thigh/calf widths and thigh gap NOT MEASURABLE. Segmentation frames 223/223. Jiggle proxy SDs are motion-dominated by lying shifts/pose mis-assignment — do NOT use as tissue jiggle.

## Blender / gameplay lessons (only what is visible)
- Face/expression reference: sustained eyes-closed/squinting expression with grimace/smile — usable as a face-expression study, with blink events (3) and pucker peak (max 0.5819, median 0.0089 — a single expressive moment, not a sustained pucker).
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Body motion is minimal (lying still) — not a walk, dance, or sway reference; pose medians are projection-affected by the lying pose.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
