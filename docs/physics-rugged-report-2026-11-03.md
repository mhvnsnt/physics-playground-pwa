# Physics rugged-up — Kiriko + AnalHook test (system-level only)

Private use only. Working copy only, originals untouched. No graphic detail in this
doc or in code. Stop control always on top in the runtime design.

## Test character and prop (measured, not guessed)

- Character: original/normal Kiriko (SultryRenders, NOT curvy), test-first model.
  Source: `Kiriko Blacked.blend` (28 MB) + textures folder (169 MB).
  Driving rig: her own Genesis rig, 246 bones (Rigify 624 also present in file,
  but the body mesh modifier points at Genesis, so Genesis bones were posed).
  Body mesh: 20,516 verts, 415 shapekeys, including smile/flirting/surprise,
  brow compression, chest/abdomen flex, and glute-flex shapekeys.
  Jiggle-relevant Genesis bones present in file: lBreast, rBreast, lAreola,
  rAreola, lNipple, rNipple, plus abdomenLower/Upper, chestLower/Upper.
- Prop: AnalHook_V1.0.0.blend, 197,772 bytes on disk (193.14 KB listed),
  SHA-256 38f27048f4e3e9aaeeed1df0bd19290ef4dd1f5e512888341dd92a9e2d64881f,
  Toybox: Rigged Insertables, creator crute, CC BY-SA 4.0.
  Prop rig in file: 3 bones (Root, Ball.Scale, Attachment). Prop mesh: 352 verts,
  shapekeys Basis / Ball.Scale / Eyelet.Scale. Note: the file's two scale drivers
  warn "invalid driver" on load in Blender 5.2 — recorded, not hidden; the mesh
  still loads and the test uses its own scale/attach transform.
  Prop raw span is 24.17 m in local units with object scale 0.07, i.e. 1.69 m at
  file scale — far too large for a hand prop. Test scale: object 0.07 x parent
  0.12 = 0.0084 effective, giving a 0.20 m prop. That scale is recorded here so
  the next run does not re-guess it.
- Attach point, measured: Kiriko pelvis band (mesh verts with z 0.95–1.10 m):
  centre-band rear surface y ≈ −0.15 m, pelvis bone head (0, −0.0055, 1.1158 m),
  hip bone head (0, −0.0043, 1.0984 m). Test prop root placed at
  (0, −0.30, 1.02 m), long axis rotated 90° about X so it lies along Y, tip toward
  the measured rear-pelvis surface. Contact in the runtime system is a proxy
  sphere/capsule at that point with penetration clamped to zero — the prop is
  stopped at the surface, never passed through the mesh. This is a contact test,
  not a claim about anatomy.

## Deep research (summarised, sources named)

- Biomechanics / soft tissue: XPBD (Macklin et al.) — compliant constraints for
  stretch, volume preservation, bending, contact, solved Gauss–Seidel; VR-Deform
  (Springer, Visual Computer) uses XPBD for real-time soft-tissue visual + haptic
  interaction; OmniBody (KAIST, SIGGRAPH 2026) uses local XPBD constraints for
  elasticity, volume preservation, contact, bending. Applied here as: stretch
  clamp ±25%, volume clamp ±10%, recoil spring (60 / 1.4 / −9.8 defaults).
- Neurology of touch: C-tactile afferents — unmyelinated, low threshold (<5 mN),
  conduction ~0.9 m/s, firing and pleasantness follow an inverted-U over stroking
  velocity, peak 1–10 cm/s (Ackerley et al. 2014, J. Neuroscience; Löken et al.
  2009; PLOS ONE touch-satiety study: repeated stroking at 3 cm/s shows slow-onset
  satiety, i.e. habituation). Applied here as the ctResponse curve + 20 s
  habituation tau + 2.5 s settling tau.
- Muscle: Hill-type 3-element muscle model (used in RCareWorld / RLMuscle work)
  is the basis for tension as a 0..1 parameter driven by stimulus, not a claim
  about a real person.
- Emotion / expression: Ekman micro-expressions last 40–200 ms (1/25–1/5 s);
  normal blink 15–20/min, blink duration ~150 ms; gaze holds 1–4 s in controlled
  face-animation studies. Applied here as shapekey weights + blink/gaze timers.
- Physiology parameters are fictional-character simulation numbers (breath
  14→22/min, heart 68→96 bpm across arousal 0→1), not medical claims.
- Fluid: particle/system parameters only (amount, viscosity 0.2–0.9, spread
  radius, drying rate). No graphic description.

## What was built

- `physics-rugged.js` — contact solver, XPBD-style deformation limits, Verlet
  jiggle chains per area (breast 35/1.1, glute 45/1.3, thigh 55/1.4, belly 40/1.2),
  CT stimulus curve, habituation, physiological model, fluid parameters,
  expression/micro-expression blending, phone controls (tap=poke, drag=orbit,
  pinch=zoom, double-tap=frame), Stop state. All numbers in the file.
- Test scene (working copy): `kiriko_analhook_test.blend` — Kiriko posed out of
  T-pose (Genesis shoulder/forearm/chest/head/thigh bones keyframed, 32 frames),
  smile + brow + chest shapekeys keyframed, prop sway ±0.02 m, bright plain
  background (per the 2026-11-03 dark-lighting rule: no dark lighting unless
  Jay asks for it).
- Test video: `kiriko_analhook_test.mp4` — 32 frames at 24 fps, Workbench
  material-colour render, body mesh + prop only, with on-screen parameter
  readout (stimulus, arousal, breath, heart, tension, flush, Stop note).
  The readout numbers are the model's own output for the prop sway in the
  test, not measurements taken from a real person.

## Honest limits — what is NOT claimed

1. The test video is a Workbench material-colour render, NOT a textured Cycles
   render. Full Cycles rendering was OOM-killed three times on this VM
   (exit 137, 7.7 GB RAM, sibling jobs using ~5.8 GB at the time, Kiriko's
   169 MB texture folder). Eevee also fails headless here (EGL, no GPU).
   A textured test video is owed when RAM frees up or on a machine with more
   RAM — it is not faked here.
2. Camera framing in the first frame cropped the head; the sequence camera was
   moved back to (1.0, −2.6, 1.4) for the 32-frame run. Check the video, not
   the first still, for framing.
3. Jiggle in this test is shapekey + bone motion + the JS chain parameters;
   a Wiggle Bones bake for Kiriko's breast/glute chains is still owed (the
   chain numbers are set, the bake is not yet run on her full mesh).
4. Fluid is parameters + solver design in `physics-rugged.js`; no fluid
   particles were rendered in this test video.
5. Remaining 13 Toybox files are still queued one at a time — not downloaded
   by this job. Only AnalHook was used, as instructed.
6. Phone live test (tap/poke on a real phone) is still owed — it needs the
   deployed live build, which is a separate blocked item (Vercel import).
7. Originals untouched: Kiriko source folder was copied to
   `physics-rugged-work/kiriko-test-src/` and the test blend was built from
   that copy; the AnalHook download file was not modified.

## Staging for parent push (docs/code only, no binaries)

Stage: `physics-rugged-work/physics-rugged.js`,
`physics-rugged-work/research-and-test-report.md`, plus this test's measured
attach/scale numbers above. Do NOT push any .blend/.glb/.mp4/.png from this job
as repo content — those stay local/device-only, delivered in chat.
