# Video 372 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/reel/4906840122883481?mibextid=9drbnH&s=yWDuG2&fs=e
- Canonical reel: https://www.facebook.com/reel/4906840122883481/

## Download (pinned route)
- File: `v372.mp4` — 5572133 B, h264, 720x1280, 30.0 fps, 15.045 s, SHA-256 `5f437ef5221181f262af6260378d717e6ff3c6680ef8a24241374499fa0abe15`.
- Tracking source: `v372.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 451 rows read, 451 nominal)
- Pose, 33 landmarks: **451/451**
- Face mesh, 478 landmarks: **448/451**
- Face blendshapes, 52 categories: **448/451** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **448/451**
- Hands, 2x21: **408/451** (182 one-hand, 226 two-hand frames)
- Silhouette + body parameters: **451 rows**, selfie mask detected 451 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.3651 @ frame 436, median 0.0713
- mouthFunnel: max 0.0789 @ frame 0, median 0.005
- jawOpen: max 0.386 @ frame 264, median 0.0034
- browInnerUp: max 0.7484 @ frame 95, median 0.3898
- browDownLeft: max 0.0089 @ frame 18, median 0.0006
- browDownRight: max 0.0133 @ frame 353, median 0.0008
- eyeBlinkLeft: max 0.7425 @ frame 43, median 0.1329
- eyeBlinkRight: max 0.7141 @ frame 32, median 0.1323
- eyeLookUpLeft: max 0.259 @ frame 0, median 0.0137
- eyeLookUpRight: max 0.5721 @ frame 0, median 0.0071
- mouthSmileLeft: max 0.6311 @ frame 445, median 0.047
- mouthSmileRight: max 0.7604 @ frame 445, median 0.1157
- mouthFrownLeft: max 0.153 @ frame 271, median 0.0054
- mouthFrownRight: max 0.1795 @ frame 271, median 0.004
- cheekPuff: max 0.0003 @ frame 263, median 0.0
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=451, median 0.5292, IQR 0.0805 (15.21% of median), std 0.0627
- shoulder_width_mask_norm: n=451, median 0.4639, IQR 0.15 (32.33% of median), std 0.1739
- waist_width_mask_norm: n=451, median 0.3806, IQR 0.1083 (28.46% of median), std 0.1293
- chest_width_mask_norm: n=451, median 0.3903, IQR 0.3236 (82.91% of median), std 0.1594

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, full-body dance indoors, white t-shirt, black waist trainer / shorts, arms up, hip movement, hand to hair.
- Segments: 0-450: one continuous take, no scene cuts. All-round dance clip: pose 451/451, face 448/451, hands 408/451.

## Content (contact-sheet review)
- FEMALE single-subject, full-body dance indoors, white t-shirt, black waist trainer / shorts, arms up, hip movement, hand to hair.
- Segments: 0-450: one continuous take, no scene cuts. All-round dance clip: pose 451/451, face 448/451, hands 408/451.
