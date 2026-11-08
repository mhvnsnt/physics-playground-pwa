# Video 459 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/v/1FiW4LRNm5/ (share/v — user video, not a reel)
- Canonical: https://www.facebook.com/watch/?v=1395426556005690
- Owner (yt-dlp resolve): Twinadime

## Download (pinned route)
- File: `v459.mp4` — 79501085 B, h264, 720x1280, 30.0 fps, 191.864 s, SHA-256 `6909431f0c33fc1cd72a089350a9327964d036a70da2f81131a090fedf8dc9d3`.
- Tracking source: `v459.mp4` (original is H.264, tracked directly)

## Content
- FEMALE-led, outdoors in a suburban front yard, lead subject (floral sports bra, tan shorts) pushing a lawn mower, pausing to talk/gesture at the camera (hands on hips), walking the mower across the lawn; a second woman in a white tie-dye shirt stands in the background near the house watching/filming — she is NOT tracked (tracker is lead-subject-only).
- Segments: 0–5753: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) flagged frame 1 only — startup artifact, see above).
- Face 223/5754: face layer is the early talking-to-camera portion only (peaks @f64, f160–164); most of the clip is back/side views while mowing. Mask-width IQR (~80–92% of median) is dominated by the subject walking toward/away from the camera and the camera moving around the yard (scale change), NOT tissue movement — do not quote as jiggle. Scene detector flagged frame 1 only; all check frames (0/10/25/40/50/60/75/99%) show the same yard, outfit and mower — one continuous take, the f1 flag is a startup artifact.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.

## Tracks
- Pose, 33 landmarks: **5442/5754**
- Face mesh, 478 landmarks: **223/5754**; face blendshapes, 52 categories: **223/5754**
- Eyes/lips derived table: **223/5754**
- Hands, 2x21: **2041/5754** (1245 one-hand, 796 two-hand)
- Silhouette + body parameters: 5754 rows; silhouette-detected frames: 5754/5754

## Face peaks (blendshape maxima, detected frames only, 0.0–1.0 — early talking portion only)
- eyeLookUpRight: 0.9933 @f160 (median 0.007)
- eyeLookUpLeft: 0.972 @f162 (median 0.0236)
- mouthSmileRight: 0.9583 @f64 (median 0.077)
- eyeBlinkRight: 0.9479 @f160 (median 0.5967)
- eyeBlinkLeft: 0.9372 @f164 (median 0.44)
- browDownLeft: 0.9299 @f161 (median 0.1998)
- browDownRight: 0.9294 @f161 (median 0.4362)
- mouthSmileLeft: 0.9142 @f165 (median 0.0584)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=5433, median 0.3181, IQR 0.2513 (79.0% of median), std 0.1882 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=5431, median 0.2264, IQR 0.2083 (92.01% of median), std 0.1553 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=5435, median 0.3292, IQR 0.2556 (77.64% of median), std 0.184 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=5435, median 0.3194, IQR 0.2555 (79.99% of median), std 0.1808 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v459_overlay.mp4` + peak stills at frames [64, 160, 575, 2301, 3452, 5695].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
