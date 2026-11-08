# Video 033 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/v/19wjFGWRTX/
- Canonical reel: https://www.facebook.com/reel/1428713222743780
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (incomplete_read; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v033.mp4 — 20,637,801 B, H.264, 720×1280, 30 fps, 206.14 s (ffprobe), 6182 frames tracked (OpenCV read).
- SHA-256: `4eba5af3ccb9a36516b33e3e9d58480271aecc27d781bf930bae70c88c41a33a`
- No H.264 working copy needed (source is H.264 and reads fully in OpenCV). Range-split tracking: after a VM reboot killed a full-file run at frame ~3960 (tracker writes CSVs only at the end, so that progress was lost), tracking was rerun in 4 frame ranges with track_range.py (same tracker, absolute frame numbers, seek by frame index; validated on v046 with identical merged counts and landmark values) and merged with batch2_merge.py into 6182 continuous frames 0..6181, verified per CSV kind. Part counts: q1 pose 1531/1546, q2 628/1546, q3 619/1546, q4 785/1544.
- Tracker: track_range.py (ranges) + track033.py (original full-file script, kept for reference) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a white unicorn onesie (hood with horn and ears, tie-dye belly patch) in a garage at dusk, static camera. She adjusts her hood close to the camera, leaves the frame (long empty-garage stretches), walks in the driveway far from the camera, and returns close to the camera at the end looking at her phone with the hood down. Single subject; the camera never moves. The 206-second length is mostly waiting, empty frame, and distant walking — not continuous dancing.

## Tracks (every frame at source fps; counts are detected frames out of 6182)
- Pose, 33 landmarks: v033_pose.csv — **3563/6182**
- Face mesh, 478 landmarks: v033_face_mesh.csv — **226/6182**
- Face blendshapes, 52 categories: v033_face_blendshapes.csv — **226/6182**
- Eyes/lips derived table: v033_eyes_lips.csv — **226/6182**
- Hands, 2×21: v033_hands.csv — **1594/6182** frames with at least one hand (329 with both hands)
- Silhouette + body parameters: v033_body_params.csv — **6182/6182** rows (6180 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 1974/6182 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.1675, hip width 0.128 (upright filter); hip centre median (all pose frames) cx 0.5453, cy 0.5299, cx range [0.1096, 0.8634], cy range [0.2959, 0.7307]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 192.5, hip_px: 242.0, waist_px: 171.0, chest_px: 178.0, thigh_px: 168.0, calf_px: 97.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0069, "shoulder_width_sd": 0.0121, "hip_cy_sd": 0.0117} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the opening close section (costume); no 3D depth claimed.
- Thigh gap: Thigh-gap rows 2332/6182, median 0 px (legs together where measurable); the costume and the distant/empty stretches make this a costume silhouette figure, not a body measurement.
- Knees: left knee visibility ≥0.5 on 3502/6182 frames, right knee 2369/6182. Hands: 1594/6182 frames. Segmentation frames 6180/6182. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Static-camera enter/exit/walk: a reference for walking toward the camera from far away (scale grows steadily) and for handling empty-frame gaps — do NOT interpolate pose across the empty stretches; use only the detected segments.
- Usable segments are the close opening (hood adjustment) and the final close phone section; the face layer (226/6182) comes almost entirely from the end, once the hood is down.
- Costume warning: all silhouette widths are onesie-inclusive, not body widths — do not use them for body proportions.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
