# Video 469 - REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1E1HV3tG4k/
- Canonical: https://www.facebook.com/reel/1074282038658042/
- Owner: unknown (never reached the page)

## Download - RECOVERED
- File: `v469.mp4` - 33,842,673 B, H.264, 1080x1920, 30 fps, 59.978 s, 1,799 frames, SHA-256 `9f018535656773f7a4b775efa61be95b769805251ab1f437f73c503ea4f5d166`.
- Source: fdownloader.net 1080p render. FDown (fdown.net) returned `?error=private` for the share link - WRONG, as on 464 (Jay confirmed 464 is public; 469 is a public cooking reel). No private-video tool used.
- Tracking source: `v469.mp4` directly (already H.264; no re-encode needed).

## Content
- FEMALE single-subject cooking reel - beef stir-fry/fajitas: posing with bowl balanced on head, slicing + seasoning raw beef, pan fry, serve over rice, taste-to-camera. On-camera f0-716 + f1737-1798; pan-only close-ups f717-1736.
- Face lock-on FLAGGED the first-second check (face 0/30 opening vs 10.79 expected) and the backward warm-start re-track (seed f60) did NOT recover it - she is back-to-camera in f0-29, genuinely not visible; terminal FLAG-RETRACKED. Hands recovered 25->29/30; pose PASS 30/30. Originals kept as *.pre-lockon. Pan segments 7-11 (f717-1736) carry pose false positives: median shoulder width 0.05-0.10 vs 0.43-0.49 on real-person frames, face 0-1 - the tracker locks onto the pan/tongs/hand; body-region numbers in those segments are meaningless and are NOT claimed as body motion. Face peaks (true frames): pucker 0.7738 @f1755 (final forkful, segment 12), browInnerUp 0.9607 @f596, jawOpen 0.2285 @f596. Eye-blink medians are high (L 0.7511, R 0.6136) because she spends most on-camera time looking down with heavy-lidded/downcast eyes (slicing, seasoning, looking at the bowl) - verified on viewed frames, not a tracker error. CheekPuff max 0.0004 and noseSneer 0.0 - dead channels here, as across the library.

## Segments (13; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x 30 fps; labels from viewed frames)
- f0-130 (0.0-4.333 s): FEMALE single-subject, back-to-camera indoors, bowl balanced on head, swaying/posing (grey sweatshirt, white shorts)
- f131-190 (4.367-6.333 s): FEMALE front, kitchen, holding bowl of sliced peppers + onions to camera, pouting
- f191-269 (6.367-8.967 s): FEMALE front, kitchen, slicing raw beef strips on cutting board, looking down
- f270-310 (9.0-10.333 s): FEMALE front, kitchen, holding raw beef strips up to camera with both hands, pouting
- f311-594 (10.367-19.8 s): FEMALE front, kitchen, seasoning raw beef in bowl with shaker, eyes down/closed
- f595-622 (19.833-20.733 s): FEMALE front, kitchen, holding bowl of seasoned beef up to camera, pouting
- f623-716 (20.767-23.867 s): FEMALE front, kitchen, holding yellow seasoning jar over measuring jug (slurry), looking down
- f717-928 (23.9-30.933 s): NO PERSON - pan close-up, beef strips frying in sauce
- f929-1403 (30.967-46.767 s): NO PERSON - pan close-up, beef + peppers + onions stir-fry, tongs lifting (hand only at edge)
- f1404-1487 (46.8-49.567 s): NO PERSON - hand holding wooden lid/spoon over pan, beef + peppers simmering
- f1488-1533 (49.6-51.1 s): NO PERSON - pan close-up, tongs lifting cooked beef + peppers
- f1534-1736 (51.133-57.867 s): NO PERSON - serving: tongs placing stir-fry over rice in a bowl (hand only)
- f1737-1798 (57.9-59.933 s): FEMALE front, kitchen, holding finished bowl, lifting forkful of beef + rice + peppers to camera, pouting

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: pose PASS 30/30; face FLAGGED 0/30 opening -> backward warm-start re-track (seed f60) did NOT recover it (face_before 0, face_after 0) - genuinely not visible, she is back-to-camera in f0-29; terminal FLAG-RETRACKED. Hands 25->29/30 recovered. Originals kept as *.pre-lockon.
- Overlay stills f596 + f1755 viewed: face mesh and hand landmarks track correctly on the visible parts. LIMIT: in the kitchen shots the counter/bowl occludes her below the waist - the pose tracker's hip/knee/ankle rows there are inferred through the occlusion, not measured. Face/hands/upper-body rows are the usable retarget data.

