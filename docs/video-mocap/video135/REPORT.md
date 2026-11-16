# Video 135 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1C7D9qPhVg/
- Canonical reel: https://www.facebook.com/reel/1642391704295605
- Owner/caption: **Fit With Marylyn** — Different ways of Arching (flexibility)
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered 135 in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v135.mp4](sandbox://workspace/video-mocap/video135/v135.mp4) — 3,721,508 B, H.264, 720×1280, 30 fps, 23.033 s, 691 frames (ffprobe).
- SHA-256: `a7e73107ba98b8eda707b666bb228a26258afebea87b8763df94824336f2e14b`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track135.py](sandbox://workspace/video-mocap/video135/track135.py) (adapted from track137.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a blue top and shorts on a bright green mat in a living room, demonstrating different arching variations: hands-and-knees back arch, then lying/side positions with a leg raised. On-screen text: 'Different ways of Arching'. Clothed throughout, no other person.

## Tracks (every frame at 30 fps; CSV row counts include header in the tracker printout — counts below are detected frames out of 691)
- Pose, 33 landmarks: [v135_pose.csv](sandbox://workspace/video-mocap/video135/v135_pose.csv) — **691/691**
- Face mesh, 478 landmarks: [v135_face_mesh.csv](sandbox://workspace/video-mocap/video135/v135_face_mesh.csv) — **0/691**
- Face blendshapes, 52 categories: [v135_face_blendshapes.csv](sandbox://workspace/video-mocap/video135/v135_face_blendshapes.csv) — **0/691**
- Eyes/lips derived table: [v135_eyes_lips.csv](sandbox://workspace/video-mocap/video135/v135_eyes_lips.csv) — **0/691**
- Hands, 2×21: [v135_hands.csv](sandbox://workspace/video-mocap/video135/v135_hands.csv) — **124/691** frames with at least one hand
- Silhouette + body parameters: [v135_body_params.csv](sandbox://workspace/video-mocap/video135/v135_body_params.csv) — **691/691** rows

## Body parameters (honesty rules)
- Filter: horizontal-adapted (upright filter 0/691 — subject is horizontal: hands-and-knees, lying, side profile)
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.0366, "hip_width_pose_norm_median": 0.0331, "hip_cx_median": 0.5759, "hip_cy_median": 0.8469, "hip_cx_range": [0.4857, 0.7143], "hip_cy_range": [0.6766, 0.8655]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {"shoulder_px": 282.0, "hip_px": 329.0, "waist_px": 329.0, "chest_px": 328.0, "thigh_px": 287.0, "calf_px": 228.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0037, "shoulder_width_sd": 0.0093, "hip_cy_sd": 0.004} — motion-dominated by pose transitions; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in side profile, clothed (shorts); lobe separation / crack line NOT VISIBLE as a separation line in side profile; no 3D depth claimed.
- Thigh gap NOT MEASURABLE as a frontal gap (side profile, kneeling/lying — mask thigh-row intervals are not a frontal thigh gap, so no gap figure is reported). Knee visibility: left knee >=0.5 on 691/691 frames, right knee 447/691 (right leg often folded/occluded). Segmentation frames 676/691.

## Blender / gameplay lessons (only what is visible)
- Spine arch range of motion in hands-and-knees and lying positions — a reference for spine/back-bend poses and back-arch idle variants, NOT a walk or a poke reference.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.
- Pose widths collapse in side profile (shoulder median 0.0366, hip 0.0331 normalised) — projection artefacts, NOT anatomical widths; do not use these as body measurements.
- Face layer must come from another source (0 face frames — face is down/away for most of the clip).

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
