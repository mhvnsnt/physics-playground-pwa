# Vendored: L2CS-Net (appearance-based gaze estimation — CODE ONLY)

- **Upstream:** github.com/ahmednull/L2CS-Net
- **Pinned commit:** `a4d8f7fa5436a2b2b9f088471623b552a85811bd`
- **Licence verdict (primary texts): code MIT** (root `LICENSE`, vendored). **Pretrained weights: NOT PULLED.** The repo ships no weights (`models/` contains only a README pointing at downloads); its reference checkpoint `L2CSNet_gaze360.pkl` is trained on **Gaze360**, whose research licence "expressly excludes commercial applications of models trained on its data" (licence analysis in vendor/py-feat/LICENSES/PYFEAT-V2.md, verified 2026-11-08), and its MPIIGaze training path uses the research-only MPIIGaze dataset. The weights therefore fail this chain's provenance bar even though the code is clean.
- **Role in the involuntary stack:** gaze-direction estimation reference + output contract: `tools/reaction/adapters.py:read_l2cs_csv` consumes L2CS-style yaw/pitch series into the pipeline's per-eye gaze channels. In-chain gaze measurement runs on MediaPipe iris landmarks (vendor/mediapipe-tasks-vision) and OpenSeeFace's gaze model (BSD-2, vendor/openseeface); L2CS-Net code may be retrained at bake on cleared data if a learned gaze model is ever needed.
- **Parse check:** all vendored modules pass `ast.parse`.
- **Status: VENDORED (code) + FORMAT-WIRED; weights documented-not-pulled (dataset provenance).**

## Files vendored byte-identical (sha256)

- `LICENSE` -- fee4412d8f04aa84eb629e9631d1c067fee9454247ef016e8667768b6bc7488c (1074 B)
- `README.md` -- 4899875de9636869c0644400a61488f3294bb9b84be998cb127a01529f8e3ac1 (4002 B)
- `l2cs/__init__.py` -- 4aa6e976a61078b0d0a44c5b5ee939f8ed517f280207f0034cdbc98f224a765a (422 B)
- `l2cs/datasets.py` -- b742a3467d0d204db994ec7e59e5a100ba96c3275f57b77c11ef341b79b81495 (4994 B)
- `l2cs/model.py` -- 2fcf682d880bc22a4686b22ff89d48d0a46429ce47e6025a3aeaf1e6fb6fc2c0 (2625 B)
- `l2cs/pipeline.py` -- 7fbd076787a1a5f18c8907b66db059e2c7bad0696d892be98380bdf63f385ae1 (4045 B)
- `l2cs/results.py` -- 2036f0217e8181e5597a4c5e960d87ab5c0ca709ecc705da2a179155f0d14f73 (207 B)
- `l2cs/utils.py` -- 365a777e667540e0689b6514e5ebc0eeaf9c036406c55f32ccb457d07da99345 (5079 B)
- `l2cs/vis.py` -- f759f243b448dfa3f2e016813d70c02cd0e6e77deb34269629296563a6e6347b (1881 B)
- `models/README.md` -- d0595084aace6b2a25464fc2c34eb08568508e7a43640e3493dbc6aadf6ddb96 (29 B)
