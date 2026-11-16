# Daldri Likeness Pilot 1 — Re-fit Diagnostic Report

**Date:** 2026-11-08 · **Status: DIAGNOSTIC ONLY — no shape key built, no .blend touched, no likeness rendered.**
**Gate (plan §6): mean landmark error ≤3% of face width, no single landmark >6%.**
**Verdict: STILL FAILS. Do not proceed to Phase 3.**

## 0. Baseline reproduced (before changing anything)

`diag/fit_baseline_repro/` — identical to `fit_real/fit_report.json` except the source-path string:

| | mean | median | max |
|---|---|---|---|
| Baseline | **6.40%** | 5.49% | 20.37% |

Per region: brows 11.83%, jaw_outline 12.34%, nose 8.27%, face_other 5.60%, eyes 5.22%, lips 5.24%. Coefficients not clamped (max |σ| 1.75).

## 1. Diagnostic 1 — Jaw re-map: barely moves anything

### The finding that changes the story: the template has NO chin

Measured (`diag/inspect_chin.py`, and visible in `basis/template_front.png` — the
render ends in a ragged edge just below the mouth):

- The head extraction cut at the head-bone height slices the face off just below
  the lower lip. Mesh bottom is a flat ragged cut edge at z ≈ 1.606, only **5.7 px
  below the lower lip**; only 36/21,188 verts (0.2%) sit below the lower lip.
- The photo's lower-lip → chin is **24.8 px**; the template's is **0.0 px** (the
  "chin" landmark 152 maps to the same level as the lower lip).
- MediaPipe on the template render hallucinates the chin landmarks **21–47 px
  below the cut edge** (where a real chin would be — render landmark 152 sits at
  y=470 while the mesh ends at y=428). That is why the jaw map's pixel distances
  were huge (chin arc median 39 px, max 47.46 px).
- The raw head on disk (`basis/raw_heads/Kimiko_head.npz`, z 1.6034–1.8045) is
  already cut the same way, and every wrapped head shares the cut — so the
  whole PCA basis has no chin below the mouth.

There is no chin-bottom silhouette to map to. The bottom silhouette IS the cut edge.

### What the re-map did (`diag/remap_jaw.py`, `diag/jaw_remap_report.json`)

Outer silhouette built honestly (rasterised mask → largest external contour,
4,414 points, contour→vertex median 1.02 px). Scope was narrowed by measurement,
not by preference:

- **Re-mapped (17):** the chin / lower-jaw arc (361, 288, 397, 365, 379, 378, 400,
  377, 152, 148, 176, 149, 150, 136, 172, 58, 132) — assigned to cut-edge
  vertices by arc-length **fraction within each side**, chin (152) anchored to
  the chain point nearest the midline (x≈240). Two corrections were needed on
  the way: absolute arc-length from the chin misplaces landmarks 20–35 px
  (photo arc and cut edge have different shapes), and whole-arc fractions drag
  the chin off the midline because the photo's jaw arc is asymmetric (right
  side 202.8 px from the chin vs left 147.0 px — the head is slightly yawed in
  the photos; chin sits ~31 px left of the cheek midpoint). A first mirrored
  version of the script was caught by its own sanity check (pixel_dist ~285 px)
  and discarded before any fit ran; the installed map is the corrected version.
- **Unchanged (19):** the forehead arc (10, 338, 297, 332, 284 — interior
  forehead, no silhouette there; current pixel_dist 0.9–3.8 px, already good)
  and the cheek arc (389, 356, 454, 323, 93, 234, 127, 162, 21 — already
  0.2–3.9 px; the outer contour at cheek height is the EAR, tips at x=82/397,
  not the cheek, so mapping cheek landmarks to it would put them on ear verts).
- Fixed real defects: landmarks 136 and 150 no longer share vertex 2331; the
  chin arc is now ordered along the cut edge with distinct vertices.

Backup: `diag/landmark_map_orig.json`. New map: `diag/landmark_map_remapped.json`,
installed as `basis/landmark_map.json` (restore with
`cp diag/landmark_map_orig.json basis/landmark_map.json`).

### Result (`diag/fit_jaw_remap/`)

| | mean | median | max | jaw | brows | eyes | lips | nose | face_other |
|---|---|---|---|---|---|---|---|---|---|
| Before | 6.40% | 5.49% | 20.37% | 12.34% | 11.83% | 5.22% | 5.24% | 8.27% | 5.60% |
| After re-map | **6.44%** | 5.54% | 21.09% | **12.15%** | 12.03% | 5.39% | 5.13% | 8.21% | 5.66% |

