# Video 364 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1DSMNRjxjt/
- Canonical reel: https://www.facebook.com/reel/1410348454540184/

## Download (pinned route)
- File: `v364.mp4` — 2071032 B, h264, 720x1280, 30.0 fps, 15.624 s, SHA-256 `b4d008f062e70337fd47231ebbd3fd615b610600ebf0ae58c68b80e97d0a5935`.
- Tracking source: `v364.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 468 rows read, 469 nominal)
- Pose, 33 landmarks: **468/468**
- Face mesh, 478 landmarks: **294/468**
- Face blendshapes, 52 categories: **294/468** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **294/468**
- Hands, 2x21: **121/468** (121 one-hand, 0 two-hand frames)
- Silhouette + body parameters: **468 rows**, selfie mask detected 468 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.9179 @ frame 255, median 0.0136
- mouthFunnel: max 0.9098 @ frame 156, median 0.0211
- jawOpen: max 0.7876 @ frame 42, median 0.2125
- browInnerUp: max 0.9218 @ frame 103, median 0.6954
- browDownLeft: max 0.7065 @ frame 169, median 0.0006
- browDownRight: max 0.0049 @ frame 154, median 0.0
- eyeBlinkLeft: max 0.7336 @ frame 230, median 0.4591
- eyeBlinkRight: max 0.7723 @ frame 283, median 0.3208
- eyeLookUpLeft: max 0.2852 @ frame 153, median 0.0103
- eyeLookUpRight: max 0.2796 @ frame 153, median 0.0118
- mouthSmileLeft: max 0.8576 @ frame 59, median 0.0374
- mouthSmileRight: max 0.9339 @ frame 56, median 0.0479
- mouthFrownLeft: max 0.4393 @ frame 101, median 0.0021
- mouthFrownRight: max 0.4638 @ frame 101, median 0.0034
- cheekPuff: max 0.0018 @ frame 38, median 0.0002
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- shoulder_width_mask_norm: n=468, median 0.9986, IQR 0.0 (0.0% of median), std 0.0099

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, head-and-shoulders indoors, eating a hot dog / pizza dog (on-screen text: 'Whatcha know about a pizza dog?'). Oral: wide jaw open, bite, chew; hand holds food.
- Segments: 0-467: one continuous take, no scene cuts. Face 294/468: face layer drops when head turns / food occludes; jaw/funnel/pucker peaks are from detected frames only.

## Content (contact-sheet review)
- FEMALE single-subject, head-and-shoulders indoors, eating a hot dog / pizza dog (on-screen text: 'Whatcha know about a pizza dog?'). Oral: wide jaw open, bite, chew; hand holds food.
- Segments: 0-467: one continuous take, no scene cuts. Face 294/468: face layer drops when head turns / food occludes; jaw/funnel/pucker peaks are from detected frames only.
