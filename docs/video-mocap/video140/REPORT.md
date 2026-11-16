# Video 140 — It's not fake (ItsWynter)

- Share: https://www.facebook.com/share/r/19Xddh3F42/
- Canonical reel: https://www.facebook.com/reel/1653532349453827
- Owner/caption (yt-dlp metadata): ItsWynter — "It's not fake"
- File: v140.mp4 — 2,947,227 B, AV1, 576x1024, 29.97 fps, 22.289 s, 668 frames,
  SHA-256 e83e148cff6355c6332ecb23793187e41c86a832a2449efd265a6abd0acdd0bb
- H.264 working copy: v140-h264.mp4 (required — OpenCV reads 0 frames from AV1 here)

## Content (frame-checked 0/7/14/21 seconds)

One woman in a bathroom, facing the camera, long floral dress (pink/black),
replying on screen to a comment ("I think this sound is not real"). She
talks and sways/dances lightly in place, arms mostly behind her back or
low. Clothed throughout, single subject, upright and frontal.

## Tracks (every frame at 29.97 fps, 668 rows each incl. header)

- Pose, 33 landmarks: v140_pose.csv — 668/668
- Face mesh, 478 landmarks: v140_face_mesh.csv — 666/668
- Face blendshapes, 52 categories: v140_face_blendshapes.csv — 666/668
- Eyes/lips derived table: v140_eyes_lips.csv — 666/668
- Hands, 2x21: v140_hands.csv — 92/668 (arms are mostly behind the back
  or out of frame in this pose; the low hand count is real, not a failure)
- Silhouette + body parameters: v140_body_params.csv — 668/668

Face story (detected frames only): talking throughout, 15 blink events
(both eyes < 0.2 threshold). Gaze is a 2D iris estimate, not eye-tracker
data.

## Body parameters (upright filter: hip y at least 0.1 below shoulder y)

668/668 frames pass — stable frontal framing, tight ranges:
- Shoulder width (pose, normalised): median 0.3567, range 0.3097–0.3779
- Hip width (pose, normalised): median 0.2097, range 0.1667–0.2341
- Hip centre: cx range 0.4684–0.5431, cy range 0.6365–0.7412 — small sway
  with a light dance bounce, not a big weight shift.
- Silhouette row widths (frame 576 px wide; row widths at landmark
  rows, NOT anatomical widths perpendicular to the body): shoulder
  median 299 px, hip 271 px, waist 307 px, chest 382 px.
- Circumferences: pixel-only ESTIMATES FROM 2D SILHOUETTE (pi x row
  width), NOT tape measurements, NOT centimetres (no calibration object
  visible): shoulder ≈ 939 px, hip ≈ 851 px, waist ≈ 964 px,
  chest ≈ 1,200 px medians.
- Thigh width L/R, calf width: NOT MEASURABLE for the full clip — the
  long dress covers the legs; left knee >= 0.5 visible on only 32/668
  frames, right knee on 313/668; thigh-gap rows exist on only 32 frames
  and are not a full-clip measure.
- Buttocks region: NOT VISIBLE — subject faces the camera; no rear view
  at any checked frame. No separation/depth claimed.
- Jiggle: PROXIES only (detrended motion, not tissue displacement).
  Hip-centre x range ~0.075 normalised across the clip is small
  controlled sway/dance motion; no separate tissue jiggle amplitude is
  reported, since the dress covers the body and gross sway dominates.

## Blender / gameplay lessons (only what is visible)

- A short frontal talking + light sway/dance clip: useful face/talking
  and gentle sway reference, not a walk.
- No poke/press/contact appears, so it teaches no dent or press timing
  and must not be used for belly-poke parameters.

## What is NOT claimed

No retarget (tracking CSVs are not playable clips); no centimetre
measurements; no true circumferences; no 3D buttock/thigh geometry; no
tissue displacement; no ARKit/Rokoko/face-suit capture. MediaPipe-derived
2D estimates only.
