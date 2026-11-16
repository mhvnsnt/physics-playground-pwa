# Video 196 — Miss Anjela page, grid tile 23 (992 views) — TRACKED, FEMALE SINGLE

## Identity
- Page: Miss Anjela (Facebook profile 61574768731891, Entertainment website)
- Reel: https://www.facebook.com/reel/1171546378867083/
- Grid views: 992
- Download: yt-dlp first try, no login/cookie/browser. Owner/caption: none returned, none invented.

## File facts (verified)
- File: `v196.mp4` — 3,412,505 B, VP9, 540×960, 30 fps, 14.000 s, 420 frames
- SHA-256: `28cf7ecfb61fab94a68cf9d316556621610075e49377944f0d644d93b5f676af`
- VP9 reads all 420 frames in OpenCV on this VM, so tracking ran on v196.mp4 directly; no H.264 working copy needed.
- Tracker: MediaPipe Tasks API (pose 33, face 478 + 52 blendshapes, hands 2×21, selfie segmenter), every frame at 30 fps, via `track196.py`.

## Content (frame checks 0/105/210/315/419)
- Single woman, alone, outdoors: colourful tube top + black shorts + sandals, long curly dark hair.
- Opens at a doorway (white textured wall, room number sign), holding a phone, then walks away from camera down a brick garden path, back to camera for most of the clip, turning to a side view near the end.
- One continuous take, no cut to a different scene, no second person. A genuine walk-away + turn reference — the most locomotion-useful clip in this batch so far.
- No male footage, no group, no non-person cutaway.

## Tracks (420 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **414/420** (6 undetected frames)
- Face mesh, 478 landmarks: **1/420** — back to camera throughout; nothing filled in
- Face blendshapes, 52 categories: **1/420** — verified: no tongue column in this tracker's output in any case
- Eyes/lips derived table: **1/420** (same reason)
- Hands, 2×21: **168/420** frames with a hand (arms at sides, swinging while walking)
- Silhouette + body parameters: **420 rows**, mask on 420/420

## Body parameters — honesty rules (normalised/pixel units only, NOT cm, no 3D depth)
- Pose widths (single subject, but camera distance changes as she walks away — widths shrink with distance, so medians mix near and far): shoulder median 0.2746, hip median 0.1857 (normalised).
- Mask row medians, pixels on a 540 px frame (NOT anatomical widths; distance varies): shoulder 199, chest 273.5, waist 229.5, hip 243, thigh 218 (329 rows), calf 131 (262 rows). CSV circumference columns are π × row width, pixels only.
- Thigh gap: NOT MEASURABLE as a clean frontal gap (rear view, walking, thighs touch/overlap in most frames; no frontal gap rows claimed).
- Hip-centre: x 0.378–0.650, y 0.471–0.792 — the y-range is the walk-away path down the path (camera follows, subject scale changes); first hip_cx 0.5082, last 0.5709.
- Buttocks visible in rear view (shorts); no separation measurement claimed from 2D video, no 3D depth claimed.
- Tissue jiggle: NOT MEASURED (width variation is walk + camera distance, motion-dominated).

## Blender/gameplay lesson (only what is visible)
- A real walk-away reference: doorway exit → walk down a path, back view, natural arm swing, turn to side at the end. Useful as a locomotion layer (walk-away gait, arm swing, turn) — unlike most clips in this batch, this one actually walks.
- NOT a face reference (back to camera), NOT a frontal-pose reference. NOT a poke/contact reference — **no poke, press, or dent appears; it teaches no dent/press timing and must not be used for belly-poke parameters.**
- Any clip from it must be labelled FEMALE SINGLE + REAR-VIEW WALK.

## Deliverables in this folder
- `v196.mp4`, `track196.py`, `v196_pose.csv`, `v196_face_mesh.csv`, `v196_face_blendshapes.csv`, `v196_eyes_lips.csv`, `v196_hands.csv`, `v196_body_params.csv`, frame checks in `frames/` (check_1–5 = frames 0/105/210/315/419), `video196_motion_notes.json`.

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed.
