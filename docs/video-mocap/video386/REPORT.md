# Video 386 — REPORT

## Source
- Reel (verbatim, as sent): https://www.facebook.com/reel/4906840122883481
- Batch: FB 15-link batch (batch15), link 12. Duplicate-checked first: reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list.

## Download (pinned route)
- File: `v386.mp4` — 15,647,223 B, AV1, 1080x1920, 30 fps, 15.05 s, SHA-256 `a3a8d3d70edadab2e01e0511ef2ea9d3e298c50399bdda21c18a580be403a0ed`.
- Working copy (AV1 reads 0 frames in OpenCV): `v386_h264.mp4` — 16,622,543 B, H.264, SHA-256 `588c6d5f00b862d61cb08e615189de2107ed6e91d3fb5a6099672c886245280b`, tracked from this copy.

## Content (from check frames 0/112/225/338/450, viewed)
- One woman indoors, white "New York" tee, black waist trainer/corset + black bottoms, bonnet with rollers, posing and swaying in place: adjusting her rollers at the start, then hip sway / body roll with hands on waist and hips, turning side to side.
- Single continuous take, no cuts (ffmpeg gt(scene,0.35) via pts_time: none).
- Face performance (moderate, sustained): smileRight 0.7415 @f447, browInnerUp 0.6635 @f97, jawOpen 0.4093 @f267, pucker only 0.2899 @f445, blinks ~0.73-0.74. CheekPuff max 0.0002 — the known dead channel, NOT a real reading.
- No tongue column exists in this tracker output.

## Tracks (451 rows, every frame)
- Pose, 33 landmarks: **451/451**. Hips real (median visibility 0.99), knees real (0.66-0.72), ankles EXTRAPOLATED (median visibility 0.09-0.14 — lower legs cropped/out of frame), so no foot/ankle track is claimed.
- Face mesh, 478 landmarks: **447/451**; face blendshapes, 52 categories: **447/451**.
- Eyes/lips derived table: **447/451**.
- Hands, 2x21: **404/451** (2 hands: 218, 1 hand: 186) — hair/roller adjusting, waist/hip placement.
- Silhouette + body parameters: 451 rows; widths are clothed spans (tee/corset) in pixels/normalised units, NOT cm; circumferences are pi x width proxies only. The corset compresses the waist silhouette — waist widths here are garment shape, never anatomy.
- Jiggle/volume/mass proxies (`v386_jiggle_volume.json`): hips_vertical amp 0.0079 @ ~1.14 Hz, shoulders_vertical 0.0040 @ ~0.94 Hz, hip-width 0.0227, waist-width 0.0502 — small, sway-paced motion, NOT tissue jiggle. Volume proxy (relative index only): mean 0.2329, std 0.1226, n=451. Mass proxy: relative index only, never kg.

## Catalog mapping (all-videos rule)
- Faces catalog: smile, brow, jaw, blink = TRACKED here (moderate range, sustained — a good natural-performance reference, not an extreme-expression one). CheekPuff/cheek suck (AU35), noseSneer, cheekRaise = still OWED (dead channels).
- Acts catalog: posing + hip sway / body roll in place, with hand placement. Pairs with 152/161/171/333 hip-sway references. NOT a walk (in place), NOT a dance routine, NOT a poke clip.

## Lesson
- The strongest all-round clip in this batch: pose + face + hands all above 89% on one continuous take. That combination is rarer than it looks — most clips trade one channel for another.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
