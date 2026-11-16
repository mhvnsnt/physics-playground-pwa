# Video 159 — REPORT

## Download (pinned route, first try, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/1EBFc22hqJ/
- Canonical reel: https://www.facebook.com/reel/3411759922317796/
- Owner: Calypsodreamsss (yt-dlp uploader). Caption (yt-dlp description,
  verbatim): "Get up and play with me"
- File: `v159.mp4` — 6,318,805 B, AV1, 1080×1920, 29.97 fps, 18.519 s,
  555 frames,
  SHA-256 `c717a5986fca036bb8d245bdb06c69cfbc62c40f56fcc9c80e7439d39f43a9f7`
- Working copy: `v159-h264.mp4` (H.264, 1080×1920, 8,360,070 B), used for tracking
  (OpenCV reads 0 frames from AV1 on this VM).
- Duplicate check: share code `1EBFc22hqJ` was not in
  ~/workspace/mocap-library/MASTER-INDEX.json at start (152 videos indexed).
  No collision with an existing folder. No FDown browser route needed.

## Content (frame checks 0 / 138 / 277 / 416 / 554, plus 510)
Full-body dance in a living room, single lead woman in a pink long-sleeve
two-piece loungewear set (cropped top, flared pants), hair in a top bun,
dancing in place in front of a couch — hip sway, weight shifts, arm swings,
and turns, head mostly down or turned away from camera (frames 0, 138, 277).
A cat appears at the bottom-right of frame 0, and a dark shape (another person
lying on the couch) is in the background, but the pose tracker is
single-subject, so only the lead dancer is tracked. The phone/camera falls
during the later part: frame 416 is already ceiling, and frame 554 is blurred
floor/ceiling. Frame 510 (in the tail) shows her picking the phone up,
smiling, blurred and sideways. So the usable dance is frames 0–402
(continuous pose detection); frames 403–554 are the fall, tumble, and pickup,
not dance. No poke, press, or dent appears — do not use for belly-poke
parameters. Not a walk (she stays in place) and not a face clip (her face is
turned away for the whole dance).

## Tracks (every frame at 29.97 fps, 555 rows each)
- Pose, 33 landmarks: 447/555 flagged detected — continuous 0–402 (403 dance
  frames), then only sporadic tail detections (403–554: fall/pickup, odd
  angles, partial body). Dance-frame visibility: shoulders 403/403,
  hips 403/403, knees 403/403, ankles 399/403 and 398/403, all ≥0.5.
- Face mesh, 478 landmarks: 8/555 — frames 507–514 ONLY, the blurred pickup
  moment in the tail, not the dance. These 8 frames are not a usable face
  layer, nothing filled in.
- Face blendshapes, 52 categories: 8/555 (same 8 tail frames) — verified:
  NO tongue column in this tracker's blendshape output, so tongue motion is
  not in any CSV
- Eyes/lips derived table: 8/555 (same 8 tail frames only)
- Hands, 2×21: 26/555 frames with a hand — hands are visible at the dancer's
  sides in the frame checks (e.g. frame 277), but the tracker only catches
  26 frames (motion blur, hands at the body edge, loose sleeves); this is a
  partial hand track, not a full hand layer, and not proof that hands are
  absent in the other frames
- Silhouette + body parameters: 555 rows; selfie mask detected on 523/555
  (the 32 missing are in the fallen-camera tail)

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only, computed over
the DANCE frames 0–402 only. NOT cm. No 3D depth is claimed. Full-file
medians are NOT quoted, because the tail (403–554) contaminates them
(full-file hip-centre x range −1.32 to 2.18, i.e. off-frame outliers).
- Pose shoulder-width median 0.1641, hip-width median 0.1158 (normalised,
  403 dance frames; frontal/three-quarter view, loose clothing, so these are
  image-space projections, not anatomical widths)
- Torso-lean median −169.2° is a formula artefact of the script's
  atan2 formula for an upright frontal subject (shoulders above hips in image
  space lands near ±180°) — NOT INTERPRETABLE as a lean angle, and must not
  be quoted as one
- Hip centre (dance only): x median 0.5607, range 0.2816–0.6154, SD 0.0391;
  y median 0.4664, SD 0.068 — hip movement in place during the dance
  (weight shifts and sway), NOT tissue jiggle on its own
- Mask silhouette row-width medians, dance frames (pixels, NOT anatomical
  widths; a row width is the whole silhouette span at that height, including
  arms/loose clothing where they fall on that row): shoulder 350 (399 rows),
  hip 448 (399), waist 542 (399), chest 495 (399), thigh 420 (400),
  calf 396 (394). Waist reading wider than hip/chest is a silhouette-row
  effect (arms, top flare, and the cropped top's hem at that height), NOT a
  claim that her waist is wider than her hips. Circumferences in the CSV are
  π × row width, pixels only.
- Thigh gap (dance frames): median 0 px over 400 rows, nonzero on 125 rows,
  max 211 px — i.e. legs together/touching in frontal projection most of the
  time, opening during wide dance steps. Do not quote 0 px as a resting gap,
  and do not quote 211 px as a resting gap either; both are dance-phase
  values.
- Buttocks: visible clothed in frontal/three-quarter view in the dance
  frames; no lobe-separation measurement is claimed from a clothed
  frontal/three-quarter view, and no 3D depth is claimed.
- Tissue jiggle: NOT MEASURED as a separate quantity (hip-centre and
  silhouette variation here is whole-body dance movement in loose clothing,
  not isolated tissue displacement).

## Blender / gameplay lesson (only what is visible)
In plain words: a reference for a woman dancing in place in her living room
in pink loungewear — hip sway, weight shifting side to side, arms swinging
loosely at her sides, turns with her head down, all in one spot, ending when
the phone falls over. Useful as a standing dance / hip-sway idle reference
for a living-room scene, and as a caution example: the last ~5 seconds are
camera-fall footage and must be cut before any use. NOT a walk reference
(she stays in place), NOT a face reference (face turned away during the
dance; only 8 blurred pickup frames), NOT a full hand reference (26 hand
frames only), and NOT a poke/contact reference. Any clip from it must be
labelled LEAD-SUBJECT-ONLY, DANCE FRAMES 0–402 ONLY.

## Files
- `v159.mp4`, `v159-h264.mp4`, `track159.py`, `track159.log`
- `v159_pose.csv`, `v159_face_mesh.csv`, `v159_face_blendshapes.csv`,
  `v159_eyes_lips.csv`, `v159_hands.csv`, `v159_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (138), `check_3.jpg` (277),
  `check_4.jpg` (416, ceiling after fall), `check_5.jpg` (554, blurred tail),
  `check_face510.jpg` (frame 510, pickup)
- `video159_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips). No cm measurements.
No ARKit/Rokoko claims. Nothing pushed to any repo. Master index not updated
(parent consolidates).
