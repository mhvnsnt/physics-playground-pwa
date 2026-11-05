# Area D — Phone Rendering / Performance: glTF, Compression & the Blender-First Export Pipeline

Research child D, Physique Lab (private Blender / Three.js PWA, phone-first).
Date: 2026-11-04. No repo push, no commercial file copied, no tool bought, no URL guessed.
Every URL below is a page actually returned by a search or a page fetch in this task.
Where a claim could not be tied to a fetched page, it is labelled as such.

## 0. The one-sentence rule

Geometry compression shrinks the download. Texture compression shrinks GPU memory.
They are different jobs, solved by different tools, and neither one fixes a model that
is simply too heavy (too many triangles, too many draw calls, too many materials).
If the phone file looks worse than Blender, the export — not the compressor — is
the first suspect. Compare the phone file side by side against the Blender render,
mesh by mesh and texture by texture, before anything lands.

## 1. What glTF actually is

glTF 2.0 is Khronos Group's open transmission format for 3D scenes: meshes,
materials (metal/rough PBR), textures, skins/armatures, and keyframe / shape-key /
skinning animation in one `.glb` (binary, single file — use this for the web) or
`.gltf` + `.bin` + texture files. The Blender 4.4 manual page fetched for this
research lists exactly that supported set: meshes, Principled BSDF and unlit
materials, textures, cameras, punctual lights, extensions, extras, and animation
(keyframe, shape key, skinning).