## Tracks
- Pose, 33 landmarks: **1051/1799**
- Face mesh, 478 landmarks: **647/1799**; face blendshapes, 52 categories: **647/1799**
- Eyes/lips derived table: **647/1799**
- Hands, 2x21: **705/1799** (325 one-hand, 380 two-hand)
- Silhouette + body parameters: 1799 rows; silhouette-detected frames: 1777/1799

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0-1.0)
- browInnerUp: 0.9607 @f596 (median 0.5355)
- eyeBlinkLeft: 0.8577 @f672 (median 0.7511)
- mouthPucker: 0.7738 @f1755 (median 0.2455)
- eyeBlinkRight: 0.7522 @f1765 (median 0.6136)
- jawOpen: 0.2285 @f596 (median 0.0143)
- eyeLookUpLeft: 0.1216 @f596 (median 0.0019)
- eyeLookUpRight: 0.1104 @f596 (median 0.0016)
- mouthFunnel: 0.0981 @f573 (median 0.0248)

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: front 1024, side 27, unknown 748 of 1799 frames (module labels; the unknown count includes the pan close-ups and the back-view opening).
- Breast/hip/mons channels read on the on-camera segments only - CLOTHED proxies (grey sweatshirt + white shorts), never bare-skin motion. Mons flagged visible 836/1799 (clothed silhouette proxy, front-view segments).
- Buttocks: 0/1799 - NOT VISIBLE (module flag never fired, including the back-view segment 0 - shorts cover, no lobe separation; recorded, never inferred). Cleavage: 6/1799 scattered frames with wild gap values (17-510 px) - noise, not a real signal.
- Oscillation: ZERO bursts in all 13 segments - cooking + posing movement, no jiggle proxy.
- Pan segments 7-11 (f717-1736): pose rows are tracker false positives (median shoulder width 0.05-0.10 vs 0.43-0.49 on real-person frames; face 0-1). Body-region numbers there are meaningless and are NOT claimed as body motion.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=965, median 0.738, IQR 0.4185 (56.71% of median), std 0.2377 - PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = framing/costume changes across the cooking steps and the pan close-ups, not jiggle.
- shoulder_width_mask_norm: n=1018, median 0.6139, IQR 0.212 (34.53% of median), std 0.1926 - PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = framing/costume changes across the cooking steps and the pan close-ups, not jiggle.
- waist_width_mask_norm: n=985, median 0.7824, IQR 0.3093 (39.53% of median), std 0.2251 - PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = framing/costume changes across the cooking steps and the pan close-ups, not jiggle.
- chest_width_mask_norm: n=983, median 0.8056, IQR 0.1666 (20.68% of median), std 0.2135 - PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = framing/costume changes across the cooking steps and the pan close-ups, not jiggle.

## Overlay
- `overlays/v469_overlay.mp4` + peak stills at frames [65, 160, 450, 596, 1755, 1768].
- `v469_body_regions_overlay.mp4` (body-regions verification overlay).
- No tongue column exists in this tracker output - visible mouth interior is NOT in any CSV, never inferred.

