# Video 383 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1DtpbERPqZ/
- Canonical reel: https://www.facebook.com/reel/1983113892608936/
- Batch: FB 15-link batch (batch15), link 9. Duplicate-checked first: share code and reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list.

## Download (pinned route)
- File: `v383.mp4` — 1,627,310 B, AV1, 1080x1920, 30 fps, 6.13 s, SHA-256 `9c04804173816db06671a0d4dc02a84df6a9d245a2f34f8a01beffb06fc62282`.
- Working copy (AV1 reads 0 frames in OpenCV): `v383_h264.mp4` — 2,810,289 B, H.264, SHA-256 `89bd3101fbdae403545827ba7aaa8b21e59b8f732791f20619fd034df9c1e8b9`, tracked from this copy.

## Content (from check frames 0/61/122/183, viewed)
- One woman, REAR VIEW indoors, black top, grey leggings, resistance band around the thighs, white sneakers, doing banded squat/lunge reps with arms extended forward. On-screen text: "I wish more women will understand that less is more only 30 minutes 3-5x a week and you have your hourglass".
- Single continuous take, no cuts (scene detection gt(scene,0.35) returns frame 0 only; all check frames show the same room and exercise).
- Face 0/184 is REAL: the camera only ever sees the back of her head. Hands 0/184 is REAL: arms are extended forward and hands fall at/over the frame edge and are never cleanly detected — nothing filled in.
- This is a back-view exercise reference — the exact back-view angle Jay's stars order asks for, here as a squat/lunge cycle.

## Tracks (184 rows, every frame)
- Pose, 33 landmarks: **184/184** — full-body rear view, the usable track here.
- Face mesh / blendshapes / eyes-lips: **0/184** (back of head only — no face claim of any kind).
- Hands, 2x21: **0/184** (see above).
- Silhouette + body parameters: 184 rows; mask widths are clothed spans (leggings/top) in pixels/normalised units, NOT cm; circumferences are pi x width proxies only. Buttocks: rear view present, but no separation/crack line is claimed from the silhouette — the leggings/band view does not show a separation line, recorded as NOT VISIBLE as a line, never inferred.
- Jiggle/volume/mass proxies (`v383_jiggle_volume.json`): hips_vertical amp 0.0180 @ ~1.48 Hz, shoulders_vertical 0.0125 @ ~1.48 Hz, hip-width 0.0490, waist-width 0.0604 — this is the SQUAT-REP cycle (~1.48 Hz), not tissue jiggle; do not quote as jiggle. Volume proxy (relative index only): mean 0.09455, std 0.02846, n=184. Mass proxy: relative index only, never kg.

## Catalog mapping (all-videos rule)
- Faces catalog: nothing tracked here (face 0) — no face entry changes.
- Acts catalog: gym exercise — banded squat/lunge cycle, rear view. Pairs with 382's dumbbell squats and 218's lat-pulldown as full-body gym references. NOT a walk, NOT a dance, NOT a poke clip, NOT a face clip.

## Lesson
- A short rear-view squat clip is a clean lower-body cycle reference precisely because the camera never moves: hip/knee timing is uncontaminated by camera motion. Its value is pose-only; it adds nothing to face, hands, or jiggle.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
