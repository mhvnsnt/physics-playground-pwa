# Video 438 — pegging — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `oommfdp25d0` (rerun/dedup key; full page URL not printed in reports).
- Page title: Sexy pegging!
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 1081 s, 109409445 B, SHA-256 `8843ace8a73402c6…` (full hash in SOURCE.json).
- Segment tracked: 540.0–560.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v438_seg.mp4` — H.264, 854x480, 25.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **250/250**
- Face mesh, 478 landmarks: **0/250**; face blendshapes, 52 categories: **0/250**
- Eyes/lips derived table: **0/250**
- Hands, 2x21: **160/250 (159 one-hand, 1 two-hand)**
- Silhouette + body parameters: 250 rows; silhouette-detected frames: 250/250
- Landmark visibility (median): {"l_hip": 1.0, "r_hip": 1.0, "l_shoulder": 1.0, "r_shoulder": 0.999, "l_knee": 0.977, "r_knee": 0.366}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 250, "median": 0.9988, "iqr": 0.0035, "std": 0.0126, "iqr_pct_of_median": 0.35, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 250, "median": 0.9696, "iqr": 0.0082, "std": 0.0129, "iqr_pct_of_median": 0.85, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 250, "median": 0.9988, "iqr": 0.0035, "std": 0.0043, "iqr_pct_of_median": 0.35, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 250, "median": 0.9988, "iqr": 0.0047, "std": 0.005, "iqr_pct_of_median": 0.47, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 250, "median": 0.5787, "iqr": 0.0259, "std": 0.0169, "iqr_pct_of_median": 4.48, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 250, "mean": 0.9951}, "waist_width_mask_norm": {"n": 250, "mean": 0.9961}, "hip_width_mask_norm": {"n": 250, "mean": 0.9952}}

## Overlay
- `overlays/v438_overlay.mp4` + peak stills at frames [125].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
