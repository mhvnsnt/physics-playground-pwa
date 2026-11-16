# Video 387 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1CG2onGcaX/
- Canonical reel: https://www.facebook.com/reel/1557688869716926/
- Batch: FB 15-link batch (batch15), link 13. Duplicate-checked first: share code and reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list.

## Download (pinned route)
- File: `v387.mp4` — 3,845,674 B, VP9, 720x1280, 26.605 fps, 20.22 s, SHA-256 `ebd6427b0970da7ff2223af2b477d6d4b6b19f69e80d4c7ee1115daa48df49eb`.
- Tracking source: the VP9 original directly (VP9 reads fine in OpenCV; no H.264 copy needed). Tracker note: the first tracker run crashed instantly with a transient `cv2 has no attribute VideoCapture` error; a re-test showed cv2 importing normally, and the re-run tracked all 538 frames. The crash was transient load-related, not a file problem.

## Content (from check frames 0/134/269/404/537, viewed)
- One woman, EXTREME FACE CLOSE-UP, head-and-shoulders, white robe with red hearts, with a large black glasses FILTER overlaid on her face (drawn filter glasses, not real glasses).
- Single continuous take, no cuts (ffmpeg gt(scene,0.35) via pts_time: none).
- Face performance to camera: tongue-out at the very start (f0, tongue plainly visible — NOT tracked, no tongue column exists in this tracker output), then talking/singing mouth motion, smiles, eye closes, brow movement through the clip.
- Face peaks: mouthPucker 0.97 @f53, mouthSmile 0.94 @f502 / 0.93 @f423, browInnerUp 0.80 @f409, jawOpen 0.54 @f18, blinks 0.88/0.73. CheekPuff max 0.0007 — the known dead channel, NOT a real reading.
- CAVEAT: the filter glasses sit over the eyes/brows, so eye and brow channels are filter-influenced estimates, not bare-face measurements. Pucker/smile/jaw channels (mouth region, unfiltered) are the reliable ones here.

## Tracks (538 rows, every frame at 26.605 fps)
- Pose, 33 landmarks: **536/538** — head/shoulders crop only; hip landmarks are EXTRAPOLATED (median visibility < 0.5), so no hip/body track is claimed.
- Face mesh, 478 landmarks: **538/538**; face blendshapes, 52 categories: **538/538** — the filter does NOT break the face track.
- Eyes/lips derived table: **538/538** (with the filter caveat above for eye/brow rows).
- Hands, 2x21: **0/538** — hands never in frame (head-only crop), real gap.
- Silhouette + body parameters: 538 rows; body below the shoulders NOT MEASURABLE (crop). Volume proxy: none computable — null, not zero. Mass proxy: relative index only, never kg.
- Jiggle proxies (`v387_jiggle_volume.json`): shoulders_vertical amp 0.0136 @ ~1.03 Hz (head-motion rhythm, not tissue jiggle). Hip entries marked EXTRAPOLATED, not usable.

## Catalog mapping (all-videos rule)
- Faces catalog: mouthPucker (near-maximum), mouthSmile, browInnerUp, eyeBlink, jawOpen = TRACKED here — a top-tier face-driver reference, joining 143/168/380. Tongue-out is VISIBLE at f0 but UNTRACKED (no tongue column) — reference only, same limit as 168. CheekPuff/cheek suck (AU35), noseSneer, cheekRaise = still OWED (dead channels).
- Acts catalog: face performance / talking-singing to camera. NOT a walk, NOT a dance, NOT a poke clip.

## Lesson
- An extreme close-up with a face filter still tracks the face fully — filters are not a tracker blocker here (contrast video 214, where a physical mask + extreme crop gave face 0). The reliable channels are the unfiltered mouth ones; eye/brow rows carry the filter caveat.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
