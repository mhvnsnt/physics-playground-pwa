# Model test verdicts

Render method: Blender 5.2 headless, Cycles 32 samples + denoising, bright
background, 480x480, 8 frames per clip. EEVEE and Workbench crash headless
here (no GPU, EGL errors) — Cycles only. Framing fix for next runs: camera
distance height x 1.1 (these runs used x 1.6, figure ~45% of frame height).

## v01-kiriko — spine stretch — PARTIAL PASS
- Clip: RETARGETED_v01_kiriko, 690 keyframes, tests/v01-kiriko-cycles/
- Plays, textured, no T-pose freeze, arms/torso move.
- Fault: spine hinge reads weakly; figure stays mostly upright. Cause: 2D-proxy
  one-axis rotations at 0.5 scale, clamped.
- Improvement demanded: re-retarget with larger spine scale and/or a second
  axis, or a 3D pose pass; re-render and re-judge. Check foot planting.

## v03-kiriko — jiggle — PASS WITH NOTES
- Clip: RETARGETED_v03_kiriko, 192 keyframes, tests/v03-kiriko-cycles/
- Torso turn/bend reads clearly in later frames; arms move but stay fairly
  straight (same 2D-proxy limit); figure textured and grounded.
- Fault: face frozen (no face layer in any body retarget).
- Improvement demanded: layer face/blink/gaze from the face tracks onto the
  body clip, then re-render.

## All other clips — NOT render-tested
- 203 clips: header-verified only (action, channels, keyframes in library.json).
- No Qhala/Daldri/Pond/Jessy clips exist (no bone maps yet) — NEEDS-BAKE,
  never substitute another model's clip.
