# Video 333 — REPORT (plain-language study + mocap coverage)

## What the video shows
One woman, alone, in a bedroom, filmed from a low angle (camera looking up).
She wears a tight black bodysuit with a white-patterned neckline, sheer black
tights, layered necklaces, and a brown devil-horn headband. She lip-syncs to a
repetitive song, poses with her hands on her hips, sways her hips side to side,
and adjusts her posture. Behind her: leopard-print curtains, a pink poster,
a shelf with shoes and bottles, and a teddy bear. It is a short posing /
dance clip, not a walk and not a poke-timing reference.

## Source record (archive)
- Share link (verbatim): https://www.facebook.com/share/r/1EPUHSJatN/
- Share code: 1EPUHSJatN
- Canonical reel: https://www.facebook.com/reel/1468037598494392/
- Author: Calypsodreamsss (per share-page crawl; posted 2026-08-28)
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL
  (yt-dlp 2026.10.26). No FDown needed.
- Original file: v333.mp4 — 1,500,222 bytes, AV1, 1080x1920, 30 fps, 102 frames,
  3.400 s, SHA-256 e47199916dc6663436a5273b9a51bd89aa9c1ad1efa21f5ac6698824c4f8691d
- H.264 working copy: v333_h264.mp4 — 2,643,259 bytes (AV1 reads 0 frames in
  OpenCV, so all tracking ran on the H.264 copy; the original is kept as-is)
- Tracker: track333.py (adapted from the video 332 tracker), MediaPipe 1.2.0,
  pose landmarker + face landmarker (478 mesh + 52 blendshapes) + hand
  landmarker (2 hands x 21) + selfie segmenter, every frame at 30 fps.
- Overlay: make_overlay.py — pose skeleton (green) + face-mesh dots (cyan) +
  hand dots (red); video v333_overlay.mp4 (102 frames, 3.400 s) and stills
  overlay_f0.jpg, overlay_f51.jpg, overlay_f101.jpg. Overlay still f51 was
  viewed and lines up on the body, face, and hands.

## Segments (segment rule applied)
ONE segment, single female subject, frames 0-101. ffmpeg scene detection at
threshold 0.4 found no cuts. No group, no second subject, no non-person insert
bits. Nothing deleted, nothing averaged across subjects.

## Mocap coverage (measured, not claimed)
- Body pose: 102/102 frames. Hips, knees, shoulders, elbows, wrists all
  tracked throughout. Hip centre x moves 0.523-0.581 (normalised frame width)
  = the visible hip sway. Hip width 0.178-0.194, shoulder width 0.263-0.289
  (normalised, NOT centimetres — no cm measurements, ever).
- Face: 73/102 frames. Frames 0-28 (the first ~0.97 s) have NO face track —
  the low camera angle defeats the detector at the start; face tracking runs
  from frame 29 to the end. On tracked frames: lip pucker peaks at 0.86
  (the lip-sync pout is the main mouth motion), brows raised almost throughout
  (browInnerUp max 0.99, mean 0.70), jaw stays mostly closed (jawOpen max
  0.19 — closed-mouth lip-sync, not open-mouth), smiles peak 0.63 left /
  0.76 right, eye-blink right peaks 0.42. Gaze reads downward (eyeLookDown
  ~0.31-0.33 at mid-clip) — she is looking down into the low camera.
- Eyes/lips detail: veyes_lips.csv carries eye-open, gaze estimates, and
  blendshape copies for all 102 rows (face rows 0-28 are detected=0).
- Hands: 102/102 frames with at least one hand; 2 hands on 84 frames, 1 hand
  on 18 frames. Hands are on the hips / adjusting the bodysuit for most of
  the clip, so finger detail is a held grip, not free gestures.
- Body parameters: selfie mask detected 102/102. Thigh gap = 0 throughout
  (legs together in this framing). Chest/waist/hip/thigh/calf mask widths are
  in vbody_params.csv as pixel/normalised values only.
- Buttocks: FRONT view only in this clip. No lobe separation or crack line is
  visible from the front, and none is inferred. Recorded as NOT VISIBLE, never
  guessed from 2D.

## Caveats — read before reusing this clip
- torso_lean_deg in vpose.csv reads about -178.5 to -171. That is a formula
  artefact of the angle convention (shoulder-centre vs hip-centre), NOT a
  real backward lean. Do NOT use it as a lean or poke parameter.
- Feet and ankles are cropped by the framing at the bottom of the shot.
  Ankle visibility averages 0.68-0.86 (vs 0.96+ for knees, ~1.0 for hips and
  shoulders), so anything below the knee is less reliable here.
- Face frames 0-28 are genuinely missing, not filled. Any face animation
  built from this clip must start at frame 29 or hold a neutral face for the
  first second — never invent the missing mouth shapes.
- NO tongue column exists in these trackers (same limit as every video).
  Tongue is not tracked and not drawn in the overlay.
- This clip teaches posing, hip sway, and lip-sync pout. It does NOT teach
  walking (she stays in place), poke timing, or rear-view motion.

## Files in this folder
v333.mp4 (original), v333_h264.mp4 (working copy), vpose.csv,
vface_mesh.csv, vface_blendshapes.csv, veyes_lips.csv, vhands.csv,
vbody_params.csv, track333.py, make_overlay.py, v333_overlay.mp4,
overlay_f0.jpg, overlay_f51.jpg, overlay_f101.jpg, frames/f0.jpg,
frames/f25.jpg, frames/f51.jpg, frames/f76.jpg, frames/f101.jpg,
CLAIM.txt, INFO.txt, REPORT.md, face_landmarker.task, hand_landmarker.task,
selfie_segmenter.tflite