- https://docs.blender.org/manual/en/4.4/addons/import_export/scene_gltf2.html
  (Blender 4.4 manual, glTF 2.0 — fetched 2026-11-04; the search index also
  returned the same page in other languages, e.g.
  https://docs.blender.org/manual/fi/4.4/addons/import_export/scene_gltf2.html)

## 2. Compression comparison: meshopt vs Draco vs quantization vs KTX2

### 2.1 The table

| Method | Extension | What it compresses | What it does NOT touch |
|---|---|---|---|
| Quantization only | `KHR_mesh_quantization` | Vertex attributes, stored in fewer bits (positions, normals, UVs) | Textures, animation structure |
| meshopt | `EXT_meshopt_compression` | BufferViews: vertex attributes, indices, **morph-target deltas, and animation keyframes** | Textures (images are separate buffer data, untouched) |
| Draco | `KHR_draco_mesh_compression` | Triangle-mesh geometry only: positions, normals, UVs, colours, indices | **Morph targets, animation tracks, textures** — these pass through uncompressed |
| KTX2 / Basis Universal | `KHR_texture_basisu` | **Textures only** (image data) | Geometry, morphs, animation |
| gzip / brotli (server) | — (transport) | Whatever is left, after the codec above | Nothing by itself; it is a second pass, not a codec |

Sources for the rows above:

- A-Frame's glTF docs, which state it plainly: "glTF file size may be reduced
  using Draco or Meshopt compression. Neither of these affect textures, which
  should be compressed or resized by other methods. Furthermore, compression
  does not particularly affect framerate — if the model has too many triangles
  or draw calls, compression will not change that, and the model should be
  simplified using tools like Blender or gltfpack, instead."
  - https://aframe.io/docs/1.4.0/components/gltf-model.html
  - Same wording in the A-Frame repo copy:
    https://github.com/aframevr/aframe/blob/master/docs/components/gltf-model.md
- Draco compresses "geometry data only — textures are stored separately and
  are not affected by the Draco codec":
  https://www.automapki.com/tutorials/how-to-save-a-gltf-mesh-model-with-draco-compression.html
- meshopt "compresses geometry, morph targets, and animation" (glTF-Transform CLI
  docs summary) and, in the gltfpack docs, "`-cc`: produce compressed gltf/glb
  files (requires `EXT_meshopt_compression`)":
  - https://npm.io/package/@gltf-transform/cli
  - https://meshoptimizer.org/gltf/
  - https://github.com/zeux/meshoptimizer/blob/HEAD/gltf/README.md
- KTX2: "`KHR_texture_basisu` enables KTX2 GPU textures with Basis Universal
  supercompression for any material texture. GPU texture formats, unlike
  traditional image formats, remain compressed in GPU memory":
  https://gltf-transform.dev/modules/extensions/classes/KHRTextureBasisu

### 2.2 File size vs decode cost on a phone (why the choice matters)

Indicative numbers from an independent 2026 bake-off on one 28 MB test model
(not a Physique Lab model — do not quote these as our numbers):

|  | Quantization only | meshopt | Draco |
|---|---|---|---|
| Extension | `KHR_mesh_quantization` | `EXT_meshopt_compression` | `KHR_draco_mesh_compression` |
| Size (raw / gzipped) | 22.8 MB / 8.1 MB | 5.1 MB / 3.3 MB | 2.6 MB / 2.5 MB |
| Decoder | None (GPU reads it directly) | ~32 KB JS + inline WASM | ~192–286 KB WASM + ~58 KB wrapper (719 KB JS fallback) |
| Decode speed | Instant | ~1 GB/s with WASM SIMD, per spec | "Considerably slower than Meshopt" (glTF-Transform docs, as quoted there) |

Source: https://app.cinevva.com/guides/optimize-glb-for-web

Two consequences follow, and both are confirmed across several fetched pages:

1. **Draco wins on bytes, meshopt wins on time.** Draco output is already dense,
   so gzip/brotli adds almost nothing to it; meshopt output is designed to be
   compressed further by gzip/brotli, which closes much of the gap on the wire.
   On a phone CPU, meshopt's small decoder and fast decode matter more than
   Draco's last few hundred kilobytes — especially when several characters
   must load in one session.
2. **Neither codec makes a frame render faster.** Both decode to plain buffers
   before GPU upload. A 200k-triangle character decodes into a 200k-triangle
   character. If the phone stutters, the fix is simplify / LOD / fewer draw
   calls / smaller textures — not a stronger codec. (A-Frame docs, above;
   also https://github.com/garyhtou/claude-plugins/blob/HEAD/plugins/high-fidelity-web/skills/building-3d-for-web/references/glb-web-pipeline.md
   — "Draco … Disturbs vertex/index order → less GPU-cache-friendly" vs
   meshopt "Preserves vertex-cache locality".)

### 2.3 The Physique Lab default that falls out of this

- **Animated characters (the normal case here): meshopt, not Draco.**
  Draco leaves morph targets and animation untouched, so a morph-heavy,
  animated character gains little from Draco and still pays the big decoder.
  meshopt compresses geometry + morphs + keyframes, decodes fast, and pairs
  with server gzip/brotli.
- **Static, geometry-heavy props with no morphs/animation:** Draco is a
  legitimate alternative when smallest download is the goal and load time
  is not dominated by decode.
- **Never both on the same primitive.** Draco and meshopt are mutually
  exclusive per file/primitive; pick one.
- **Textures are a separate step, always.** See §3.

Three.js loader wiring that must match the choice (from the fetched pipeline
guides): Draco needs `GLTFLoader.setDRACOLoader` plus the hosted
`examples/jsm/libs/draco/` decoder files; meshopt needs
`GLTFLoader.setMeshoptDecoder` (supported in three.js r122+; the decoder is
a bundled module, nothing extra to host). KTX2 needs the KTX2 loader/transcoder.
A file compressed with a codec whose decoder is not wired in the viewer
simply fails to load — that is a wiring bug, not a bad model.

- https://www.zachsimms.com/typescript/three-js/models-animation/
- https://github.com/zeux/meshoptimizer/blob/HEAD/gltf/README.md

## 3. Textures: why they must never be dropped just to shrink a file

### 3.1 The arithmetic

An uncompressed texture in GPU memory costs width × height × 4 bytes (RGBA8),
plus mipmaps (roughly +33%):

| Texture | RGBA8 in GPU memory |
|---|---|
| 1024² | ~4 MB (~5.6 MB with mipmaps) |
| 2048² | ~16 MB (~21 MB with mipmaps) |
| 4096² | ~64 MB (~85–90 MB with mipmaps) |

Sources: the KTX2 guides fetched for this research state the 2048² → 16 MB and
4096² → 64 MB figures directly:
- https://github.com/pandutalenta/vibes-plug/blob/HEAD/skills/web-3d-graphics-expert/SKILL.md
- https://github.com/garyhtou/claude-plugins/blob/HEAD/plugins/high-fidelity-web/skills/building-3d-for-web/references/glb-web-pipeline.md
  ("A 4096² RGBA texture is ~64 MB in VRAM (~90 MB with mipmaps) decompressed
  from a ~200 KB PNG; KTX2 cuts that 4–8×.")

That is the whole argument against dropping textures to hit a size target:
a PNG's *file* size is small because PNG is compressed on disk; the GPU
expands it in full on upload. Deleting the texture saves kilobytes on the
wire and destroys the look, while the real GPU cost was never the PNG size.
The correct moves, in order, are:

1. **Keep the texture, resize it to what the phone screen actually shows.**
   1024² for most character maps, 2048² max for a hero surface; 4K only where
   a close-up genuinely needs it. (Multiple fetched guides agree on the
   1024/2048 caps; see §6.)
2. **Re-encode for the wire:** WebP (download size) via
   `gltf-transform webp` / `optimize --texture-compress webp`.
3. **Re-encode for the GPU (the phone-crashing case):** KTX2 / Basis Universal
   (`KHR_texture_basisu`), which *stays compressed in VRAM* — transcoded at
   load to the phone's native block format (ASTC / ETC2 on mobile, BC7 / BC1
   on desktop). Reported saving: 75–85% of VRAM vs RGBA8, i.e. 4–8×.
   - ETC1S = smaller, lower quality → base colour / emissive / flat maps.
   - UASTC = larger, near-lossless → normal maps, roughness/metallic/ORM maps.
   - Caveat, stated in the glTF-Transform KTX2 docs: KTX2 is *not guaranteed*
     smaller on disk than JPEG/PNG; the win is VRAM + upload speed, and normal
     maps in particular need UASTC or careful tuning.
   - https://gltf-transform.dev/modules/extensions/classes/KHRTextureBasisu
   - https://www.khronos.org/news/permalink/khronos-ktx-2.0-textures-enable-compact-visually-rich-gltf-3d-assets
     (Khronos: KTX 2.0 + Basis Universal "reduce GPU memory size and boost
     rendering speed on diverse devices")

### 3.2 "Blender-first exports look cleaner" — what that actually means

A Blender-first export looks cleaner because nothing has been thrown away
*before* the comparison: full-size source textures, all morphs, the full
armature, and the actions are exported first, and only then is a separate,
deliberate phone copy derived (resize / re-encode / compress) from that
faithful master. Shrinking by deleting textures, morphs, or bones at export
time is irreversible quality loss disguised as optimisation. The honest
pipeline is: **master GLB (faithful) → phone GLB (optimised copy) → side-by-side
check against the Blender render**. If the phone copy does not match, the
optimisation step is wrong, not the model. This matches the standing
Blender-first proof rule already in the project's memory (check the phone
file against the Blender render mesh by mesh, texture by texture; nothing
lands until it matches).

## 4. LOD and texture budgets for mobile WebGL

There is no single official budget; the fetched guides converge on the same
neighbourhood, and the spread itself is the finding — pick one tier, write
it down, and measure against it on a real phone. Do not present any of these
as a Khronos/three.js official limit; they are practitioner targets.

| Metric | Phone target (converged range) | Desktop, for contrast |
|---|---|---|
| Frame budget | 30 fps = 33.3 ms/frame (60 fps = 16.7 ms is the stretch goal) | 60 fps = 16.7 ms |
| Draw calls | < 50–200 per frame (stricter guides: < 50–100) | < 150–300 |
| Triangles (hero scene) | < 100k per frame | < 500k |
| Texture memory | < 16–200 MB total (stricter guides: < 16–64 MB; looser: < 200 MB) | < 500 MB |
| Texture size | 2048² max, prefer 1024² | 4096² max |
| Device pixel ratio | Cap at 1–1.25 on mobile (2 max); uncapped DPR-3 renders 9× the fragments of DPR-1 | Cap at 1.75–2 |
| Shadow-casting lights | 0–1 on mobile, shadow map ≤ 1024–2048 | 2–4 lights |
| Shader complexity | < ~50 instructions per shader (guide figure) | — |

Sources:
- https://github.com/kes-al/skills/blob/HEAD/webgl-performance-optimizer/SKILL.md
  (mobile: < 200 draw calls, < 100k triangles, < 200 MB textures, 30 fps)
- https://github.com/cozycrochetrasika-oss/cozy_crochet/blob/HEAD/.agents/skills/webgl-performance/SKILL.md
  (DPR caps, hero ≤ 1024², shadow limits, < 150 desktop / < 50 strong-mobile
  draw calls, texture-memory formula width × height × 4)
- https://github.com/aponchikaj/stiff/blob/HEAD/.claude/skills/threejs-webgl/SKILL.md
  (mobile: < 100 draw calls, < 100k triangles, 2048² max prefer 1024²,
  KTX2 2048² ≈ 4 MB vs PNG ≈ 16 MB on-GPU)
- https://github.com/mickeyalton33/web-3d-master/blob/HEAD/skills/web-3d-master/performance-guide.md
  (strictest tier: mobile < 20 draw calls, < 100k triangles, < 16 MB textures,
  < 2 MB initial load — treat as an aggressive goal, not a law)

**LOD guidance for Physique Lab:** use `THREE.LOD` (or distance-based mesh
swap) only where the camera actually moves away from the character; for a
single-character phone viewer the far LOD is rarely the bottleneck — the
bottleneck is one uncompressed 4K texture set + one un-simplified high-poly
mesh + uncapped DPR. Fix those three first. LOD levels in the fetched guides
follow the usual pattern: full detail at distance 0, medium at ~10, low at
~25–30 (units depend on the scene scale — set them from the actual camera
distances in the viewer, not from a guide).

**Recommended written budget for this project (to be confirmed by a real-phone
measurement, not asserted as measured):** one character on screen: < 100 draw
calls, < 150k triangles, ≤ 2048² hero textures (prefer 1024²), KTX2 or WebP
on the phone copy, DPR capped at 2 (1.5 on low-end), one shadow light max,
meshopt geometry. Anything breaking the budget is a blocker for landing,
not a note.

## 5. Blender glTF exporter settings that preserve the original look

### 5.1 The settings (UI names as in the Blender 4.4/5.x manuals and the fetched guides)

File → Export → glTF 2.0 (.glb/.gltf), Format: **glTF Binary (.glb)**,
and tick **Remember Export Settings** so the `.blend` stores them.

| Panel → option | Setting for a faithful character export | Why / source |
|---|---|---|
| Transform → +Y Up | ON (default) | Z-up → Y-up conversion for web/engines |
| Include → Limit to | Selected / Visible Objects (or the `_EXPORT` collection) | Keeps cameras, lights, helpers out |
| Data → Mesh → Apply Modifiers | ON for the export copy (OFF by default) — see §5.2 for the Mask exception | Exports the evaluated mesh (mirror, bevel, subdivision as seen in viewport), not the cage |
| Data → Mesh → UVs, Normals | ON | Required for correct shading/texturing |
| Data → Mesh → Tangents | OFF unless baked normal maps show seams | three.js otherwise derives tangents in the shader; exporting them bloats the file |
| Data → Mesh → Vertex Colours | Material (default) | Exports colours only when the material uses them |
| Data → Material → Materials | **EXPORT** (not Placeholder, not Viewport) | Placeholder keeps slots without textures; Viewport exports only the viewport display colour |
| Data → Material → Images | **AUTO** (keeps PNG as PNG, JPEG as JPEG); JPEG/WebP only as a deliberate phone-copy step, with WebP Fallback ON if WebP is chosen | AUTO preserves the source; lossy re-encode belongs in the phone copy, not the master |
| Data → Material → Image Quality | 75–90 for JPEG/WebP (phone copy only) | Below 75, skin/texture banding shows |
| Data → Shape Keys | ON if the model has them | Shape keys become morph targets |
| Data → Shape Keys → Normals / Tangents | ON if morphs change shading; test both ways | Wrong normals on a morph read as "the morph looks broken" |
| Data → Shape Keys → Use Sparse Accessor if better | ON | Smaller file when it helps, no visual change |
| Data → Armature → Use Rest Position Armature | ON | Bind pose = rest pose, not whatever pose the timeline is on |
| Data → Armature → Export Deformation Bones Only | ON for game-style rigs | Control bones are dropped; their motion is baked into deform bones |
| Data → Skinning → Bone Influences | 4 | Many viewers handle only 4 per vertex |
| Animation → Always Sample Animations | ON | Bakes constraints, drivers, custom interpolation into plain keyframes |
| Animation → Shape Key Animations | ON for facial/morph animation | Otherwise facial motion is lost even though the morphs exported |
| Animation → Skinning | ON | Required for any armature-bound mesh |
| Data → Compression | OFF at Blender export time | Apply Draco/meshopt afterwards with glTF-Transform/gltfpack for control (see §2.3) |

Python equivalents (same values, for batch export), as shown in the fetched
export guides:

```python
bpy.ops.export_scene.gltf(
    filepath='/tmp/output.glb',
    export_format='GLB',
    export_apply=True,            # Apply Modifiers
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_yup=True,
    export_animations=True,
    export_morph=True,            # shape keys
    export_skins=True,            # armatures + weights
    export_normals=True,
    export_tangents=False,
)
```

Sources:
- https://docs.blender.org/manual/en/4.4/addons/import_export/scene_gltf2.html
  (supported features; Principled BSDF channels; shape-key / armature options
  incl. "Export shape keys (morph targets)", "Use Rest Position Armature",
  "Export Deformation bones only")
- https://www.zachsimms.com/3d/export/web-threejs/
  (full web-export settings table, quoted above: Materials EXPORT, Images
  Automatic, Tangents only with seam-showing normal maps, Bone Influences 4,
  Always Sample Animations, "Remember Export Settings")
- https://github.com/cheshirejcat/blender/blob/HEAD/skills/create-3d-model/references/modules/blender-export/SKILL.md
  (the Python recipe above, verbatim in structure)
- https://github.com/buckster123/hermes-vr-devkit/blob/HEAD/skills/blender-godot-pipeline/SKILL.md
  (GLB, visible objects, Apply Modifiers ON, Materials Export ON, Y-up)

### 5.2 What does NOT survive export (bake or apply first)

From the Blender manual and the fetched guides: procedural materials (noise,
wave, colour ramps — anything not an Image Texture into Principled BSDF) are
dropped or simplified — **bake them to images first**. Curves, text, metaballs
survive only if converted to mesh. Particle systems, cached vertex animation
(fluid/cloth sims), and most modifiers that are not applied are dropped.
Only Principled BSDF node arrangements export cleanly; other node setups are
ignored. Normal maps must be tangent-space, +Y up, Non-Color colour space.
Metallic goes in the blue channel and roughness in the green channel of the
same ORM image; the exporter can adapt other hookups but at export-time cost.

- https://docs.blender.org/manual/en/4.4/addons/import_export/scene_gltf2.html
- https://www.zachsimms.com/3d/export/web-threejs/ ("What survives export" table)

### 5.3 The Mask-modifier caveat — read this carefully

**Task-brief rule (carried into this doc as a brief rule, not as a manual
quote):** the glTF exporter does not apply Mask modifiers, so masked-out
vertices still export. The fix is to delete exactly the masked verts in the
**export copy only** — never in the original `.blend`.

**Honesty note from this research:** the Blender 4.4 manual page fetched for
this task was searched for "Mask" and every hit is the *material* alpha mode
(`OPAQUE` / `MASK` / `BLEND` — cutout transparency), not the Mask *modifier*.
The manual page therefore does **not** prove the modifier caveat one way or
the other, and this doc does not claim it does. What corroborates the
workflow inside this project is workspace evidence (not a web source):

- `~/workspace/pond-boots-work/delete_masked_export.py` and
  `~/workspace/pond-boots-work/apply_masks_export.py` — scripts that apply
  masks by deleting masked verts in an export copy.
- The project's Pond boots method (memory, 2026-11-04): masked body-foot verts
  must be deleted or skin feet show over frog feet; Pond's masks were all
  weight 1.0, so deletion equalled the mask exactly.

**Rules that follow, whatever the exporter version:**

1. Work on a copy. The original `.blend` keeps its Mask modifiers untouched.
2. Delete exactly the masked verts (weight-1.0 mask ⇒ delete those verts;
   partial-weight masks need a threshold decision recorded per model — do not
   silently treat 0.5 as 1.0).
3. Re-check skinning after deletion: deleted verts must not leave dangling
   vertex groups or a foot/skin region showing through the replacement part
   (the Pond failure mode).
4. Verify in the phone GLB, not just in Blender: export, load, look.
5. Before relying on this for a new Blender version, re-verify against that
   version's exporter behaviour with a one-mesh test (mask → export → count
   verts). That test is still owed; it is not claimed done here.

