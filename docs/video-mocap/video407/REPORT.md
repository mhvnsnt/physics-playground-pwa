# Video 407 — REPORT (draft, contact-sheet review pending)

## Lane
- gaping

## Source
- Public free video, Pornhub verified-uploader library. Viewkey recorded in the index-update reconciliation file (no video link in this report).

## Download (pinned route)
- File: `v407.mp4` — 64202052 B, h264, 854x480, 30.0 fps, 636.99 s, SHA-256 `923de6935924709cbdf190e91160d3b3cddc9b0f8386d083404a85d76dd6bce2`.
- Tracking source: `v407-excerpt.mp4` — 60 s excerpt {'start_s': 127.4, 'dur_s': 60, 'full_duration_s': 636.99, 'note': '60 s excerpt at 20% in; full source retained'}

## Tracks (every frame, 1799 rows)
- Pose, 33 landmarks: **1145/1799**
- Face mesh, 478 landmarks: **1/1799**
- Face blendshapes, 52 categories: **1/1799** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **1/1799**
- Hands, 2x21: **1291/1799** (1283 one-hand, 8 two-hand frames)
- Silhouette + body parameters: **1799 rows**, selfie mask detected 1799 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; group = lead-subject-only, never averaged) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.2089 @ frame 0, median 0.2089
- mouthFunnel: max 0.0315 @ frame 0, median 0.0315
- jawOpen: max 0.8729 @ frame 0, median 0.8729
- browInnerUp: max 0.4861 @ frame 0, median 0.4861
- browDownLeft: max 0.0125 @ frame 0, median 0.0125
- browDownRight: max 0.0 @ frame 0, median 0.0
- eyeBlinkLeft: max 0.0288 @ frame 0, median 0.0288
- eyeBlinkRight: max 0.004 @ frame 0, median 0.004
- eyeLookUpLeft: max 0.0294 @ frame 0, median 0.0294
- eyeLookUpRight: max 0.0794 @ frame 0, median 0.0794
- mouthSmileLeft: max 0.0 @ frame 0, median 0.0
- mouthSmileRight: max 0.0 @ frame 0, median 0.0
- mouthFrownLeft: max 0.0496 @ frame 0, median 0.0496
- mouthFrownRight: max 0.0378 @ frame 0, median 0.0378
- cheekPuff: max 0.0004 @ frame 0, median 0.0004
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- shoulder_width_mask_norm: n=596, median 0.9766, IQR 0.1756 (17.98% of median), std 0.1542

## Overlay
- Overlay video + peak stills in `overlays/` (peak frames: 0, 899).

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.
