# CORRECTION (2026-11-04): this study is video 173, NOT video 44.
# The file is byte-identical (SHA-256 25d35c55...) to video 173's FDown download
# (share 1NFhEP7Eud, reel 1338301478279506). The "candidate for 44" wording below
# is superseded; see RECOVERED.md in this folder. Measurement values unchanged.

# Video 44 — user-uploaded candidate (identity UNCONFIRMED by reel ID)

## Identity caveat — read first
- This folder's file comes from **Jay's direct upload** (2026-11-04), NOT from a Facebook download.
- Jay believes this upload is "probably" video 44. That is his belief, **not proof by reel ID**.
- Video 44's known facts: share https://www.facebook.com/share/r/1CskxjfySA/ , reel ID 3269914576536422,
  FDown reported it private and its private-video tool was NOT used, so 44 stayed FAILED.
- **Do not state this file IS video 44.** It is recorded as: **user-uploaded candidate for 44,
  identity unconfirmed by reel ID.** If a reel-ID match is ever proven, that proof must be added here;
  until then the candidate wording stands.
- Original upload untouched at:
  `~/workspace/user/media_library/video/25/25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842.mp4`
  This folder's copy is `v44.mp4` (same bytes, SHA-256 verified below).

## File facts (verified with ffprobe + sha256sum)
- File: `v44.mp4` — 735,155 B, H.264, 720×1280, 30 fps, 3.203 s, 92 frames
- SHA-256: `25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842`
- No H.264 working copy needed (upload is already H.264; tracking ran on `v44.mp4` directly).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter),
  every frame at source 30 fps, via `track44.py` (adapted from the video-148 tracker script).
  Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/30/60/91)
- Single woman, alone, kneeling/posing on a bed/couch, back and side to camera, looking over her
  shoulder at camera throughout. Bright pink two-piece outfit with matching pink leg coverings,
  long dark braids, large teddy bear beside her, purple wall and white window blinds behind her.
- A short posing clip, not a walk, dance, stretch, or routine: mostly a held rear-view pose with
  small sway/weight shift, head turns, and face changes (pout early, smile late).
- Clothed in the pink outfit throughout. No second person.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be
  used for belly-poke parameters.**

## Tracks (92 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **92/92**
- Face mesh, 478 landmarks: **92/92**
- Face blendshapes, 52 categories: **92/92** — verified: **no tongue column** in this tracker's
  blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **92/92**
- Hands, 2×21: **0/92** — hands are mostly occluded/behind the body or out of frame in this
  rear-view pose; that is framing, not proof of no hands, and no hand values were filled in.
- Silhouette + body parameters: **92 rows**; selfie mask on 92/92.

## Face numbers (usable result, with one caveat)
- jawOpen median 0.0043 — mouth essentially closed throughout; NOT a wide-jaw-open clip.
- mouthPucker median 0.0424 — pout is brief/early, not sustained.
- mouthSmileLeft median 0.2490 / mouthSmileRight median 0.7126 — the left/right gap is a
  **3/4 over-shoulder angle artefact**, not an anatomical asymmetry; smiles are late-clip moments.
- browInnerUp median 0.6526 — brows held raised.
- Eye-open median L 0.2041 / R 0.3386 (same angle caveat as smile).
- Gaze (2D iris estimate) dx median L −0.1767 / R −0.1515 — looking to the side, consistent with
  the over-shoulder look at camera.
- Blink events (blendshape > 0.5 crossings): L 1, R 1 — tracker-threshold counts, not a verified
  blink rate. Max eyeBlink L 0.7145, R 0.5158.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths (medians, rear-view projections, NOT frontal anatomical widths):
  shoulder 0.2024, hip 0.2223 (normalised).
- Silhouette mask row medians (pixels, 720 px frame, NOT anatomical widths):
  shoulder 273, chest 467.5, waist 551, hip 658. Hip/waist rows are wide because the rear view
  fills the frame and the mask may merge adjacent couch/teddy pixels at those rows — medians
  only, with caution; do not quote them as body measurements. Circumference columns in the CSV
  are π × row width, pixels only.
- Thigh rows: none. Calf rows: none. Thigh gap: **NOT MEASURABLE** (no thigh rows; legs are
  folded/kneeling and largely below frame edge). Left knee visible ≥ 0.5 on 0/92 frames,
  right knee on 55/92.
- Hip-centre x range 0.2783–0.4421 — small side-to-side sway in a held pose, not a walk path.
- Buttocks: visible in rear view; lobe separation is visible in the frame checks, but **no
  separation measurement is claimed** from this 2D video and no 3D depth is claimed.
- Tissue jiggle: **NOT MEASURED** — width variation here is pose sway and framing,
  motion-dominated, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A rear-view held-pose / over-shoulder-look reference: kneeling pose, small hip sway and weight
  shift, head turns, pout-to-smile face change, raised brows, side glance at camera.
- NOT a walk, dance, stretch, or locomotion reference; NOT a face-frontal reference (face is
  3/4 over-shoulder throughout); NOT a hand reference (hands untracked); NOT a poke/contact
  reference.
- Any clip from it must be labelled USER-UPLOAD-CANDIDATE-FOR-44 (identity unconfirmed) and
  REAR-VIEW.

## Deliverables in this folder
- `v44.mp4`, `track44.py`, `v44_pose.csv`, `v44_face_mesh.csv`, `v44_face_blendshapes.csv`,
  `v44_eyes_lips.csv`, `v44_hands.csv`, `v44_body_params.csv`, frame checks in `frames/`
  (check_1–4 = frames 0/30/60/91), `video44_motion_notes.json`, `USER-UPLOAD.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`,
  `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips; no bone maps exist yet for
  Qhala/Daldri/Pond/Jessy). No cm measurements. No ARKit/Rokoko claims. Nothing pushed.
- Identity remains **candidate, unconfirmed by reel ID** until proven otherwise.
