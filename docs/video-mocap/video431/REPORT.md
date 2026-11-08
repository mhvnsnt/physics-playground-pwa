# Video 431 — REPORT

## Source
- Lane: Acts-25 lane 4 (gaping). Pornhub viewkey 6529cffdd2a65.
- Page-stated uploader: apocalypsex369.
- Title (page): "POV Anal fuck leaves her ass gaping and asking for more."
- Metadata duration: 563 s.
- File: `v431.mp4` — 145,970,975 B, H.264 1280x720, 29.97 fps, 563.4 s, 16885 frames,
  SHA-256 `b140d9363025a40f2dc4b909c0c01d81abc03dff5bcfa246519090addbc26fa0`.
  No AV1 working copy needed (source already H.264).

## Tracked window (episode window, NOT the whole video)
- Window: frames **450-3600** (15.0-120.1 s), 3150 frames tracked.
  Reason: opening gaping sequence — rear close-up hold display (samples
  t=15, 30, 75, 120 s) with face/lounge shots between; peak wide hold ~f3600.
- **NOT TRACKED: frames 0-449** (intro) **and 3601-16884** (remainder),
  labelled NOT TRACKED, owed as follow-up. Nothing in this report describes
  frames outside the window.

## Content (from viewed s15 samples t=15, 30, 45, 60, 75, 90, 105, 120)
- One woman (lead subject; male partner partly in frame, POV/hand) across
  rear close-up hold display, face/upper-body lounge shots, and partnered
  rear/lounge framing.
- Aperture episodes (ordinal proxy only, 0 not visible / not in free display,
  1 partial / 2 wide hold):
  E1 f450-1350 (15.0-45.0 s) partial hold, hand then free, peak f1350;
  E2 f2250 (75.0 s) wide hold, single viewed sample, peak f2250;
  E3 f3600 (120.0 s) wide hold at window end, peak f3600.
  E2/E3 extents are NOT claimed beyond the viewed frame. Release = framing
  change to face/lounge or partner engagement; no closure measured. Never cm.
- Segment map: `segments_labeled.json` (7 framing sub-segments inside the window).

## Tracks (3150 rows, every frame in the window)
- Pose, 33 landmarks: **2008/3150**. Face mesh, 478 landmarks: **385/3150**;
  face blendshapes, 52 categories: **385/3150**. Eyes/lips derived table:
  **385/3150**. Hands, 2x21: **1332/3150** (1 hand: 1104, 2 hands: 228).
- Face is visible only in stretches (window start f450-490s and the f1800
  lounge shot, plus f815-830); rear close-up dominates, so face channels
  are measurable only there — real gaps, not filled.
- Silhouette + body parameters: 3150 rows. Widths are 2D mask spans in
  pixels/normalised units, NOT cm; circumferences are pi x width proxies only.
- Face peaks (blendshapes, only where face visible): mouthPucker 0.8258 @f485,
  jawOpen 0.8932 @f474, browInnerUp 0.8954 @f456, browDownRight 0.9455 @f486,
  eyeBlinkLeft 0.9725 @f474, eyeLookUpLeft 0.9973 @f474, mouthSmileRight 0.9005
  @f818, mouthSmileLeft 0.756 @f815, mouthFunnel 0.6933 @f474, mouthFrownRight
  0.0731 @f541. CheekPuff max 0.0081, noseSneer max 0.0001 — dead channels.
  Blinks (eyeBlinkLeft crossings >0.5): 3.
- Jiggle/volume proxies (`v431_jiggle_volume.json`): hips_vertical amp 0.7251
  @ ~0.015 Hz, hips_horizontal 0.6616 @ ~0.060 Hz; hip-width amp 0.2012,
  waist-width 0.1943, chest-width 0.196, shoulder-width 0.2398 (width
  oscillation includes camera/pose/framing motion, NOT tissue displacement;
  the hip figures are dominated by the posture/framing changes across the
  window). Volume proxy (relative index only): mean 0.52019, std 0.25422,
  n=1002. Mass proxy: relative index only, never kg.

## Overlay + stills
- `overlays/v431_overlay.mp4` — tracked window only (frames 450-3600),
  pose skeleton + face-mesh dots + hand dots.
- Peak stills (same draw routine): `v431_overlay_f0474.png` (jawOpen/eyeLookUp
  peak cluster), `v431_overlay_f0818.png` (mouthSmile peak), `v431_overlay_f1800.png`
  (face lounge shot), `v431_overlay_f2250.png` (E2 wide-hold peak),
  `v431_overlay_f3600.png` (E3 wide-hold peak at window end).
  (Stills f0917, f2225, f3090, f3433 also present in overlays/ from a parallel
  agent's overlay run of the same window with the same draw routine — the
  first joint run wrote a corrupt mp4 (two writers, 1456 damaged-block errors
  on decode); the mp4 on disk now is a single-writer clean re-render,
  verified 0 decode errors, 3151 frames.)

## Catalog mapping
- Acts catalog: gaping / aperture hold-release — 1 partial-hold episode + 2
  wide-hold peaks in the tracked window. NOT a walk, NOT a dance, NOT a poke clip.
- Faces catalog: mouthPucker, jawOpen, browInnerUp, eyeLookUp, mouthSmile =
  TRACKED here (visible stretches only). CheekPuff / noseSneer = still OWED
  (dead channels).
- Owed follow-up: frames 0-449 and 3601-16884 untracked.
