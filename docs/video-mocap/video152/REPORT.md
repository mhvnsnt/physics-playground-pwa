# Video 152 — REPORT

## Download (pinned route, first try, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/18gBkaFD2C/
- Canonical reel: https://www.facebook.com/reel/785076393863606/
- Owner: Mercedes Demon (yt-dlp title/uploader: "Mercedes Demon on Reels"). No separate caption returned, none invented.
- File: `v152.mp4` — 1,474,265 B, VP9, 1080×1440, 30 fps, 7.000 s, 210 frames,
  SHA-256 `ac39e1f08f0ad6afec0eef69591b808c022c857ee8fddc6fed9271c92f749b79`
- Working copy: `v152-h264.mp4` (H.264, 1080×1440), used for tracking.
- Duplicate check: share code `18gBkaFD2C` was not in the 149-video index at start;
  sibling jobs took 150 and 151 while this job ran, so this video took the next
  free number, 152. No FDown browser route needed.

## Content (frame checks 0 / 70 / 140 / 209)
Single woman in a gym, back to camera throughout, dark long-sleeve top and dark
shorts, dark ankle socks/shoes, long dark hair. On-screen handle in the video:
`@strongdemonbabe` (on-screen text in the video itself, not an invented owner).
Sequence: bent over at the waist with a barbell at her shins (frame 0), then
standing, facing away, with hip sway / bounce movement and legs apart (frames
70–209). Other gym users are visible in the background/mirrors, but the pose
tracker is single-subject, so only the lead subject is tracked.
No poke, press, or dent appears — do not use for belly-poke parameters.
Not a walk, dance routine, or stretch routine; it is a gym back-view hip-movement clip.

## Tracks (every frame at 30 fps, 210 rows each)
- Pose, 33 landmarks: 207/210 flagged detected
- Face mesh, 478 landmarks: 4/210 (frames 24, 25, 81, 86 only — back to camera,
  face never frontal; these 4 frames are not a usable face layer, nothing filled in)
- Face blendshapes, 52 categories: 4/210 — verified: NO tongue column in this
  tracker's blendshape output, so tongue motion is not in any CSV
- Eyes/lips derived table: 4/210 (same 4 frames only)
- Hands, 2×21: 0/210 — tracker found no hands, even though hands are visible at
  the subject's sides in later frames; this is a tracker miss (small/dark/moving
  hands), not proof that no hands exist in the video
- Silhouette + body parameters: 210 rows; selfie mask detected on 210/210

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This is a REAR view, so pose widths are rear-view
projections, not frontal anatomical widths.
- Pose shoulder-width median 0.1348, hip-width median 0.0907 (normalised,
  207 pose-detected frames; shoulders + hips visible ≥0.5 on all 207)
- Torso-lean median 173.3° is a formula artefact of the bent-over / back-view
  posture (shoulders below hips in image space while bent) — NOT INTERPRETABLE
  as a normal upright lean, and must not be quoted as one.
- Hip centre: x range 0.4674–0.5454, y range 0.4279–0.5319; SD x 0.0176, y 0.0268
  — small controlled hip movement, motion-dominated, NOT tissue jiggle.
- Mask row-width medians (pixels, NOT anatomical widths): shoulder 195,
  hip 261, waist 213, chest 205, thigh 231 (177 rows), calf 212 (104 rows).
  Circumferences in the CSV are π × row width, pixels only.
- Thigh gap: NOT MEASURABLE as a frontal gap. 177 thigh rows carry a gap value
  of 0 (single mask interval — legs touching/overlapping in rear projection).
  Do not quote 0 px as a thigh gap.
- Knees visible ≥0.5: left 193/210, right 191/210.
- Buttocks: visible clothed in rear view; no lobe-separation measurement is
  claimed from a clothed rear view, and no 3D depth is claimed.
- Tissue jiggle: NOT MEASURED (width/centre variation here is whole-body
  hip movement, not tissue displacement).

## Blender / gameplay lesson (only what is visible)
Reference for a standing back-view hip-sway / bounce idle layer and for the
bent-over-to-standing transition at a barbell in a gym — useful as a hip-motion
and posture reference for a gym scene. NOT a walk reference (she stays in
place), NOT a face reference (face never frontal), NOT a hand reference
(hands untracked), and NOT a poke/contact reference.
Any clip from it must be labelled LEAD-SUBJECT-ONLY and REAR-VIEW.

## Files
- `v152.mp4`, `v152-h264.mp4`, `track152.py`
- `v152_pose.csv`, `v152_face_mesh.csv`, `v152_face_blendshapes.csv`,
  `v152_eyes_lips.csv`, `v152_hands.csv`, `v152_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (70), `check_3.jpg` (140),
  `check_4.jpg` (209)
- `video152_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips; no bone maps exist
yet for Qhala/Daldri/Pond/Jessy). No cm measurements. No ARKit/Rokoko claims.
Nothing pushed to any repo.
