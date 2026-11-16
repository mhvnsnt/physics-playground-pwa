# Pond fix — measured diagnosis, v1 flaw, corrected v2, and why v2 must NOT land as "boots fixed"

Originals untouched. Served file `examples/pond/Pond.glb` (7,053,488 B) NOT replaced by this lane.
All three Pond GLBs on disk are byte-identical (MD5 3e1124a3…82):
`lane10-work/phone/pond_phone.glb`, `lane10-work/audit/pond_copy.glb`, `hold-none-work/src/Pond.glb`.
No Pond/Tsuyu `.blend` exists on disk. Meshopt workaround that works: run Blender with
`LD_LIBRARY_PATH=<blender>/lib` (libmeshoptimizer.so lives there); the first import attempt
without it failed to load the decoder. Exports here are non-meshopt, so they load without it.

## Measured diagnosis (before fix, from pond_copy.glb)

| Mesh | Verts | Material | Location (Blender, rest) | UV |
|---|---|---|---|---|
| Tsuyu | 124,292 | Material / eyes / skin_face | full body, z 0–1.662 | Material slot clean 0–1; eyes slot 1,284 loops ALL shifted −16; skin_face slot 14,742 loops ALL shifted −16 |
| Holo_001 | 73,784 | suit | torso/legs, z 0.118–1.387 | clean 0–1 |
| Plane_003 | 24,180 | suit | wide flat piece, z 1.21–1.339 | clean 0–1 |
| Belt | 4,668 | outfit | waist, z 1.018–1.094 | ALL 4,668 loops shifted −16 |
| Googles | 6,864 | googles_mask | head top, z 1.631–1.8 | ALL 6,864 loops shifted −16 |
| hair | 6,087 | hair | head, z 0.784–1.692 | ALL 6,087 loops shifted −16 |
| Mask | 540 | googles_mask | face, z 1.441–1.513 | ALL 540 loops shifted −16 |
| Mesh0000_003 | 24,852 | boots | CENTRE, x ±0.083, y −0.241…−0.091, z 0.664–0.841, centroid z 0.757 — hip/crotch height, NOT feet | tiny patch u 0.710–0.733, v 0.307–0.319 |
| Mesh0000_004 | 30,708 | penis | CENTRE, x ±0.082, y −0.427…−0.099, z 0.667–0.882, centroid z 0.804 — crotch | full 0–0.98 |

So the UV problem is NOT a mirror/flip: it is an exact −16 shift in U and V on 42,285 loops.
Fix applied per-loop, only where shifted: add 16. After fix every remaining mesh is 0–1, 0 loops outside.

Mesh0000_003 weights: Hips 11,482 verts, LeftLeg 6,109, RightLeg 5,773, LeftUpLeg 744, RightUpLeg 744.
No vertex group on any foot/toe bone, no mesh anywhere spans the feet with a boot material.
Boots texture `boots_Base_color.png` (2048×2048) exists in the file, but no foot geometry exists to wear it.

Textures in the shipped file (only 5): Tsuyu_skin, skin_face, suit_Base_color, penis, boots_Base_color.
eyes, hair, googles_mask, outfit have NO image in this file at all — their "lost textures" cannot be
restored from this file. After the UV fix they render as clean flat colours in the correct shapes,
never as a wrong/boot texture. Face IS textured: skin_face.png (1024, painted face — eye sockets,
mouth, hairline) now samples correctly after the UV repair.

Western Heart check (read-only, GitHub connector): repo `mhvnsnt/TRIPPEDD-Production-studios-`
at 592d1b89 contains NO Pond/Tsuyu file. Code search `repo:… Tsuyu` = 0 hits; `Pond` = 2 hits
that are only the word "correspond" in two docs. `production/` holds only Wizard Gang FLA
puppets WG101–WG109. So the "fixed more in Western Heart" Pond version could NOT be found or
compared there — if it exists, it is not in that repo as reachable here. Nothing was copied
from TRIPPEDD into Physique Lab.

## v1 (15,702,008 B, SHA-256 7d887919…f0de2b) — FLAWED, do NOT land
Removed BOTH Mesh0000_003 and Mesh0000_004. Wedge correctly gone, but boots mesh and
boots_Base_color.png also gone (audit_after images: skin_face, suit_Base_color, Tsuyu_skin only).
That is the opposite of the boots fix. Superseded by v2. Not landed.

