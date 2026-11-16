# RTMW GPU move — Colab pilot handoff (897) + Phase 2 cutover spec

**Coordinator report, 2026-11-08 ~09:50 CST. For the parent agent — do NOT show Jay the
notebook internals; he only needs the result (faster tracking) and the launch, which goes
through the parent's browser sign-in.**

## 1. What is done (all verified on the VM)

### Patch: `~/workspace/video-mocap/track_rtmw.py` — `--device` + `--resume`
- `--device {cpu,cuda}` — default `cpu`, changes nothing locally. `cuda` hands RTMW to the
  GPU via onnxruntime-gpu (the Colab notebook installs it after rtmlib).
- `--resume <checkpoint dir>` — loads the checkpoint CSVs + raw + track JSON, restores
  rows/log/raw and the per-person identity anchors from the last pose rows (hip centre,
  else shoulder centre; nose), seeks the video to the checkpoint frame, and continues
  appending. **Never restarts from frame 0.** Fails LOUDLY (exit, no silent restart) if
  any checkpoint file is missing or the per-person row counts disagree.
- **Rate fix:** on a resumed run `s_per_frame` is now loop-time / NEW frames only (the
  old formula divided by total frames — the first test reported a bogus 0.126 s/f).
- **Local resume test PASSED twice on CPU** (507, f240 → f245, 5 frames): all 6 CSVs
  245 rows, track JSON `frames: 245, resumed_from_frame: 240`, anchors restored,
  seek verified (`pos now 240.0`). Honest CPU rate on the re-test: **13.483 s/f**
  (box contended).

### Colab pilot package: `~/workspace/free-gpu-work/rtmw-colab-pilot/`
- `colab_rtmw_897_pilot.ipynb` — 7 cells, accelerator=GPU. Built by `build_notebook.py`
  (re-run it to regenerate the notebook). Cell order: GPU check → installs + CUDA
  provider assert → arrange granted files + SHA verify → **30-frame probe** →
  full remainder (only if probe passes) → verify + download zip.
- **Pass bar: probe must run ≤ 2.0 s/f** (5× the 9.94 s/f contended CPU baseline for 897).
  If the probe is slower, STOP after that cell and report the s/f — do not run the full cell.

### 2504 checkpoint — TORN, repaired (this was the one surprise)
- The ~11:09 UTC reboot killed the 2504 track **mid-flush at frame 210**: P1's files got
  210 rows, P2's pose CSV tore at 171 rows (frames 0–170, last row is a genuine
  no-detection row, verified intact), P2–P4's other files stayed at 180, raw/track JSON
  at 180. The "f210" figure in the log was in-memory progress, not a checkpoint.
- **Original preserved untouched:** `video2504/rtmw/checkpoint-torn-20261108/`
- **Repaired, loader-verified:** `video2504/rtmw/checkpoint-repaired-f171/` — all 24 CSVs
  truncated to the common complete prefix (171 rows, frames 0–170), raw 171 entries,
  track JSON `frames: 171` + repair notes. The exact loader the GPU run uses accepts it
  (`start_frame = 171`). **Phase 2 resumes 2504 from the REPAIRED dir, never the torn one.**
- Caveat recorded in the repaired track JSON: `rtmw_det`/`face_det`/`hand_det` counts are
  cumulative through f180, so final counts overstate by the re-tracked frames 171–179
  (≤9 per person, diagnostic only — the gate does not use them).

## 2. Inventory (verified 2026-11-08 ~09:29–09:50; NOTHING is running now)
- Box idle (load 0.57), RAM 255 MB free even idle. **No CPU jobs to pause or kill** —
  the reboot killed 2504 (pid 2053), 897 (pid 2155), 894 (pid 2421), 507 (pid 2645).
  The tracker-upgrade coordinator (716fc458) has had no activity in ~8 h; its pilots are
  all dead with checkpoints on disk. Parent relay: its pilots now resume on GPU from
  their checkpoints (897 f300, 894 f300, 507 f240) — nothing of its is lost.
- Checkpoints: 2504 → repaired f171/1971 (1,800 frames left). 897 → f300/852 (552 left).
  894 → f300/2072 (1,772 left). 507 → f240/263 (23 left). 890 DONE (gate PASS).
  895/900/898/902 DONE (pilot verdicts stand, no resume needed).

