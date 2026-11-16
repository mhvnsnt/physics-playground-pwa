# Video 408 — REPORT (draft, contact-sheet review pending)

## Lane
- squirting

## Source
- Public free video, Pornhub verified-uploader library. Viewkey recorded in the index-update reconciliation file (no video link in this report).

## Download (pinned route)
- File: `v408.mp4` — 140618736 B, h264, 1280x720, 30.0 fps, 624.928 s, SHA-256 `d586afdca3ced6a1f9dc739d563f3961234bb00f92310fc1e16dafc095a0c69a`.
- Tracking source: `v408-excerpt.mp4` — 60 s excerpt {'start_s': 125.0, 'dur_s': 60, 'full_duration_s': 624.928, 'note': '60 s excerpt at 20% in, keyframe-aligned stream copy; full source retained'}

## Tracks (every frame, 1711 rows)
- Pose, 33 landmarks: **1472/1711**
- Face mesh, 478 landmarks: **5/1711**
- Face blendshapes, 52 categories: **5/1711** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **5/1711**
- Hands, 2x21: **995/1711** (554 one-hand, 441 two-hand frames)
- Silhouette + body parameters: **1711 rows**, selfie mask detected 1621 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: [1, 2]
- Segments under the segment rule (every cut its own motion; group = lead-subject-only, never averaged) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.2288 @ frame 0, median 0.0058
- mouthFunnel: max 0.0586 @ frame 0, median 0.0115
- jawOpen: max 0.0164 @ frame 1, median 0.0046
- browInnerUp: max 0.5624 @ frame 0, median 0.2598
- browDownLeft: max 0.0352 @ frame 4, median 0.0048
- browDownRight: max 0.0341 @ frame 4, median 0.0075
- eyeBlinkLeft: max 0.6653 @ frame 0, median 0.5913
- eyeBlinkRight: max 0.7633 @ frame 3, median 0.5586
- eyeLookUpLeft: max 0.0192 @ frame 0, median 0.0053
- eyeLookUpRight: max 0.0374 @ frame 0, median 0.0023
- mouthSmileLeft: max 0.8097 @ frame 1, median 0.7827
- mouthSmileRight: max 0.8637 @ frame 0, median 0.8083
- mouthFrownLeft: max 0.0018 @ frame 2, median 0.0005
- mouthFrownRight: max 0.0019 @ frame 2, median 0.0006
- cheekPuff: max 0.0006 @ frame 2, median 0.0003
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=1055, median 0.2172, IQR 0.1632 (75.14% of median), std 0.12
- shoulder_width_mask_norm: n=1258, median 0.1656, IQR 0.1196 (72.22% of median), std 0.105
- waist_width_mask_norm: n=1149, median 0.2008, IQR 0.1257 (62.6% of median), std 0.1203
- chest_width_mask_norm: n=1168, median 0.2055, IQR 0.1414 (68.81% of median), std 0.1242

## Overlay
- Overlay video + peak stills in `overlays/` (peak frames: 0, 1, 3, 855).

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.
