# Video 138 — Stomach Vacuum for Core Control & Strength (IamSugar)

- Share: https://www.facebook.com/share/r/1KWJrVpZKU/
- Canonical reel: https://www.facebook.com/reel/1763472528203376
- Owner/caption (yt-dlp metadata): IamSugar — "Stomach Vacuum for Core Control & Strength."
- File: v138.mp4 — 5,701,393 B, AV1, 1080x1920, 30 fps, 26.112 s, 783 frames,
  SHA-256 d8f043f203290323ef6278d4882b86913b529911bd0c240d78674d961e855890
- H.264 working copy: v138-h264.mp4 (required — OpenCV reads 0 frames from AV1 here)

## Content (frame-checked 0/200/400/600/780)

One woman on hands and knees on a pink yoga mat, side profile, black top,
light leggings, braided hair, face down toward the mat — a stomach-vacuum /
core-control exercise with small controlled core motion. Clothed throughout,
single subject, horizontal posture.

## Tracks (every frame at 30 fps, 783 rows each incl. header)

- Pose, 33 landmarks: v138_pose.csv — 783/783
- Face mesh, 478 landmarks: v138_face_mesh.csv — 0/783 (face down toward the
  mat, never frontal; no blink/gaze/mouth values, none filled in)
- Face blendshapes, 52 categories: v138_face_blendshapes.csv — 0/783
- Eyes/lips derived table: v138_eyes_lips.csv — 0/783
- Hands, 2x21: v138_hands.csv — 783/783 frames with a hand detected
  (near hand on the mat; 1 hand per frame)
- Silhouette + body parameters: v138_body_params.csv — 783/783

## Reliability filter (horizontal subject — adapted, as for video 132)

The upright filter (hip below shoulder) is invalid here: the subject is
horizontal on hands and knees. Filter used instead: visibility >= 0.5 for
both shoulders and both hips, coordinates in 0-1, shoulder-hip centre
distance >= 0.15 normalised. 783/783 frames pass.

## Body parameters — with the side-profile warning

In side profile, pose landmark widths COLLAPSE: the two shoulders and the
two hips sit almost on top of each other in image x, so pose widths are
projection artefacts, NOT anatomical widths:
- Shoulder width (pose, normalised): median 0.0385, range 0.0265-0.0476
- Hip width (pose, normalised): median 0.0037, range 0.0-0.0197
- Hip centre: cx range 0.5987-0.6136, cy range 0.5208-0.5252 — very small
  movement, i.e. controlled core work, not a bounce.
- Silhouette row widths are the body's horizontal SPAN at those rows in
  side view, NOT shoulder/hip widths: shoulder row median 608 px,
  hip row median 631 px (frame 1080 px wide). Do not use them as widths.
- Circumferences: NOT reported as single-body circumferences — the mask
  spans are side-view projections, and pi x span would not be a circumference.
- Thigh width L/R, calf width, thigh gap: NOT MEASURABLE per frame —
  right knee is >= 0.5 visible on 0/783 frames (occluded in side view),
  so the tracker writes 0 thigh-gap rows.
- Buttocks region: visible in side profile, clothed (light leggings).
  Lobe separation / crack line: NOT VISIBLE as a separation line in side
  profile; no 3D depth claimed or inferred.
- Jiggle: PROXIES only (detrended-motion, not tissue displacement).
  Hip centre moves ~0.015 normalised in x across the whole clip — small
  controlled sway. No separate belly jiggle proxy is reported: the belly
  is not isolated as its own region in this side-view core exercise, and
  the stomach-vacuum motion is a slow controlled draw-in, not an oscillation.

## Blender / gameplay lessons (only what is visible)

- Small controlled core motion with a near-still upper body and hands
  planted — a reference for a slow core-control / breathing layer, not a
  walk or a bounce.
- No poke/press/contact appears, so it teaches no dent or press timing
  and must not be used for belly-poke parameters.
- Face layer must come from another source (0 face frames).

## What is NOT claimed

No retarget (tracking CSVs are not playable clips); no centimetre
measurements; no true circumferences; no 3D buttock/thigh geometry; no
tissue displacement; no ARKit/Rokoko/face-suit capture — and no face
values at all for this video. MediaPipe-derived 2D estimates only.
