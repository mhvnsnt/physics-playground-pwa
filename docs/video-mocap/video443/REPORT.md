# Video 443 — feet-foot-worship — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `ouapvub25f1` (rerun/dedup key; full page URL not printed in reports).
- Page title: Alt Goth Princess Goddess Makes Bi Boy Worship Her Divine Feet & Gulp Cock - Extreme Oral & Foot Fetish Domination
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 623 s, 36894239 B, SHA-256 `72f78256706e0309…` (full hash in SOURCE.json).
- Segment tracked: 120.0–140.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v443_seg.mp4` — H.264, 640x360, 25.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).

## Tracks
- Pose, 33 landmarks: **250/250**
- Face mesh, 478 landmarks: **132/250**; face blendshapes, 52 categories: **132/250**
- Eyes/lips derived table: **132/250**
- Hands, 2x21: **193/250 (156 one-hand, 37 two-hand)**
- Silhouette + body parameters: 250 rows; silhouette-detected frames: 250/250
- Landmark visibility (median): {"l_hip": 0.047, "r_hip": 0.109, "l_shoulder": 0.981, "r_shoulder": 0.998, "l_knee": 0.083, "r_knee": 0.067}
- Hip landmarks are EXTRAPOLATED in this crop (median hip visibility 0.047) — no hip/body track is claimed from them.

## Face peaks (blendshape maxima, frame = segment frame)
- mouthPucker: 0.9964 @f94 (median 0.1523)
- eyeLookUpLeft: 0.9474 @f32 (median 0.0153)
- browDownLeft: 0.9073 @f37 (median 0.0491)
- browDownRight: 0.8994 @f37 (median 0.0607)
- eyeBlinkLeft: 0.8624 @f80 (median 0.5886)
- eyeBlinkRight: 0.8597 @f114 (median 0.5029)
- jawOpen: 0.5435 @f29 (median 0.0045)
- eyeLookUpRight: 0.4521 @f32 (median 0.023)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- {"shoulder_width_mask_norm": {"n": 249, "median": 0.5484, "iqr": 0.2297, "std": 0.176, "iqr_pct_of_median": 41.89, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 15, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE \u2014 too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 25, "mean": 0.5303}, "waist_width_mask_norm": {"n": 23, "mean": 0.5644}, "hip_width_mask_norm": {"n": 13, "mean": 0.6462}}

## Overlay
- `overlays/v443_overlay.mp4` + peak stills at frames [26, 29, 54, 80, 94, 125].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
