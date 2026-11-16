# Gap-fill Blender exports — items 4, 5, 6 (STAGED ONLY, nothing pushed)

Private only. Nothing in this job was pushed to any repo or shared anywhere.
Originals untouched; all work on copies under `~/workspace/gap-fill-work/work/`.
No guessed files, no faked exports, no substituted renders, no verbatim
commercial-game assets.

Blender 5.2 at `~/workspace/blender/blender-5.2.0-linux-x64/blender`.
Proven export settings used exactly (from `blender-first-work/REPORT.md`):
`export_format GLB`, `export_materials EXPORT`, `export_image_format AUTO`,
`export_texcoords True`, `export_normals True`, `export_tangents False`,
`export_apply False`, `export_yup True`, no Draco, no meshopt.
Static phone files: `export_animations False`; animated only where the source
has an assigned action. Proof floor: Cycles, denoising ON, 128 samples for
stills, bright well-lit plain background (0.92 grey world, Key 300 / Fill 150 /
Rim 100 area lights + Sun 2.0), no dark lighting, no texture downscale for
reference stills. One Blender job at a time in this work, sequentially.
Other jobs' files (Pond boots, all-models fix, belly poke v3, 12-model git
push) were not touched.

## Part 1 — 13 Toybox phone GLBs: FIXED-STAGED (all 13)

Sources verified on disk in `browser_downloads/sess-1547372171/` (14 Toybox
originals downloaded; AnalHook already has a GLB and was NOT re-exported).
Names verified against the download set, not guessed — including
HairBrush = `Brush_V1.0.0.blend` (confirmed in `land-fold-work` docs) and
BaseballBat = `BaseballBatBall_D5NUc1s.blend`.

Export v1 ran clean for all 13, then inspection of the GLB JSON found four
items needing fixes; a fix pass re-exported those four from fresh copies:

- **Sharpie (fixed):** v1 leaked rig-widget meshes (`WGT.Circle.Picker` x2)
  because the widget filter only matched `WGT-`, not `WGT.`. Fix pass
  removes every `WGT*` / `WDGT*` object. v1 also dropped the Grip texture
  because `Sharpie_Grip`'s surface was a node GROUP with its bake image
  unlinked; fix links packed `SharpieBodyBake` (2048 px) to a Principled
  Base Color. Final: 2 meshes, 3 images, 0 anims.
- **DoggyDong (fixed):** v1 had 0 images because `rubber`'s surface was a
  node GROUP, not Principled, so the exporter could not read the packed
  2048 px textures. Fix links packed `DoggyDong.Diffuse` to a Principled
  Base Color. Final: 1 mesh, 1 image (Diffuse, 201,453 B in GLB). The AO
  and Gradient maps fed the same custom group and have no single-slot
  glTF mapping without baking; they are NOT in the GLB — recorded, not
  silently dropped (they were never in any shipped GLB).
- **CokeBottle (node fixed, texture still missing):** `MetalLid`'s image
  node existed but was unlinked; fix links it to Principled Base Color.
  The texture file itself (`//../Textures/CokeTexture2K.png`) was never
  downloaded with the blend and exists nowhere on disk
  (`browser_downloads/Textures/` does not exist; no `CokeTexture*` file
  found). `LabelWhitePrint` was already linked and is equally file-less.
  Final GLB therefore still has 0 images — the label/cap render flat.
  This is a missing-source-file blocker, not an export failure. If Jay
  supplies `CokeTexture2K.png`, the working copy is already wired to use it.
- **CokeCan (texture missing, same cause):** label image
  (`//../Textures/CokeTextureLabel2K.png`) likewise never downloaded and
  absent from disk. The GLB's single 250-byte `Image` entry is an exporter
  placeholder for the missing file; no material references it
  (`Label` baseColorTexture = false). The label material additionally
  routes its image through a complex Droplet-Generator node-group chain,
  which the exporter cannot traverse even if the file existed. Final:
  1 mesh, 0 textured materials. Needs the texture file + a Principled
  relink of the label chain.
- **Corncob (0 anims, source-faithful):** the source action
  `PocketRocket.RigAction` is assigned to `Corncob.Rig` but contains only
  a single static keyframe per axis on the `Jiggle` bone — a pose, not
  motion. The exporter (with animation-size optimisation) drops the
  constant track. Inventing motion to force an animation would be faked
  output, so the GLB keeps 0 anims with the rig + Jiggle bone present
  for viewer posing. Logo texture present (1 image).
