# W18 Corrective Toolkit — Tool 1: `corrective_keys`

Original Blender add-on (Blender 5.2 target) for the Build-A-Bitch line —
CEILING Phase 3, Spec C of the W18 clean-room spec
(`docs/build-a-bitch/ceiling/w18/NATIVE-PACKS-CLEAN-ROOM-SPEC.md`).

## What it does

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

## Method (ours — clean-room)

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

**Safety.** The tool adds ONLY shape keys and drivers. It never adds,
removes, renames, or re-parents a bone, never edits the base rig, and
restores the rest pose when done. The headless test diffs bone lists +
shape-key lists before/after to prove it. (The first capture on a mesh
with no shape keys creates the `Basis` key — the relative-key reference
the mesh needs; without it the first corrective would become the basis
itself and drop out of the glTF export.)

## Install

Copy this folder to Blender's add-ons directory (or install the folder as
an add-on), enable **W18 Corrective Shape Keys (Tool 1)**, and find the
panel in the 3D Viewport sidebar under **W18 Correctives**.

## Headless test

```sh
blender -b --python test_corrective_toolkit.py -- <Adri.glb> <out.json>
```

The test imports Adri's workhorse GLB, builds the 4-stage knee set +
2-stage elbow set via the operators, asserts capture residuals, driver
ramp values at sampled angles, no-popping, and the no-clobber diff, then
exports a GLB (`export_morph=True`, `export_apply=False`) and checks the
new morph targets with `measure_glb.py`. Results land in
`test_corrective_toolkit_results.json` next to the test.

## Proof

Adri's knee, 0→120° bend, before (keys muted) vs after (keys driven),
with the knee-slab cross-section extents overlaid:
`adri-knee-corrective-w18c-tool1-20261116.mp4` (see `W18C-REPORT.md` for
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
