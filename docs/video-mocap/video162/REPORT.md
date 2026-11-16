# Video 162 — REPORT

## Download (pinned route, first try, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/1JEGV2cBPy/
- Canonical reel: https://www.facebook.com/reel/28739839949008686/
- Owner: cristongue22 (yt-dlp title/uploader: "cristongue22 on Reels").
  No separate caption returned, none invented.
- File: `v162.mp4` — 2,834,391 B, AV1, 1152×2048, 30 fps, 16.167 s, 485 frames,
  SHA-256 `c4930b8db4c5801d76890ed04560dadc02f9eae11b9e21152a19e08422f9e73f`
- Working copy: `v162-h264.mp4` (H.264, 1152×2048, 485 frames), used for tracking.
  Transcoded single-threaded: the default multi-thread AV1 decode was killed
  for memory on this VM; the single-thread pass completed at full resolution.
- Duplicate check: share code `1JEGV2cBPy` was not in the 152-video master
  index at start, and no video162 folder existed. No FDown browser route needed.

## Content (frame checks 0 / 161 / 323 / 484)
Extreme face-only close-up throughout, against a pink background. The
subject wears a black head covering with a mouth opening, and a striped
top is just visible at the frame bottom. She makes a run of exaggerated
face expressions to camera: wide eyes with puckered lips (frame 0),
half-closed eyes with lips pushed forward (frame 161), eyes closed with
mouth wide open and tongue out (frame 323), and a lip-pout with eyes
half-open (frame 484). A hand is at the side of her head in the early
frames. The body below the head is never in frame.
No poke, press, or dent appears — do not use for belly-poke parameters.
Not a walk, dance, or body clip; it is a face-expression clip only.

## Tracks (every frame at 30 fps, 485 rows each)
- Pose, 33 landmarks: 473/485 flagged detected — BUT NOT USABLE AS A BODY
  POSE. The body is not in frame; these rows are the tracker's inference
  from the head/shoulders crop filling the frame, and the pose widths below
  prove it (shoulder-width median 0.8619 of frame width). Do not use the
  pose CSV from this video as a body pose.
- Face mesh, 478 landmarks: 457/485 (28 frames missing, including frames
  320, 323 and 327 around the most extreme tongue-out moment in check
  frame 323 — the face detector drops out at the extreme expression, so
  the peak tongue-out frame itself has NO face row; nothing filled in)
- Face blendshapes, 52 categories: 457/485 — verified: NO tongue column in
  this tracker's blendshape output, so the tongue itself is NOT tracked;
  only jaw/mouth proxies (jawOpen, mouthPucker, mouthStretch) are in the CSV
- Eyes/lips derived table: 457/485 (same frames as face)
- Hands, 2×21: 33/485 frames with at least one hand, 2 of those with two
  hands (the hand at the side of the head is mostly cropped out of frame;
  a missing hand row is framing, not proof no hand exists)
- Silhouette + body parameters: 485 rows, but NOT MEASURABLE for the body
  (see below); selfie mask detected on 485/485 only because the mask
  saturates the whole close-up frame

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This video has NO usable body measurement at all:
- Pose shoulder-width median 0.8619 and hip-width median 0.5018 are
  artefacts of the face filling the frame — NOT body widths, do not quote
  them as such.
- Mask row-width medians are saturated at the full frame width
  (shoulder 1151 px of a 1152 px frame, hip/waist also 1151 px where
  present) — the selfie mask covers the whole close-up, so no row width
  measures a body part. Thigh width: NO rows at all.
- Thigh gap: NOT MEASURABLE — no thigh rows, legs not in frame.
- Buttocks: NOT VISIBLE — face-only close-up, body not in frame; no
  measurement is claimed.
- Tissue jiggle: NOT MEASURED — no body in frame.
- Face (457 detected frames — the only usable layer in this video):
  median eye-open (derived) left 0.1562, right 0.1776, ranging from near
  closed (min left 0.0272) to wide open (max left 0.2994, right 0.3133);
  median jaw-open 0.0828, max 0.1532 (frames 395, 275 — the open-mouth
  moments); median mouth-open ratio 0.2276, max 0.442;
  blendshape medians: mouthSmileLeft 0.5966, mouthSmileRight 0.6337,
  browInnerUp 0.7032, mouthPucker median 0.1183 with max 0.956 (the
  puckered-lip moments), jawOpen median 0.1275 with max 0.7584.
  These medians mix very different expressions (wide eyes, closed eyes,
  pout, open mouth) — they describe the range of the clip, not one
  steady expression, and the missing 28 frames include the single most
  extreme tongue-out frame.

## Blender / gameplay lesson (only what is visible)
Reference for exaggerated face expressions in close-up: wide eyes,
half-closed eyes, closed eyes, puckered/pushed-forward lips, and wide
open mouth — a strong eye-and-lip timing reference for a face-expression
system, with the warning that the face track drops out at the most extreme
moment (frame 323 has no face row) and that the tongue itself is not in
any CSV (no tongue column), so a tongue-out pose must be keyed by hand
from the video, not taken from the track.
NOT a body, walk, hand, or pose reference in any way (body not in frame,
pose CSV not usable), and NOT a poke/contact reference.
Any clip from it must be labelled FACE-ONLY and LEAD-SUBJECT-ONLY.

## Files
- `v162.mp4`, `v162-h264.mp4`, `track162.py`
- `v162_pose.csv`, `v162_face_mesh.csv`, `v162_face_blendshapes.csv`,
  `v162_eyes_lips.csv`, `v162_hands.csv`, `v162_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (161), `check_3.jpg` (323),
  `check_4.jpg` (484)
- `video162_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips). No cm
measurements. No ARKit/Rokoko claims. No tongue tracking claimed.
Nothing pushed to any repo.
