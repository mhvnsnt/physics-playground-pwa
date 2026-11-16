# Video 468 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1KTZJZbdCY/
- Canonical: https://www.facebook.com/reel/2636828996760065/
- Owner (yt-dlp resolve): Ryoya
- Caption: "A Simple Chest Workout to Make Your Chest Bigger!!" (2.2M views, 107K reactions at download)

## Download (pinned route)
- File: `v468.mp4` — 7227629 B, av1, 1080x1920, 30 fps, 23.567 s, SHA-256 `0515068dbf0826515fc285314dcd00dc5274e8ae5f59653576869fc218e49f50`.
- Tracking source: `v468_h264.mp4` (H.264 working copy, 707 frames verified equal to source; original AV1 retained untouched — OpenCV reads 0 frames from AV1 on this VM).

## Content
- TWO-PART: (1) FEMALE single-subject, outdoors on stone stairs then pool-side, tiger-print dress — walks toward the camera, smiling and posing (f0–208); (2) MALE (Ryoya) indoors, white tank top then shirtless — talks/pouts to camera, draws a chest-target diagram with a marker, then resistance-band chest work in three sets, 15x3 upper / 20x3 middle / 30x3 bottom (f209–706).
- Two-part video, 10 segments (9 scene cuts at f112, 156, 209, 262, 450, 517, 535, 608, 625). Female part is a walk/pose reel; male part is a chest-workout tutorial with on-screen set/rep text and a muscle-diagram inset. Face lock-on FLAGGED the first-second check (face 0/30 opening vs 24.65 expected) and the backward warm-start re-track (seed f60) did NOT recover it — she is far away on the stairs in f0–29, genuinely not visible; lock-on face stays terminal FLAG-RETRACKED (same pattern as batch-1 videos 029/153/161/128/013/012/362/057/172/171/119). Hands recovered 27→30/30; pose PASS 30/30 throughout. Face peaks (true frames): pucker 0.8268 @f218 (the male pout in segment 4), smile 0.9453/0.9469 @f156/f162 (female pool walk), jawOpen 0.4651 @f626, browInnerUp 0.6069 @f263. Body-regions pass found ZERO oscillation bursts in any of the 10 segments — walk + band-work movement, no jiggle proxy. The 'breast' channels read 706/707 because the module tracks the chest region on whoever leads the frame — in the six male segments that is a shirtless man's chest, NOT female breast motion; recorded as a chest-region proxy there, never claimed as breast motion.

## Segments (10; cuts from ffmpeg scene detection gt(scene,0.25), pts_time x 30 fps; labels from viewed boundary frames)
- f0–111 (0.0–3.7 s): FEMALE single-subject, outdoors on wide stone stairs, tiger-print dress — walks down the stairs toward the camera, wide shot, face far away (genuinely not visible in f0–29).
- f112–155 (3.73–5.17 s): FEMALE same stairs walk continues, closer camera angle — same motion, camera-angle change only.
- f156–208 (5.2–6.93 s): FEMALE pool-side walk toward the camera, smiling and posing — tiger-print halter dress, chunky necklace, cherry tattoo on shoulder.
- f209–261 (6.97–8.7 s): MALE (Ryoya) indoors, white tank top, talking and pouting to the camera, arms crossed.
- f262–449 (8.73–14.97 s): MALE shirtless indoors, drawing a chest-target diagram with a marker (on his own chest and on screen), talking to the camera.
- f450–516 (15.0–17.2 s): MALE shirtless, resistance-band chest work, on-screen text '15x3 TARGET: upper' with chest-muscle diagram inset.
- f517–534 (17.23–17.8 s): MALE marker drawing again (chest diagram), talking.
- f535–607 (17.83–20.23 s): MALE shirtless, resistance-band chest work, on-screen text '20x3 TARGET: MIDDLE'.
- f608–624 (20.27–20.8 s): MALE marker drawing again (chest diagram), talking.
- f625–706 (20.83–23.53 s): MALE shirtless, resistance-band chest work, on-screen text '30x3 TARGET: BOTTOM'.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: face FLAGGED 0/30 opening → backward warm-start re-track (seed f60) did NOT recover it (face_before 0, face_after 0) — genuinely not visible, she is far away on the stairs in f0–29; terminal FLAG-RETRACKED. Hands 27→30/30 recovered; pose PASS 30/30. Originals kept as *.pre-lockon.

## Tracks
- Pose, 33 landmarks: **706/707**
- Face mesh, 478 landmarks: **581/707**; face blendshapes, 52 categories: **581/707**
- Eyes/lips derived table: **581/707**
- Hands, 2x21: **595/707** (193 one-hand, 402 two-hand)
- Silhouette + body parameters: 707 rows; silhouette-detected frames: 707/707

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)
- mouthSmileRight: 0.9469 @f162 (median 0.0001)
- mouthSmileLeft: 0.9453 @f156 (median 0.0001)
- eyeBlinkLeft: 0.8925 @f142 (median 0.0805)
- mouthPucker: 0.8268 @f218 (median 0.096)
- eyeBlinkRight: 0.8063 @f236 (median 0.0285)
- eyeLookUpLeft: 0.692 @f517 (median 0.0529)
- browDownLeft: 0.61 @f121 (median 0.0082)
- browInnerUp: 0.6069 @f263 (median 0.0223)

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: front 706, unknown 1 of 707 frames (no back view anywhere).
- Chest/breast region: 706/707 flagged visible — in the six MALE segments this is a shirtless man's chest (chest-region proxy), NOT female breast motion. Hips: 624/707. Mons: 498/707 flagged visible (clothed silhouette proxy).
- Buttocks: 0/707 — NOT VISIBLE (no back view; recorded, never inferred). Cleavage: 0/707 — module flag never fired; recorded as the module reports it, never inferred.
- Oscillation: ZERO bursts in all 10 segments — walk + resistance-band movement, no jiggle proxy.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=497, median 0.6398, IQR 0.2593 (40.53% of median), std 0.155 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = subject scale/costume changes across the two parts, not jiggle.
- shoulder_width_mask_norm: n=706, median 0.7185, IQR 0.3019 (42.02% of median), std 0.216 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = subject scale/costume changes across the two parts, not jiggle.
- waist_width_mask_norm: n=673, median 0.7528, IQR 0.5028 (66.79% of median), std 0.2394 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = subject scale/costume changes across the two parts, not jiggle.
- chest_width_mask_norm: n=673, median 0.9, IQR 0.513 (57.0% of median), std 0.2507 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = subject scale/costume changes across the two parts, not jiggle.

## Overlay
- `overlays/v468_overlay.mp4` + peak stills at frames [0, 156, 218, 263, 450, 626].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
