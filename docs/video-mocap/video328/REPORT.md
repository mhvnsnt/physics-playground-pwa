# Video 328 — REPORT

- Share: https://www.facebook.com/share/r/1EwavnDAfe/
- Canonical reel: https://www.facebook.com/reel/1654666319389272/
- File: `v328.mp4`, 3,702,215 B, VP9, 576×1024, 30 fps, 41.702 s, 1,251 frames
- SHA-256: `b06989937faff744dc9f6b02919bbb6c34ee2cf573e639efc6debd7a3e32e699`
- No H.264 copy needed (VP9 reads directly in OpenCV)
- Tracker: `track328.py` (pose 33 + face 478 + 52 blendshapes + eyes/lips + hands 2×21 + selfie mask), every frame
- Index: claimed 328 by the 7-link batch job 2026-11-04 evening

## Content (viewed frames, single segment — no scene cuts detected)

Single woman in a car, head-and-shoulders selfie, camera held TILTED, talking to camera with lip pouts, smiles, and glances. Long reddish hair, light pink top. One continuous take, no cut segments.

## Track counts (1,251 rows)

- Pose: 1,251/1,251. Face mesh: 1,251/1,251. Blendshapes: 1,251 rows, 55 columns, **no tongue column** (this tracker's blendshape output has no tongue value).
- Hands: 77/1,251 (hands mostly out of frame — a face selfie, not a hand reference).
- Blendshape peaks: mouthPucker max 0.9307 @ f1220 (late sustained pout); jawOpen max 0.6444 @ f868; smile max 0.9809/0.9671 @ f981/f970; browInnerUp max 0.9721 @ f0 (tracker saturation in close-up at the first frame — read with care).

## Honesty labels

- Label: FACE-ONLY + TILTED-CAMERA + CLOSE-CROP. Body below the chest is NOT MEASURABLE; pose rows below the head are close-up extrapolation — trust face dots only.
- Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Jiggle: NOT MEASURED.
- No poke, press, or dent appears — this video must not be used for belly-poke parameters.
- No retarget claimed. No cm measurements. MediaPipe-derived 2D estimates only, not ARKit/Rokoko/face-suit.

## Lesson for the game

- Talking/lip-sync face layer with a strong late pout moment, pairs with the 143/147/149/168 expression family.
- NOT a body, walk, dance, hand, or poke reference.
