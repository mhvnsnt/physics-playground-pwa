# Video 471 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/v/1FSxqyQKdS/
- Canonical: https://www.facebook.com/reel/644323771692117/
- Owner (yt-dlp resolve): Jazmen Walker
- Caption: "A killer workout"

## Download (pinned route)
- File: `v471.mp4` — 29489622 B, h264, 720x1280, 30.0 fps, 120.8 s, SHA-256 `71907fab7606c3cd072bc859b7e4520361a0798883b0c5e73fc248bc2cf67d70`.
- Tracking source: `v471.mp4`.

## Content
- FEMALE-led gym workout at JERA FITNESS CLUB — Jazmen Walker, pink sports bra + pink shorts, big curly hair, tattoos, step platform; on-screen text "A killer workout". Ten cut segments: step-ups/lunges, bent-over hands-on-platform, hip thrusts, seated knee tucks, deep squats on the platform, breath-catch, step lunges, talk/banter with her trainer ("I DON'T GIVAAA DAMN"), standing talk to camera. Male trainer (UCLA 2 jersey) is present in several shots but is never the tracked lead — tracker is lead-subject-only (female).
- FEMALE-led gym workout at JERA FITNESS CLUB — Jazmen Walker, pink sports bra + pink shorts, big curly hair, tattoos, step platform; on-screen text "A killer workout". 10 cut segments: step-ups/lunges, bent over hands on platform, hip thrusts, seated knee tucks / V-sit, deep squats, bent over catching breath/laughing, step lunges, talk/banter with trainer ("I DON’T GIVAAA DAMN"), standing talk. SWAP-FIX APPLIED: the first track’s single-subject landmarker locked onto the male trainer in the two-shot segment 8 (f2837–2925) — all 89 pose rows there were his (shoulder-x median 0.375). Re-tracked segment 8 with a right-side lead (num_poses=2, num_faces=2, mutual-consistency gate 0.15); her pose now found on 87/89 frames. Her seg-8 hands are a recorded GAP (0/89 — the hand landmarker never warmed up on the 89-frame window and her hands sit at the frame edge; the original mixed hands were dropped, not replaced). CORRECTED coverage: pose 3615/3621, face 13/3621, hands 1439/3621 (1138 one-hand, 301 two-hand). Face peaks (true frames, 13 detected frames only, all in segments where she is alone): pucker 0.9486 @f1916, eyeLookUpRight 0.9885 @f1916, smile 0.5953 @f2319 — do NOT treat as a face-expression clip; this is a body-motion (gym) clip. Body regions: view front 3487, side 128, unknown 6; breast 3509/3621, mons 2807/3621, hips 3509/3621 (clothed proxies); buttocks 0/3621 per module flag — MODULE GAP: bent-over frames (seg 1, f1490–1800) show her backside to camera in stills but the flag stayed 0; recorded as reported, never invented; cleavage flag fired 3/3621 frames only — essentially not visible; ZERO oscillation bursts in the whole clip.

## Segments (10; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x fps; labels from viewed boundary frames)
- f0–1489 (0.0–49.63 s): FEMALE-led gym workout, step-ups and step lunges on the platform; male trainer (UCLA 2 jersey) walks behind her at the start. On-screen text "A killer workout".
- f1490–1800 (49.67–60.0 s): FEMALE bent over with hands on the step platform (step-over / mountain-climber position), trainer nearby; another person in green in the background.
- f1801–1866 (60.03–62.2 s): FEMALE moving into hip-thrust position (shoulders to the platform) — transition into the thrust set.
- f1867–2102 (62.23–70.07 s): FEMALE hip thrusts, shoulders on the platform, hips driving up/down; face peaks cluster here (pucker 0.9486 @f1916, looking up).
- f2103–2341 (70.1–78.03 s): FEMALE seated on the platform, knee tucks / V-sit ab work, legs extended and tucked.
- f2342–2588 (78.07–86.27 s): FEMALE deep squats standing on the step platform, trainer watching.
- f2589–2646 (86.3–88.2 s): FEMALE bent over, hands on knees, catching breath / laughing between sets; trainer behind her.
- f2647–2836 (88.23–94.53 s): FEMALE step lunges on the platform, trainer standing close.
- f2837–2925 (94.57–97.5 s): FEMALE + MALE trainer standing and talking, on-screen text "I DON’T GIVAAA DAMN" — banter/talk segment.
- f2926–3620 (97.53–120.67 s): FEMALE standing, hands on hips, talking to camera, sweaty; trainer behind her.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: PASS both channels — pose 30/30 opening (clip 3617/3621), face 0/30 opening with clip 13/3621 (expected 0.11, drop 0.11). Face is genuinely absent through almost the whole clip (looking down/sideways during exercise); the opening 0 is consistent, not a lock failure.

## Tracks
- Pose, 33 landmarks: **3615/3621**
- Face mesh, 478 landmarks: **13/3621**; face blendshapes, 52 categories: **13/3621**
- Eyes/lips derived table: **13/3621**
- Hands, 2x21: **1439/3621** (1138 one-hand, 301 two-hand)
- Silhouette + body parameters: 3621 rows; silhouette-detected frames: 3621/3621

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)
- eyeLookUpRight: 0.9885 @f1916 (median 0.0283)
- mouthPucker: 0.9486 @f1916 (median 0.0197)
- eyeLookUpLeft: 0.7595 @f1916 (median 0.0433)
- mouthFrownRight: 0.733 @f2245 (median 0.0002)
- browInnerUp: 0.6598 @f2245 (median 0.0164)
- mouthFrownLeft: 0.6562 @f2245 (median 0.0005)
- mouthSmileLeft: 0.5953 @f2319 (median 0.0242)
- mouthSmileRight: 0.5029 @f2319 (median 0.0209)

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: front 3487/3621, side 128, unknown 6.
- Breast region: 3509/3621 flagged visible (clothed — pink sports bra; silhouette proxy, never bare anatomy under clothing). Hips: 3509/3621. Mons: 2807/3621 flagged visible (clothed silhouette proxy — pink shorts).
- Buttocks: 0/3621 per module flag — MODULE GAP: bent-over frames (seg 1, f1490–1800) show her backside to camera in stills but the flag stayed 0; recorded as reported, never invented.
- Cleavage: module flag fired on 3/3621 frames only — essentially not visible.
- Oscillation: ZERO bursts in the whole clip.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=3615, median 0.4611, IQR 0.2639 (57.23% of median), std 0.1711 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=3615, median 0.3611, IQR 0.2486 (68.85% of median), std 0.172 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=3615, median 0.4528, IQR 0.2556 (56.45% of median), std 0.1717 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=3615, median 0.4375, IQR 0.2569 (58.72% of median), std 0.1729 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v471_overlay.mp4` + peak stills at frames [0, 905, 1810, 2715, 3583].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
