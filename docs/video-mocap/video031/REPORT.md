# Video 031 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1AAU9fsJtE/
- Canonical reel: https://www.facebook.com/reel/1AAU9fsJtE
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (timeout; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v031.mp4 — 6,352,821 B, H.264, 720×1280, 29.97 fps, 13.56 s (ffprobe), 406 frames tracked (OpenCV read).
- SHA-256: `ded74dc0de414c29794f052cff1fda96e6f1d7c7040c4f340083e59b68c09511`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track031.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a blue bikini standing in a shallow river pool at the base of a waterfall, surrounded by trees. She turns in the water, then wades and swims away from the camera into deeper water, ending small and distant in the pool. The subject is side/back-on for most of the clip and shrinks steadily as she moves away; her lower body is under water for much of it. Single subject, outdoors, daylight.

## Tracks (every frame at source fps; counts are detected frames out of 406)
- Pose, 33 landmarks: v031_pose.csv — **232/406**
- Face mesh, 478 landmarks: v031_face_mesh.csv — **0/406**
- Face blendshapes, 52 categories: v031_face_blendshapes.csv — **0/406**
- Eyes/lips derived table: v031_eyes_lips.csv — **0/406**
- Hands, 2×21: v031_hands.csv — **158/406** frames with at least one hand (22 with both hands)
- Silhouette + body parameters: v031_body_params.csv — **406/406** rows (334 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 66/406 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.1643, hip width 0.1004 (upright filter); hip centre median (all pose frames) cx 0.6391, cy 0.6679, cx range [0.5139, 0.711], cy range [0.5837, 0.7263]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 135.5, hip_px: 153.0, waist_px: 154.0, chest_px: 161.0, thigh_px: 62.5, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0092, "shoulder_width_sd": 0.0102, "hip_cy_sd": 0.0084} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind while wading (swimwear, back view in mid-clip); no 3D depth claimed.
- Thigh gap: Thigh gap NOT MEASURABLE (only 6/406 rows have a thigh row; legs submerged in water and distant for most of the clip — no gap figure reported).
- Knees: left knee visibility ≥0.5 on 116/406 frames, right knee 21/406. Hands: 158/406 frames. Segmentation frames 334/406. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Wading/swimming-away locomotion in water: a reference for moving through waist-deep water, turning, and receding from camera — but the lower body is water-occluded, so leg/knee data below the hips is unreliable here.
- Distance scaling: the subject shrinks from near to far across the clip, so normalised widths fall steadily; do not read those as body-shape change.
- Face layer must come from another source (0 face frames — side/back/distant throughout).
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
