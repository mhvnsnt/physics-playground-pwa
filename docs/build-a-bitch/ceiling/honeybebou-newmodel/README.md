# Honeybebou NEW MODEL — Lane 1: G8F likeness build (aesthetics + stack-compat)

Owner order 2026-11-17 ~19:19–19:20 EST, final split 2026-11-17 ~19:25 EST:
the mechanics are PROVEN ON ADRI (example videos shot on Adri, the original);
the NEW G8F Honeybebou model carries the FULL STACK too — all
physics/mechanics AND the aesthetics (green tongue, paint, hair, collar,
braces). This lane builds the new model. Adri's tongue stays pink; the new
model's tongue is green like the source.

Source: Facebook reel 2375345066557785 by Honeybebou (release
`honeybebou-face-20261117`, reel.mp4 sha256 `e53b3008…`). Study +
performance drive on main under `docs/build-a-bitch/ceiling/honeybebou/`
(PR #254). This lane's spec is the LIKENESS-PLAN.md there (Track 2: G8F).

## ⚠️ BLOCKED — the DAZ base (read first)

The likeness morphs (step 3) are **NOT** in this PR. The DAZ Genesis 8
Female base is gated on a login-gated step no headless lane can do:

- **Exact state (re-checked 2026-11-17 ~19:35 EST):** zero `.duf`/`.dsf`
  files anywhere in `~/workspace` (fresh `find`, maxdepth 5); no `~/.daz`;
  no DAZ content library; no Blender ≥ 4.2.0 on disk (only 4.0.2 —
  `import_daz` 5.2.0 needs ≥ 4.2.0). W0 VERIFICATION.md (2026-11-16)
  established the same blocker; it still holds.
- **Exact unblock (browser lane):** free DAZ account → DAZ Studio (free)
  + DAZ Install Manager → claim **Genesis 8 Starter Essentials** → the
  figure lands in the content library
  (`My DAZ 3D Library/People/Genesis 8 Female/Genesis 8 Female.duf`) →
  run `docs/build-a-bitch/diffeomorphic/import_g8f_headless.py --duf <file>`.
- **Why Kiriko.glb is NOT the base:** she is a real person's likeness on
  G8F ("Kiriko (original, SultryRenders)", source `Kiriko Blacked.blend`,
  local only — file not on disk). Her baked vertex positions are not a
  verified neutral G8F default. Sculpting Honeybebou morphs on her mesh
  would bake Kiriko's face in — substituting another model's face. The
  W0 importer (`staging-rig-pull/daz-importer/`, pinned import_daz 5.2.0)
  exists and is ready; only the figure is missing. Never pull the base
  from an unofficial mirror.

What this PR **does** contain: everything that does NOT need the base —
built to G8F-standard UVs, bone names, and scale (measured off Kiriko.glb,
origin/main sha256 `69cbf08e…`), so it seats onto the real G8F base
unchanged when it lands. The stand-in renders use Kiriko's mesh for
UV/scale ONLY and are labeled STAND-IN, never the likeness.

## What was built (step 2)

| Asset | File | Verified how |
|---|---|---|
| Face-paint layer (toggleable RGBA overlay, Megami glam-hub pattern) | `honeybebou_paint_rgba.png` (1024², 651,106 painted texels) + `PAINT-SPEC.json` | Own-eyes composite check vs key frames; anchors verified on `uv-scatter` (nose/eyes/lips/chin all on-feature); texel counts per element |
| Measured palette (22 colors) | `MEASURED-COLORS.json` + `paint-swatches.png` | Landmark-guided patch medians on key frames f0–f215; contaminated samples named + dropped (see file) |
| Curly brown bob + 3 flower clips | `honeybebou_hair.glb` (release) | Stand-in render, front + side vs key_f01 |
| Pleated ruff collar (white / pink lining) | `honeybebou_collar.glb` (release) | Stand-in render vs key_f01 |
| Braces (upper + lower brackets + wire) | `honeybebou_braces.glb` (release) | Mouth close-up stand-in render |
| Green tongue texture (new model only) | `honeybebou_tongue_texture.png` (release) + `TONGUE-TEXTURE-SPEC.json` | Measured green `#0D5506` / bright `#83C064`, rim amber `#B9721B`; Lane 3 confirms UV mapping on their tongue mesh |
| UV anchors + measurements | `UV-ANCHORS.json`, `NECK-JAW.json` | Blender 4.0.2 headless off the de-meshopted Kiriko GLB — **v2 corrected 2026-11-17 ~22:30 EST**: v1 read EDIT bones (rest pose) and was ~5–8 cm too high in z; v2 uses POSE bones + evaluated mesh (eyes z~1.61, mouth z~1.544). All v4+ assets + camera targets use v2. |

Release assets (GLBs, textures, stand-in renders): release
`honeybebou-newmodel-20261117` — v6 hair (25,308 verts, crown covered),
v4 collar + braces (true positions), v6 front/3-4/side renders, v4 mouth
close-up (jaw open, braces on the teeth) + braces standalone. Stand-in
renders are LABELED stand-in (Kiriko mesh for UV/scale only), never the
likeness. Residuals, named honestly: ear islands unpainted; purple-outer
+ lip-corner-extension colors APPROX; pink tongue rim APPROX; curls are
procedural spheres (helical tube curls would read more real); collar
pleats are flat triangles; a small sparse patch remains at the front-top
of the hair; lips are puffy (stand-in geometry).

## Verification notes (honest)

- Paint composite checked own-eyes twice; v2 fixes: lips diamond →
  overlapping ellipses + mouth line; shadow two blobs → one blended band;
  brow lines lengthened; swirl shortened. Residuals: ear islands not
  painted (hair covers them in the reel); purple-outer shadow and
  lip-corner-extension colors flagged APPROX in `MEASURED-COLORS.json`.
- Stand-in renders are Cycles CPU (Workbench is unusable here:
  `libEGL.so.1` does not exist on the VM and apt is broken). v1 was
  overexposed (Sun 3.0 + 800 W areas) with crystal-faceted curls
  (icosphere subdiv 1 = 12 verts); v2 fixes lights (Sun 1.2, areas 60/40),
  subdiv 2 curls + smooth shading, and a narrower collar (r 0.190 → 0.145).
- Bugs found and fixed while building (recorded in CHECKPOINT.md so no
  lane repeats them): glTF accessors are interleaved — honor
  `bufferView.byteStride`; normalized-int accessors dequantize by fixed
  divisor (ushort /65535), not accessor min/max; glTF V=0 is the TOP of
  the stored texture (PIL row = V·1024) — the first mask pass used (1−V)
  and came out upside down, caught by the chin probe.
- The de-meshopt pass (`demesh.py`, lossless) was needed because Blender
  4.0.2 cannot import `EXT_meshopt_compression`. The Kiriko GLB has two
  buffers: compressed bytes live in buffer 0, bufferViews point at virtual
  buffer 1 — the first decode attempt sliced the wrong offsets.

## Files in this PR

```
docs/build-a-bitch/ceiling/honeybebou-newmodel/
  README.md  CHECKPOINT.md  STACK-COMPAT.md
  MEASURED-COLORS.json  PAINT-SPEC.json  UV-ANCHORS.json  NECK-JAW.json
  TONGUE-TEXTURE-SPEC.json
  honeybebou_paint_rgba.png  honeybebou_paint_on_face.png
  honeybebou_tongue_texture.png  honeybebou_tongue_swatches.png
  paint-swatches.png
  scripts/ measure_paint_colors.py  measure_pass2.py  paint_face.py
           tongue_texture.py  build_assets.py  uv_anchors.py
           neck_jaw.py  demesh.py  render_standin.py
```

## Next (not this lane)

1. Browser lane: DAZ base unblock (recipe above).
2. G8F face morphs (likeness sculpt from reel frames) + seat per the
   Megami graft pattern + ARKit-52 → G8F mapping (needs the DAZ morph
   library from the unblocked base).
3. Wire paint + hair + collar + braces onto the real G8F model; side-by-side
   source-vs-model proof video (the mechanics proof videos stay on Adri).
