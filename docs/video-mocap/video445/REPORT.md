# Video 445 — pregnant — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `kfofcvoac70` (rerun/dedup key; full page URL not printed in reports).
- Page title: 9 Month Pregnant Cowgirl Fucked HARD and Filled
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 611 s, 33474907 B, SHA-256 `b1ba15fe93031536…` (full hash in SOURCE.json).
- Segment tracked: 300.0–320.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v445_seg.mp4` — H.264, 360x640, 25.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **250/250**
- Face mesh, 478 landmarks: **60/250**; face blendshapes, 52 categories: **60/250**
- Eyes/lips derived table: **60/250**
- Hands, 2x21: **60/250 (57 one-hand, 3 two-hand)**
- Silhouette + body parameters: 250 rows; silhouette-detected frames: 250/250
- Landmark visibility (median): {"l_hip": 0.991, "r_hip": 0.989, "l_shoulder": 0.994, "r_shoulder": 0.998, "l_knee": 0.881, "r_knee": 0.903}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)
- mouthPucker: 0.9252 @f3 (median 0.1987)
- browDownLeft: 0.8306 @f50 (median 0.2858)
- browDownRight: 0.7341 @f33 (median 0.3277)
- eyeBlinkLeft: 0.6658 @f57 (median 0.3566)
- eyeBlinkRight: 0.626 @f17 (median 0.293)
- eyeLookUpLeft: 0.5869 @f2 (median 0.0183)
- eyeLookUpRight: 0.4415 @f2 (median 0.0144)
- jawOpen: 0.2701 @f1 (median 0.0379)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 250, "median": 0.8917, "iqr": 0.1222, "std": 0.0721, "iqr_pct_of_median": 13.7, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 250, "median": 0.525, "iqr": 0.1584, "std": 0.0923, "iqr_pct_of_median": 30.17, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 250, "median": 0.7472, "iqr": 0.1111, "std": 0.1308, "iqr_pct_of_median": 14.87, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 250, "median": 0.5833, "iqr": 0.3472, "std": 0.1869, "iqr_pct_of_median": 59.52, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 250, "median": 0.6689, "iqr": 0.0452, "std": 0.0306, "iqr_pct_of_median": 6.76, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 250, "mean": 0.642}, "waist_width_mask_norm": {"n": 250, "mean": 0.7447}, "hip_width_mask_norm": {"n": 250, "mean": 0.9068}}

## Overlay
- `overlays/v445_overlay.mp4` + peak stills at frames [1, 3, 25, 40, 57, 125].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
