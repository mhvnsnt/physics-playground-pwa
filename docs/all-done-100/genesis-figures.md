# Genesis figures, texture bake, morphs, and Blender Studio female mesh

**Date:** 2026-11-03. **Blender 5.2.0** at
`~/workspace/blender/blender-5.2.0-linux-x64/blender`.
**Private only, local only.** No model files were pushed by this job, and
this job itself pushed nothing — the parent pushes this doc only.
No paid purchase was made, and no `.duf` / `.dsf` / `.dbz` file was
demanded or used. No such files exist in the workspace; the Genesis
evidence below is inside the `.blend` files themselves (mesh names,
armature names, and DAZ materials), not in filenames.

**Plain version first:** Kiriko and Adri are already Genesis figures
that were brought into Blender before this job, and both already have
a working Rigify rig. This job did not re-import them, because there
is nothing to re-import from — a `.blend` file is the *result* of an
import, not the thing you import. What this job did do, and measured:
a real texture bake for Kiriko's phone copy (it worked, no crash),
a morph test that proves morphs *can* survive a phone export but make
the file much bigger, and a complete Blender Studio female body with
a new Rigify rig that actually moves.

**Originals untouched:** every change was in memory only. The source
files were never saved over — their dates and sizes are unchanged:
Kiriko `28 MB` (Sep 2), Adri `340 MB` (Jul 15), Studio bundle
`48 MB` (Jan 20, 2026).

## 1. Genesis / Diffeomorphic-equivalent — PASS (documented, not re-imported)

### What "Diffeomorphic-equivalent" means here, exactly

Diffeomorphic (the `import_daz` add-on, version 5.3.0, installs and
enables in Blender 5.2.0, 306 DAZ tools registered in a prior check)
is the tool that imports DAZ figures into Blender. Its input is DAZ
files (`.duf` / `.dsf`). **These two figures are already Diffeomorphic
output, not input.** Claiming a fresh `.duf` import here would be
false: there is no `.duf` to import, and re-running an import is not
possible or needed. The closest industry-standard equivalent on
already-imported figures is therefore: verify the rig conversion
that Diffeomorphic already produced, name which conversion applies,
and name which does not. That is what was done.

### Kiriko — `Kiriko Blacked.blend`

| Check | Measured result |
|---|---|
| Body mesh | `Genesis8Female`, 20,516 verts, 20,330 polys, 21 materials, 415 shape keys, UVs: `Base Female`, `Advance Pussy UVs`, `Headlights UVs 0` |
| Body object | `Kiriko Mesh`, 175 vertex groups, parent `Kiriko`, Armature modifier target `Kiriko`, plus Subsurf |
| Genesis armature | `Kiriko`, 246 bones, **hidden in the source file** (`hide=True`) — this is why an earlier phone export had 0 skins until it was unhidden in memory |
| Rigify armature | `Kiriko_RIGIFY`, 624 bones, 692 constraints |
| Who drives whom | Genesis `Kiriko` has **234 Copy Transforms constraints, all targeting `Kiriko_RIGIFY`** (examples: `lThighBend` ← `DEF-thigh.L`, `lFoot` ← `DEF-foot.L`). So Rigify drives Genesis. Rigify's own 227 Copy Transforms are internal (DEF bones ← tweak bones). |
| Other meshes | Hair 217,516 verts / 0 shape keys, brows 18,680 / 12, lashes 464 / 12, panty 596 / 268 (panty is **not** in the phone copy) |
| GZM helper meshes | `GZM_Foot` (16 verts), `GZM_Gaze` (32), `GZM_Knuckle` (18), `GZM_MJaw` (16), `GZM_MTongue` (8), `GZM_Pectoral` (16) — 0 shape keys, 0 vertex groups each. These are DAZ control helpers, not morphs and not exported in the phone copy. |
| Materials / images | 32 materials in the full file, 74 images, 0 packed. The phone copy's 29 materials contain **0 Principled BSDF** nodes (DAZ group nodes instead) — that is why the phone copy needed a Principled conversion, and now a bake (see §2). |
| Animations | 0 actions in the source. No animation can be "preserved" from a source that has none. |

