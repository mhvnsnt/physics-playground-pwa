# Vendored: MediaPipe Tasks Vision 0.10.34 (self-hosted)

- **Package:** `@mediapipe/tasks-vision@0.10.34` (npm / jsDelivr) — the exact version the vendored XR Blocks `FaceTracking.js` pins for its WASM base.
- **Licence:** Apache-2.0 (package.json `license` field; full text vendored as `LICENSE`).
- **Model:** `face_landmarker.task` (float16, v1) from Google's `mediapipe-models` bucket — the Face Landmarker model the fitter consumes (478 landmarks + blendshapes). Distributed under the same MediaPipe Apache-2.0 terms.
- **Files + sha256:**
  - `face_landmarker.task` — 3,758,596 B — 64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff
  - `vision_bundle.mjs` — 136,960 B — 8752b2d5cae22bb369ecf9f0a1a6737d4c5fddc8d1cf8b4b16178ae698494077
  - `vision_wasm_internal.js` — 323,581 B — 368e048e33c9ca97222797a16bdf9461ea755c10b0e7c6efcf3cc548a73925fb
  - `vision_wasm_internal.wasm` — 11,510,753 B — 75a31eb26e007d6d72ba654da9a91b529dc5e309f52fa0ef529e6b574f92ce89
  - `vision_wasm_module_internal.js` — 323,517 B — 0ed17894e8d84bf97f3b721dfb85fe9023f8dcbceaad7dd4463eb56a0c81416c
  - `vision_wasm_module_internal.wasm` — 11,510,771 B — c7855da28628611c173fbd674a01a71d6194e50ebc57951cdedc231fe6e566c3
- **Why self-hosted:** the fitter must run with no CDN dependency (ARCHITECTURE §5 item 4). At wiring time, `FaceTracking.js`'s `WASM_BASE` and its bare `@mediapipe/tasks-vision` import get pointed at this folder instead of jsDelivr.
- **Status: VENDORED, NOT YET WIRED.** No app code loads these files yet. Wiring pairs this with the GNMW container generation (vendor/xrblocks-gnm/VENDOR.md lists the remaining steps).
