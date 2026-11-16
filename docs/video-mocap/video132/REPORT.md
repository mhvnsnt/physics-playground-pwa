# Video 132 — full mocap + study (same treatment as video 131)

Share link (new, not in earlier counts): https://www.facebook.com/share/r/17q6ivRhgx/
Canonical reel: https://www.facebook.com/reel/1115542341072794
Owner (from yt-dlp metadata, not invented): Charity Jacob Fitness
Caption (from metadata): "Full body mobility and flexibility stretch"
Status: **downloaded_tracked** — tracking only. NO retarget to any character in this job.
No file was pushed to any repo; nothing was shared elsewhere.

## Download / files (verified)

- Original: `v132.mp4` — 5,111,051 bytes, AV1, 1440×2560, 30 fps, duration 17.067 s (ffprobe)
- H.264 working copy (AV1 transcoded via ffmpeg, because OpenCV cannot decode AV1): `v132-h264.mp4` — 17.067 s
- Sample rate: **every frame, 30 fps, 512 frames**
- Visual content (frame checks 0 / 100 / 200 / 300 / 400 / 500): a woman in a gym, on a mat
  beside exercise bikes, doing a full-body mobility/flexibility stretch. She wears a black top,
  purple shorts and black leg sleeves. Frames 0–~250: kneeling child's-pose-style stretch,
  arms extended forward, back of head to camera. Frames ~250–511: supine hip/leg stretches,
  legs raised and pulled toward the body, legs apart at times. The camera never shows her face
  frontally — the back of her head is to camera throughout. This is a clothed fitness stretch;
  no skin separation line is visible anywhere.

## Tracks — what exists

| Track | Result |
|---|---|
| Body pose, MediaPipe PoseLandmarker, 33 landmarks/frame | 512/512 frames with a pose result. File: `v132_pose.csv` (512 rows) |
| Face mesh, MediaPipe FaceLandmarker, 478 landmarks/frame (incl. iris 468–477) | **0/512 frames.** No face is visible frontally at any point (back of head throughout), so there is no face track to report. Files exist with `detected=0` rows only: `v132_face_mesh.csv` |
| Face blendshapes, 52 categories | **0/512 frames** (same reason). `v132_face_blendshapes.csv` |
| Eyes / lips derived table | **0/512 frames** — no eye openness, gaze, blink, brow, jaw or mouth values exist for this video. `v132_eyes_lips.csv` contains `detected=0` rows only. Do not fill these in from any other video. |
| Hands, MediaPipe HandLandmarker, 2×21 landmarks | 407/512 frames, both Left and Right hands (hands gripping legs/feet during the supine stretches, hands on the mat during the kneeling stretch). File: `v132_hands.csv` |
| Person silhouette, MediaPipe Selfie Segmenter (confidence > 0.5) | 512/512 frames with a mask. |

## Reliability filter — read this before using the body CSVs

The v131 filter (hip y at least 0.1 below shoulder y) is **invalid for this video and was NOT used**:
this subject is horizontal (kneeling/supine), so hip y sits *above* shoulder y in image coordinates
(median hip_y − shoulder_y = −0.184, range −0.208…−0.027, 0 frames pass the v131 dy test).
Applying it would discard the whole video on a geometry technicality.

Adapted filter used here (stated plainly so it can be checked): landmark visibility ≥ 0.5 for both
shoulders and both hips, all four coordinates inside 0–1, shoulder–hip centre distance ≥ 0.15
normalised (median 0.271, range 0.201–0.316), pose shoulder width ≥ 0.08 and pose hip width ≥ 0.05
(to drop collapsed pose frames such as frame 200, where shoulder width collapses to 0.023).

- **503/512 frames pass** the adapted filter. Excluded: 116–118, 126, 197, 199–200, 247, 255
  (9 frames, collapsed/mislabelled pose).
- Visibility: shoulders and hips ≥ 0.5 on 512/512 frames (median 1.000); right knee ≥ 0.5 on 511/512,
  left knee ≥ 0.5 on 0/512 (median 0.292) — the left knee is the weak landmark in this video.
