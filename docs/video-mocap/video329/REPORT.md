# Video 329 — REPORT

- Share: https://www.facebook.com/share/r/1JFrvjM1hZ/
- Canonical reel: https://www.facebook.com/reel/2032184864133837/
- File: `v329.mp4`, 18,727,183 B, AV1, 1080×1920, 30 fps, 42.267 s, 1,268 frames
- SHA-256: `54ffcb95cf5e9f7a032fe7ebc1c02ccc3cb52f7ef73ba6030aa9847acaf6f`
- H.264 working copy: `v329-h264.mp4`, 18,009,810 B, full 1080×1920 (AV1 returns 0 frames in OpenCV here)
- Tracker: `track329.py` (pose 33 + face 478 + 52 blendshapes + eyes/lips + hands 2×21 + selfie mask), every frame
- Index: claimed 329 by the 7-link batch job 2026-11-04 evening

## Content (viewed frames + scene detection — one woman, gym workout compilation)

Same woman throughout (black tee, grey leggings, cap), six shots in one gym session:

- **Seg 1, frames 0–216:** walking lunges with dumbbells on turf, back view. Pose 217/217.
- **Seg 2, frames 217–431:** barbell deadlift setup and pulls on a platform, back/side view. Pose 201/215.
- **Seg 3, frames 432–523:** deadlift stance / bar work, back view (second angle). Pose 92/92.
- **Seg 4, frames 524–733:** barbell front squats, side view, deep squat to standing. Pose 210/210.
- **Seg 5, frames 734–843:** leg-press / hack-squat machine, seated, side view. Pose 110/110.
- **Seg 6, frames 844–1267:** leg-extension machine, seated, head down. Pose 424/424.

Scene cuts detected (ffmpeg, threshold 0.4) at 7.23 s (f217), 14.4 s (f432), 17.47 s (f524), 24.47 s (f734), 28.13 s (f844) — each confirmed by viewed frames as a real shot/exercise change, not a lighting artefact.

## Track counts (1,268 rows)

- Pose: 1,254/1,268. Face mesh: **0/1,268 — a real result, not a tracker failure** (face turned away, small in frame, or cap-shadowed in every shot; the tracker log shows face=False throughout).
- Hands: 430/1,268 (hands on bars/dumbbells/machine handles in part; out of frame elsewhere).
- Blendshape CSV carries only frame/t/detected columns because no face was ever detected — no expression values exist to report, and none were invented.

## Honesty labels

- Lead-subject-only: other gym users appear in the background (e.g. a person on a machine at frame ~630) and are NOT tracked.
- Body numbers are pixel projections on a 1080 px frame, never cm; thigh gap and widths are pose-driven (deep squat/lunge stances), NOT anatomical.
- Buttocks: visible in back-view shots as a profile region only — no lobe/crack measurement is claimed.
- Jiggle: NOT MEASURED.
- No poke, press, or dent appears — this video must not be used for belly-poke parameters.
- No retarget claimed. MediaPipe-derived 2D estimates only, not ARKit/Rokoko/face-suit.

## Lesson for the game

- Full lower-body strength ROM reference: lunge gait, deadlift hip hinge, deep squat depth, machine leg work — the best squat/hinge data in this batch.
- NOT a face, walk-cycle, or poke reference.
