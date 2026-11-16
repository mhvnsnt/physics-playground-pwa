# Video 361 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/19z4ToNdUR/
- Canonical reel: https://www.facebook.com/reel/1892207201939646/

## Download (pinned route)
- File: `v361.mp4` — 1345762 B, h264, 720x1280, 30.0 fps, 6.409 s, SHA-256 `6639a1a6ce9b5a60e622de57baeb4af01c13f56463133f2035edb4ab9d5cdad2`.
- Tracking source: `v361.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 188 rows read, 192 nominal)
- Pose, 33 landmarks: **188/188**
- Face mesh, 478 landmarks: **188/188**
- Face blendshapes, 52 categories: **188/188** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **188/188**
- Hands, 2x21: **5/188** (5 one-hand, 0 two-hand frames)
- Silhouette + body parameters: **188 rows**, selfie mask detected 188 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.924 @ frame 104, median 0.2075
- mouthFunnel: max 0.5238 @ frame 50, median 0.0471
- jawOpen: max 0.5664 @ frame 10, median 0.0026
- browInnerUp: max 0.9947 @ frame 133, median 0.9664
- browDownLeft: max 0.0241 @ frame 171, median 0.0
- browDownRight: max 0.0275 @ frame 171, median 0.0
- eyeBlinkLeft: max 0.8652 @ frame 51, median 0.1889
- eyeBlinkRight: max 0.7721 @ frame 75, median 0.0886
- eyeLookUpLeft: max 0.0291 @ frame 127, median 0.0071
- eyeLookUpRight: max 0.0392 @ frame 171, median 0.008
- mouthSmileLeft: max 0.7174 @ frame 40, median 0.1288
- mouthSmileRight: max 0.8595 @ frame 175, median 0.1129
- mouthFrownLeft: max 0.1025 @ frame 111, median 0.0029
- mouthFrownRight: max 0.1105 @ frame 111, median 0.0025
- cheekPuff: max 0.001 @ frame 18, median 0.0
- noseSneerLeft: max 0.0001 @ frame 56, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- shoulder_width_mask_norm: n=188, median 0.9611, IQR 0.1555 (16.18% of median), std 0.1105

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, head-and-shoulders selfie indoors, talking / pout / smile, camera tilts sideways late. Body below chest NOT in frame.
- Segments: 0-187: one continuous take, no scene cuts. Face performance only; body numbers are crop spans, never anatomy.

## Content (contact-sheet review)
- FEMALE single-subject, head-and-shoulders selfie indoors, talking / pout / smile, camera tilts sideways late. Body below chest NOT in frame.
- Segments: 0-187: one continuous take, no scene cuts. Face performance only; body numbers are crop spans, never anatomy.
