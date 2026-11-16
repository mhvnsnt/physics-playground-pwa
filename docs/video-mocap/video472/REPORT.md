# Video 472 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1J29TsB1Ws/
- Canonical: https://www.facebook.com/reel/1094966643265902/
- Owner (yt-dlp resolve): pleasuringnun69

## Download (pinned route)
- File: `v472.mp4` — 2243461 B, h264, 720x1280, 30.0 fps, 10.728 s, SHA-256 `e1df1e5d5f2491d14d3eedf7c2f8f8eeeea092f9937a7c15497daf0fa65836be`.
- Tracking source: `v472.mp4`.

## Content
- FEMALE single-subject, indoors in a bedroom — dances to camera for the full take, on-screen text "im a old school jiggalator"; patterned romper + dark tights, pink bedspread behind, plush toys on the bed.
- One continuous take, no cuts. Face mesh 0/316 — the tracker never locked: motion blur + dim ceiling light + face often turned/down. The face IS visible in stills (e.g. f157, hand to forehead) but no face data was tracked; recorded as a tracker miss, never filled. Pose is the reliable channel here (316/316). Body-regions pass found ZERO oscillation bursts by the module burst rule (dominant FFT ~2.75 Hz on the vertical channels, amp_norm ~0.005 — small); the dance reads as hip/butt jiggle in the video but the module records no burst — proxy only, never claimed as tissue displacement.

## Segments (1; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x fps; labels from viewed boundary frames)
- f0–315 (0.0–10.5 s): FEMALE single-subject, indoors in a bedroom — dances to camera, on-screen text "im a old school jiggalator"; patterned romper + dark tights, pink bedspread behind.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: PASS both channels — pose 30/30 opening (clip 316/316), face 0/30 opening with clip 0/316 (expected 0.0, drop 0.0). Face never detected anywhere in the clip; genuinely a tracker miss (motion blur + dim light), not a lock-on failure.

## Tracks
- Pose, 33 landmarks: **316/316**
- Face mesh, 478 landmarks: **0/316**; face blendshapes, 52 categories: **0/316**
- Eyes/lips derived table: **0/316**
- Hands, 2x21: **92/316** (73 one-hand, 19 two-hand)
- Silhouette + body parameters: 316 rows; silhouette-detected frames: 316/316

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)
- NONE — face mesh never detected in this clip, so no blendshape maxima exist. Recorded, never filled.

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: front 316/316 (no back view anywhere).
- Breast region: 316/316 flagged visible (clothed — patterned romper; silhouette proxy, never bare anatomy under clothing). Hips: 316/316. Mons: 316/316 flagged visible (clothed silhouette proxy — romper + tights).
- Buttocks: 0/316 — NOT VISIBLE (front view only; recorded, never inferred). Cleavage: 0/316 — module flag never fired (cleavage_gap_px blank on all frames); recorded as the module reports it, never inferred.
- Oscillation: ZERO bursts in the single segment by the module burst rule — dance movement, no jiggle proxy burst.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=316, median 0.4222, IQR 0.0334 (7.91% of median), std 0.028 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=316, median 0.375, IQR 0.0722 (19.25% of median), std 0.0681 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=316, median 0.4, IQR 0.0625 (15.62% of median), std 0.0565 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=316, median 0.4611, IQR 0.0848 (18.39% of median), std 0.0599 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v472_overlay.mp4` + peak stills at frames [0, 78, 157, 236, 311].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
