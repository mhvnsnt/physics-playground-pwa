# Video 365 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/v/14vnLatrUf2/
- Canonical: https://www.facebook.com/steve.yell.1/videos/127354398202548/
- Reel/user-video ID: 127354398202548

## Recovery (FDown browser route, after pinned yt-dlp route failed)
- FDown.vn public link box: share link gave 'This is a private video. Please use the Private Video Downloader tool' — that tool was NOT used. Canonical user-video link https://www.facebook.com/steve.yell.1/videos/127354398202548/ in the same public box succeeded, highest DIRECT MP4. NOT a reel. No private-video bypass claimed.
- File: `v365.mp4` — 3448786 B, h264, 640x800, 30.0 fps, 18.83 s, SHA-256 `95aef7e22a450731c03d5852c7fb823f0ce93ad062beca7254ced143ba46a8e9`.
- Tracking source: `v365.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) + libEGL path — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 556 rows read, 565 nominal)
- Pose, 33 landmarks: **535/556**
- Face mesh, 478 landmarks: **0/556**
- Face blendshapes, 52 categories: **0/556** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **0/556**
- Hands, 2x21: **25/556** (21 one-hand, 4 two-hand frames)
- Silhouette + body parameters: **556 rows**, selfie mask detected 556 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=535, median 0.5766, IQR 0.1484 (25.74% of median), std 0.121
- shoulder_width_mask_norm: n=535, median 0.3484, IQR 0.0468 (13.43% of median), std 0.1004
- waist_width_mask_norm: n=535, median 0.4031, IQR 0.1156 (28.68% of median), std 0.0846
- chest_width_mask_norm: n=535, median 0.3531, IQR 0.0813 (23.02% of median), std 0.0898

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.

## Content (contact-sheet review)
- FEMALE single-subject, stage/club pole area, crouched and kneeling back-to-camera posing, turning, squatting by a pole. One continuous take, no scene cuts under gt(0.35). Face 0/556 (face away/profile throughout); hands 25/556 (hands mostly on floor/pole, low detection).
- Segments: 0-555: one continuous take. Female single-subject, stage posing by a pole. Face not visible in track (0/556); hands rarely detected.