- Mask row widths below are **silhouette row widths at the pose landmark rows**, not anatomical
  widths measured perpendicular to the body: because the body lies diagonally across the frame,
  an image row cuts the torso at an angle. The pose landmark distances (shoulder_width, hip_width)
  are the better width measures here; both are reported, labelled, and neither is converted to cm
  (no calibration object is visible in the video).

## Body parameters (adapted-filter frames, n = 503, unless stated)

- Shoulder width (pose, normalised): median 0.2216, range 0.1055–0.2632
- Hip width (pose, normalised): median 0.1395, range 0.0520–0.1747
- Shoulder-row silhouette width: median 790 px, range 659–1114 px (frame 1440 px wide)
- Hip-row silhouette width: median 673 px, range 172–1188 px
- Waist-row silhouette width: median 761 px, range 200–1339 px
- Chest-row silhouette width: median 815 px, range 199–1248 px
- Hip centre motion: hip_cx median 0.373 (range 0.264–0.411), hip_cy median 0.636 (range 0.551–0.651) —
  the hip centre moves as the subject transitions between stretch positions; it is gross motion,
  not a jiggle measurement.
- Thigh width L/R and calf width: **NOT MEASURABLE per frame by the tracker.** The tracker
  computes thigh/calf rows only when both knees are ≥ 0.5 visible; left-knee visibility fails that
  test on all frames, so the CSV has 0 thigh/calf rows. No per-leg thigh or calf width is claimed.
- Thigh gap: **NOT MEASURABLE per frame from the silhouette rows** (same left-knee reason; 0
  thigh-gap rows in the CSV). Related observable only, NOT a thigh gap: L–R knee separation
  (distance between knee landmarks) median 0.2571 normalised, range 0.0970–0.4219 — it is wide
  when the legs are raised apart (supine stretches) and narrow when kneeling. Do not relabel it
  as a thigh gap.
- Buttocks region: **visible, clothed, in rear/side view** (purple shorts, frames ~250–511 supine
  segments and kneeling segments show the region from behind/side). Buttock lobes / ass-crack
  separation: **NOT VISIBLE as a separation line in the silhouette** — the subject is clothed,
  and no gap line between lobes is discernible in the silhouette at this angle/resolution.
  **No 3D crack depth is claimed, and none is inferred.** Note: the tracker script copied from
  v131 hardcodes these fields to "NOT VISIBLE" for a front-facing video; that default was wrong
  for this rear/side-view video, so the three buttock columns in `v132_body_params.csv` were
  corrected after tracking to the statement in this paragraph (documented here, not hidden).
- Circumference: **silhouette-width estimates only, pixels only, ESTIMATE FROM 2D SILHOUETTE.**
  Method: π × silhouette row width (circular cross-section assumption, depth = width — an
  assumption, not a measurement). Medians on adapted-filter frames: shoulder ≈ 2,482 px,
  hip ≈ 2,114 px, waist ≈ 2,391 px, chest ≈ 2,560 px circumference-equivalent in pixels.
  **NOT tape measurements, NOT centimetres.** No thigh/calf circumference is estimated
  (widths not measurable, see above).

## Jiggle — proxies only, NOT tissue displacement, NOT a physics result

Method: per series, subtract a 15-frame rolling median (gross motion removal), then residual SD +
dominant FFT frequency in the 2–12 Hz band, on contiguous adapted-filter runs ≥ 30 frames
(runs: 0–115, 127–196, 201–246, 256–511). Pose-based series are the cleaner proxies; silhouette
row-width series swing with stretch transitions and are motion-dominated — read them as such.

