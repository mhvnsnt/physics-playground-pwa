# Deeper mocap — method, labels, and what is NOT claimed

Source videos: the 82 Facebook videos already tracked in the body study
(videos 1–130 only, 82 tracked). No video was re-downloaded for this job.
Existing body pose CSVs were left untouched; this job adds face/eye/lip/hand
tracks and silhouette body parameters from the mp4 files already on disk.

## Tools (industry-standard, free, on-device)

- MediaPipe Tasks API (Google): FaceLandmarker (478 landmarks incl. iris),
  HandLandmarker (21 landmarks x 2 hands), PoseLandmarker (33 landmarks),
  ImageSegmenter with the official selfie-segmentation model
  (`selfie_segmenter.tflite`, SHA-256 verified against the published value).
- OpenCV + ffmpeg for frame reading; Blender was NOT used here (no retarget).
- Sampling: every 3rd frame of the source video (10 fps at 30 fps source),
  frames downscaled to max 640 px wide for the trackers. Sampled fps is
  recorded per video in its `_summary.json`.

## Face / eye / lip — what the columns are

Face CSV values are DERIVED from 2D MediaPipe landmarks, labelled
MediaPipe-derived estimates. They are NOT true ARKit blendshapes, NOT
Rokoko/face-suit capture, and NOT measured 3D depth.
- blink_L/R: 1 minus eye-aspect-ratio normalised (1 = closed approx).
- gaze_x/y: iris centre position inside the eye corners, -1..1.
- brow_raise: brow-to-eye distance / face height.
- jaw_open / mouth_open_norm: upper-to-lower-lip distance / face height.
- mouth_width_norm: mouth-corner distance / face width.
- smile: mouth-corner raise vs mouth centre (image coordinates).
- lip_pucker / lip_stretch: from mouth width vs a 0.45 reference fraction.
- head_yaw_approx / head_pitch_approx: nose offset from face centre — APPROX.
- face_detected = 0 means the face tracker found no face that frame
  (face turned away, phone-obscured, glare, or out of frame). It does NOT
  mean the person has no face. Videos where the face is rarely visible
  (e.g. back/side views, mirror selfies with the phone over the face)
  legitimately score low face rates; those frames are NOT filled in.

## Body parameters — what the columns are

Widths are in NORMALISED frame units (fraction of frame width) from the
silhouette mask, plus a pi*width circumference proxy. They are NOT
centimetres and NOT tape-measure circumferences — no calibration object
is visible in any of these videos, so no cm conversion is claimed.
- shoulder_w_norm / hip_w_landmark_norm: pose-landmark distances.
- chest_w_norm: silhouette span at 30% shoulder→hip; waist_w_norm at 55%;
  hip_w_norm / butt_w_norm: silhouette span at hip-landmark height.
- thigh_w_L/R, calf_w_L/R: silhouette run containing that leg's midpoint.
  When both legs fall in ONE silhouette run (legs together), thigh_merged=1
  and the recorded thigh width is the COMBINED run width, not a per-leg
  width — per-leg width is not separable from a 2D silhouette then.
- thigh_gap_norm: gap between the two largest silhouette runs at
  thigh-mid height; 0 when the legs form one run (legs touching).
- butt_lobes_visible / butt_gap_norm: 1 only when the hip-row silhouette
  actually shows two runs separated by a background gap; otherwise 0 and
  butt_gap_norm empty = NOT VISIBLE. This is a silhouette-row observation
  only — it is NOT a confirmed anatomical buttcheek separation and NOT a
  3D crack-depth measurement, which a 2D video cannot show.
- circ_est_pi_width_*: pi x silhouette width, assuming a circular
  cross-section. That assumption is false for a real body, so these are
  upper-bound PROXIES only, labelled ESTIMATE, never tape measures.

## Jiggle — proxies only

Per region (buttocks = butt-row width, thighs, chest, belly/waist,
hip-centre y): signal minus a 15-sample moving average, then RMS amplitude
and dominant FFT frequency in 0.5–10 Hz. These are JIGGLE PROXIES from
video motion after removing gross body motion. They are NOT measured
tissue displacement and NOT a physics-sim result.

## Hands

Hand CSV: up to 2 hands, wrist + 5 fingertips per hand. hands_detected=0
means no hand was tracked that frame (hands out of frame or occluded),
not that the person has no hands. Group video 4 is still single-pose
tracking (nearest/front dancer only) — group members are NOT separately
tracked here either.

## Files per video

`vNNN_<stem>_face.csv`, `_eye.csv`, `_lip.csv`, `_hands.csv`,
`_bodyparams.csv`, `_summary.json`. The master index is
`face-mocap-index.md` in this folder.
