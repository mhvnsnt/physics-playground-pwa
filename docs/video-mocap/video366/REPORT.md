# Video 366 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1CJD3i25o6/
- Canonical reel: https://www.facebook.com/reel/1109673922045884/

## Download (pinned route)
- File: `v366.mp4` — 4914347 B, h264, 720x1280, 30.0 fps, 14.933 s, SHA-256 `22ae37179f810bcb8cd2cc0fc1b05150ef2651b971f55ba2541a9283d6491d68`.
- Tracking source: `v366.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 448 rows read, 448 nominal)
- Pose, 33 landmarks: **448/448**
- Face mesh, 478 landmarks: **365/448**
- Face blendshapes, 52 categories: **365/448** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **365/448**
- Hands, 2x21: **225/448** (184 one-hand, 41 two-hand frames)
- Silhouette + body parameters: **448 rows**, selfie mask detected 448 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.9967 @ frame 19, median 0.2378
- mouthFunnel: max 0.2654 @ frame 15, median 0.0109
- jawOpen: max 0.7074 @ frame 321, median 0.1979
- browInnerUp: max 0.9356 @ frame 232, median 0.4716
- browDownLeft: max 0.0755 @ frame 108, median 0.0002
- browDownRight: max 0.0704 @ frame 108, median 0.0001
- eyeBlinkLeft: max 0.6557 @ frame 61, median 0.0423
- eyeBlinkRight: max 0.671 @ frame 61, median 0.0201
- eyeLookUpLeft: max 0.3132 @ frame 31, median 0.0224
- eyeLookUpRight: max 0.2975 @ frame 31, median 0.017
- mouthSmileLeft: max 0.8014 @ frame 312, median 0.0001
- mouthSmileRight: max 0.7967 @ frame 313, median 0.0
- mouthFrownLeft: max 0.2922 @ frame 298, median 0.0006
- mouthFrownRight: max 0.279 @ frame 298, median 0.0006
- cheekPuff: max 0.0014 @ frame 312, median 0.0
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=441, median 0.6069, IQR 0.2958 (48.74% of median), std 0.1978
- shoulder_width_mask_norm: n=448, median 0.6056, IQR 0.2278 (37.62% of median), std 0.1351
- waist_width_mask_norm: n=448, median 0.625, IQR 0.2403 (38.45% of median), std 0.1556
- chest_width_mask_norm: n=448, median 0.6458, IQR 0.2597 (40.21% of median), std 0.1656

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, full-body dance in a bathroom, leopard outfit, black bonnet, holding an orange cup, arm swings and hip movement, close-up to camera at the end.
- Segments: 0-447: one continuous take, no scene cuts. Dance + talking; mask-width IQR is camera/pose movement, proxy only, never tissue.

## Content (contact-sheet review)
- FEMALE single-subject, full-body dance in a bathroom, leopard outfit, black bonnet, holding an orange cup, arm swings and hip movement, close-up to camera at the end.
- Segments: 0-447: one continuous take, no scene cuts. Dance + talking; mask-width IQR is camera/pose movement, proxy only, never tissue.
