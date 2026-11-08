# Video 375 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/reel/1800611914686298/
- Canonical: https://www.facebook.com/reel/1800611914686298/
- Reel/user-video ID: 1800611914686298

## Recovery (FDown browser route, after pinned yt-dlp route failed)
- FDown.vn public link box, reel link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v375.mp4` — 11445221 B, h264, 720x1280, 30.0 fps, 62.761 s, SHA-256 `2a91e78ca087a868237bfda567c7a906e9aa9de908b845b07783df826abaca43`.
- Tracking source: `v375.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) + libEGL path — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 1879 rows read, 1883 nominal)
- Pose, 33 landmarks: **1877/1879**
- Face mesh, 478 landmarks: **0/1879**
- Face blendshapes, 52 categories: **0/1879** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **0/1879**
- Hands, 2x21: **711/1879** (569 one-hand, 142 two-hand frames)
- Silhouette + body parameters: **1879 rows**, selfie mask detected 1879 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=1877, median 0.4458, IQR 0.1069 (23.98% of median), std 0.1153
- shoulder_width_mask_norm: n=1877, median 0.3458, IQR 0.1139 (32.94% of median), std 0.0758
- waist_width_mask_norm: n=1877, median 0.3667, IQR 0.0972 (26.51% of median), std 0.1107
- chest_width_mask_norm: n=1877, median 0.3583, IQR 0.1 (27.91% of median), std 0.097

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content, gender/group, and segment labels: PENDING contact-sheet review.

## Content (contact-sheet review)
- FEMALE single-subject, living-room dance, mostly back-to-camera, turning, hip movement, long hair, 62.76 s. One continuous take, no scene cuts under gt(0.35). Face 0/1879 (face away throughout); hands 711/1879.
- Segments: 0-1878: one continuous take. Female single-subject, living-room dance, mostly back-to-camera.
