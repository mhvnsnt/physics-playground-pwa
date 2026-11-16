# W18 Corrective Toolkit — Tool 1: `corrective_keys` + Tool 3: `joints_fans`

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
an add-on), enable **W18 Corrective Toolkit (Tools 1 + 3)**, and find the
panels in the 3D Viewport sidebar under **W18 Correctives**.

## Headless test

```sh
blender -b --python test_corrective_toolkit.py -- <Adri.glb> <out.json>
blender -b --python test_joints_fans.py -- <Adri.glb> <out.json>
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

## Proof

Adri's knee, 0→120° bend, before (keys muted) vs after (keys driven),
with the knee-slab cross-section extents overlaid:
`adri-knee-corrective-w18c-tool1-20261116.mp4` (see `W18C-REPORT.md` for
the own-eyes verdict).

Adri's knee + elbow, full bend, fans OFF vs fans ON, side views plus an
axial knee view with the rest cross-section ring overlaid, area numbers
on screen: `adri-fans-joints-w18c-tool3-20261116.mp4` (see
`W18C3-REPORT.md` for the own-eyes verdict).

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