## v2 — corrected on paper, FAILS the render boots test, do NOT land as boots-fixed
[Pond_fixed_v2.glb](sandbox://workspace/pond-fix-work/Pond_fixed_v2.glb) —
18,208,864 B, SHA-256 b572af0e0483b4290c5138108ef3c53887c51a6bcd859e335d42b6c0882161b6
- Removed: Mesh0000_004 (30,708, penis wedge) only, plus the Icosphere import artefact.
- Kept: Mesh0000_003 (24,852, boots) with boots material → boots_Base_color.png.
- UV fix as above; WH_Skeleton 52 bones, bone names unchanged, no rig swap.
- Orphans purged in the working .blend (mesh data removed first, then material/image purge):
  materials_after = Material, boots, eyes, googles_mask, hair, outfit, skin_face, suit —
  NO penis. images_after = Tsuyu_skin.png, boots_Base_color.png, skin_face.png, suit_Base_color.png —
  NO penis.png.
- GLB JSON audit: 8 meshes, materials suit→suit_Base_color, boots→boots_Base_color,
  Material→Tsuyu_skin, skin_face→skin_face, eyes/hair/googles_mask/outfit texture=None (flat colours),
  4 images, 1 skin, 0 animations, mesh nodes = the 8 meshes only, no Icosphere node, no penis.
- Blender re-import audit: WH_Skeleton 52 bones, same 8 meshes, boots image present, penis absent.

RENDER PROOF — bright Cycles still, [renders/still_v2/pass1.png](sandbox://workspace/pond-fix-work/renders/still_v2/pass1.png):
restoring Mesh0000_003 puts a dark green/black boot-textured blob BACK AT THE CROTCH
(between the legs, same place the wedge was), and her feet are STILL BARE.
So Mesh0000_003 is the second foreign crotch piece wearing boot texture — exactly Jay's
"one ended up wearing the boot textures" — it is NOT her boots at her feet.
Landing v2 would trade a pink crotch blob for a dark crotch blob and still show no boots.
That fails the "render proof showing boots" gate, so v2 is NOT landed.

## Icosphere note (for the audit_after question)
Icosphere (42 verts, unparented, no material) is created by Blender's glTF importer on every
re-import — Lane 10's own render script hides it by name for this reason. It is NOT a node
in either exported GLB (JSON node lists prove this: v1 = 7 mesh nodes, v2 = 8 mesh nodes).
In v2's working .blend, objects_after excludes it because it was deleted before export;
audit_after lists it only because that audit re-imports the GLB in Blender.

## What is actually true now
- Wedge gone: YES, in both v1 and v2 (v2 render: no pink wedge).
- Hair/eyes/goggles/face UVs fixed: YES (42,285 loops, all meshes 0–1). Face texture works.
  Hair/eyes/goggles/belt own textures: STILL MISSING — no such image exists in the shipped file.
- Boots shipping: NO, in either file. v1 has no boots mesh/texture; v2 has boots mesh/texture
  but they sit at the crotch, not the feet. Real boot geometry is not in this file.
- Rig intact: YES, WH_Skeleton 52 bones in both, names unchanged.
- Motion: v1 authored walk frames (31, renders/motion/f0001–f0031.png) exist; v2 motion was
  NOT rendered because its still already fails the boots gate — do not claim motion proof for v2.

## What landing needs (decision for Jay / parent, not taken here)
1. The Western Heart Pond source file that actually contains real boot geometry at the feet —
   it is not in the TRIPPEDD repo as reachable here, so its location must be supplied; OR
2. Jay authorises building new boot geometry for her feet (new work, not a restoration); OR
3. Jay accepts the clean wedge-free file with bare feet as an interim land (that file would be
   a re-export of v2 with Mesh0000_003 removed again — i.e. v1's mesh set — with the v2
   orphan purge applied, re-audited, NOT the current v1 file as-is).

Do NOT land Pond_fixed.glb (v1) and do NOT land Pond_fixed_v2.glb as boots-fixed.
