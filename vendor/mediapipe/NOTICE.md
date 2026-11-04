# NOTICE — vendor/mediapipe

**MediaPipe Tasks Vision** (`@mediapipe/tasks-vision`) **0.10.14**, by Google.
License: **Apache-2.0** (declared in the package's `package.json`;
full text: https://www.apache.org/licenses/LICENSE-2.0).

Vendored files:
- `vision_bundle.mjs` — the ESM bundle (dynamically imported by
  `lab/core/face-landmarker.js`).
- `wasm/vision_wasm_internal.js` + `wasm/vision_wasm_internal.wasm` —
  the WASM SIMD runtime (the nosimd fallback pair is not vendored;
  browsers without WASM SIMD get a clean load failure in the Face lab,
  everything else keeps working).
- `face_landmarker.task` — the float16 Face Landmarker model from
  Google's MediaPipe model storage; outputs the 52 ARKit blendshapes.

Not service-worker precached (~13.5 MB total): loads lazily on first use.