- **FloorDildo (0 anims, source-faithful):** the source action
  `RIG.DeformTest.RIG-Armature.CloudFK` (5 keys x 5 FK bones) is NOT
  assigned to any armature in the source, and neither armature in the
  file (`RBPony`, `RBPonySet`) contains a bone named `FK-Bone` — the
  action targets a rig that is not in this file. Assigning it blindly
  would be wrong, so it is left unassigned: 0 anims. Re-export is
  byte-identical to v1 (same SHA-256), confirming determinism.
  Proof: v4 still (both importer phantoms removed) shows the mint-green
  floor dildo with base, centred, filling the frame.
- **HorseDilder (0 images, source-faithful, transmission proven):** the
  mesh uses procedural `HorseMeat` (group → Principled, no image). The
  `Bake` material's `HorsemeatDif` image is 0x0 / unpacked — its file is
  absent from disk. 2 anims (`ArmatureAction`, `PoseLib`) exported.
  The GLB's `HorseMeat` carries `KHR_materials_transmission` factor 1
  (fully transmissive, no base colour) — confirmed as-authored from the
  source (Value.003 = 1.0 → Group.Transmission → Principled
  Transmission Weight), not an exporter default. That is why its proof
  still looks nearly invisible against the bright background: a clear
  glass-like prop refracting grey. The GLB is faithful; the still is
  honest, not a missing model. Its authored scale is also large
  (bbox ~3.9 units) versus the ~0.2-unit Coke props.
- **DoubleEnder (authored scale, not an error):** the GLB geometry is
  genuinely ~14.5 units long along X (683 vertices spread across
  -14.47..0, verified from the POSITION accessor — not a stray vertex).
  Its proof still correctly shows a long horizontal prop. Phone
  viewers scale to fit; the file is faithful to the source.
- **Sharpie (side view added):** the pen's long axis lies along Y, so
  the front (-Y) view is end-on (cap tip only). A side view from -X
  (`proof/Sharpie_side.png`) shows the full pen with the "Sharpie FINE
  POINT" logo texture — proving the Grip bake + LogoTip textures
  survived export. Both views are staged; the front view is kept as
  the honest front, not replaced.
- **Measurement caveat, corrected:** pixel-threshold measurement of
  pale props (white corncob, white can, white wand, pale tube) against
  the 194-grey rendered background under-counts badly (white plastic
  renders within 25 of background grey). Those stills were therefore
  verified BY EYE, not by threshold: Corncob, CokeCan, MagicWand and
  LubeTube all fill the frame correctly. Only genuinely dark/thin
  objects were trusted to threshold counts.
- **BenWa, DoubleEnder, HairBrush, MagicWand (0 images, source-faithful):**
  their materials have no image nodes at all in the source (plain /
  metal / rubber colours). Nothing was lost in export.
- **BaseballBat:** full-size textures kept (11,267,911 B of images in an
  11,300,208 B GLB — no downscale). 2 meshes, 3 images, 0 anims.
- **LubeTube:** label texture present (`Label_KY_Jelly`, 125,914 B in
  GLB). 2 meshes, 1 image, 0 anims.
- **MagicWand:** 1 anim (`ArmatureAction`) exported; widget objects
  (`WGT.Head`, `WGT.Switch`) produced no primitives and are absent from
  the GLB. 2 meshes, 0 images (source materials imageless).

Per-file numbers (bytes / SHA-256 / meshes / images / anims) are in
[MANIFEST.md](sandbox://workspace/gap-fill-work/blender-exports/stage/MANIFEST.md).
Re-import proof stills (front view, Cycles 128, denoised, bright) are in
`proof/` — one per item, rendered back from the staged GLB itself, not
from the source blend. Widget geometry, cameras and lights were removed
in working copies only. FRAMING BUG found in proof v1, correctly diagnosed in proof v2 (this
matters for the record): v1 stills measured tiny/off-centre for rigged
props — CokeBottle only 41 px tall, CokeCan nearly invisible, Corncob
76x65 px sitting low in frame — while unrigged BaseballBat filled
439 px. First theory (stale `matrix_world` needing a depsgraph update)
was WRONG: v2 debug prints showed pre- and post-update bboxes identical.
Real cause, proven by the v2 debug log: Blender's glTF importer creates
a phantom unit "Icosphere" mesh object when importing a SKINNED GLB —
it is NOT in the GLB JSON (e.g. BenWa's GLB has exactly 2 meshes, yet
the import scene gained an Icosphere with a +/-1 bbox), and it inflated
every skinned proof's framing box to size ~2.0 (camera ~4.4 units away
for a 0.19-unit bottle). The v2 job was therefore killed too, and a v3
run over all 13 items removes the Icosphere from the PROOF SCENE ONLY
(the staged GLBs are never modified) before framing, with per-item
debug prints of proof meshes, bboxes, centre, size and camera location.
A v3 gap remained: a 2-skin import creates `Icosphere` AND
`Icosphere.001`, so FloorDildo's v3 still was still poisoned (size
2.0); a v4 re-render with a prefix match fixed it (true bbox
0.149 x 0.182 x 0.351). Only v3 stills (plus FloorDildo v4 and the
Sharpie side view) count as proof. (Toybox GLBs themselves were never
affected — only the proof camera framing.)

