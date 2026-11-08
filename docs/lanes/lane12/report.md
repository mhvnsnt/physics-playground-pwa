# LANE 12 — Physics rugged test: Kiriko + AnalHook — system numbers only

- **Date:** 2026-11-03. **Blender:** 5.2.0 LTS (build 2026-07-14, hash `fbe6228777e7`), headless `--background`, CPU only.
- **VM limits during this run:** 7.7 GB RAM, 4 cores, no GPU. System load from sibling jobs was high for most of this run (load average up to ~33) — wall times below are wall times under that load, not idle-machine times.
- **Scope rules kept:** private use only; originals untouched (all changes in working copies only); nothing downloaded by this lane; nothing pushed; no Vercel/GitHub sign-in touched; remaining 13 Toybox files, favorites, props, and full-sets lanes NOT touched (not this lane's job).
- **No render delivered:** every measurement below is mesh-data / BVH / solver based. No test render was needed for measurement, and none is delivered as a showcase, per this lane's numbers-only rule. No graphic detail appears in this report — system parameters and displacements only.

## 1. Files used (verified on disk first)

| File | Path | Size (bytes) | SHA-256 |
|---|---|---|---|
| Kiriko original blend | `~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend` | 28,463,254 | `3e26bd21e8fe1ebfb3280c6eca8759efc68d5c7cb41497e234f4e7b1d5c274da` |
| Kiriko textured phone GLB (canonical textured) | `~/workspace/kiriko-phone-local/kiriko_phone_textured.glb` | 39,333,284 | `54317c8b034a2ec8f9cd5d57cc4da4d150be9f0c7dfd00f909d88ceef723361a` |
| AnalHook blend (Toybox file 1 of 14) | `~/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend` | 197,772 | `38f27048f4e3e9aaeeed1df0bd19290ef4dd1f5e512888341dd92a9e2d64881f` |
| Working copy of Kiriko blend (this lane's edits live here only) | `~/workspace/lane12-physics-rugged-test/work/kiriko_work.blend` | 28,463,254 (copy) | — |
| Working scene saved at end of tests | `~/workspace/lane12-physics-rugged-test/work/lane12_work.blend` | ~28 MB | — |
| Full machine-readable results | `~/workspace/lane12-physics-rugged-test/work/results.json` | 16 KB | — |
| Fluid bake cache (persistent) | `~/workspace/lane12-physics-rugged-test/work/fluid_cache/` | 111,004,207 (500 files) | — |

Kiriko phone GLB contents (parsed, not re-exported): 4 meshes, 29 materials, 30 textures / 14 images, 251 nodes, 1 skin with 246 joints, 0 animations, 259,879 total verts (body 22,913; hair 217,796; brows 18,680; lashes 490).

## 2. Measured inventory — Kiriko's OWN rig only, no substitution

| Item | Measured value |
|---|---|
| Genesis armature (`Kiriko`) | 246 bones |
| Rigify armature (`Kiriko_RIGIFY`) | 624 bones |
| Body mesh (`Kiriko Mesh`) | 20,516 verts, 20,330 polys, 175 vertex groups, 21 materials |
| Body mesh dims (m) | 1.28340 × 0.65885 × 1.81259 |
| Body mesh modifiers at rest | Armature (target `Kiriko`), Subsurf level 1 / render 2 (disabled for all sims below) |
| Hair mesh | 217,516 verts — EXCLUDED from all sims (speed; see §8) |
| Body shape keys | 415 total (including Basis) |
| Body shape-key drivers | 414, all type SCRIPTED |
| Actions in Kiriko blend | 0 |
| Images / materials in Kiriko blend | 74 / 32 |
| AnalHook armature (`AnalHook_Armature`) | 3 bones: `Root`, `Ball.Scale`, `Attachment` |
| AnalHook mesh (`Hook`) | 352 verts, 352 polys, 1 material (`BrushedMetal`), Armature + Subsurf modifiers |
| AnalHook vertex groups | `Ball` 113 verts, `Ring` 87 verts, `Root` 352 verts |
| AnalHook shape keys | `Basis` = 1.0, `Ball.Scale` = 0.0, `Eyelet.Scale` = 0.0 (range 0–1 each) |
| AnalHook action | 1 (`ArmatureAction`) |
| AnalHook object scale | 0.07 uniform (local mesh coords are ~14.3× world coords — all measurements below are world-space) |
| AnalHook mesh world dims (m) | 0.32081 × 1.11012 × 1.69181 |
| AnalHook mesh world volume | 0.01457703 m³ |
| AnalHook mesh extent vs body height | 1.69181 / 1.81259 = 93.3% — scale flag: the prop as authored is nearly body-height in extent; placement must account for this (see §3) |

## 3. Attach point — measured from AnalHook's OWN bones, never guessed

| Point (armature-local = world at rest, armature at origin) | Coordinates (m) |
|---|---|
| AnalHook `Attachment` bone head | (0.00000, 0.00000, 0.24703) |
| AnalHook `Attachment` bone tail | (0.00000, 0.12409, 0.24703) |
| AnalHook `Root` bone head | (0.00000, 0.00000, 0.00000) |
| AnalHook `Ball.Scale` bone head | (0.00000, 0.00052, −0.08048) |
| AnalHook `Ball.Scale` bone scale | (0.4, 0.4, 1.0) |
| Kiriko Genesis `pelvis` bone head | (0.00006, −0.00550, 1.11581) |
| Kiriko Genesis `hip` bone head | (0.00005, −0.00433, 1.09839) |
| **Attach frame used for all tests:** AnalHook armature location placing `Attachment` head coincident with Genesis `pelvis` head | **(0.00006, −0.00550, 0.86878)** |

## 4. Contact — Kiriko body mesh vs AnalHook mesh, at the attach frame

Method: BVH polygon-overlap test (`BVHTree.overlap`) + nearest-surface distance, hook moved along world +Y from the coincident-attach position in 4 mm steps. Subsurf on the hook left at its file default; body Subsurf off.

| Offset (mm) | Intersecting polygon pairs | Min surface distance (mm) |
|---|---|---|
| −20 | 0 | 0.432 |
| −16 | 0 | 0.788 |
| −12 | 0 | 0.264 |
| −8 | 0 | 0.245 |
| −4 | 0 | 0.593 |
| 0 (coincident attach) | 0 | 0.094 |
| +4 | 0 | 0.033 |
| +8 | 0 | 0.355 |
| +12 | 0 | 0.280 |
| +16 | 0 | 0.969 |
| +20 | 0 | 1.276 |

- **Penetration depth by polygon intersection: 0 mm at every offset** — no intersecting polygon pairs were found anywhere in the ±20 mm sweep. The correct reading is near-touch, not penetration: closest approach 0.033 mm at +4 mm offset, 0.094 mm at the coincident-attach position.
- **Contact force in Newtons: NOT measurable in Blender 5.2.** Softbody, cloth, and rigid-body solvers in 5.2 expose no contact-force output channel, so no Newton value is reported here — reporting one would be fabricated. Proxies measured instead: min surface distance (table above), intersecting polygon pairs (0), and displacement (§5).
- **Correction to an earlier superseded measurement:** a first sweep using ray-parity point-in-mesh counting reported 69–85 hook verts "inside" the body with "inside depths" of 99–105 mm. That result is WRONG and is discarded: a point 99+ mm from the nearest body surface cannot be inside a closed mesh, so the body mesh is not watertight for ray parity (openings flip the parity count). The polygon-overlap result above supersedes it. Do not reuse the ray-parity numbers.

## 5. Deformation — softbody and cloth on the full body mesh

Common setup: scene gravity −9.81 m/s² on Z, 24 fps, body Subsurf off, collider = AnalHook mesh with Collision thickness outer/inner 0.005 m, collider moved 0.03 m along +Y toward the attach position over the test frames.

### 5.1 Baseline — read this before the curves

Evaluated body mesh at frame 1 with NO physics modifier, minus raw mesh data coordinates:

| Baseline metric | Value |
|---|---|
| Mean displacement | 5.3089 mm |
| Max displacement | 51.962 mm |
| Verts > 1 mm / > 5 mm | 3,529 / 2,908 of 20,516 |

Frame 1 of BOTH the softbody and cloth runs is identical to this baseline to 4 decimal places — so the frame-1 offset is the pose/bind offset of the rigged mesh, NOT physics. Physics effect below is therefore read as change from frame 1, not as absolute displacement.

### 5.2 Softbody — Variant B (valid goal test; 12 frames)

Settings: mass 1.0, friction 0.5, speed 1.0, `use_goal` True, `goal_default` 0.8, `goal_spring` 0.5, `goal_friction` 0.5, goal vertex group = all 20,516 verts at weight 1.0 (`vertex_group_goal` set and confirmed in the run). No bending parameter exists on Blender 5.2 softbody settings (attribute absent — not set, not faked).

| Frame | Mean disp (mm) | Max disp (mm) | Verts > 1 mm | Verts > 5 mm |
|---|---|---|---|---|
| 1 | 5.3089 | 51.962 | 3,529 | 2,908 |
| 2 | 9.9275 | 54.949 | 20,514 | 4,852 |
| 3 | 22.6701 | 64.359 | 20,516 | 20,516 |
| 4 | 40.5011 | 91.163 | 20,516 | 20,516 |
| 5 | 58.5250 | 107.524 | 20,516 | 20,516 |
| 6 | 72.4901 | 116.774 | 20,516 | 20,516 |
| 7 | 80.2334 | 130.643 | 20,516 | 20,516 |
| 8 | 79.4785 | 176.083 | 20,516 | 20,516 |
| 9 | 70.1405 | 171.494 | 20,516 | 20,516 |
| 10 | 54.3001 | 137.048 | 20,516 | 20,516 |
| 11 | 39.2023 | 151.132 | 20,516 | 20,516 |
| 12 | 26.7047 | 145.156 | 20,516 | 20,495 |

Reading: sag under gravity to a mean peak of 80.23 mm at frame 7 (0.29 s), then spring recovery — mean falls 53.53 mm (66.7% below peak) by frame 12. Net vs frame-1 baseline at frame 12: +21.40 mm mean, still falling (−12.50 mm frame 11→12), NOT settled within 12 frames. This is a damped spring response, not a collapse — but the sag magnitude (≈80 mm mean) is far too large for a held character; the goal spring as configured does not hold the body near its pose. Wall time 553.1 s for 12 frames = 0.022 sim fps.

### 5.3 Softbody — Variant A (goal_default only, no goal vertex group; partial, frames 1–8)

Same settings except no goal vertex group assigned. Mean: 5.3089 → 9.9255 → 22.6797 → 40.4823 → 58.4188 → 72.5989 → 80.2335 → 79.0553 mm; max at frame 8: 178.552 mm. Run stopped after frame 8 (per-frame wall time too high under load) — Variant A therefore cannot show recovery and is NOT comparable beyond frame 8. Variant B (§5.2) is the valid goal test.

### 5.4 Cloth — unpinned full-body (12 frames)

Settings: mass 0.3, tension 15.0, compression 15.0, shear 15.0, bending 5.0, self-collision off (default), same collider motion.

| Frame | Mean disp (mm) | Max disp (mm) |
|---|---|---|
| 1 | 5.3089 | 51.962 |
| 2 | 7.8752 | 53.392 |
| 3 | 12.2225 | 55.797 |
| 4 | 17.8808 | 74.216 |
| 5 | 24.7653 | 88.154 |
| 6 | 32.8564 | 106.837 |
| 7 | 42.3546 | 123.448 |
| 8 | 53.3392 | 147.142 |
| 9 | 65.8684 | 189.906 |
| 10 | 79.3197 | 209.962 |
| 11 | 93.2585 | 232.518 |
| 12 | 107.7619 | 254.512 |

Reading: monotonic fall, no recovery — expected for UNPINNED cloth (no pin vertex group was set, so nothing holds the mesh up). Net vs frame-1 baseline at frame 12: +102.45 mm mean, still rising (+14.50 mm frame 11→12). This measures free-fall, not contact deformation. A pinned/area-separated cloth route is the deformation lane's job (its pinned method is not duplicated here). Wall time 95.7 s for 12 frames = 0.125 sim fps.

### 5.5 Jiggle tuning — NUMBERS ONLY, NOT applied to any file

Nothing in §5 was written back to Kiriko's files. Candidate numbers on record (all unapplied, for Jay's preview decision):

| Source | Numbers |
|---|---|
| Served-lab draft profile for Kiriko (pre-existing, NOT measured here, NOT applied) | stiffness 60, damping 1.4, gravity −9.8 |
| Served-lab softbody draft (pre-existing, NOT measured here, NOT applied) | XPBD stiffness 12, damping 0.12, pressure 0.8 |
| This lane's measured softbody response (Variant B) | mass 1.0, friction 0.5, goal_default 0.8, goal_spring 0.5, goal_friction 0.5, goal group = all verts weight 1.0 → sag peak mean 80.23 mm, recovery to 26.70 mm by frame 12, not settled |
| Verdict on tuning | No tuned value is recommended from this run: Variant B's spring is too weak to hold pose (80 mm sag), and cloth as run has no hold at all. Tuning needs a pinned/area test + Jay's preview, not a number picked here. |

## 6. Fluid — generic domain test (parameters only; not character-linked)

| Parameter | Value |
|---|---|
| Domain type / size | LIQUID, 1.0 m cube at (3.0, 0.0, 0.5) |
| Resolution | 32 → voxel size 31.25 mm |
| Inflow | Sphere radius 0.08 m at (3.0, 0.0, 0.8), behaviour INFLOW, type LIQUID |
| Mesh generation | Off (`use_mesh` False) — data bake only |
| Cache type | MODULAR, persistent cache in `work/fluid_cache/` |
| Frames baked | 24 (scene 1–24 @ 24 fps) |
| Result | `bake_data` COMPLETED |
| Wall time | 886.2 s = 0.027 sim fps |
| Cache output | 500 files, 111,004,207 bytes |
| First attempt | FAILED with `Error: Invalid domain` (bake called with the inflow object active instead of the domain); retry with the domain object active completed. The first failure is a setup error, not a fluid-solver failure. |

No fluid volume, particle count, or splash metric is claimed beyond the bake completion + cache size above — the bake wrote data files, and per-frame particle counts were not extracted (not faked). A character-linked fluid test (any fluid behaviour tied to the body) was NOT run: no such system exists in the source files, and inventing one here would exceed this lane's measurement scope.

## 7. Expression / physiological system — system level only

### 7.1 Measured: the shape-key system that actually exists in the file

| Metric | Value |
|---|---|
| Body shape keys total | 415 (Basis + 414) |
| Body shape-key drivers | 414, all SCRIPTED |
| Per-key max displacement at full strength (from key data, all 414 keys measured, 95.8 s) | min 0.198 mm, median 12.477 mm, mean 20.434 mm, max 159.196 mm |
| Keys with max displacement > 1 mm / > 10 mm / > 50 mm | 396 / 234 / 37 of 414 |
| Individual key names | NOT listed here by design (numbers only) |

Note: per-key displacement is the key's full-strength data delta vs Basis — a capability range, not a driven performance. No driven expression performance (a timed input → output curve) was measured, because no such driver performance exists in the file beyond the 414 SCRIPTED drivers themselves.

### 7.2 Physiological system: NOT PRESENT in either source file — not measured, not faked

Searched both source files for a physiological model (heart-rate, breathing-rate, stimulus-response, or equivalent parameters/drivers): **0 such parameters found.** There is nothing to measure yet. The table below is therefore a PROPOSED measurement table for a future system — ranges to be built and then measured, NOT results, NOT applied:

| Proposed system input / output | Proposed range (NOT measured) |
|---|---|
| System stimulus input (normalised) | 0.0 – 1.0 |
| Expression-system response (from §7.1 capability range) | 0.198 – 159.196 mm per-key max, median 12.477 mm |
| Breathing-rate output | to be defined when a breathing system is built — no value claimed |
| Heart-rate output | to be defined when a heart-rate system is built — no value claimed |
| Jiggle response (from §5.2) | sag peak mean 80.23 mm, recovery to 26.70 mm by frame 12 |

Owed: build the physiological system first (parent decision), then measure its input→output curves the same way §5/§7.1 were measured.

## 8. Rigid-body contact check (drop test, unparented copy of the hook mesh)

Setup: body mesh = PASSIVE mesh collider; hook-mesh copy (parent cleared, world transform preserved) = ACTIVE, mass 0.30 kg (ASSIGNED test value — mass is not stored in the source file), collision shape MESH, margin 0.001 m, start = attach position + 0.25 m on Z. 24 frames @ 24 fps, wall 140.0 s = 0.171 sim fps.

| Checkpoint | Value |
|---|---|
| Drop origin, frame 1 | (0.00006, 0.03360, 1.03831) m |
| Lowest origin, frame 14 | (−0.16453, −0.10224, 0.58964) m, vertical speed −0.2782 m/s |
| Min surface distance at lowest frame | 0.821 mm (consistent with the 1.000 mm collision margin — contact without penetration) |
| Final origin, frame 24 | (−0.43841, −0.13138, 0.79932) m, vertical speed +2.1762 m/s |
| Horizontal drift frame 1→24 | −0.43847 m on X |
| Max frame-to-frame vertical speed | 2.6934 m/s (frame 11, falling) — derived from origin tracking during tumbling, NOT a clean impact speed |
| Derived kinetic energy at that speed (assigned mass 0.30 kg) | 0.5 × 0.30 × 2.6934² = 1.088 J — derived, labelled, not a measured contact force |
| Outcome | No clean bounce, no settle in 24 frames: the copy tumbles/slides off the curved body mesh. A mesh-vs-mesh drop on a 1.69 m-extent prop against a complex body mesh is not a stable contact test — the §4 overlap test is the reliable contact result. |

## 9. Frame rate / stability (headless Blender, CPU only)

| Test | Frames | Wall (s) | Sim fps | % of 24 fps real time |
|---|---|---|---|---|
| Softbody Variant B (full body, 20,516 verts) | 12 | 553.1 | 0.022 | 0.09% |
| Cloth (full body, 20,516 verts) | 12 | 95.7 | 0.125 | 0.52% |
| Rigid-body drop (mesh colliders) | 24 | 140.0 | 0.171 | 0.71% |
| Fluid data bake (res 32) | 24 | 886.2 | 0.027 | 0.11% |
| Shape-key capability measure (414 keys) | — | 95.8 | 4.32 keys/s | — |
| Peak memory (resource `ru_maxrss`) | softbody run 496.6 MB; cloth run 581.6 MB; rigid/fluid run 639.4 MB | — | — | — |

- **Viewport fps: NOT measured.** Headless Blender has no viewport; a headed fps number would need a headed run and is owed, not estimated here.
- **No out-of-memory crash in this lane.** The one load failure was the first Kiriko full-file open timing out while 6.5/7.7 GB was already in use by sibling jobs; it succeeded on retry once memory freed. Hair (217,516 verts) was excluded from sims for speed, not because it crashed.
- **Stability verdict:** softbody = spring recovery but excessive sag; cloth (unpinned) = free-fall, unstable as a hold test; rigid drop = tumbling, unstable as a contact test; fluid data bake = completed; shape-key system = fully measurable, stable.

## 10. Passed / failed / blocked

**Passed (measured, with numbers above):** attach point from own bones; contact near-touch (0 pairs, 0.033–1.276 mm); softbody spring recovery curve; shape-key capability range (414 keys); fluid data bake completion; rigid-body contact-without-penetration at lowest frame (0.821 mm).

**Failed (measured, not hidden):** softbody hold (80 mm mean sag — too weak as configured); unpinned cloth hold (monotonic fall to 107.76 mm mean); rigid drop stability (tumble, −0.44 m drift, no settle); fluid first attempt (`Invalid domain` — setup error, fixed on retry); AnalHook 2 invalid drivers (see below); ray-parity inside test (superseded — see §4).

**Blocked (exact blocker, not faked):**
- Contact force in Newtons — no output channel in Blender 5.2 softbody/cloth/rigid-body (see §4).
- Viewport fps — headless run has no viewport; needs a headed run.
- Physiological measurements — no physiological model exists in either source file (see §7.2).
- Real-time phone physics — Blender physics do not run on a phone; phone-side behaviour must be baked/approximated (spring/XPBD-style code), which is outside this measurement lane.
- Full-body sims at higher frame counts — per-frame wall time on this VM under sibling load (softbody ~46 s/frame) makes long bakes impractical here; a quiet-window or reduced-mesh run is owed if longer curves are wanted.

**AnalHook file defects (measured, original untouched):** 2 invalid drivers on load — driver targets for modifiers `Scale Eyelet` and `Scale Ball` do not exist in the file (those modifiers are absent; only Armature + Subdivision are present). Subdivision level/render/show drivers are present. The file's rig-UI script (`analhook_rigui.py`) is disabled in headless mode (`scripts disabled`), so custom rig-UI controls were not testable here. Kiriko's rig-UI script is likewise disabled headless.

## 11. Still owed (not claimed as done)

1. Physiological system: build first, then measure input→output curves (§7.2).
2. Viewport fps: headed run.
3. Longer softbody/cloth curves (24+ frames) in a quiet memory window, and a pinned cloth test (pin group set) — the unpinned cloth result here is not a deformation pass.
4. A settled contact test to replace the tumbling drop (e.g., constrained/axis-limited motion) if a dynamic contact number beyond §4 is wanted.
5. Per-character jiggle tuning decision by Jay from §5.5 — nothing auto-applied by this lane.
6. Remaining 13 Toybox files — explicitly NOT this lane; parent live-browser only, one at a time.
7. Any repo landing — this report is STAGED ONLY at `~/workspace/lane12-physics-rugged-test/report.md`. No push was made by this lane. (Note: a sibling lane's physics report was landed separately at repo HEAD ff7ff54c — that is not this file and this lane claims no part of it.)

## 12. Reproduction (working copies only)

- Scripts: `~/workspace/lane12-physics-rugged-test/work/physics_test2.py` (contact overlap, softbody B, cloth), `physics_test3.py` (baseline), `physics_test4.py` (shape keys), `physics_test5.py` (rigid drop, fluid attempt 1), `fluid_retry2.py` (fluid bake, completed).
- Run with: `~/workspace/blender/blender-5.2.0-linux-x64/blender --background --python <script>`.
- Originals were never saved by any script; the only saved blends are working copies under `work/`.
