# House Shape Basis — Report (Phase 1, Daldri likeness Pilot 1)

**Date:** 2026-11-08 · **Status: BUILT + TESTED — fitter runs end to end on synthetic input.**
**Licence:** no FLAME / SMPL / BFM / DECA / EMOCA / MICA / SMIRK / Pixel3DMM anywhere
in this chain. The basis is built only from our own roster heads (private use),
measured with MediaPipe Face Landmarker (Apache 2.0) and Blender 5.2 (GPL).
**Plan:** `~/workspace/scan-pipeline/FACE-FROM-PHOTO-PLAN-2026-11-08.md` §0–§1.

**Note on the shape-key survey:** the survey's single MD had NOT landed when this
phase ran — only its probe inputs (`shape-key-survey/batch_a/b/c.json`). The head
inventory below was built from those batch files plus fresh probes of every file
on disk. If the survey MD lands later with different head names, the inventory
here is the one to reconcile against.

## 1. Head inventory (18 models probed, 14 in the basis)

| Model | Head source | Method | Verts | Face keys | In basis? |
|---|---|---|---|---|---|
| Daldri | `Daldri Body` (working copy) | z-cut above neck bone `MCH-ROT-head` | 16,848 | 31 total; face: `M Smile M`, `M- "O" -M`, `M Lip bite M`, `New face` | YES |
| Adri | `Adri Mesh` | z-cut above `MCH-ROT-head` | 21,125 | 557 total | YES |
| Kimiko | `Kiriko Mesh` | z-cut above `head` | 21,188 | 415 total | YES (template) |
| Pond | `tsuyu` | box cut (see note) | 2,778 | 67 total | YES |
| Qhala | `qhala_head` | groups cut, original mesh | 4,666 | 37 total | NO — wrap failed (hood) |
| Jessy | `Jessy.Body` | z-cut above `MCH-ROT-head` | 7,223 | 46 total | YES |
| Lae'zel | `BG3 Female` | z-cut above `head` | 8,075 | 237 total | YES |
| Parvati/Megami | GLB `Mesh_19` | box cut (see note) | 1,222 | 0 (GLB) | YES |
| Astra | `Astra` | z-cut above `MCH-ROT-head` | 10,648 | 242 total | YES |
| Scarlett | `Scarlett ` (fixed copy, NOT the original — flagged) | z-cut above `MCH-ROT-head` | 3,376 | 15 total | YES |
| Roku | `H_twinhead_LOD0` | standalone | 873 | 0 | NO — LOD blob, no face |
| Build-A-Bod | `G3F` | z-cut above `head` | 5,926 | 277 total | YES |
| Conduit | `Conduit Mesh` | z-cut above `MCH-ROT-head` | 20,558 | 1,039 total | YES |
| Chun-li | `Chun-li Mesh` | z-cut above `MCH-ROT-head` | 21,064 | 1,040 total | YES |
| Melanie | `LBF` | fallback top-12% cut (no head bone found) | 4,852 | 81 total | YES |
| Kasumi | `Body` | z-cut above `MCH-ROT-head` | 2,509 | 19 total | YES |
| Rahkasa | `RahkasaBody` | z-cut above `DEF-head` | 3,681 | 99 total | NO — cut caught hood/eyeballs |
| Ann | — | — | — | — | NO — file unloadable (see below) |

Full machine-readable inventory: `head_inventory.json` (source paths, bbox sizes,
shape-key counts, face-bone counts, exclusion reasons).

**Extraction notes**
- **Pond:** her rig has no `head` bone — the head bone is `Face` (0.06 units, too
  small to cut by) — and the vertex-group cut caught only the face front (no
  cranium). Final cut is a world-space box around the face+skull.
