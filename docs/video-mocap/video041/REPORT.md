# Video 041 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1Cjp9BABBw/
- Canonical reel: https://www.facebook.com/reel/273697292215987
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (cannot_parse_data; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v041.mp4 — 8,769,604 B, H.264, 720×1280, 30 fps, 31.9 s (ffprobe), 953 frames tracked (OpenCV read).
- SHA-256: `2d7180df66bf19727f62d42da04f6b2b2edcbd4857c31a6223dd7cadce312a73`
- H.264 working copy USED: tracking ran on v041-h264.mp4 (libx264 re-encode of the verified v041.mp4, 720x1280, 30 fps, 31.79 s). Reason: the first tracking attempt on the source stalled at frame 3 under heavy VM load (OpenCV ffmpeg stream timeout + partial-file errors in track041.log), even though ffprobe counts 953 frames in the source itself. The re-encoded copy then tracked all 953 frames cleanly. Tracker script: track041b.py (same tracker, VIDEO pointed at v041-h264.mp4).
- Tracker: track041b.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One tattooed woman in white swimwear outdoors against a green foliage wall with a neon sign, filmed close and handheld. She pours water from a bottle over herself, turns, and dances with her back to the camera, water dripping. She fills and exceeds the frame for much of the clip, and water/motion blur drops detection in places. Single subject.

## Tracks (every frame at source fps; counts are detected frames out of 953)
- Pose, 33 landmarks: v041_pose.csv — **454/953**
- Face mesh, 478 landmarks: v041_face_mesh.csv — **45/953**
- Face blendshapes, 52 categories: v041_face_blendshapes.csv — **45/953**
- Eyes/lips derived table: v041_eyes_lips.csv — **45/953**
- Hands, 2×21: v041_hands.csv — **444/953** frames with at least one hand (23 with both hands)
- Silhouette + body parameters: v041_body_params.csv — **953/953** rows (953 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 432/953 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.2989, hip width 0.1963 (upright filter); hip centre median (all pose frames) cx 0.5054, cy 0.6156, cx range [0.0902, 2.4349], cy range [0.2003, 1.2097]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 475.0, hip_px: 596.0, waist_px: 551.0, chest_px: 533.0, thigh_px: 719.0, calf_px: 560.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0376, "shoulder_width_sd": 0.0649, "hip_cy_sd": 0.0532} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the back-view dance sections (clothed in swimwear); no 3D depth claimed.
- Thigh gap: Thigh gap NOT MEASURABLE as a standing figure (only 73/953 rows have a thigh row; close framing and legs out of frame for much of the clip — no gap figure reported).
- Knees: left knee visibility ≥0.5 on 238/953 frames, right knee 82/953. Hands: 444/953 frames. Segmentation frames 953/953. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Close wet dance: water and motion blur drop pose detection to 454/953, so the track is partial — use it as a rhythm reference, not a continuous trajectory.
- Hand layer is strong (444/953, bottle-holding and arm movements) while face is thin (45/953); use hands, not face, from this clip.
- Hip landmarks run out of frame (hip_cx up to 2.43) — clamp trajectories to frame bounds before any reuse.
- No poke/press by another person appears (she pours water on herself only) — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
