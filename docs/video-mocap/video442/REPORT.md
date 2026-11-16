# Video 442 — impact-play-spanking — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `omhuede3bc6` (rerun/dedup key; full page URL not printed in reports).
- Page title: A nerdy slut gets spanked by a muscular guy until her ass burns red and gets fucked hard - Goddess Artemis
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 636 s, 67794868 B, SHA-256 `4fd1b8d446289d99…` (full hash in SOURCE.json).
- Segment tracked: 565.0–585.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v442_seg.mp4` — H.264, 854x480, 30.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **283/285**
- Face mesh, 478 landmarks: **0/285**; face blendshapes, 52 categories: **0/285**
- Eyes/lips derived table: **0/285**
- Hands, 2x21: **246/285 (207 one-hand, 39 two-hand)**
- Silhouette + body parameters: 285 rows; silhouette-detected frames: 285/285
- Landmark visibility (median): {"l_hip": 1.0, "r_hip": 1.0, "l_shoulder": 1.0, "r_shoulder": 1.0, "l_knee": 0.982, "r_knee": 0.572}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 283, "median": 0.3091, "iqr": 0.2131, "std": 0.1686, "iqr_pct_of_median": 68.94, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 283, "median": 0.1944, "iqr": 0.1557, "std": 0.1439, "iqr_pct_of_median": 80.09, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 283, "median": 0.24, "iqr": 0.2189, "std": 0.1416, "iqr_pct_of_median": 91.21, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 283, "median": 0.2295, "iqr": 0.1944, "std": 0.1437, "iqr_pct_of_median": 84.71, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 283, "median": 0.6843, "iqr": 0.0788, "std": 0.0579, "iqr_pct_of_median": 11.52, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 283, "mean": 0.2841}, "waist_width_mask_norm": {"n": 283, "mean": 0.2899}, "hip_width_mask_norm": {"n": 283, "mean": 0.37}}

## Overlay
- `overlays/v442_overlay.mp4` + peak stills at frames [142].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
