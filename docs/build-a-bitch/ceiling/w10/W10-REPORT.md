# W10 — FSMP (Faster HDT-SMP) port for Adri

**Status: LANDED — R5 steps 1–5 complete. Tests 25/25 pass. Proof video: see §Proof.**

Owner decision 2026-11-16 ~20:42 EST: **Option A — ACCEPT GPL-3.0 for the
physics module, port FSMP directly.** The physics module stays GPL-3.0
with its LICENSE carried, never ported-and-closed.

## What this is

A JavaScript port of FSMP (Faster HDT-SMP, the Skyrim soft-body physics
system) onto Adri, running on Ammo.js (Bullet) in the PP web runtime.
FSMP uses **no btSoftBody** — it is a custom constraint network over
Bullet rigid bodies: one btRigidBody per physics bone, cone-twist /
generic-6DoF / custom stiff-spring constraints, per-vertex/per-triangle
colliders fitted to the body. The port is faithful to the C++ loader and
solver loop (study reports S1–S4, with file:line citations from the
on-disk clones), with the carrier adaptations the Ammo.js IDL forces
documented in §Carrier adaptations.

## Architecture (one system, no second physics)

- **FSMP is the bone-chain layer.** `fsmp.mjs` (core) + `fsmp-xml.mjs`
  (reader) + `fsmp-frame.mjs` (frame pipeline) + `fsmp-spring.mjs`
  (stiff-spring force) + `fsmp-collision.mjs` (HDT custom collision).
