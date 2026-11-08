# Video 388 — REPORT

## Source
- Reel (verbatim, as sent): https://www.facebook.com/reel/1092520250427696
- Batch: FB 15-link batch (batch15), link 14. Duplicate-checked first: reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list.

## Download (pinned route)
- File: `v388.mp4` — 1,889,085 B, AV1, 576x1024, 30 fps, 7.78 s, SHA-256 `22aff5f9ac96dc9a0744f2d302959171eb460fef7e9a87d0752f616d03765d00`. (Note the actual pixels: 576x1024 — a lower-resolution source than a 720P label would imply; always ffprobe-verified, per the standing quality-label warning.)
- Working copy (AV1 reads 0 frames in OpenCV): `v388_h264.mp4` — 2,149,776 B, H.264, SHA-256 `39dc0399cd25605541535764144fa3ada39befcbd0aec9fcbbb7ab2dd132b11f`, tracked from this copy.

## Content (from check frames 0/58/116/175/232, viewed)
- One woman at an indoor axe-throwing lane, striped sweater, beige pants, glasses: faces the camera holding an axe, turns to the target, raises the axe overhead with both hands (f116, back view), throws it at the target board, then walks toward the target (f232, rear view).
- Single continuous take, no cuts (ffmpeg gt(scene,0.35) via pts_time: none).
- Face 5/233 is REAL: only the opening frontal frames show her face; the rest is back view. Hands 1/233 is a TRACKER MISS, not an absence: her hands are plainly visible gripping the axe (f116) and at her sides, but motion blur + back view + the axe handle defeat the hand detector on all but one frame. Do not quote "hands 1" as "no hand motion in clip" — the pose track carries the arm motion instead.

## Tracks (233 rows, every frame)
- Pose, 33 landmarks: **208/233** — drops in throw-motion-blur frames and where the lane barrier occludes the lower body; real gaps.
- Face mesh / blendshapes / eyes-lips: **5/233** (opening frames only) — no face peaks are quoted from 5 frames.
- Hands, 2x21: **1/233** (tracker miss, see above).
- Silhouette + body parameters: 233 rows; widths are clothed spans in pixels/normalised units, NOT cm; circumferences are pi x width proxies only.
- Jiggle/volume/mass proxies (`v388_jiggle_volume.json`): hips_vertical amp 0.0264 @ ~0.58 Hz, shoulders_vertical 0.0119 @ ~1.02 Hz, hip-width 0.1129 — throw + walk motion, NOT tissue jiggle. Volume/mass proxies: relative indices only, never litres/cm/kg.

## Catalog mapping (all-videos rule)
- Faces catalog: nothing usable here (face 5 frames).
- Acts catalog: PROP ACTION — two-handed overhead axe throw + walk to target. The library's first axe-throw timing reference (wind-up, overhead raise, release, follow-through, walk). Pairs with 144's pole-dance as prop references. NOT a walk cycle (short walk to target only), NOT a dance, NOT a poke clip.

## Lesson
- A prop throw is worth tracking even with weak face/hands: the pose track alone gives wind-up/release timing that no face clip can. Report the hand miss honestly rather than letting "1 hand frame" mislead the next reader.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
