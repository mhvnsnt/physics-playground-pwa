# Video 363 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1JCPbsn782/
- Canonical: https://www.facebook.com/reel/915484651531130/
- Reel/user-video ID: 915484651531130

## Recovery (FDown browser route, after pinned yt-dlp route failed)
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v363.mp4` — 7513919 B, h264, 720x1280, 25.0 fps, 19.734 s, SHA-256 `84c6201aa1534a0d17481b920b3f4920700bcc3b010c4002a04a412f2762e9c7`.
- Tracking source: `v363.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) + libEGL path — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 491 rows read, 493 nominal)
- Pose, 33 landmarks: **320/491**
- Face mesh, 478 landmarks: **53/491**
- Face blendshapes, 52 categories: **53/491** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **53/491**
- Hands, 2x21: **250/491** (174 one-hand, 76 two-hand frames)
- Silhouette + body parameters: **491 rows**, selfie mask detected 491 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.3908 @ frame 2, median 0.056
- mouthFunnel: max 0.4476 @ frame 14, median 0.0041
- jawOpen: max 0.4937 @ frame 20, median 0.0013
- browInnerUp: max 0.7726 @ frame 33, median 0.5467
- browDownLeft: max 0.0227 @ frame 24, median 0.0008
- browDownRight: max 0.3114 @ frame 26, median 0.0009
- eyeBlinkLeft: max 0.6371 @ frame 50, median 0.3125
- eyeBlinkRight: max 0.6386 @ frame 52, median 0.16
- eyeLookUpLeft: max 0.3404 @ frame 24, median 0.0116
- eyeLookUpRight: max 0.0198 @ frame 30, median 0.0076
- mouthSmileLeft: max 0.5931 @ frame 26, median 0.0607
- mouthSmileRight: max 0.7422 @ frame 16, median 0.0404
- mouthFrownLeft: max 0.085 @ frame 23, median 0.0029
- mouthFrownRight: max 0.0455 @ frame 6, median 0.0031
- cheekPuff: max 0.0007 @ frame 17, median 0.0
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=308, median 0.725, IQR 0.1792 (24.72% of median), std 0.1336
- shoulder_width_mask_norm: n=319, median 0.6667, IQR 0.2403 (36.04% of median), std 0.1431
- waist_width_mask_norm: n=309, median 0.7264, IQR 0.2959 (40.74% of median), std 0.1815
- chest_width_mask_norm: n=310, median 0.7431, IQR 0.3056 (41.13% of median), std 0.1682

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.

## Content (contact-sheet review)
- TWO SEGMENTS. Segment A (frames 0 to ~182): FEMALE single-subject posing/turning indoors, black top and patterned skirt. Segment B (frames ~183 to 490): NON-PERSON product cutaway, kept and labelled — a mannequin head with long wavy hair being handled/combed; a handler's hand/arm is visible but the subject is a mannequin, not a person. Cut at ~frame 183 (7.32 s) found with gt(0.2) scene detection; the gt(0.35) detector missed it. Verified with probe frames 175 (woman) and 200 (mannequin).
- Segments: 0-~182: female single-subject posing/turning. ~183-490: non-person product cutaway (mannequin head, hair handled/combed), kept and labelled, never deleted.
