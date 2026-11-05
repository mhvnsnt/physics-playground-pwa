# Video 161 — REPORT

## Download (pinned route, first try, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/14vjQLtcvMc/
- Canonical reel: https://www.facebook.com/reel/4357878797796944/
- Owner: Canelita (yt-dlp title/uploader: "Canelita"). Caption returned by
  yt-dlp: "La mejor vitamina D3 del sol para tu piel" (Spanish, as returned;
  not translated or invented beyond that).
- File: `v161.mp4` — 10,778,739 B, AV1, 1440×2560, 30 fps, 26.609 s, 798 frames,
  SHA-256 `d63c083f5a99aac45437dfa3da79e9d06884a58b99fcc351b2211082527c01cd`
- Working copy: `v161-h264.mp4` (H.264, 1440×2560, 798 frames), used for tracking.
  Transcoded single-threaded: the default multi-thread AV1 decode was killed
  for memory on this VM; the single-thread pass completed at full resolution.
- Duplicate check: share code `14vjQLtcvMc` was not in the 152-video master
  index at start, and no video161 folder existed. No FDown browser route needed.

## Content (frame checks 0 / 266 / 532 / 797)
Single woman outdoors on a sunny patio/balcony in front of sliding glass
doors, full body, black sports top, grey leggings, dark trainers with light
socks. She poses in the sun: standing in three-quarter view, turning, hands
to her shoulders/chest with eyes closed and face to the sun (frame 532),
walking/turning toward the camera, and ending in a closer frontal shot with
the legs cropped by the frame bottom (frame 797). A chair with a floral
cushion stands beside her throughout. The caption theme is sun / vitamin D
for skin, and the posing matches that: sun-facing, eyes closed or squinting
against the bright sun.
No poke, press, or dent appears — do not use for belly-poke parameters.
Not a dance routine or a walk routine; it is a sun-posing clip with turns
and a walk toward the camera at the end.

## Tracks (every frame at 30 fps, 798 rows each)
- Pose, 33 landmarks: 798/798 flagged detected
- Face mesh, 478 landmarks: 163/798 (first detected frame 157, last 797 —
  intermittent: the face is small in the full-body framing and often turned
  or squinting into the sun, so most frames have no face layer; nothing
  filled in for the missing frames)
- Face blendshapes, 52 categories: 163/798 — verified: NO tongue column in
  this tracker's blendshape output, so tongue motion is not in any CSV
- Eyes/lips derived table: 163/798 (same frames as face)
- Hands, 2×21: 733/798 frames with at least one hand, 334 of those with two
  hands
- Silhouette + body parameters: 798 rows; selfie mask detected on 798/798

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This is a FRONTAL / THREE-QUARTER view (she turns
through the clip), so pose widths are frontal/three-quarter projections,
not frontal anatomical widths, and they shift as she turns.
- Pose shoulder-width median 0.1819, hip-width median 0.1143 (normalised,
  798 pose-detected frames)
- Torso-lean median 175.1° is the tracker's formula value (it returns near
  ±180° for an upright subject because image y runs downward) — NOT a lean
  angle in everyday terms, and must not be quoted as one.
- Hip centre: x range 0.3863–0.6121, y range 0.6056–0.7370; SD x 0.0539,
  y 0.0239 — whole-body turning, stepping, and walking toward the camera,
  NOT tissue jiggle.
- Mask row-width medians (pixels, NOT anatomical widths): shoulder 479,
  hip 487, waist 368, chest 438, thigh 457 (796 rows), calf 276 (731 rows).
  Circumferences in the CSV are π × row width, pixels only.
- Thigh gap: NOT MEASURABLE as a frontal gap. 766 of 796 thigh rows carry a
  gap value of 0 (single mask interval — legs touching/overlapping in
  frontal/three-quarter projection). Do not quote 0 px as a thigh gap.
- Knees visible ≥0.5: left 798/798, right 796/798. Ankles visible ≥0.5:
  left 736/798, right 798/798.
- Buttocks: visible clothed in three-quarter view at times, but no
  lobe-separation measurement is claimed from a clothed frontal/
  three-quarter view, and no 3D depth is claimed.
- Tissue jiggle: NOT MEASURED (width/centre variation here is turning,
  stepping, and walking toward the camera, not tissue displacement).
- Face (163 detected frames only, NOT a full-clip face layer): the medians
  describe sun-squinting/closed eyes, not a neutral face — median
  eyeBlinkLeft 0.817, eyeBlinkRight 0.681, eyeLookDownLeft 0.810,
  eyeLookDownRight 0.815; derived median eye-open left 0.043, right 0.0138;
  median jaw-open 0.0006, mouth-open ratio 0.0089 (mouth essentially closed
  in the detected frames).

## Blender / gameplay lesson (only what is visible)
Reference for a sunny outdoor posing idle: standing in sun, turning through
three-quarter to frontal, hands rising to shoulders/chest, eyes closing
against the sun, then walking toward the camera. Useful as a full-body
posing/turn reference (pose tracked on 798/798 frames, hands on 733/798)
and as a sun-squint face reference — but only for the 163 face-detected
frames, not the whole clip.
NOT a dance reference, NOT a walk-cycle reference (the walk is a short
approach to camera, not a looping walk), NOT a full face reference (face
missing on 635/798 frames), and NOT a poke/contact reference.
Any clip from it must be labelled LEAD-SUBJECT-ONLY and
FRONTAL/THREE-QUARTER-VIEW.

## Files
- `v161.mp4`, `v161-h264.mp4`, `track161.py`
- `v161_pose.csv`, `v161_face_mesh.csv`, `v161_face_blendshapes.csv`,
  `v161_eyes_lips.csv`, `v161_hands.csv`, `v161_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (266), `check_3.jpg` (532),
  `check_4.jpg` (797)
- `video161_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips). No cm
measurements. No ARKit/Rokoko claims. Nothing pushed to any repo.
