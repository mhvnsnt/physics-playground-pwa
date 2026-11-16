# W18C — SPEC C TOOL 2 BUILD REPORT (`secondary_controllers`)

**Lane:** Spec C Tool 2 · **Date:** 2026-11-16 · **Status:** LANDED (PR #PENDING)
**Spec:** `docs/build-a-bitch/ceiling/w18/NATIVE-PACKS-CLEAN-ROOM-SPEC.md` §C (Tool 2 only — the LAST of the three tools per §C.6: Tool 1 PR #215, Tool 3 PR #219, then Tool 2)
**Proof model:** Adri (workhorse GLB) — knee + elbow (4 controllers per joint)
**Proof video:** `~/workspace/your_files/adri-twist-secondary-w18c-tool2-20261116.mp4`
(1280×640, 10.0 s, 188,046 B, sha256 `46ef306e14505c65ca64f488a67f0fe1ab313fd2b58f1416dba99c4688a4b07c`)

## D-MAP §7 — pulled in vs built ourselves

### Pulled in (with licence)
- **Blender 5.2.3** (GPL) — the platform: bones, drivers, vertex groups,
  glTF exporter (`export_morph`, `export_apply=False`, animations). Nothing
  vendored; the add-on is original code that drives Blender's own systems.
- **Rigify** (GPL, ships with Blender) — Adri IS Rigify (727-joint control
  rig). The tool parents controllers to Rigify DEF bones and reads the child
  bone's local rotation; it does not re-implement rigging.
- **Adri workhorse GLB** (`~/workspace/_three-bodies-20261109/glb/Adri.glb`,
  14,509,328 B) — the proof rig. Licence: not recorded in repo records
  (same as R6 §1). No model data is redistributed by this PR; the PR
  carries code + a controller-layout manifest only.
- **`measure_glb.py`** (SquishyFX inventory lane, in-workspace) — used as
  the export cross-check (joint/morph-target counts). Not vendored.
- **Tool 1 + Tool 3 (PRs #215 / #219)** — extended, not rebuilt: Tool 2
  reuses Tool 3's joint measurement (`measure_joint`: centre, hinge axis,
  mixed-weight transition zone, all from the model's own bones and
  weights) and Tool 3's cross-section metric (`measure_joint_volume`:
  apex-plane slice-polygon) so the equivalence comparison is
  apples-to-apples, and it composes with Tool 1's corrective keys (built
  first in the test) and Tool 3's fan bones (Phase D).

### Built ourselves — and why
- **`secondary_controllers` add-on (original Python)** — no free tool does
  this job on our rigs: measure a joint from its own skin weights, place
  twist-segment controller bones on the limb's DEF chain, drive each at a
  fraction of the joint rotation, re-weight the transition zone onto them,
  in three modes. The paid reference (Auto-Rig Pro, $50 Full / $25 Lite —
  methods reference only, never bought/downloaded/cracked) publicly
  offers "Secondary Controllers: offer a unique control over the pose…
  dedicated to fine pose sculpting, cartoon effects, bending, stretching.
  Three deformations mode in option: Twist (exportable to Fbx and
  bendy-bones based), Additive (exportable to FBX), Bendy-Bones (Blender
  only). Just use them instead of corrective shape keys, or as a
  complement." This is our own implementation of that *capability* on
  Rigify + Blender's own systems.
