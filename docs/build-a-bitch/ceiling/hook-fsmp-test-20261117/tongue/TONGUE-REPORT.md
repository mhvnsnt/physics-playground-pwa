# TONGUE-COLLISION LANE — REPORT (HOOK-TEST 2026-11-17)

Workdir: `~/workspace/_hook-fsmp-test-20261117/tongue/`
Lane: tongue + teeth/lips collision only. No render, no PR.
Inputs: `render_data_hook_r4.json` (391 frames @ 30fps), v3 drivers
(`harness_lite/index.html` `buildDrivers`), Adri GLB sha256 `fda4424e`,
W8/W9 XPBD + W10 FSMP on main in `mhvnsnt/physics-playground-pwa`.

## 0. VERDICT (direct answers)

**Does the tongue slide out over teeth/lips with zero visible
interpenetration on this clip? NO — not kinematically, and not yet after
projection either.**

- Kinematically (v3 drivers, exact geometry): the tongue surface touches the
  LOWER teeth on **all 158/158** tongue-out frames (min surface distance
  0.00–0.78 mm) and visibly passes THROUGH them (triangle-triangle
  intersection) on all 158 frames. The upper teeth and upper lip NEVER come
  close (0 upper intersections; upper-lip clearance ≥ +20 mm).
- Rest-relative (the honest bar — see §3): the source model ALREADY overlaps
  the lower teeth at rest (256 intersecting tri pairs — anatomy, not a clip
  defect). The clip ADDS intersections beyond rest on **19/158 frames**,
  worst **+42 pairs at f208** (f207–211, the early protrusion). On the other
  139 frames the clip has FEWER intersections than rest.
