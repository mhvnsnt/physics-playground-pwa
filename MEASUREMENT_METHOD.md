# Measured jiggle pass — method (2026-12-05)

Boss's order (2026-12-05 10:14): the tandem inventory flag "per-model
MEASURED physics wiring is mostly undone — profiles are build defaults,
only Daldri has a real per-chain measured jiggle record" is fixed by
running the measurement, not by rewording the flag.

## The reference (§8 Match the Reference)

The reference implementation is the Playground's own Daldri bake:
`tools/daldri/build2.py` in mhvnsnt/physics-playground-pwa, whose output
is `docs/daldri-jiggle-2026-11-03.json`. Its sim, replicated exactly:

- Driver: hips sway angle, keyframes 0 deg (frame 1) -> +4 (11) -> -4
  (21) -> 0 (31), smoothstep between keys, 10 fps, dt = 0.1, 31 frames.
- Per chain: 1-DOF spring-damper. target = driver_deg x scale;
  acc = (target - x) x stiff x dt - v x damp; v += acc x dt;
  x += v x dt; x clamped to +/-0.12 rad. max_rad / max_deg = max |x|.
- Daldri's per-category config: breast stiff 45 / damp 1.2 / scale
  0.022; cheek 50 / 1.3 / 0.018; thigh 65 / 1.6 / 0.010; belly 55 /
  1.5 / 0.008 (belly on tweak_spine — her file has no belly bone; that
  spine fallback is part of the reference method).

**Calibration proof:** this pass's re-implementation of that sim,
fed Daldri's config, reproduces her recorded max_deg EXACTLY for all
four categories: breast 6.55, cheek 5.54, thigh 3.18, belly 2.38.

## What is measured per character

For every character on the tandem pull list (33):

1. Her real GLB is parsed (served file from the Playground repo; for
   Megami the source-floor master GLB, 469 joints — her served build
   is a 54-joint reduction with no chain bones at all).
2. Chains are detected with the shared engine's own rules
   (lab/core/jiggle-engine.js categories/regexes/depth caps), limited
   to flesh chains: control-rig mechanisms are excluded (MCH-/ORG-/
   CON-/VIS-/WGT- roots; _fk/_parent/widget/handle/reparent/glue/
   offset/master roots), DEF- deform chains win duplicates.
3. Each chain's real length is measured from bone world positions in
   her file. Daldri reference chain lengths, measured the same way in
   her GLB: breast 0.2704 m, cheek 0.0442 m, thigh 0.4153 m,
   belly 0.2161 m.
4. Her per-chain config is length-scaled from the Daldri reference
   config for that category: stiff = stiff_ref x (L_ref / L);
   damp = damp_ref x sqrt(stiff / stiff_ref) (same damping ratio);
   scale = scale_ref x (L / L_ref). Clamps: stiff 20-120,
   damp 0.6-3.0, scale 0.004-0.040. Category mapping: butt uses the
   cheek reference (the engine's butt category is the cheek/glute
   chains); hair and tail use the breast reference, skirt the cheek
   reference — Daldri's record has no hair/tail/skirt chains, so the
   nearest measured analog is used and named in every such record.
5. The bake runs; the record holds per chain: stiff, damp, gravity
   -9.8, max_rad, max_deg (the measured cap), bones, chain length,
   settle time (extra frames run with driver at 0 until |x| falls
   below 10% of max).
6. The record is written to docs/<name>-jiggle-2026-12-05.json AND
   into her profile file (content/profiles/<name>.json) as
   "jiggle_measured", plus an engine-ready "jiggle" summary in the
   jiggle-engine applyProfile format (median stiff/damp; per-category
   sizes = her chain-length ratio vs Daldri, clamped 0.5-2.5;
   gravity 1.0 = engine scale for -9.8 m/s^2). Existing profile
   content is preserved; the two keys are added/replaced.

## Named exceptions (verified in-file, not assumed)

- Chatur and Menajerii: 52-bone Mixamo-style rigs whose full joint
  lists contain NO jiggle-chain bones. Measured via the reference's
  own spine fallback (Daldri belly pattern): one belly chain on the
  Spine bone, noted as fallback in their records.
- Megami: measured on the master GLB (source floor). Her served GLB
  has no chain bones — that reduction is the known served-build
  defect, not a measurement gap.
- 9 second-wave characters had no profile file in the repo (Mae
  Okyra, Juniper Actias, Matara Kan, Lizzy, Grussy, Desert Gobbo,
  Hara, Vielra, Da'ree). New profile files were created holding the
  measured jiggle sections; their body measurements are not yet
  taken and the files say so.

## Repo note

The Playground's own wiring checklist says suggested numbers are
confirmed by preview before being kept. These are not suggestions —
they are measurements from the repo's own reference bake — but the
lab preview confirmation step in docs/physics-wiring-status.md
still stands for in-app wiring; landing these files in the
physics-playground-pwa repo is a push still owed (staged here in the
XXXSL repo under physics-playground-measured/, mirroring repo paths
content/profiles/ and docs/).
