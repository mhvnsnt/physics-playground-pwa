# Video 428 — REPORT

## Source
- Lane: Acts-25 lane 4 (gaping). Pornhub viewkey 6754b41548543.
- Page-stated uploader: Rodrigo Amor.
- Title (page): "Gaping Her Ts Hole - Lola Morena".
- Metadata duration: 123 s.
- File: `v428.mp4` — 54,256,437 B, H.264 1920x1080, 30 fps, 123.17 s, 3695 frames,
  SHA-256 `72aede1ae39ed4f9d38e2a0fd2119457c022a5bb574fb653dea16418dac72e01`.
  No AV1 working copy needed (source already H.264).

## Content (from check frames + segment labelling)
- One woman (lead subject; male partner partly in frame, POV) across seated
  frontal, rear close-up, reclined frontal, and face-close framings.
  Intro card (REC on black) frames 0-94, non-person.
- Aperture episodes (ordinal proxy only, 0 not visible / 1 partial / 2 wide hold):
  E1 f600-1053 (20.0-35.1 s) partial-to-wide hold, peak f900;
  E2 f1054-1386 (35.1-46.2 s) partial hold, extreme close-up, peak f1220;
  E3 f1799-2188 (60.0-72.9 s) partial-to-wide hold, peak f1944;
  E4 f2189-2548 (73.0-84.9 s) wide hold peak then partial, peak f2400.
  Release = aperture leaves frame / framing change to frontal/face; no
  continuous width measurement exists and no closure is measured from these
  framings. Never cm.
- Full segment map: `segments_labeled.json` (12 segments).

## Tracks (3695 rows, every frame, full video)
- Pose, 33 landmarks: **3405/3695**. Face mesh, 478 landmarks: **1900/3695**;
  face blendshapes, 52 categories: **1900/3695**. Eyes/lips derived table:
  **1900/3695**. Hands, 2x21: **1524/3695** (1 hand: 1273, 2 hands: 251).
- Silhouette + body parameters: 3695 rows. Widths are 2D mask spans in
  pixels/normalised units, NOT cm; circumferences are pi x width proxies only.
- Face peaks (blendshapes, only where face visible): mouthPucker 0.9984 @f122,
  eyeLookUpLeft 0.9986 @f870, browInnerUp 0.9925 @f982, eyeBlinkLeft 0.9713 @f1027,
  browDownLeft 0.973 @f1033, jawOpen 0.9252 @f736, eyeBlinkRight 0.9642 @f680,
  mouthSmileLeft 0.8524 @f1021, mouthFrownRight 0.8394 @f811, mouthFunnel 0.494 @f1110.
  CheekPuff max 0.0072 — the known near-dead channel, NOT a real reading.
  NoseSneer max 0.0005 — dead channel. Blinks (eyeBlinkLeft crossings >0.5): 48.
- Jiggle/volume proxies (`v428_jiggle_volume.json`): hips_vertical amp 0.9488
  @ ~0.009 Hz, hips_horizontal 0.2363 @ ~0.036 Hz; hip-width amp 0.1736,
  waist-width 0.1598, chest-width 0.1585, shoulder-width 0.1754 (width
  oscillation includes camera/pose/framing motion, NOT tissue displacement).
  The hips_vertical figure is dominated by the large posture/framing changes
  (seated -> rear -> reclined -> face-close) across the 123 s, not by a
  sustained oscillation. Volume proxy (relative index only): mean 0.50548,
  std 0.22366, n=1564. Mass proxy: relative index only, never kg.

## Overlay + stills
- `overlays/v428_overlay.mp4` — full video, pose skeleton + face-mesh dots +
  hand dots, label bar "VIDEO 428 - ACTS-25 LANE 4 - GAPING".
- Peak stills (same draw routine): `v428_overlay_f0122.png` (mouthPucker peak),
  `v428_overlay_f0736.png` (jawOpen peak), `v428_overlay_f0900.png` (E1 peak),
  `v428_overlay_f0982.png` (browInnerUp peak), `v428_overlay_f1944.png` (E3 peak),
  `v428_overlay_f2400.png` (E4 peak).

## Catalog mapping
- Acts catalog: gaping / aperture hold-release — 4 hold episodes, peaks above.
  NOT a walk, NOT a dance, NOT a poke clip.
- Faces catalog: mouthPucker, jawOpen, browInnerUp, eyeLookUp, eyeBlink,
  mouthSmile = TRACKED here (pucker near maximum). CheekPuff / noseSneer =
  still OWED (dead channels in this tracker).
