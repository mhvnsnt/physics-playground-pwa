# Video 456 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/189nErh5Pk/
- Canonical: https://www.facebook.com/reel/1083020301008052/
- Owner (yt-dlp resolve): Chimocurves

## Download (pinned route)
- File: `v456.mp4` — 5159963 B, h264, 720x1280, 30.0 fps, 31.867 s, SHA-256 `90889fba54b4bdad88f786110759aa2e971b0f50ed89be1c6feea748988d58e0`.
- Tracking source: `v456.mp4` (original is H.264, tracked directly)

## Content
- FEMALE-led GROUP, gym, lead subject (grey top, blue patterned leggings) back-to-camera standing/talking; two other women nearby (one in black, one in dark blue leggings); tracker is lead-subject-only, face NOT VISIBLE.
- Segments: 0–955: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).
- Face detected 1/956 (single frame f0 only) — NO face peaks are quoted; face is NOT VISIBLE (back-to-camera) for the whole clip. Body pose only; hands 174/956. Mask-width IQR is stance/weight-shift movement, proxy only, never tissue.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.

## Tracks
- Pose, 33 landmarks: **954/956**
- Face mesh, 478 landmarks: **1/956**; face blendshapes, 52 categories: **1/956**
- Eyes/lips derived table: **1/956**
- Hands, 2x21: **174/956** (146 one-hand, 28 two-hand)
- Silhouette + body parameters: 956 rows; silhouette-detected frames: 956/956

## Face peaks
- NOT QUOTED: face detected only 1/956 frames — no clip-wide face peaks exist.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=954, median 0.5458, IQR 0.0805 (14.75% of median), std 0.0991 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=954, median 0.5625, IQR 0.1014 (18.03% of median), std 0.1024 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=954, median 0.5389, IQR 0.0667 (12.38% of median), std 0.0903 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=954, median 0.5444, IQR 0.0736 (13.52% of median), std 0.0891 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v456_overlay.mp4` + peak stills at frames [0, 239, 478, 717, 955].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
