# Video 030 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/reel/723574550742664/?mibextid=9drbnH&s=yWDuG2&fs=e
- Canonical reel: https://www.facebook.com/reel/723574550742664
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (timeout; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v030.mp4 — 148,957,489 B, VP9, 1080×1920, 30 fps, 234.33 s (ffprobe), 7030 frames tracked (OpenCV read).
- SHA-256: `d650e505efa2414a3ad647f1190da5ecbbdd6c70c7b1c47f3507c9f33c4b8d22`
- No H.264 working copy needed (VP9 source reads fully in OpenCV). Range-split tracking: tracking ran in 4 frame ranges with track_range.py (same tracker, absolute frame numbers, seek by frame index; validated on v046 with identical merged counts and landmark values) and merged with batch2_merge.py into 7030 continuous frames 0..7029, verified per CSV kind. Part counts: q1 pose 1755/1758, q2 1585/1758, q3 984/1758, q4 1512/1756.
- Tracker: track_range.py (ranges) + track030.py (original full-file script, kept for reference) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman with braids in a black hoodie and pink patterned pants grocery shopping in a supermarket produce section, filmed in a handheld following shot (1080x1920). She walks the aisles pushing a red cart, stops to browse produce bins, holds avocados, bags potatoes, and walks on. Mostly back view, with front-view sections when she turns to the camera. Other shoppers appear in the background; the tracker follows her only.

## Tracks (every frame at source fps; counts are detected frames out of 7030)
- Pose, 33 landmarks: v030_pose.csv — **5836/7030**
- Face mesh, 478 landmarks: v030_face_mesh.csv — **106/7030**
- Face blendshapes, 52 categories: v030_face_blendshapes.csv — **106/7030**
- Eyes/lips derived table: v030_eyes_lips.csv — **106/7030**
- Hands, 2×21: v030_hands.csv — **898/7030** frames with at least one hand (225 with both hands)
- Silhouette + body parameters: v030_body_params.csv — **7030/7030** rows (6827 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 2631/7030 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.2644, hip width 0.1596 (upright filter); hip centre median (all pose frames) cx 0.6252, cy 0.6621, cx range [-0.2299, 1.5154], cy range [-0.1036, 0.976]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 327.0, hip_px: 347.0, waist_px: 376.0, chest_px: 392.0, thigh_px: 462.0, calf_px: 434.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.019, "shoulder_width_sd": 0.0302, "hip_cy_sd": 0.0222} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the back-view walking sections (clothed); no 3D depth claimed.
- Thigh gap: Thigh-gap rows 2313/7030, median 0 px; measured during walking/shopping, not a standing pose — not a standing gap figure.
- Knees: left knee visibility ≥0.5 on 3240/7030 frames, right knee 3586/7030. Hands: 898/7030 frames. Segmentation frames 6827/7030. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Natural shopping locomotion: walking with a cart, stopping, browsing, reaching, bagging, carrying — the best everyday walk reference in this batch, unlike the dance clips.
- Lead-subject caveat: other shoppers pass through the frame; the single-pose track stays on her, so check hip continuity before reuse.
- Face layer is thin (106/7030, mostly back view) and hip landmarks run out of frame where she passes close to the camera (hip_cx up to 1.52) — clamp trajectories to frame bounds before reuse.
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
