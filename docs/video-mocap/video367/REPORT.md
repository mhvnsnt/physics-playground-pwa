# Video 367 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1ETRcTJCHA/
- Canonical: https://www.facebook.com/reel/1605145504690598/
- Reel/user-video ID: 1605145504690598

## Recovery (FDown browser route, after pinned yt-dlp route failed)
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v367.mp4` — 3085043 B, h264, 720x1280, 30.0 fps, 19.267 s, SHA-256 `abbcef90b83afa5d2e7341ed2560104baa6be32ea6b7346d0510840f664270ea`.
- Tracking source: `v367.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) + libEGL path — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 578 rows read, 578 nominal)
- Pose, 33 landmarks: **578/578**
- Face mesh, 478 landmarks: **576/578**
- Face blendshapes, 52 categories: **576/578** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **576/578**
- Hands, 2x21: **578/578** (496 one-hand, 82 two-hand frames)
- Silhouette + body parameters: **578 rows**, selfie mask detected 578 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.2009 @ frame 312, median 0.0406
- mouthFunnel: max 0.0041 @ frame 312, median 0.0017
- jawOpen: max 0.0014 @ frame 188, median 0.0007
- browInnerUp: max 0.6087 @ frame 108, median 0.3064
- browDownLeft: max 0.0466 @ frame 155, median 0.0011
- browDownRight: max 0.0113 @ frame 155, median 0.0002
- eyeBlinkLeft: max 0.8293 @ frame 388, median 0.6061
- eyeBlinkRight: max 0.4242 @ frame 156, median 0.249
- eyeLookUpLeft: max 0.0169 @ frame 146, median 0.0035
- eyeLookUpRight: max 0.0336 @ frame 306, median 0.0109
- mouthSmileLeft: max 0.0488 @ frame 369, median 0.0024
- mouthSmileRight: max 0.0353 @ frame 369, median 0.0013
- mouthFrownLeft: max 0.0505 @ frame 140, median 0.0023
- mouthFrownRight: max 0.053 @ frame 140, median 0.0033
- cheekPuff: max 0.0 @ frame 0, median 0.0
- noseSneerLeft: max 0.0001 @ frame 336, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=578, median 0.4069, IQR 0.0472 (11.6% of median), std 0.0256
- shoulder_width_mask_norm: n=578, median 0.4028, IQR 0.0861 (21.38% of median), std 0.0499
- waist_width_mask_norm: n=578, median 0.3542, IQR 0.0291 (8.22% of median), std 0.0171
- chest_width_mask_norm: n=578, median 0.3778, IQR 0.0222 (5.88% of median), std 0.014

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.

## Content (contact-sheet review)
- FEMALE single-subject, mirror selfie in a restroom, striped jumpsuit, phone in hand, slight posing/turning, on-screen text overlay. One continuous take, no scene cuts under gt(0.35). Face 576/578, hands 578/578.
- Segments: 0-577: one continuous take. Female single-subject, mirror selfie posing.
