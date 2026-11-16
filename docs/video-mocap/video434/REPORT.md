# Video 434 — deepthroat — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `opvekdo01d7` (rerun/dedup key; full page URL not printed in reports).
- Page title: Deepthroat facefuck
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 1037 s, 104503005 B, SHA-256 `f185f81f4649ab22…` (full hash in SOURCE.json).
- Segment tracked: 200.0–220.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v434_seg.mp4` — H.264, 854x480, 25.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **250/250**
- Face mesh, 478 landmarks: **140/250**; face blendshapes, 52 categories: **140/250**
- Eyes/lips derived table: **140/250**
- Hands, 2x21: **31/250 (30 one-hand, 1 two-hand)**
- Silhouette + body parameters: 250 rows; silhouette-detected frames: 250/250
- Landmark visibility (median): {"l_hip": 0.014, "r_hip": 0.05, "l_shoulder": 0.9, "r_shoulder": 0.983, "l_knee": 0.122, "r_knee": 0.057}
- Hip landmarks are EXTRAPOLATED in this crop (median hip visibility 0.014) — no hip/body track is claimed from them.

## Face peaks (blendshape maxima, frame = segment frame)
- browInnerUp: 0.9813 @f115 (median 0.4847)
- mouthPucker: 0.9736 @f123 (median 0.1176)
- eyeLookUpRight: 0.831 @f122 (median 0.0627)
- eyeBlinkLeft: 0.809 @f2 (median 0.5993)
- eyeBlinkRight: 0.4178 @f1 (median 0.2392)
- eyeLookUpLeft: 0.39 @f122 (median 0.0068)
- mouthFunnel: 0.3821 @f17 (median 0.0617)
- mouthSmileLeft: 0.3128 @f87 (median 0.0084)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"shoulder_width_mask_norm": {"n": 249, "median": 0.8489, "iqr": 0.1967, "std": 0.1165, "iqr_pct_of_median": 23.17, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {}

## Overlay
- `overlays/v434_overlay.mp4` + peak stills at frames [2, 68, 87, 115, 123, 125].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
