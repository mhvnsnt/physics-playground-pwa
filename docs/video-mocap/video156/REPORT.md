# Video 156 — REPORT

## Download (already on disk — NOT re-downloaded, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/1CDqT6bMJS/
- Canonical reel: not recorded (no download metadata file in the folder; not guessed).
- Owner / post caption: not recorded (no metadata file in the folder; none invented).
  No on-screen text appears in any of the five frame checks.
- File: `v156.mp4` — 14,308,583 B, AV1, 1080×1920, 30 fps, 24.133 s,
  724 frames,
  SHA-256 `9426db7e8f18e80a7c80271432d2aefa155cc9e69460b7e42177da9a9bbb409d`
- Working copy: `v156-h264.mp4` (H.264, 1080×1920, 30 fps, 724 frames,
  26,688,733 B,
  SHA-256 `ec3aefe040064e913c7ff98133e718dd42034ec2193c25da3f2ff5b4747d1acc`),
  used for tracking. OpenCV reads 0 frames from the AV1 original on this
  VM, so the H.264 copy was required. First conversion attempt was
  corrupted by a parallel job writing the same output path at the same
  time (only 213/724 frames decodable); the finished copy was re-verified
  clean (ffprobe decodes 724/724 frames, zero errors) before tracking,
  and the tracker itself then read all 724 frames through OpenCV.
- Tracker script: `track156.py` — the copy found in the folder wrote generic
  names (`vpose.csv`, `vface_mesh.csv`, …); those were fixed to `v156_*`
  before running. No other script change.

## Content (frame checks 0 / 181 / 362 / 543 / 723)
Single woman, extreme close-up selfie, face + upper chest filling the
frame, apparently inside a car. Long dark wavy hair, black collared
button top. One continuous take as far as the checks and the unbroken
724/724 face track can show — no cut, no second person, no scene change.
- Frame 0: lips slightly parted/pursed, eyes on camera.
- Frame 181: big open smile, teeth showing.
- Frame 362: open-mouth smile.
- Frame 543: lips puckered in a pout, fingers crossing the lens toward
  the camera.
- Frame 723: full pout pushed toward the camera, eyes glancing sideways.
This is a lip/mouth expression reel: pout ↔ smile, played to the camera.
No poke, press, or dent appears — do not use for belly-poke parameters.
Not a walk, dance, or full-body clip.

## Tracks (every frame at 30 fps, 724 rows each)
- Pose, 33 landmarks: 724/724 flagged detected — BUT see honesty rules:
  in this framing only the head/shoulders are real; everything below is
  extrapolated by the tracker, not measured.
- Face mesh, 478 landmarks: 724/724, no missed frames.
- Face blendshapes, 52 categories: 724/724 — verified: NO tongue column
  in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: 724/724.
- Hands, 2×21: 45/724 frames with a hand detected, in runs 55, 57–74,
  521–540, 552–556, 564 — the fingers-to-lens moments (frame 543 sits
  inside the 521–540 run). Right-wrist pose landmark fires ≥0.5 on
  78 frames; left wrist on 0.
- Silhouette + body parameters: 724 rows; selfie mask detected on 724/724
  (mask = close-up head/shoulders silhouette, not a full body).

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This is an EXTREME FACE CLOSE-UP: the body below
the upper chest is NOT VISIBLE in any frame, so body widths are
NOT MEASURABLE from this clip. Do not quote any width below as a body
measurement.
- Pose "shoulder width" median 1.0391 is wider than the frame itself and
  "hip width" median 0.8001 is invented: hips are visible ≥0.5 on 0/724
  frames, knees on 0/724, and hip-centre y runs 1.265–2.2025 — far outside
  the frame. Lower-body pose landmarks here are tracker extrapolation,
  not a person.
- Torso-lean median −173.65° is NOT INTERPRETABLE (same hallucinated hips).
- Mask shoulder-row width median is 1079 px of a 1080 px frame — the
  silhouette fills the frame, NOT an anatomical width.
- Mask hip / waist / chest / thigh / calf widths: 0 rows each; thigh gap:
  0 rows → NOT MEASURABLE.
- Buttocks: NOT VISIBLE (below frame).
- Tissue jiggle: NOT MEASURED (no torso in view).
- Face/eyes/lips medians (724 face-detected frames, normalised only):
  eye-open left 0.1929, right 0.1855; jaw-open 0.0523; mouth width 0.2765;
  mouth-open ratio 0.1864. These mouth numbers are larger than video
  154's because the face fills the frame here — that is framing, not
  anatomy, and the two videos' mouth numbers must not be compared as
  face sizes.
- Blendshape medians: mouthPucker 0.4423 (the recurring pout, real and
  visible in checks 543/723); mouthSmileLeft 0.2047, peaking ≈0.96 at
  frames 170–174 (the big smile at check 181); jawOpen 0.2096.
  Brow categories sit near saturation (browInnerUp 0.9829,
  browOuterUpLeft 0.9886, browOuterUpRight 0.9867) — brows do read raised
  throughout, but do NOT treat 0.99 as a calibrated intensity; the
  tracker saturates these categories in this close-up framing.

## Blender / gameplay lesson (only what is visible)
Reference for a close-up lip/mouth expression performance: pout, smile,
open-mouth smile, and pout-to-camera, with a fingers-to-lens beat.
Useful as a FACE reference — especially the pucker/smile blendshape
range and the mouth-open timing — for a selfie-style expression layer.
NOT a body/pose reference (no body in view), NOT a walk reference,
NOT a hand reference except the brief fingers-to-lens moments, and NOT
a poke/contact reference.
Any clip from it must be labelled LEAD-SUBJECT-ONLY and FACE-CLOSE-UP.

## Files
- `v156.mp4`, `v156-h264.mp4`, `track156.py`, `track156.log`
- `v156_pose.csv`, `v156_face_mesh.csv`, `v156_face_blendshapes.csv`,
  `v156_eyes_lips.csv`, `v156_hands.csv`, `v156_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (181), `check_3.jpg` (362),
  `check_4.jpg` (543), `check_5.jpg` (723)
- `video156_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips; no bone maps
exist yet for Qhala/Daldri/Pond/Jessy). No cm measurements. No
ARKit/Rokoko claims. Nothing pushed to any repo. Master index NOT updated
(parent consolidates).
