# Conduit — Genesis 535 decision: DROPPED (unused source rig, with evidence)

Decided 2026-11-04 by file inspection, NOT by asking Jay (per his order:
"Get all the bones she needs" — researched from the files).

## Decision

**Conduit does NOT need the Genesis 535 bones. The Genesis fault is dropped.**
The bones she needs are: **Rig 663 + conduit upper kit 18 + hair 7 = 688** —
exactly the three skins already in the staged/landed Conduit GLB.
The Genesis 8 Female armature (535 bones) is a dormant Daz source rig left
over from import. It drives nothing. Restoring it as a second skin would add
535 dead bones, not restore any motion, weight, or morph.

This is a file-evidenced exception to the literal original-full rule, not a
general licence to reduce rigs: every bone that deforms, parents, constrains,
or drives anything in Conduit is kept. Genesis is the only armature in the
file that meets none of those tests.

## Files checked

- Original: `~/workspace/keep-working-100/extracted/conduit/Conduit Model.blend`
  (606 MB) — inspected twice with headless Blender 5.2 scripts
  (`/tmp/conduit_genesis_check.py`, `/tmp/conduit_check2.py`).
- Staged/landed GLB: `~/workspace/land-push-work/repo/examples/conduit/Conduit.glb`
  (44,804,972 B) — JSON chunk parsed directly.
- Earlier export record: `~/workspace/failed-unverified-2026-11-03/work/conduit_report.json`
  (armatures 18 / 535 / 7 / 663, 1,468 shape keys, 0 actions).

## Evidence (all from the original blend)

1. **No mesh is bound to Genesis.** Every deforming mesh's ARMATURE modifier
   points at Rig, conduit upper kit, or hair — never Genesis:
   - Conduit Mesh (18,666 verts) → Rig; Body Suit (66,416) → Rig;
     Harness (128,457) → Rig; suit Mesh (11,929) → Rig;
     Eyelashes (464) → Rig; conduit upper kit Mesh (6,675) → conduit upper kit;
     hair Mesh (3,532) → hair. Piercings/conduit kit are rigid, parented to Rig.
2. **No vertex group needs Genesis.** All 535 Genesis bone names are also Rig
   bone names (shared 535, Genesis-only 0). Groups on the meshes are Rigify
   DEF-* names and Daz facial names, and they bind through the Rig modifier.
   No mesh is weighted ONLY to Genesis; no group name exists only on Genesis.
3. **No parenting to Genesis.** Objects parented to Rig: Body Suit, conduit kit,
   Conduit Mesh, conduit upper kit, Eyelashes, hair, Harness, both piercings.
   Objects parented to Genesis: none. Genesis's own parent: none, and it sits
   offset at (-0.047, 0, 0.175) while Rig sits at (0, 0, 0) — a dormant import
   leftover, not the posed rig.
4. **No cross-armature constraints.** Full (unsampled) pose-constraint census:
   Genesis → Genesis 369, Genesis → None 227, Rig → Rig 446, Rig → None 227.
   Zero constraints on any bone target the other armature. Object constraints
   targeting Genesis: 0 of 0 total object constraints.
5. **Drivers: Genesis-armature drivers are internal only.** Of 2,223 drivers:
   - 151 target the Genesis armature object — every one owned by the Genesis
     object itself (its own internal MCH/ORG constraint mechanics). They drive
     nothing outside Genesis and vanish with it.
   - 425 target `Genesis 8 Female Mesh:KEYS` — a shape-key datablock, NOT the
     armature. That datablock belongs to the body mesh data itself
     (mesh datablocks `Genesis8Female` / `Genesis8FemaleEyelashes` = the staged
     GLB's mesh names). Those are mesh-internal morph links (e.g. Body Suit
     shape keys following the body's own morph keys). Dropping the armature
     does not touch them, and glTF morph targets carry the morphs anyway.
   - 207 target Rig, 1,753 target `rig` (Rigify internals) — the live rig.
   - Zero drivers use a Genesis bone as a variable bone target.
6. **No animations to break.** Actions in the original: 0. There is no
   Genesis-authored pose or clip that a re-export would lose.
7. **The Genesis-free file already proves it.** Staged GLB skins are exactly
   [663, 18, 7], 10 meshes, 44 images, 0 animations, with audit weight
   coverage 255,583 / 256,425 verts weighted (remainder = rigid accessories,
   not Genesis loss).

## Bone accounting

| Armature | Bones | Deform bones | Needed? |
|---|---|---|---|
| Rig | 663 | 173 | YES — drives all body/clothing meshes |
| conduit upper kit | 18 | 17 | YES — drives upper-kit mesh |
| hair | 7 | 7 | YES — drives hair mesh |
| Genesis 8 Female.001 | 535 | 171 | NO — drives no mesh, parent, constraint, or external driver |
| **Total needed** | **688** | **197** | **= staged GLB skins [663, 18, 7]** |

## What remains for Conduit (separate faults, NOT closed by this decision)

- Texture count/names: staged 44 images vs 116 loaded in the original
  (119 total, 3 with no file) — exact image-list recovery still owed;
  do not re-export on count alone.
- Texture size: staged textures at 1024 px vs original size — recorded
  separately from this bone decision.
- Life/motion: 0 actions in the original — Conduit still NEEDS-RETARGET
  (open-licensed mocap, her own bone map) before she counts as alive.

## Re-export list update

Remove "Conduit (Genesis 535 second skin or a recorded decision)" from
`~/workspace/all-models-fix/audit/REEXPORT-LIST.md` and replace it with:
"Conduit — Genesis fault DROPPED per this decision; remaining items are
texture-list/size recovery and retarget, not bones."
