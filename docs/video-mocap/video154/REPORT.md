# Video 154 — REPORT

## Download (already on disk — NOT re-downloaded, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/1CMzM1UAJT/
- Canonical reel: not recorded (no download metadata file in the folder; not guessed).
- Owner / post caption: not recorded (no metadata file in the folder; none invented).
  On-screen caption words visible IN the video itself: "the" (frame 660),
  "not" (frame 990), "for" (frame 330, over the poster insert).
- File: `v154.mp4` — 15,329,159 B, VP9, 1080×1920, 29.962 fps, 44.089 s,
  1321 frames,
  SHA-256 `96c7cfa9e350cb63cc35bbf794b0efc80313671b32c10f8f92187b15f8fe5535`
- Working copy: `v154-h264.mp4` (H.264, 1080×1920, 29.962 fps, 1321 frames,
  36,509,736 B,
  SHA-256 `b37346004313387fb0bc7edac08b199f439f42f1318038bf2afe827429f78dcc`),
  used for tracking. (A parallel job was converting this same file when work
  started; its finished copy was verified by frame count before tracking.)
- Tracker script: `track154.py` — the copy found in the folder wrote generic
  names (`vpose.csv`, `vface_mesh.csv`, …); those were fixed to `v154_*`
  before running. No other script change.

## Content (frame checks 0 / 330 / 660 / 990 / 1320)
Single woman, selfie framing, head + upper torso only, indoors against a
plain wall. Short curly blonde hair, dark blue zip-neck top.
- Frame 0: side profile, tongue stuck out.
- Frames 322–414 (t 10.75–13.82 s): CUT to a full-screen event poster
  (Nairobi Street Food Festival, Sherehe Edition, 7 Nov 2026, Jamhuri
  Showground) — a NON-PERSON insert, not the woman. Per the segment-split
  rule this cut is its own segment (see below); it was kept inside this
  track because this job's deliverable is one track per video, and it is
  flagged here so the parent can split it out. Never delete it, never
  count it as person motion.
- Frame 660: front-facing, talking/lip-sync, on-screen word "the".
- Frame 990: front-facing, on-screen word "not".
- Frame 1320: broad smile, both hands raised toward the camera, fingers
  spread, playful gesture.
This is a captioned talking / lip-sync + expression selfie clip.
No poke, press, or dent appears — do not use for belly-poke parameters.
Not a walk, dance, or full-body clip.

## Segments (from detection + frame checks)
- Person selfie: frames 0–321, then 415–1320.
- Non-person poster insert: frames 322–414 (93 frames). Face detection is
  0 on all 93; pose fires on 21 of them (false positives on poster
  graphics — those pose rows are NOT a person).
- Single extra face-miss frame: 1058 (blink/turn, negligible).

## Tracks (every frame at 29.962 fps, 1321 rows each)
- Pose, 33 landmarks: 1249/1321 flagged detected — includes ~21 poster
  false positives, so person-pose is ≈1228 frames.
- Face mesh, 478 landmarks: 1227/1321 (frames 0–321 and 415–1320 except 1058).
- Face blendshapes, 52 categories: 1227/1321 — verified: NO tongue column
  in this tracker's blendshape output, so the tongue-out moment at frame 0
  is visible in the video but tongue motion is NOT in any CSV.
- Eyes/lips derived table: 1227/1321 (same frames).
- Hands, 2×21: 57/1321 frames with a hand detected (first frame 184,
  last 1320 — intermittent, mainly the ending hand-to-camera gesture;
  wrist visibility ≥0.5: left 34 frames, right 87 frames).
- Silhouette + body parameters: 1321 rows; selfie mask detected on 1321/1321
  (mask = head/shoulders selfie silhouette, not a full body).

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This is a HEAD-AND-SHOULDERS SELFIE: the torso
below the chest is NOT VISIBLE in any person frame, so body widths are
NOT MEASURABLE from this clip. Do not quote any width below as a body
measurement.
- Pose "shoulder width" median 0.7058 and "hip width" median 0.4970 are
  NOT body widths: shoulders sit at the frame edges in selfie framing,
  and hips are visible ≥0.5 on only 20/1321 frames. Hip-centre y runs to
  1.4892 — outside the frame — which proves the lower-body landmarks are
  tracker hallucination below the visible frame, not a person.
- Torso-lean median −175.5° is NOT INTERPRETABLE (same hallucinated hips).
- Mask row-width median at the shoulder row is 964 px (1249 rows) — that
  is how wide the selfie silhouette fills the frame, NOT an anatomical
  shoulder width.
- Mask hip / waist / chest medians (208 / 216 / 209 px) rest on only
  15–20 frames each and are NOT representative; thigh and calf have
  0 rows; thigh gap has 0 rows → NOT MEASURABLE.
- Knees visible ≥0.5: left 17/1321, right 0/1321.
- Buttocks: NOT VISIBLE (below frame, clothed top only in view).
- Tissue jiggle: NOT MEASURED (no torso below chest in view).
- Face/eyes/lips medians (1227 face-detected frames, normalised only):
  eye-open left 0.168, right 0.154; jaw-open 0.0194; mouth width 0.1789;
  mouth-open ratio 0.1063. Top blendshape medians: eyeLookDownRight
  0.6258, eyeLookDownLeft 0.6248, browInnerUp 0.4699, mouthSmileLeft
  0.1926, mouthSmileRight 0.1965 — a looking-down/sideways, talking,
  smiling face track, not a neutral-face track.

## Blender / gameplay lesson (only what is visible)
Reference for a selfie-style talking / lip-sync face performance: side
profile with tongue out, front talking with caption timing, brow and
smile movement, and a closing broad smile with both hands raised to the
camera. Useful as a FACE + upper-body expression reference and for
caption-timed lip movement. NOT a body/pose reference (no torso below
chest in view), NOT a walk reference, NOT a hand reference except the
ending gesture, and NOT a poke/contact reference.
Any clip from it must be labelled LEAD-SUBJECT-ONLY and SELFIE-FRAMING,
with poster-insert frames 322–414 excluded from person motion.

## Files
- `v154.mp4`, `v154-h264.mp4`, `track154.py`, `track154.log`
- `v154_pose.csv`, `v154_face_mesh.csv`, `v154_face_blendshapes.csv`,
  `v154_eyes_lips.csv`, `v154_hands.csv`, `v154_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (330, poster insert),
  `check_3.jpg` (660), `check_4.jpg` (990), `check_5.jpg` (1320)
- `video154_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips; no bone maps
exist yet for Qhala/Daldri/Pond/Jessy). No cm measurements. No
ARKit/Rokoko claims. Nothing pushed to any repo. Master index NOT updated
(parent consolidates).
