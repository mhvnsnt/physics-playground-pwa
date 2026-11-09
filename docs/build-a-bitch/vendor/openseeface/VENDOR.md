# Vendored: OpenSeeFace (real-time face + eye tracking)

- **Upstream:** github.com/emilianavt/OpenSeeFace
- **Pinned commit:** `50c09741897010faad721a218b2bbe14ecad6251`
- **Licence verdict (primary texts): BSD 2-Clause for code AND models.** Root `LICENSE` (vendored) is BSD-2 (c) 2019 Emiliana; the README's License section states verbatim: "The code and models are distributed under the BSD 2-clause license." Third-party library licences for binary builds are in the vendored `Licenses/` folder (OpenCV, onnxruntime, PyTorch RetinaFace, libsvm, etc.).
- **Vendored:** the tracker sources (`facetracker.py`, `tracker.py`, `model.py`, `input_reader.py`, `retinaface.py`, `remedian.py`, `similaritytransform.py`), README + LICENSE + `Licenses/`, and five model files actually used by the wiring: `mnv3_detection_opt.onnx` (face detection), `retinaface_640x640_opt.onnx` + `priorbox_640x640.json` (optional RetinaFace detector), `lm_model3_opt.onnx` (default highest-quality landmark model), `mnv3_gaze32_split_opt.onnx` (gaze model — the tracker's gaze output is what feeds the eye channels).
- **NOT vendored (fetch at pin from the same repo `models/`):** `lm_model0/1/2/4/T/U/V_opt.onnx` speed/quality variants and `benchmark.bin` — unused by the wiring; recorded here so the pull stays slim.
- **Role in the involuntary stack:** the tracking front-end for live/offline eye behaviour: per-eye openness (`eye_blink` semantics read from its source: 1.0 = open, <0.30 = closed), gaze vectors, head pose. `tools/reaction/adapters.py` parses BOTH of its real output formats — the binary UDP packet and the CSV log — with the struct layout taken from the vendored `facetracker.py`.
- **Checks:** all vendored Python passes `ast.parse`; the four ONNX files verified as valid ONNX protobuf (header check); adapter round-trip test against a packet built to the source layout passes.
- **Status: VENDORED + WIRED (format adapters live; tracker runs in the bake/live capture environment, onnxruntime is its runtime).**

## Files vendored byte-identical (sha256)

- `LICENSE` -- 28612834d7ca038a9009550e3869a67e6be3a87c238d997f58c0907e08744146 (1364 B)
- `Licenses/DShowCapture.txt` -- 33d545ff40bd75f38244a5caba2c34357fc8fcd98ba938f18717ea7236d06e01 (26601 B)
- `Licenses/IL2cppStartProcess.txt` -- 5c9d72ba0cfce5302277f23aaabc26f3bed005491f3a1bab8ee97ee0fe9d6a93 (1100 B)
- `Licenses/OpenCV.txt` -- ff6b11e049c1abace0cb54ced3867ef5fef808d38edd030377d425f0bc8a2981 (2149 B)
- `Licenses/OpenSeeFace.txt` -- 28612834d7ca038a9009550e3869a67e6be3a87c238d997f58c0907e08744146 (1364 B)
- `Licenses/Pytorch_Retinaface.txt` -- 542a1bb0811f0bbf8176be6ff75e1c746698fc8ee6fb45c74849cea3ddc7cffa (1056 B)
- `Licenses/Remedian.txt` -- a13f200529005be38a06ed2eb9acad5ca224f5cd1064d942f409bfa36228f037 (1088 B)
- `Licenses/ThunderSVM.txt` -- b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1 (11357 B)
- `Licenses/escapi.txt` -- aba94c61ef61fc894d393185695ca0db870546483b7010b2d0afb9e32964b1f2 (1338 B)
- `Licenses/libminibmcapture.txt` -- 2471858f0895834bbc8c2c64d96db85815565ae5ae86a68015f494022b984fd8 (866 B)
- `Licenses/libsvm.txt` -- 157091ef0b3f1213e9746e6c64b5cb0ec80d44252c9298821669ad70902cc200 (1497 B)
- `Licenses/onnxruntime.txt` -- efe9d1037fd2837d01b74f302d7fb9385fd9d03d64a1e65e8f9ca0c914403f15 (1077 B)
- `Licenses/scikit-image.txt` -- 8d4841b4114954c3926cb0a2274763c87c5ae5fdb2868901463f298a3a6dd401 (4298 B)
- `README.md` -- 4dacb968bfad08b8ca5ee2a2725b761624609f0f397d083a87404aa55ce8d095 (17940 B)
- `facetracker.py` -- a05894f432c4581c90e5cc1a3a56b2df39b2c09ff7b4dadda0f2b2b4e594dcb1 (25878 B)
- `input_reader.py` -- 9f5e80a2dfdce594beebe88ba313fd603c6e69fac2a418418be8bc0ce25eeb0d (10219 B)
- `model.py` -- bcfdc5225c0fb5d0c56c5ddcf1c880427761299f9a60a373bdb1322460619cdb (13136 B)
- `models/lm_model3_opt.onnx` -- 5aa0ab2594acaf2e1d3916a8de592cffeb1f1a7a7f778cad2f37948bff6549d1 (13500226 B)
- `models/mnv3_detection_opt.onnx` -- 0e8e4806766d85ab067a52c7af0dcb59eb7f9dfe580b44f20a8e6ab712d89809 (568302 B)
- `models/mnv3_gaze32_split_opt.onnx` -- 1d49e9675cfda0cc26a2e7758af2105c50141753c6e538f0dbafcf651a03a6c0 (3922610 B)
- `models/priorbox_640x640.json` -- cd4f52b281b509ee8e4f056cc49842c52dc35baa71e15a61b93182f0ae6d4763 (1337121 B)
- `models/retinaface_640x640_opt.onnx` -- c8672bf91ca858d7b51e258ac39e41eb2a03309502ccb868e4fa1e4354dd0f89 (1713525 B)
- `remedian.py` -- 62d067c519031227185ea8685226337b855fadebb4450901645d3f45d866e73c (2669 B)
- `retinaface.py` -- 90d10a28944b13f6f3400f923d3f0e401e0be25131b6a189e2bc1719cfc8a494 (5078 B)
- `similaritytransform.py` -- 819f20d8c49f3c5687f007e1a6ee5ba9c915315893cc6233712165b73ab9ada3 (41912 B)
- `tracker.py` -- 1d2d42b4b5d7c56799d2f3aeb5eb76473683c2b9d5da991cea8ba7ccbcedde69 (54827 B)