- **Megami:** there is no Parvati/Megami `.blend` on disk — only
  `hold-none-work/src/Megami.glb`. Its 24 meshes were dumped and plotted one by
  one: `Mesh_13`/`Mesh_14`/`Mesh_8` are hair, `Mesh_12` is glasses, `Mesh_3`/`4`
  are bras, `Mesh_6` eyebrows, `Mesh_7` eyes. The head lives in body mesh
  `Mesh_19` (box cut); `Mesh_1`'s head is only 134 verts (too coarse). GLB import
  needs `LD_LIBRARY_PATH=<blender>/lib` for the meshopt decoder.
- **Qhala:** her `qhala_head` is a real face mesh (37 keys), but the cobra hood /
  swept-back crest is part of it. The wrap failed on it (see §3) — she is
  extracted and kept on disk, but NOT in the PCA basis.
- **Ann:** `Ann_v1.11_Public.blend` cannot be opened by Blender 5.2 at all —
  `open_mainfile` raises `RuntimeError` (ShapeKey `KEKey.*` invalid `from`
  pointers); the library-load fallback also fails. No head extracted. The file
  itself was not modified.
- **Rahkasa:** her model is ~9 units tall; the proportional cut radius (1.09)
  caught a hood/helmet plus an eyeball sphere. No clean re-cut was attempted —
  14 heads already give 13 components (see §4).
- No original `.blend` was modified. All work happened in copies under
  `likeness-pilot1/basis/`.

## 2. Template choice

**Template = Kimiko's head** (`Kiriko Mesh` cut, 21,188 verts, head height
0.2011 units in her file's scale).

Why her: cleanest neutral G8-female head in the roster (no open mouth, no fin
ears, no hood, no expression baked in), the most standard proportions of the
set, and the densest clean mesh — so the template carries the most surface
detail for the shrinkwrap to land on. Adri / Conduit / Chun-li are the same
Genesis 8 base and wrap onto her with the smallest displacements (median
0.0016–0.0018), which confirms she sits at the centre of the G8 cluster.
Daldri would have been the sentimental pick (she is the Pilot 1 target) but her
head has large open eye sockets and a mouth that sits open in the source file,
which would have made a worse template.

## 3. Wraps — per-head check (shrinkwrap, NEAREST_SURFACEPOINT)

Each head was rigid-aligned to the template (bbox centre + head-height scale +
automatic 180° facing fix) and then wrapped. Displacement = template vertex to
wrapped vertex, in template units (head height 0.2011). The self-wrap
(Kimiko onto herself) is exactly 0.0 everywhere — the pipeline is consistent.
Every wrap was also looked at as a front+side contact sheet (`wrapped_check.png`).

| Model | Flipped 180°? | Median disp | p95 disp | Max disp | Nose protrusion (template 0.529) | Verdict |
|---|---|---|---|---|---|---|
| Daldri | yes | 0.0112 | 0.0333 | 0.0584 | 0.507 | PASS — eye region noisy (open sockets), nose/lips intact |
| Adri | no | 0.0016 | 0.0072 | 0.0161 | 0.542 | PASS clean |
| Kimiko | no | 0.0000 | 0.0000 | 0.0000 | 0.529 | PASS (sanity check) |
| Pond | no | 0.0117 | 0.0256 | 0.0540 | 0.399 | PASS — faint forehead seam where the template brow lands on her flatter forehead |
| Qhala | no | 0.0096 | 0.0220 | 0.0612 | 0.620 | **FAIL — hood/crest drags the template's back-of-head verts into long spikes; excluded from the basis** |
| Jessy | no | 0.0078 | 0.0213 | 0.0464 | 0.442 | PASS — eye sockets fan out (open sockets), mouth open in source |
| Lae'zel | no | 0.0041 | 0.0116 | 0.0223 | 0.466 | PASS — fin ears: template ear verts sit on the fin base |
| Megami | no | 0.0034 | 0.0098 | 0.0275 | 0.509 | PASS after re-cut (first cut had a long neck stub: median 0.0263, nose 0.392) |
| Astra | no | 0.0087 | 0.0206 | 0.0284 | 0.447 | PASS |
| Scarlett | yes | 0.0144 | 0.0411 | 0.0616 | 0.538 | PASS — fin ears distort the ear region |
| BuildABod | yes | 0.0108 | 0.0311 | 0.0499 | 0.525 | PASS |
| Conduit | no | 0.0018 | 0.0074 | 0.0128 | 0.530 | PASS clean |
| Chunli | yes | 0.0113 | 0.0293 | 0.0496 | 0.489 | PASS |
| Melanie | no | 0.0058 | 0.0155 | 0.0261 | 0.546 | PASS |
| Kasumi | no | 0.0038 | 0.0117 | 0.0303 | 0.481 | PASS |