## 6. The recommended pipeline, end to end

```
Original .blend (untouched, full textures, full rig, all actions, Mask modifiers intact)
  → EXPORT COPY .blend (Mask-modifier verts deleted per §5.3, nothing else changed)
    → MASTER .glb via §5.1 settings (Materials EXPORT, Images AUTO, morphs + skins ON,
       tangents OFF unless needed, compression OFF)
      → CHECK: side-by-side vs Blender render, mesh by mesh, texture by texture
        → PHONE .glb (separate file, master kept):
            gltf-transform optimize master.glb phone.glb \
              --compress meshopt --texture-compress webp --texture-size 2048
            # or, for the GPU-memory-critical case:
            gltf-transform optimize master.glb phone.glb \
              --compress meshopt --texture-compress ktx2
            # rigged/articulated models: add --join false --flatten false
            # (join/flatten can break named nodes a viewer script relies on)
          → CHECK again on a real phone: loads, looks right, holds frame rate
            → gltf-transform inspect phone.glb + validate, record sizes + hashes
```

One-shot optimiser notes from the fetched guides:

- `gltf-transform optimize` runs dedup, instance, palette, flatten, join,
  weld, simplify, resample, prune, sparse, texture compression, and meshopt
  (default level high) in one pass. Defaults are a starting point, not a
  verdict — `--simplify false` if the silhouette matters more than bytes.
