# Video Study Stack — Physique Lab

Ten industry-standard / open-source tools wired into one pipeline that
**watches the owner's reference videos, extracts structured data from
them, and stores what it learned in the repo** (`data/video-study/`),
plus an active viewer (`viewer.html`) that plays a video with its
extracted skeleton/landmarks, transcript, OCR, scene segments and CLIP
tags synced to playback.

## The 10 tools

| # | Tool | Version (this VM) | License | Produces |
|---|------|-------------------|---------|----------|
| 1 | FFmpeg / ffprobe | 8.1.2 (distro) | LGPL/GPL | `meta.json` (probe), frame + 16 kHz audio extraction |
| 2 | OpenCV | 5.0.0.93 | Apache-2.0 | Farneback optical-flow stats (`flow.json`), overlay rendering, DWPose pre/post-processing |
| 3 | MediaPipe **Tasks** (Pose Landmarker full, Face Landmarker, Hand Landmarker) | mediapipe 1.2.0 | Apache-2.0 | 33-pt pose landmarks image+world (`landmarks.csv.gz`, `landmarks.json`, `pose.json`); 478-pt face + 52 ARKit blendshapes + head matrix → Live2D-style params (`face_params.*`, `blendshapes.csv.gz`, `face.json`); sampled hands (`hands.json`). **Note:** mediapipe 1.2.0 removed the legacy `solutions` API — this stack uses the Tasks API with `.task` models. |
| 4 | DWPose via ONNX Runtime (OpenMMLab/MMPose family; YOLOX detector + DWPose estimator, models from HF `yzd-v/DWPose`) | onnxruntime 1.31.1 | Apache-2.0 | COCO-WholeBody **133 keypoints** cross-check for the mocap subject (`keypoints_dwpose.json`) |
| 5 | faster-whisper | 1.2.1 (ctranslate2 4.8.4, model `base`, CPU int8 + VAD) | MIT | `transcript.json` / `transcript.txt` (honest `no_speech` where there is none) |
| 6 | EasyOCR — fallback: **RapidOCR** (`rapidocr-onnxruntime`) | — | Apache-2.0 | `ocr.json`: on-screen text + boxes (Live2D parameter lists, Blender UI labels, captions). `ocr.json`'s `tool` field names the engine that actually ran; on this VM the PyTorch stack (EasyOCR) is attempted first and the ONNX engine is the documented substitute when torch cannot be installed. |
| 7 | PySceneDetect | 0.7.2 (ContentDetector, threshold 27) | BSD-3 | `scenes.json` shot/technique segmentation |
| 8 | open_clip (CLIP ViT-B/32, `laion2b_s34b_b79k`) — fallback: **ONNX CLIP** (Qdrant exports + stdlib BPE) | — | MIT | `tags.json`: zero-shot tags per key frame + aggregate. `tags.json`'s `tool` field names the path that ran. |
| 9 | Blender (bpy) | 4.0.2 (official linux-x64 tarball) | GPL | `blender_proof.py`: imports the BVH, renders proof frames of the retargeted armature (`data/video-study/v5/proof/`) |
| 10 | SQLite (Python stdlib) + JSON/BVH data layer | Python 3.12.3 | PSF / public domain (SQLite) | `data/video-study/INDEX.sqlite` + `index.json` catalog; per-video folders |

Support libs: numpy 2.5.4, Pillow 13.0.0, huggingface_hub 2.4.0.
Pinned set for the packages that installed cleanly: `requirements.txt`
(generated from the working venv; torch-family pins appear there when
the torch track installs).

## Models (downloaded once, not committed)

- MediaPipe `.task` models (`pose_landmarker_full.task`,
  `face_landmarker.task`, `hand_landmarker.task`) from
  `https://storage.googleapis.com/mediapipe-models/...` — placed in
  `tools/video-study/models/`, `$VIDEO_STUDY_MODEL_DIR`, or the lane
  build dir (`~/workspace/video-study-build/models/`). study.py checks
  all three.
- DWPose ONNX (`yolox_l.onnx`, `dw-ll_ucoco_384.onnx`, HF
  `yzd-v/DWPose`) — auto-downloaded into `<work>/dwpose_models/`.