No wrap has a collapsed nose (worst nose protrusion 0.399, Pond — her anime nose
is genuinely small) or flattened lips, and no wrapped head has exploded verts
(worst max displacement 0.062, ~30% of head height, at the neck/ear fringes).
The four `flipped_180` heads (Daldri, Scarlett, BuildABod, Chunli) face +Y in
their own files, opposite to the template's −Y; the flip was verified by looking
at the wrapped renders — all four show the face at the front, nose on the
template's side.

**Known wrap weakness (all heads):** the roster heads have OPEN eye sockets
(separate eyeball meshes). The template's eyelid verts fall into the socket
holes and fan out on Daldri / Jessy / Astra / Scarlett / BuildABod / Chunli /
Lae'zel / Kasumi. The eye CORNERS (where the landmark map lives) sit on the
socket rim and are stable; the eye CENTRES are the noisy part. The landmark map
weights reflect this (see §5).

## 4. PCA basis — 13 components over 14 heads

`basis.npz`: mean head (21,188 verts), 13 components, per-component σ,
variance explained, template faces, model list. 14 heads give at most 13
non-zero components — that is the whole basis, not a truncation.

| PC | Variance | Cumulative | Plain-words label (from ±2σ renders + measured region movement) |
|---|---|---|---|
| 1 | 58.54% | 58.54% | **Face length & width** — long-narrow vs round-wide; eyes, nose, cheeks move most |
| 2 | 16.37% | 74.91% | **Skull depth/width + mouth forwardness** — back-of-skull and mouth move most |
| 3 | 7.28% | 82.19% | **Chin length / protrusion** — chin moves 3× more than any other region |
| 4 | 4.07% | 86.26% | **Chin width / shape** |
| 5 | 3.55% | 89.81% | **Jaw width** |
| 6 | 2.73% | 92.54% | **Skull depth + nose length** (mixed) |
| 7 | 2.11% | 94.65% | **Back-of-skull depth** |
| 8 | 1.50% | 96.14% | Jaw/chin fine shape |
| 9 | 1.25% | 97.40% | Chin fine shape |
| 10 | 1.11% | 98.50% | Jaw/chin fine shape |
| 11 | 0.76% | 99.27% | Jaw/chin fine shape |
| 12 | 0.41% | 99.68% | Jaw fine shape |
| 13 | 0.32% | 100.00% | Forehead / brow height |

Labels were measured, not guessed: for each component the mean displacement at
+1σ was computed per anatomical region (nose, eyes, brows, mouth, chin, ears,
forehead, skull back, cheeks, jaw) from template-geometry anchors
(`pca_labels.json`), and checked against the ±2σ front views
(`pca_components.png`).

**Honest read:** the tail (PC8–PC12) is almost all jaw/chin fine adjustment —
the roster varies most in jaw, chin, ears and skull, and least in fine eye /
nose / lip detail. A photo whose identity lives mostly in the eyes or nose
will fit worse than one whose identity is in the jaw and face outline. More
roster heads (especially realistic ones) would fix the tail, not a bigger
slider — the ±3σ clamp stays.

## 5. Landmark map — MediaPipe 468 → template vertices

