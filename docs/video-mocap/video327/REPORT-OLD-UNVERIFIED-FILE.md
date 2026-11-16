# Video 327 — REPORT

- Share: https://www.facebook.com/share/r/1E7UHwWFHr/
- Canonical reel: https://www.facebook.com/reel/2202628880599143/
- File: `v327.mp4`, 5,694,273 B, AV1, 720×1280, 30 fps, 29.375 s, 881 nominal frames
- SHA-256: `ca4bf7a054e98d023ba0d14292508419848def9f9592575d8c91412466f64995`
- H.264 working copy: `v327-h264.mp4`, 5,686,689 B (AV1 returns 0 frames in OpenCV here, so tracking ran on the copy)
- Tracker: `track327.py` (pose 33 + face 478 + 52 blendshapes + eyes/lips + hands 2×21 + selfie mask), every frame
- Index: claimed 327 by the 7-link batch job 2026-11-04 evening (numbers 327–332; 333 belongs to another job)

## Segments (scene detection + viewed frames — NEVER average across the cut)

- **Part 1, frames 0–174, FEMALE, single subject.** Woman indoors in a colourful room (orange/pink walls, portrait art), red long-sleeve top, dark leggings, black bonnet, standing and dancing/posing toward camera, hands raised. Pose 175/175, face 175/175, hands 157/175.
- **Cut at ~frame 175 (5.83 s, scene score > 0.4).**
- **Part 2, frames 175–879, MALE, single subject.** A different person: bearded man, yellow-tinted glasses, grey henley, head-and-shoulders selfie, talking/gesturing with one hand behind his head. Pose 704/705, face 704/705, hands 5/705.

## Track counts (880 tracked rows; frame 880 did not read)

- Pose: 879/880. Face mesh: 879/880. Blendshapes: 879/880 rows, 55 columns, **no tongue column** (this tracker's blendshape output has no tongue value — tongue, if visible, is NOT tracked).
- Hands: 162/880 (Part 1: 157, Part 2: 5 — hands mostly out of frame in the selfie).
- Blendshape peaks: mouthPucker max 0.7685 @ f170 (Part 1); jawOpen max 0.2791 @ f19; smile max ~0.50 @ f274–323 (Part 2).

## Honesty labels

- Body numbers MIX TWO SUBJECTS — never quote any width, gap, or ratio from this video as one person's measurements.
- Thigh gap: NOT MEASURABLE as anatomy (mask widths are pixel projections on a 720 px frame, and the two parts show different people).
- Buttocks: NOT VISIBLE as a measurable region (Part 1 is frontal/side standing; Part 2 is a head-and-shoulders selfie).
- Jiggle: NOT MEASURED.
- No poke, press, or dent appears in either part — this video must not be used for belly-poke parameters.
- No retarget claimed. No cm measurements. MediaPipe-derived 2D estimates only, not ARKit/Rokoko/face-suit.

## Lesson for the game

- Part 1: standing dance/posing idle layer (female), arms raised, weight shift.
- Part 2: male talking-head selfie layer (gesture + expression), not a female motion reference.
- Together: a textbook case for the segment rule — one file, two people, two labels.
