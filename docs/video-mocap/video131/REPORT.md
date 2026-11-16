# Video 131 — full mocap + study (deeper than v01)

Share link (new, not in earlier counts): https://www.facebook.com/share/r/1FHqwP7rjk/
Canonical reel: https://www.facebook.com/reel/2062705517715882
Owner (from yt-dlp metadata, not invented): Barli Banks
Caption (from metadata): "PMS Can't Stop The Lip Combo ✨ #LipGloss #LipCombo #BeautyReels"
Status: **downloaded_tracked** — tracking only. NO retarget to any character in this job.
No file was pushed to any repo; nothing was shared elsewhere.

## Download / files (verified)

- Original: `v131.mp4` — 2,422,682 bytes, AV1, 1080×1920, 30 fps, duration 12.214 s (ffprobe)
- H.264 working copy (AV1 transcoded via ffmpeg, because OpenCV cannot decode AV1): `v131-h264.mp4` — duration 12.238 s, ffprobe > 0
- Sample rate: **every frame, 30 fps, 366 frames** (not the ~15 fps v01 sample rate)
- Visual content (frame check, frames 0 / 90 / 240 / 330): a woman in a light-blue satin bonnet and pale top, pink curtain background.
  Wide shots show face + upper torso/chest. An extreme lip close-up (around frame 240) shows nose/lips only.
  **Hips, waist, thighs, calves, buttocks are never in frame.** That decides most of the expanded body-parameter scope below.

## Tracks — what exists

| Track | Result |
|---|---|
| Body pose, MediaPipe PoseLandmarker, 33 landmarks/frame | 277/366 frames with a pose result, BUT only the upper-body points are trustworthy (see reliability filter). Nose visibility ≥0.5 on all 277; shoulders ≥0.5 on 226; hips ≥0.5 on 29 — and those 29 fail the anatomical filter (see below), so **0 reliable hip frames**. Knees ≥0.5 on 0 frames; wrists ≥0.5 on 0 frames. File: `v131_pose.csv` (366 rows) |
| Face mesh, MediaPipe FaceLandmarker, 478 landmarks/frame (incl. iris 468–477) | 216/366 frames. File: `v131_face_mesh.csv` |
| Face blendshapes, 52 ARKit-style categories (MediaPipe-derived estimates) | 216/366 frames. File: `v131_face_blendshapes.csv` |
| Eyes / lips derived table | 216/366 frames. File: `v131_eyes_lips.csv` |
| Hands, MediaPipe HandLandmarker, 2×21 landmarks | 32/366 frames, all labelled Right hand — the hand applying lip product, frames ~297–343. No hand in any other frame. File: `v131_hands.csv` |
| Person silhouette, MediaPipe Selfie Segmenter (confidence > 0.5) | 362/366 frames with a mask. Used only for the shoulder-row width; lower-body rows are invalid (see below). |

## Reliability filter — read this before using the body CSVs

The raw `v131_pose.csv` / `v131_body_params.csv` keep every pose result for audit, including extrapolated ones.
Do NOT use a row as a body measurement unless it passes BOTH: landmark visibility ≥ 0.5 AND anatomical plausibility
(hip y at least 0.1 below shoulder y; all coordinates inside 0–1). Under that filter:

- Shoulder width (pose, normalised): 226 frames pass visibility, wide-shot segment frames 0–138 is the clean set.
  Shoulder-row silhouette width (mask, 1080 px wide frame): 224 frames, median 826 px, range 162–1079 px —
  the extremes are close-up frames where the "shoulder row" is really head/upper-chest, so use the wide-shot segment only.
- Hip width, waist width, thigh width L/R, calf width: **NOT MEASURABLE**. Pose hip/knee points are either
  below the frame (y > 1, visibility ~0.001–0.26 in wide shots) or, in the 324–353 close-up stretch, mislabelled
  torso points sitting at/above shoulder height (e.g. frame 330: "hip" y 0.42–0.45 vs shoulder y 0.46–0.55).
  The 24–25 hip/waist/chest mask rows in the raw CSV come from those mislabelled rows and are **discarded** here —
  they are torso widths, not hip/waist/chest widths. No centimetre value is given anywhere: **no calibration object
  is visible in the video**, so no pixel width is converted to cm.
- Thigh gap: **NOT VISIBLE on all 366 frames** (legs never in frame). Raw CSV has 0 thigh-gap rows, correctly.
- Buttocks region: hip-centre motion is **NOT MEASURABLE** (no reliable hips, see above).
  Buttock lobes / ass-crack separation: **NOT VISIBLE on all 366 frames** — front-facing video, lower body out of frame.
  No 3D crack depth is claimed, and no separation line is invented. Rear-view footage would be needed for that measurement.
- Circumference: **only one silhouette-width estimate is offered, and it is not a tape measurement.**
  Method: circumference_est_px = π × silhouette width at the pose shoulder row (assumes a circular cross-section,
  depth = width — an assumption, not a measurement). Median shoulder-row width 826 px → ≈ 2,595 px circumference-equivalent
  in pixels, wide-shot segment only. No hip/waist/thigh/chest circumference is estimated, because those widths are not measurable here.
  Label in any downstream use: **ESTIMATE FROM 2D SILHOUETTE, pixels only, NOT a tape-measure circumference, NOT centimetres.**

