# Performance budgets — island game (phone-first)

Measured against `~/workspace/gameplay-build/stage/characters.json`
(2026-11-04: 52 characters). Budgets are targets from the glTF/KTX2/meshopt
research (see RESEARCH.md §1d); the checker (`budget_check.mjs`) enforces
them and reports honestly. **Status today: failing. Slimming is OWED.**

## Per-asset budgets

| Asset | Target | Hard ceiling | Rationale |
|---|---|---|---|
| Hero character GLB, shipped (after meshopt + KTX2) | ≤ 8 MB | ≤ 15 MB | A few MB per model holds up on mid-range phones; raw 40 MB → 4–8 MB with Draco + KTX2 |
| Prop / non-hero GLB, shipped | ≤ 3 MB | ≤ 5 MB | Props are small; anything bigger is a hero in disguise |
| Images (textures) per hero model | ≤ 16 | ≤ 24 | Each image is a texture slot + a draw-call contributor |
| Meshes per hero model | ≤ 20 | ≤ 30 | Draw calls = meshes × materials; low hundreds per scene |
| Texture resolution | ≤ 2048² (hero), ≤ 1024² (others) | 4096² (hero close-up only) | A 2048² PNG is ~16 MB in VRAM; KTX2 keeps it ~4 MB |
| Triangles per hero asset | tens of thousands | ~100k | Phones render the whole scene every frame |
| Scene total, slice 1 (village + 3 characters) | ≤ 30 MB | ≤ 50 MB | First-view payload; everything else streams in |
| Draw calls per scene | < 100 | < 200 | First bottleneck on mobile; merge/instance/batch above this |
| Frame time | 16.7 ms (60 fps) | — | Scene budget ~10 ms; the rest is DOM/GC |
| Device pixel ratio | cap at 2 | — | DPR-3 renders 9× the fragments of DPR-1 for no visible gain at arm's length |
| Lights (real-time) | 1–2 | 3 | Point-light shadows cost 6 renders each; bake instead on mobile |

## Compression rules (from optimization-wiring, kept)

- Animated characters: **meshopt** (gltfpack) — geometry + animation, fast decode.
- Static props: **Draco** — geometry only. Never Draco + meshopt on one primitive.
- Textures: **KTX2** (ETC1S colour, UASTC normals). Never drop textures to
  shrink — resize to 1024² / 2048² max, then re-encode.
- Textures are never checked by `budget_check.mjs` (the inventory has no
  per-texture sizes) — resolution is reported as **unchecked**, never passed.

## Measured status (2026-11-04, from characters.json)

| Check | Result |
|---|---|
| Total, 52 characters | 745.9 MB |
| Over 8 MB target | 24 of 52 |
| Over 15 MB hard ceiling | 16 of 52 |
| Fail at least one check (bytes/images/meshes) | 30 of 52 (22 pass) |
| Slice-1 scene: Adri 81.4 + Kiriko 25.8 + Qhala 3.4 MB | 110.6 MB vs 30 MB target — **fails by 80.6 MB** |
| Worst single files | Adri 85,331,312 B (81.4 MB, 20 images); Melanie Hazelton 80,391,596 B (76.7 MB, 64 images); Kasumi 45,008,308 B (42.9 MB, 110 images, 68 meshes) |
| Best (passes today) | Qhala 3,531,852 B (3.4 MB, 8 meshes, 10 images) — the model to copy the pipeline from |

## What slimming means per file (owed, not done)

1. Export from the original blend with compression off, then `gltfpack -cc`
   (meshopt) for characters / Draco for static props — via
   `~/workspace/optimization-wiring/scripts/glb_optimize.py`.
2. Textures to KTX2 (ETC1S/UASTC), ≤ 2048² hero, ≤ 1024² others.
3. Re-run `budget_check.mjs` after each batch; a file only counts as slimmed
   when the checker passes it. Oversize files that must land go in split
   pieces under git's per-file limit, verified by reassembly hash
   (`split_piece.py` / `push_chunk.sh`).
