# Video 454 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1ag6an3eqj/
- Canonical: https://www.facebook.com/reel/1144628908090085/
- Owner (yt-dlp resolve): Karilicous Lilicous

## Download (pinned route)
- File: `v454.mp4` — 2929173 B, h264, 464x832, 30.0 fps, 18.364 s, SHA-256 `f997c5b8d511827b69fa06d7f9e026a9ec4044ba90f71ee135fa11a35b48be6b`.
- Tracking source: `v454.mp4` (original is H.264, tracked directly)

## Content
- FEMALE single-subject, outdoors at a pool/waterpark, pink bikini top + lavender shorts, walking toward camera holding a drink, talking/posing; camera follows, ends close-up.
- Segments: 0–546: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).
- Face 106/547: face layer is the approach/close-up portion only; early frames are full-body at distance. Mask-width IQR is dominated by the subject walking toward the camera (scale change as distance closes), NOT tissue movement — do not quote as jiggle.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.

## Tracks
- Pose, 33 landmarks: **542/547** (was 535/547 before the 2026-11-05 opening lock-on fix — see below)
- Face mesh, 478 landmarks: **106/547**; face blendshapes, 52 categories: **106/547**
- Eyes/lips derived table: **106/547**
- Hands, 2x21: **125/547** (105 one-hand, 20 two-hand)
- Silhouette + body parameters: 547 rows; silhouette-detected frames: 541/547

## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: 0.9689 @f74 (median 0.0553)
- eyeBlinkLeft: 0.8714 @f66 (median 0.5157)
- mouthSmileRight: 0.8553 @f63 (median 0.271)
- mouthSmileLeft: 0.7687 @f63 (median 0.1258)
- eyeBlinkRight: 0.7642 @f47 (median 0.4849)
- browDownRight: 0.7035 @f6 (median 0.3063)
- browInnerUp: 0.666 @f105 (median 0.0001)
- browDownLeft: 0.6159 @f49 (median 0.1891)

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=529, median 0.2866, IQR 0.291 (101.54% of median), std 0.2142 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=534, median 0.1897, IQR 0.2995 (157.88% of median), std 0.1815 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=534, median 0.2155, IQR 0.278 (129.0% of median), std 0.2474 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=534, median 0.2091, IQR 0.3966 (189.67% of median), std 0.2505 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v454_overlay.mp4` + peak stills at frames [0, 63, 74, 273, 400, 546].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.

## Opening lock-on fix (2026-11-05, after Jay: "glitchy at the start, struggles to map and target for the first second")
- CONFIRMED by viewing the old overlay frames 0/5/10/15/20/25/30: skeleton flickered on/off in the first second (pose detected only 23/30 in f0–29, gaps f4–8 and f10–11) and the frames where it WAS detected were often bad locks — shoulder width collapsed to 0.0012–0.0086 (f3, f9, f14, f15) vs a true ~0.07. The nose itself did not jump when detected (median 0.0035), so the glitch was lock loss + bad locks, not teleporting.
- Face 0/30 and hands 0/30 in the first second are NOT a tracker failure: at f0–29 she is far away, her face is ~25 px wide and shadowed (verified on a zoomed head crop at f15/f30), hands too small to resolve. All three re-track variants (forward low-threshold, backward, IMAGE mode) found 0 face and 0 hand detections in f0–60. First face lock stays f420, first hands f174 — both honest not-visible, never filled in.
- FIX: re-tracked f0–60 three ways (`lockfix/track454_opening_fix.py`): A forward VIDEO low thresholds 0.3/0.3 → pose 53/61; B backward VIDEO 0.5/0.5 seeded from stable f60 → pose 61/61; C IMAGE mode 0.3 → pose 46/61. Variant B won: nose jumps median 0.0013 / max 0.0048 in f0–29, shoulder width min 0.0451 / median 0.0717 (no collapse). Spliced B's pose + body-params rows for frames 0–29 ONLY into the canonical CSVs (`lockfix/splice_opening.py`); frames 30+ untouched. Originals kept as `v454_pose.csv.pre-lockfix` and `v454_body_params.csv.pre-lockfix`; old overlay kept as `overlays/v454_overlay.mp4.pre-lockfix`.
- BEFORE/AFTER: pose f0–29: 23/30 → 30/30; pose total: 535/547 → 542/547; face 106/547 and hands 125/547 unchanged (no regression). Seam f29→f30 nose jump 0.0005. New overlay re-rendered (547 frames) and the first 2 s viewed: skeleton stays on her body in all sampled frames (0, 5, 10, 15, 20, 25, 30), no flicker, no bad lock.
- REUSABLE LOCK-ON RULE (applies to every future video): check pose + face detection in frames 0–29 against the clip average; if pose in f0–29 is more than 3 frames below the clip's detection rate, re-track the opening backward from the first stable frame (first frame with a confident full pose) and splice only the opening. A bad lock is also a failure: reject any opening frame whose shoulder width is <50% of the median of its detected neighbours. Face/hands at distance are judged on visibility, not on the count — a face too small to resolve stays not-visible.
