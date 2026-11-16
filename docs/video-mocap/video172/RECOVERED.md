# Video 172 — RECOVERED (see REPORT.md for the full study)

- Original yt-dlp failure: `[facebook] 986196760739060: Cannot parse data` (all forms).
- Recovery: FDown.vn public link box, 720P HD direct, no login, no private-video tool.
- File verified: 2,303,579 B, 720x1280, 30 fps, 17.633 s, 529 frames, SHA-256 e7ad2abe...

# Video 172 — RECOVERED via FDown browser job, fully mocapped and studied

## File facts (verified with ffprobe + sha256sum)
- Share: https://www.facebook.com/share/r/1MqbiP4cbd/
- Canonical reel: https://www.facebook.com/reel/986196760739060/
- File: `v172.mp4` — 2,303,579 B, H.264, 720×1280, 30 fps, 17.633 s, 529 frames
- SHA-256: `e7ad2abead2d61358b80128ef1771b5459d6dc0fde540cc377d575f9e64bea74`
- Original yt-dlp failure (all three forms): `[facebook] 986196760739060: Cannot parse data`
- Recovery: FDown.vn public link box only (no login, no private-video tool), highest direct
  MP4 offered: 720P HD. No H.264 working copy needed (file is already H.264).
- Owner/caption: unknown (FDown gave duration/quality only), nothing invented.
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker,
  selfie segmenter), every frame at source 30 fps, via `track172.py` (adapted from the
  video-148/video-44 tracker). Working combo:
  `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/132/264/396/528)
- Single woman, alone, mirror selfie indoors (doorframe, light switch, patterned rug and
  furniture visible behind her). The camera is held tilted (rotated) throughout and very
  close to the body for most of the clip: early frames are a close crop of torso and
  thighs, later frames pull back to show more of the upper body and part of the face.
- **Two segments spliced in one file (outfit change):** grey sleeveless top + light
  underwear in the early part (frames 0–132 checks), blue short-sleeve top + yellow
  patterned underwear from about frame 264 onward (264/396/528 checks). Per the
  segment-split rule this file should be treated as two segments if it is ever cut into
  clips; the tracks below are for the whole file as delivered, not per segment.
- Movement: slow posing — shifting weight, slight turns, arm/hand movements at the frame
  edges; no walk, dance routine, or stretch sequence. The clip is body-focused posing,
  not a face clip.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must
  not be used for belly-poke parameters.**

## Tracks (529 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **278/529** detected. Detection is intermittent early (short runs
  22–173) and near-continuous late (362–528); the gaps are close-crop framing — the body
  fills and leaves the frame — not tracker failure, and no values were filled in.
- Face mesh, 478 landmarks: **53/529** — frames 440–491 plus frame 500 only, when the
  camera pulls back far enough to show part of the face. The face layer is thin and
  partial (profile/edge-of-frame); it is not a usable full face track.
- Face blendshapes, 52 categories: **53/529** — verified: **no tongue column** in this
  tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **53/529** (same frames as face).
- Hands, 2×21: **149/529** frames with a hand — hands appear at frame edges (mirror
  selfie arm); many frames have the hands out of the cropped frame.
- Silhouette + body parameters: **529 rows**; selfie mask on 529/529.

## Face numbers (thin layer — 53 frames only, treat with caution)
- jawOpen median 0.0005 / max 0.0025 — mouth essentially closed on the few face frames.
- mouthPucker median 0.0907 / max 0.3607 — no sustained pout.
- mouthSmile medians ~0.004–0.007, maxima ~0.25–0.36 — small, late-clip moments only.
- browInnerUp median 0.001 (effectively absent); browDownLeft median 0.5092 /
  browDownRight median 0.0881 — the left/right gap is a **side-angle artefact** of the
  partial face, not an anatomical asymmetry.
- Eye-open medians L 0.1481 / R 0.0858; eyeBlink medians L 0.6121 / R 0.2852 — same
  angle caveat; these are tracker values on partial faces, not a verified blink rate.
- Gaze is a 2D iris estimate on partial faces; not quoted as a reliable gaze track here.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- **Camera-tilt warning:** the camera is rotated throughout, so the tracker's
  `torso_lean_deg` median 131.8° is a **camera-rotation artefact, NOT a body lean**.
  Do not quote it as posture.
- Pose widths (medians over the 278 detected frames, close-crop projections, NOT
  anatomical widths): shoulder 0.4054 (max 0.8549 — values near 1.0 prove the body fills
  the frame), hip 0.3390. Shoulder/hip visibility ≥ 0.5 on 278/274 frames respectively
  when detected; knees ≥ 0.5 on only 80 (left) / 103 (right) frames; ankles ≥ 0.5 on
  0/529 — legs below the knees are out of frame, so calf widths are NOT MEASURABLE.
- Silhouette mask row medians (pixels, 720 px frame, NOT anatomical widths): shoulder
  529, chest 660.5, waist 651, hip 584. Rows at 719 px (the full frame width) occur —
  the close crop fills the frame — so these medians describe framing, not body size.
  Circumference columns in the CSV are π × row width, pixels only.
- Thigh gap: **NOT MEASURABLE as a frontal gap.** Thigh rows exist on only 80/529 frames
  (tilted close crop, legs partly out of frame); of those, 64 read 0 px (thighs
  touching/overlapping) and 16 read nonzero (median 27.5 px, max 99 px) — those nonzero
  readings are crop/angle artefacts, not a measured gap. Combined thigh width median
  624 px on 64 rows is likewise a frame-filling crop span, not a measurement.
- Hip-centre x median 0.4289 (max 1.1005 — values > 1.0 are extrapolations beyond the
  frame edge) — small sway in a held pose, not a walk path.
- Buttocks: NOT VISIBLE as a rear view in these checks (front/side mirror selfie framing).
- Tissue jiggle: **NOT MEASURED** — width variation here is camera distance, crop, and
  pose sway, motion-dominated, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A close-crop mirror-selfie posing reference: weight shift, slight turns, arm/hand
  movement at frame edges, two outfits in one file (grey sleeveless, then blue
  short-sleeve). Useful only as a posing/stance reference with heavy framing caveats.
- NOT a walk, dance, stretch, or locomotion reference; NOT a face reference (face on
  only 53/529 frames, partial); NOT a hand reference (hands on 149/529, edge-of-frame);
  NOT a poke/contact reference. If ever clipped, split at the outfit change first and
  label each segment separately; do not treat the whole file as one continuous take.
- Any clip from it must be labelled CLOSE-CROP + TILTED-CAMERA + TWO-SEGMENT.

## Deliverables in this folder
- `v172.mp4`, `track172.py`, `v172_pose.csv`, `v172_face_mesh.csv`,
  `v172_face_blendshapes.csv`, `v172_eyes_lips.csv`, `v172_hands.csv`,
  `v172_body_params.csv`, `video172_motion_notes.json`, frame checks in `frames/`
  (f0/f132/f264/f396/f528), `RECOVERED.md` (this recovery note is also in REPORT.md).
- Model task files copied here for the run: `face_landmarker.task`,
  `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from
  `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips; no bone maps exist yet for
  Qhala/Daldri/Pond/Jessy). No cm measurements. No ARKit/Rokoko claims. Nothing pushed.