| Series | Residual SD (per run) | Dominant freq |
|---|---|---|
| Pose hip width (normalised) | 0.0084 / 0.0104 / 0.0095 / 0.0075 | ~3.4 / 2.1 / 3.3 / 3.8 Hz |
| Pose shoulder width (normalised) | 0.0070 / 0.0215 / 0.0204 / 0.0094 | ~2.1 / 2.6 / 3.3 / 2.5 Hz |
| Hip centre y (normalised) | 0.0040 / 0.0021 / 0.0030 / 0.0017 | ~2.3 / 2.6 / 3.3 / 2.3 Hz |
| Hip centre x (normalised) | 0.0087 / 0.0044 / 0.0077 / 0.0038 | ~2.6 / 3.0 / 2.6 / 2.2 Hz |
| Silhouette hip-row width (px) | 36.8 / 108.8 / 166.3 / 97.6 | ~2.3 / 3.0 / 3.9 / 4.9 Hz — motion-dominated |
| Silhouette shoulder-row width (px) | 15.3 / 7.4 / 85.4 / 22.9 | ~2.1 / 2.1 / 4.6 / 4.0 Hz — motion-dominated |
| Silhouette waist-row width (px) | 60.1 / 17.2 / 148.7 / 27.3 | ~5.4 / 9.4 / 3.3 / 2.5 Hz — motion-dominated |
| Silhouette chest-row width (px) | 69.9 / 22.0 / 68.7 / 24.9 | ~2.1 / 2.1 / 4.6 / 8.1 Hz — motion-dominated |

Belly jiggle: **no separate belly proxy is reported** — the belly is not isolated as its own
measurable region in this horizontal, clothed stretch (waist-row width is the closest series and
is motion-dominated, see above). Buttocks/thigh jiggle as tissue displacement: **NOT MEASURED** —
the hip-width and hip-centre proxies above are the only oscillation numbers, and they are
labelled proxies, not tissue displacement.

## Face / eyes / lips — nothing to report, honestly

No face, eye, lip, blink, gaze, brow, or mouth values exist for this video: the subject's back
is to the camera and her face is never visible frontally, so MediaPipe FaceLandmarker detects
0 faces in 512 frames. Any face/eye/lip number attached to video 132 from another source would
be invented. The face CSVs are kept as `detected=0` rows for audit completeness.

## Motion notes (visual + numbers)

Opens kneeling on a mat in a gym, arms extended forward in a child's-pose-style stretch
(frames 0–~250, torso lean 43–84°, hip centre drifting as she settles). Transitions to supine
hip/leg stretches (frames ~250–511): legs raised, pulled toward the body, legs apart at times
(knee separation up to 0.42 normalised), hands gripping legs/feet (407 hand frames, both hands).
Hip width (pose) stays in a narrow band (median 0.14 normalised) while hip centre x/y move with
the position changes — the motion story is slow stretch transitions, not oscillation, which is
why the jiggle proxies above are small on pose series and large only on silhouette row widths
that swing with the transitions.

## What is NOT claimed

- No retarget to any character. Pose/hand CSVs are tracking data, NOT playable clips.
- No centimetre body measurements, no true circumferences, no 3D buttock/thigh geometry,
  no tissue displacement in mm, no 3D crack depth.
- No ARKit, Rokoko, or face-suit capture — and no face values at all for this video (see above).
- No per-frame thigh/calf width, no per-frame thigh gap (see above); knee separation is a
  different, labelled observable.
- The 9 excluded frames (116–118, 126, 197, 199–200, 247, 255) are collapsed/mislabelled pose
  rows retained in the raw CSVs for audit and excluded from every filtered number above.

## Files (all in ~/workspace/video-mocap/video132/)

- `v132.mp4` (original, AV1, 5,111,051 B), `v132-h264.mp4` (H.264 working copy)
- `v132_pose.csv` — 512 rows, 33 pose landmarks + hip/shoulder centres, torso lean, hip/shoulder width (raw)
- `v132_face_mesh.csv` — 512 rows, all `detected=0` (no face visible)
- `v132_face_blendshapes.csv` — 512 rows, all `detected=0`
- `v132_eyes_lips.csv` — 512 rows, all `detected=0`
- `v132_hands.csv` — 512 rows, 2 hands × 21 landmarks (407 frames with a hand)
- `v132_body_params.csv` — 512 rows, mask widths + corrected buttock fields (see above)
- `track132.py`, `v132.info.json` (yt-dlp metadata), `frame_0.jpg`, `frame_100.jpg`,
  `frame_200.jpg`, `frame_300.jpg`, `frame_400.jpg`, `frame_500.jpg`
- This report: `REPORT.md`; machine-readable summary: `video132_motion_notes.json`
