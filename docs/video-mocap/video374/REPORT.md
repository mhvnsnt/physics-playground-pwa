# Video 374 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/reel/1092520250427696?mibextid=9drbnH&s=yWDuG2&fs=e
- Canonical reel: https://www.facebook.com/reel/1092520250427696/

## Download (pinned route)
- File: `v374.mp4` — 1875102 B, h264, 576x1024, 30.0 fps, 7.895 s, SHA-256 `03c8ecaf677c0ebe35f5067bfadf18360d37f81cc3c2b4861769b49e7e70652f`.
- Tracking source: `v374.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 233 rows read, 237 nominal)
- Pose, 33 landmarks: **226/233**
- Face mesh, 478 landmarks: **5/233**
- Face blendshapes, 52 categories: **5/233** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **5/233**
- Hands, 2x21: **2/233** (2 one-hand, 0 two-hand frames)
- Silhouette + body parameters: **233 rows**, selfie mask detected 233 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.0002 @ frame 0, median 0.0001
- mouthFunnel: max 0.0025 @ frame 4, median 0.0005
- jawOpen: max 0.1892 @ frame 4, median 0.0846
- browInnerUp: max 0.007 @ frame 2, median 0.0022
- browDownLeft: max 0.3984 @ frame 0, median 0.1931
- browDownRight: max 0.3742 @ frame 0, median 0.1654
- eyeBlinkLeft: max 0.3034 @ frame 4, median 0.1265
- eyeBlinkRight: max 0.1754 @ frame 4, median 0.0678
- eyeLookUpLeft: max 0.0247 @ frame 3, median 0.0189
- eyeLookUpRight: max 0.0223 @ frame 3, median 0.0172
- mouthSmileLeft: max 0.097 @ frame 3, median 0.0237
- mouthSmileRight: max 0.1534 @ frame 3, median 0.0235
- mouthFrownLeft: max 0.001 @ frame 3, median 0.0006
- mouthFrownRight: max 0.0013 @ frame 1, median 0.0007
- cheekPuff: max 0.0003 @ frame 3, median 0.0002
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=226, median 0.4549, IQR 0.1093 (24.03% of median), std 0.1525
- shoulder_width_mask_norm: n=226, median 0.4444, IQR 0.1007 (22.66% of median), std 0.0967
- waist_width_mask_norm: n=226, median 0.3524, IQR 0.0729 (20.69% of median), std 0.1002
- chest_width_mask_norm: n=226, median 0.3264, IQR 0.0972 (29.78% of median), std 0.0989

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, axe throwing venue, striped top, beige pants, back-to-camera throw at target, then walk to target.
- Segments: 0-232: one continuous take, no scene cuts. Face 5/233: front segment at start only. Hands 2/233: axe grip is NOT tracked as hand landmarks in most frames — do not quote hand numbers as grip data.

## Content (contact-sheet review)
- FEMALE single-subject, axe throwing venue, striped top, beige pants, back-to-camera throw at target, then walk to target.
- Segments: 0-232: one continuous take, no scene cuts. Face 5/233: front segment at start only. Hands 2/233: axe grip is NOT tracked as hand landmarks in most frames — do not quote hand numbers as grip data.