**Conversion status, Kiriko:** Rigify conversion **applies and is
already done** (Rigify → Genesis via Copy Transforms, above).
MHX conversion **does not apply**: MHX is MakeHuman's exchange
format, these are DAZ Genesis figures, not MakeHuman figures, and
there is no `.mhx` file. Converting Genesis to MHX would be the
wrong format, not an industry-standard step here.

### Adri — `Adrii_v5.2.blend`

| Check | Measured result |
|---|---|
| Body mesh | `Adri Mesh`, 20,525 verts, 20,346 polys, 18 materials, **557 shape keys**, UVs: `Base Female`, `Golden Palace` |
| Body object | `Adri Mesh`, 191 vertex groups, parent `Adri Rig`, Armature modifier target `Adri Rig`, plus Subsurf |
| Main armature | `Adri Rig`, **727 bones**, 716 constraints, including 261 Copy Transforms — all internal to that rig (examples: `DEF-spine` ← `tweak_spine`), the same Rigify pattern as Kiriko's Rigify rig |
| Hair rigs | `Hair 1 Rig` 89 bones, `Hair 2 Rig` 57 bones, 0 constraints each (plain skinning rigs, not Rigify) |
| Other meshes | Hair 1: 63,720 verts / 0 shape keys; Hair 2: 86,237 / 0; Dress 7,213 / 151; Bottom 6,161 / 71; Eyelashes 464 / 67; Pastie 1,264 / 557; Necklace 2,728 / 61 |
| GZM helper meshes | Same six as Kiriko, same vertex counts, 0 shape keys |
| Materials / images | 44 materials, 106 images, 104 packed |
| Animations | 0 actions |

**Conversion status, Adri:** Rigify conversion **applies and is
already done, in a simpler form than Kiriko's** — there is no
separate Genesis armature to drive; the Rigify rig (`Adri Rig`,
727 bones) *is* the skinning rig the body is parented to. MHX
**does not apply**, for the same reason as Kiriko. No Adri phone
GLB was exported in this job; Adri numbers above are source-file
measurements only, not GLB claims.

## 2. Texture bake for the Kiriko phone copy — PASS (no OOM)

A proper bake was attempted, not just another Principled
conversion. It ran in **~25 seconds** on this VM (7.7 GB RAM, 4
cores) with **no out-of-memory error and no failure**.

**How the bake was done (plain version):** the phone copy's
Principled materials were kept as the bake *source* (they carry the
colour maps), then Blender's Cycles renderer painted all of the
body's colour maps into one single new texture, using the body's
`Base Female` UV map. The body mesh's Subsurf modifier was switched
off for the bake so the bake matches the base phone mesh, not a
subdivided render mesh. Bake settings: diffuse colour only, direct
and indirect light off, 1024 × 1024, 1 sample, CPU.

**Baked texture (local only):**
`~/workspace/no-homework-work/kiriko-bake/kiriko_body_baked_1024.png`
— 887,773 bytes, 1024 × 1024,
**75.9% of pixels non-black** (the rest is empty UV space, which is
normal). It was baked from 21 distinct body materials.

**Baked phone GLB (local only, never push the binary):**
`~/workspace/kiriko-phone-local/kiriko_phone_baked.glb`

| Check | Baked GLB | Principled GLB (previous, for comparison) |
|---|---|---|
| Size | **37,048,932 bytes (35.33 MiB)** | 39,333,284 bytes (37.51 MiB) — baked is 5.8% smaller |
| Meshes | 4 (body, hair, brows, lashes) | 4 |
| Body primitives / materials | **1 primitive, 1 material (`BAKED_Body`)** | 21 primitives, 21 body materials |
| Total materials | **9** | 29 |
| Textures / images | **10 / 8** (baked body PNG is the 8th image, 887,773 bytes embedded) | 30 / 14 |
| Nodes / skins / joints | 251 nodes, 1 skin, 246 joints (Genesis) | 251 nodes, 1 skin, 246 joints |
| Morphs / animations | 0 / 0 (morphs off in this export, see §3) | 0 / 0 |

**What the bake loses, honestly:** this is a diffuse-colour-only
bake. It does **not** carry the normal maps, bump maps, specular
maps, or tattoo/decal overlay layers that the Principled conversion
also omitted, and the body now has a single roughness (0.6) instead
of per-part roughness, and the transparent eye-moisture / cornea
parts are baked as flat colour (their transparency is not baked).
**Recommendation, not a swap:** keep the Principled GLB as the
default phone copy and keep the baked GLB as a second, simpler
option (one body material instead of 21). The bake proves the route
works; it does not prove it looks better, and no phone live test is
claimed for either file.

