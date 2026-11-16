# Video 444 — lactation — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `oltpolb7d55` (rerun/dedup key; full page URL not printed in reports).
- Page title: Lactating Step Mom Gives You Her Milk ~ Red Eviee ~ Household Fantasy ~ Scott Stark
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 1666 s, 164951321 B, SHA-256 `ffe2e20211f51a73…` (full hash in SOURCE.json).
- Segment tracked: 160.0–180.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v444_seg.mp4` — H.264, 854x480, 29.97002997002997 fps, 20.02 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **257/300**
- Face mesh, 478 landmarks: **108/300**; face blendshapes, 52 categories: **108/300**
- Eyes/lips derived table: **108/300**
- Hands, 2x21: **236/300 (179 one-hand, 57 two-hand)**
- Silhouette + body parameters: 300 rows; silhouette-detected frames: 300/300
- Landmark visibility (median): {"l_hip": 0.991, "r_hip": 0.987, "l_shoulder": 0.998, "r_shoulder": 0.996, "l_knee": 0.634, "r_knee": 0.605}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)
- mouthSmileLeft: 0.94 @f67 (median 0.8367)
- mouthSmileRight: 0.9298 @f77 (median 0.7962)
- eyeBlinkLeft: 0.4362 @f106 (median 0.073)
- eyeLookUpRight: 0.3296 @f12 (median 0.0598)
- eyeBlinkRight: 0.2789 @f106 (median 0.0193)
- eyeLookUpLeft: 0.1826 @f11 (median 0.0603)
- browInnerUp: 0.167 @f52 (median 0.0369)
- browDownRight: 0.1406 @f106 (median 0.0098)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 252, "median": 0.281, "iqr": 0.1311, "std": 0.1455, "iqr_pct_of_median": 46.65, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 257, "median": 0.4016, "iqr": 0.0691, "std": 0.1072, "iqr_pct_of_median": 17.21, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 255, "median": 0.2822, "iqr": 0.1159, "std": 0.0848, "iqr_pct_of_median": 41.07, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 256, "median": 0.2927, "iqr": 0.1381, "std": 0.107, "iqr_pct_of_median": 47.18, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 252, "median": 0.6452, "iqr": 0.5661, "std": 0.272, "iqr_pct_of_median": 87.74, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 256, "mean": 0.343}, "waist_width_mask_norm": {"n": 255, "mean": 0.3192}, "hip_width_mask_norm": {"n": 252, "mean": 0.3417}}

## Overlay
- `overlays/v444_overlay.mp4` + peak stills at frames [8, 52, 65, 67, 106, 150].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
