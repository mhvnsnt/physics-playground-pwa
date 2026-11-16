# Video 382 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1CVbFBADy3/
- Canonical reel: https://www.facebook.com/reel/1421948686271666/
- Batch: FB 15-link batch (batch15), link 8. Duplicate-checked first: share code and reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list.

## Download (pinned route)
- File: `v382.mp4` — 6,896,454 B, AV1, 1080x1920, 30 fps, 22.01 s, SHA-256 `45e1495a610ed9c7d4a989adef12be95e1e57805e8e98506741f298aaaca547d`.
- Working copy (AV1 reads 0 frames in OpenCV): `v382_h264.mp4` — 13,134,376 B, H.264, SHA-256 `995c86377c80b9397decf4f8958eedfc86b5c10263306e94692b2447ee404541`, tracked from this copy.

## Content (from check frames 0/110/165/330/495/511/512/659, viewed)
- One woman, two parts in one clip:
  - Part A (0-93): frontal in a tiled bathroom/locker area, grey top, black leggings, adjusting her top, smiling/talking to camera. ALL face peaks live here: browInnerUp 0.968 @f56, jawOpen 0.854 @f94 (cut frame), smile 0.83 @f7-10, pucker 0.561 @f96 (transition frame).
  - Part B (94-659): gym floor, dumbbell squats — dumbbells held at the shoulders, deep squat reps, side view (f110, f330) and rear-side view (f511, f659). Other gym users are visible in the background/mirrors; the tracker follows the lead subject only (single-pose rule), background people are NOT tracked.
- The ffmpeg scene detector's 0.35 cut list (pts_time method) is [94] only. Do not split the squat sequence at 512 — there is no cut there.
- Face is 101/660 because Part B is back/side view — real gaps, not filled.

## Tracks (660 rows, every frame)
- Pose, 33 landmarks: **659/660** (one frame missed).
- Face mesh, 478 landmarks: **101/660**; face blendshapes, 52 categories: **101/660** — all in Part A.
- Eyes/lips derived table: **101/660**.
- Hands, 2x21: **186/660** (1 hand: 140, 2 hands: 46) — dumbbell grip + top adjustment.
- Silhouette + body parameters: 660 rows; mask widths are clothed spans (leggings/top) in pixels/normalised units, NOT cm; circumferences are pi x width proxies only. Thigh gap: not quoted — squat stance + leggings make it a stance artefact, not anatomy.
- Jiggle/volume/mass proxies (`v382_jiggle_volume.json`): hips_vertical amp 0.0332 @ ~0.55 Hz, shoulders_vertical 0.0443 @ ~0.55 Hz, hip-width 0.0476, waist-width 0.0750, chest-width 0.0742 — these are SQUAT-CYCLE motion (rep frequency ~0.55 Hz), not tissue jiggle; do not quote them as jiggle. Volume proxy (relative index only): mean 0.1794, std 0.1210, n=658 — spread reflects camera angle changes across the two parts. Mass proxy: relative index only, never kg.

## Catalog mapping (all-videos rule)
- Faces catalog: brow, jaw, smile, blink = TRACKED in Part A. CheekPuff max 0.0008 — dead channel, still OWED with cheek suck (AU35), noseSneer, cheekRaise.
- Acts catalog: gym exercise — dumbbell squat cycle (lower-body strength motion, full-body pose). Pairs with video 218's lat-pulldown as the batch's second full-body gym reference. NOT a walk, NOT a dance, NOT a poke clip.

## Lesson
- The squat cycle (hip/knee flexion timing at ~0.55 Hz) is a clean lower-body motion reference, and the opening frontal part is a strong brow/jaw/smile face reference. Keep the two parts labelled separately — never average Part A's face with Part B's body.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
