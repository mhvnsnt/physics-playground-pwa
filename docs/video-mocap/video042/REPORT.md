# Video 042 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1EtcFthoVa/
- Canonical reel: https://www.facebook.com/reel/1337550523479988
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (cannot_parse_data; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v042.mp4 — 2,321,141 B, VP9, 720×1280, 59.98 fps, 11.2 s (ffprobe), 672 frames tracked (OpenCV read).
- SHA-256: `23ca7b18d447ca96850ee2884c6590fd020b516ab9a4c6a209f86e3923f93847`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track042.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
Group video, lead subject only: a woman in a white top and patterned shorts bent over a bed with her back to the camera, dancing with rhythmic hip movement in a bedroom (large '8' and 'S' balloons on the wall). A man walks in mid-clip and stands beside the bed. The tracker follows the woman only (num_poses=1); the man is not tracked. Her hands are on the bed and out of the track, and her face is turned away except for brief sideways glances.

## Tracks (every frame at source fps; counts are detected frames out of 672)
- Pose, 33 landmarks: v042_pose.csv — **565/672**
- Face mesh, 478 landmarks: v042_face_mesh.csv — **2/672**
- Face blendshapes, 52 categories: v042_face_blendshapes.csv — **2/672**
- Eyes/lips derived table: v042_eyes_lips.csv — **2/672**
- Hands, 2×21: v042_hands.csv — **0/672** frames with at least one hand (0 with both hands)
- Silhouette + body parameters: v042_body_params.csv — **672/672** rows (672 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 550/672 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.2643, hip width 0.2272 (upright filter); hip centre median (all pose frames) cx 0.6167, cy 0.6203, cx range [0.079, 0.6635], cy range [0.4934, 0.71]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 264.0, hip_px: 446.0, waist_px: 357.0, chest_px: 308.0, thigh_px: 484.0, calf_px: None}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0155, "shoulder_width_sd": 0.0222, "hip_cy_sd": 0.0107} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the bent-over dance pose (clothed); no 3D depth claimed.
- Thigh gap: Thigh-gap rows 370/672, median 0 px; the bent-over pose with the bed behind merges the silhouette at the thigh row, so this is not a clean standing gap figure.
- Knees: left knee visibility ≥0.5 on 372/672 frames, right knee 450/672. Hands: 0/672 frames. Segmentation frames 672/672. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Bent-over bed dance: a reference for a bent-over hip-motion pose with hands braced on a bed — distinct from the upright dances in this batch.
- Group caveat: a second person enters mid-clip; the single-pose track stays on the lead subject, so any frame where the tracker jumps to the man would read as a teleport — check hip_cx continuity before reuse.
- Face (2/672) and hands (0/672) are essentially absent; those layers must come from elsewhere.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
