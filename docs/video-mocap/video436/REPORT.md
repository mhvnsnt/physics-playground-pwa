# Video 436 — bukkake — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `ooudulha58e` (rerun/dedup key; full page URL not printed in reports).
- Page title: Bukkake Amateur I empty the balls of 13 strangers and my cuckold films me
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 444 s, 89419108 B, SHA-256 `d62171e70e46bc08…` (full hash in SOURCE.json).
- Segment tracked: 210.0–230.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v436_seg.mp4` — H.264, 1280x720, 30.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **225/300**
- Face mesh, 478 landmarks: **0/300**; face blendshapes, 52 categories: **0/300**
- Eyes/lips derived table: **0/300**
- Hands, 2x21: **39/300 (39 one-hand, 0 two-hand)**
- Silhouette + body parameters: 300 rows; silhouette-detected frames: 229/300
- Landmark visibility (median): {"l_hip": 0.999, "r_hip": 0.999, "l_shoulder": 0.998, "r_shoulder": 0.999, "l_knee": 0.765, "r_knee": 0.809}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 119, "median": 0.2969, "iqr": 0.2203, "std": 0.1712, "iqr_pct_of_median": 74.2, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 113, "median": 0.6195, "iqr": 0.125, "std": 0.189, "iqr_pct_of_median": 20.18, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 118, "median": 0.3469, "iqr": 0.3742, "std": 0.1988, "iqr_pct_of_median": 107.87, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 115, "median": 0.5781, "iqr": 0.3305, "std": 0.2082, "iqr_pct_of_median": 57.17, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 225, "median": 0.4209, "iqr": 0.0696, "std": 0.0892, "iqr_pct_of_median": 16.54, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 115, "mean": 0.4725}, "waist_width_mask_norm": {"n": 118, "mean": 0.3934}, "hip_width_mask_norm": {"n": 119, "mean": 0.3208}}

## Overlay
- `overlays/v436_overlay.mp4` + peak stills at frames [150].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
