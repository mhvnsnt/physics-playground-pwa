# Video 362 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/14sn4whtRVP/
- Canonical: https://www.facebook.com/reel/1633995028468906/
- Reel/user-video ID: 1633995028468906

## Recovery (FDown browser route, after pinned yt-dlp route failed)
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below, never the label). 1080P was Render-only, not counted.
- File: `v362.mp4` — 2481272 B, h264, 576x1024, 25.0 fps, 29.954 s, SHA-256 `bcb9d6d852d4ec922fe1a2ba00cb750cfac3d202cab6724cae836d209538b75e`.
- Tracking source: `v362.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) + libEGL path — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 748 rows read, 749 nominal)
- Pose, 33 landmarks: **397/748**
- Face mesh, 478 landmarks: **8/748**
- Face blendshapes, 52 categories: **8/748** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **8/748**
- Hands, 2x21: **355/748** (244 one-hand, 111 two-hand frames)
- Silhouette + body parameters: **748 rows**, selfie mask detected 748 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: [1, 2]
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.1002 @ frame 1, median 0.0588
- mouthFunnel: max 0.0662 @ frame 1, median 0.0383
- jawOpen: max 0.0029 @ frame 2, median 0.0022
- browInnerUp: max 0.005 @ frame 1, median 0.0024
- browDownLeft: max 0.2613 @ frame 2, median 0.175
- browDownRight: max 0.5596 @ frame 0, median 0.3105
- eyeBlinkLeft: max 0.272 @ frame 2, median 0.1806
- eyeBlinkRight: max 0.3007 @ frame 2, median 0.1728
- eyeLookUpLeft: max 0.6408 @ frame 2, median 0.2171
- eyeLookUpRight: max 0.6771 @ frame 2, median 0.2093
- mouthSmileLeft: max 0.8476 @ frame 3, median 0.8383
- mouthSmileRight: max 0.8339 @ frame 7, median 0.8174
- mouthFrownLeft: max 0.0347 @ frame 0, median 0.0024
- mouthFrownRight: max 0.0359 @ frame 0, median 0.0029
- cheekPuff: max 0.0002 @ frame 2, median 0.0002
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=397, median 0.6111, IQR 0.2309 (37.78% of median), std 0.2008
- shoulder_width_mask_norm: n=397, median 0.4774, IQR 0.2518 (52.74% of median), std 0.2169
- waist_width_mask_norm: n=397, median 0.5521, IQR 0.1875 (33.96% of median), std 0.2047
- chest_width_mask_norm: n=397, median 0.5816, IQR 0.1441 (24.78% of median), std 0.1943

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.

## Content (contact-sheet review)
- FEMALE single-subject, indoor club/bar, bent-over back-to-camera posing then standing facing camera and walking. One continuous take under the gt(0.35) threshold; the detector flags at frames 1-2 are the opening frames, not a mid-clip cut, so no segment split is made.
- Segments: 0-747: one continuous take, no mid-clip cut (detector flags at frames 1-2 are opening frames only). Female single-subject, club/bar posing and walk. Face 8/748 (face away most of clip); pose gaps are close crops and back-view frames.
