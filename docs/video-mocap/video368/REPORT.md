# Video 368 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1CVbFBADy3/
- Canonical reel: https://www.facebook.com/reel/1421948686271666/

## Download (pinned route)
- File: `v368.mp4` — 5857885 B, h264, 720x1280, 30.0 fps, 22.033 s, SHA-256 `947217d51df63858d71e920dbcfb38480da0a24983abfb3650c42284db666daa`.
- Tracking source: `v368.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 661 rows read, 661 nominal)
- Pose, 33 landmarks: **661/661**
- Face mesh, 478 landmarks: **102/661**
- Face blendshapes, 52 categories: **102/661** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **102/661**
- Hands, 2x21: **213/661** (163 one-hand, 50 two-hand frames)
- Silhouette + body parameters: **661 rows**, selfie mask detected 661 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.6712 @ frame 95, median 0.0284
- mouthFunnel: max 0.4373 @ frame 95, median 0.022
- jawOpen: max 0.4315 @ frame 96, median 0.0049
- browInnerUp: max 0.9601 @ frame 56, median 0.7704
- browDownLeft: max 0.6134 @ frame 0, median 0.0001
- browDownRight: max 0.7255 @ frame 94, median 0.0001
- eyeBlinkLeft: max 0.895 @ frame 0, median 0.1621
- eyeBlinkRight: max 0.8803 @ frame 0, median 0.1376
- eyeLookUpLeft: max 0.9415 @ frame 0, median 0.0216
- eyeLookUpRight: max 0.9288 @ frame 0, median 0.0173
- mouthSmileLeft: max 0.8148 @ frame 7, median 0.0082
- mouthSmileRight: max 0.7908 @ frame 5, median 0.0158
- mouthFrownLeft: max 0.1328 @ frame 79, median 0.003
- mouthFrownRight: max 0.1001 @ frame 79, median 0.0042
- cheekPuff: max 0.0006 @ frame 0, median 0.0001
- noseSneerLeft: max 0.0007 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=661, median 0.4264, IQR 0.2292 (53.75% of median), std 0.1636
- shoulder_width_mask_norm: n=661, median 0.4569, IQR 0.1889 (41.34% of median), std 0.1438
- waist_width_mask_norm: n=661, median 0.3861, IQR 0.2042 (52.89% of median), std 0.1181
- chest_width_mask_norm: n=660, median 0.3931, IQR 0.1708 (43.45% of median), std 0.1154

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, gym dumbbell squat + overhead press, front camera then back camera, purple gym equipment.
- Segments: 0-660: one continuous take, no scene cuts (camera moves, not cuts). Face 102/661: face layer is the front-facing segment only; back segment is body pose only.

## Content (contact-sheet review)
- FEMALE single-subject, gym dumbbell squat + overhead press, front camera then back camera, purple gym equipment.
- Segments: 0-660: one continuous take, no scene cuts (camera moves, not cuts). Face 102/661: face layer is the front-facing segment only; back segment is body pose only.