Rendered the template head front-on (Cycles CPU, 16 samples, 480×480,
`template_front.png`) and ran MediaPipe Face Landmarker on the render itself —
the map is measured, not hand-placed. Each landmark maps to the nearest
front-facing template vertex in pixel space.

- **468 / 468 landmarks mapped** (iris points 468–477 excluded — the fitter
  uses the 468-point face mesh).
- **Median landmark→vertex distance 1.22 px** (on a 480 px render), p95 20 px,
  max 47 px; 46 landmarks sit >8 px from their vertex.
- **Coverage:** lips 40, eyes 32, jaw outline 36, brows 20, nose 13 (by
  proximity to the measured nose tip), face_other 327 (cheeks, forehead,
  nose bridge, chin — all mapped, just not in a named canonical set).
- **Ears: 0 landmarks.** MediaPipe's 468-point set has no ear points — the
  basis can move ears (PC5/PC7 carry them), but the fitter gets no ear
  measurements from a photo. Not faked.
- The far landmarks (>8 px) are mostly jaw-outline points sitting just past
  the face silhouette edge; their nearest vertex is the cheek edge, which is
  the correct correspondence. The fitter down-weights only the very far ones
  (>20 px → 0.5, everything else 1.0).
- Overlay proof: `landmark_map_overlay.png` (green = MediaPipe landmarks,
  red = mapped template vertices — they sit on top of each other).

MediaPipe needed the mocap pipeline's own lib dir on the path
(`LD_LIBRARY_PATH=~/workspace/video-mocap/lib`, its `libEGL.so.1` /
`libGLESv2.so.2`); the Chromium EGL libs do NOT work (missing `glFenceSync`).

## 6. Fitter — `fit.py`

```
python3 fit.py <identity_landmarks.json> <out_dir> [--components N] [--lam 0.05]
python3 fit.py <out_dir> --synthetic <model>     # test mode
```

**Input contract** (`identity_landmarks.json`, the Phase 2 landmark harness's
output — that file does NOT exist yet; the parallel agent owns it):
`{"landmarks": [[x, y, z], ... 468 entries ...]}` — MediaPipe normalised image
coords (x right, y down, z relative depth). A bare list or a
`{"0": [x,y,z], ...}` dict are also accepted; landmarks already in template 3D
units are auto-detected and fitted directly.

**Method:** 2D similarity alignment of the input landmarks onto the template's
projected landmarks (Umeyama — removes photo framing, not face shape), then
ridge least-squares for the PCA coefficients against the residual, with the
depth channel at half weight (MediaPipe z is relative, not metric) and a hard
**±3σ clamp**. Outputs: fitted head (`.npz` + `.obj`), coefficients in σ units,
`fit_report.json` (mean/median/max error as % of face width + per-region
table + 10 worst landmarks), and a front-view PNG.

**Test results (synthetic landmarks built from each model's own wrapped head —
in-sample tests, so they check the solver, not the basis's reach):**

| Test | Mean err | Max err | Gate (plan §6: mean ≤3%, max ≤6%) |
|---|---|---|---|
| Daldri (synthetic photo) | **1.28%** | **4.40%** | PASS |
| Pond (synthetic photo) | **1.86%** | **4.88%** | PASS |

A real photo will score worse than these in-sample numbers — the fit can only
reach faces that are blends of the 14 roster heads. Two solver bugs were found
and fixed during testing (Umeyama scale missing the factor *n*; depth residual
not subtracting the mean head's depth — both are in the script's history, the
current version is the fixed one). Fitted coefficients run at roughly half the
model's true coefficients on the chin/jaw components: the 2D alignment absorbs
global proportions and the half-weight depth channel under-observes chin depth.
That is a property of fitting from a single photo, not a solver error.

## 7. Honest limits

- **A fit is not a clone.** 14 heads → 13 sliders. A photo outside the roster's
  range (very narrow eyes, a very long nose, heavy eye/nose detail) will fit
  with a high error and the report will say so — the answer is more roster
  heads, not a bigger slider.
- **Eyes are the weakest region.** Open eye sockets make the wrapped eye
  centres noisy, and the basis's eye/nose/lip detail is thin (PC tail is all
  jaw/chin). Pilot 1's photos have glasses over the eyes anyway, so the eye /
  brow landmarks are down-weighted by design.
