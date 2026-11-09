# Vendored: google/xrblocks GNM fitter sample

- **Upstream:** github.com/google/xrblocks, `samples/avatar_lab/gnm/`
- **Pinned commit:** `9a4ab86efca3c4c566e10858c33292fcebe8ba9d` (main, fetched 2026-11-08)
- **Licence:** Apache-2.0 (repo root LICENSE, vendored alongside as `LICENSE`; the sample carries no separate licence — verified in FITTER-VERIFICATION-2026-11-08.md)
- **Files vendored byte-identical** (sha256):
  - `FaceFit.js` — 3b7a36ecbc6f95adacd750a57477b5cd86ae7b54a90b0703ef1f1320cf5041fd — the fitter: similarity fit (Horn), alternating ridge identity+expression fit, live retargeter
  - `FaceCorrespondence.js` — b49f0b1afb2983af50fab8830ca57033cca0ac87ad6ffee4d55760cac8a749c5 — MediaPipe-478 ↔ GNM landmark correspondence
  - `GNMModel.js` — e9619714dc5a975f66fc8c9cef76220441fd8e644cf9d14e43022b4705579c5f — GNMW container parse + GNMHeadModel (FK/LBS/PCA)
  - `GNMFaceFitter.js` — 4401be425106373b08ca7b75b3accfd614b8a87c71558359c2018e04e4ce9a29 — fit orchestration (photo/video/camera)
  - `FaceTracking.js` — 424db40c322378bbdee81e7533be9992f5e00d529b7f6d68f9506e91d568dc0b — MediaPipe FaceLandmarker wrapper (dynamic import)
  - `SemanticSampler.js` — 46773ae831195f6e5eac8c110e31ea60fdd60bba29bc4baefd0197d834d237e9 — conditional-VAE semantic sampler
  - `GNMPresets.js` — 746464a6162efa79e3d9d54705d5eae04fda77f513ccba572bc6352bc4d9bda2 — preset store/import/export
  - `README.md` — upstream's own architecture/math documentation
- **Dependency check (done at vendor time):** the fit core
  (FaceFit / FaceCorrespondence / GNMModel) imports nothing outside
  this folder. `FaceTracking.js` dynamically imports MediaPipe
  Tasks Vision — self-hosting that package is part of the wiring
  step (ARCHITECTURE §5 item 4). No XR Blocks SDK / three.js
  dependency in the vendored set (scene/UI files were NOT vendored).
- **Parse check:** all 7 modules pass `node --check` as ESM.
- **Status: VENDORED, NOT YET WIRED.** Wiring still needs:
  1. the GNMW web container (`gnm_head_web.bin` + UV sidecar +
     sampler bin) generated from our verified `gnm_head.npz`
     (Apache-2.0, sha256-gated — see GNM-VERIFICATION-2026-11-08.md);
  2. MediaPipe Tasks Vision self-hosted (.task + WASM);
  3. the proving-case fit run + matched-camera gate (ARCHITECTURE §5 item 7).
  Nothing in the app loads these files yet; no behaviour changes.
