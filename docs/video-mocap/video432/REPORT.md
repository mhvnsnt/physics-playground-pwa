# Video 432 — REPORT

## Source
- Lane: Acts-25 lane 4 (gaping). Pornhub viewkey 65c3a36c60f52.
- Page-stated uploader: NowFaceBaby.
- Title (page): "Extreme anal gaping by NoFaceBaby".
- Metadata duration: 621 s.
- File: `v432.mp4` — 113,240,296 B, H.264 1290x720, 30 fps, 621.8 s, 18655 frames
  (scenecuts frame count; ffprobe duration 621.77 s),
  SHA-256 `376165c5a2218dd8f825dcbed22dc177d7484c931a7d0de9494c1d34dde488bf`.
  No AV1 working copy needed (source already H.264).
- Note: the video carries a "Fansly.com/NoFaceBaby" watermark matching the
  creator's handle; the Pornhub page is the sourced copy.

## Tracked window (episode window, NOT the whole video)
- Window: frames **450-3600** (15.0-120.0 s), 3150 frames tracked.
  Reason: opening gaping sequence — kitchen standing rear view, face 3/4
  visible, hand + plug framing (samples t=15-120 s); position change to
  floor kneeling at ~300 s is a segment boundary, excluded.
- **NOT TRACKED: frames 0-449** (intro) **and 3601-18654** (remainder incl.
  floor kneeling sequence from ~t=300 s), labelled NOT TRACKED, owed as
  follow-up. Nothing in this report describes frames outside the window.

## Content (from viewed s15 samples t=15, 30, 45, 60, 75, 90, 105, 120)
- One woman (lead subject, solo) in a kitchen, standing rear 3/4 view,
  face visible at times, hand + plug phase then toy-engaged standing
  (leaning on table).
- Aperture episodes (ordinal proxy only, 0 not visible / not in free display,
  1 partial / 2 wide hold):
  E1 f900 (30.0 s) partial, single viewed sample, peak f900.
  **No wide-hold episode is visible in any 15 s sample inside the tracked
  window** — the window is toy-engaged throughout, with one partial at f900.
  The free hold display, if any, lies in the NOT TRACKED remainder
  (kitchen partial work continues to t=180 s; floor sequence from ~t=300 s).
  No closure measured. Never cm.
- Segment map: `segments_labeled.json` (2 framing sub-segments inside the window).

## Tracks (3150 rows, every frame in the window)
- Pose, 33 landmarks: **2973/3150**. Face mesh, 478 landmarks: **978/3150**;
  face blendshapes, 52 categories: **978/3150**. Eyes/lips derived table:
  **978/3150**. Hands, 2x21: **1843/3150** (1 hand: 1631, 2 hands: 212).
- Face coverage is the best in this lane (978/3150) — face 3/4 visible
  through much of the kitchen standing sequence.
- Silhouette + body parameters: 3150 rows. Widths are 2D mask spans in
  pixels/normalised units, NOT cm; circumferences are pi x width proxies only.
- Face peaks (blendshapes, only where face visible): mouthPucker 0.9908 @f450,
  eyeLookUpLeft 0.9931 @f927, browInnerUp 0.9708 @f1426, eyeBlinkRight 0.942 @f929,
  browDownRight 0.9424 @f454, mouthSmileRight 0.9312 @f926, mouthFunnel 0.8002
  @f928, mouthFrownRight 0.7134 @f930, jawOpen 0.5683 @f491, mouthSmileLeft
  0.8105 @f800. CheekPuff max 0.0027, noseSneer max 0.0002 — dead channels.
  Blinks (eyeBlinkLeft crossings >0.5): 59.
- Jiggle/volume proxies (`v432_jiggle_volume.json`): hips_vertical amp 0.0769
  @ ~0.010 Hz, hips_horizontal 0.0297; hip-width amp 0.0725, waist-width
  0.1159, chest-width 0.12, shoulder-width 0.0819 (width oscillation includes
  camera/pose/framing motion, NOT tissue displacement). Volume proxy
  (relative index only): mean 0.24449, std 0.10287, n=2965. Mass proxy:
  relative index only, never kg.

## Overlay + stills
- `overlays/v432_overlay.mp4` — tracked window only (frames 450-3600),
  pose skeleton + face-mesh dots + hand dots.
- Peak stills (same draw routine): `v432_overlay_f0450.png` (mouthPucker peak),
  `v432_overlay_f0927.png` (eyeLookUp peak cluster), `v432_overlay_f1426.png`
  (browInnerUp peak), `v432_overlay_f0900.png` (E1 partial peak).
  (Stills f0897, f1010, f2341, f3467 also present in overlays/ from the
  parallel agent's overlay run — same draw routine, same window.)

## Catalog mapping
- Acts catalog: gaping / aperture hold-release — engagement + partial phase
  in the tracked window; the free wide-hold display is OWED in the
  remainder (frames 3601+). NOT a walk, NOT a dance, NOT a poke clip.
- Faces catalog: mouthPucker, eyeLookUp, browInnerUp, mouthSmile, eyeBlink =
  TRACKED here (best face coverage in the lane). CheekPuff / noseSneer =
  still OWED (dead channels).
- Owed follow-up: frames 0-449 and 3601-18654 untracked.