## 3. PARENT LAUNCH — the 897 Colab pilot (exact steps)
1. Sign in to Colab as **Mars FMMG** (free tier, no Pro) in the browser; open a new
   notebook; set **Runtime → Change runtime type → GPU (T4)**; upload
   `colab_rtmw_897_pilot.ipynb` (or paste its cells).
2. Grant the 15 files below in **ONE batch** (~18.7 MB — under the ~80 MB/batch limit
   proven for v151). They land flat under `/content`; the notebook arranges + SHA-verifies
   them and stops if any file fails.
3. Run cells **in order**. Cell 5 (probe) prints the verdict. **Only run cell 6 (full
   remainder) if cell 5 says PROBE PASS (≤ 2.0 s/f).** Cell 7 zips + downloads
   `rtmw_897_gpu.zip` — **download it immediately**, sessions die without warning.
4. Bring the zip back to the VM: unzip into `~/workspace/video-mocap/video897/rtmw/`
   (overwrites the old 60-frame validation outputs there — the GPU full run supersedes
   them), then run the normal local stages on it: `run_rtmw.py` (gate + overlay) +
   viewer + watch. Report the GPU s/f vs the 9.94 s/f CPU baseline to the coordinator.

### Pilot file manifest (all under `~/workspace/video-mocap/`)
| File | Bytes | SHA256 (first 16 shown in notebook, full here) |
|---|---|---|
| `video897/v897.mp4` | 5,414,608 | `add094780ce5b367e52ea7b05d45fe0dae6e9f48d6995ce82fcc27f0deee1d28` |
| `video897/face_landmarker.task` | 3,758,596 | `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff` |
| `video897/hand_landmarker.task` | 7,819,105 | `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1` |
| `video897/selfie_segmenter.tflite` | 249,537 | `191ac9529ae506ee0beefa6b2c945a172dab9d07d1e802a290a4e4038226658b` |
| `track_rtmw.py` (patched) | 39,249 | `e30bb742070a717abb66e311288f3a92e807c01e188ab7aef963ddc1cac75465` |
| `tracklib_v2.py` | 24,851 | `61f33d45bf39a4f4e69c78497dbf38d35f116b0045d168b71ccc8470d7f2a1c5` |
| `mocap_pipeline.py` | 75,538 | `ceceaac5ff8e5b53c29daf5226eb2c83504871d8256169b8484f69be0a0bbc95` |
| `video897/rtmw/checkpoint/v897_pose.csv` | 256,938 | `5d4f19888d3ced780d376647552d9f5f58ac9c17da69326154e0962ab0d5c994` |
| `video897/rtmw/checkpoint/v897_face_mesh.csv` | 3,608 | `8188282a9c693767801221fc465d8901380878d1ec44555d383b015bec3f2ebf` |
| `video897/rtmw/checkpoint/v897_face_blendshapes.csv` | 3,608 | `8188282a…` (same — 0 face detections in 300 frames, headstand) |
| `video897/rtmw/checkpoint/v897_eyes_lips.csv` | 3,608 | `8188282a…` (same reason) |
| `video897/rtmw/checkpoint/v897_hands.csv` | 4,216 | `59926fb5beafdff6cd56234ca2b2f87da0369284e933303f763b14d4fe0e36ad` |
| `video897/rtmw/checkpoint/v897_body_params.csv` | 52,088 | `98a3aecf35b586ab49521319b086467b4a48eb332fc6cc6afd9712b9e1cea345` |
| `video897/rtmw/checkpoint/v897_rtmw_track.json` | 461 | `315f9e29f3779b36b55c39f3cef517c2c8ec42bfe72e1804c0c3ec63d2dfb419` |
| `video897/rtmw/checkpoint/v897_pose_rtmw_raw.json` | 994,887 | `4c584c467856f77bd09b44aa8fcc7067dbaba9bb61e2717edf0c553a7d3ca107` |

### If the pilot fails
- **No CUDA provider in cell 3:** stop, report the `nvidia-smi` + provider output. Do not
  fall back to CPU in Colab (it would be slower than the VM and burn the session).
- **Probe > 2.0 s/f:** stop, report the measured s/f. Do not run the full cell.
  Next step would be DWPose-balanced on GPU (same wrapper, `--mode balanced`) as the
  fast-alternative probe — coordinator to prepare if asked.
