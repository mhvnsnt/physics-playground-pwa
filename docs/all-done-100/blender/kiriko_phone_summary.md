# Kiriko phone GLB — textured + compressed + USD tests

**Date:** 2026-11-03. **Private only** — Jay's private Physique Lab
(`mhvnsnt/physics-playground-pwa`). No model files pushed by this job.
All GLB/USD/texture outputs below are **local only** in
`~/workspace/kiriko-phone-local/` and must NOT be pushed to the repo.
The parent does the single repo push (results files only, not model files).

**Source verified on disk (exact path):**
`~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend`
— note the folder is lowercase `Kiriko blacked`, not `Kiriko Blacked/`.
28,463,254 bytes; textures folder 176,331,467 bytes; 74 images in Blender,
0 packed, 0 missing, 0 actions. The source file was never saved or modified
by this job — every change was in-memory only.

**Daz note (Jay, 2026-11-03 ~06:29):** some rigs are Daz rigs and are
legally owned, private use only, no Daz products redistributed. Kiriko's
Genesis rig is Daz-derived; this job used Diffeomorphic-style handling for
private local conversion only. No Daz product files are in any output.

## Why the old phone copy had 0 textures

The old copy (`no-regen-work/kiriko_phone_full.glb`, 140,996,100 bytes /
134.46 MiB) had 29 materials but **0 textures / 0 images**. Root cause,
measured, not a guess: **0 of the 29 materials contain a Principled BSDF
node.** Every Material Output Surface input comes from a DAZ group node
(DAZ Diffuse / Top Coat / Glossy / Transparent / Thin Wall, Ultimate
Moisture Shell, Advanced Pussy Redux Shell). The glTF exporter only exports
Principled BSDF, so it dropped every texture. This is a converter gap, not
a broken download — the source loads textured in Blender.

## Step 1 — Textured phone GLB: PASS

**File (local only):** `~/workspace/kiriko-phone-local/kiriko_phone_textured.glb`
— **39,333,284 bytes (37.51 MiB)**, down 72.1% from the 134.46 MiB baseline
even after adding textures.

| Check | Result |
|---|---|
| Meshes | 4: body, hair, brows, lashes |
| Materials | 29 (`PHONE_<original>`), 24 textured, 5 plain by design |
| Textures / images in GLB | **30 / 14 — greater than 0, textured claim met** |
| Nodes / skins | 251 nodes, 1 skin: `Kiriko`, 246 joints |
| Animations / morphs | 0 / 0 (source has 0 actions; morphs off by phone choice) |
| Parse check | Pure-Python GLB parser + Blender 5.2 re-import: armature restored (246 bones, 4 child meshes), all 29 materials |

**How:** Principled-BSDF conversion, no bake (no OOM; each export ~4 s).
Base colour = main `_D` map; normal = `_N` map where the source has one
(hair, bow, eyes); hair-strand alpha = RGBA built from C2 colour + OP/O
opacity maps; plain colour / transparent fallbacks for the 5 materials with
no source texture (brow layers, cornea, eye moisture). Phone textures
downscaled to max 2048 px with PIL (JPEG q85 colour, PNG normal/RGBA,
15 files, 22,026,151 bytes, local only); original 4096 px files untouched.
**Not carried (honest approximation, not a bake):** tattoo/decal overlay
layers, `_B` bump maps, `_S` specular maps. A full bake was not needed and
was not attempted.

**First-attempt failure, fixed:** the first textured export had 0 skins /
4 nodes because the Genesis armature is **hidden** in the source file
(`hide=True`), and the glTF exporter skips hidden armatures. Fixed by
unhiding Genesis in-memory only. Side finding: the old baseline's skin was
named `Kiriko_RIGIFY` (624 joints) — the wrong rig. Vertex groups prove
Genesis is the true skinning rig (173/175 groups match Genesis, only
14/175 match Rigify), so Rigify was dropped from the phone copy.

**Warnings on record:** exporter notes a shared texture node for hair
colour+alpha (expected); joint influences over 4 are trimmed to the top 4
(standard glTF limit); hair alphaMode came out as BLEND, not the MASK
intended from HASHED — hair will use transparent blending on phone.

**Phone choices:** Rigify dropped; shape keys off (source keeps its 415
body shape keys — the phone copy trades expressions for size); Genesis
only. **No live phone test is claimed** — deployable build comes first.