Status: **FIXED-STAGED — all 13.** Two carry a missing-texture-file
caveat (CokeBottle, CokeCan) that only Jay can clear by supplying the
two `CokeTexture*.png` files; the rest are complete phone GLBs.

## Part 2 — Lae'zel textured GLB: BLOCKED-OOM (no file staged)

**Nothing staged for Lae'zel — deliberately.** The landed clay GLB
(`real-model-demo-v2/laezel_real.glb`, 4,756,452 B, 0 images, 1 anim)
is NOT re-shipped as textured, and no partial file is staged.

**Source verified:** the original female blend exists at
`real-model-demo-v2/_laezel/Lae'zel.blend`, exactly 675,653,991 B,
SHA-256 `be0325e7b6e1486443a818b80d52b491458e8d7fd2bfdf416027b99057e567e5`
(working copy hash-identical). It loads fine. The FUTA blend was never
opened or used; no `futaAvailable` flag is set anywhere by this job.

**Keep-set decided from a lean inspect** (objects + actions only — the
full inspect itself was OOM-killed, exit 137, while iterating
materials/images):
INCLUDE (her own female blend, no FUTA content, no substitutions):
`BG3 Female Rig` (417 bones), `BG3 Female` (23,956 verts),
`BG3 Eye Moisture` (964 verts, 6 shape keys), `Lae'zel Hair Rig`
(46 bones), `HAIR_GTY_F_Laezel_Mesh` (42,071 verts),
`HAIR_GTY_F_Laezel_Accessories_Mesh` (5,857 verts).
EXCLUDE (recorded): Clothing Rig + underwear/pants/footwear meshes
(outfit pieces; the phone model stays the bare base, as the landed file
was), all `*.Shape` bone-shape widgets, curves, Camera 1, lights.
Note: hair is included because it is her own character geometry, not
clothing and not a mode switch — the old 2-mesh file's baldness is part
of what looked wrong. The body mesh also carries 237 shape keys, and
the body material references an image literally named
`BG3 Futa Ass Normal.png` — that is a shared normal-map image inside
the FEMALE file's own material tree, not FUTA geometry or FUTA-blend
content (lean inspect proves no FUTA objects exist in this blend);
it is kept as authored, not treated as mode-mixing.
Animation (as the landed file has 1 anim, 1,251 channels, 0 morph
targets — verified from the clay GLB JSON): the full clip
`BG3 Female Rig.001|Scene`, frames 1–501 at 30 fps, not the 1–150
excerpt. Morph parity note: the clay file has 0 morph targets, so a
morphs-off textured export would still be exact structural parity —
but see the OOM result below; morphs-off did not save the export.

**Two real bugs found and fixed on the way:**
1. *Old clay cause, confirmed:* the old export script used
   `export_image_format='NONE'` — that alone explains the clay file.
   This job uses AUTO throughout.
2. *UDIM creator paths, FIXED:* the blend's textures point at dead
   creator-machine paths (`//../../Baldurs gate models and shit/...`).
   The v1 export died on `GTY_1001.jpg` with "No such file or
   directory". The v2 fix (relink by basename to the working copy's
   own `textures/` folder, full size) initially missed packed TILED
   images — the exporter loads UDIM tiles from disk even when packed
   ("unhappy UDIM" path) — and the v3 fix repoints ALL tiled images
   (`GTY_<UDIM>`, `BG3Bump_<UDIM>`, `SkinnyNormal_<UDIM>`,
   `GoliathTattoo_<UDIM>`, `Tattoo1–9_<UDIM>`, `Stockings A/B/C_<UDIM>`),
   whose 1001–1003 tiles all exist on disk. v3 got past file loading
   into mesh extraction, proving the relink works.

**Blocker — export OOM, twice, exit 137 (OOM-killer):**
- v3 (morphs on): died during `Splitting UDIM tiles into different
  primitives/materials` for the BG3 Female mesh (~90 s into body
  extraction), expanding ~40 UDIM-split primitives.
- v4 (morphs off, same relink): died even earlier, at `Extracting
  primitive: BG3 Female Mesh`, before UDIM splitting.
Both runs had sibling Blender jobs holding ~3 GB (belly-poke Cycles
render ~18% + all-models/spooki render ~22% at v4 time; only ~2.8 GB
free). The body mesh's full-res UDIM tiles + dozens of packed DDS
images (decompressed at full size) + 417-bone rig depsgraph exceed
what is free while siblings run. This is the same failure family as
Kasumi's exit-137 history, not a corrupt blend or a settings error.

