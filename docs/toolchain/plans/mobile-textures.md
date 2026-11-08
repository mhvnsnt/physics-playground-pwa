# Build 2 — Mobile textures: KTX2 loader + slim the 11 GLBs over 25 MiB

Staged plan only. No GLB was rewritten in this job (gltfpack/toktx are not
on PATH — see TOOLCHAIN.md). Live files untouched.

## What already exists (do not duplicate)

- `KTX2Loader.js` and `KTXLoader.js` are ALREADY vendored in
  `integrated-rebuild/vendor/loaders/` — but NOTHING imports them: zero
  references in `integrated.js`, `modules/*.js`, or `world.html`. So this
  build wires the existing loader in; it does not add a new loader file.
- `sw.js` (live, cache v56) never precaches model files — a character can
  be 20+ MB. Slimming must therefore happen at the file level, not by
  changing the precache list to include GLBs.

## The 11 files (measured in `repo-push-work/examples/`, 2026-11-04)

| File | Bytes |
|---|---|
| adri/Adri.glb | 85,331,312 |
| melanie/Melanie.glb | 80,391,596 |
| rahkasa/Rahkasa.glb | 51,012,464 |
| kasumi/Kasumi.glb | 45,008,308 |
| conduit/Conduit.glb | 44,804,972 |
| kiriko/Kiriko_full.glb | 39,333,284 |
| daldri/Daldri.glb | 31,740,268 |
| qhala/Qhala_complete.glb | 30,880,812 |
| astra/Astra.glb | 29,632,116 |
| kiriko/Kiriko.glb | 27,063,092 |
| props/milking_machine_v1.03.glb | 26,242,976 |

Total ≈ 491 MB. Staged phone copies (`integrated-rebuild/models/`, e.g.
`Adri_phone.glb` 81.4 MB, `Kiriko_phone.glb` 43.5 MB) are the slimming
targets in practice — the originals above are never overwritten; slimming
writes a NEW phone file and the side-by-side Blender proof rule applies
(phone file must match the Blender look before it lands).

## Steps, in order

1. Install gltfpack/meshoptimizer + KTX-Software toktx (free) — OWED.
2. Wire the vendored `KTX2Loader` into the staged GLB loader path
   (`select-world.js` `GLTFLoader` + `setKTX2Loader`), with a fallback to
   plain textures if a KTX2 texture fails to decode — never a blank model.
3. Per file, largest first: convert textures to KTX2/Basis, run meshopt,
   re-export a phone copy, verify size < 25 MiB OR record why it cannot
   get there without visible quality loss (never a silent quality drop).
4. Draco stays OFF for PWA exports (no decoder vendored) per
   `tools/blender5/TOOLCHAIN.md`.
5. Side-by-side proof per file (bright front + 3/4 stills vs the Blender
   render) before any slimmed file replaces a served file.

## Not in this build

- No change to live `sw.js` cache version (that comes with the land that
  actually ships a slimmed file, as v56 did for the v6 world file).
- No original blend or served GLB is overwritten by slimming.
