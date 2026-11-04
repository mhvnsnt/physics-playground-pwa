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
4. **Fit the metarig to the mesh — in EDIT mode, landmark fit, not just
   height-fit.** This is the step that decides whether the rig is good or
   bad. Two traps, both found and fixed on GoldenThumbs:
   - **Rigify generate ignores object scale.** Object-scaling the metarig
     to the mesh height does NOT work — the rig still generates at the
     metarig's original height. The fit must be written into the EDIT
     bones: scale all edit bones by S = mesh height / metarig height and
     translate by the bounding-box align, in edit mode.
   - **Apply Mirror first.** GoldenThumbs is a HALF mesh (x >= 0 only,
     623 verts) with a Mirror modifier. Rigging the half mesh weights
     only the .L side. Apply the mirror first (1,220 verts, symmetric).
   - **Match the pose.** This mesh's arms hang DOWN along its sides, not
     in a T-pose. The finished lane rotates the metarig arms down to the
     hanging position (shoulder / upper_arm / forearm / hand landmarks,
     both sides) and moves finger/palm bones to the new wrist position.
     A metarig left in T-pose puts arm bones in empty space, and those
     bones get no weights.
5. **Generate Rig** (`pose.rigify_generate`). This builds the real rig:
   DEF- (deform, the bones that move the mesh), ORG- (original), MCH-
   (mechanism), plus control bones, IK/FK switches, and face controls.
6. **Parent the mesh with automatic weights** (`ARMATURE_AUTO`). Then
   measure: vertex groups total, vertex groups with weight > 0, weighted
   vertices / total vertices, top groups, and verts per major DEF bone.
   Automatic weights are a starting point — but on a well-fitted metarig
   they now reach most DEF bones (see the finished proof below), instead
   of 16 groups. Empty groups must be explained, not ignored: on this
   low-poly base they are face-detail and finger-segment bones whose
   geometry does not exist in the mesh.
7. **Pose test on the EVALUATED mesh, in the right mode.** Two more traps:
   - Read the evaluated mesh (`evaluated_get`), not base `data.vertices`
     — base verts do not move when bones move, so that test reads 0.0.
   - Rigify limbs default to **IK mode (IK_FK = 0.0)**. FK rotations are
     ignored in IK mode. Set **IK_FK = 1.0 (FK mode)** on the limb parents
     (`thigh_parent`, `upper_arm_parent`) before an FK pose test, or move
     the IK targets for an IK test. Both were verified on GoldenThumbs.
8. **Face rig + drivers, if present.** The human metarig carries face
   bones; face *expressions* (shape keys / drivers) come from the model
   itself, not from Rigify alone. Rigify does not ship an "ahegao" or
   adult expression pack — expression packs are separate assets (see the
   parent research job on animation/expression packs).
9. **Wiggle 2 (optional, NOT bundled, NOT usable for baking in 5.2).**
   Wiggle 2 is free (GPL-3.0, github.com/shteeve3d/blender-wiggle-2,
   single file `wiggle_2.py`, Blender Extensions Platform for 4.2+).
   Tested 2026-11-03 in Blender 5.2.0: it installs and enables, and the
   `wiggle.bake` operator exists — but baking FAILS in 5.2 with
   `'Bone' object has no attribute 'select'` (wiggle_2.py line 666),
   because that API was removed in Blender 5.x. Do NOT claim Wiggle 2
   baked anything in 5.2. Physique Lab's jiggle uses its own Verlet/XPBD
   labs, not Wiggle 2, unless Wiggle 2 is updated for 5.x or run in
   Blender 4.x (that fallback was not tested here and is not claimed).
10. **Export the phone GLB only after the Blender rig passes.** GLB keeps
    deform bones + skin + baked clip. It does NOT keep CTRL/MCH/ORG
    controls, IK, or drivers. Never present a GLB as the rig.

## Scripts

- `tools/blender5/rigify_lane.py` — first-fit lane (height-fit, v1 proof).
  Run in Blender 5.2 only:
  ```
  blender --background --python tools/blender5/rigify_lane.py -- <blend> <outdir>
  ```
- `tools/blender5/rigify_finish.py` — **finished lane (v2, use this one)**.
  Mirror-apply, edit-mode landmark fit, arms-down override, automatic
  weights, evaluated-mesh pose test, phone GLB copy:
  ```
  blender --background --python tools/blender5/rigify_finish.py -- <blend> <outdir>
  ```
  Both scripts write a result JSON (rig counts, skinning counts, gates,
  phone GLB path/size). Neither deletes objects or decimates before the
  check.

## Proof — GoldenThumbs feminine base, FINISHED run (v2) 2026-11-03

Source: `local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend`
— Character mesh, half mesh with Mirror modifier before the finish lane.

Finished run (Blender 5.2.0, finished lane `rigify_finish.py`):
- After mirror: **1,220 verts / 1,218 polys**, bbox
  (−0.4576, −0.2267, −0.0237) to (0.4576, 0.1388, 1.2931).
