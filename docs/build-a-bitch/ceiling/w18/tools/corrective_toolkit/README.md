# W18 Corrective Toolkit — Tool 1: `corrective_keys` + Tool 3: `joints_fans` + Tool 2: `secondary_controllers`

Original Blender add-on (Blender 5.2 target) for the Build-A-Bitch line —
CEILING Phase 3, Spec C of the W18 clean-room spec
(`docs/build-a-bitch/ceiling/w18/NATIVE-PACKS-CLEAN-ROOM-SPEC.md`).

## What it does

### Tool 1 — corrective shape keys

Pose a joint with its IK-FK chain → capture the deformed mesh state as a
relative shape key → auto-create its driver from the driving joint's
rotation, with staged multi-key support (Spec B §B.2) and keyed-start
support (BioGearZ3D pattern). Operator flow:

1. Select joint → set stage angle → **Capture corrective** → sculpt delta
   (optional) → **Create driver** (driver variable = joint rotation,
   staged interpolation across the stage angles in the JCM manifest).
2. Or one click: **Build Set From Preset** builds every stage key +
   driver for one Spec B category preset.

The five Spec B categories are supported out of the box as named presets
(`presets.py`) — thigh/buttock, knee stages, elbow/carpal, neck, scapula.
**A preset only fills in the driver shape** (joint, axis, sign, stage
table, keyed start). The sculpted delta is always the artist's own.

### Tool 3 — joints fans (v1.1.0)

Helper fan bones at elbow, wrist, thigh, knee: each fan carries a
fraction of the joint rotation proportional to its angular position
around the hinge axis, so the joint cross-section keeps its area —
volume preservation without dual-quaternion skinning. Operator flow:

1. **Build Fans From Preset** — measures the joint (centre, hinge axis,
   mixed-weight transition zone — all from the model's own bones and
   weights), creates 5 fan bones (heads at the joint centre, tails fanning
   in the bend plane at 0/45/90/135/180°), one driver per fan
   (`fraction * bend`), and re-weights the mixed zone onto the fans.
2. **Measure Joint Volume** — cross-section area at rest and at full bend,
   in the slice plane that ISOLATES the joint's tube (per joint/direction:
   apex plane for knee/elbow/wrist-flexion, parent plane for wrist
   extension, child plane for the thigh — see "Cross-section area" below).

The fan layout is written to a `joints-fans/v1` JSON manifest
(`docs/build-a-bitch/ceiling/w18/fans/<model>-fans.json`) — one schema for
the Blender tool and any runtime that needs the layout.

### Tool 2 — secondary controllers (v1.2.0)

Bendy-bone twist controllers along limbs as an alternative/complement to
corrective keys — the fine-pose sculpt layer. Operator flow:

1. **Build Controllers From Preset** — measures the joint (centre, hinge
   axis, mixed-weight transition zone — same measurement as Tool 3),
   creates 4 controller bones (2 twist segments per limb section: heads
   all at the joint centre, tails collinear with the limb — parent section
   0.2 = half section / 0.4 = full section up-limb, child section 0.6 =
   half / 0.8 = full down-limb), one driver per controller, and
   re-weights the mixed zone onto the controllers by the hinge-angle
   coordinate.
2. **Measure Joint Volume** — cross-section area at rest and at full bend,
   same apex-plane metric as Tool 3, so the two tools compare
   apples-to-apples.

Three modes: **Twist** (parented to the weight-parent, driver
`fraction * bend`, exportable — baked to bone rotations in a GLB
animation clip); **Additive** (parented to the child bone, driver
`(fraction − 1) * bend`, net rotation still `fraction * bend` — the
additive layer); **Bendy-Bones** (Twist parenting + driver, controller
bones carry `bbone_segments = 3` — Blender-only, flagged as such in the
export report, never silently dropped).

**The controller must never replace a corrective where a corrective is
the measured fix.** A corrective sculpts local volume the bend cannot
supply; a controller spreads the bend itself. Where the measured defect
is a local collapse the corrective owns it; the controller is the
fine-pose layer on top. The headless test measures both on the same
joint in the same run and reports which won and why — no forced tie.

