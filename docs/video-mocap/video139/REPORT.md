# Video 139 — Pregnancy test time, 9dpo (Miyah Tucker)

- Share: https://www.facebook.com/share/r/1DxTangxff/
- Canonical reel: https://www.facebook.com/reel/1060039072398011
- Owner/caption (yt-dlp metadata): Miyah Tucker — "Pregnancy test time, 9dpo"
- File: v139.mp4 — 19,447,651 B, AV1, 1080x1920, 30 fps, 123.833 s, 3,715 frames,
  SHA-256 1f87e2753d2594209ae90e4821af84d71205f22f7170e62ca7db82bebc04ee31
- H.264 working copy: v139-h264.mp4 (required — OpenCV reads 0 frames from AV1 here)

## Content (frame-checked 0/30/60/90/120 seconds)

One woman in a bathroom, facing the camera, dark tank top and light jeans
shorts, holding a pregnancy test strip and talking to the camera; a red
cup sits in the foreground early on. Near the end she holds the test and
touches her belly, smiling. Upper body and hips are in frame throughout;
legs are mostly cut off below the thigh. Clothed throughout, single
subject, upright and frontal.

## Tracks (every frame at 30 fps, 3,715 rows each incl. header)

- Pose, 33 landmarks: v139_pose.csv — 3,637/3,715
- Face mesh, 478 landmarks: v139_face_mesh.csv — 3,347/3,715
- Face blendshapes, 52 categories: v139_face_blendshapes.csv — 3,347/3,715
- Eyes/lips derived table: v139_eyes_lips.csv — 3,347/3,715
- Hands, 2x21: v139_hands.csv — 3,240/3,715
- Silhouette + body parameters: v139_body_params.csv — 3,637/3,715

Face story (detected frames only): talking throughout — jaw_open mean
0.012, max 0.063; mouthPucker mean 0.127, max 0.994 (single-frame peak,
not a sustained pucker); 91 blink events (both eyes < 0.2 threshold).
Gaze is a 2D iris estimate, not eye-tracker data.

## Body parameters (upright filter: hip y at least 0.1 below shoulder y)

3,538/3,715 frames pass. Medians are reported because ranges are wide —
the subject moves toward/away from the camera and leans, so widths vary
with framing, not just with her body:
- Shoulder width (pose, normalised): median 0.4278, range 0.0179–0.7633
- Hip width (pose, normalised): median 0.2831, range 0.0–0.467
- Hip centre: cx range −0.3873–0.7732, cy range 0.4622–1.0347 — the
  out-of-0–1 values are frames where the pose tracker mis-assigns or the
  subject leans out of frame; they are kept in the CSV, not cleaned away,
  and medians (not extremes) are the usable summary.
- Silhouette row widths (frame 1080 px wide; row widths at landmark
  rows, NOT anatomical widths perpendicular to the body): shoulder
  median 639 px, hip 686 px, waist 660 px, chest 796 px.
- Circumferences: pixel-only ESTIMATES FROM 2D SILHOUETTE (pi x row
  width), NOT tape measurements, NOT centimetres (no calibration object
  visible): shoulder ≈ 2,008 px, hip ≈ 2,155 px, waist ≈ 2,074 px,
  chest ≈ 2,501 px medians.
- Thigh width L/R, calf width: NOT MEASURABLE for the full clip — left
  knee >= 0.5 visible on only 285/3,715 frames, right knee on 143/3,715
  (legs mostly below frame); thigh-gap rows exist on only 59 frames and
  are not a full-clip measure.
- Buttocks region: NOT VISIBLE — subject faces the camera; no rear view
  at any checked frame. No separation/depth claimed.
- Jiggle: PROXIES only (detrended motion, not tissue displacement).
  No separate jiggle amplitude is reported for this clip: the motion is
  talking, hand gestures, and leaning — gross motion dominates any
  tissue signal, and the wide framing changes make width SDs
  uninterpretable as jiggle.

## Blender / gameplay lessons (only what is visible)

- A long frontal talking clip: useful face/talking reference (mouth,
  blinks, hand gestures near the chest/belly), not a walk or a bounce.
- No poke/press/contact appears, so it teaches no dent or press timing
  and must not be used for belly-poke parameters.
- The hand-on-belly gesture near the end is a hand placement, not a
  poke — no dent timing can be read from it.

## What is NOT claimed

No retarget (tracking CSVs are not playable clips); no centimetre
measurements; no true circumferences; no 3D buttock/thigh geometry; no
tissue displacement; no ARKit/Rokoko/face-suit capture. MediaPipe-derived
2D estimates only.
