# Video 483 — REPORT

## Source
- Share (verbatim, as sent by Jay): https://www.facebook.com/reel/1092430867028859/?mibextid=9drbnH
- Canonical: https://www.facebook.com/reel/1092430867028859/
- Owner (yt-dlp uploader lookup, confirmed): The Backstage Brawl

## Download (pinned route)
- File: `v483.mp4` — 7,565,019 B, av1, 1708x932 LANDSCAPE, 30.0 fps, 31.556 s, 945 frames, SHA-256 `0b5100bc8ab4d3cec26d7f334ca6962cfdbe220ac092b0363680bdd7691fb5d4`.
- Downloaded FIRST TRY via yt-dlp (canonical reel URL, --no-check-certificates). NOT a duplicate.
- Tracking source: `v483_h264.mp4` — 23,347,203 B, SHA-256 `e359afc645b2fdd8fdd320f265165b293d966aa5611010c756211cbec8c47d17`, 945 frames verified equal to the AV1 original. NOTE: the first H.264 encode was killed mid-write (file on disk had no moov atom — "Invalid data found"); re-encoded with preset veryfast and verified before tracking.

## Content
- GROUP, six women + one male referee in a WWE ring, fixed ringside camera, one continuous take, no cuts (ffmpeg scene gt(scene,0.35) found zero cuts). Title: "IYO SKY DID THE DEVIL'S KISS WITH STEPHANIE VAQUER AND LOLA VICE!! #WWEPortland | The Backstage Brawl", 13K views, 420 reactions at download.
- Structure (from viewed 1fps frames):
  - f0–~90 (0–3 s): group pose, all six women standing in the ring.
  - ~f90–~f400 (3–13 s): ALL SIX bent over, backs to camera, on all fours — the Devil's Kiss spot. Clothed buttocks to camera (thong-style wrestling bottoms).
  - ~f450–~f660 (15–22 s): scattered on the mat, laughing, recovering.
  - ~f690–~f900 (23–30 s): two-woman Devil's Kiss hold centre ring — Stephanie Vaquer (long black hair, red/black) holding Lola Vice bent over.
  - f900–944 (30–31.5 s): ends with two women down on the mat.
- All women in wrestling gear (two-piece tops/bottoms, knee boots). Iyo Sky (red hair) is the named lead of the spot.

## Segments (1; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x fps; labels from viewed boundary frames)
- f0–944 (0.0–31.5 s): GROUP, six women + male referee in a WWE ring, fixed ringside camera, one continuous take — group pose, then all bent over backs-to-camera (Devil's Kiss spot), then scattered on the mat laughing, then two-woman Devil's Kiss hold centre ring, ends with two women down on the mat.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Mode: LEAD-SUBJECT-ONLY (group rule — six people in frame; num_poses=1, num_faces=1). The tracker follows whoever is most prominent frame by frame. Nose-jump analysis shows likely lead-subject switches at f40 (0.256), f62 (0.177), f286 (0.151) — the lead changes as the pile shifts; recorded, not smoothed over. Pose gaps are mostly single frames (occlusion in the pile); longest gaps f227–234 (8f), f865–873 (9f), f674–679 (6f).
- Lock-on: Pose PASS 30/30 opening vs 827/945 clip. Face PASS 0/30 opening vs 0/945 clip — faces genuinely not detectable in this wide ringside shot (small, profile, bowed, hair-covered). Verified: a 2x upscale face test on a clear profile face at f480 returned 0 faces, and the full frame returned 0 — the detector works (it got 111/253 on video 473), the faces here are just not catchable. Recorded, never filled. No re-track: the same detector would recover 0.

## Tracks
- Pose, 33 landmarks: **827/945**
- Face mesh, 478 landmarks: **0/945**; face blendshapes, 52 categories: **0/945**
- Eyes/lips derived table: **0/945**
- Hands, 2x21: **84/945** (80 one-hand, 4 two-hand)
- Silhouette + body parameters: 945 rows; silhouette-detected frames: 941/945

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)
- NONE — face detected 0/945, so no blendshape maxima exist. No expression or lip data in this clip at all.

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View (module classification): front 777/945, side 50, unknown 118. The bent-over backs-to-camera frames fall mostly in unknown/front — the module does not label them back view.
- Breast region: 749/945 flagged visible (clothed — wrestling tops; silhouette proxy, never bare anatomy under clothing). Hips: 752/945. Mons: 677/945 flagged visible (clothed silhouette proxy — wrestling bottoms).
- Buttocks: module flag **0/945** — the module never fired. BUT viewed frames show clothed buttocks CLEARLY in the bent-over Devil's Kiss segment (~f90–f400, backs to camera, thong-style bottoms). The 0 is a module miss (it does not locate the buttock region in the bent-over pose), NOT "not visible" — recorded as the module reports it AND as the viewed-frame truth, separately. No lobe separation / crack line is assessed as 3D depth — never inferred.
- Cleavage: 54/945 — module flag fired 54 times (clothed proxy).
- Oscillation: ZERO bursts in the single segment by the module burst rule (dominant FFT 1.1–5.7 Hz across channels, amps 0.003–0.03). This is a wrestling spot, not a bounce clip — the motion is positional, not oscillatory.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=795, median 0.3121, IQR 0.3736 (119.71% of median), std 0.1987 — NOT jiggle: the IQR is dominated by lead-subject switches between six women at different distances in a fixed wide frame. Not a tissue measure and not usable as one here.
- shoulder_width_mask_norm: n=736, median 0.3121, IQR 0.3804 (121.90% of median), std 0.2012 — same caveat.
- waist_width_mask_norm: n=794, median 0.3287, IQR 0.3858 (117.35% of median), std 0.1969 — same caveat.
- chest_width_mask_norm: n=785, median 0.3326, IQR 0.3791 (114.00% of median), std 0.1962 — same caveat.

## Overlay
- `overlays/v483_overlay.mp4` (945 frames, 1708x932, ffprobe-verified) + stills at frames [0, 210, 450, 690, 900]. Contact sheet: `contact_sheet.jpg` (1fps tile).
- During the bent-over segment the head is bowed/hidden, so the nose/head landmarks sit at the upper back — the track follows torso/limbs, which is what matters for mocap.
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.

## Mocap / model answer (from the file)
- Best motion for mocap: the bent-over Devil's Kiss segment (~f90–f400) — six women synchronized, hips/butt to camera — and the two-woman hold (~f690–f900). For retargeting, cut the clip per lead-subject window; do NOT use the whole 945 frames as one take, because the lead switches (f40, f62, f286) and the pose gaps cluster in the pile.
- Face/lips: NOTHING — zero face data, so no expression or lip mocap from this clip at all.
- Model of her: these are three NAMED WWE performers (Iyo Sky, Stephanie Vaquer, Lola Vice) — real public figures, not anonymous creators. One 31 s group clip cannot make a full likeness model of any of them: no face data at all here, no front-facing close-ups, group framing throughout. A model of one of them would need dedicated front-facing footage of her alone. This clip's value is the Devil's Kiss hip/butt motion, not a likeness.
