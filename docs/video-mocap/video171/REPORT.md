# Video 171 — full deeper mocap + study (RECOVERED via FDown browser download)

- Share link (verbatim): https://www.facebook.com/share/r/19xtmrf6ns/
- Canonical reel: https://www.facebook.com/reel/3245392315646869/
- Owner/caption: unknown (FDown gave duration/quality only; nothing invented).
- File: `v171.mp4` — 2,195,338 B, H.264, 720×1174, 30 fps, 15.671 s, 468 tracked rows
  (nominal 470 frames at 30 fps; 468 rows written), SHA-256
  `e10d3e38af5ccbeca0d5096d878765e4ae2a05def4d32bd9642b4fb75553626e`.
  No H.264 working copy was needed — the FDown file is already H.264.
- Recovery: yt-dlp failed on share, canonical reel, and mobile-watch forms with
  `[facebook] 3245392315646869: Cannot parse data` (see RECOVERED.md for the
  preserved failure text). Recovered via FDown.vn's public link box by the parent
  agent's browser job — no login, no private-video tool. This file was NOT
  re-downloaded by this mocap job.

## Content — a two-part compilation, NOT one continuous subject

Frame checks: `frames/check_1.jpg` (frame 0), `check_2.jpg` (117),
`check_3.jpg` (234), `check_4.jpg` (351), `check_5.jpg` (467).

- Part 1, frames ~0–305: a woman outdoors (grass, red car behind her), filmed
  from behind in extreme close-up, bent over, in a thong. The camera stays on
  the rear close-up; the full body is never in frame. No second person is
  tracked in this part.
- Cut/transition, around frames ~234–305: the camera passes over a vehicle
  surface with no person in frame (check_3), then the second subject appears.
- Part 2, frames ~310–467: a man in construction gear (orange hard hat with
  stickers, hi-vis vest, sunglasses) dancing and gesturing toward camera.
  This is a DIFFERENT person from Part 1 — the two parts must never be
  averaged into one subject's measurements.

Because the tracker is single-subject, it follows whichever subject is in
frame at the time; Part 1 and Part 2 tracks are not one person's motion.
Any clip from this video must be labelled TWO-PART COMPILATION, with the
part identified.

**No poke, press, or dent appears in either part — this video teaches no
dent/press timing and must not be used for belly-poke parameters.**

## Tracks (every frame at 30 fps, 468 rows each)

- Pose, 33 landmarks: **229/468** — Part 1: 72 frames, in short bursts
  (58–59, 116–120, 145–147, 156–157, 170–173, 179–195, 199–211, 215–224, plus
  scattered frames to 305), because the body is cropped to a rear close-up;
  Part 2: 157 frames, continuous 310–314 and 316–467. The 239 undetected
  frames are close-ups, cuts, and no-person frames — nothing filled in.
- Face mesh, 478 landmarks: **45/468** — frames 309–341 and 449–460 only,
  all in Part 2 (sunglasses, shadow, and head turns limit detection).
  Part 1 has NO face frames (back to camera throughout).
- Face blendshapes, 52 categories: **45/468** — verified: **no tongue
  column** in this tracker's blendshape output, so tongue motion is not in
  any CSV.
- Eyes/lips derived table: **45/468** (same frames as face).
- Hands, 2×21: **132/468** frames with a hand (23 two-hand, 109 one-hand) —
  Part 1 bursts 155–172 and 281–297, Part 2 from 373–467 (plus single
  frames 310, 371).
- Silhouette + body parameters: **468 rows**; selfie mask on 399/468.

## Face numbers (Part 2 face frames only, 45 frames — NOT a clip-wide rate)

- jawOpen median 0.1439 / max 0.6197 (frame 336) — talking/dancing mouth,
  not a held wide-open pose.
- mouthPucker median 0.0604 / max 0.6213 (frame 333) — brief, not sustained.
- mouthSmile L median 0.0009 / max 0.7456, R median 0.0006 / max 0.7830
  (frames 316–321) — smiles are moments, not sustained.
- browInnerUp median 0.3392 / max 0.7011.
- browDown L max 0.9302 / R max 0.8679, medians ~0.002 — brief brow-lowering
  moments, not a frowning clip.
- Eye-open median L 0.2139 / R 0.2056; gaze (2D iris estimate) near centre
  (dx L median 0.0016, dx R median 0.0541).