- `gltfpack -i in.glb -o out.glb -cc -tc` is the meshoptimizer-native
  equivalent: `-cc` = meshopt compression, `-tc` = KTX2 textures,
  `-kn` = keep named nodes. Use `-si 0.5 -tc 2048` style flags for LOD copies.
- Never run Draco and meshopt on the same file.

Sources:
- https://app.cinevva.com/guides/optimize-glb-for-web
- https://www.zachsimms.com/3d/export/web-threejs/
- https://github.com/needle-tools/gltf-transform/blob/HEAD/packages/docs/src/lib/pages/cli.md
  (glTF-Transform CLI docs: `optimize`, `draco` = geometry, `meshopt` =
  geometry and animation)
- https://meshoptimizer.org/gltf/

## 7. Sources (all fetched in this task — no guessed URLs)

1. Blender 4.4 manual, glTF 2.0 — https://docs.blender.org/manual/en/4.4/addons/import_export/scene_gltf2.html
2. A-Frame glTF docs — https://aframe.io/docs/1.4.0/components/gltf-model.html
3. A-Frame repo copy — https://github.com/aframevr/aframe/blob/master/docs/components/gltf-model.md
4. GLB optimisation guide (Draco / meshopt / KTX2 bake-off) — https://app.cinevva.com/guides/optimize-glb-for-web
5. GLB web pipeline (Draco vs meshopt vs KTX2) — https://github.com/garyhtou/claude-plugins/blob/HEAD/plugins/high-fidelity-web/skills/building-3d-for-web/references/glb-web-pipeline.md
6. Blender → three.js export guide — https://www.zachsimms.com/3d/export/web-threejs/
7. Three.js models/animation pipeline — https://www.zachsimms.com/typescript/three-js/models-animation/
8. Blender export recipes — https://github.com/cheshirejcat/blender/blob/HEAD/skills/create-3d-model/references/modules/blender-export/SKILL.md
9. Blender → Godot pipeline (texture budgets, gltfpack LOD flags) — https://github.com/buckster123/hermes-vr-devkit/blob/HEAD/skills/blender-godot-pipeline/SKILL.md
10. meshoptimizer / gltfpack — https://meshoptimizer.org/gltf/ and https://github.com/zeux/meshoptimizer/blob/HEAD/gltf/README.md
11. glTF-Transform CLI docs — https://github.com/needle-tools/gltf-transform/blob/HEAD/packages/docs/src/lib/pages/cli.md and https://npm.io/package/@gltf-transform/cli
12. KTX2 / `KHR_texture_basisu` — https://gltf-transform.dev/modules/extensions/classes/KHRTextureBasisu
13. Khronos KTX 2.0 announcement — https://www.khronos.org/news/permalink/khronos-ktx-2.0-textures-enable-compact-visually-rich-gltf-3d-assets
14. Draco, geometry-only — https://www.automapki.com/tutorials/how-to-save-a-gltf-mesh-model-with-draco-compression.html
15. WebGL performance guides — https://github.com/kes-al/skills/blob/HEAD/webgl-performance-optimizer/SKILL.md ; https://github.com/cozycrochetrasika-oss/cozy_crochet/blob/HEAD/.agents/skills/webgl-performance/SKILL.md ; https://github.com/aponchikaj/stiff/blob/HEAD/.claude/skills/threejs-webgl/SKILL.md ; https://github.com/mickeyalton33/web-3d-master/blob/HEAD/skills/web-3d-master/performance-guide.md
16. KTX2 GPU-memory explainer — https://github.com/pandutalenta/vibes-plug/blob/HEAD/skills/web-3d-graphics-expert/SKILL.md

## 8. Open questions / work still owed (not claimed done)

- One-mesh Mask-modifier export test on the project's actual Blender version
  (see §5.3.5). Until it runs, the Mask rule rests on the brief + Pond scripts.
- A real-phone measurement of the §4 budget against one actual Physique Lab
  character (draw calls, triangles, texture MB, frame time). The budgets in
  §4 are guide targets, not measurements.
- A before/after size + decode comparison on one real character GLB
  (master vs meshopt vs Draco vs KTX2 phone copy). The bake-off numbers in
  §2.2 are another project's test model.
- Loader-decoder wiring check in the live viewer: meshopt decoder set,
  KTX2 transcoder present, Draco decoder hosted only if a Draco file ships.
