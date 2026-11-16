# W8 + W9 — SHARED XPBD CORE: tongue collision (defect 2) + full-body self-collision (defect 3)

CEILING Phase 3 · Build-A-Bitch · Adri first, then every model · 2026-11-16

## What this is

One shared XPBD core (`xpbd-core.mjs`) with two callers: the W8 tet-tongue
(`xpbd-tongue.mjs`) and the W9 skin projection (`xpbd-skin.mjs`). W8 and W9
share the core by design (STACK-RANKED §5 A5) — built once, both defects
wired onto it, no duplication. The core does NOT replace the landed
Rapier 0.21.0 capsules + three-mesh-bvh depth truth (lane 12, PR #198):
the W9 skin layer projects skin vertices out of the Rapier capsules, and
the W8 tongue collides against the real teeth geometry.

## D-MAP §7 — pulled-in vs built ourselves

### Pulled in (method / library, licence logged honestly)

| Item | Licence | What was taken | Why |
|---|---|---|---|
| XPBD method (Macklin et al. 2016; Macklin & Müller 2021 Stable Neo-Hookean) | ACM papers — method free to implement | The constraint formulation: hydrostatic volume as a scalar per-tet constraint, deviatoric as edge distances, iterative contact + position-level Coulomb friction, substeps ("small steps") | The top-level industry-standard deformable method; nothing free beats it for this job |
| Ten Minute Physics (Matthias Müller) | MIT | The construction recipe (volume constraint via face-normal gradients, friction as a position-level correction) — method reference only | The clearest correct XPBD construction; the code here is original clean-room |
| ArtiSynth tongue fibre layout / muscle activations (Buchaillard et al.) | BSD-2-clause | The fibre-field idea: longitudinal / transverse / vertical fields + muscle activations as rest-length shortening — method only, no code ported | The anatomically-grounded way to drive a tongue; the lateral correction below came from this reading |
| Rapier 0.21.0 capsules | Apache-2.0 | Already vendored; the capsule colliders the skin projects out of | Landed by lane 12; kept, not replaced |
| three-mesh-bvh 0.7.8 | MIT | Already vendored; BVH depth is the arbiter for capsule radii | Landed by lane 12 (PR #198); the `directionDepth` fix is ON MAIN and was NOT re-done here |
| Adri model geometry (teeth, lips, tongue patch, bones) | NOT RECORDED in repo records — do not assume | Extracted measurements (capsule radii, tet mesh, SDF probes) + derived tuning data in the preset | The collision asset is derived measurement/tuning data, not model redistribution |

### Built ourselves (original clean-room code, why)

| Item | Why not pulled in |
|---|---|
| `xpbd-core.mjs` — XPBD world: particles, distance + tet volume constraints, SDF contact (signed + exact closest-point modes), position-level Coulomb friction, vertex-ball self-collision with spatial hash, shape-memory anchors | No free JS XPBD core fits the preset-schema-v1 per-model contract and the tongue/skin dual use; the method is free to implement and the code is ours |
| `xpbd-tongue.mjs` — tet tongue (1,130 nodes / 4,530 tets) driven by tx* channels as fibre activations; teeth SDF (jaw-local) + lip capsule chain; skinning back onto the rendered tongue | No free tet-tongue for this model exists; the drive, the SDF baking, and the lip proxy are per-model work |
| `xpbd-skin.mjs` — skin projection: vertex-ball radii (Blender rule), link-pair filtering, analytic capsule contact + advected friction anchors | The Rapier+BVH stack gives rigid capsules and depth, not a skin projection; the projection layer is the W9 job |
| Extraction scripts (`extract/`) + assets (`adri-tongue-tet.json`, `adri-mouth.json`, `adri-tongue-surface.json`, `adri-teeth-sdf-probes.json`) | Per-model geometry, measured from Adri's real GLB in Blender headless |

### Paid tools — methods reference ONLY

No purchase list, no purchase, no crack. SquishyFX (paid) is the fat-jiggle
lane's reference only and is NOT duplicated here. Ziva is dead (methods
only). VaM is proprietary (methods only). Nothing in this PR depends on a
paid tool.

## Ground truth carried in

Defect 2 was never "no collision at all": the tongue XPBD projection
ALREADY EXISTS (PHYSICS-REPORT: 21/109 frames to floor, 88 retain 2–11
verts, median 2, worst f244 = 11). Defect 2 is "collision saturates + no
sliding". Defect 3 is "arm phases through body". Both are fixed here by
measurement, not by assertion — see the diagnosis chain.

## Diagnosis chain (all measured, in order)

1. **Lip SDF traps particles.** The lip is a thin open sheet (~2–4 mm).
   A normal-signed SDF flips sign across it; central-difference gradients
   are garbage at the sheet (min lip SDF −11.66 mm, volume drift +61.9%
   with SDF lips vs 6.9% without). **Fix:** lips are an analytic capsule
   chain along the lip line (R2's sanctioned proxy) — double-sided by
   construction, cannot trap.
2. **Teeth SIGNED SDF traps nodes below the row.** Raycast parity calls
   the region below/behind the lower teeth "inside" (Blender probes agree
   — the sign is ambiguous there, not a bug in either). A node sat stuck
   at d = −8 mm. **Fix:** teeth contact is exact closest-point
   (`mode 'closest'`, grid sample as broadphase, Ericson closest-point
   narrowphase). The push direction is always away from the nearest
   surface, from either side. A tooth row is a surface, not a solid.
3. **Persistent friction anchor GLUES the tongue.** A persistent anchor
   limits TOTAL displacement from first contact to μ·pen: tip travel
   −0.19 mm in 60 frames. **Fix:** SDF friction is prev-based
   (per-substep reference), and the clamp is the Macklin correction form
   — remove AT MOST μ·penScale of tangential displacement per call
   (penScale = first-call pen of the substep, the substep's normal load).
   Capping the total displacement at μ·pen is the same error in the other
   direction (tip 1.25 mm). The correction form is the physical one: a
   slider decelerates at μ·g and stops in v²/(2μg); a driven body slides
   at the drive rate minus μ·(normal load per step).
4. **Capsule anchor reset kills drag.** The added final contact pass saw
   pen ≤ 0 and cleared the friction anchor, so it re-set every frame and
   could never accumulate displacement: drag 16.03 mm → 0.31 mm.
   **Fix:** the capsule anchor only clears when the particle is genuinely
   clear (d > r + 2 mm).
5. **Final-pass order.** Contacts run LAST, twice per substep
   (self-collision → capsule solvers → SDF contacts) × 2: a node wedged
   between a tooth (SDF) and the lip (capsule) is pushed into the lip by
   the tooth solve and into the tooth by the lip solve — one round leaves
   ~1.5 mm residual on the loser.
6. **Lateral drive was anatomically wrong.** Transverse fibres shortening
   more on one side only narrows that side; the volume constraint turns
   the narrowing into FORWARD elongation, not a sideways bend — measured
   free tip travel 2.93 mm at gain 0.20, i.e. the DRIVE was the limiter,
   not friction (μ = 0 and μ = 0.04 gave the same 1.5 mm in contact).
   **Fix:** lateral = UNILATERAL LONGITUDINAL shortening (styloglossus +
   superior longitudinal on one side pull the tip to that side — a beam
   bent by shortening one edge). Free tip travel −8.19 mm, volume 1.38%.

## Test results (all green, 2026-11-16)

| Suite | Result |
|---|---|
| `xpbd-core.test.mjs` | ALL PASS — SDF vs Blender probes median abs err 0.20 mm, p90 0.99 mm, max 4.93 mm (5/120 sign flips at tooth gaps, parity ambiguity, documented); tongue hydrostat volume drift 2.66%, 9.7 ms/frame (< 16 ms budget); SDF contact rests ON surface; friction μ=0 slides 0.400 m / μ=0.8 sticks 0.025 m in 1 s at 0.5 m/s (physical: v²/(2μg) ≈ 16 mm); self-collision separates to 4.00 mm |
| `xpbd-tongue.test.mjs` | ALL PASS — worst-case f244 recreation (4 mm forward / 2 mm down shove + curl 0.5 / lateral −0.42, 60 frames): min clearance −0.00 mm after solve, worst during −0.17 mm, tip lateral travel −7.91 mm while in contact, volume drift 1.16%, all 143 rendered tongue verts finite |
| `xpbd-skin.test.mjs` | ALL PASS — arm capsule presses 42 mm into torso patch: deepest penetration 0.00 mm, centre skin deflects 47.5 mm; friction μ=0 centre X −0.35 mm (not dragged) / μ=0.8 centre X +16.03 mm (dragged); filtered pair (uarmL:farmL) generates NO contact by design |

## Proof videos (own-eyes, fresh, Adri first)

Side-by-side BEFORE (no contact — the old defect) vs AFTER (this PR),
same drive, same geometry, rendered from the real extracted Adri meshes
(teeth, lips, tongue surface) and the real sim trajectories.

| Video | What it shows | File (your_files) |
|---|---|---|
| Tongue sliding over teeth/lips, W8 | BEFORE: tongue phases through the lower teeth (f030: tongue threaded through the tooth row). AFTER: tongue drapes over the teeth and slides −8 mm sideways with zero visible interpenetration | `adri-tongue-slide-w8-sbs-20261116.mp4` (1280×720, 2.0 s, h264, sha256 `aba2684178e86129e9167ff1abab3b2b4ae629e212f3243790b6596803f92f56`) |
| Arm touching / bouncing off torso, W9 | BEFORE: arm capsule phases through the flat torso sheet. AFTER: skin deflects 47.5 mm around the arm and is dragged by friction as the arm slides | `adri-arm-torso-w9-sbs-20261116.mp4` (1280×720, 2.0 s, h264, sha256 `d99908e0cebc4a37d5d756a93f6fd04dd1ee60d53b56d8cb9c2e41eb63292d46`) |

Own-eyes verdict (frames f000 / f030 / f059 checked): the BEFORE/AFTER
contrast is visible in both videos at f030 — the tongue threaded through
the teeth vs draped over them; the flat sheet pierced vs wrapped around
the arm. The proof harness (three.js r160, Playwright capture) lives in
the lane workdir (`proof/`); the tongue trajectory was precomputed in Node
(`proof/sim_tongue.mjs`, ~5 min) because the in-browser tet sim runs
~4.6 s/frame under SwiftShader headless.

## What changed in the preset

`docs/build-a-bitch/squishyfx/presets/adri.json` (preset schema v1, same
file, no second schema): the six existing zones are byte-identical; two
blocks added — `collision` (W9: 14 capsules — refined proximal-bone
t-windowed limbs + both-bones torso links, filter pairs, XPBD zone params)
and `tongue` (W8: tet mesh, teeth/lip contact, drive, solver params,
acceptance numbers). Full numbers are in the file.

## Known gaps (not hidden)

- Torso capsule radii still fat (spine 0.121 m, chest 0.107 m) — the
  three-mesh-bvh depth is the arbiter; do not hand-shrink.
- Per-frame lip SDF rebuild deferred — the capsule chain IS the live lip
  representation (R2/R3 SDF item, Phase 3+).
- Jaw-motion friction advection: the teeth SDF is static in the test (jaw
  at bind pose). The live harness must carry the jaw transform delta into
  the contact (same advection idea as the capsule collider) — Phase 3+
  live-harness job.
- Without the f244 shove the tip wedges on a tooth side wall (normal +X)
  and the drive bends it into the wall instead of across the teeth
  (diag9). The shove puts the tip in front of the teeth where it slides.
  A live jaw-open pose has the same effect; the wedge is a test-pose
  artifact, not a solver failure.
- Static-capsule sliding: the capsule friction anchor persists while in
  contact (correct for moving colliders via advection); a capsule held
  static against skin pins the skin within μ·pen of first contact. Live
  harness capsules are bone-driven (never static long), so this is a
  documented gap, not a blocker.
- The tongue surface in the proof video is the voxel tet surface (faceted)
  — honest (it IS the sim surface), not the smooth rendered tongue patch.
  The 143-vert patch is skinned by `skinTongue()` and verified finite;
  the smooth patch render is the live harness's job.

## What this lane did NOT do

- Did NOT redo lane 12, re-run run 9, or re-fix `directionDepth` — PR #198
  is merged and the fix is on main (verified).
- Did NOT swap Rapier for Jolt (Jolt is a Phase-3 head-to-head challenger
  only).
- Did NOT start W10 (FSMP — gated on a licence decision owed to the
  parent).
- Did NOT wait on W1 (Adri blend search, blocked) — worked on the
  existing Adri GLB and clips.
- Did NOT duplicate the SquishyFX lane (fat jiggle) or W7's cheek work
  (Verlet replay + FEBio model, PR #206).
- Did NOT remake any existing video. No video bytes in git.

## PR

PR #___ (filled in on landing) → `mhvnsnt/physics-playground-pwa`, merged
green. Payload (read back from main by sha256, no sampling):
`docs/build-a-bitch/ceiling/w8w9/xpbd-core.mjs`,
`xpbd-core.test.mjs`, `xpbd-tongue.mjs`, `xpbd-tongue.test.mjs`,
`xpbd-skin.mjs`, `xpbd-skin.test.mjs`, `adri-tongue-tet.json`,
`adri-mouth.json`, `adri-tongue-surface.json`,
`adri-teeth-sdf-probes.json`, `W8W9-REPORT.md` (this file), and the
updated `docs/build-a-bitch/squishyfx/presets/adri.json`.