- Blink crossings above 0.5 threshold: L 2, R 2 on the 45-frame sample only
  — tracker-threshold counts, not a verified blink rate.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm)

These numbers MIX TWO DIFFERENT SUBJECTS and cropped/angled views. They
must not be quoted as any one person's measurements.

- Pose widths, all detected rows: shoulder-width median 0.398, hip-width
  median 0.2681 (229 rows). Part 2 alone: shoulder 0.4211, hip 0.2818
  (152 rows, 316–467). Part 1 widths are rear-close-up projections, not
  frontal anatomical widths.
- "Upright-ish" rows (shoulders above hips in image coordinates): 204/229
  detected rows. This is a rough orientation check, not a separate filter
  column in the CSV.
- Silhouette mask row medians (pixels, NOT anatomical widths; 720 px frame):
  shoulder 486 px (186 rows), hip 354 px (29 rows), waist 251 px (29 rows),
  chest 456 px (29 rows), thigh 209 px (9 rows), calf 197 px (6 rows).
  Hip/waist/chest rows exist on only 29 rows because hip landmarks are
  rarely visible at ≥0.5 in the close-up/cut framing — medians on 29 rows
  are not body measurements. Circumference columns in the CSV are
  π × row width, pixels only.
- Thigh gap: **NOT MEASURABLE** as a frontal gap — thigh rows exist on only
  9/468 frames, median 0 px, max 102 px, from a rear close-up with legs
  cropped/overlapping. Do not quote 0 px as a thigh gap. Knees visible
  ≥0.5: left 12/468, right 9/468 (pose rows).
- Hip-centre values over all detected rows include wild extrapolations
  (x down to −2.13, y to −0.78) from mis-assigned close-up frames — do not
  quote a clip-wide hip path. Part 2 alone: hip_cx 0.1336–0.5215,
  hip_cy 0.897–1.0203 (lower-body edge of frame in the dance segment).
- Buttocks: visible in rear close-up in Part 1; no 3D depth claimed, and no
  separation measurement is claimed from a 2D close-up.
- Jiggle: **NOT MEASURED** as tissue jiggle. Part 2 width SDs (shoulder
  0.0413, hip 0.0270) are dance/camera movement, motion-dominated, and the
  clip-wide variation also includes the cut between two subjects.

## Blender/gameplay lesson (only what is visible)

- Part 2 is a usable reference for a short upper-body dance/gesture layer
  (arm raises, fist gestures, head turns, brief smiles) — but only frames
  310–467, labelled as a second subject, not as a continuation of Part 1.
- Part 1 is a rear close-up posing reference only, with fragmented pose
  tracks; it is not a walk, stretch, dance, or full-body reference, and its
  pose rows must not be blended with Part 2's.
- NOT a face reference overall (face exists only on 45 Part 2 frames), NOT
  a hand reference for Part 1, and NOT a poke/contact reference.
- Tongue limitation stated plainly: no tongue track exists for this clip, so
  a retarget from these tracks alone would leave the tongue still; a tongue
  layer would need a tongueOut-capable tracker or hand-authored motion,
  never faked from these CSVs.

## Deliverables (all in `~/workspace/video-mocap/video171/`)

- `v171.mp4`, `track171.py`, all six CSVs (`v171_pose.csv`,
  `v171_face_mesh.csv`, `v171_face_blendshapes.csv`, `v171_eyes_lips.csv`,
  `v171_hands.csv`, `v171_body_params.csv`), frame checks in `frames/`,
  `video171_motion_notes.json`, this REPORT.md, `RECOVERED.md`
  (replacing FAILED.md, with the original failure preserved inside),
  `CLAIM.txt` (kept as-is).

## Limits

No retarget claimed (tracking CSVs are not playable clips; no bone maps
exist yet for Qhala/Daldri/Pond/Jessy). No cm measurements. No ARKit/Rokoko
claims. Nothing pushed. Tracker working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib`
+ video-mocap venv python; model files copied from the video152 job
(`face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite`;
pose model from `~/workspace/video-mocap/pose_landmarker.task`).

## Index note (action still needed — read before counting)

The master index was NOT updated by this job, deliberately: sibling jobs
hold folders 153–170 and were actively writing the index during this run
(the JSON already held FAILED entries for 163–167 and 172–173, and 171 was
ABSENT). The exact entry to add at reconciliation is recorded in
RECOVERED.md. Until that reconciliation runs, index totals must be
recomputed from the folders on disk, not from the stale totals line.
