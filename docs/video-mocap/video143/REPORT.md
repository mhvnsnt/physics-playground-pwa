# Video 143 — full deeper mocap + study

## Source
- Share link (verbatim, from the task): https://www.facebook.com/share/r/1A8Fy7XG3Y/
- Canonical reel: https://www.facebook.com/reel/4480599305526589
- Owner: cristongue22 (title field "60K views · 1.6K reactions | cristongue22 on Reels"; no separate caption returned — none invented).
- No re-download by this job — the files below were already on disk and verified.

## File (verified)
- Original: `v143.mp4` — 4,943,684 B, AV1, 1152×2048, 30 fps, 15.257 s.
- SHA-256 (original): `fc7dddc68e2b89f1647c8974b2b74ce50dad35aa055890c2e7a1c536bdd78d77`
- Tracking input: `v143-h264.mp4` — 10,365,727 B, H.264, 1152×2048, 30 fps, 457 frames (ffprobe duration 15.233 s; tracker read 457 frames).
- SHA-256 (H.264 copy): `cd424aeb52b747e89aa8c3b1bae540de1f2c3c82a50b084717e638f90ec2a3a5`
- Tracker: `track143.py` (copied from video142's tracker, v142→v143, input changed to v143-h264.mp4; model files copied into this folder: face_landmarker.task, hand_landmarker.task, selfie_segmenter.tflite; pose model at ~/workspace/video-mocap/pose_landmarker.task). Run with the proven combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python track143.py`.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` (first, quarter, half, three-quarter, last).

## Content (frame-checked)
One woman only, in extreme close-up, head and shoulders filling the frame, face straight to camera, upright and frontal, with her head tilting side to side. She wears a black-and-white patterned top, has long braided hair and a nose ring. The whole clip is a run of big, exaggerated face expressions: mouth opened very wide with her tongue out, eyes rolling and glancing side to side, and a puckered-lip pout at the end. A hand briefly appears at the side of her face/hair at the start and near her mouth in the middle. Clothed throughout, no other person. This is a face-expression clip, not a body clip.

## Tracks (every frame at 30 fps; counts below are detected frames out of 457)
- Pose, 33 landmarks: `v143_pose.csv` — **455/457 flagged detected — but read the warning below**
- Face mesh, 478 landmarks: `v143_face_mesh.csv` — **457/457**
- Face blendshapes, 52 categories: `v143_face_blendshapes.csv` — **457/457**
- Eyes/lips derived table: `v143_eyes_lips.csv` — **457/457**
- Hands, 2×21: `v143_hands.csv` — **6/457** frames with at least one hand (frames 248, 331, 332, 345, 346, 347)
- Silhouette + body parameters: `v143_body_params.csv` — **457/457** rows

## Pose warning — the body track is NOT usable here
The pose "detected" flag only means the tracker returned a pose. The body below the shoulders is cropped out of the frame, so the lower-body landmarks are guesses, not measurements:
- Shoulder visibility median 0.964 (left) / 0.978 (right), nose 0.996 — the head/shoulders are real.
- Hip visibility median 0.051 (left) / 0.054 (right) — **0/457 frames** reach 0.5. Knee visibility median 0.038 / 0.028, ankle 0.009 / 0.008 — also **0/457** at 0.5.
- The tracker's hip centre sits at a median y of 1.7414 — that is off the bottom of the frame (normalised y runs 0–1). Its hip width median of 0.8427 is an extrapolated artefact, not a body width. Do not use any pose hip, knee, ankle, or torso-length figure from this video.

## Reliability filter — read this before using the body CSVs
- Filter used: **upright filter first** (subject is upright and frontal, so the upright test is the right one to try): pose detected, both shoulders and both hips at visibility ≥ 0.5, and hip y at least 0.1 below shoulder y. **Pass: 0/457.**
- Horizontal-adapted filter also tried (visibility ≥ 0.5 for shoulders and hips, shoulder–hip centre distance ≥ 0.15, shoulder width ≥ 0.08, hip width ≥ 0.05, as in videos 132/135/142). **Pass: 0/457.**
- Both filters correctly pass nothing: the hips are never reliably visible, because they are not in the shot. This is a filter success (it rejected bad data), not a tracking failure. The face track, which is what this video actually shows, passes on all 457 frames.

## Body parameters (honesty rules)
- **No body-parameter medians are reported as measurements.** Hip, waist, chest, thigh, and calf widths are NOT MEASURABLE in this video — the rows for them in the body CSV are empty because the landmarks they depend on are not visible, and the pose widths that do exist are off-frame extrapolations (see above).
- The one silhouette figure present, shoulder-row mask width median 1151 px on a 1152 px-wide frame, is just the close-up filling the frame width. It is NOT a shoulder width and must not be quoted as one. No circumference-style figure is estimated from it.
- Thigh gap: NOT MEASURABLE (0 mask thigh-gap rows; legs not in frame).
- Buttocks: NOT VISIBLE (body below the shoulders is cropped out of frame); no lobe separation or crack line, no 3D depth claimed.
- Jiggle proxies: NOT reported for the body — with hips off-frame, any hip/shoulder detrend figure would be tracker noise, not tissue motion. Tissue displacement NOT MEASURED.
- All units are normalised or pixels only. No cm anywhere. No calibration object is visible.

## Face numbers (the usable result; 457/457 frames)
Blendshape medians (0–1 scale) with peaks:
- jawOpen median 0.3979, max 0.8706; 106 frames above 0.6 — the wide-open mouth is the dominant expression.
- mouthPucker median 0.1049, max 0.9842; 38 frames above 0.6 — the end-of-clip pout.
- mouthSmileLeft median 0.4971, mouthSmileRight 0.5038; mouthStretchRight median 0.2449, max 0.9516.
- browInnerUp median 0.9561, browOuterUpLeft 0.9597, browOuterUpRight 0.9645 — brows read as raised throughout the clip.
- eyeLookDownLeft median 0.7731, eyeLookDownRight 0.7776; eyeBlinkLeft median 0.3395, eyeBlinkRight 0.1114.
- Derived eyes/lips medians: eye opening left 0.1777, right 0.1655; mouth-open ratio median 0.3706, max 0.6375; jaw-open distance median 0.1583, max 0.2201 (normalised units).
- Face-motion proxies only (15-frame rolling-median detrend SD, normalised, expression change — NOT tissue jiggle): jaw-open SD 0.0086, mouth-open-ratio SD 0.0219.
- Tongue: clearly visible in the video (tongue out in most check frames), but MediaPipe's 52 blendshapes have NO tongue channel, so tongue motion is NOT in any CSV here. It would have to be authored separately, never claimed as tracked.
- Caveat: this is an extreme close-up with a tilting head, so blendshape baselines are stretched compared with a normal-distance face shot. Use the range and timing of jawOpen/mouthPucker/stretch, not any single frame's absolute score, as the reference.

## Blender / gameplay lessons (only what is visible)
- A strong reference for the exaggerated end of the face-expression range: wide jaw open held across many frames, lip pucker to near-maximum, lip stretch, brow raise, and eye side-glance/roll — useful for face-expression work and for the expression spectrum already requested in this project.
- NOT a body, walk, or pose reference: no body below the shoulders, no standing/walking, no hips, legs, or feet to retarget.
- No poke/press/contact appears — no belly/body poke, no press, no dent timing. Do not use this video for belly-poke parameters. (The hand near the mouth in the middle frames is the subject's own hand at her own face, not a poke to a body area.)
- Face layer is the only layer this video can supply; any body layer must come from another source.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Private only, nothing pushed.