- Metarig edit fit: scale 0.6652, translate (0.0, −0.008, −0.0237),
  arms rotated down to the hanging pose, both sides.
- Generated rig: **706 bones** — 160 DEF, 159 ORG, 167 MCH, rest controls/
  widgets; 44 IK pose bones; 156 face bones.
- Skinning: parent = rig, **160 vertex groups total, 93 non-empty
  (93 DEF non-empty), 1,220/1,220 verts weighted**, symmetric L = R.
  Major DEF verts: spine family 128, shoulder L/R 56 each,
  upper_arm L/R 74 each, forearm L/R 292 each, hand L/R 96 each,
  thigh L/R 140 each, shin L/R 153 each, foot L/R 11 each,
  toe L/R 134 each, pelvis L/R 43 each. Top groups:
  DEF-forearm.L/R.001 167 each, DEF-toe.L/R 134 each,
  DEF-forearm.L/R 125 each, DEF-shin.L/R.001 119 each.
- Pose test (evaluated mesh, IK_FK = 1.0): **8/8 PASS** — upper_arm.L
  0.3861 m max, forearm.L 0.0699 m, thigh.L 0.6333 m, shin.L 0.16 m,
  spine 0.068 m, head 0.2694 m, upper_arm.R 0.3861 m, thigh.R 0.6333 m
  (1,220 evaluated verts each). IK check also passed: moving
  upper_arm_ik.L in IK mode moved the mesh 0.2071 m max.
- Phone GLB copy (local only): 409,612 bytes.

**Honest verdict: FINISHED for this base mesh.** The partial-skin gap
from the v1 lane (16/160 groups) is closed: 93/160, no major body bone
empty, pose 8/8. What stays coarse, plainly: the 67 empty groups are
spine segments covered by neighbouring segments, face-detail bones
(brow / lid / tongue / jaw / nose / lip / cheek detail), and
finger-segment bones — this 1,220-vert base has no distinct mouth
interior, tongue, eyelid, brow, nose-tip, or separate finger-segment
geometry, so those groups have no verts to weight. Face-detail and
hand skinning are coarse on this mesh, not a finished high-detail
face/hand rig. The foot/toe split is also coarse (foot 11 vs toe 134
per side). Rigify has no DEF-head, DEF-neck, or DEF-chest — it uses
spine.002/.003 for chest and spine.005/.006 for neck/head.

### Earlier v1 proof, kept for comparison

Fresh run (height-fit metarig, object scale, half mesh, Mirror not
applied): 706 bones, but only **16/160 groups non-empty**, 623/623 verts
weighted, one-sided (.L only). Pose test 0/8 — later shown to be a
FALSE test (base mesh data, not evaluated mesh, plus limbs in IK mode),
not a rig failure. Do not reuse that test method.

### Heavy model check — Kiriko Blacked (NOT re-rigified)

Kiriko (28 MB blend + 169 MB textures) already has a finished rig, so
the finished lane was applied as verification, not regeneration —
re-running Rigify on her would destroy the existing driving setup:
- Body mesh `Kiriko Mesh`: 20,516 verts, 175 vertex groups,
  20,516/20,516 verts weighted, parented to the Genesis rig `Kiriko`
  (246 bones).
- Rigify rig `Kiriko_RIGIFY` (624 bones) drives those Genesis bones
  through Copy Transforms constraints (e.g. lThighBend copies
  DEF-thigh.L, head copies DEF-spine.007). Posing Genesis bones
  directly reads 0.0 — the same false-test trap as above.
- Pose test via Rigify FK controls (evaluated mesh, subsurf disabled,
  IK_FK = 1.0): **5/5 PASS** — thigh_fk.L 0.6287 m max (2,102 verts
  moved), upper_arm_fk.L 0.6025 m (2,265), forearm_fk.L 0.0632 m
  (1,922), spine_fk 0.1093 m (4,505), head 0.085 m (4,333).
- Hair mesh (217,516 verts), eyebrows (18,680), lashes (464) are
  parented to the same Genesis rig in the same file.
- Lae'zel was NOT re-rigified either: she already has the BG3 Female
  Rig (417 bones) and a real clip (frames 1–501). A full-blend render
  on this VM was previously OOM-killed (exit 137) at 7.7 GB RAM, so any
  future full-file Lae'zel work must start body-mesh-only.

Full numbers: `docs/rigify-goldenthumbs-result.json`.

## What Rigify is NOT

- Not a Daz Genesis rig (see `docs/rigify-vs-genesis.md`). Genesis is
  Daz-native, imported via Diffeomorphic as MHX (or Rigify-converted).
  The 21-job universal bone map translates between Rigify and Genesis.
- Not an auto-expression system. Face bones exist; expression shape keys
  / drivers must come from the model or an expression pack.
- Not Wiggle 2, not a mocap system. Mocap/animation packs are applied to
  a Rigify rig by retargeting, not by Rigify itself.