The controller layout is written to a `secondary-controllers/v1` JSON
manifest (`docs/build-a-bitch/ceiling/w18/controllers/<model>-controllers.json`).

## Method (ours — clean-room)

**Tool 3 — fans.** A joint's fan bones sit on the hinge axis at the
measured joint centre (the child bone's rest head) and fan out in the bend
plane at 0/45/90/135/180° from the parent-limb direction; fan *i* carries
rotation fraction `angle/180` of the joint rotation, driven as
`fraction * bend` on its local X (the hinge axis, set by numeric roll
alignment, verified to dot > 0.9999). The deform pair is found BY WEIGHTS,
not by bone hierarchy — on Adri the limb segments are two DEF bones (main
= proximal half, `.001` = distal half), so the knee's weight-parent is
`DEF-thigh.L.001`, not `DEF-thigh.L`, and the hip's is `DEF-spine`, not
`DEF-pelvis.L`. Only vertices with mixed parent/child weights move: their
weight is redistributed over the two bracketing fans by
`f_v = angle(vertex − centre, parent_dir) / 180°`; total weight is
preserved and everything else is untouched.

Why it preserves volume: linear-blend collapse at a hinge loses area by
`cos²(Δ/2)` for two rotations Δ apart. Five fans cap the largest gap any
vertex is blended across at 30° (120° knee / 4 steps) → worst-case area
ratio `cos²(15°) = 0.933`, inside the 10% bar.

**Tool 2 — controllers.** A joint's controller bones sit on the hinge
axis at the measured joint centre (the child bone's rest head) with tails
collinear with the limb — 2 twist segments per limb section (parent 0.2
= half section / 0.4 = full section; child 0.6 = half / 0.8 = full);
controller *i* carries rotation fraction `station/1` of the joint
rotation, driven as `fraction * bend` on its local X (the hinge axis, set
by numeric roll alignment, verified to dot > 0.9999). Heads MUST sit at
the centre: a bone's skinning rotation turns about the line through its
head, so an offset head rotates vertices about a displaced parallel axis
— probe 1 of the Tool 2 lane (heads at axial stations, weights by axial
position) measured 57% of rest at 120° knee bend, WORSE than the 79%
no-fix baseline; the centre-head layout measures 97.7%. The weight
coordinate is the hinge angle, `f_v = angle(vertex − centre, parent_dir)
/ 180°`, bracketed over the stations [0 = parent DEF bone, .2/.4/.6/.8 =
controllers, 1 = child DEF bone]; the axial coordinate was tried and
rejected — it shears the tube front/back. Same volume mechanism as the
fans: four controllers + two DEF endpoints give 5 gaps of 0.2 × bend, so
at the 120° knee the largest gap is 24° → worst-case area ratio
`cos²(12°) = 0.957`, inside the 10% bar.

**One weight-owner per zone.** Tool 2 and Tool 3 both own the
mixed-weight transition zone — only one can hold the weights live. If
Tool 3's fans already own the zone, a Tool 2 build skips re-weighting,
records `weights_applied: false` + `weight_owner: "joints_fans"` in the
manifest, and still creates the controller bones + drivers. Tool 1
(shape keys) composes fully with Tool 2 — keys and weights are
independent.

**Cross-section area.** The acceptance metric is a number, measured in the
slice plane that ISOLATES the joint's tube — a fixed plane is NOT a
cross-section at large bends (at 120° knee bend the folded shin crosses it
lengthwise and the "area" reads 265% of rest). The planes, per joint and
direction (each chosen by ring-closure validity in probes 5–9, never by
the area value): knee/elbow = APEX plane (through the centre, normal =
the bent tube's centreline tangent at the apex), slice-polygon primary;
wrist flexion = apex ray-star WINSORISED (the hand's bulk inflates the raw
star to 144% in extension — contaminant rays are capped at 1.4x the rest
radius in the same direction and interpolated across); wrist extension =
PARENT-plane slice-polygon (15 mm up the forearm, where the hand clears
it); thigh = CHILD-plane ray-star at +120 mm along the thigh (the first
offset where the tube separates from the pelvic blob — the apex ray sums a
collapsed tube + uncollapsed pelvis and overshoots to 122% fans-on). Both
metrics are measured fans-off AND fans-on in the same run, at the same
plane. Where a polygon does not close (the hip blob at the apex), that is
recorded in the manifest, not hidden.

**Capture.** The posed mesh is read from the dependency graph, optionally
sculpted, then baked into a *relative* shape key by per-vertex inverse
linear-blend skinning: `K = M⁻¹(F − t)` with `M = Σ wᵢRᵢ`,
`t = Σ wᵢtᵢ`, where `Rᵢ/tᵢ` are each bone's rest-to-pose transform in mesh
space and `wᵢ` the vertex's normalised deform weights. Adri's workhorse
rig uses linear blending (`use_deform_preserve_volume == False`), so the
inverse is exact up to float precision. Every capture self-verifies: it
re-poses with the key at 1.0 and reports the residual against the captured
shape, and it auto-validates the skinning model (normalised vs raw
weights) against the evaluated armature-only pose before inverting.

**Drivers.** One driver per stage key. The driver variable is the driving
joint's local rotation on its bend axis (TRANSFORMS, LOCAL_SPACE). The
driver F-curve interpolates LINEAR between the stage angles (radians,
signed by the bend direction), so only the two adjacent stages are active
at any angle — no popping. Below `keyed_start_deg` every stage is 0;
above the last stage the last key holds at 1.

**Manifest.** Every build writes/updates a `jcm/v1` JSON manifest
(`docs/build-a-bitch/ceiling/w18/correctives/<model>-jcm.json`) — one
schema shared with Spec B. The three.js runtime drives
`morphTargetInfluences` from joint angles per the same table, so the
Blender driver and the web runtime agree by construction.

**Naming.** `<model>_<joint>_<category>_<stage>`, e.g.
`adri_DEF-shin.L_knee_90`. Bone names are validated against the rig.

**Safety (Tool 2).** The tool adds ONLY controller bones (own `TWIST`
bone collection), controller vertex groups, controller drivers, and the
re-weighting of mixed parent/child weights in the joint transition zone
(or skips the re-weighting, recorded, when Tool 3's fans own the zone).
It never adds, removes, renames, or re-parents a base bone, never touches
a shape key or its drivers, and restores the pose when done. The headless
test diffs bone lists + shape-key lists + driver lists before/after to
prove it — and builds Tool 1's set first, then Tool 3's fans on a second
import, so the test proves the tool composes with both (Tool 1's 6 keys +
drivers and Tool 3's 20 fan bones + drivers survive Tool 2 untouched).

**Safety (Tool 3).** The tool adds ONLY fan bones (own `FAN` bone
collection), fan vertex groups, fan drivers, and the re-weighting of mixed
parent/child weights in the joint transition zone. It never adds, removes,
renames, or re-parents a base bone, never touches a shape key or its
drivers, and restores the pose when done. The headless test diffs bone
lists + shape-key lists + driver lists before/after to prove it — and
builds Tool 1's set first, so the test also proves the two tools compose
(Tool 1's 6 keys + drivers survive Tool 3 untouched).

## Install

Copy this folder to Blender's add-ons directory (or install the folder as
an add-on), enable **W18 Corrective Toolkit (Tools 1 + 3 + 2)**, and find the
panels in the 3D Viewport sidebar under **W18 Correctives**.

## Headless test

```sh
blender -b --python test_corrective_toolkit.py -- <Adri.glb> <out.json>
blender -b --python test_joints_fans.py -- <Adri.glb> <out.json>
blender -b --python test_secondary_controllers.py -- <Adri.glb> <toolkit_dir> <out.json> <export.glb> <controllers_manifest.json> <jcm_manifest.json> <measure_glb.py>
```

The Tool 1 test imports Adri's workhorse GLB, builds the 4-stage knee set +
2-stage elbow set via the operators, asserts capture residuals, driver
ramp values at sampled angles, no-popping, and the no-clobber diff, then
exports a GLB (`export_morph=True`, `export_apply=False`) and checks the
new morph targets with `measure_glb.py`. Results land in
`test_corrective_toolkit_results.json` next to the test.

The Tool 3 test imports Adri's workhorse GLB, builds Tool 1's knee+elbow
set first, then builds all four joints' fans (knee, elbow, wrist, thigh)
via the operators, and asserts: fan bones + drivers + roll alignment,
fan rotation fractions at full bend, weight conservation in the mixed
zone, cross-section area at full bend within 10% of rest with fans on
(per-joint/per-direction primary metric — apex polygon knee/elbow, apex
winsorised ray wrist flexion, parent polygon wrist extension, child ray
thigh +120 mm) vs the fans-off baseline in the same run, the no-clobber diff (bone delta = exactly the 20 fan bones;
shape-key and driver lists identical), and the GLB export (20 fan joints
+ 6 morph targets). Results land in `test_joints_fans_results.json`.

The Tool 2 test imports Adri's workhorse GLB four times (fresh import per
phase), builds Tool 1's knee+elbow set first, then builds the Twist
controllers (knee+elbow) via the operators, and asserts: controller bones
+ drivers + roll alignment + tail geometry (2 segments per section, heads
at the centre), controller rotation fractions at full bend, weight
conservation in the mixed zone, and the EQUIVALENCE comparison on Tool 3's
apex-polygon metric in the same run — baseline vs corrective-only vs
controllers-only vs both — reporting which won and why (no forced tie).
It then proves Additive mode (same net rotation, same area, drivers
`(f−1)*bend`, parented to the child bone), Bendy-Bones mode
(`bbone_segments = 3`, flagged Blender-only in the export report), the
Twist bake-to-GLB export (controller joints + baked animation channels +
6 morph targets), and the no-clobber diff on a Tool 1 + Tool 3 import
(bone delta = exactly the 8 controller bones; Tool 3's fan bones +
drivers and Tool 1's keys + drivers identical; fan weights untouched —
the build skips re-weighting and records `weight_owner: joints_fans`).
Results land in `test_secondary_controllers_results.json`.

## Proof

Adri's knee, 0→120° bend, before (keys muted) vs after (keys driven),
with the knee-slab cross-section extents overlaid:
`adri-knee-corrective-w18c-tool1-20261116.mp4` (see `W18C-REPORT.md` for
the own-eyes verdict).

Adri's knee + elbow, full bend, fans OFF vs fans ON, side views plus an
axial knee view with the rest cross-section ring overlaid, area numbers
on screen: `adri-fans-joints-w18c-tool3-20261116.mp4` (see
`W18C3-REPORT.md` for the own-eyes verdict).

Adri's knee + elbow, full bend, corrective-keys fix vs
secondary-controllers fix side by side, cross-section numbers on screen:
`adri-twist-secondary-w18c-tool2-20261116.mp4` (see `W18C2-REPORT.md` for
the own-eyes verdict).

## Licence / clean-room

Original code under the repo's own terms. Paid references are methods
reference only, never bought, downloaded, or cracked:
- Auto-Rig Pro ($50 Full / $25 Lite, Superhive — licence stated there only
  as "multiple licenses"; unresolved, and irrelevant here since no ARP
  code is used).
- Ultimate Natural Bend Morphs ($29.95, proprietary DAZ store licence) —
  the five categories + staged/keyed driver *ideas* only; the numbers are
  our own measurements on our own models.
- BioGearZ3D Riley pattern (proprietary RenderHub, $19.99) — the
  per-character-JCM / keyed-shin *method* only.

Native topology is the floor: correctives run on the topology that came
with the model. Never decimate, proxy, or strip.