## 3. Morph preservation — measured, not assumed

**Shipped phone copies (Principled and baked): 0 morphs.** Both
were exported with morphs off, by choice, to keep the file small.
That is a choice, not a limit of the format — and it must not be
reported as "morphs preserved".

**Morph-enabled trial export (local only, not a phone recommendation):**
`~/workspace/no-homework-work/kiriko-bake/kiriko_phone_morph_test.glb`
— 85,019,668 bytes, exported with `export_morph=True` from the same
Principled conversion, parsed with the pure-Python GLB parser.

| Mesh in phone copy | Source shape keys | Morph targets in GLB (per primitive) | Morph names kept? |
|---|---|---|---|
| Body `Genesis8Female` | 415 | **414** (415 minus the Basis key) | Yes, in `extras.targetNames` |
| Lashes | 12 | **11** | Yes |
| Brows | 12 | **11** | Yes |
| Hair | 0 | **0** | n/a — nothing to preserve |
| **Total distinct** | — | **414 + 11 + 11 = 436 distinct names** (duplicated across each mesh's primitives, which is why the file balloons) | — |

**Cost of morphs:** 85,019,668 bytes vs 39,333,284 for the same
Principled copy without morphs (**+116%**). Animations in the morph
trial are still **0**, because the source has 0 actions — morph
targets are present with default weights, but no animation plays
them. The six GZM helper meshes are not morphs in the GLB and are
not included. **Adri morphs were not exported:** its source counts
(body 557 → 556 expected if exported the same way, lashes 67 → 66,
etc.) are expectations from the source, not GLB measurements, and
are not claimed as GLB results. A baked-plus-morphs combined GLB
was **not** tested and is not claimed.

## 4. Blender Studio female mesh — PASS with stated caveats

**Source:** `local-models/primaries/human-base-meshes-bundle-v1.4.1.zip`
(49 MB) → `human_base_meshes_bundle.blend`. Re-measured this job:
**382 mesh objects / 227 mesh datablocks, 0 armatures, 0 shape keys,
0 materials** (the skeleton collection's meshes carry 1 material
each, but the body meshes carry none), 25 cameras.

**Correction to the task's premise:** the female body is **not**
loose parts to assemble. `GEO-body_female_realistic` is already a
complete body — **10,582 verts, 1.64 m tall, 0.84 m wide**, arms
hanging down at its sides, head at the top. The stylised female
body is a separate complete body (12,502 verts). The head, eye,
hand, jaw and foot meshes in the bundle are alternatives and
reference pieces, not pieces of this body. So "assembly" here meant:
take the complete realistic female body, add its two eye meshes,
and give it a rig — which is what was done.

**What was built (local only, never push the binaries):**
- `~/workspace/no-homework-work/studio-female/studio-female-realistic-rigified.blend` (13,690,842 bytes, plus a `.blend1` backup made by Blender)
- `~/workspace/no-homework-work/studio-female/studio-female-realistic-rigified.glb` (2,959,828 bytes)

**Steps and measurements:**

| Step | Result |
|---|---|
| Body moved to origin, eyes re-seated | Body at (0,0,0); eyes corrected by +1.34 m in x (the body originally sat at x = −1.34) to (0.020, −0.122, 1.534) and (−0.046, −0.120, 1.534) |
| Skin material | 1 plain Principled material added (skin colour, **no textures** — the bundle ships none, so none are claimed) |
| Rigify metarig | Default human metarig (159 bones) scaled ×0.83 to the 1.64 m body, arm bones refit to hang down (shoulder 1.32 m, elbow 1.05 m, wrist 0.78 m), leg bones refit (hip 0.90 m, knee 0.46 m, ankle 0.07 m) |
| Rigify generate | **706-bone generated rig** (`rig`), 160 DEF deform groups on the body |
| Skinning | Automatic weights: body 160 vertex groups, each eye 160 groups, Armature modifier target `rig` |
| GLB | 3 meshes, 1 material, **1 skin with 706 joints**, 0 animations, 0 morphs (source has 0 shape keys, so 0 is correct, not a loss). Exported body verts 42,340 (triangulation / seam splits from 10,582), eyes 2,176 each. The body's Multires level 3 (677,442 evaluated verts) is **not** in the GLB — the exporter used the base mesh. |

**Pose test — PASS, with one necessary switch:** rotating the
FK arm bone does nothing in the rig's default mode, because
Rigify's default `IK_FK` value is 0 (IK mode) on
`upper_arm_parent.L`. Setting `IK_FK = 1.0` (FK mode) and rotating
`upper_arm_fk.L` by 0.6 rad moves the body: evaluated bounding box
goes from x-max 0.421 → 0.221 and y-min −0.334 → −0.435, and the
box returns to rest when the rotation is cleared. That is real
movement of the skinned mesh, not a rig that only exists on paper.

**Blockers hit, and the workaround used for each (Muse-side):**

1. *Rigify generate failed on the first try* — `ValueError:
   Vector.angle: zero length vectors` in Rigify's limb pole-angle
   step. Cause: a perfectly straight arm (and leg) has no elbow
   vector for Rigify to measure. Workaround: a slight bend at the
   elbow (forearm head y +0.02, wrist y −0.02) and knee (knee y
   +0.02, ankle y −0.01). Generate then succeeded.
2. *Eye bone-parenting failed twice* — first the operator reported
   "No active bone" (the active bone is lost when leaving pose
   mode), then a manual matrix formula put the eyes 0.416 m too
   high in z. Workaround: skin the eyes with automatic weights
   like the body instead of bone-parenting them. Proof: rotating
   the head bone changes the eye mesh's evaluated bounds, so the
   eyes follow the head.
3. *Vertex-index pose test failed at first* — the body's Multires
   level 3 makes 677,442 evaluated verts from 10,582 source verts,
   so a source vertex index does not address the same vertex after
   evaluation. Workaround: pose test by whole-mesh bounding box,
   above.
4. *The first rigged file saved during this job was broken* (partial
   Rigify rig from the failed generate, eyes 1.34 m away from the
   head, 0 pose movement). It was deleted and replaced by the
   re-run file listed above; the broken file is not delivered.

**Not claimed for the Studio figure:** no textures (none exist in
the bundle), no face morphs (none exist), no phone live test, and
the fitted metarig is an approximation from mesh measurements, not
a hand-placed artist rig — finger and face bones are Rigify
defaults scaled to the body, not fitted bone by bone.

## Files for the parent (docs only to push)

- **This doc (staging):** `~/workspace/all-done-100-work/docs/genesis-figures.md`
  → parent maps it to `docs/all-done-100/genesis-figures.md` on push.
- Measurement sources kept local: `~/workspace/no-homework-work/genesis-check/`
  (`kiriko_diag.json`, `adri_diag.json`, `studio.json`).

## Local-only binaries (do NOT push)

- `~/workspace/kiriko-phone-local/kiriko_phone_baked.glb` (37,048,932 bytes) + `.json`
- `~/workspace/no-homework-work/kiriko-bake/kiriko_body_baked_1024.png` (887,773 bytes)
- `~/workspace/no-homework-work/kiriko-bake/kiriko_phone_morph_test.glb` (85,019,668 bytes) + `.json`
- `~/workspace/no-homework-work/studio-female/studio-female-realistic-rigified.blend` (13,690,842 bytes)
- `~/workspace/no-homework-work/studio-female/studio-female-realistic-rigified.glb` (2,959,828 bytes)

## Summary: pass / fail per item

1. Genesis / Diffeomorphic-equivalent — **PASS** (verified, documented; fresh import correctly not claimed; MHX not applicable).
2. Texture bake — **PASS** (real Cycles bake, 1024 px, no OOM, baked GLB measured).
3. Morph preservation — **PASS as a measurement** (shipped phone GLBs: 0 by choice; morph-enabled trial: 414 body / 11 lashes / 11 brows, names kept, 85 MB cost).
4. Blender Studio female — **PASS with caveats** (complete body rigified with Rigify, 706-bone rig, FK pose test passes, eyes skinned; no textures or morphs in the bundle to preserve).
5. Nothing in this job was technically impossible. The three real blockers (straight-limb Rigify failure, eye parenting, Multires pose-test index) each had a Muse-side workaround, listed in §4, and the broken first Studio file was discarded, not delivered.