- **Controller layout (ours, from the joint's own DEF chain):** 2 twist
  segments per limb section, 4 bones per joint. Every controller head sits
  on the joint axis at the MEASURED joint centre (the child bone's rest
  head); the tails are collinear with the limb — parent section: station
  0.2 (half the parent section's measured length, tail up-limb) and 0.4
  (full parent length); child section: 0.6 (half the child section) and
  0.8 (full child length), tails down-limb. Section lengths measured from
  the DEF bones (knee: parent DEF-thigh.L.001 234.4 mm, child DEF-shin.L
  216.2 mm). Controller *i* carries rotation fraction `station` of the
  joint rotation — the fraction IS the station's position in the
  transition. Weights use the hinge-angle coordinate
  `f_v = angle(vertex − centre, parent_dir) / 180°`, bracketed over the
  stations [0 = parent DEF bone, .2/.4/.6/.8 = controllers, 1 = child DEF
  bone].
- **Mechanism (ours, not a feeling):** linear-blend collapse at a hinge
  loses area by `cos²(Δ/2)` for two rotations Δ apart. Four controllers +
  the two DEF endpoints give 5 gaps of 0.2 × bend: at the 120° knee the
  largest gap any vertex is blended across is 24° → worst-case area ratio
  `cos²(12°) = 0.957`, inside the 10% bar. Elbow at 90°: `cos²(9°) =
  0.975`.
- **The layout was earned by a failed probe, not assumed.** Probe 1 (heads
  at axial stations along the limb, weights by axial position) measured
  **57.5% of rest at −120° knee — WORSE than the 79.1% no-fix baseline**.
  Two real causes, both mechanism: (a) a bone's skinning rotation turns
  about the line through its HEAD along its local X, so an offset head
  rotates vertices about a displaced parallel axis (lever-arm distortion);
  (b) axial position shears the tube front/back — a front-crease vertex
  and a back vertex at one axial station need different rotations. Probe 2
  (heads all at the centre, tails collinear, weights by hinge angle)
  measured **97.7%**. The module ships the probe-2 layout; the probe
  scripts are lane records, not payload.
- **The three modes (ours — the public behaviour names, our
  implementation):** Twist — parented to the weight-parent, driver
  `f * bend`, exportable via a visual bake to bone rotations in a GLB
  animation clip (`bake_twist_to_action`: a bend sweep on the child bones,
  visual-baked so the driven controller rotations land as keyframes).
  Additive — parented to the CHILD bone, driver `(f − 1) * bend`, so the
  layer is additive on top of the child chain and the NET rotation is still
  `f * bend` (proven: local rotations exact, area identical to Twist).
  Bendy-Bones — Twist parenting + driver, controller bones carry
  `bbone_segments = 3`; glTF has no bendy-bone representation, so the mode
  is flagged Blender-only in the export report — never silently dropped.
- **One weight-owner per zone.** Tool 2 and Tool 3 both own the
  mixed-weight transition zone — only one can hold the weights live. When
  Tool 3's fans already own a zone, a Tool 2 build SKIPS re-weighting,
  records `weights_applied: false` + `weight_owner: "joints_fans"` in the
  manifest, and still creates the controller bones + drivers (lists-level
  composition proven in Phase D; the weight-level either/or is recorded,
  not hidden). Tool 1 (shape keys) composes fully with Tool 2 — keys and
  weights are independent, and the equivalence test proves it.
- **Controller manifest (`secondary-controllers/v1`)** — one schema for
  the Blender tool and any runtime that needs the layout (centre, hinge
  axis, stations + fractions + measured tail lengths, transition zone,
  mode, weight ownership, and the cross-section comparison per joint).

## Numbers (headless test, `test_secondary_controllers_results.json` — 16/16 PASS)
- Controller bones: **8** (4 per joint × knee/elbow), all parented to the
  weight-parent DEF bone (Twist mode), `use_deform=True`, own `TWIST` bone
  collection, local-X·hinge = **1.0**, head error **0.0 mm**, tail
  directions collinear with the limb (dot 1.0), tail lengths exact
  (117.18 / 234.35 mm parent section, 108.10 / 216.20 mm child section, knee).
- Controller drivers: **8**, expressions `0.2/0.4/0.6/0.8 × bend`
  (TRANSFORMS, ROT_X, LOCAL_SPACE on the child bone). Rotation fractions
  EXACT at full bend (err **0.0°** — e.g. knee controllers −24/−48/−72/−96°
  at 120°).
- Weight conservation: moved verts knee 349, elbow 255; max controller-sum
  err **1e-6**; untouched verts err **0.0**. (Run 1 of the test was 15/16:
  the weight check failed on a TEST bug — it demanded parent/child weights
  be gone, but controllers legitimately bracket the endpoint stations 0/1,
  so parent/child keep bracket weight. The test was fixed; the module was
  untouched. Run 2: 16/16.)
- Equivalence test (primary metric per joint — Tool 3's apex-plane
  slice-polygon — baseline vs corrective-only vs controllers-only vs both,
  same run, same joints; winner recorded, not gated — no forced tie):
  - Knee −120°: rest 15,312.5 mm² → baseline 12,110.9 (**79.1%**) →
    corrective-only 12,215.3 (**79.8%**) → controllers-only 14,958.2
    (**97.7%**) → both 14,943.0 (**97.6%**). **Winner: controllers-only**
    (+17.9 points over corrective).
  - Elbow −90°: rest 5,426.5 mm² → baseline 5,134.2 (**94.6%**) →
    corrective-only 4,980.8 (**91.8%**) → controllers-only 5,356.8
    (**98.7%**) → both 5,668.4 (**104.5%**). **Winner: controllers-only**
    (+6.9 points over corrective).
  - Why the controllers won (honest, not a tie): they fix the MECHANISM —
    the angular gap any vertex is blended across (24° max at the knee) —
    while Tool 1's TEST sculpt is a procedural front push (≤8 mm) that
    adds local front volume but barely moves the total cross-section area
    at the knee, and costs area at the elbow (the push displaces volume
    out of the apex plane). The comparison is against Tool 1's test sculpt,
    labelled as such — the real anatomical sculpt (Spec B lane's job) may
    behave differently, and the corrective still owns local-shape fixes a
    bend-spreader cannot supply. The controllers are the fine-pose sculpt
    layer; they never replace a corrective where a corrective is the
    measured fix. Both-on at the elbow overshoots to 104.5% (the same
    overshoot Tool 3 recorded for fans + Tool 1 composed) — the sum is
    still inside the 10% bar.
- Additive mode: controllers parented to the child bone, drivers
  `−0.8/−0.6/−0.4/−0.2 × bend`, local rotations exact (96.0/72.0/48.0/24.0°
  at −120°); knee area **97.69% — identical to Twist** (97.69%).
- Bendy-Bones mode: `bbone_segments = 3` on all 4 controller bones; the
  GLB export carries the 4 joints but NO bendy-bone data (verified: no
  `bbone` in the GLB JSON) — Blender-only, flagged in the export report.
- No-clobber: bone delta = exactly the 8 controller bones; shape-key +
  driver lists identical (Tool 1's 6 keys + drivers survive untouched —
  the test builds Tool 1's set first); pose deviation from pre-build
  **0.0**; objects and modifiers unchanged; collections `["TWIST"]`.
  Phase D (Tool 1 + Tool 3 built first, 10 fan bones): bone delta = exactly
  the 8 controllers; Tool 3's fan bones + drivers and Tool 1's keys +
  drivers identical; fan weights byte-identical before/after; the build
  records `weights_applied: false` / `weight_owner: "joints_fans"`.
- GLB export: all 8 controller joints present + Tool 1's 6 morph targets
  (`export_morph=True`, `export_apply=False`, `export_animations=True`);
  the Twist bake lands animation channels targeting **all 8 controller
  joints** (2 animations in the file); measure_glb cross-check 108 = 6
  targets × 18 prims; joints 735 = 727 + 8; 22,853 verts.
- Add-on install check: zip → install → enable → all 7 operators
  (Tool 1's 3 + Tool 3's 2 + Tool 2's 2) + all 3 panels registered
  (sandboxed HOME, zero side effects).

## Proof video — own-eyes verdict: PASS (as a TOOL proof)
`adri-twist-secondary-w18c-tool2-20261116.mp4` — Adri's left knee (0°/120°)
and elbow (0°/90°), side views, corrective-only | controllers-only, with
the cross-section area overlaid per shot, plus a fifth segment
(controllers | both at the knee). Built with Tool 1 + Tool 2 ONLY (no Tool
3 fans), so the comparison is attributable to the two tools. Frames
checked: all 5 segments (video frames at t=1/3/5/7/9 s + the 10 render
stills).
What the eyes see: at rest both sides are pixel-identical (mean abs diff
~0.0 — the controllers do nothing at rest, as the drivers read bend = 0).
At 120° knee the corrective-only side is smooth but PINCHED — a thin waist
(79.8%); the controllers-only side is FULL, keeping its thickness
(97.7%). Same pattern at the elbow (91.8% → 98.7%): corrective-only is a
thin waist, controllers-only keeps its roundness. The fifth segment shows
controllers and both as visually identical (97.7% vs 97.6%) — the
corrective adds nothing on top here, as the overlay says.
Honest limit: the controllers restore the volume but leave a visible
angular fold/crease at the joint's inner side at full bend — the cost of 4
discrete stations. It reads as a fold at the natural crease location, not
a break, and the tool meets its acceptance; more stations / a smoother
falloff would soften it (follow-up, not a gate — the same limitation Tool
3 recorded for the 5-fan fold).

## Acceptance (Spec §C.5, Tool 2 items)
1. **Tool 2 equivalence: PASS — controllers won, no forced tie.** Same knee
   bend fixed with secondary controllers (Twist mode) shows better volume
   preservation than the corrective-key fix on the cross-section metric
   (knee 97.7% vs 79.8%; elbow 98.7% vs 91.8%), measured with Tool 3's
   apex-plane metric in the same run, same joints. The report says which
   won and why (above).
2. **No-clobber: PASS** — see numbers above (Tool 1's keys + drivers,
   Tool 3's fan bones + drivers, base Rigify layers, GNM face, hook-fix v3
   corr untouched; fan weights byte-identical).
3. **Export test: PASS** — Twist-mode secondary controllers + corrective
   keys export to GLB and drive (baked animation channels for all 8
   controller joints + 6 morph targets); Bendy-Bones mode is flagged
   Blender-only in the report (the GLB carries the joints but no
   bendy-bone data — verified, never silently dropped).
4. **Proof video: PASS** — fresh video of the NEW tooling only, own-eyes
   verdict above. (No existing video remade.)

## Files landed (this PR)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/secondary_controllers.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/controller_layout.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/test_secondary_controllers.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/test_secondary_controllers_results.json` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/render_twist_proof_video.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/__init__.py` (modified — v1.2.0, registers Tools 1 + 3 + 2)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/README.md` (modified — Tool 2 sections)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/install_check.py` (modified — Tool 2 ops + panel)
- `docs/build-a-bitch/ceiling/w18/controllers/adri-controllers.json` (new — secondary-controllers/v1 manifest)
- `docs/build-a-bitch/ceiling/w18/W18C2-REPORT.md` (new — this file)

## Remaining gaps (exact, not presented as done)
- **Spec C is now complete: Tools 1 + 3 + 2 all landed** (PRs #215, #219,
  this PR). The remaining Spec C work is roll-out: Kiriko (G8F, via
  Diffeomorphic import), Megami v25 — after their rig measurements land
  (Spec C.6); the presets validate bone names per rig at use time.
- **4-station angular fold:** the controllers leave a visible angular
  fold/crease at the joint's inner side at full bend (see the proof
  verdict). A follow-up can raise the station count or smooth the falloff;
  the acceptance bar (area within 10%) is met at 4 stations.
- **Elbow overshoot with Tool 1 composed:** both-on reads 104.5% at the
  elbow (Tool 1's elbow_90 morph + controllers sum past rest) — inside the
  10% bar, recorded, not hidden; the same overshoot Tool 3 recorded.
- **Live GLB driving** waits on the three.js runtime driving the controller
  joints from joint angles (the controllers export as joints + a baked
  sweep clip; their Blender drivers do not survive glTF) — the
  `secondary-controllers/v1` manifest is the contract; the runtime side is
  a follow-up.
- **W1 stays CLOSED — NOT FOUND** (557-key source unrecovered); Tool 2
  never needed it (no shape keys involved).

## Licence notes
- Auto-Rig Pro ($50/$25, Superhive — licence stated there only as
  "multiple licenses", unresolved): methods reference only. No ARP code,
  UI layout, Smart solver, preset rigs, Remap, X-Muscle, or
  secondary-controller layout was copied. The ARP licence question does
  not gate this build (Spec C §C.0).
- Ultimate Natural Bend Morphs ($29.95, proprietary DAZ store licence):
  the five categories + staged/keyed driver *ideas* only; the numbers are
  our own measurements on our own models.
- BioGearZ3D Riley pattern (proprietary RenderHub, $19.99): the
  per-character-JCM / keyed-shin *method* only.
- The controller layout, stations, fractions, tail lengths, and every
  number in the manifest are our own measurements on Adri's workhorse rig.
  Nothing paid was opened, copied, or redistributed.
