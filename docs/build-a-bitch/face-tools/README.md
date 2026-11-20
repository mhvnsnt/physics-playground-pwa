# face-tools — headless harness + adapters for the vendored face tools

Home for the runnable side of the five vendored face tools in
`docs/build-a-bitch/vendor/` (see each tool's `VENDOR.md` for upstream pin,
licence verdict, and the full sha256 table). Nothing here is wired into the
PWA yet — this is the harness layer that proves each tool works before
wiring.

## Tools

| Tool | Vendored | Status |
| --- | --- | --- |
| three-mediapipe-rig 0.1.41 | `vendor/three-mediapipe-rig/` (28 files) | Adapter PROVEN headless (see below). `bindGeometry` excluded — WebGPU/TSL-only, see its `VENDOR.md`. |
| 3DDFA_V2 | `vendor/3ddfa-v2/` (60 files, weights + BFM in-repo) | Harness complete; ONNX conversion BLOCKED (see `3ddfa-onnx-verify.md`). |
| OpenFace 2.2.0 | `vendor/openface/` (licence files + AU inventory ONLY) | Harness-only by licence (Bucket C). No code/models in-repo. |
| OpenRigLogic | `vendor/openriglogic/` (462 files) | Vendored, not yet built/run. |
| Audio2Face-3D SDK | `vendor/audio2face-3d/` (266 files) | Vendored, live run needs CUDA/TensorRT GPU. Intake configs are the shippable part. |

## Files in this folder

- `webgl-adapter.js` — classic-three.js (WebGL/UMD) re-implementation of the
  PORTABLE half of `three-mediapipe-rig`'s `FaceTracker` API
  (`bindShapeKeys` + `bind`, eye rigs, head lookAt). Verified headless with
  node against the PWA's `three.min.js` (r147): smoothing first-seen init
  exact (influences = live scores), eye rotations exact vs upstream math
  (eyeL x=0.1000 y=-0.2000, eyeR x=0.1000 y=0.1500 on the test vectors),
  head lookAt via landmarks produces a head-bone quaternion. When the PWA
  ever moves to `three/webgpu`, delete this adapter and import the vendored
  `dist/` build.
- `3ddfa_onnx_verify.py` — headless 3DDFA_V2 ONNX verification harness.
  Runs the vendored code end to end on CPU (FaceBoxes detector +
  TDDFA param regressor + BFM decoder), overlaying 68 landmarks + face bbox
  on an image or sampled video frames. See `3ddfa-onnx-verify.md` for the
  exact commands, the current blocker, and the expected outputs.
- `3ddfa-onnx-verify.md` — the 3DDFA verification record (commands, hashes,
  blocker).

## Stale-path finding (2026-11-17)

`lab/core/face-landmarker.js` on main references `vendor/mediapipe/...`
paths that do NOT exist; the real vendored location is
`docs/build-a-bitch/vendor/mediapipe-tasks-vision/` (0.10.34, while that file
cites 0.10.14). Any wiring of the MediaPipe path must target the real
vendored location.

## Conventions

- Vendor sources are verbatim upstream; nothing here edits them. Adapters
  and harnesses live here, in `face-tools/`, not in `vendor/`.
- Generated `.onnx` files are regenerable and are NOT shipped in the repo;
  their sha256 is recorded in the verify doc, not committed.
- Proof (overlays, frames, test output) goes under `face-tools/proof/`.
