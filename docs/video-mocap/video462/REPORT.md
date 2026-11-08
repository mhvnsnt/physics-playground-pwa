# Video 462 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/17pz8iVjN9/
- Canonical: https://www.facebook.com/reel/1110514021801528/
- Owner (yt-dlp resolve): Neenahbtch

## Download (pinned route)
- File: `v462.mp4` — 1820747 B, h264, 720x1280, 30.0 fps, 10.285 s, SHA-256 `07dc9cba0159d2f1f1181196715e793a35da5b62bb021cd97637823257a71439`.
- Tracking source: `v462.mp4` (original is H.264, tracked directly)

## Content
- FEMALE single-subject, indoors in front of a white door / mirror, long blonde wavy hair, brown long-sleeve bodysuit, posing and turning to camera — hand on hip, arm across body, showing off the outfit and hair.
- Segments: 0–297: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).
- Posing / slow-turn performance to camera. Face tracked 298/298 — full face track. mouthPucker peaks 0.9762 @f137 (held pout mid-clip, verify on overlay still); browInnerUp 0.9905 @f0 is the opening frame only, not a sustained expression. Mask-width IQR is turning/posing movement, proxy only, never tissue.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.

## Tracks
- Pose, 33 landmarks: **297/298**
- Face mesh, 478 landmarks: **298/298**; face blendshapes, 52 categories: **298/298**
- Eyes/lips derived table: **298/298**
- Hands, 2x21: **114/298** (84 one-hand, 30 two-hand)
- Silhouette + body parameters: 298 rows; silhouette-detected frames: 298/298

## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)
- browInnerUp: 0.9905 @f0 (median 0.8967)
- mouthPucker: 0.9762 @f137 (median 0.2951)
- eyeBlinkRight: 0.6643 @f130 (median 0.0411)
- eyeBlinkLeft: 0.6122 @f235 (median 0.141)
- mouthFrownRight: 0.4687 @f229 (median 0.0106)
- mouthFrownLeft: 0.46 @f229 (median 0.0105)
- mouthSmileRight: 0.3146 @f263 (median 0.0051)
- mouthSmileLeft: 0.275 @f263 (median 0.0049)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=297, median 0.7319, IQR 0.1194 (16.31% of median), std 0.1064 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=297, median 0.6958, IQR 0.1417 (20.37% of median), std 0.0948 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=297, median 0.7389, IQR 0.1903 (25.75% of median), std 0.1412 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=297, median 0.775, IQR 0.1583 (20.43% of median), std 0.1204 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v462_overlay.mp4` + peak stills at frames [0, 74, 130, 137, 222, 294].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
