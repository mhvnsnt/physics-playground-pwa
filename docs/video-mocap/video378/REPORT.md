# Video 378 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1DSMNRjxjt/
- Canonical reel: https://www.facebook.com/reel/1410348454540184/
- Batch: FB 15-link batch (batch15), link 4. Duplicate-checked first: share code and reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list.

## Download (pinned route)
- File: `v378.mp4` — 3,625,976 B, AV1, 1440x2560, 30 fps, 15.6 s, SHA-256 `82f379aa3f149d7548f6cfc4ef0220edeacfe9fd78d07dfb94ddddf788e8e059`.
- Working copy (AV1 reads 0 frames in OpenCV): `v378_h264.mp4` — 7,076,440 B, H.264, tracked from this copy.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.

## Content (from check frames 0/117/234/351/467, viewed)
- One woman, head-and-shoulders selfie indoors, long blonde hair, pink top, puffy lavender headband. On-screen text: "Whatcha know about a pizza dog?"
- Single continuous take, no cuts (ffmpeg scene detection gt(scene,0.35): none).
- Action: she holds up a pizza-dog (food on a stick), takes bites — side-profile bite around f234 — and chews through the rest of the clip. This is an ORAL activity reference: bite / hold / chew cycle with jaw, lip, and cheek motion.
- Face performance: smile peaks early (mouthSmileRight 0.943 @f60), browInnerUp 0.921 @f109, jawOpen 0.778 @f40 (bite opening), mouthPucker 0.920 @f288 (chewing/pursing), blinks present (eyeBlink ~0.74-0.76). CheekPuff max 0.0023 — the known dead channel in this tracker output, NOT a real zero-cheek reading.
- No tongue column exists in this tracker output, so any visible mouth interior during bites is NOT in any CSV — never inferred.

## Tracks (468 rows, every frame)
- Pose, 33 landmarks: **468/468** — but hip landmarks are EXTRAPOLATED in this head-and-shoulders crop (median visibility 0.006, 0% of frames >= 0.5), so no hip/body track is claimed from them. Shoulder landmarks are real (median visibility 0.97-0.99).
- Face mesh, 478 landmarks: **300/468**; face blendshapes, 52 categories: **300/468**.
- Eyes/lips derived table: **300/468** (same face frames).
- Hands, 2x21: **83/468** (1 hand: 79, 2 hands: 4) — hand holding the food at frame edges.
- Silhouette + body parameters: 468 rows; shoulder mask width only. Body below the shoulders is NOT MEASURABLE (crop) — no waist/hip/thigh widths, no thigh gap, buttocks NOT VISIBLE (front head-and-shoulders view), never inferred.
- Jiggle/volume/mass proxies (`v378_jiggle_volume.json`): shoulders_vertical amp 0.0101 norm @ ~0.91 Hz (real landmarks). Hip jiggle entries are marked EXTRAPOLATED, not usable. Volume proxy: none computable (no chest/waist/hip widths) — reported as null, not zero. Mass proxy: relative index only, never kg; no true mass measured from 2D video.

## Catalog mapping (all-videos rule)
- Faces catalog: jawOpen, mouthPucker, browInnerUp, mouthSmile, eyeBlink = TRACKED here. CheekPuff/cheek suck (AU35), noseSneer, cheekRaise = still OWED (dead channels, not fixed by more clips).
- Acts catalog: oral activity — eating/biting/chewing (bite/hold/chew timing). NOT a walk, NOT a dance, NOT a poke clip. No poke/contact timing is taught here.

## Lesson
- A food-bite clip is a strong jaw/lip/cheek timing reference for oral mechanics, and pairs with the lemon fill/hold/drop work as the chewing counterpart. It teaches nothing about body, walk, or poke.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
