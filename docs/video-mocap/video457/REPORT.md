# Video 457 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1Ycr3HsfMW/
- Canonical: https://www.facebook.com/reel/1451430239779948/
- Owner (yt-dlp resolve): AngelFerrnandezz

## Download (pinned route)
- File: `v457.mp4` — 1563875 B, h264, 720x1280, 30.0 fps, 13.606 s, SHA-256 `4b573cec522ca6bfdd1d5ed985a90915229e33a8422bcd34b380cc55e76fb6ad`.
- Tracking source: `v457.mp4` (original is H.264, tracked directly)

## Content
- FEMALE single-subject, seated indoors, white Under Armour t-shirt, talking to camera, hands on lap/thighs, smiling/laughing through much of the clip; on-screen text about marrying an American man ASAP in order to stay.
- Segments: 0–407: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).
- Seated talking performance; smile blendshapes are high throughout (median mouthSmileLeft 0.75, mouthSmileRight 0.81) — she smiles/laughs most of the clip. Mask-width IQR is seated sway/gesture movement, proxy only, never tissue.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.

## Tracks
- Pose, 33 landmarks: **408/408**
- Face mesh, 478 landmarks: **407/408**; face blendshapes, 52 categories: **407/408**
- Eyes/lips derived table: **407/408**
- Hands, 2x21: **310/408** (133 one-hand, 177 two-hand)
- Silhouette + body parameters: 408 rows; silhouette-detected frames: 408/408

## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)
- mouthSmileRight: 0.9593 @f190 (median 0.8071)
- mouthSmileLeft: 0.9425 @f191 (median 0.7521)
- browInnerUp: 0.9215 @f324 (median 0.3438)
- eyeBlinkLeft: 0.7759 @f69 (median 0.1587)
- eyeBlinkRight: 0.7682 @f251 (median 0.1109)
- mouthPucker: 0.7521 @f258 (median 0.0822)
- mouthFunnel: 0.606 @f342 (median 0.1402)
- jawOpen: 0.4704 @f48 (median 0.0694)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=408, median 0.8861, IQR 0.1083 (12.22% of median), std 0.0559 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=408, median 0.7764, IQR 0.1583 (20.39% of median), std 0.0993 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=408, median 0.9403, IQR 0.0958 (10.19% of median), std 0.0819 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=408, median 0.9264, IQR 0.1042 (11.25% of median), std 0.0593 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v457_overlay.mp4` + peak stills at frames [0, 69, 190, 258, 324, 407].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
