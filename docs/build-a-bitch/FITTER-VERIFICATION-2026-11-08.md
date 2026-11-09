# Fitter + detail-stage verification — 2026-11-08

Closes ARCHITECTURE §5 items 2 and 3. Method: live reads of the
upstream repos (licence endpoints, file trees, READMEs) on
2026-11-08. Verdicts only; the vendor/build steps follow from them.

## 1. google/xrblocks GNM fitter sample — ✅ CLEARED (Apache-2.0)

- Repo `google/xrblocks`: root LICENSE = Apache-2.0 (GitHub licence
  endpoint, SPDX `Apache-2.0`). No separate licence file exists in
  `samples/avatar_lab/gnm/` (the repo's only extra LICENSE files sit
  in unrelated demos: `demos/photo_depth`, `demos/photo_to_3d`,
  `samples/advanced/splash`).
- The sample is the landmark→GNM fitter this stack needs:
  - `FaceFit.js` — `fitSimilarity` (closed-form, Horn's quaternion
    method), `fitIdentity` (alternating ridge-regularized solve over
    identity + expression TOGETHER — the expression-separated fit
    this architecture requires), `FaceRetargeter` (pre-factored live
    Cholesky for per-frame retargeting).
  - `GNMFaceFitter.js`, `GNMModel.js`, `FaceCorrespondence.js`,
    `SemanticSampler.js`, `GNMPresets.js` — model loading, landmark
    correspondence, semantic sampling, presets.
  - Input side: MediaPipe FaceLandmarker, 478 3D landmarks + ARKit
    blendshapes — the same front-end as our measurement engine
    (Apache-2.0).
- Asset provenance: the sample's binary assets (`gnm_head_web.bin`,
  UV sidecar, sampler weights) are NOT committed (the folder's
  `.gitignore` excludes `assets/` and `tools/`); they are generated
  by the sample's tooling from the GNM model — `google/gnm-v3`,
  Apache-2.0 code AND weights, already hash-verified in our chain
  (GNM-VERIFICATION-2026-11-08.md; 53,328,601 B /
  sha256 61d78bbf…e3747eb).
- **Next step:** vendor the fitter modules into this repo's tooling
  (fit core first: FaceFit / FaceCorrespondence / GNMModel), generate
  the web container from our verified weights, and wire the
  proving-case fit + matched-camera gate (§5 item 7).

## 2. HRN (detail stage) — ❌ NOT CLEARED (banned base-model dependency)

- Repo `younglbw/HRN` (Lei et al., DAMO Academy, Alibaba): code
  licence Apache-2.0 per the GitHub licence endpoint. On licence
  text alone it would pass.
- **Blocker:** HRN as published does not stand alone — its README
  credits "Deep3DFaceRecon_pytorch for the base model of HRN."
  Deep3DFaceRecon fits Basel Face Model (BFM) coefficients as its
  shape representation; HRN's hierarchical detail is predicted as
  displacement over that BFM base. BFM is on this project's banned
  list for the whole chain (hard licence rule, SURVEY-2026-11-08),
  including as a base or intermediate — the same rule that bans
  DECA/EMOCA/MICA regardless of their code licences.
- Its pretrained-model downloads (assets README) therefore inherit
  the same dependency; weight provenance does not need separate
  adjudication once the base is banned.
- **Consequence:** the detail stage (fine skin/geometry detail over
  the parametric fit) stays a LOGGED GAP. Filling it means a new
  build — a detail-displacement stage over the GNM base — not a
  pull. Nothing HRN-derived enters the repos.