- After the landed XPBD projection (`tongue_step.js`, smoke-measured): node
  penetration improves from −3.87 mm to **−0.49…−1.22 mm** on the worst
  frames — about two-thirds cleared, but the residual still fails the W8
  acceptance (≥ −0.2 mm). The residual is a measured solver gap (signed-SDF
  broadphase misses nodes beside the open tooth row — fix #3 in §6), not a
  lack of effort.
- **Biggest projection correction: 12.26 mm at the bone-envelope scale — do
  NOT apply that number to the bones.** It is the conservative sphere
  envelope; applying it would retract the protrusion. The surface-scale
  correction the step actually applies is **≤ 5.04 mm** (tip correction,
  XPBD smoke) and it is smooth (see §4).

## 1. WHICH IMPLEMENTATION WAS PICKED — AND WHY

Two landed tongue implementations exist. They are DIFFERENT LAYERS of one
system (W10's own header says so), not rivals — but only one is the
per-frame collision step for this harness.

### PICKED: W8/W9 `xpbd-tongue.mjs` — the XPBD tet tongue (skin/volume layer)

Landed on main: `docs/build-a-bitch/ceiling/w8w9/xpbd-tongue.mjs` (+
`xpbd-core.mjs`, `xpbd-skin.mjs`, `adri-tongue-tet.json`,
`adri-mouth.json`, `adri-teeth-sdf-probes.json`, `W8W9-REPORT.md`).
Verified fetched from main 2026-11-17. Call sequence (from the landed test
`xpbd-tongue.test.mjs`):

```js
import { buildTongueWorld, driveTongue, buildMouthSDFs,
         buildLipCapsules, skinTongue } from './xpbd-tongue.mjs';
const tongue = buildTongueWorld(tetData, {});           // 1,130 nodes / 4,530 tets, root pinned
const { teethGrid } = buildMouthSDFs(mouthData, { spacing: 0.003 });
const lipCaps = buildLipCapsules(mouthData);            // 4 capsules, r = 2.5 mm
world.addSDF(teethGrid, 0.04, 0.0, 'closest');         // mu 0.04 = saliva-lubricated slide
for (const c of lipCaps) world.customSolvers.push((w, h) => c.solve(w, h));
driveTongue(tongue, { lateral, curl, roll, sway, phase });  // per frame
world.step(1 / 60, 8, 2);                                // per frame
const skinned = skinTongue(tongue, tetData);             // 143 surface verts
```

Why it wins for this job:
- It projects the SURFACE (tet nodes, r = 1.5 mm), which is the scale the
  defect lives at (surface crosses by ~mm, §3). The bone-sphere projection
  would correct by 12–19 mm and wreck the pose.
- Its teeth SDF is built from the REAL teeth triangles
  (`buildMouthSDFs`, 3 mm grid, jaw-local lower teeth — rebuildable per jaw
  angle), not the 120-probe grid. Its lip contact is a capsule chain, which
  is the correct representation for a thin open sheet (an SDF traps
  particles in it — measured in W8: lip SDF min −11.66 mm, volume drift
  61.9% vs 6.9% without).
- Its acceptance metric is the EXACT closest-point clearance
  (`closestPoint − radius`), with the explicit warning that the signed SDF
  distance is NOT used for open tooth rows (sign artifact). That warning
  turned out to be load-bearing for this clip (§3).

### NOT PICKED (for this clip): W10 `fsmp-tongue.mjs` — the FSMP bone slide

Landed on main: `docs/build-a-bitch/ceiling/w10/fsmp-tongue.mjs` (flat path
— NOT `w10/port/` as briefed; the local copy is byte-identical to main).
Call sequence (from the W10 proof `www/lab/core/fsmp.js`):

```js
import { loadTeethSdf, attachTongue } from './fsmp-tongue.mjs';
const sdf = loadTeethSdf(probesJson);                    // 120 probes, trilinear
const handle = attachTongue(sys, sdf, tongueJson, { friction: 0.3 });
// hooks into sys.hooks.beforeSubsteps; per bone: pen = max(0, sdf_rest - sdf),
// push out along the SDF gradient, remove inward normal velocity, Coulomb
// friction on the tangential part. handle.lastCollisions /
// handle.lastMaxPenetration / handle.lastSdf are the diagnostics.
```

Why it was NOT picked for the hook clip (all measured, §3):
- Its SDF asset (120 probes, box x −20…20, y −95…−45, z 1600…1622 mm) does
  not contain the tongue on ANY of the 158 tongue-out frames
  (`sdfValid = false` on 158/158). The tongue drops to z ≈ 1.52 m and
  reaches y ≈ −0.13 m. The sampler CLAMPS outside the box, so every
  pen/collision it reports on this clip is a clamped edge value, not a
  measurement. Its `collisions`/`maxPenetrationMm` in `tongue_eval.json`
  are therefore 0/meaningless by construction — the fields are kept with
  `sdfValid: false` so nobody mistakes them for a verdict.
- Its bone-sphere correction scale (up to 12.26 mm, rest-relative up to
  19.48 mm) is the envelope scale, not the surface scale (§3).
- It has no head-frame handling (samples bone WORLD positions against a
  bind-space SDF; the proof ran head-static) and no lip collision (teeth
  only — documented in its own header). The hook clip's head moves
  (pitch −1.7…14.2°, yaw −18.2…31.6°, roll 2.0…18.0°).
- It is still the right tool for FSMP bone chains that stay in-grid at
  small jaw angles — after its SDF is replaced by a per-jaw rebuild
  (fix #1, §6). It was not forked or patched here.

### The W10 proof numbers do not reproduce — flagged, not trusted

The W10 proof (`measures-facetongue.json`) reports `tongueSdfMm`
≈ 23.77/23.75/23.70/23.69 mm for f240–251 and "1 collision, sdf
15.87 mm" at f264. Recomputed from the GLB rest pose with the landed
sampler (verified exact at probe points, and tongue03 rest 16.37 mm
matches the `fsmp-tongue.mjs` header comment's 16.39 mm), the rest SDFs
are **23.68 / 19.53 / 16.37 / 8.34 mm**. Only tongue01 matches. The
proof's uniform ~23.7 mm is consistent with clamped edge reads after its
own 0.15 rad jaw-open (the bones drop to/below the grid floor, z = 1.6 m),
and its "1 collision" is a 0.52 mm rest-relative edge artifact
(16.39 − 15.87), not a measured tooth contact. The proof's regime is also
far smaller than this clip's (jaw 0.15 rad + tip drive 15 mm, vs jaw
0.58 rad + tip 34 mm). The visual close-up (tongue visible in the open
mouth) stands as visual evidence; the SDF numbers do not transfer to the
hook clip. The hook-clip numbers in this report stand on their own
measurements.

## 2. THE CLIP'S TONGUE-OUT MOMENT

`render_data_hook_r4.json`, 391 frames @ 30 fps, `jawRad = 0.65`
(clip cfg; harness default 0.38 overridden).

| Quantity | Value |
|---|---|
| Tongue-out frames (`tongueOut > 0.05`) | **158** |
| Ranges | **165–169, 179–187, 207–350** |
| Peak `tongueOut` | **0.912 @ f314** (tip +34 mm forward, −102 mm down in three-space at peak jaw) |
| Peak `txTongueCurl` | **1.75 @ f230** (sustained 1.75 over f220–270) |
| `jawOpen` in tongue-out ranges | 0.395–0.411 (165–169), 0.435–0.500 (179–187), **0.674–0.892 (207–350)** = 26–33° |
| `txTongueLateral` / `Roll` | −0.33…0 / −0.10…0 (151 frames); `Sway`/`Phase` present all 391 frames |

Kinematic pose method: the v3 driver math was replicated in Python from
the GLB rest pose (channel order per frame, `tx*` applied when
`|w| > 0.001`, others when `w > 0.001`, `txTonguePhase` carried across
frames, `jawRad = 0.65`). Validated: rest world positions match
`tongue-anchors.json` to **0.03 mm**; jaw angle reproduces
0.65 × `jawOpen` (33.3° at f326); jaw-only drive leaves tongue↔lower-teeth
distances invariant (24.51→24.28, 19.66→19.56, 16.41→16.37, 8.16→8.11 mm)
as rigid co-rotation requires. Head rotation is common-mode (jaw chain
hangs off `DEF-spine.007`, 65% head share; upper teeth skinned to the DEF
head bone), so the eval runs in the head-rest frame.

## 3. THE DEFECT, MEASURED FOUR WAYS

### (a) W10 probe SDF — INVALID for this clip (see §1)

`sdfValid = false` on 158/158 frames. The probe-SDF `collisions` /
`maxPenetrationMm` (up to 13.87 mm in the first, buggy run) were clamped
edge artifacts. They are reported as 0/invalid in `tongue_eval.json` with
the flag. **Do not use them.**

### (b) Bone-sphere vs exact teeth triangles (authoritative for bones)

Closest-point distance from each tongue-bone centre to the real teeth
triangles (upper static; lower rotated by the per-frame jaw delta, in
Blender space — the first run mixed three/Blender space and gave a
−1208 mm jaw drop; fixed and re-validated to a −21…−41 mm drop).
Clearance = distance − bone radius.

| Bone | Rest clearance | Worst in clip | Frames < 0 |
|---|---|---|---|
| tongue01 (r 14.67) | +9.84 mm | −0.39 mm | 6/158 |
| tongue02 (r 12.41) | +7.22 mm | **−12.26 mm @ f228** | **143/158** |
| tongue03 (r 9.93) | +6.50 mm | −9.85 mm | 48/158 |
| tongue04 (r 8.20) | −0.04 mm (grazing) | +2.81 mm (never clips) | 0/158 |

Binding structure: **LOWER teeth on all 158 frames** (upper teeth 44–98 mm
away — the tongue exits well below the upper row). The tip never clips;
the mid-body (tongue02) is the offender. Including the ik chain:
−12.36 mm worst. Lower lip (bone-sphere vs jaw-rotated W8 capsules):
< 0 on 124/158 frames, worst **−9.63 mm @ f221**; upper lip never < 0
(min +20.11 mm).

### (c) True surface distance (LBS-skinned 143-vert tongue patch)

The 143 tongue verts were matched to GLB mesh verts (max error 0.000 mm)
and skinned with the real `JOINTS_0`/`WEIGHTS_0` + inverse-bind matrices
(LBS rest check: 0.041 mm). Joints weighting the patch: tongue01–04
(83/93/82/57 verts), lowerTeeth (41), lowerJaw (5), DEF-spine.007 (14).
**Min surface distance 0.00–0.78 mm across the clip; 146/158 frames
< 0.5 mm.** The tongue surface is essentially touching the lower teeth
throughout the tongue-out moment. (Distance cannot go negative — crossing
is proven by (d).)

### (d) Triangle-triangle intersection — the proof of visible clipping

SAT test, posed tongue surface vs teeth triangles, per frame:
**lower teeth 87–298 intersecting pairs/frame, 31,092 total; upper teeth 0.**
Rest baseline: **256 pairs / 60 of 250 tris** — the source model's tongue
surface already intersects the lower teeth in bind (the tongue's underside
rests on/sinks into the tooth row; cf. the W8 report's accepted 5-vert
anatomical floor). Clip-added beyond rest: **19 frames**, worst **+42 @
f208**; the 19 are f207–211 (+18…+42), f218, f220, f254, f256, f258–259,
f301–303, f339, f342 (+17), f343, f345–346. Range means (clip-added):
165–169: −138, 179–187: −124, 207–350: −52 — on most frames the
protrusion pulls the tongue forward OUT of the teeth and reduces the
overlap below rest.

So the visible defect is two parts: (i) rest overlap (source anatomy,
present before any driver runs), and (ii) clip-added overlap concentrated
in the early protrusion (f207–211), where the tongue drags across the
tooth row before clearing it.

## 4. ROOT CAUSE (decomposed, not guessed)

Per-driver ablation (exact lower-teeth distance for tongue02):

| Configuration | f228 | f314 | f165 |
|---|---|---|---|
| rest | 19.66 mm | 19.66 mm | 19.66 mm |
| jaw only | 19.56 mm | 19.57 mm | 19.59 mm |
| jaw + tongueOut | **8.93 mm** | **0.57 mm** | 17.54 mm |
| jaw + tongueOut + curl | 8.77 mm | 1.15 mm | 17.55 mm |
| full drivers | 0.15 mm | 4.19 mm | 12.54 mm |

- **Jaw alone changes nothing** (co-rotation invariant) — the jaw is innocent.
- **`tongueOut` alone collapses the gap** (19.6 → 0.6 mm at f314).
  Mechanism: the v3 `TW` translation is computed with the REST parent
  quaternion (`rest[n].pq`), so the specified world push
  (0, −0.004w, +0.038w) is rotated by the jaw angle in world space. With
  the jaw open 30°, the "forward" push becomes ~22 mm DOWN + 33 mm
  forward at the tip (instead of 3.6 mm down) — the tongue is shoved down
  into the lower tooth row. **This is a driver-frame defect**: the push
  should be expressed in the CURRENT jaw/head frame so "out of the mouth"
  follows the jaw.
- **Curl contributes ~nothing** to the approach (8.93 → 8.77 mm) despite
  reaching 1.75 — the earlier curl hypothesis was wrong and is withdrawn.
  Lateral/sway/roll supply the remainder (8.93 → 0.15 mm at f228).
- The v3 pose is also **not volume-conserving**: the `tongueOut`
  translation gradient stretches the tongue ~70% longer without thinning
  it. Seeded tet volume vs bind: **+41% (early frames) to +178% (peak)**.
  The hydrostat (`driveTongue` + volume constraint) exists to fix exactly
  this — it produces protrusion WITH thinning. This is a second,
  independent reason the protrusion must move into the XPBD drive rather
  than the bone translations.

## 5. THE HARNESS STEP (`tongue_step.js`) — WHAT IT DOES AND HOW IT RAN

`createTongueStep({ tetData, mouthData })` → per frame
`frame({ ch, seedPositions, jawAngleRad, jawDelta, dt })` →
`{ skinned (143×3, bind space), diagnostics }`. It calls ONLY the landed
modules (imports, no vendored core): `buildTongueWorld`,
`driveTongue`, `buildMouthSDFs` (per 0.05 rad jaw bucket, `J(θ) =
delta @ Jrest`), `buildLipCapsules` (lower capsules jaw-updated per
frame via `CapsuleCollider.update`), `skinTongue`. Seeding holds the
kinematic pose with shape-memory anchors (`world.rest = seed`,
`setAnchor(i, 0.3)`) — without anchors the solver retracts the tongue
~34 mm back to bind (measured in the first, discarded run). Verified
through the real modules on the two worst frames:

| Frame | Clearance before → after | Tip correction | Contacts |
|---|---|---|---|
| f208 | −3.50 → **−0.76 mm** | 3.87 mm | 2109 |
| f228 | −3.27 → **−1.12 mm** | 1.58 mm | 2571 |

Smoke runs (9 frames: 165–169, 207, 208, 228, 314): seeded node
penetration −3.87 mm → **−0.49…−1.22 mm** after solve; tip correction
≤ 5.04 mm; 143/143 skinned verts finite every frame. The correction is
small and smooth at the surface scale — no snap. What it does NOT yet
achieve: zero residual (acceptance ≥ −0.2 mm) — see fix #3.

## 6. MODULE FIXES NEEDED (measured — reported, not patched)

1. **W10 probe SDF too small/coarse for this clip.** The 120-probe box
   (z 1.600–1.622 m) misses the tongue on 158/158 frames. Replace with a
   per-jaw-angle SDF built from the real teeth (`buildMouthSDFs`) or enlarge
   the grid to cover the excursion (z down to ~1.50 m, y to −0.13 m, at
   ≤ 3 mm spacing). Until then `attachTongue` must not be called on the
   hook clip.
2. **`driveTongue` has no protrusion input.** `tongueOut` (up to 0.912,
   tip +34 mm) cannot be reproduced by the tx* fibre activations. Add a
   protrusion activation (transverse/vertical shortening → longitudinal
   extension via the volume constraint) so the harness can drive the tongue
   without the kinematic seed — and without the +41…+178% volume blowup.
3. **'Closest' SDF contact broadphase uses the signed grid sample.**
   Nodes beside the open tooth row whose grid sample reads far escape
   contact. Measured residual after solve: −0.49…−1.22 mm (acceptance
   ≥ −0.2 mm). Fix: unsigned/closest-point broadphase for open surfaces.
4. **`attachTongue` needs a head-frame option.** It samples bone WORLD
   positions against a bind-space SDF; on a moving-head harness the reads
   are wrong by up to ~25 mm. Accept a head-world matrix and transform
   into head-local space before sampling (same requirement applies to the
   step in §5 — the caller must seed in head-local space).
5. **`buildMouthSDFs` hardcodes 6 mm grid padding.** Fine for XPBD
   particles (r = 1.5 mm) but not for bone-sphere sampling (radii 8–15 mm).
   Expose `opts.padding` upstream; do not reuse the grid for bone spheres
   until then.
6. **v3 `tongueOut`/`tx*` TW drivers use the REST parent quaternion.**
   With the jaw open, the push rotates down into the lower teeth (§4).
   Express the push in the current jaw/head frame (harness change, not a
   physics-module change). This is the root-cause fix for the clip-added
   overlap; the projection in §5 is the safety net, not the cure.

## 7. DELIVERABLES (in this workdir)

| File | Contents |
|---|---|
| `tongue_eval.json` | Per-frame (158): task schema (`frame`, `tongueOut`, `txTongueCurl`, `jawOpen`, `collisions`, `minSdfMm`, `maxPenetrationMm`, `kinematicWouldClip`, `projectionDeltaMm`) + authoritative fields (`minExactSurfClearMm`, `minSurfDistMm`, `triIntersectLower/Upper`, `clipAddedIntersectPairs`, `sdfValid`, XPBD smoke rows). `kinematicWouldClip` = clip ADDS intersections beyond the 256-pair rest baseline (19 frames). `projectionDeltaMm` = bone-envelope scale (max 12.26 mm — do not apply to bones); the surface-scale correction is in `xpbd.tipCorrectionMm` on smoke frames. |
| `tongue_step.js` | Harness-ready step (W8 call sequence, §5). Verified on f208/f228 through the real modules. |
| `tongue_eval_raw.json` | Full per-bone raw eval (158 rows, incl. ik chain, lip capsules, jaw params). |
| `surface_eval.json` | Per-frame LBS surface distances (143 verts). |
| `tritri_eval.json` | Per-frame triangle-intersection counts. |
| `bone_matrices.json` | Per-frame bone delta matrices (Blender space) + rest poses — the seed export the harness step consumes. |
| `eval_tongue.py`, `eval_surface.py`, `eval_tritri.py`, `run_xpbd.mjs`, `test_step.mjs` | Reproducers (validated: rest pose 0.03 mm, sampler exact at probe points, LBS rest 0.041 mm). |
| `w8w9/` | Landed W8/W9 files fetched from main (modules, tests, tet/mouth/probes/report). |
| `CHECKPOINT.md` | Lane checkpoint. |

## 8. LIMITS / WHAT WAS NOT DONE

- No video rendered, no PR opened (per brief — outputs go to the parent lane).
- The full 158-frame XPBD run was NOT executed: the 9-frame smoke already
  characterizes the solver (partial clearance, ~1 mm residual, tip holds
  within 5 mm), and the Python exact/surface evals are the authoritative
  per-frame numbers. The smoke's seed is unphysical at peak protrusion
  (volume +178%) because the v3 pose itself stretches the tet — a full run
  would mostly re-measure that stretch, not the contact.
- Lip contact is measured at bone-sphere + tet-node level (lower lip pressed
  on 124/158 frames bone-envelope, ~1–2 mm node level); a surface-vertex vs
  lip-surface tri-tri test was not run (lips are represented by the W8
  capsule chain, which is the landed lip proxy).
- The head-frame common-mode assumption rests on the GLB hierarchy
  (jaw chain under DEF-spine.007) and Rigify skinning convention; the upper
  teeth's exact skin weights were not re-derived per vertex.
- The `kinematicWouldClip` bool uses the rest-relative definition (§7). The
  absolute statement is separate and also true: the tongue touches the lower
  teeth on all 158 frames.
