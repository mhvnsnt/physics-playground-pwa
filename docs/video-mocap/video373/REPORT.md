# Video 373 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1CG2onGcaX/
- Canonical reel: https://www.facebook.com/reel/1557688869716926/

## Download (pinned route)
- File: `v373.mp4` — 4533414 B, h264, 720x1280, 26.605 fps, 20.338 s, SHA-256 `983068ecb9af1a21a80d9892f0bcc5340928c8ddff11b864084d30c1f002d92f`.
- Tracking source: `v373.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 538 rows read, 541 nominal)
- Pose, 33 landmarks: **536/538**
- Face mesh, 478 landmarks: **538/538**
- Face blendshapes, 52 categories: **538/538** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **538/538**
- Hands, 2x21: **0/538** (0 one-hand, 0 two-hand frames)
- Silhouette + body parameters: **538 rows**, selfie mask detected 538 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.9676 @ frame 53, median 0.3288
- mouthFunnel: max 0.7135 @ frame 160, median 0.2814
- jawOpen: max 0.5381 @ frame 19, median 0.0117
- browInnerUp: max 0.799 @ frame 408, median 0.3265
- browDownLeft: max 0.0116 @ frame 146, median 0.0008
- browDownRight: max 0.0063 @ frame 525, median 0.0006
- eyeBlinkLeft: max 0.8684 @ frame 158, median 0.4844
- eyeBlinkRight: max 0.7308 @ frame 518, median 0.3912
- eyeLookUpLeft: max 0.068 @ frame 481, median 0.0056
- eyeLookUpRight: max 0.041 @ frame 481, median 0.0043
- mouthSmileLeft: max 0.942 @ frame 501, median 0.6692
- mouthSmileRight: max 0.9254 @ frame 423, median 0.7362
- mouthFrownLeft: max 0.1823 @ frame 42, median 0.0004
- mouthFrownRight: max 0.2058 @ frame 163, median 0.0003
- cheekPuff: max 0.0007 @ frame 74, median 0.0001
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- shoulder_width_mask_norm: n=536, median 0.9986, IQR 0.0 (0.0% of median), std 0.0065

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, face close-up talking, glasses, white top with red hearts, tongue-out visible in early frames (reference only, NOT tracked), smile and eye movements. Hands OUT OF FRAME (0/538). Body NOT in frame.
- Segments: 0-537: one continuous take, no scene cuts. Source fps 26.605 as read (not assumed 30); frames read 538, nominal 541.

## Content (contact-sheet review)
- FEMALE single-subject, face close-up talking, glasses, white top with red hearts, tongue-out visible in early frames (reference only, NOT tracked), smile and eye movements. Hands OUT OF FRAME (0/538). Body NOT in frame.
- Segments: 0-537: one continuous take, no scene cuts. Source fps 26.605 as read (not assumed 30); frames read 538, nominal 541.
