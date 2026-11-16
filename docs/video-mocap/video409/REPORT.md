# Video 409 — REPORT (draft, contact-sheet review pending)

## Lane
- urine drinking / watersports

## Source
- Public free video, Pornhub verified-uploader library. Viewkey recorded in the index-update reconciliation file (no video link in this report).

## Download (pinned route)
- File: `v409.mp4` — 423345918 B, h264, 1280x720, 30.0 fps, 472.294 s, SHA-256 `034458f6cb36765f5f58e860fcd05abcd0bc407d4ea2206a65faf5015707d7a5`.
- Tracking source: `v409-excerpt.mp4` — 60 s excerpt {'start_s': 94.5, 'dur_s': 60, 'full_duration_s': 472.294, 'note': '60 s excerpt at 20% in, keyframe-aligned stream copy; full source retained'}

## Tracks (every frame, 1802 rows)
- Pose, 33 landmarks: **1679/1802**
- Face mesh, 478 landmarks: **1304/1802**
- Face blendshapes, 52 categories: **1304/1802** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **1304/1802**
- Hands, 2x21: **353/1802** (296 one-hand, 57 two-hand frames)
- Silhouette + body parameters: **1802 rows**, selfie mask detected 1802 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
- Segments under the segment rule (every cut its own motion; group = lead-subject-only, never averaged) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.238 @ frame 1263, median 0.0017
- mouthFunnel: max 0.0412 @ frame 1197, median 0.0025
- jawOpen: max 0.3013 @ frame 47, median 0.0026
- browInnerUp: max 0.8544 @ frame 59, median 0.1929
- browDownLeft: max 0.7608 @ frame 592, median 0.0032
- browDownRight: max 0.9247 @ frame 572, median 0.0172
- eyeBlinkLeft: max 0.887 @ frame 166, median 0.1885
- eyeBlinkRight: max 0.8341 @ frame 573, median 0.2735
- eyeLookUpLeft: max 0.8704 @ frame 1147, median 0.0577
- eyeLookUpRight: max 0.6023 @ frame 367, median 0.0173
- mouthSmileLeft: max 0.9806 @ frame 588, median 0.5594
- mouthSmileRight: max 0.9779 @ frame 588, median 0.6932
- mouthFrownLeft: max 0.1388 @ frame 367, median 0.0017
- mouthFrownRight: max 0.0782 @ frame 371, median 0.001
- cheekPuff: max 0.0012 @ frame 43, median 0.0001
- noseSneerLeft: max 0.0001 @ frame 368, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=251, median 0.2945, IQR 0.1203 (40.85% of median), std 0.1906
- shoulder_width_mask_norm: n=1602, median 0.7281, IQR 0.5625 (77.26% of median), std 0.3205
- waist_width_mask_norm: n=294, median 0.375, IQR 0.4359 (116.24% of median), std 0.2354
- chest_width_mask_norm: n=311, median 0.4094, IQR 0.5507 (134.51% of median), std 0.2819

## Overlay
- Overlay video + peak stills in `overlays/` (peak frames: 47, 166, 573, 901).

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.