- **XPBD is the skin/tongue layer** (W8/W9, PR #209). FSMP does not
  duplicate it: the cheek mesh follows the simulated lattice bones by
  skinning (the W7 cheek-tent-verlet pattern), and the tongue tet mesh
  is the skin layer under the FSMP tongue bone chain.
- **SquishyFX owns fat jiggle** (PR #205). FSMP owns the bone chains.
  Both read the same preset (`docs/build-a-bitch/squishyfx/presets/adri.json`,
  `fsmp` block — an extension, never a second schema).

## Adri coverage (`adri-fsmp.xml`: 52 bones, 158 constraints, 0 warnings)

| Zone | Bones | Notes |
|---|---|---|
| Cheek lattice | 38 virtual bones (5×4 per cheek, parented to `head`) | Face-2 patch (61 verts/side) skinned to the 3 nearest lattice bones. DERIVED mass/inertia 0.1 kg / 5; gravity-factor 0 (adhered to the skull); 6DoF ±10 mm / ±0.2 rad, linearStiffness 20. |
| Breast chains | 6 real bones (pectoral → breast → areola → nipple, both sides) | Shipped tassel values; 6DoF translation locked, swing ±0.6 rad, angularStiffness 30 (DERIVED). |
| Tongue chain | 4 real bones (tongue01–04) + lowerJaw anchor | DERIVED mass 0.015 kg each (~70 g tongue / 4 bones); 6DoF ±0.6 rad, angularStiffness 10. Teeth collision is the fsmp-tongue.mjs pass, not XML. |

## Measured results (all from `node --test fsmp.test.mjs` and `bench-adri.mjs`, 2026-11-17)

- **Tests: 25/25 pass** (16 core + 5 Naturalis + 2 CBPC + 2 tongue).
- **Benchmark (600 frames, head static, 52 bones / 158 constraints):**
  load 78.4 ms; stepFrame mean 12.9 ms/frame, p95 62.4 ms, max 302 ms
  (shared 1.5-CPU VM — timing is noisy; the 47-bone run measured
  ~2.3 ms/frame mean; the proof renders offline). Max dynamic-bone
  displacement 5.20 mm (lNipple — the breast rest equilibrium, ~3–5 mm,
  not instability). Cheek worst 0.00 mm (L) / 0.01 mm (R); breast worst
  2.90 / 2.94 mm.
- **Hook perturbation (8 mm lateral on fsmp_cheek_R_r0_c2):** peak
  7.47 mm, neighbour peak 0.91 mm, settles 0.52 s (frame 31).
- **Breast jiggle (lNipple −20 mm in y):** returns to ~3.6 mm in 0.5 s,
  plateaus at the ~3–5 mm rest equilibrium.
- **Naturalis rules** (clean-room own-build from the public spec;
  the plugin was never pulled): 0.2 N × 30f poke — inward displacement
  11.60 mm (off) → 8.04 mm (on, Depth Physics); R patch volume loss
  2.1% → 0.5% (on, Mesh Pressure). Gains DERIVED-AND-LABELLED
  (pressureGain 20, distortGain 2, depthGain 3).
- **CBPC spheres** (clean-room own-build; CBPC source NOT LOCATED,
  methods-only): 340 rest pairs checked, worst gap 52.5 mm (lBreast vs
  DEF-upper_arm.L). Rest drift with CBPC on (60f): 0.03 mm. Clip test
  (lBreast teleported to the arm-sphere centre): final distance
  181.8 mm vs 129.5 mm surface — pushed out.
- **Tongue sliding** (W8W9 teeth SDF, 120 probes): tongue03 rest sdf
  16.39 mm vs radius 9.9 mm (6.5 mm clearance, no rest overlap). Clip
  test (teleport into the teeth + 0.3 m/s lateral velocity, 30f): end
  sdf 16.41 mm (rest 16.39), slide x 20.1 mm. Rest drift (60f): 1.66 mm.

## Carrier adaptations (Ammo.js vs stock Bullet — all documented, none silent)

1. `btGeneric6DofSpring2Constraint` NOT EXPOSED → the port uses
   `btGeneric6DofSpringConstraint` (v1). No `getRotationalLimitMotor` /
   `setFrames` / `enableMotor` / `setServo` / `setServoTarget` — the port
   uses `setParam` ERP/CFM on all 6 axes + per-axis
   stiffness/damping/equilibrium/enableSpring.
2. `RO_XYZ` NOT EXPOSED → literal 0. `CF_KINEMATIC_OBJECT` /
   `DISABLE_DEACTIVATION` not exposed → literals 2 and 4.
3. Solver info exposes ONLY numIterations / splitImpulse /
   splitImpulsePenetrationThreshold — FSMP's erp2 = 0.15, globalCfm =
   0.001 and SOLVER_SIMD-only (no warm-starting) cannot be applied;
   Bullet defaults apply (erp2 0.2, globalCfm 0, default solver mode).
4. `btPersistentManifold` exists but `dispatcher.getNewManifold` is
   undefined → collision response is direct positional correction in JS
   (the HDT substrate + the CBPC pass), not manifold injection.
5. `btTransformUtil` undefined → `calculateVelocity` implemented in JS.
6. `world.clearForces` undefined → cleared per body.
7. `getInvMass` / `getInvInertiaDiagLocal` / `setInvInertiaDiagLocal`
   NOT exposed → mass/inertia tracked in JS.
8. **Kinematic + centroid-offset interaction (the 56 m explosion,
   diagnosed and fixed):** on this Ammo build a kinematic body's
   transform during the step is re-derived from its MOTION STATE — the
   port's `setRigTransform` sets world + interpolation + motion-state
   transforms together. Dynamic bodies respect `setWorldTransform` alone.
9. `setParam` indices: Bullet `btConstraintParams` are ERP=1,
   STOP_ERP=2, CFM=3, STOP_CFM=4 (the first draft had them wrong twice;
   the wrong order sagged the cheek lattice 42 mm through its ±10 mm
   limits — verified by the bench).
10. `calcFrame` was NOT in the first draft — the C++ derives BOTH
    constraint frames from the bones' CURRENT transforms at load
    (`hdtSkyrimSystem.cpp:1178-1238`). Without it, identity frames pull
    the bodies to coincide. Implemented (all six branches).
11. `getMotorFactor` has NO definition on disk (only the call site in
    `hdtStiffSpringConstraint.cpp:92-93`) — the S2 per-frame direct-force
    workaround stands, with the missing `mot_fact` (ERP-scaled motor
    factor) as its known delta. Check Bullet 3.25
    `btTypedConstraint.h/.cpp`.

## Known gaps (recorded, not hidden)

- CBPC correction is once per frame: a teleport-to-centre case
  transiently re-penetrates (min 44.5 mm over the run) while the 6DoF
  pulls the bone back through the sphere. A real swing approaches
  gradually and the per-frame correction keeps it out.
- Teeth SDF is BIND-POSE only (the lower teeth move with the jaw; the
  proof runs the jaw static) and coarse (10 mm grid, first-order
  gradient). Lips are not in this SDF (teeth only).
- Bullet `ci` defaults when the XML omits a field are NOT ESTABLISHED
  on disk — the port REQUIRES all needed bone fields explicit in the XML
  (missing any throws, naming the field).
- `<collision-filter>` is DEAD in FSMP (parsed, never read) — the port
  does not implement it; CBPC `excludes` is the working equivalent.
- This FSMP XML was Adri-only until 2026-11-17 (L1b): Kiriko is now
  covered by `kiriko-fsmp.xml` (47 bones, 146 constraints, 0 warnings)
  + `kiriko-cheek-grid.json` (37 virtual bones), generated from the
  served Kiriko.glb by `gen-cheek-grid-kiriko.mjs` — the same pipeline
  (generator + XML), per model. Kiriko ships breast chains + cheek
  lattice only: its tongue chain and CBPC fit do NOT exist yet (the
  tongue pass needs a Kiriko teeth SDF + tongue anchors; Adri's SDF is
  bind-pose Adri geometry and CBPC spheres are fitted to Adri's breast
  — reusing them for Kiriko would be wrong, so the lab attaches Kiriko
  with `enableTongue=false, enableCbpc=false`). The served-Megami morph
  repair is the proof-quality lane's job, not this one.

## C-36 close-out — the GLB bridge IS the W10 port + `lab/core/fsmp.js` (2026-11-17, L1b)

C-36 (audit): "missing named GLB-bridge module OR recorded close-out
that W10 port IS the bridge." Closed out as the latter, with the module
named: the bridge is **two pieces, no third module needed** —

1. `docs/build-a-bitch/ceiling/w10/` — the port itself (ESM, THREE-free):
   `fsmp.mjs` + `fsmp-xml.mjs` + `fsmp-frame.mjs` + `fsmp-spring.mjs` +
   `fsmp-collision.mjs` + `fsmp-naturalis.mjs` + `fsmp-cbpc.mjs` +
   `fsmp-tongue.mjs`. It reads a per-model physics XML and drives
   Ammo rigid bodies; it knows nothing about three.js or GLBs.
2. `lab/core/fsmp.js` — the thin UMD runtime hook (`window.FSMP`,
   `attach(THREE, skinnedMesh, options)`): the skeleton adapter
   (three.js bones <-> port skeleton interface, incl. the virtual
   cheek bones parented to `head`), the asset loading (XML + grid +
   CBPC + tongue + SDF, per-model filenames via `options.assets`),
   and the per-frame step + writeback into the three.js skeleton.

The per-model evidence that this bridge generalizes (not Adri-only):
`kiriko-fsmp.xml` + `kiriko-cheek-grid.json`, generated from the served
Kiriko.glb (Genesis 8, 246 joints) by `gen-cheek-grid-kiriko.mjs`, and
the live lab `lab/lab-fsmp.js` attaching FSMP to Adri AND Kiriko in
the PWA (PerfLoad `physics` group). The generator, not a hand-written
file, is what makes the next model a pipeline run instead of a new
port: anchors + Face prim + output names per model, same math.
Generalization limits (honest): Kiriko tongue + CBPC are open
follow-ups (see Known gaps above); a model with no FSMP XML gets no
attach — the lab says so instead of attaching the wrong model's
physics.

## C-18 decision — custom Bullet deformable build DROPPED (2026-11-17, L1b)

C-18 (audit): "custom Bullet deformable build NOT STARTED, bypassed by
FSMP — build-vs-drop decision owed." **Decision: DROP.** Evidence,
empirical, not argued from version strings: the vendored kripken
Ammo.js was probed live (Node probe + `lab/lab-ammo.js` + the
`ammo: vendored build has no btDeformable classes` test in
`fsmp.test.mjs`) — 1,723 exports, **ZERO matching /deform/i**: no
`btDeformableBody`, `btDeformableMultiBody`, `btDeformableRigidBody`,
`btDeformableContactProjection`. A custom Emscripten build of Bullet's
deformable branch would be a separate toolchain project (Bullet fork
build + bindings + maintenance), not a ceiling-item step. The
deformable behavior the ceiling item needed is already delivered by
other layers: FSMP rigid-body bone chains (this report), the XPBD
skin/tongue layer (W8W9), SquishyFX fat jiggle — plus Ammo's own
soft-body, which the vendored build DOES export (`btSoftBody`,
`btSoftBodyHelpers` incl. CreateEllipsoid/Patch/Rope/FromTriMesh,
`btSoftBodyWorldInfo`, `btSoftRigidDynamicsWorld`,
`btGeneric6DofSpringConstraint`; smoke test constructs + steps clean).
`lab/core/ammo-loader.js` (`window.AmmoLoader.load/probe`) is the
standalone loader for that soft-body path. If a future lane needs true
FEM-style deformables, it starts from this probe result — not from
zero.

## Files

| Path | What |
|---|---|
| `docs/build-a-bitch/ceiling/w10/fsmp.mjs` (+ `fsmp-xml.mjs`, `fsmp-frame.mjs`, `fsmp-spring.mjs`, `fsmp-collision.mjs`, `fsmp-naturalis.mjs`, `fsmp-cbpc.mjs`, `fsmp-tongue.mjs`) | The port (ESM, THREE-free, Node-tested) |
| `docs/build-a-bitch/ceiling/w10/fsmp.test.mjs` | 29 tests (`node --test`) — 25 original (paths fixed to the repo layout, 2026-11-17) + 4 Kiriko/Ammo (L1b) |
| `docs/build-a-bitch/ceiling/w10/adri-fsmp.xml` | Adri physics XML (52 bones, 158 constraints, 0 warnings) |
| `docs/build-a-bitch/ceiling/w10/kiriko-fsmp.xml` | Kiriko physics XML, Genesis 8 (47 bones, 146 constraints, 0 warnings; breast + cheek only — no tongue/CBPC yet) |
| `docs/build-a-bitch/ceiling/w10/kiriko-cheek-grid.json` | Kiriko cheek lattice + weights + anchor rest poses (37 virtual bones) |
| `docs/build-a-bitch/ceiling/w10/gen-cheek-grid-kiriko.mjs` | Kiriko generator (meshopt decode + KHR dequant + full bind-pose skinning; see header) |
| `docs/build-a-bitch/ceiling/w10/cheek-grid.json` | Cheek lattice + weights + anchor rest poses |
| `docs/build-a-bitch/ceiling/w10/adri-cbpc.json` | CBPC spheres + dynamic radii + excludes |
| `docs/build-a-bitch/ceiling/w10/tongue-anchors.json` | Tongue chain rest poses + radii |
| `docs/build-a-bitch/ceiling/w10/adri-teeth-sdf-probes.json` | W8W9 teeth SDF probes (copy; source: `docs/build-a-bitch/ceiling/w8w9/adri-teeth-sdf-probes.json`) |
| `docs/build-a-bitch/ceiling/w10/gen-cheek-grid.mjs`, `gen-cbpc.mjs`, `gen-tongue.mjs` | Generators (the XML/assets are generated from the GLB, not hand-written) |
| `docs/build-a-bitch/ceiling/w10/study/S1–S4-*.md`, `study/fsmp-example-tassel.xml` | Study reports (file:line citations from the on-disk clones) |
| `docs/build-a-bitch/ceiling/w10/vendor/ammo/` | Ammo.js (ammo.wasm.js + ammo.wasm.wasm + LICENSE, zlib) |
| `docs/build-a-bitch/ceiling/w10/LICENSE` | GPL-3.0 (FSMP) |
| `docs/build-a-bitch/ceiling/w10/VERSION-PIN.md` | Source pins + units decision |
| `docs/build-a-bitch/squishyfx/presets/adri.json` | Extended with the `fsmp` block (same schema, no second schema) |
| `lab/core/fsmp.js` | Runtime hook — thin UMD loader (`window.FSMP`), `attach(THREE, skinnedMesh, options)` — per-model `options.assets` + gated CBPC/tongue fetches (L1b 2026-11-17) |
| `lab/lab-fsmp.js` | Live-attach lab (PerfLoad `physics` group): FSMP on Adri (all passes) + Kiriko (breast + cheek); sway / poke cheek / jiggle chest; `_state()` for the test hook |
| `lab/core/ammo-loader.js` | Standalone Ammo.js loader + capability probe (`window.AmmoLoader.load/probe`) |
| `lab/lab-ammo.js` | Ammo probe lab: live btDeformable verdict + soft-body smoke test, no model needed |

## Proof

Adri proof video: TEXTURED (real embedded textures), FULL FIGURE
head-to-feet, 1280×720 @ 24 fps minimum, proper lighting,
garment-hidden over the proven zones — per the proof-quality law
(owner 2026-11-16 ~20:44 EST). The parent (main agent) own-eyes gates
every proof before it reaches the owner. Proof status and frames:

**Proof video — LANDED 2026-11-17** (shot from the merged code on main,
plus the `drive()` addition in this PR, which the proof itself required):
`proof/w10-proof-adri-20261117.mp4` — **132,785 B, 1280×720, 24 fps,
288 frames, 12.000 s, h264, full-decode clean.** TEXTURED (Adri's real
embedded textures), FULL FIGURE head-to-feet, arms down at the sides,
grey studio + ground disc, hemisphere + key + fill + rim lighting.
Workhorse Adri has no garment meshes (`garmentHidden: None`), so the
proven zones are unobstructed by construction.

- **0–71 settle:** the physics holds the sculpt (cheek worst 0.01 mm,
  breast worst ~2.9 mm — the rest equilibrium, not drift).
- **72–167 cheek hook:** finger in (72–95), drag (96–119), hold
  (120–143), release+retract (144–167). Hook lattice bone peak
  **8.58 mm** at f120 (hold), 5.55 mm at f144. The mouth corner
  (lipCorner.R) is dragged with the cheek (8 mm out / 4 mm forward) so
  the hook reads — the lattice alone moves the cheek skin, not the
  corner. Close-up evidence video:
  `proof/w10-proof-adri-face-cheek-20261117.mp4` (67,207 B, 96 frames,
  4 s): at 2× the corner is visibly dragged and the cheek skin follows
  (cheek region: 6.5% of pixels changed >10 vs the rest frame).
- **168–239 breast slap:** hand in (168–179), slap f180–182, settle
  (183–239). lBreast driven down/out/forward: peak **[7.69, −10.29,
  5.12] mm (~12.9 mm)** at f183–185, settled by f192. The breast MESH
  moves (breast-L region: 6.5% of pixels changed >10 vs f179; breast-R
  unchanged 0.01 — exactly as driven).
- **240–287 tongue slide:** jaw opens (240–251), tongue driven
  forward+lateral (252–276), returns to rest by f287. tongue03 peak
  **[4.55, −0.85, 4.16] mm** at f264, sdf 15.87 mm (rest 23.69), 1
  tongue collision, no clipping. Close-up evidence video:
  `proof/w10-proof-adri-face-tongue-20261117.mp4` (62,231 B, 48 frames,
  2 s): the mouth opens cleanly and the tongue is visible sliding in
  the open mouth.

**Honest limits (named, not hidden):**
- At FULL-FIGURE scale the 8 mm cheek tent / 12.9 mm breast are ~4–6
  px — they do not read as a tent. The close-up videos are the
  evidence; the full-figure shot is the proof of the whole system.
  The dramatic lateral cheek tenting of the source hook video is a
  FEBio-bake-level deformation (W7's job, still open); the FSMP bone
  lattice alone produces a real but modest pull (±10 mm limit).
- The finger/hand are simple proxies (sphere + short cylinder) — they
  read as a finger-like contact, not a modelled hand.
- **Two bugs were caught by looking at the frames (not the numbers):**
  (1) the cheek mesh did not follow the lattice — the virtual lattice
  bones are not in the three.js skeleton, so the Face-2 mesh is now
  re-skinned on the CPU each frame (122 patch verts, W7 pattern);
  (2) the jaw code overwrote the jaw bone's rest rotation (1.9696 rad)
  and tore the lower face apart from f240 — it now ADDS the open angle
  to the rest rotation. Both are fixed in the harness; the harness
  itself is a proof tool, not a shipped file.
- **Force does not move translation-locked chains** — a 6DoF with
  linear limits 0 eats a central force (the solver cancels it). The
  breast and tongue are moved by the new `drive()` (positional drive,
  all three transform stores, zero velocities) — this PR. The cheek
  hook uses a 0.5 N poke because its 6DoF has ±10 mm linear limits.
- Teeth SDF is bind-pose only, coarse (10 mm), lips not in it. CBPC
  correction is once per frame. Carrier deviations (solver info, 6DoF
  spring v1, no manifold injection) are recorded in the port modules.
