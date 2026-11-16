# Video 040 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1DWiQADCov/
- Canonical reel: https://www.facebook.com/reel/201716421827779
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (cannot_parse_data; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v040.mp4 — 1,958,463 B, H.264, 720×960, 30 fps, 14.29 s (ffprobe), 428 frames tracked (OpenCV read).
- SHA-256: `edd91c9cc432659f58db1915090bda825b37cd03cdedfdf73091acc70e79e945`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track040.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One blonde woman in a pink heart-print long-sleeve outfit, bent forward with her back to a low camera indoors, swaying/dancing in place. The shot is a static extreme close-up: she fills and exceeds the frame throughout, so her head is cut off at the top and her legs below the frame. Single subject, no other person visible.

## Tracks (every frame at source fps; counts are detected frames out of 428)
- Pose, 33 landmarks: v040_pose.csv — **364/428**
- Face mesh, 478 landmarks: v040_face_mesh.csv — **22/428**
- Face blendshapes, 52 categories: v040_face_blendshapes.csv — **22/428**
- Eyes/lips derived table: v040_eyes_lips.csv — **22/428**
- Hands, 2×21: v040_hands.csv — **2/428** frames with at least one hand (0 with both hands)
- Silhouette + body parameters: v040_body_params.csv — **428/428** rows (428 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 341/428 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.2187, hip width 0.1292 (upright filter); hip centre median (all pose frames) cx 0.7124, cy 1.2751, cx range [0.4097, 2.6034], cy range [0.6154, 2.153]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 532.0, hip_px: 626.0, waist_px: 632.0, chest_px: 641.0, thigh_px: None, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0876, "shoulder_width_sd": 0.1433, "hip_cy_sd": 0.1396} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in close-up (clothed); the subject exceeds the frame, so no full-body or 3D depth claim is made.
- Thigh gap: Thigh gap NOT MEASURABLE (0/428 rows have a thigh row; legs are below/out of frame throughout — no gap figure reported).
- Knees: left knee visibility ≥0.5 on 3/428 frames, right knee 0/428. Hands: 2/428 frames. Segmentation frames 428/428. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Extreme-close framing warning: this clip is NOT usable for full-body proportions or clean trajectories — pose landmarks run out of frame (hip centre range up to 2.60) and the jiggle proxies are dominated by in/out-of-frame motion, not tissue movement.
- Only the close-range hip-sway rhythm is usable, and only as a rhythm reference.
- Face (22/428) and hands (2/428) are essentially absent; those layers must come from elsewhere.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
