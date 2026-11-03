# Rigify workflow — Physique Lab (Blender 5.2, GPL)

Rigify is Blender's own rigging system. It ships with Blender (GPL) — it is
not installed separately, not bought, and not a Daz product. This lane is
the rig pipeline from now on, under the original-first rule: the `.blend`
rig is the main rig; a GLB is only a phone copy made after the Blender rig
passes its checks.

## Workflow, in order

1. **Open the original `.blend` as-is.** Do not delete, decimate, or strip
   meshes before the check. See `tools/blender5/original_first_check.py`.
2. **Enable Rigify** (`bpy.ops.preferences.addon_enable(module='rigify')`).
   Rigify is bundled with Blender; do not vendor its code into the repo.
3. **Add a human metarig** (`armature_human_metarig_add`). The metarig is a
   template skeleton: 159 bones for the human metarig, including face
   bones (lips, jaw, brow, cheek, eyes, nose, ears).
4. **Fit the metarig to the mesh.** This is the step that decides whether
   the rig is good or bad. Height-fit alone (scaling the whole metarig to
   the mesh height) is a first fit only. A production fit moves every
   metarig bone onto the mesh landmarks — spine, arms, legs, hands, face —
   by hand or by a landmark script. That per-bone fit is NOT claimed for
   the GoldenThumbs proof below.
5. **Generate Rig** (`pose.rigify_generate`). This builds the real rig:
   DEF- (deform, the bones that move the mesh), ORG- (original), MCH-
   (mechanism), plus control bones, IK/FK switches, and face controls.
6. **Parent the mesh with automatic weights** (`ARMATURE_AUTO`). Then
   measure: vertex groups total, vertex groups with weight > 0, weighted
   vertices / total vertices, top groups. Automatic weights are a starting
   point, not a finished skin — empty groups and one-sided weights must be
   painted by hand before a model is called finished.
7. **Face rig + drivers, if present.** The human metarig carries face
   bones; face *expressions* (shape keys / drivers) come from the model
   itself, not from Rigify alone. Rigify does not ship an "ahegao" or
   adult expression pack — expression packs are separate assets (see the
   parent research job on animation/expression packs).
8. **Wiggle 2 (optional, not bundled).** Wiggle 2 is an external jiggle
   add-on. It is NOT installed on this VM and NOT used by this lane.
   Physique Lab's jiggle uses its own Verlet/XPBD labs, not Wiggle 2,
   unless Wiggle 2 is installed separately.
9. **Export the phone GLB only after the Blender rig passes.** GLB keeps
   deform bones + skin + baked clip. It does NOT keep CTRL/MCH/ORG
   controls, IK, or drivers. Never present a GLB as the rig.

## Script

`tools/blender5/rigify_lane.py` — run in Blender 5.2 only:

```
blender --background --python tools/blender5/rigify_lane.py -- <blend> <outdir>
```

It writes `rigify_lane_result.json` (rig counts, skinning counts, gates,
phone GLB path/size). It never deletes objects or decimates before the check.

## Proof — GoldenThumbs feminine base, fresh run 2026-11-03

Source: `local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend`
— Character mesh 623 verts / 609 polys, 0 bones, 0 materials before rigging.

Fresh run (this job, Blender 5.2.0, height-fit metarig, automatic weights):
- Metarig: 159 bones, height 1.9796 m scaled by 0.6652 to mesh height 1.3168 m.
- Generated rig: **706 bones** — 160 DEF, 159 ORG, 167 MCH, rest controls/
  widgets; 384 bones with constraints; 44 IK pose bones.
- Face bones: 156 (lips, jaw, brow, cheek, eyes, nose).
- Skinning: parent = rig, **160 vertex groups total, only 16 non-empty**,
  but 623/623 verts weighted (every vert has at least one group). Top
  groups: DEF-thigh.L 375, DEF-pelvis.L 351, DEF-thumb.03.L 280,
  DEF-f_middle.03.L 271, DEF-f_ring.03.L 253, DEF-foot.L 155.
- Phone GLB copy: 362,256 bytes, 2 meshes, 1,090 nodes, skins present,
  first skin 706 joints, 1 animation (the EmptyAction placeholder, not a
  real clip), 0 images (base mesh has no materials/textures).

**Honest verdict: rig generated, skin PARTIAL, not finished.**
16/160 non-empty groups means automatic weights only reached a small set
of deform bones — the height-fit metarig is not positioned inside this
low-poly mesh well enough for clean weights. The rig is usable as a
starting rig and for the 21-job bone map, but it is NOT a finished,
hand-painted skin. The remaining work is per-bone metarig fitting +
weight painting, then re-measure (target: most DEF groups non-empty and
weights spread across both sides, not 16 groups only).

## What Rigify is NOT

- Not a Daz Genesis rig (see `docs/rigify-vs-genesis.md`).
- Not an auto-expression system. Face bones exist; expression shape keys
  / drivers must come from the model or an expression pack.
- Not Wiggle 2, not a mocap system. Mocap/animation packs are applied to
  a Rigify rig by retargeting, not by Rigify itself.
