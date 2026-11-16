# Video 470 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/v/19vbvkSkCj/
- Canonical: https://www.facebook.com/reel/1712784519949317/
- Owner (yt-dlp resolve): The Cryer Family
- Caption: "The Worst Gold Digger EVER 🙄 | Damion Cryer"

## Download (pinned route)
- File: `v470.mp4` — 125379170 B, av1, 1080x1080, 29.97 fps, 557.9 s, SHA-256 `bbb2c8d658f10a35e973aaba400e486e13d7322e9730879beb60c693385dca76`.
- Tracking source: `v470_h264.mp4`.

## Content
- FEMALE-led scripted skit — the 'gold digger' test: a woman in a black crop top + denim shorts dismisses a man in a McDonald's polo outdoors by a brick wall, then discovers his white Rolls-Royce Cullinan (red leather interior) and changes her tune; the long in-car conversation in the back seat is the bulk of the clip. Dialogue-driven, captioned throughout. 39 cut segments: outdoor approach, B-roll inserts (empty car interior, exterior Rolls shots, whip-pan montage over the car bodywork f3374–3574), and the in-car two-shot conversation. SWAP-FIX APPLIED: the first track used single-subject landmarkers (num_poses=1, num_faces=1) which flipped between the two people in the two-shots — 51% of in-car frames had pose-nose vs face-nose > 0.15, and the first face peaks included the man's (pucker 0.9965 @f15710 and jawOpen 0.8542 @f15438 were his). Re-tracked f0–4506 with a right-side lead and f4507–16577 with a left-side lead (num_poses=2, num_faces=2, mutual-consistency gate 0.15, never filled with the other subject); after the fix the mismatch is 0.0% in-car (1 frame) and 1.9% outdoors (3 frames). Originals kept as *.pre-swapfix. In seg 37 (f13680–16577) she is out of frame — her pose/face are correctly undetected there (gaps, not his data).
- Talk-heavy skit, not a body-motion clip — the value is face/talk and seated/standing conversation gesture. CORRECTED coverage (female lead only, after the swap-fix): pose 11792/16721, face 9203/16721, hands 4183/16721 (3780 one-hand, 403 two-hand). Face peaks are HERS (true frames): pucker 0.9717 @f769, jawOpen 0.836 @f13882, browInnerUp 0.9885 @f13825, smile 0.9637 @f5164, eyeLookUpRight 0.9959 @f1734, browDownLeft 0.9902 @f1401, eyeBlinkRight 0.953 @f1375. Body regions: view front 11563, back 20, side 205, unknown 4933; breast 11452/16721 flagged (clothed crop top — silhouette proxy), mons 9379/16721 (clothed proxy), hips 11381/16721; buttocks 17/16721; cleavage 1/16721. ONE oscillation burst: segment 31 (in-car two-shot), absolute frames ~7523–7530 (8 frames), peak f7525, breast_R_cx, amp_norm 0.1254 — a brief shift during the conversation, not sustained jiggle. First track attempt reached f3120 then the VM restarted (~23:57 UTC) and killed it; re-track from f0 completed cleanly.

