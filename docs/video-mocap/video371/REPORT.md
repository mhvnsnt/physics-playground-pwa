# Video 371 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1EjGa16P4Q/
- Canonical: https://www.facebook.com/reel/961645320106160/
- Reel/user-video ID: 961645320106160

## Recovery (FDown browser route, after pinned yt-dlp route failed)
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v371.mp4` — 2001280 B, h264, 720x1280, 30.0 fps, 12.4 s, SHA-256 `7fb4353a0936a08a41ab2edfc045081b85eaa3304832081cb59be700cb58eff9`.
- Tracking source: `v371.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) + libEGL path — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 372 rows read, 372 nominal)
- Pose, 33 landmarks: **363/372**
- Face mesh, 478 landmarks: **136/372**
- Face blendshapes, 52 categories: **136/372** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **136/372**
- Hands, 2x21: **240/372** (170 one-hand, 70 two-hand frames)
- Silhouette + body parameters: **372 rows**, selfie mask detected 372 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.9679 @ frame 99, median 0.7308
- mouthFunnel: max 0.4258 @ frame 36, median 0.1934
- jawOpen: max 0.0578 @ frame 127, median 0.0014
- browInnerUp: max 0.8688 @ frame 132, median 0.6228
- browDownLeft: max 0.0024 @ frame 0, median 0.0002
- browDownRight: max 0.0005 @ frame 127, median 0.0001
- eyeBlinkLeft: max 0.7393 @ frame 97, median 0.3044
- eyeBlinkRight: max 0.6399 @ frame 98, median 0.1704
- eyeLookUpLeft: max 0.0108 @ frame 79, median 0.0033
- eyeLookUpRight: max 0.0406 @ frame 0, median 0.0021
- mouthSmileLeft: max 0.4924 @ frame 131, median 0.0035
- mouthSmileRight: max 0.3699 @ frame 131, median 0.0015
- mouthFrownLeft: max 0.0163 @ frame 112, median 0.0012
- mouthFrownRight: max 0.0221 @ frame 112, median 0.0011
- cheekPuff: max 0.0002 @ frame 127, median 0.0
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=363, median 0.4611, IQR 0.2375 (51.51% of median), std 0.1599
- shoulder_width_mask_norm: n=363, median 0.3583, IQR 0.2152 (60.06% of median), std 0.163
- waist_width_mask_norm: n=363, median 0.45, IQR 0.2487 (55.27% of median), std 0.1603
- chest_width_mask_norm: n=363, median 0.4625, IQR 0.2639 (57.06% of median), std 0.1667

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.

## Content (contact-sheet review)
- FEMALE single-subject, bedroom, blue outfit, walking toward camera, turning, posing. One continuous take, no scene cuts under gt(0.35). Face 136/372 (face away at start/end, visible mid-clip); pose 363/372.
- Segments: 0-371: one continuous take. Female single-subject, bedroom walk and pose.