**The jaw region dropped by 0.19 points and the overall mean got 0.04 points
worse — noise.** On the 17 remapped landmarks the mean went 10.40% → 10.11%
(10 improved, 7 worsened; best: 150 −8.50, 397 −4.46, 148 −4.12; worst:
378 +9.54, 400 +7.36). The worst landmarks are still the forehead arc
(67: 19.21%, 10: 19.17%, 109: 18.67%, 338: 17.43%) and the brows (66: 21.09%),
which the re-map correctly did not touch. **The vertex assignment was not the
binding constraint.**

## 2. Diagnostic 2 — Perspective floor test

Known head (Daldri wrapped) projected with a perspective camera and fitted with
the ortho fitter (`diag/persp_test.py`). Camera, stated exactly: image 480×480,
focal length **500 px**, camera on the face midline at distance **D** from the
face centre (cy), looking along +Y. At D=0.5: face-centre depth 0.50, nose-tip
depth 0.411, back-of-skull 0.599 — the nose is magnified 1.46× vs the back of
the skull. The z channel is the TRUE relative depth in fit.py's ortho units,
so the fitter is given true depth and the measured error isolates the 2D
perspective warp. Inputs: `diag/persp_daldri_D0.5.json`, `diag/persp_daldri_D2.0.json`.

| Input (Daldri, in-sample) | mean | median | max | jaw | eyes | lips | nose | brows | face_other |
|---|---|---|---|---|---|---|---|---|---|
| Ortho synthetic (control) | 1.33% | 1.06% | 5.44% | 2.37% | 0.56% | 1.66% | 1.47% | 1.99% | 1.21% |
| **Perspective D=0.5 (selfie)** | **2.64%** | 2.01% | 19.76% | **7.09%** | 1.70% | 2.41% | 1.83% | 2.70% | 2.29% |
| Perspective D=2.0 (far) | 1.50% | 1.19% | 9.23% | 3.28% | 0.70% | 1.78% | 1.45% | 1.95% | 1.32% |
| Perspective D=0.5, ORIGINAL map | 2.47% | 1.82% | 16.92% | 6.68% | 1.47% | 2.33% | 1.80% | 2.64% | 2.14% |

**Perspective alone, at phone-selfie distance, injects ~2.6% mean error on a
perfectly known head — and 7.1% on the jaw, with the chin points worst of all
(148: 19.76%, 152: 19.62%, 176: 18.93%, 377: 17.69%, 400: 17.61%).** The far
camera (D=2.0) drops the jaw error to 3.28%, confirming the mechanism scales
with 1/distance. The original-map control (2.47% / jaw 6.68%) shows this floor
is not an artefact of the re-map.

Read against the real fit (mean 6.44%, jaw 12.15%, eyes 5.39%, lips 5.13%,
face_other 5.66%): perspective explains roughly half the jaw error and most of
the chin error — but the eyes/lips/face_other floor from perspective is only
~1.7–2.4%, while the real fit sits at ~5.2–5.7% there. **So the ~5% floor on
eyes/lips/face_other is NOT projection — it is genuine out-of-sample shape
error on top of perspective** (glasses occlusion + raised brows on eyes/brows;
a face the 14-head basis cannot reach on the rest).

## 3. Why the fit fails — the measured causes, in size order

1. **Forehead / hairline shape (worst region after brows):** the photo's
   MediaPipe oval top sits ~50 px below the template's forehead top (hairline
   under the locs), and the photo face is shorter and wider than the template
   (face height 197 px vs 241 px in the aligned frame). PC1 couples length with
   width (long-narrow vs round-wide), so the basis cannot go short-AND-wide.
   Forehead-arc landmarks fit at 15–19%.
2. **Brows / eyes (worst region):** glasses occlude the eyes/brows in all three
   photos (already down-weighted 0.25), brows are raised in all three
   (browInnerUp 0.58/0.80/0.93), eyes partly closed. Brow landmarks fit at
   12.03% mean, worst single landmark 21.09%. This is a measurement problem,
   not a shape problem.
