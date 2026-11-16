# Video 473 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1FoAgXton2/
- Canonical: https://www.facebook.com/reel/1130403036004524/
- Owner (yt-dlp resolve): zoeycakezz

## Download (pinned route)
- File: `v473.mp4` — 280553 B, av1, 540x960, 30.0 fps, 8.433 s, SHA-256 `c4a2c9f8ef9168fedf7bb657a50e83a06c5c83f5a2256f546b840bc7c65d0fe2`.
- Tracking source: `v473_h264.mp4`.

## Content
- FEMALE single-subject, indoors in a hallway/bathroom doorway — jumps in place and turns, on-screen text "Jumping daily can help reduce osteoporosis"; pink off-shoulder top, patterned wide pants, glasses, long brown hair. Starts back-to-camera, turns to face camera (first face lock f35), ends in side profile.
- One continuous take, no cuts. Face 111/253 — detected f35–f145 only (when she faces the camera); back-to-camera at the start and side profile at the end are genuinely not visible. Lock-on: pose PASS 30/30; face FLAG-RETRACKED (backward warm-start re-track of frames 0–29: before 0, after 0 — face genuinely absent in the opening, recorded, do not re-track). Face peaks are modest: pucker 0.8804 @f141, browInnerUp 0.7302 @f142, jawOpen 0.3009 @f119 — a talking/explaining face, not a strong expression clip. Body-regions pass found ZERO oscillation bursts by the module burst rule (dominant FFT ~2.92 Hz on the vertical channels — the jumping cadence — amp_norm ~0.013–0.017); the jump motion is real but the module records no jiggle burst — proxy only, never claimed as tissue displacement.

## Segments (1; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x fps; labels from viewed boundary frames)
- f0–252 (0.0–8.4 s): FEMALE single-subject, indoors in a hallway — jumps in place and turns, on-screen text "Jumping daily can help reduce osteoporosis"; pink off-shoulder top, patterned pants, glasses.

## Tracking
- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.
- Lock-on: Pose PASS 30/30. Face FLAG-RETRACKED: opening 0/30 vs clip 111/253 — backward warm-start re-track of frames 0–29 recovered 0 (before 0, after 0). Face genuinely absent in the opening (back to camera; first face lock f35). Recorded, never filled.

## Tracks
- Pose, 33 landmarks: **251/253**
- Face mesh, 478 landmarks: **111/253**; face blendshapes, 52 categories: **111/253**
- Eyes/lips derived table: **111/253**
- Hands, 2x21: **131/253** (86 one-hand, 45 two-hand)
- Silhouette + body parameters: 253 rows; silhouette-detected frames: 253/253

## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)
- mouthPucker: 0.8804 @f141 (median 0.0322)
- eyeBlinkLeft: 0.8086 @f99 (median 0.3968)
- eyeBlinkRight: 0.7634 @f105 (median 0.2647)
- browInnerUp: 0.7302 @f142 (median 0.2735)
- browDownRight: 0.4305 @f35 (median 0.0003)
- jawOpen: 0.3009 @f119 (median 0.0102)
- browDownLeft: 0.2601 @f35 (median 0.0007)
- mouthFrownLeft: 0.1847 @f63 (median 0.0015)

## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)
- View: front 248/253, side 3, unknown 2 (she turns through the take).
- Breast region: 245/253 flagged visible (clothed — pink off-shoulder top; silhouette proxy, never bare anatomy under clothing). Hips: 245/253. Mons: 242/253 flagged visible (clothed silhouette proxy — patterned pants).
- Buttocks: 0/253 — NOT VISIBLE (no back-view frames with buttocks in frame; the opening back view shows her back/shoulders only; recorded, never inferred). Cleavage: 0/253 — module flag never fired; recorded as the module reports it, never inferred.
- Oscillation: ZERO bursts in the single segment by the module burst rule — jumping cadence ~2.92 Hz present in the vertical channels, no jiggle proxy burst.

## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)
- hip_width_mask_norm: n=251, median 0.3907, IQR 0.0593 (15.18% of median), std 0.0859 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- shoulder_width_mask_norm: n=251, median 0.4407, IQR 0.0981 (22.26% of median), std 0.1015 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- waist_width_mask_norm: n=251, median 0.4981, IQR 0.1296 (26.02% of median), std 0.0827 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.
- chest_width_mask_norm: n=251, median 0.5537, IQR 0.1315 (23.75% of median), std 0.1005 — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.

## Overlay
- `overlays/v473_overlay.mp4` + peak stills at frames [0, 63, 126, 189, 249].
- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.