## Step 2 — Compression: PASS for both (exported AND parsed)

Base = textured phone GLB above (39,333,284 bytes). Textures are
byte-identical in all three files (21,337,788 bytes embedded) — compression
only shrinks geometry/skin/JSON (17,995,496 → meshopt 5,725,304, −68.2% →
Draco 1,988,548, −89.0%).

| File (local only) | Size | vs textured | vs baseline | Extension | Parse |
|---|---|---|---|---|---|
| `kiriko_phone_textured_meshopt.glb` | 27,063,092 B (25.81 MiB) | −31.2% | −80.8% | `EXT_meshopt_compression` (used + required) | GLB parser + Blender re-import OK (246 bones) |
| `kiriko_phone_textured_draco.glb` | 23,326,336 B (22.25 MiB) | −40.7% | −83.5% | `KHR_draco_mesh_compression` (used + required) | GLB parser + Blender re-import OK (246 bones) |

**Both are claimed compressed** because each exported AND parsed.
**First-attempt failures, fixed:** both first failed when invoking the
`blender` binary directly — meshopt `libmeshoptimizer.so: cannot open
shared object file`, Draco `libdraco.so.9: cannot open shared object
file` — even though the exporter logged both libraries as "available".
The bundled `.so` files live in `blender-5.2.0-linux-x64/lib/` and that
directory was not on `LD_LIBRARY_PATH` (the Blender launcher normally sets
it). Setting `LD_LIBRARY_PATH=<blender>/lib` fixed both. This very likely
explains the previous job's Draco failure too.
**Phone viewer caveat:** compressed GLBs require a decoder in the viewer
(three.js supports both with decoder libs). Keep the uncompressed textured
GLB as fallback for viewers without those decoders.

## Step 3 — USD test: PASS as a test, NOT a phone format here

**File (local only):** `~/workspace/kiriko-phone-local/kiriko_phone_textured.usd`
— 19,541,968 bytes (18.64 MiB), plus an external
`~/workspace/kiriko-phone-local/textures/` folder (~21 MB). Total on disk
~40 MB, and the `.usd` alone is **not** a single self-contained file.
Exported with Blender `wm.usd_export` (same PHONE materials, Genesis
unhidden, animation/shape keys off, preview surface on). First call failed
(`export_textures_mode='PACK'` is not a valid enum in 5.2; valid values
are KEEP/PRESERVE/NEW) — the fallback with default texture mode succeeded.

**Preserves vs glTF:** exact original vertex counts on re-import (body
20,516, hair 217,516, brows 18,680, lashes 464 — glTF re-import inflates
these by triangulation/seam splits to 22,913 / 217,796 / 18,680 / 490);
246-bone armature; all 29 PHONE materials and 15 texture images with file
paths on re-import.
**Drops / differences vs glTF:** textures NOT embedded (external folder
must travel with the `.usd`); no Draco/meshopt-style geometry compression;
material `-` becomes `_` on round-trip (cosmetic); vertex-group counts
shift slightly (body 174 vs source 175; lashes 17 vs 16; brows 9 vs 8;
hair 17 vs 16); a stray world HDR texture was copied into `textures/`
with a copy warning (not part of the phone materials); phone skinning via
UsdSkel in a phone runtime was NOT tested.
**Why not the phone format here:** Physique Lab is a PWA/phone app built
around glTF (three.js glTF loader). USD needs a separate loader, is not a
single file here, has no compression parity, and no phone test has been
run. USD is useful as an interchange/archival copy (it keeps exact vertex
counts), not as the phone deliverable.

## Files in this results folder (safe for the parent's single push)

- `kiriko_phone_results.json` — full measured results (this summary's source)
- `kiriko_phone_summary.md` — this file
- `parse_glb.py` — pure-Python GLB parser used for every measurement
- `export_phone.py` — Blender Principled-conversion + glTF export script
- `export_usd.py` — Blender USD export script
- `diag_materials.py`, `diag_materials.json`, `diag_groups.py`,
  `diag_groups.json` — material/group diagnosis proving the DAZ-group root cause

## NOT claimed

No live phone test; no texture bake; no morph/expression preservation in
the phone GLBs; no GitHub push by this job.