3. **Jaw asymmetry / yaw:** the identity jaw arc is 203 px on the right vs
   147 px on the left; the Umeyama similarity cannot remove yaw. Outer-jaw
   landmarks (288, 397, 378, 400, 365) fit at 12–17%.
4. **Perspective:** ~2.6% mean / ~7% jaw on a known head at selfie distance
   (see §2). The real photos are selfies.
5. **Missing chin in the template:** the basis has no chin below the mouth
   (see §1). It is a real defect, but it is NOT the dominant fit error — the
   chin-centre points fit at 0.9–5.8% after the re-map; the failing jaw points
   are the outer jaw and the forehead arc.
6. **Basis reach:** even after accounting for perspective, ~3% of shape error
   remains on eyes/lips/face_other. 14 heads → 13 components, and the PC tail
   is almost all jaw/chin fine adjustment; the basis is thin on fine eye/nose/
   lip detail (BASIS-REPORT §4, §7).

## 4. Recommendation

Do NOT proceed to Phase 3 — the gate fails by more than 2× on the mean (6.44% vs 3%) and more than 3× on the worst landmark (21.09% vs 6%), and the re-map proved the failure is not a vertex-assignment problem. Of the three fallbacks, ask Jay for a no-glasses, straight-on photo taken from farther back (head straight, neutral expression, no glasses, camera at arm's length or further — ideally propped up rather than a handheld selfie): it is the only single step that attacks the two largest measured error sources at once, removing the glasses/raised-brow occlusion that makes brows the worst region (12.03%, worst landmark 21.09%) and the yaw that makes the jaw arc 203 px vs 147 px, while a farther camera cuts the measured perspective floor from ~2.6% mean / ~7% jaw toward the ~1.5% / ~3.3% of the D=2.0 control — and if the re-fit on that clean photo still fails, the remaining error will be a clean signal that the basis itself cannot reach her face, which is when the manual measured sculpt of the jaw/brow delta (sculpted from undistorted measurements, re-gated by §6) or more roster heads in the basis becomes the right next step, rather than sculpting now from yawed, perspective-warped, glasses-occluded measurements and baking those distortions into her face. The longer-term fix that should follow either way is a basis rebuild with the head cut lowered below the chin (the template currently has no chin below the mouth), because no photo and no sculpt can give the fitter chin geometry that is not in the basis.

## 5. Files (all under `~/workspace/likeness-pilot1/diag/`)

| File | What |
|---|---|
| `DIAG-REPORT-2026-11-08.md` | this report |
| `landmark_map_orig.json` | backup of the original map (before any change) |
| `landmark_map_remapped.json` | new map (also installed as `basis/landmark_map.json`) |
| `jaw_remap_report.json` | per-landmark old→new vertices, pixel_dist, fractions |
| `fit_baseline_repro/` | baseline re-run (mean 6.398, identical to `fit_real/`) |
| `fit_jaw_remap/` | fit with the re-mapped map (mean 6.438) |
| `fit_synth_daldri_ortho/` | ortho synthetic control (mean 1.334) |
| `fit_persp_D0.5/` | perspective D=0.5, remapped map (mean 2.635) |
| `fit_persp_D0.5_origmap/` | perspective D=0.5, original map (mean 2.469) |
| `fit_persp_D2.0/` | perspective D=2.0 control (mean 1.499) |
| `persp_daldri_D0.5.json`, `persp_daldri_D2.0.json` | synthetic perspective landmark inputs |
| `remap_jaw.py` | the re-map (final two-sided-fraction version) |
| `compare_jaw_fit.py` | per-landmark before/after fit comparison |
| `persp_test.py` | perspective input generator |
| `inspect_jaw.py`, `inspect_chin.py`, `inspect_silhouette.py` | map/chin/silhouette measurements |
| `build_silhouette.py`, `plot_silhouette.py`, `silhouette_plot.png` | outer-contour construction + plot |
| `silhouette_contour.npz`, `silhouette.npz`, `render_lm_px.npy` | intermediate data |

Notes for the coordinator: the remapped map is installed as
`basis/landmark_map.json` and is the anatomically ordered one (chin arc ordered
along the cut edge, no shared vertices, chin anchored at the midline), but its
fit is a wash versus the original (jaw −0.19, overall +0.04), so restoring the
original with `cp diag/landmark_map_orig.json basis/landmark_map.json` changes
no verdict. No shape key was built, no .blend was touched, no likeness was
rendered. Nothing was uploaded anywhere.
