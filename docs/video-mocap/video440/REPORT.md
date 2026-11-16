# Video 440 — sounding — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `kdbhufo6ef7` (rerun/dedup key; full page URL not printed in reports).
- Page title: Stepmom urethra vibes sounding extreme insertion handjob
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 341 s, 18660668 B, SHA-256 `1ca013da2ce80d24…` (full hash in SOURCE.json).
- Segment tracked: 200.0–220.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v440_seg.mp4` — H.264, 640x360, 30.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **87/300**
- Face mesh, 478 landmarks: **0/300**; face blendshapes, 52 categories: **0/300**
- Eyes/lips derived table: **0/300**
- Hands, 2x21: **300/300 (96 one-hand, 204 two-hand)**
- Silhouette + body parameters: 300 rows; silhouette-detected frames: 300/300
- Landmark visibility (median): {"l_hip": 0.99, "r_hip": 0.994, "l_shoulder": 0.995, "r_shoulder": 0.994, "l_knee": 0.553, "r_knee": 0.633}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 83, "median": 0.7922, "iqr": 0.111, "std": 0.1029, "iqr_pct_of_median": 14.01, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 87, "median": 0.8078, "iqr": 0.1484, "std": 0.0972, "iqr_pct_of_median": 18.37, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 87, "median": 0.7422, "iqr": 0.3047, "std": 0.1334, "iqr_pct_of_median": 41.05, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 87, "median": 0.7688, "iqr": 0.3282, "std": 0.1513, "iqr_pct_of_median": 42.69, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 82, "median": 0.7184, "iqr": 0.1948, "std": 0.1352, "iqr_pct_of_median": 27.12, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 87, "mean": 0.7875}, "waist_width_mask_norm": {"n": 87, "mean": 0.764}, "hip_width_mask_norm": {"n": 83, "mean": 0.7776}}

## Overlay
- `overlays/v440_overlay.mp4` + peak stills at frames [150].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
