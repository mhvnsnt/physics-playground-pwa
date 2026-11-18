# Universal Contact — Rollout Plan (top-five models)

Contract: `CONTACT-CONTRACT.md` (contact/v1). Proof model: Adri (DONE —
see `adri-contact.json`). This plan rolls the same asset out to the other
four top-five models in priority order, plus the new G8F Honeybebou model
when it exists. One system, per-model assets — never a per-clip hack.

Priority order (owner ranking 2026-11-16, by rig/facial capability):
1. Adri — DONE (this lane). 2. Kiriko. 3. Vielra. 4. Mae Okyra. 5. Megami.

## What "done" means per model

Each model gets, in order:
1. **Mouth asset** (`<model>-mouth.json` in `ceiling/w8w9/`): teeth
   (upper bind + lower jaw-local) + lips bind, Blender space, same format
   as `adri-mouth.json`. (Only Adri has one today.)
2. **Finger colliders**: core-p25 radii per finger segment + tip extents,
   measured from the model's own mesh with the same estimator
   (`eval_finger.py` geometry pass). Both hands.
3. **Cheek ROIs**: per-side vertex/triangle sets around the mouth corners
   (55 mm radius, cheek/jaw skin only), skinned per frame.
4. **Contact asset** (`contact/<model>-contact.json`, contact/v1) + a
   `contact` block in the model's preset pointing at it.
5. **Test clip + measures**: walk + slap + hook, per-frame pair table
   (same evaluator, clip-parametrized), projection residuals, own-eyes
   video check. The bar is the same everywhere: rigid pairs ≥ −0.2 mm
   every frame; lattice pairs judged on the render.

## Per-model state (verified 2026-11-18 against main)

| Model | Body capsules (`collision`) | Tongue tet | Mouth asset | Finger/cheek contact | Contact block | Test clip |
|---|---|---|---|---|---|---|
| Adri | 14 (W8/W9) | adri-tongue-tet.json (1,130 n / 4,530 t) | adri-mouth.json ✓ | MEASURED (this lane) | ADDED (this PR) | hook ×3 clips ✓ |
| Kiriko | 14/14 measured (W17) | kiriko-tongue-tet.json (376 n / 180 t) | MISSING | NOT BUILT | NOT BUILT | NOT BUILT |
| Vielra | 13/14 measured (W17) | vielra-tongue-tet.json (3,958 n / 10,740 t) | MISSING | NOT BUILT | NOT BUILT | NOT BUILT |
| Mae Okyra | 14/14 measured (W17) | MEASURED 634 n / 504 t but NO asset file (preset `asset: null`) | MISSING | NOT BUILT | NOT BUILT | NOT BUILT |
| Megami (v25) | 13/14 measured (W17) | megami-v25-tongue-tet.json (364 n / 558 t) | MISSING | NOT BUILT | NOT BUILT | NOT BUILT |
| Honeybebou (G8F, new) | — (model does not exist yet) | — | — | — | — | — (gated on the DAZ base unblock) |

Notes:
- The 13/14 capsule models (Vielra, Megami-v25) each have one capsule
  unmeasured by the p25 estimator — find and close that gap when the
  contact asset is built (the contact asset needs the full body set).
- Mae Okyra's tongue tet numbers exist in the preset but the file is not
  in the repo — rebuild it from the source mesh (same convex-hull + 3 mm
  voxel fill + 6-tet Kuhn split method as Adri, W8W9) and land the file
  before the Mae contact asset.
- The new G8F Honeybebou model gets the FULL stack (owner FINAL SPLIT
  2026-11-17 ~19:25 EST) — all physics/mechanics AND aesthetics — once
  the model exists. Its contact asset is built the same way, from its own
  mesh. It is NOT a copy of Adri's numbers: radii, ROIs, and teeth are
  per-model, never global.

## Test clip per model (walk + slap + hook)

Same three beats for every model, so the numbers compare:
- **Walk**: 2–3 s loop, arms swinging — tests body-capsule self-collision
  (thigh/shin, arm/torso, hand/thigh) at speed.
- **Slap**: hand-to-face contact, palm + fingers vs cheek — tests the
  lattice-skin demand (cheek ROI) under a fast impact.
- **Hook**: the two-hand hook beat (Lane 4 clip pattern) — tests the
  rigid pairs (fingers vs teeth/lips) at full engagement.
Each clip gets the same per-pair table + projection residuals + own-eyes
video check. A model passes when its rigid pairs clear the bar on all
three clips.

## Stream B boundary (do not duplicate)

Stream B (owner-fixes program) owns: B1 self-collision extension to all
five models + B2 Adri cleft containment — explicitly OWED, no lane
running. This rollout CONSUMES Stream B's work when it lands (its
self-collision assets feed the BODY rows of the contact asset) and does
not rebuild it. If Stream B lands first, the per-model contact asset
starts from its capsules; if this rollout lands first, Stream B consumes
the contact asset's body rows. Either way, one asset, no fork.

## Order of work

1. Kiriko mouth asset + finger/cheek + asset + 3 clips.
2. Vielra (same) + close the 14th capsule.
3. Mae Okyra (same) + rebuild + land the missing tongue-tet file.
4. Megami-v25 (same) + close the 14th capsule.
5. G8F Honeybebou when the model exists (gated on DAZ base unblock).

Each model lands as its own PR (contract + asset + measures + readback),
same as this one. No model is marked done on a promise — only on measured
pairs + projection residuals + own-eyes video.
