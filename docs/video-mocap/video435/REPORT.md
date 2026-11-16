# Video 435 — creampie — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `upuadbb16e7` (rerun/dedup key; full page URL not printed in reports).
- Page title: BEST CREAMPIE MOMENTS
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 384 s, 20927914 B, SHA-256 `cdc00fe1a77eee0b…` (full hash in SOURCE.json).
- Segment tracked: 340.0–360.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v435_seg.mp4` — H.264, 640x360, 25.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **250/250**
- Face mesh, 478 landmarks: **0/250**; face blendshapes, 52 categories: **0/250**
- Eyes/lips derived table: **0/250**
- Hands, 2x21: **45/250 (27 one-hand, 18 two-hand)**
- Silhouette + body parameters: 250 rows; silhouette-detected frames: 250/250
- Landmark visibility (median): {"l_hip": 0.981, "r_hip": 0.985, "l_shoulder": 0.995, "r_shoulder": 0.999, "l_knee": 0.072, "r_knee": 0.465}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 246, "median": 0.7578, "iqr": 0.1093, "std": 0.1835, "iqr_pct_of_median": 14.42, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 244, "median": 0.4828, "iqr": 0.1235, "std": 0.1816, "iqr_pct_of_median": 25.58, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 245, "median": 0.4828, "iqr": 0.1047, "std": 0.1802, "iqr_pct_of_median": 21.69, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 245, "median": 0.4906, "iqr": 0.1141, "std": 0.1823, "iqr_pct_of_median": 23.26, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 246, "median": 0.77, "iqr": 0.0351, "std": 0.0715, "iqr_pct_of_median": 4.56, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 245, "mean": 0.5346}, "waist_width_mask_norm": {"n": 245, "mean": 0.536}, "hip_width_mask_norm": {"n": 246, "mean": 0.7064}}

## Overlay
- `overlays/v435_overlay.mp4` + peak stills at frames [125].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
