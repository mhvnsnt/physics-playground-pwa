# Video 441 — bondage-restraint — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `kfeiacdbc8e` (rerun/dedup key; full page URL not printed in reports).
- Page title: Gorgeous 18 yr old slut whining, while she dominated by Zenza. Part 3. Hot, and painful bondage sex, with big fat dick int the young slut.
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 1210 s, 66286788 B, SHA-256 `ef245cd13521f72b…` (full hash in SOURCE.json).
- Segment tracked: 600.0–620.0 s of the full video, continuous take per scene-cut check (1 cuts inside segment).

## Tracking
- File: `v441_seg.mp4` — H.264, 640x360, 29.97002997002997 fps, 20.02 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **294/300**
- Face mesh, 478 landmarks: **66/300**; face blendshapes, 52 categories: **66/300**
- Eyes/lips derived table: **66/300**
- Hands, 2x21: **275/300 (198 one-hand, 77 two-hand)**
- Silhouette + body parameters: 300 rows; silhouette-detected frames: 300/300
- Landmark visibility (median): {"l_hip": 0.624, "r_hip": 0.66, "l_shoulder": 0.999, "r_shoulder": 0.994, "l_knee": 0.23, "r_knee": 0.183}
- Hip landmarks in-frame (median visibility >= 0.5).

## Face peaks (blendshape maxima, frame = segment frame)
- mouthPucker: 0.9951 @f21 (median 0.8959)
- eyeBlinkLeft: 0.9054 @f31 (median 0.4548)
- eyeBlinkRight: 0.8308 @f2 (median 0.3229)
- eyeLookUpRight: 0.8093 @f36 (median 0.2956)
- eyeLookUpLeft: 0.8083 @f43 (median 0.0525)
- mouthSmileLeft: 0.6279 @f8 (median 0.0)
- mouthSmileRight: 0.5871 @f8 (median 0.0)
- browInnerUp: 0.5716 @f13 (median 0.1026)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"hip_width_mask_norm": {"n": 146, "median": 0.5516, "iqr": 0.2703, "std": 0.1508, "iqr_pct_of_median": 49.0, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 294, "median": 0.5062, "iqr": 0.3906, "std": 0.2275, "iqr_pct_of_median": 77.16, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 160, "median": 0.55, "iqr": 0.2719, "std": 0.138, "iqr_pct_of_median": 49.44, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 160, "median": 0.5469, "iqr": 0.2765, "std": 0.1411, "iqr_pct_of_median": 50.56, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 146, "median": 0.7228, "iqr": 0.1706, "std": 0.1301, "iqr_pct_of_median": 23.6, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 160, "mean": 0.5477}, "waist_width_mask_norm": {"n": 160, "mean": 0.5542}, "hip_width_mask_norm": {"n": 146, "mean": 0.5725}}

## Overlay
- `overlays/v441_overlay.mp4` + peak stills at frames [8, 13, 21, 31, 54, 150].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
