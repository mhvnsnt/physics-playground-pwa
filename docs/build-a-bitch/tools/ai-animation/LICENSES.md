# Licence ledger — tools/ai-animation

Every component this pipeline uses, references, or deliberately does
not pull — with the verdict the wiring is allowed to rely on. Same
conventions as `docs/build-a-bitch/TOP-20.md`: **PULL-AND-WIRE** means
licence verified clean on a primary source; **REFERENCE-ONLY** means
it runs externally or is studied, and its bytes never enter this repo;
**NOT-PULLED** means documented with the reason.

## Pulled / wired

| Component | Role here | Licence | Pin / evidence |
|---|---|---|---|
| MediaPipe (Pose / Face / Hand Landmarkers) | Stage-1 control passes | **Apache-2.0** | `mediapipe` **1.1.0**, verified installed in the mocap environment 2026-11-09 |
| MMPose (DWPose estimator) | Body-pass whole-body keypoints / OpenPose control render | **Apache-2.0** | via comfyui_controlnet_aux DWPreprocessor |
| comfyui_controlnet_aux | DWPose/OpenPose/depth preprocessors for ControlNet conditioning | **Apache-2.0** | GitHub API licence check 2026-11-09 |
| city96/ComfyUI-GGUF | GGUF model loading inside ComfyUI (UnetLoaderGGUF etc.) | **Apache-2.0** | Pinned commit `6ea2651e7df66d7585f6ffee804b20e92fb38b8a` (cloned + `py_compile` + class-verified 2026-10-16, cape-jones PULLIN-LOG) |
| Wan 2.1 weights (I2V 14B 480p GGUF quant) | Stage-2 generation model | **Apache-2.0** | `city96/Wan2.1-I2V-14B-480P-gguf` file `wan2.1-i2v-14b-480p-Q5_K_S.gguf`; URL HEAD/GET-checked 2026-10-16 |
| Wan 2.1 text encoder + VAE (Comfy-Org repackaged) | Stage-2 support weights | **Apache-2.0** (Wan 2.1 family) | `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `wan_2.1_vae.safetensors`; checked 2026-10-16 |
| Rokoko Studio Live Blender addon | Rokoko Vision retarget leg (Stage 3 alternate path): `rsl.build_bone_list` + `rsl.retarget_animation` | **LGPL-3.0** | Release **1.4.4**, commit `a0741767`, vendored verbatim at `tools/blender/rokoko-studio-live-blender/` (PR #245); verified `tools/blender/ROKOKO-VERIFY-20261117.json` (pass: true) |
| Our own code in this tree | Export step, workflow validator, control-pass definitions, docs | This repo's own work | `export/*.py` stdlib-only; `rokoko/retarget_vision_fbx.py` (this tree's driver, mirrors the proven verify script) |

## Reference-only (runs externally; never vendored)

| Component | Why | Licence |
|---|---|---|
| ComfyUI | Stage-2 server. GPL — so it is *run*, never copied into this repo. Our workflow JSONs are our own files. The core Wan node classes (`WanImageToVideo` etc.) were verified against ComfyUI core source, which is referenced, not vendored. | **GPL-3.0** |
| Kaggle / Colab T4 runtime | GPU host for Stage 2 (runbook route) | Platform terms; no code pulled |
| Rokoko Vision / Create + Studio (Rokoko ApS) | Rokoko Spec A service: browser video→motion + text→motion, desktop Studio cleanup, FBX export. Account required; no service bytes enter this repo — only the FBX it exports, kept as the source clip. Free Starter tier is commercial-usable per the Rokoko Create FAQ + Services Terms (all generated data usable commercially; Rokoko claims no ownership; you retain all rights) — keep the FAQ-line note with every clip (`rokoko/SPEC-A.md` step 6). Custom-character import needs Basic ($10/mo annual). No face/finger tracking. | Service terms + FAQ (2026-11-16); logged, never a gate (owner law 2026-11-09) |

## Not pulled (documented, with reason)

| Component | Status |
|---|---|
| **HunyuanVideo** (Tencent) — alternate generation engine | **WIRED 2026-11-09 (sweep).** Weights are under the Tencent Hunyuan Community Licence Agreement — a custom licence, not OSI open source, with use conditions; logged honestly, not a gate (owner law 2026-11-09). Wiring: `hunyuan/README.md` + fetch-at-pin manifest entries. Wan 2.1 (Apache-2.0) remains the primary engine. |
| **FLUX.1-dev / schnell weights** (Black Forest Labs) | BFL non-commercial licence. The runbook references the image stage by URL only; weights and generations are never redistributed. Not part of the animation path. |
| **Wan2GP** | No licence declared upstream (NOASSERTION). Documented only. |
| **SMPL / SMPL-X-based pose tooling** | MPI non-commercial terms; any tool whose output needs SMPL files inherits the ban (repo rule, TOP-20 #15). The body pass uses MediaPipe/DWPose instead. |
| **FLAME-based expression tooling** | MPI non-commercial family (TOP-20 #13). The face pass uses MediaPipe's ARKit-52 blendshapes instead — the vocabulary the characters' face channels already speak. |

## Standing rules

- A component's licence evidence is recorded here when it is wired
  (owner law 2026-11-09: licence is logged, never a gate).
- Model files, generated footage and raw video never enter git
  (repo archive rule); workflows, configs and indexes do.
- Personal use only for the model/video collection, per repo AGENTS.md.
