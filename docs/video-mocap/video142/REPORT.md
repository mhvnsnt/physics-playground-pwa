# Video 142 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1DX9zU9x75/
- Canonical reel: https://www.facebook.com/reel/1099140799782558
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)** — On-screen text: 'Right Mobility Stretch' (gym hip-mobility stretch)
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 142 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v142.mp4](sandbox://workspace/video-mocap/video142/v142.mp4) — 1,766,685 B, H.264, 720×1280, 30 fps, 16.200 s, 486 frames (ffprobe).
- SHA-256: `bbe5a722faa7bcab1a0b4ac2622aee777c154ea20cbc688919d2ae8219a06647`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track142.py](sandbox://workspace/video-mocap/video142/track142.py) (adapted from track137.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in purple shorts and a dark top, kneeling on a mat in a gym beside an exercise bike, doing a right-side hip-mobility stretch: child's-pose-like forward reach, then a kneeling hip-opening position (one frame carries a red X overlay marking a wrong position). Clothed throughout, no other person.

## Tracks (every frame at 30 fps; CSV row counts include header in the tracker printout — counts below are detected frames out of 486)
- Pose, 33 landmarks: [v142_pose.csv](sandbox://workspace/video-mocap/video142/v142_pose.csv) — **474/486**
- Face mesh, 478 landmarks: [v142_face_mesh.csv](sandbox://workspace/video-mocap/video142/v142_face_mesh.csv) — **0/486**
- Face blendshapes, 52 categories: [v142_face_blendshapes.csv](sandbox://workspace/video-mocap/video142/v142_face_blendshapes.csv) — **0/486**
- Eyes/lips derived table: [v142_eyes_lips.csv](sandbox://workspace/video-mocap/video142/v142_eyes_lips.csv) — **0/486**
- Hands, 2×21: [v142_hands.csv](sandbox://workspace/video-mocap/video142/v142_hands.csv) — **314/486** frames with at least one hand
- Silhouette + body parameters: [v142_body_params.csv](sandbox://workspace/video-mocap/video142/v142_body_params.csv) — **486/486** rows

## Body parameters (honesty rules)
- Filter: upright filter 305/486 pass; horizontal-adapted filter 468/486 — subject is kneeling/stretching on a mat, face down for most of the clip, so medians are projection-affected
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median_upright": 0.2433, "hip_width_pose_norm_median_upright": 0.149, "hip_cx_median_horiz": 0.3286, "hip_cy_median_horiz": 0.5847, "hip_cx_range_horiz": [0.1778, 0.6487], "hip_cy_range_horiz": [0.4575, 0.7888]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder_px": 375.5, "hip_px": 269.5, "waist_px": 360.5, "chest_px": 351.5, "thigh_px": 577.0, "calf_px": 491.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0068, "shoulder_width_sd": 0.0141, "hip_cy_sd": 0.0083} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in kneeling/side profile, clothed; lobe separation / crack line NOT VISIBLE as a separation line in this pose; no 3D depth claimed.
- Thigh gap NOT MEASURABLE (only 1 mask thigh-gap row in 486 frames; kneeling pose, legs folded — no gap figure reported). Knee visibility: left knee >=0.5 on 73/486 frames, right knee 205/486 (knees folded/occluded in the stretch). Hands: 314/486 frames (both hands on the mat in the stretch). Segmentation frames 476/486. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Kneeling hip-mobility / child's-pose stretch range of motion — a reference for kneeling stretch poses and hip-opening transitions, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Face layer must come from another source (0 face frames — face is down toward the mat).

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
