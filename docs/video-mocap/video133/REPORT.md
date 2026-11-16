# Video 133 — Snorlax soft-belly Blender tutorial

- Share link (Jay): https://www.facebook.com/share/r/1FzTJZSCVe/
- Canonical reel: https://www.facebook.com/reel/1313908164140329/
- Author: Dylan Brooks (facebook.com/people/Dylan-Brooks/61591182073938/)
- Posted: 2026-10-28. Caption: "Create a soft, jiggly belly for Snorlax
  using Cloth + Surface Deform in Blender. This tutorial covers mesh
  preparation, a separate belly simulation mesh, and collision setup for
  a squishy Poké Ball impact. Important: Simulation results depend on
  mesh density, topology, scale, and geometry. You may need to adjust the
  settings for your own model. ... Pressure and collision settings
  require further tuning for your model."
- Download: the share link first redirected to a Facebook login / story
  page and yt-dlp on it failed ("This video is only available for
  registered users"). The canonical reel URL was read from the share
  page and downloaded directly with yt-dlp, first attempt, no login and
  no cookie used.
- File: `v133.mp4` — 18,438,695 B, VP9, 1080×1920, 30 fps, 47.112 s,
  1,413 frames (ffprobe-verified). H.264 working copy `v133-h264.mp4`
  made after tracking (libx264, veryfast preset); tracking ran on the
  original VP9 file, which OpenCV reads fine.
- Duplicate check: not in the tracked index, face-mocap index, or
  failed list before download. New number 133 (132 was the last used).

## What it shows (watched frame by frame)

A Blender screen recording, not a real person. A low-poly Snorlax model
is made soft-bellied and a Poké Ball bounces off it:
1. Triangles converted to quads (on-screen: Tris 804, Quads 5,057),
   then two subdivision levels applied — an even quad grid before any
   simulation.
2. The whole front belly selected (orange), assigned to vertex group
   "belly", duplicated (Shift+D), separated into its own object.
3. The duplicate is isolated, its edge loop extruded inward and
   grid-filled into a CLOSED volume; inner edges get a "pin" group.
4. Cloth on the duplicate with the pin group set and pressure enabled.
   Surface Deform on the original body targeting "BellyCloth", bound to
   the "belly" group — panel seen: Falloff 4.000, Strength 1.00.
5. Cloth copy hidden; Poké Ball given Collision physics.
6. Demo: the ball presses deep into the belly and the belly WRAPS AROUND
   it — a wide dent about the ball's width with bulge around the
   contact. About 2 s after the press frame the ball has bounced away
   and the belly is round and smooth again, with wobble in between
   (wobble frequency NOT claimed — sampled frames were 1 s apart).

## Tracker output — read with care

This is a screen recording of Blender UI and a cartoon character, NOT a
human subject. The MediaPipe numbers below are detector hits on a
screen, not body measurements of a person, and the body-parameter columns
must not be quoted as human measurements. The value of this video is the
watched tutorial content above and in `../BLENDER_STUDY.md`.

- Sample rate: every frame at 30 fps, 1,413 frames.
- Body pose (33 landmarks): detector fired on 67/1,413 frames
  (cartoon/UI shapes, not a person). No human pose track exists.
- Face mesh (478 landmarks): 63/1,413 frames (cartoon face shapes).
- Face blendshapes (52 categories): 63/1,413 frames, same frames.
- Eyes/lips derived table: 63/1,413 frames, same frames. No human eye,
  gaze, blink or mouth values exist for this video.
- Hands: 0/1,413 frames.
- Silhouette (Selfie Segmenter): masks exist per frame but segment the
  on-screen cartoon/UI, not a person.
- Reliability filter: NONE applied — there is no human subject to
  filter for, and the video 131/132 orientation filters are meaningless
  on a screen recording. No frame set is claimed as "passing".
- Body parameters: hip/waist/thigh/calf/chest widths, thigh gap and
  buttocks observations are NOT MEASURABLE / NOT VISIBLE for a human
  subject here, because there is no human subject. Circumference and
  jiggle figures are NOT reported for this video (they would be
  numbers about a cartoon on a screen).

## What is NOT claimed

No retarget to any character (tracking CSVs are not playable clips);
no centimetre measurements; no 3D geometry; no tissue displacement;
no ARKit/Rokoko/face-suit capture. The cartoon characters in this video
are not used as models and no part of them is copied into Physique Lab
— only the Cloth + Surface Deform METHOD is studied, as Jay asked.

## Files

- `v133.mp4`, `v133-h264.mp4`, `v133.info.json` (yt-dlp metadata)
- `v133_pose.csv`, `v133_face_mesh.csv`, `v133_face_blendshapes.csv`,
  `v133_eyes_lips.csv`, `v133_hands.csv`, `v133_body_params.csv`
  (1,414 lines each incl. header = 1,413 frames)
- `track133.py`, `track133.log`, `frames/` (frame checks at
  0/300/700/1100/1412)
- Model files used by the tracker: `face_landmarker.task`,
  `hand_landmarker.task`, `selfie_segmenter.tflite` (copies),
  pose model at `~/workspace/video-mocap/pose_landmarker.task`
- Combined Blender study: `../BLENDER_STUDY.md`
