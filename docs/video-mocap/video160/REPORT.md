# Video 160 — REPORT

## Download (pinned route, first try, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/19WEHaNzUi/
- Canonical reel: https://www.facebook.com/reel/1728595301591473/
- Owner: hilami2 (yt-dlp title/uploader: "hilami2 on Reels"). No separate caption returned, none invented.
- File: `v160.mp4` — 2,046,103 B, AV1, 1440×2560, 30 fps, 8.477 s, 254 frames,
  SHA-256 `bf118aeb4e49b3ee5be3f7a384dc6311375c0c40ca47b09b3c0fd8d709a242af`
- Working copy: `v160-h264.mp4` (H.264, 1440×2560, 254 frames), used for tracking.
  Transcoded single-threaded: the default multi-thread AV1 decode was killed
  for memory on this VM; the single-thread pass completed at full resolution.
- Duplicate check: share code `19WEHaNzUi` was not in the 152-video master
  index at start, and no video160 folder existed. No FDown browser route needed.

## Content (frame checks 0 / 84 / 168 / 253)
Single woman indoors, frontal to camera throughout, long wavy blue hair,
black short-sleeve top, light-blue patterned trousers. She lip-syncs/talks to
camera with smiles, head tilts and hand gestures (one hand to her side, one
hand gesturing in front of her torso). On-screen captions in the video itself
read "I mean I can see when yall compare me to Mitch", "I be like aye that's
MITCH", and "But miss bunkbeds???" (on-screen text, not an invented caption).
The camera pushes in over the clip: full upper-body-plus-legs at frame 0,
closer by frame 168, and a head-and-shoulders close-up at frame 253 with the
hips/legs out of frame. Feet are never visible (legs are cut off by the frame
bottom even in the wider shots).
No poke, press, or dent appears — do not use for belly-poke parameters.
Not a walk, dance routine, or stretch routine; it is a talking / lip-sync
clip with upper-body gesture and a camera push-in.

## Tracks (every frame at 30 fps, 254 rows each)
- Pose, 33 landmarks: 254/254 flagged detected
- Face mesh, 478 landmarks: 253/254 (only frame 172 missing)
- Face blendshapes, 52 categories: 253/254 — verified: NO tongue column in this
  tracker's blendshape output, so tongue motion is not in any CSV
- Eyes/lips derived table: 253/254 (same frames as face)
- Hands, 2×21: 133/254 frames with at least one hand, 15 of those with two
  hands (hands are at the sides / gesturing and often leave the close framing,
  so a missing hand row is framing, not proof no hand exists)
- Silhouette + body parameters: 254 rows; selfie mask detected on 254/254

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This is a FRONTAL view, so pose widths are frontal
projections, and the close framing inflates them: the subject fills most of
the frame width, so these are NOT frontal anatomical widths and must not be
compared directly with full-body clips.
- Pose shoulder-width median 0.4185, hip-width median 0.2925 (normalised,
  254 pose-detected frames)
- Torso-lean median −169.1° is the tracker's formula value (it returns near
  ±180° for an upright subject because image y runs downward) — NOT a lean
  angle in everyday terms, and must not be quoted as one.
- Hip centre: x range 0.3334–0.6129, y range 0.6993–0.9185; SD x 0.0858,
  y 0.0246 — this range is mostly the camera push-in and the subject moving
  closer / shifting in frame, NOT tissue jiggle.
- Mask row-width medians (pixels, NOT anatomical widths): shoulder 797,
  hip 937, waist 880, chest 935, thigh 924 (252 rows), calf 706 (27 rows only
  — calves are mostly out of frame, so the calf median is thin evidence).
  Circumferences in the CSV are π × row width, pixels only.
- Thigh gap: NOT MEASURABLE as a frontal gap. 249 of 252 thigh rows carry a
  gap value of 0 (single mask interval — legs touching/overlapping in frontal
  projection). Do not quote 0 px as a thigh gap.
- Knees visible ≥0.5: left 254/254, right 254/254 (pose landmarks, even though
  the lower legs are cropped — landmark visibility is not the same as the
  limb being fully in frame). Ankles visible ≥0.5: left 77/254, right 89/254.
- Buttocks: NOT VISIBLE — frontal view, back not shown; no lobe-separation
  measurement is claimed, and no 3D depth is claimed.
- Tissue jiggle: NOT MEASURED (width/centre variation here is camera
  movement and whole-body shifting, not tissue displacement).
- Face: smiling throughout — median mouthSmileLeft 0.674, mouthSmileRight
  0.695; median eye-open (derived) left 0.1661, right 0.1726; median jaw-open
  0.0083, mouth-open ratio 0.0971 (mostly closed-mouth smiling/talking).

## Blender / gameplay lesson (only what is visible)
Reference for a frontal talking / lip-sync idle: smiling, head tilt, and
one-hand gesturing while standing, plus a camera push-in from a medium shot
to a head-and-shoulders close-up. Useful as a face-and-gesture reference
(face tracked on 253/254 frames) and for upper-body gesture timing.
NOT a walk reference (she stays in place), NOT a full-body reference (feet
never visible, hips leave frame at the end), NOT a hand reference for both
hands at once (only 15/254 frames have two hands tracked), and NOT a
poke/contact reference.
Any clip from it must be labelled LEAD-SUBJECT-ONLY and FRONTAL-VIEW.

## Files
- `v160.mp4`, `v160-h264.mp4`, `track160.py`
- `v160_pose.csv`, `v160_face_mesh.csv`, `v160_face_blendshapes.csv`,
  `v160_eyes_lips.csv`, `v160_hands.csv`, `v160_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (84), `check_3.jpg` (168),
  `check_4.jpg` (253)
- `video160_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips). No cm
measurements. No ARKit/Rokoko claims. Nothing pushed to any repo.
