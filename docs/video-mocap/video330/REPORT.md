# Video 330 — REPORT

- Share: https://www.facebook.com/share/r/1JPZyAP69Q/
- Canonical reel: https://www.facebook.com/reel/1458490847340003/
- File: `v330.mp4`, 1,707,459 B, AV1, 1440×2560, 30 fps, 5.968 s, 179 nominal frames
- SHA-256: `3013692bb1ce1fbc430333a7fceb80caf71c52d255cb39da63247d7d5224e52a`
- H.264 working copy: `v330-h264.mp4`, 5,597,116 B, full 1440×2560 (AV1 returns 0 frames in OpenCV here)
- Tracker: `track330.py` (pose 33 + face 478 + 52 blendshapes + eyes/lips + hands 2×21 + selfie mask), every frame
- Index: claimed 330 by the 7-link batch job 2026-11-04 evening

## Content (viewed frames, single segment — no scene cuts detected)

Extreme face-only close-up selfie: mouth wide open with the tongue out long toward camera, filling the frame. One continuous take, no cut segments.

## Track counts (178 tracked rows)

- Pose: 174/178 (no body in frame — pose rows are close-up extrapolation, not usable body data).
- Face mesh: 154/178. Blendshapes: 154 rows with values, 55 columns, **no tongue column** — the tongue is clearly visible in the video but this tracker's blendshape output has no tongue value, so tongue shape/direction is NOT tracked and must be keyed by hand if ever used.
- Hands: 0/178 (out of frame).
- Blendshape peaks: mouthPucker max 0.9011 @ f74; jawOpen max 0.4661 @ f81; smile max ~0.80 @ f98–110.

## Honesty labels

- Label: FACE-ONLY + EXTREME CLOSE-UP. Body NOT MEASURABLE; thigh gap NOT MEASURABLE; buttocks NOT VISIBLE; jiggle NOT MEASURED.
- No poke, press, or dent appears — this video must not be used for belly-poke parameters.
- No retarget claimed. No cm measurements. MediaPipe-derived 2D estimates only, not ARKit/Rokoko/face-suit.

## Lesson for the game

- Exaggerated face-expression reference: wide-open mouth + sustained tongue-out — pairs with 143/168 (tongue-out family) and 147 (held pout).
- NOT a body, walk, hand, or poke reference. Tongue motion itself is NOT in the tracks.
