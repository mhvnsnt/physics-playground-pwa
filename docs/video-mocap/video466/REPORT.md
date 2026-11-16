# Video 466 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/17va5joMvj/
- Canonical: https://www.facebook.com/reel/1805475647901792/
- Owner (yt-dlp resolve): IamSugar

## Download (pinned route)
- File: `v466.mp4` — 4696365 B, av1, 1080x1920, 30 fps, 18.667 s, SHA-256 `dafbf1bc94bcc5efa4d66a148af053da8f2a658bb1c3f3d4902a43650d62c7f5`.
- Tracking source: `v466_h264.mp4` (H.264 working copy, 560 frames verified equal to source; original AV1 retained untouched — OpenCV reads 0 frames from AV1 on this VM).

## Content
- FEMALE single-subject, indoors on a pink yoga mat, side profile to camera, black sleeveless top + grey shorts, braided hair — floor stretch routine: prone frog stretch, extended reach, then up to a kneeling cobra / upward stretch.
- Segments: 0–559: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).
- Floor stretch performance, one continuous take, no cuts. Face NEVER tracked (0/560) — she is in side profile with her head down / turned away and hair over the face; the face is visible in profile to a human viewer in the check frames but MediaPipe never locked on, so no face numbers exist for this clip and none were filled in. Pose is a full track (560/560). Mask-width IQRs are large (47–99% of median) because she moves through very different stretch shapes — that is pose-change movement, NOT jiggle; the body-regions pass found zero oscillation bursts.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: pose PASS 30/30 opening, face PASS 0/30 (clip-wide face detection is 0, so no drop; no re-track). Face genuinely not detected anywhere in this clip.

## Tracks
- Pose, 33 landmarks: **560/560**
- Face mesh, 478 landmarks: **0/560**; face blendshapes, 52 categories: **0/560**
- Eyes/lips derived table: **0/560**
- Hands, 2x21: **479/560** (473 one-hand, 6 two-hand)
- Silhouette + body parameters: 560 rows; silhouette-detected frames: 560/560

## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)
- NONE — face never detected (0/560). No face peaks exist for this clip.

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: side, all 560 frames. Torso lean ~-100 deg (prone/horizontal floor work).
- Chest/breast L/R: 419/560 (74.8%) — visible when the torso is raised; not visible in the deep prone frames.
- Hips L/R: 419/413 of 560.
- Buttocks: 0/560 — NOT VISIBLE (side profile, no lobe separation; recorded, never inferred).
- Cleavage: 0/560 — NOT VISIBLE.
- Mons: NOT VISIBLE (module flag 0 on all rows; coordinates present on 73 rows are not treated as measurements).
- Oscillation: ZERO bursts. Amplitudes tiny (breast cy amp 0.0005–0.001, cx amp 0.004–0.006) — slow stretch movement, not jiggle.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=560, median 0.4167, IQR 0.1953 (46.87% of median), std 0.1041 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = changing stretch shapes, not jiggle.
- shoulder_width_mask_norm: n=560, median 0.3426, IQR 0.3398 (99.18% of median), std 0.1818 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = changing stretch shapes, not jiggle.
- waist_width_mask_norm: n=560, median 0.3898, IQR 0.2713 (69.6% of median), std 0.1431 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = changing stretch shapes, not jiggle.
- chest_width_mask_norm: n=560, median 0.3741, IQR 0.288 (76.98% of median), std 0.156 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = changing stretch shapes, not jiggle.

## Overlay
- `overlays/v466_overlay.mp4` + stills at frames [0, 139, 279, 419, 553] (pose skeleton + hands; no face mesh — face never detected).
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
