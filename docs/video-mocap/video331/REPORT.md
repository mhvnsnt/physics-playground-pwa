# Video 331 — REPORT

- Share: https://www.facebook.com/share/r/19yCHtY9ix/
- Canonical reel: https://www.facebook.com/reel/3623478867815018/
- File: `v331.mp4`, 6,305,451 B, AV1, 1080×1920, 30 fps, 10.7 s, 321 frames
- SHA-256: `8ff042d3615a24200b8c0ac801b941b92bf2975acb8dd48143ec25dd3155c0c7`
- H.264 working copy: `v331-h264.mp4`, 5,984,247 B, full 1080×1920 (AV1 returns 0 frames in OpenCV here)
- Tracker: `track331.py` (pose 33 + face 478 + 52 blendshapes + eyes/lips + hands 2×21 + selfie mask), every frame
- Index: claimed 331 by the 7-link batch job 2026-11-04 evening

## Content (viewed frames — one woman, indoor posing, single take)

Woman in a red tee (white lettering) and black leggings, barefoot, in a carpeted living room (doorway, plant, framed pictures behind her). Full-body posing to camera: front view with hands on hips/waistband, slow turn to a side/three-quarter profile view, back to front, ending on a strong held pout at camera. No scene cuts (single continuous take; frames 0/80/160/240/320 all same room, same outfit, continuous motion).

## Track counts (321 rows)

- Pose: 321/321. Face mesh: 300/321. Hands: 281/321.
- Blendshapes: 55 columns, no tongue column.
- Blendshape peaks: mouthPucker max 0.9944 @ f320 (the end pout); jawOpen max 0.7156 @ f313; browInnerUp max 0.9959 @ f260; smile max ~0.62 @ f54–64.

## Honesty labels

- Label: FEMALE, single segment, full-body indoor posing.
- Body numbers are pixel projections on a 1080 px frame, never cm. Thigh gap: thighs touch in stance (no gap visible in viewed frames) — a pose result, not an anatomical measurement.
- Buttocks: visible as a profile region in the side-turn frames only — no lobe/crack measurement is claimed.
- Jiggle: NOT MEASURED. No poke, press, or dent appears — this video must not be used for belly-poke parameters.
- No retarget claimed. MediaPipe-derived 2D estimates only, not ARKit/Rokoko/face-suit.

## Lesson for the game

- Posing/turn reference: front → side-profile → front weight shift, hands-on-waistband idle pose, plus a held-pout expression ending (pucker 0.9944 — one of the strongest pouts in the library, pairs with 328's 0.9307).
- NOT a walk-cycle, gym, or poke reference.
