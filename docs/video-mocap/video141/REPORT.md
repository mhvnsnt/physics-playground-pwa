# Video 141 — 🍫🎂 (Krisavia Curry)

- Share: https://www.facebook.com/share/r/1RwYJe9L4v/
- Canonical reel: https://www.facebook.com/reel/1432313972142052
- Owner/caption (yt-dlp metadata): Krisavia Curry — "🍫🎂"
- File: v141.mp4 — 26,741,782 B, AV1, 1080x1920, 30 fps, 78.433 s, 2,353 frames,
  SHA-256 bf5806dc2f28b13207cc0d3d4d022236d63ac7f09715a91d38d3147eef04318f
- H.264 working copy: v141-h264.mp4 (required — OpenCV reads 0 frames from AV1 here)

## Content (frame-checked 0/20/40/60/78 seconds)

Baking a chocolate cake, mixed shots: close-ups of hands pouring liquid
into a bowl of cake mix and eggs (Duncan Hines Classic Yellow box
visible), and full-body kitchen shots of one woman in a polka-dot outfit
opening the oven and working at the counter. Clothed throughout, single
subject. This is a MIXED video — close-ups and full-body segments — so
pose/face coverage is partial by shot, not by failure.

## Tracks (every frame at 30 fps, 2,353 rows each incl. header)

- Pose, 33 landmarks: v141_pose.csv — 1,783/2,353
- Face mesh, 478 landmarks: v141_face_mesh.csv — 1,186/2,353
- Face blendshapes, 52 categories: v141_face_blendshapes.csv — 1,186/2,353
- Eyes/lips derived table: v141_eyes_lips.csv — 1,186/2,353
- Hands, 2x21: v141_hands.csv — 1,598/2,353 (hands lead this video:
  the baking close-ups are hand shots)
- Silhouette + body parameters: v141_body_params.csv — 1,783/2,353

Face story (detected frames only): 30 blink events (both eyes < 0.2
threshold). Gaze is a 2D iris estimate, not eye-tracker data. Face
frames come from the full-body kitchen segments; the bowl close-ups have
no face in frame, and no face values are filled in for them.

## Body parameters (upright filter: hip y at least 0.1 below shoulder y)

1,388/2,353 frames pass — the full-body segments only. Medians are
reported because ranges are wide: close-up shots produce collapsed or
mis-assigned landmarks that pass the visibility test but are not body
widths, and the subject moves between close and wide framing:
- Shoulder width (pose, normalised): median 0.4083, range 0.0002–0.9296
- Hip width (pose, normalised): median 0.2474, range 0.0004–0.5065
- Hip centre: cx range −0.2485–1.0866, cy range 0.3341–1.3847 — the
  out-of-0–1 values are close-up/mis-assigned frames; they are kept in
  the CSV, not cleaned away, and medians (not extremes) are the usable
  summary. Do not use the extremes as measurements.
- Silhouette row widths (frame 1080 px wide; row widths at landmark
  rows, NOT anatomical widths perpendicular to the body): shoulder
  median 591 px, hip 748 px, waist 745 px, chest 751 px.
- Circumferences: pixel-only ESTIMATES FROM 2D SILHOUETTE (pi x row
  width), NOT tape measurements, NOT centimetres (no calibration object
  visible): shoulder ≈ 1,857 px, hip ≈ 2,350 px, waist ≈ 2,341 px,
  chest ≈ 2,359 px medians. These mix full-body and close-up frames
  and are the weakest estimates in this batch — use the medians only
  as rough spans, never as body measurements.
- Thigh width L/R, calf width: NOT MEASURABLE for the full clip — left
  knee >= 0.5 visible on 722/2,353 frames, right knee on 392/2,353;
  thigh-gap rows exist on only 199 frames and are not a full-clip
  measure.
- Buttocks region: visible in side profile in the kitchen segments,
  clothed (polka-dot outfit). Lobe separation / crack line: NOT VISIBLE
  as a separation line at this angle; no 3D depth claimed or inferred.
- Jiggle: PROXIES only (detrended motion, not tissue displacement).
  No separate jiggle amplitude is reported: the motion is cooking
  (pouring, reaching, oven work) — gross motion dominates any tissue
  signal, and the mixed shots make width SDs uninterpretable as jiggle.

## Blender / gameplay lessons (only what is visible)

- A cooking-activity clip: useful hand-motion reference (pouring,
  reaching, gripping) and kitchen movement, not a walk or a dance.
- No poke/press/contact appears, so it teaches no dent or press timing
  and must not be used for belly-poke parameters.

## What is NOT claimed

No retarget (tracking CSVs are not playable clips); no centimetre
measurements; no true circumferences; no 3D buttock/thigh geometry; no
tissue displacement; no ARKit/Rokoko/face-suit capture. MediaPipe-derived
2D estimates only.
