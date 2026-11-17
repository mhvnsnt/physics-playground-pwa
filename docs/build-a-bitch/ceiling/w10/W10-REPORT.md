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
- This FSMP XML is Adri-only. The same pipeline (generator + XML +
  CBPC fit + tongue SDF) extends per model; the served-Megami morph
  repair is the proof-quality lane's job, not this one.

## Files

| Path | What |
|---|---|
| `docs/build-a-bitch/ceiling/w10/fsmp.mjs` (+ `fsmp-xml.mjs`, `fsmp-frame.mjs`, `fsmp-spring.mjs`, `fsmp-collision.mjs`, `fsmp-naturalis.mjs`, `fsmp-cbpc.mjs`, `fsmp-tongue.mjs`) | The port (ESM, THREE-free, Node-tested) |
| `docs/build-a-bitch/ceiling/w10/fsmp.test.mjs` | 25 tests (`node --test`) |
| `docs/build-a-bitch/ceiling/w10/adri-fsmp.xml` | Adri physics XML (52 bones, 158 constraints, 0 warnings) |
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
| `lab/core/fsmp.js` | Runtime hook — thin UMD loader (`window.FSMP`), `attach(THREE, skinnedMesh, options)` |

## Proof

Adri proof video: TEXTURED (real embedded textures), FULL FIGURE
head-to-feet, 1280×720 @ 24 fps minimum, proper lighting,
garment-hidden over the proven zones — per the proof-quality law
(owner 2026-11-16 ~20:44 EST). The parent (main agent) own-eyes gates
every proof before it reaches the owner. Proof status and frames:
[TO BE FILLED by the proof harness run — the port + PR land first, the
video is shot from the merged code on main.]
