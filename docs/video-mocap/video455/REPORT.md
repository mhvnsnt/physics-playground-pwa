# Video 455 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1S6YUCFHDG/
- Canonical: https://www.facebook.com/reel/876978048737558/
- Owner (yt-dlp resolve): SexyBaka Cosplays

## Download (pinned route)
- File: `v455.mp4` — 2242753 B, h264, 720x1280, 30.0 fps, 10.308 s, SHA-256 `53e72dd3fd84ac63792e7c4797982454b0ac2047d72122d5bc95e5b5464a7ef6`.
- Tracking source: `v455.mp4` (original is H.264, tracked directly)

## Content
- FEMALE single-subject, indoors kitchen, red curly hair, black spider-web bodysuit, talking / lip-sync to camera with on-screen text ('okay?', 'To be told, I probably like you more than she', 'So pick me, choose me, love me').
- Segments: 0–308: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).
- Talking / lip-sync performance; jawOpen peaks are speech, not eating. Mask-width IQR is pose/sway movement, proxy only, never tissue.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.

## Tracks
- Pose, 33 landmarks: **248/309**
- Face mesh, 478 landmarks: **197/309**; face blendshapes, 52 categories: **197/309**
- Eyes/lips derived table: **197/309**
- Hands, 2x21: **96/309** (60 one-hand, 36 two-hand)
- Silhouette + body parameters: 309 rows; silhouette-detected frames: 301/309

## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: 0.9786 @f105 (median 0.063)
- jawOpen: 0.9443 @f118 (median 0.0664)
- browInnerUp: 0.9016 @f173 (median 0.267)
- eyeBlinkLeft: 0.661 @f132 (median 0.2788)
- mouthSmileRight: 0.5461 @f12 (median 0.0007)
- eyeLookUpLeft: 0.5226 @f98 (median 0.0057)
- browDownLeft: 0.5051 @f133 (median 0.0045)
- mouthSmileLeft: 0.4869 @f12 (median 0.0004)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=214, median 0.8972, IQR 0.2097 (23.37% of median), std 0.1437 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=242, median 0.8611, IQR 0.2389 (27.74% of median), std 0.1401 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=232, median 0.9153, IQR 0.168 (18.35% of median), std 0.1697 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=231, median 0.9444, IQR 0.1194 (12.64% of median), std 0.1176 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v455_overlay.mp4` + peak stills at frames [0, 12, 105, 118, 173, 308].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
