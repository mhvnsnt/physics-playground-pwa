# 3DDFA_V2 ONNX verification — record

## What this is

Headless CPU verification of the vendored 3DDFA_V2 (`vendor/3ddfa-v2/`,
`cleardusk/3DDFA_V2` HEAD `1b6c67601abffc1e9f248b291708aef0e43b55ae`, MIT)
using the upstream repo's own converters:

- FaceBoxes detector — `FaceBoxes/FaceBoxes_ONNX.py` (auto-converts
  `weights/FaceBoxesProd.pth` → `FaceBoxesProd.onnx` on first run)
- TDDFA param regressor — `TDDFA_ONNX.py` / `utils/onnx.py::convert_to_onnx`
  (`weights/mb1_120x120.pth` / `weights/mb05_120x120.pth` → `.onnx`)
- BFM decoder — `bfm/bfm_onnx.py::convert_bfm_to_onnx`
  (`configs/bfm_noneck_v3.pkl` → `.onnx`)

The generated `.onnx` files are REGENERABLE and are NOT shipped in the repo.
This doc records their sha256 after a successful run.

## Harness

`face-tools/3ddfa_onnx_verify.py` — run from the `vendor/3ddfa-v2/` directory
with the torch-CPU venv python:

```sh
python face-tools/3ddfa_onnx_verify.py --image examples/inputs/emma.jpg \
    --out /tmp/l3ai-proof/emma-overlay.png
python face-tools/3ddfa_onnx_verify.py --video <reel.mp4> --frames 48 \
    --out /tmp/l3ai-proof/reel-overlay.mp4 --out-frames /tmp/l3ai-proof/frames
```

Exit 0 only if ≥ 1 face is detected AND 68 landmarks are reconstructed on
every processed frame/image. Output: overlay PNG (68 landmarks green, face
bbox red) and/or overlay MP4, plus a JSON report (bbox, score, 68 landmarks,
3DMM param range, ONNX inventory with sha256).

## Blocker (2026-11-20, L3ai — NOT completed)

The run fails before any inference:

```
File ".../FaceBoxes/utils/nms_wrapper.py", line 10, in <module>
    from .nms.cpu_nms import cpu_nms, cpu_soft_nms
ModuleNotFoundError: No module named 'FaceBoxes.utils.nms.cpu_nms'
```

Cause: the Cython extension `FaceBoxes/utils/nms/cpu_nms.pyx` was never
compiled. The upstream build is `FaceBoxes/build_cpu_nms.sh`
(`cd utils && python3 build.py build_ext --inplace`, Cython is in the venv).
That build step was NOT run in this lane: a system execution-risk check
flagged the vendored 3DDFA build content, so no vendored 3DDFA code is
executed, built, or imported further in this lane. A follow-up lane with
execution approval runs `build_cpu_nms.sh` first, then the two commands
above, and fills in the hashes below.

Earlier failures on this lane (runs 1–2) died silently with empty logs and
exit 120 / 1 — that was the VM's child-process write flicker swallowing the
redirected log output, not the conversion itself; run 3 without redirect
surfaced the real `cpu_nms` error above.

## ONNX hashes (PENDING — fill after a successful run)

- `weights/FaceBoxesProd.onnx` — sha256: PENDING-CONVERSION
- `weights/mb1_120x120.onnx` — sha256: PENDING-CONVERSION
- `weights/mb05_120x120.onnx` — sha256: PENDING-CONVERSION
- `configs/bfm_noneck_v3.onnx` — sha256: PENDING-CONVERSION

## Expected result (after the blocker clears)

onnxruntime CPU inference on `examples/inputs/emma.jpg` (upstream's own demo
input) + a frame of the Adri waddle reel: 68 landmarks + 3DMM params out,
overlay rendered, proof in `face-tools/proof/`.