- **Session dies mid-run:** the run checkpoints every 30 frames into its out-dir, but the
  out-dir is in the session — download the zip after cell 6, and if the session dies
  before that, re-grant + resume from the last checkpoint inside the downloaded zip
  (or re-run the probe; only 30 frames are at risk at a time if the parent downloads
  the probe zip too — the notebook does not zip the probe output; add that if wanted).
- **pip install fails (e.g. mediapipe wheel missing for Colab's Python):** report the
  Python version (cell 2 prints it) + the pip error; do not guess a fix in the browser.

## 4. Phase 2 — cutover after the pilot passes (same notebook pattern, new package)
Build one notebook per video (same cells, different file list + command). Resume commands
(all `--mode performance --device cuda`, out-dir per video):
- **2504** (4-person, 1,800 frames left — the big one): grant `v2504.mp4` (13,097,196 B)
  + the 3 model files + the 3 scripts + `rtmw/checkpoint-repaired-f171/` (26 files,
  1,932,538 B). Command:
  `python3 track_rtmw.py --vid 2504 --mode performance --device cuda --persons 4 --resume /content/video2504/rtmw/checkpoint-repaired-f171 --max-frames 1971 --out-dir /content/video2504/rtmw_gpu`
  At the CPU rate (22.76 s/f) the remainder is ~11 h; at ~0.5 s/f GPU it is ~15 min.
  **Use the repaired dir, never the torn `checkpoint/` dir.**
- **894** (1,772 frames left): grant `v894.mp4` (9,471,949 B, SHA `fcb2ab622697898c…`)
  + models + scripts + `rtmw/checkpoint/` (1,444,688 B, f300).
  `--vid 894 --mode performance --device cuda --resume /content/video894/rtmw/checkpoint --max-frames 2072 --out-dir /content/video894/rtmw_gpu`
- **507** (23 frames left — finish it on the same session if one is already open):
  grant `v507.mp4` (2,097,249 B, SHA `6f140e00038aa3db…`) + models + scripts +
  `rtmw/checkpoint/` (3,912,037 B, f240).
  `--vid 507 --mode performance --device cuda --resume /content/video507/rtmw/checkpoint --max-frames 263 --out-dir /content/video507/rtmw_gpu`
- After each: same local merge (unzip into the video's `rtmw/`, run `run_rtmw.py` +
  viewer + watch). Then run the thin-track queue on GPU the same way (890 already
  PASS; 895/902/900/898/2110/2112/888/899/904/2503/2111/2113/506 + T1/T2/T3/T4).
- **2505** (new link, download agent spawned by parent): mocap waits for the GPU route —
  once the pilot passes, 2505 goes straight to GPU as a fresh track (no checkpoint).

## 5. "Faster than GPU" — honest verdict
- **No free TPU route fits this stack.** ONNX Runtime's execution providers are CUDA,
  TensorRT, DirectML, CoreML, OpenVINO, ROCm, CPU, QNN — there is **no TPU provider**.
  Colab/Kaggle TPUs run via XLA (TensorFlow/JAX/PyTorch-XLA); running RTMW (ONNX:
  YOLOX-m + RTMW-X-L) on a TPU would need a model port/rewrite, not a config change.
  No other genuinely free GPU tier that fits was verified — Colab T4 (proven twice for
  v151) is the fastest free option; Kaggle T4 x2 is the backup only (throttled to death
  on renders, 7 session deaths — do not use it first).
- **Fastest free option = Colab Tesla T4.** Expected: ~0.3–0.5 s/f for RTMW performance
  mode (to be measured by the probe), i.e. ~20–30× the contended CPU rate.
- One more honest number: the CPU box uncontended did **~2.1 s/f** on 897's first 60
  frames (f30 in 64 s) — contention (4 tracks at once) is what pushed it to 10–23 s/f.
  Even uncontended CPU is ~5× slower than the expected GPU rate, and the box cannot
  stay uncontended (RAM 255 MB free idle, reboots kill jobs).

## 6. What the parent still needs to do (nothing for Jay)
- Launch the Colab pilot (section 3) — browser sign-in + file grants are parent-only.
- Relay to the tracker-upgrade coordinator (716fc458) if it ever resumes: its pilots are
  dead, checkpoints are on disk, the GPU move resumes them — it must not restart any
  of them from frame 0 on CPU.
- After the pilot passes: build/launch the Phase 2 packages (section 4) — the coordinator
  can prepare those notebooks on request.
- Nothing paid was spent or is needed. Colab free tier only, no Pro.