## Face / eyes / lips — the strong part of this video (MediaPipe-derived estimates, NOT true ARKit / face-suit capture)

All values below are 2D-video estimates. They are not measured tissue displacement and carry no true 3D depth.

- Blink: eyeBlinkLeft mean 0.27, max 0.94; eyeBlinkRight mean 0.26, max 0.97 (216 face frames).
  Strong-blink frames (score > 0.7): 209–213 and 317–318 — two real blink events, rest is partial lid / gaze-down.
- Eye openness (lid distance / eye width): left mean 0.19, range 0.04–0.43; right mean 0.17, range 0.06–0.40.
  Eyes are mostly downcast / half-closed through the lip-application sections.
- Gaze (iris centre minus eye centre, in eye-widths): left dx mean −0.07 (range −0.31…0.25), dy mean −0.02 (range −0.41…0.03).
  Gaze is mainly centre-to-down/left; no sustained up-gaze. This is a 2D iris-offset estimate, not an eye-tracker reading.
- Brow: browInnerUp mean 0.80 (high — brow raised through most face frames, partly bonnet/forehead framing; treat as
  a MediaPipe score, not a muscle measurement).
- Lips — the point of the clip: mouthPucker mean 0.55, max 0.89 at frame 201. Mouth width mean 0.19 normalised
  (range 0.12–0.49 — the 0.49 extreme is the lip close-up), mouth open ratio mean 0.07 (range 0.004–0.29).
  jawOpen blendshape mean 0.008, max 0.42 — jaw mostly closed, brief opens. Smile scores are near zero
  (left mean 0.011, right mean 0.010); cheekPuff is 0.000 throughout. So the lip story is pucker + gloss application,
  not smiling or puffing.
- Motion notes (visual + numbers): opens on a medium upper-body shot, looks side/down, applies lip product with the
  right hand (frames ~297–343), cuts to an extreme lip close-up (around frame 240, face mesh drops out there because
  only nose/lips fill the frame), returns to medium shots with puckered lips to camera. No dance, no hip motion,
  no full-body movement to study — hip-centre oscillation notes from v01-style dance videos do not apply here.

## Jiggle — proxies only, NOT tissue displacement, NOT a physics result

Method: per series, subtract a 15-frame rolling median (gross motion removal), then residual SD + dominant FFT
frequency in the 2–12 Hz band, on contiguous runs ≥ 30 frames, 30 fps sampling.

| Region | Result |
|---|---|
| Buttocks | NOT MEASURABLE — never in frame, no reliable hip landmarks |
| Thighs | NOT MEASURABLE — never in frame, 0 reliable knee frames |
| Belly | NOT MEASURABLE — belly never in frame as a measurable region |
| Chest / upper torso | WEAK PROXY ONLY — shoulder-width (pose) oscillation: frames 0–138 residual SD 0.041 normalised, dominant ~2.2 Hz; frames 285–347 residual SD 0.089, dominant ~2.9 Hz. This is dominated by subject/camera movement and close-up tracker noise, NOT a chest tissue jiggle measurement. Do not use it as a jiggle amplitude. |
| Lips (not a body jiggle region) | Mouth-width detrended residual SD 0.010 normalised, dominant ~2.4–2.8 Hz on runs 0–128 and 298–360 — that is lip movement during application/pucker, reported for completeness, not as tissue jiggle. |

## What is NOT claimed

- No retarget to Adri / Jessy / Kiriko / Lae'zel or any character. Pose/face CSVs are tracking data, NOT playable clips.
- No centimetre body measurements, no true circumferences, no 3D buttock/thigh geometry, no tissue displacement in mm.
- No ARKit, Rokoko, or face-suit capture — face/eye/lip values are MediaPipe estimates from 2D video.
- No body-pose claim for frames where the pose model extrapolated a body outside the frame (raw rows retained for audit,
  filtered out above). Pose detection "277/366" is a raw count, not a reliability count.
- Face mesh is missing on 150 frames (extreme close-up, occlusion, looking away) — those frames have no face/eye/lip values.
- Hands are present on only 32 frames; there is no two-hand or full hand-performance track.

## Files (all in ~/workspace/video-mocap/video131/)

- `v131.mp4` (original, AV1, 2,422,682 B), `v131-h264.mp4` (H.264 working copy)
- `v131_pose.csv` — 366 rows, 33 pose landmarks + hip/shoulder centres, torso lean, hip/shoulder width (raw, see filter)
- `v131_face_mesh.csv` — 366 rows, 478 face landmarks (raw)
- `v131_face_blendshapes.csv` — 366 rows, 52 blendshape scores
- `v131_eyes_lips.csv` — 366 rows, eye openness, gaze dx/dy, brow distance, jaw/mouth metrics + key blendshapes
- `v131_hands.csv` — 366 rows, 2 hands × 21 landmarks (32 frames with a hand)
- `v131_body_params.csv` — 366 rows, mask widths + buttock/thigh-gap fields (NOT VISIBLE / blank where not measurable)
- `track131.py`, `info.json` (yt-dlp metadata), `frame_0.jpg`, `frame_90.jpg`, `frame_180.jpg`, `frame_240.jpg`, `frame_330.jpg`
- This report: `REPORT.md`; machine-readable summary: `video131_motion_notes.json`