- ONNX CLIP (`text_model.onnx`, `vision_model.onnx` — Xenova's
  transformers.js exports of `clip-vit-base-patch32`, from
  `Xenova/clip-vit-base-patch32` `onnx/`; the Qdrant exports return
  401 through this VM's proxy; `vocab.json` + `merges.txt` from
  `openai/clip-vit-base-patch32`) — into `<work>/clip_onnx/` or the
  shared parent work dir (fallback path only). NOTE: never cap model
  downloads with `curl --max-time` — a truncated ONNX keeps a valid
  header and plausible size but fails protobuf parsing; probe-load
  with onnxruntime to verify.

## Run it

```bash
# one video, every stage (probe scenes transcribe ocr tags flow pose
# face hands dwpose bvh overlay):
tools/video-study/run.sh --video /path/to/video.mp4 --id v7 --stage all
# a single stage:
tools/video-study/run.sh --video /path/to/video.mp4 --id v7 --stage ocr
# rebuild the catalog after adding data:
tools/video-study/run.sh --id any --stage index
# validate a BVH against its landmarks (writes fk_check.json + proof PNGs):
python3 tools/video-study/fk_check.py --data data/video-study --id v5
# BVH retarget proof inside Blender (headless on this VM needs xvfb):
xvfb-run -a env -u PYTHONPATH <blender> -b --python tools/video-study/blender_proof.py -- \
    --bvh data/video-study/v5/v5.bvh --out data/video-study/v5/proof --frames 100,200
# regenerate LEARNINGS.md from the data on disk:
python3 tools/video-study/gen_learnings.py --data data/video-study
# annotated proof media (stills per video + flip overlay video):
python3 tools/video-study/proofs.py --data data/video-study \
    --out ~/workspace/agent-ops/proofs/video-study --map v5=/path/to/flip.mp4
```

`run.sh` wraps `study.py` and pre-applies this VM's quirks (below);
`study.py` itself is plain argparse Python and works anywhere the deps
+ models exist. Raw videos are **never committed** — `meta.json`
references each upload by sha256.

## Viewer

Serve the repo root (`python3 -m http.server`) and open
`tools/video-study/viewer.html`. Pick a video id, then choose the
matching mp4 with the file picker (videos live in the owner's media
library, not the repo), or pass `?v=v5&src=<url>`. The canvas overlay
draws the MediaPipe skeleton synced to playback; the side panel shows
the current scene, transcript line, nearby OCR, the scene's CLIP tags,
and — for face videos — live Live2D parameter bars.

## VM quirks this stack works around

1. **`/tmp` is a 512 MB tmpfs at ~100% full** → `TMPDIR` is redirected
   to a disk-backed scratch dir (`run.sh`).
2. **`no_proxy` contains IPv6 literals** that crash httpx /
   huggingface_hub → stripped in `run.sh` before downloads.
3. **No system `libEGL.so.1`/`libGLESv2.so.2`** → MediaPipe's native
   library will not load. The lane extracted the Ubuntu 24.04 GLvnd +
   Mesa EGL packages (`libegl1`, `libgles2`, `libegl-mesa0`,
   `libglapi-mesa`) into `~/workspace/video-study-build/egl-root/` and
   `run.sh` puts them on `LD_LIBRARY_PATH` with
   `EGL_PLATFORM=surfaceless`. (Chromium's ANGLE libs do **not** work —
   they don't export GL entry points as dynamic symbols.)
4. **Blender headless segfaults on bare `-b`** → always
   `xvfb-run -a env -u PYTHONPATH <blender> -b ...`.
5. **mediapipe 1.2.0 dropped `mp.solutions`** → Tasks API only.
6. Package installs on this VM are intermittently interrupted
   (proxy truncation, tempdir instability) → installers retry, and
   stages degrade to the documented ONNX fallbacks instead of dying.

## Data layout

`data/video-study/<v1..v6>/` per video: `meta.json`, `scenes.json`,
`transcript.json/.txt`, `ocr.json`, `tags.json`, `flow.json`,
`landmarks.csv.gz` + `landmarks.json` + `pose.json`,
`face_params.csv.gz` + `face_params.json` + `blendshapes.csv.gz` +
`face.json` + `face_landmarks_key.json`, `hands.json`,
`keypoints_dwpose.json` (v5), `v5.bvh` + `fk_check.json` +
`proof/` (v5), `spring-fit.json` (v5 — fitted by the mocap lane,
`~/workspace/mocap-flip/`, copied verbatim and credited in the index).
Catalog: `data/video-study/index.json` + `INDEX.sqlite`;
findings: `data/video-study/LEARNINGS.md`.
