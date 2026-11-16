# Video 429 — REPORT

## Source
- Lane: Acts-25 lane 4 (gaping). Pornhub viewkey 6655b74aa52b0.
- Page-stated uploader: alexbreecooper.
- Title (page): "BBC Extreme Anal - AlexBreeCooper vs Hankey's 11 inch thick XXL BBC Dildo".
- Metadata duration: 433 s.
- File: `v429.mp4` — 132,931,172 B, H.264 1280x720, 30 fps, 433.4 s, 13002 frames,
  SHA-256 `808bccfdbf6c0a05ace54184d2ae52b66bcf1dde8a1cc7e998d21dfc82029c00`.
  No AV1 working copy needed (source already H.264).

## Tracked window (episode window, NOT the whole video)
- Window: frames **10800-13002** (360.0-433.4 s), 2202 frames tracked.
  Reason: final gaping episode — close-up + rear hold/display after toy use
  (samples t=375, 405, 420 s).
- **NOT TRACKED: frames 0-10799** (prep/toy handling), labelled NOT TRACKED,
  owed as follow-up. Nothing in this report describes frames outside the window.

## Content (from viewed s15 samples t=360, 375, 390, 405, 420)
- One woman (lead subject, solo) in a bathroom setting; toy present in frame
  for the first part of the window, set aside for the final hold display.
- Aperture episodes (ordinal proxy only, 0 not visible / not in free display,
  1 partial / 2 wide hold):
  E1 f12150-13002 (405.0-433.4 s) wide hold display, peak f12150; hold continues
  to the end of the video — no release and no closure is observed inside the
  window. Frames 10800-12149: toy engaged (frontal kneeling, frontal close-up,
  rear view), aperture not in free display. Never cm.
- Segment map: `segments_labeled.json` (4 framing sub-segments inside the window).

## Tracks (2202 rows, every frame in the window)
- Pose, 33 landmarks: **2041/2202**. Face mesh, 478 landmarks: **32/2202**;
  face blendshapes, 52 categories: **32/2202**. Eyes/lips derived table:
  **32/2202**. Hands, 2x21: **459/2202** (1 hand: 339, 2 hands: 120).
- Face is visible only in the first ~30 frames of the window (frontal framing,
  f10800-10831); the rest is rear framing, so face channels are measurable
  only there — real gaps, not filled.
- Silhouette + body parameters: 2202 rows. Widths are 2D mask spans in
  pixels/normalised units, NOT cm; circumferences are pi x width proxies only.
- Face peaks (blendshapes, f10800-10831 only): mouthPucker 0.941 @f10806,
  browDownLeft 0.9553 @f10809, eyeLookUpLeft 0.8758 @f10818, eyeLookUpRight
  0.8531 @f10818, eyeBlinkRight 0.6809 @f10808, browDownRight 0.7559 @f10807,
  browInnerUp 0.4326 @f10831, mouthFrownRight 0.3338 @f10809, mouthFunnel
  0.2734 @f10807, jawOpen 0.0728 @f10810 (small — mouth mostly closed/puckered
  in the visible stretch). CheekPuff max 0.0003, noseSneer max 0.001 — dead
  channels. Blinks (eyeBlinkLeft crossings >0.5): 0 in the visible stretch.
- Jiggle/volume proxies (`v429_jiggle_volume.json`): hips_vertical amp 0.1185
  @ ~0.015 Hz, hips_horizontal 0.0737; hip-width amp 0.178, waist-width 0.1681,
  chest-width 0.204, shoulder-width 0.1992 (width oscillation includes
  camera/pose/framing motion, NOT tissue displacement). Volume proxy
  (relative index only): mean 0.22476, std 0.17126, n=2035. Mass proxy:
  relative index only, never kg.

## Overlay + stills
- `overlays/v429_overlay.mp4` — tracked window only (frames 10800-13002),
  pose skeleton + face-mesh dots + hand dots.
- Peak stills (same draw routine): `v429_overlay_f10806.png` (mouthPucker peak),
  `v429_overlay_f12150.png` (E1 wide-hold peak), `v429_overlay_f12600.png`
  (hold continuing), `v429_overlay_f10818.png` (eyeLookUp peak).

## Catalog mapping
- Acts catalog: gaping / aperture hold-release — 1 wide-hold episode in the
  tracked window (405.0-433.4 s), preceded by toy-engaged framing. NOT a walk,
  NOT a dance, NOT a poke clip.
- Faces catalog: mouthPucker, browDown, eyeLookUp = TRACKED here (first 30
  frames of the window only). CheekPuff / noseSneer = still OWED (dead channels).
- Owed follow-up: frames 0-10799 (prep/toy handling) untracked.
