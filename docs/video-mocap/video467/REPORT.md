# Video 467 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1BJBrTZW4H/
- Canonical: https://www.facebook.com/reel/1865689641073547/
- Owner (yt-dlp resolve): Christine Thornton

## Download (pinned route)
- File: `v467.mp4` — 8723687 B, av1, 1440x2560, 30 fps, 13.733 s, SHA-256 `f5f9caf25f01d9fd91b8bff48189a0f6049e0a7b61339d152c331c8a97318d87`.
- Tracking source: `v467_h264.mp4` (H.264 working copy, 412 frames verified equal to source; original AV1 retained untouched — OpenCV reads 0 frames from AV1 on this VM).

## Content
- FEMALE single-subject, outdoors on a paved walkway with grass and trees, long blonde hair, tattoos on arms/chest, brown t-shirt + blue jeans — walks toward the camera talking to it, points at the camera, holds a black mug, turns to show side/back and pose, ends close to camera.
- Segments: 0–411: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).
- Walk-to-camera + talking performance, one continuous take, no cuts. Face lock-on FAILED the first-second check (0/30 opening vs 24 expected) and was re-tracked with the backward warm-start (seed f60): opening face recovered 0→30/30, clip face 330→360/412, lock-on now PASS both channels. Opening hands stayed 0/30 — genuinely not visible while she is far away. Face peaks are the strongest of the batch so far: pucker 0.9986 @f82, jawOpen 0.9149 @f73. Body-regions pass found one oscillation burst (breast/chest cy, ~2.4 Hz, peak f84–87) — walking/talking bounce, reported as a 2D proxy only.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: face FLAGGED 0/30 opening → re-tracked backward warm-start (seed f60), face 0→30/30 opening, 330→360/412 clip; pose PASS 30/30; opening hands 0/30 genuinely not visible. Lock-on now PASS both channels. Originals kept as *.pre-lockon.

## Tracks
- Pose, 33 landmarks: **381/412**
- Face mesh, 478 landmarks: **360/412**; face blendshapes, 52 categories: **360/412**
- Eyes/lips derived table: **360/412**
- Hands, 2x21: **93/412** (67 one-hand, 26 two-hand)
- Silhouette + body parameters: 412 rows; silhouette-detected frames: 412/412

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)
- mouthPucker: 0.9986 @f82 (median 0.0308)
- browInnerUp: 0.9423 @f326 (median 0.1666)
- jawOpen: 0.9149 @f73 (median 0.3412)
- mouthSmileRight: 0.8052 @f210 (median 0.0007)
- eyeBlinkLeft: 0.7884 @f212 (median 0.1104)
- eyeBlinkRight: 0.7615 @f376 (median 0.0876)
- eyeLookUpLeft: 0.7518 @f278 (median 0.0163)
- mouthSmileLeft: 0.6834 @f210 (median 0.0008)

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: front 368, side 13, unknown 31 of 412 frames.
- Chest/breast L/R: 381/412. Hips L/R: 362/412. Mons: 334/412 flagged visible (clothed silhouette proxy).
- Buttocks: 0/412 — NOT VISIBLE (recorded, never inferred). Cleavage: 0/412 — NOT VISIBLE.
- Oscillation: 1 burst (breast_L_cy, breast_R_cy, chest_cy; dominant ~2.41 Hz; peak f84–87, peak disp ~0.038) — walking/talking bounce proxy, never tissue displacement.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=350, median 0.6014, IQR 0.4632 (77.02% of median), std 0.2486 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = walking toward camera (scale change), not jiggle.
- shoulder_width_mask_norm: n=381, median 0.6042, IQR 0.2687 (44.47% of median), std 0.1927 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = walking toward camera (scale change), not jiggle.
- waist_width_mask_norm: n=371, median 0.6181, IQR 0.4368 (70.67% of median), std 0.2475 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = walking toward camera (scale change), not jiggle.
- chest_width_mask_norm: n=374, median 0.6875, IQR 0.4153 (60.41% of median), std 0.2464 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = walking toward camera (scale change), not jiggle.

## Overlay
- `overlays/v467_overlay.mp4` + peak stills at frames [0, 73, 82, 210, 326].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