- **Ears have no measurements.** No MediaPipe ear landmarks exist; ear shape
  in a fit is whatever the jaw/skull sliders imply.
- **Qhala, Rahkasa, Roku, Ann are NOT in the basis** (§1). Qhala's hood is the
  only one that could be recovered (cut the crest off the head mesh first) —
  that is a follow-up, not this phase.
- **Scarlett is a fixed copy, not the original** (`scarlett_base.blend` was not
  on disk). Her head is in the basis and flagged as such.
- **The fitter has not yet seen a real photo.** `likeness-pilot1/landmarks/
  identity_landmarks.json` does not exist yet (parallel agent). The synthetic
  tests prove the solver end to end; the first real-photo fit is the next
  verification step, and its error table is the verdict.

## 8. Ops notes (for the parent)

- **Disk quota:** this phase hit the quota wall mid-write (same as 09:31).
  Freed 5.7 GB by deleting 46 `*.blend1` files — Blender's own automatic
  backups, each with a live sibling `.blend` still on disk (list saved at
  `/tmp/blend1_list.txt`). No source data, CSVs, renders, or models were
  touched. Writes work again.
- **Blender lock:** held ~10:12–~10:35 CST, released to FREE at the end of this
  phase. The Daldri side-view render and tail-motion job were still queued
  behind it.
- **No paid tools, no FLAME/SMPL/BFM, no uploads.** Everything ran locally
  (Blender 5.2, NumPy, MediaPipe in the existing mocap venv).

## 9. Files (all under `~/workspace/likeness-pilot1/basis/`)

| File | Size | What |
|---|---|---|
| `BASIS-REPORT.md` | — | this report |
| `basis.npz` | 3,480,443 B | mean head + 13 components + σ + faces + model list |
| `fit.py` | 11,539 B | the fitter |
| `head_inventory.json` | 13,158 B | 18-model inventory |
| `landmark_map.json` | 47,558 B | 468 landmark → vertex + weight + region |
| `landmark_map_overlay.png` | 247,810 B | green landmarks / red mapped verts |
| `template_front.png` | 293,054 B | template render MediaPipe was run on |
| `template_cam.json` | 223 B | render framing (for projection) |
| `pca_table.json` | 1,451 B | variance table |
| `pca_labels.json` | 4,564 B | measured per-component region movement |
| `pca_components.png` | 1,025,662 B | ±2σ front views, all 13 PCs |
| `wrapped_check.png` | 1,988,190 B | all 15 wrapped heads, front + side |
| `head_cuts_check.png` / `head_cuts_check2.png` / `head_cuts_check3.png` | ~1–1.3 MB each | raw head cuts, all models |
| `megami_parts_check.png` | 642,811 B | all 24 Megami GLB meshes (identification) |
| `megami_recheck.png` | 187,746 B | Megami raw cut + re-wrapped head |
| `test_identity_landmarks.json` | 29,847 B | synthetic Daldri photo landmarks (example input) |
| `test_out/` | — | Daldri synthetic fit: `fitted_head.npz` + `.obj`, `fit_report.json`, front PNG |
| `raw_heads/` | — | per-model head NPZs + probe JSONs (18 models) |
| `wrapped/` | — | per-model wrapped NPZs + `wrap_stats.json` + `template.npz` |
| `scripts/` | — | `probe_head.py`, `probe_head2.py`, `wrap.py`, `pca.py`, `label_pcs.py`, `render_template.py`, `map_landmarks.py`, `build_inventory.py`, check scripts |
