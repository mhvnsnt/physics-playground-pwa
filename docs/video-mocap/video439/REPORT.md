# Video 439 — prostate-play — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `omviehe128e` (rerun/dedup key; full page URL not printed in reports).
- Page title: 1st Time Hands-free Prostate Milking with 4 Cumshots (Full Version)
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 30 s, 2934924 B, SHA-256 `f345ee15b960a84e…` (full hash in SOURCE.json).
- Segment tracked: 5.0–25.0 s of the full video, continuous take per scene-cut check (1 cuts inside segment).

## Tracking
- File: `v439_seg.mp4` — H.264, 854x480, 30.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **298/300**
- Face mesh, 478 landmarks: **8/300**; face blendshapes, 52 categories: **8/300**
- Eyes/lips derived table: **8/300**
- Hands, 2x21: **185/300 (152 one-hand, 33 two-hand)**
- Silhouette + body parameters: 300 rows; silhouette-detected frames: 300/300
- Landmark visibility (median): {"l_hip": 0.993, "r_hip": 0.987, "l_shoulder": 1.0, "r_shoulder": 0.996, "l_knee": 0.897, "r_knee": 0.712}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)
- jawOpen: 0.9594 @f4 (median 0.0463)
- eyeBlinkRight: 0.8493 @f7 (median 0.0819)
- eyeLookUpRight: 0.8421 @f6 (median 0.0181)
- mouthPucker: 0.6893 @f6 (median 0.1032)
- eyeLookUpLeft: 0.6857 @f6 (median 0.0525)
- browDownLeft: 0.5344 @f2 (median 0.2614)
- mouthFunnel: 0.4805 @f2 (median 0.1658)
- browDownRight: 0.3957 @f2 (median 0.1276)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 291, "median": 0.7717, "iqr": 0.3267, "std": 0.149, "iqr_pct_of_median": 42.34, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 298, "median": 0.7119, "iqr": 0.4204, "std": 0.1933, "iqr_pct_of_median": 59.05, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 298, "median": 0.7752, "iqr": 0.233, "std": 0.1308, "iqr_pct_of_median": 30.06, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 298, "median": 0.7752, "iqr": 0.267, "std": 0.1686, "iqr_pct_of_median": 34.44, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 291, "median": 0.8494, "iqr": 0.3169, "std": 0.1525, "iqr_pct_of_median": 37.31, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 298, "mean": 0.6866}, "waist_width_mask_norm": {"n": 298, "mean": 0.7143}, "hip_width_mask_norm": {"n": 291, "mean": 0.7099}}

## Overlay
- `overlays/v439_overlay.mp4` + peak stills at frames [1, 3, 4, 5, 6, 150].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