## HIPS DEEP TRACK (2026-11-05, Jay's order — shake at the beginning)
- Method: viewed frames f0-130 + pose landmarks (131/131 detected in segment 0) + white-shorts silhouette measured directly from frames (HSV V>200 S<60, ROI y=1045-1500 x=150-940, excludes picture frame + dustpan). FFT band 0.1-12 Hz. Jiggle proxy = 15-frame rolling-median detrend residual SD (same as body_regions.py). Bursts at standard |resid|>2*amp >=8f AND fine |resid|>1*amp >=4f. Pixels + normalised only, never cm. Full numbers: `hips/v469_hips_report.json`, per-frame series: `hips/v469_hips_seg0.csv.json`.
- CORRECTION to the first pass: buttocks ARE visible in segment 0. The first pass said 0/1799 NOT VISIBLE because its flag required a bare-skin lobe-separation line, which does not exist in shorts. Viewed frames prove it wrong: f0-130 she is back-to-camera in white shorts, buttocks fully on camera on all 131 frames. Corrected: buttocks visible (clothed) 131/1799 — segment 0 only. Not visible anywhere else (front view, counter occludes below waist, pan close-ups). The module also mislabelled segment 0 "front" — it is a BACK view (face 0/30 in the opening; the nose landmarks there are hallucinated on the back of her head).
- What she is doing at the start (viewed frames): back to camera, bowl of beef balanced on her head from ~f20, arms down, swaying her hips side to side while she balances it. Slow weight-shift sway, not a fast twerk. She straightens up in the first ~10 frames (hips rise ~100 px from the opening lean).
- THE SHAKE (segment 0, f0-130, 4.33 s): hip centre moves side to side 29.5 px peak-to-peak (0.027 normalised), about 1 swing every ~3 seconds (big swings peak ~f25 and ~f115, trough ~f70; 6 zero-crossings). Cross-checked by two independent methods: pose landmarks 29.5 px, white-shorts silhouette centre 36.8 px. Hip speed median 2.71 px/frame, max 20.64 px/frame (the opening straighten-up). Vertical: hips rise ~100 px in f0-10 (straightening), then bob in a ~37 px band.
- FAST WOBBLE on top of the sway: the shorts outline pulses ~3x a second — shorts width dips ~40-60 px roughly every 10 frames (f4, f14, f24, f34, f44, f54...), buttock-row width jiggle SD 31.22 px, shorts-width jiggle SD 43.66 px. This is a silhouette-width pulse (fabric folds + tissue moving under the shorts); 2D silhouette cannot fully separate tissue jiggle from fold shimmer, so it is reported as a width proxy, not clean tissue motion.
- Bursts: standard threshold (2x amp, >=8f) = ZERO everywhere — that is why the first pass found nothing; the rule is tuned for sustained high-amplitude oscillation and this sway is slow + small. Fine threshold (1x amp, >=4f): hip side-to-side 3 bursts (f54-57, f113-117, f125-130); hip vertical 2 (f0-4 straighten-up, f95-98); buttock width 1 (f22-29).
- Jiggle proxy (residual SD): hip x 2.14 px, hip y 8.61 px, hip width 2.79 px, knees 1.77/2.76 px, ankles 6.45/8.09 px (feet shifting weight), shorts centre 5.91 px, buttock-row width 31.22 px.
- Volume proxy: shorts area mean 129,284 px^2, peak-to-peak 39,001 px^2 (~+/-15% as she turns/sways); buttock-row width mean 492.8 px, typical 470-537 px (two row-break dips to 384/404 at f90/f130 where a hand/drawstring crosses the row — measurement breaks, not body motion).
- Legs: knees move ~34 px side to side; left ankle travels 173->238 px (she steps/shifts weight foot to foot), right ankle 50.8 px p2p. Thigh gap (body_params, only 62/131 frames measurable) mean 11.4 px, max 99 px — legs mostly together.
- Front segments 1-6: hip landmarks are tracker-inferred through the counter occlusion — their big ranges (hip x p2p 273-315 px in segments 1/4) are her walking/turning around the kitchen, NOT a shake. Only segment 0 is a measured shake.
- Overlay: `overlays/v469_hips_overlay.mp4` (717 frames f0-716, 1080x1920, 30 fps, 23.9 s, 16,248,866 B, ffprobe-verified) — hip points + hip-centre trail, thigh/shin lines, magenta BUTTOCKS width bar (segment 0 only), bottom graph with the hip-sway curve (yellow) + buttock-width pulse (pink) and the shake numbers in plain words. Stills: `overlays/v469_hips_still_f25.png`, `f55`, `f70`, `f115` (shake extremes).
- Honest limits: clothed proxies only (grey sweatshirt + white shorts) — no bare-skin motion measured. The ~3 Hz width pulse is a silhouette proxy; tissue vs fabric cannot be separated in 2D. Waist-row width at y=1120 is unreliable (hair + shadow break the row). Front-view hip/knee/ankle rows are tracker-inferred through the counter, not measured.
