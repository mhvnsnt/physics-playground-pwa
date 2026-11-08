# Video 437 — rimming-anilingus — REPORT

## Source
- Source kind: XVideos public free video page (public free video page; URL from the site's own search page, not guessed).
- Video-page ID: `omdpffcea41` (rerun/dedup key; full page URL not printed in reports).
- Page title: Insanely good threesome with WILD girls squirting rimming fisting having fast rough hard sex - Fake Hostel
- Uploader/channel (source only, NOT a performer attribution): None
- Full video: 945 s, 93336203 B, SHA-256 `e0254245c311f56d…` (full hash in SOURCE.json).
- Segment tracked: 370.0–390.0 s of the full video, continuous take per scene-cut check (0 cuts inside segment).

## Tracking
- File: `v437_seg.mp4` — H.264, 854x480, 25.0 fps, 20.0 s.
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).
- **RE-TRACK 2026-11-05 (fix, script `track437_fix.py`, selection log `selection_log.json`):** pose run with `num_poses=2` and LEAD-SUBJECT-ONLY selection — per frame, the pose whose nose is nearest the face-mesh nose tip (face anchor) or, when no face is detected, the last accepted pose nose; accepted only if nose distance < 0.35 normalised, with hip-centre distance to the previous accepted pose as tiebreak. A candidate failing the guard is recorded undetected, never written as the lead. Face/hands/segmentation settings unchanged. Original CSVs kept as `*.csv.pre-fix`; original overlay kept as `overlays/v437_overlay.mp4.pre-fix`.

## Re-track diagnosis (what was wrong, measured)
- **Pose swap, segment frames 194–232 (original run):** the 1-pose tracker drifted onto the male subject after the camera zoomed in (frames 182–192 lose pose entirely in both runs — the zoom breaks tracking). In the original CSVs the pose nose sat at x 0.11–0.44 (the man's head) while the face mesh stayed on the woman (nose x 0.67–0.69): face-vs-pose nose distance 0.27–0.56 on 15 face-detected rows, plus pose-nose jumps of 0.47 @f220 and 0.33 @f306. The coverage counts (242/250) hid this — the rows were "detected" but on the wrong person.
- **Fix result:** in the re-track the swap window is clean — pose nose (0.68–0.72, 0.19–0.26) on the woman for every detected row f196–232, face-vs-pose nose distance > 0.15 on **zero** rows, pose-nose jumps > 0.25 on **zero** rows. Face/blendshape/eyes-lips/hands CSVs are byte-identical to the original run (0 cell diffs), so the face peaks below stand unchanged.
- **Still unreliable — scrunched body, segment frames 164–172 (5 rows):** the pose model itself fails on the extreme folded posture during the reframe: torso length (shoulder-mid to hip-mid) 0.12–0.13 vs 0.33–0.59 everywhere else — the hips are misplaced up near the shoulders. Nose is correct but the lower body is wrong; verified by viewing still f0172. These 5 rows must NOT be used for retarget. (The original run had the same failure at f170–172.)
- **Pose gaps (10 rows, undetected):** f178–192 camera-zoom dropout (no pose returned; original also lost f182–192), f194 swap-guard rejection (only candidate was the man, nose 0.50 from the anchor), f306 swap-guard rejection (nearest nose 0.37 from the anchor; the original row there was itself a jump).
- **Overlay bug found and fixed:** the original overlay builder looked rows up by read-frame counter while CSV rows are keyed by segment frame, so the old overlay covered only the first 10 s of the segment and drew landmarks on only every other frame. The corrected overlay (`overlay437_fix.py`) draws row 2*i onto overlay frame i: 250 frames, full 20 s, real-time 12.5 fps.
- **Retarget verdict:** lead-subject pose + face are now trustworthy EXCEPT f164–172 (scrunched — do not retarget) and f178–194 + f306 (no pose — gap, do not fill). Face track is the set's strongest by peaks (see below) but the clip is a two-person tangled close-up, so it is a face-led / pose-led-with-gaps source, NOT a clean full-body retarget. Hands are unattributed (the hand tracker finds either person's hands). A better clip for this lane would need one subject in frame or a wider angle with both bodies separable.

## Tracks
- Pose, 33 landmarks: **240/250** (re-track; 10 undetected: f178–194, f306)
- Face mesh, 478 landmarks: **199/250**; face blendshapes, 52 categories: **199/250**
- Eyes/lips derived table: **199/250**
- Hands, 2x21: **217/250 (143 one-hand, 74 two-hand)** — unattributed, either person's hands
- Silhouette + body parameters: 250 rows; silhouette-detected frames: 250/250
- Landmark visibility (median): {"l_hip": 0.993, "r_hip": 0.991, "l_shoulder": 0.997, "r_shoulder": 0.998, "l_knee": 0.754, "r_knee": 0.473}
- Hip landmarks in-frame (median visibility >= 0.5).
- Unreliable pose rows (do not retarget): f164, f166, f168, f170, f172 (scrunched body, torso length 0.12–0.13).

## Face peaks (blendshape maxima, frame = segment frame)
- eyeLookUpRight: 0.9901 @f96 (median 0.034)
- eyeBlinkRight: 0.9888 @f105 (median 0.3168)
- eyeLookUpLeft: 0.9882 @f94 (median 0.0041)
- eyeBlinkLeft: 0.939 @f94 (median 0.682)
- mouthSmileLeft: 0.8837 @f100 (median 0.0125)
- mouthPucker: 0.8721 @f100 (median 0.0487)
- browDownLeft: 0.8577 @f97 (median 0.062)
- browDownRight: 0.7753 @f88 (median 0.0449)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- Recomputed from the re-tracked body params (`v437_body_params.csv`, lead-subject pose): {"hip_width_mask_norm": {"n": 216, "median": 0.8571, "iqr": 0.1435, "std": 0.1087, "iqr_pct_of_median": 16.74, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "shoulder_width_mask_norm": {"n": 240, "median": 0.966, "iqr": 0.1118, "std": 0.1136, "iqr_pct_of_median": 11.57, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "waist_width_mask_norm": {"n": 237, "median": 0.8888, "iqr": 0.1394, "std": 0.1146, "iqr_pct_of_median": 15.68, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "chest_width_mask_norm": {"n": 239, "median": 0.9274, "iqr": 0.1428, "std": 0.109, "iqr_pct_of_median": 15.4, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "hip_cy": {"n": 240, "median": 0.719, "iqr": 0.1073, "std": 0.1643, "iqr_pct_of_median": 14.92, "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}, "sh_cy": {"n": 0, "note": "NOT COMPUTABLE — too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}}
- Mean mask widths (norm): {"chest_width_mask_norm": {"n": 239, "mean": 0.889}, "waist_width_mask_norm": {"n": 237, "mean": 0.8672}, "hip_width_mask_norm": {"n": 216, "mean": 0.8577}}

## Overlay
- `overlays/v437_overlay.mp4` (corrected re-render: 250 frames, full 20 s, 12.5 fps real-time, row 2*i drawn on overlay frame i) + peak stills at segment frames [42, 94, 100, 166] and check stills [172, 200, 216, 220]. Still f0125 is a raw frame carried over from the old overlay (125 is an odd segment frame with no tracked row, so no corrected still exists for it).
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