**What is still owed for Lae'zel:** a quiet-window retry of the v3
script (`scripts/export_laezel_v3.py`: full morphs, full-size
textures, TILED relink, full 1–501 clip) with NO sibling Blender jobs
running and ≥5 GB free — then GLB verification (images present, 0
images = fail) and front + 3/4 proof stills
(`scripts/render_laezel_proof.py`, already written). Do NOT retry in
the current busy window: two attempts already died there, and a third
risks the OOM killer taking a sibling job instead. If the quiet-window
retry still OOMs, the fallback to discuss with Jay is a split export
(body and hair as two real exports merged mechanically) or a bigger-
memory machine — not a downscaled-texture or clay substitute.

Status: **BLOCKED-OOM — Lae'zel textured GLB still owed.**

## Part 3 — Recovery favorites, finished 100% versions: (assessment below)

Baseline re-verified this job (bytes + SHA-256 match the land-fold
inventory exactly): Conduit 44,804,972 B, Melanie 80,391,596 B,
Kasumi 45,008,308 B, Chun-li Summer 18,728,556 B. These staged WORKING
versions (reduced textures, morphs not baked) are NOT claimed as finished.

### Industry-standard finishing steps (researched from the recovery job's
own measured notes in `failed-unverified-2026-11-03/exports/exports.json`
and the Blender-first export rules)

1. **Full-size textures:** redo the working-copy pipeline at full
   resolution — relink external textures by filename to the archive's
   own texture folder (Conduit, Chun-li) or repack packed images WITHOUT
   scaling (Melanie, Kasumi: scaling alone does not persist for packed
   images; the recovery job proved the file stays full-size until
   repacked). Re-apply the Principled replacements for Daz / Diffuse /
   group materials at full res, since the exporter only ships images
   linked to a Principled Base Color.
2. **Morph / shape-key baking:** the Blender glTF exporter ships shape
   keys as morph targets when morph export is enabled. The phone-viable
   standard is a CURATED subset (expressions + body sliders actually
   used), not every key: each target stores full per-vertex deltas, so
   baking thousands of keys explodes file size and phone GPU memory.
3. **Verify with the proven settings** and parse the GLB JSON
   (morph target count, image sizes) — never trust the export log alone.

### Per-model verdict

- **Conduit — BLOCKED on two counts.** (a) Textures: full-res relink
  needs the rar's 467 MB texture folder (vs 49 MB at 1024 px); a
  full-res export is a multi-GB-RAM job that cannot run while sibling
  Blender jobs hold ~5 GB on this 7.7 GB VM. (b) Morphs: 1,468 source
  shape keys ≈ 46M morph vertices (recovery-job measurement). Baking
  all 1,468 is not phone-viable by any standard; a curated subset must
  be named first. Needs: a quiet window AND Jay's (or parent's) named
  morph subset. The working GLB stays staged, not finished.
- **Melanie Hazelton — closest to finishable, still BLOCKED on window.**
  Only 113 shape keys (bakeable in full), but full-size repack means
  re-running the 355 MB blend pipeline at full res, plus redoing the 8
  Principled replacements. Permanent gap, recorded: 18 images are
  genuinely absent from the source (creator-machine paths, never
  packed: Nike Air UDIM maps, glasses scratch/noise maps, Africa
  necklace, Bad Brains tee maps) — no finished version can contain
  them. Needs: a quiet window; then full-res repack + bake 113 keys.
- **Kasumi — BLOCKED, quiet-window plan on file.** 252 shape keys
  (bakeable in principle) + 76 packed images at 512 px in the working
  version. Per `keep-working-100/STAGED-NEW.md`: retry ONLY in a quiet
  window, single Blender, `-t 2`, morphs off first; if still OOM, a
  1024 px working copy for export ONLY, with the full-size version
  still owed and flagged. That window did not open during this job
  (belly-poke, Pond-boots and all-models Blender jobs ran throughout).
  Not attempted here — a retry now would risk OOM-killing sibling jobs.
- **Chun-li Summer — BLOCKED on two counts (same as Conduit).**
  Full-res relink needs the rar's 442 MB texture folder (vs 32 MB at
  1024 px); 1,646 source shape keys cannot all be baked into a phone
  GLB. Needs: a quiet window AND a named morph subset. Summer-only
  confirmed (no Thick file in the archive). Working GLB stays staged.

**What Jay / parent still needs for Part 3:** (1) a quiet window with
no sibling Blender jobs (or a bigger-memory machine) for the full-res
re-exports; (2) a named morph subset for Conduit (1,468 keys) and
Chun-li Summer (1,646 keys) — baking all is not a real option; (3)
acceptance that Melanie's 18 missing images can never be recovered
from the source. Nothing in Part 3 is staged as finished, and no
working version is relabelled as finished.