## Segments (39; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x fps; labels from viewed boundary frames)
- f0–412 (0.0–13.75 s): Woman alone outdoors by the brick wall, side/back view, on her phone — "YOU GOT A BOYFRIEND?" FEMALE, standing.
- f413–756 (13.78–25.23 s): Outdoor two-shot by the brick wall — man (black polo + visor, phone in hand) approaches and talks to her. GROUP, standing talk.
- f757–793 (25.26–26.46 s): Outdoor two-shot — she gestures while talking to him. GROUP, standing talk.
- f794–811 (26.49–27.06 s): Outdoor two-shot — she answers "YEAH". GROUP, standing talk.
- f812–1175 (27.09–39.21 s): Outdoor two-shot — he bows his head, looking down. GROUP, standing talk.
- f1176–1315 (39.24–43.88 s): Outdoor two-shot — he extends a hand toward her, she raises a hand. GROUP, standing talk.
- f1316–1370 (43.91–45.71 s): Empty car interior insert — red leather seats, no people. NO PERSON, B-roll.
- f1371–1404 (45.75–46.85 s): Man alone outdoors, walking, looking at his phone — McDonald's polo visible. MALE, walking.
- f1405–1476 (46.88–49.25 s): Exterior white Rolls-Royce, a hand on the door handle. NO PERSON (hand only), B-roll.
- f1477–1596 (49.28–53.25 s): Woman alone outdoors, walking toward camera, smiling, hand to hair — "EXCUSE ME?" FEMALE, walking.
- f1597–1979 (53.29–66.03 s): Two-shot beside the white Rolls-Royce — she points at the car, "THIS A ROLLS-ROYCE". GROUP, standing talk.
- f1980–2198 (66.07–73.34 s): Two-shot beside the car from behind her — "NAH I'M JUST SAYING LIKE". GROUP, standing talk.
- f2199–3186 (73.37–106.31 s): Blurred whip-pan over the car roof/windshield. NO PERSON, transition.
- f3187–3373 (106.34–112.55 s): Two-shot beside the Rolls — she holds her head, embarrassed; he talks. GROUP, standing talk.
- f3374–3377 (112.58–112.68 s): Blurred whip-pan over the car headlight/grille. NO PERSON, transition.
- f3378–3383 (112.71–112.88 s): Blurred whip-pan over the car wheel arch. NO PERSON, transition.
- f3384–3387 (112.91–113.01 s): Blurred whip-pan over the car door handle. NO PERSON, transition.
- f3388–3410 (113.05–113.78 s): Blurred whip-pan over car bodywork. NO PERSON, transition.
- f3411–3461 (113.81–115.48 s): Two-shot beside the Rolls — "I WANNA ASK YOU". GROUP, standing talk.
- f3462–3470 (115.52–115.78 s): Blurred whip-pan over the car windshield (reflection). NO PERSON, transition.
- f3471–3472 (115.82–115.85 s): Blurred whip-pan over the car mirror. NO PERSON, transition.
- f3473–3484 (115.88–116.25 s): Blurred whip-pan over car bodywork. NO PERSON, transition.
- f3485–3487 (116.28–116.35 s): Blurred whip-pan — her back to camera at the car door. FEMALE (back to camera), transition.
- f3488–3529 (116.38–117.75 s): Two-shot beside the Rolls — he gestures. GROUP, standing talk.
- f3530–3574 (117.78–119.25 s): Empty car interior insert — red leather seats, no people. NO PERSON, B-roll.
- f3575–3884 (119.29–129.6 s): Two-shot beside the Rolls — he opens the door for her, "LEMME GET THE DOOR". GROUP, standing talk.
- f3885–4028 (129.63–134.4 s): Exterior car windshield/hood, no people. NO PERSON, B-roll.
- f4029–4246 (134.43–141.68 s): In-car, woman alone in the back seat, red leather, looking at camera — "ROLLS-ROYCE BABY GIRL". FEMALE, seated talk.
- f4247–4305 (141.71–143.64 s): Man alone by the car's front grille. MALE, standing.
- f4306–4408 (143.68–147.08 s): In-car, woman alone, laughing, hand raised — "WE FINNA BRING HIS". FEMALE, seated talk.
- f4409–4506 (147.11–150.35 s): Exterior white Rolls, hand on the door handle. NO PERSON (hand only), B-roll.
- f4507–8164 (150.38–272.41 s): In-car two-shot — both seated in the back, long conversation. GROUP, seated talk.
- f8165–8247 (272.44–275.18 s): Exterior white Rolls, no people. NO PERSON, B-roll.
- f8248–12382 (275.21–413.15 s): In-car two-shot — he gestures with both hands, "SHAKE MY HANDS". GROUP, seated talk.
- f12383–12517 (413.18–417.65 s): Exterior white Rolls, no people. NO PERSON, B-roll.
- f12518–13452 (417.68–448.85 s): In-car two-shot — she holds his arm, "STOP PLAYING WITH ME!" GROUP, seated talk.
- f13453–13679 (448.88–456.42 s): Exterior white Rolls, no people. NO PERSON, B-roll.
- f13680–16577 (456.46–553.12 s): In-car, man alone in frame (woman out of frame left) — "YO!" MALE, seated talk. LEAD-SWAP RISK: tracker is lead-subject-only on the face-nose anchor; verify against the overlay whether the pose switched to the man here.
- f16578–16720 (553.15–557.89 s): Exterior white Rolls closing shot, no people — "I'M OUT MAN". NO PERSON, B-roll.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: Pose PASS 30/30 opening (clip 11792/16721 after the swap-fix). Face FLAG-RETRACKED — backward warm-start re-track of frames 0–29: before 0, after 0. Face genuinely absent in the opening (she is in side profile looking down at her phone by the tree; first face lock comes later when she turns to camera). Recorded, do not re-track.

## Tracks
- Pose, 33 landmarks: **11792/16721**
- Face mesh, 478 landmarks: **9203/16721**; face blendshapes, 52 categories: **9203/16721**
- Eyes/lips derived table: **9203/16721**
- Hands, 2x21: **4183/16721** (3780 one-hand, 403 two-hand)
- Silhouette + body parameters: 16721 rows; silhouette-detected frames: 16466/16721

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)
- eyeLookUpRight: 0.9959 @f1734 (median 0.0075)
- browDownLeft: 0.9902 @f1401 (median 0.031)
- browInnerUp: 0.9885 @f13825 (median 0.0974)
- eyeLookUpLeft: 0.9785 @f1734 (median 0.0079)
- mouthPucker: 0.9717 @f769 (median 0.008)
- mouthSmileRight: 0.9637 @f5164 (median 0.2573)
- eyeBlinkRight: 0.953 @f1375 (median 0.3436)
- mouthSmileLeft: 0.9205 @f5153 (median 0.2417)

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: front 11563/16721, back 20, side 205, unknown 4933.
- Breast region: 11452/16721 flagged visible (clothed — black crop top; silhouette proxy, never bare anatomy under clothing). Hips: 11381/16721. Mons: 9379/16721 flagged visible (clothed silhouette proxy — denim shorts).
- Buttocks: 17/16721 flagged visible (her back-to-camera moments) — the rest not visible.
- Cleavage: module flag fired on 1/16721 frames only — essentially not visible.
- Oscillation: ONE burst — segment 31 (in-car two-shot), absolute frames ~7523–7530 (8 frames), peak f7525, breast_R_cx, amp_norm 0.1254. A brief shift during the conversation, not sustained jiggle.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=11262, median 0.6898, IQR 0.4685 (67.92% of median), std 0.2675 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=11631, median 0.7639, IQR 0.1315 (17.21% of median), std 0.1785 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=11641, median 0.9213, IQR 0.0926 (10.05% of median), std 0.1811 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=11646, median 0.9074, IQR 0.1194 (13.16% of median), std 0.184 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v470_overlay.mp4` + peak stills at frames [0, 4180, 8361, 12542, 16693].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
