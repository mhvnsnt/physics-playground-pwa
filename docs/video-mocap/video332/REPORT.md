# Video 332 — REPORT

- Share: https://www.facebook.com/share/r/1Ew6Xw24Fs/
- Canonical reel: https://www.facebook.com/reel/1867124917587844/
- File: `v332.mp4`, 1,265,400 B, AV1, 540×960, 30 fps, 52.267 s, 1,568 frames
- SHA-256: `468d3ae45c178afae0823758a1c581c86eef5cdca4b3646127840849798ecd04`
- H.264 working copy: `v332-h264.mp4`, 4,787,420 B, full 540×960 (AV1 returns 0 frames in OpenCV here)
- Tracker: `track332.py` (pose 33 + face 478 + 52 blendshapes + eyes/lips + hands 2×21 + selfie mask), every frame
- Index: claimed 332 by the 7-link batch job 2026-11-04 evening

## Content (viewed frames — one woman, reclined face selfie, single take)

Woman reclined on a bed/couch (pillow and headboard behind her), red top, face-to-camera selfie with a tilted camera. Long continuous take of face expressions: tongue out long toward camera at the start, lips parted and pouting mid-clip, mouth open with half-closed eyes at the end. No scene cuts detected (ffmpeg, threshold 0.4) and frames 0/400/800/1200/1560 all show the same setting and subject — one segment.

## Track counts (1,568 rows)

- Pose: 1,568/1,568 — but this is a face-only selfie; pose rows are close-up extrapolation, NOT usable body data.
- Face mesh: 1,568/1,568. Hands: 1,218/1,568 (hand on head/hair in part of the clip).
- Blendshapes: 55 columns, no tongue column — the tongue is clearly visible at the start of the clip but is NOT tracked; tongue shape/direction must be keyed by hand if ever used.
- Blendshape peaks: mouthPucker max 0.9837 @ f1140; jawOpen max 0.7423 @ f595; smile max ~0.84 @ f118; browInnerUp max 0.958 @ f1467.

## Honesty labels

- Label: FEMALE, single segment, reclined face selfie.
- Body NOT MEASURABLE (face-only framing); thigh gap NOT MEASURABLE; buttocks NOT VISIBLE; jiggle NOT MEASURED.
- No poke, press, or dent appears — this video must not be used for belly-poke parameters.
- No retarget claimed. No cm measurements. MediaPipe-derived 2D estimates only, not ARKit/Rokoko/face-suit.

## Lesson for the game

- Long-form face-expression reference: sustained tongue-out, pout, and half-lidded mouth-open expressions over 52 s — the longest face-expression take in this batch; pairs with 330 (extreme tongue-out close-up) and 328 (talking/pout).
- NOT a body, walk, hand, or poke reference. Tongue motion itself is NOT in the tracks.
