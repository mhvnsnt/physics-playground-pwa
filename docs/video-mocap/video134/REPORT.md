# Video 134 — Pikachu soft-belly Blender tutorial

- Share link (Jay): https://www.facebook.com/share/r/19gjY581Sx/
- Canonical reel: https://www.facebook.com/reel/1011406481986427/
- Author: Dylan Brooks (facebook.com/people/Dylan-Brooks/61591182073938/)
- Posted: 2026-10-30. Caption: "Give Pikachu a soft, squishy belly using
  Cloth + Surface Deform in Blender. This tutorial shows how to build a
  separate simulation mesh and transfer its movement to the character
  for a bouncy Poké Ball interaction. Important: Simulation results
  depend on mesh density, topology, scale, and geometry. Adjust the
  settings to suit your own model. 3D model generated with Tripo AI."
- Download: the share link first redirected to a Facebook login / story
  page and yt-dlp on it failed ("This video is only available for
  registered users"). The canonical reel URL was read from the share
  page and downloaded directly with yt-dlp, first attempt, no login and
  no cookie used.
- File: `v134.mp4` — 21,298,644 B, AV1, 1080×1920, 30 fps, 53.939 s
  (ffprobe-verified). H.264 working copy `v134-h264.mp4` (libx264,
  veryfast) — REQUIRED for tracking, because OpenCV could not read the
  AV1 original: the first tracking run on the original returned 0
  frames. That run's empty CSVs were overwritten by the successful run.
- Duplicate check: not in the tracked index, face-mocap index, or
  failed list before download. New number 134 (133 was the last used).

## What it shows (watched frame by frame)

A Blender screen recording, not a real person. Same method as video 133
on a chubby Pikachu model (AI-generated, per the caption — the method is
what matters, not the character):
1. Central belly vertices selected, selection expanded (Ctrl+Numpad+),
   assigned to a "Belly" vertex group.
2. Selection duplicated, separated into its own object, boundary edges
   extruded and grid-filled into a closed volume; a "Pin" group made.
3. Cloth added to the duplicate with the Pin group set; Surface Deform
   added to the original body targeting the duplicate and bound.
4. Duplicate hidden; Poké Ball given Collision physics ("COLLISION"
   on-screen step); playback ("AND HIT PLAY") shows the ball pressing
   into the belly, which dents around it on an even quad wireframe.
- Lesson carried over: the dent shape follows the poker shape — a big
  ball makes a big dent, so a small round finger poker should make a
  smaller, rounder dent. Dent width scales with the poker.

## Tracker output — read with care

This is a screen recording of Blender UI and a cartoon character, NOT a
human subject. The MediaPipe numbers below are detector hits on a
screen, not body measurements of a person, and the body-parameter columns
must not be quoted as human measurements. The value of this video is the
watched tutorial content above and in `../BLENDER_STUDY.md`.

- Sample rate: every frame at 30 fps. Tracker rows: 1,617 (nominal
  frames at 30 fps for 53.939 s would be 1,618; OpenCV delivered 1,617
  — one frame short, stated plainly, not rounded up).
- Body pose (33 landmarks): detector fired on 232/1,617 frames
  (cartoon/UI shapes, not a person). No human pose track exists.
- Face mesh (478 landmarks): 0/1,617 frames.
- Face blendshapes (52 categories): 0/1,617 frames.
- Eyes/lips derived table: 0/1,617 frames. No human eye, gaze, blink
  or mouth values exist for this video.
- Hands: 25/1,617 frames (presenter's hands visible at the bottom of
  the screen in the opening section).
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
no ARKit/Rokoko/face-suit capture. The cartoon character in this video
is not used as a model and no part of it is copied into Physique Lab —
only the Cloth + Surface Deform METHOD is studied, as Jay asked.

## Files

- `v134.mp4`, `v134-h264.mp4`, `v134.info.json` (yt-dlp metadata)
- `v134_pose.csv`, `v134_face_mesh.csv`, `v134_face_blendshapes.csv`,
  `v134_eyes_lips.csv`, `v134_hands.csv`, `v134_body_params.csv`
  (1,618 lines each incl. header = 1,617 frames)
- `track134.py`, `track134.log`, `frames/` (frame checks at
  0/300/700/1100/1500/1617)
- Model files used by the tracker: `face_landmarker.task`,
  `hand_landmarker.task`, `selfie_segmenter.tflite` (copies),
  pose model at `~/workspace/video-mocap/pose_landmarker.task`
- Combined Blender study: `../BLENDER_STUDY.md`
