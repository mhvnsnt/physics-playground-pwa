# Video 201 — Miss Anjela page, grid tile 28 (980 views) — TRACKED, FEMALE SINGLE

## Identity
- Page: Miss Anjela (Facebook profile 61574768731891, Entertainment website)
- Reel: https://www.facebook.com/reel/1331296662346767/
- Grid views: 980
- Download: yt-dlp first try, no login/cookie/browser. Owner/caption: none returned, none invented.

## File facts (verified)
- File: `v201.mp4` — 3,058,846 B, VP9, 540×960, 30 fps, 12.767 s, 383 frames
- SHA-256: `a1b6faaf59071c769eaa63795591834e35ec823e759169a70ed55ab5b99314a8`
- VP9 reads all 383 frames in OpenCV on this VM, so tracking ran on v201.mp4 directly; no H.264 working copy needed.
- Tracker: MediaPipe Tasks API (pose 33, face 478 + 52 blendshapes, hands 2×21, selfie segmenter), every frame at 30 fps, via `track201.py`.

## Content (frame checks 0/96/192/288/382)
- Single woman, alone, poolside (pool, stone deck, palms, umbrellas, resort buildings): colourful tie-dye bikini, sandals, long dark hair.
- Walks toward camera along the pool edge, turns (back view mid-clip), walks back toward camera. Frontal walk + turn + rear view in one continuous take, no cut to a different scene, no second person.
- One continuous take. No male footage, no group, no non-person cutaway.

## Tracks (383 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **383/383**
- Face mesh, 478 landmarks: **20/383** — frontal moments only; back-view and distant frames have no face; nothing filled in
- Face blendshapes, 52 categories: **20/383** — verified: no tongue column in this tracker's output in any case
- Eyes/lips derived table: **20/383** (same frames)
- Hands, 2×21: **195/383** frames with a hand (arm swing while walking)
- Silhouette + body parameters: **383 rows**, mask on 383/383

## Body parameters — honesty rules (normalised/pixel units only, NOT cm, no 3D depth)
- Pose widths (single subject, camera distance changes as she walks toward/away — medians mix near and far): shoulder median 0.1812, hip median 0.1301 (normalised).
- Mask row medians, pixels on a 540 px frame (NOT anatomical widths; distance varies): shoulder 156, chest 206, waist 183, hip 194, thigh 190 (261 rows), calf 122 (259 rows). CSV circumference columns are π × row width, pixels only.
- Thigh gap: NOT MEASURABLE as a clean frontal gap (walking, legs in motion, thighs touch/overlap in most frames; no frontal gap rows claimed).
- Hip-centre: x 0.416–0.695, y 0.455–0.661 — walk toward camera + turn path, not a straight-line walk.
- Buttocks visible in rear-view turn; no separation measurement claimed from 2D video, no 3D depth claimed.
- Tissue jiggle: NOT MEASURED (width variation is walk + camera distance, motion-dominated).

## Blender/gameplay lesson (only what is visible)
- A walk-toward-camera + turn reference: poolside walk, frontal approach, turn to back view, walk back — natural arm swing, hip sway in step. Useful as a locomotion layer (approach walk + turn) and a poolside posing reference.
- NOT a face reference (face only 20 frames), NOT a hand reference overall. NOT a poke/contact reference — **no poke, press, or dent appears; it teaches no dent/press timing and must not be used for belly-poke parameters.**
- Any clip from it must be labelled FEMALE SINGLE + POOLSIDE WALK/TURN.

## Deliverables in this folder
- `v201.mp4`, `track201.py`, `v201_pose.csv`, `v201_face_mesh.csv`, `v201_face_blendshapes.csv`, `v201_eyes_lips.csv`, `v201_hands.csv`, `v201_body_params.csv`, frame checks in `frames/` (check_1–5 = frames 0/96/192/288/382), `video201_motion_notes.json`.

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed.
