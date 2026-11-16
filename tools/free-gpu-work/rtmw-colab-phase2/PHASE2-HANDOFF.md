# RTMW Phase 2 — Colab GPU packages READY (2026-11-08)

Built by `build_phase2.py` (generalized from the 897 pilot builder — reuse,
do not hand-write notebooks). All sizes + SHA256 were read from disk at
build time and are embedded in each notebook's verify cell.

## Packages (in ~/workspace/free-gpu-work/rtmw-colab-phase2/)

| Video | Notebook | Persons | Resume | Total | Left | Files | Batch size | CPU baseline |
|---|---|---|---|---|---|---|---|---|
| 2504 group | colab_rtmw_2504.ipynb | 4 | f171 repaired | 1971 | 1800 | 33 | 26,996,610 B | 22.76 s/f |
| 894 | colab_rtmw_894.ipynb | 1 | f300 | 2072 | 1772 | 15 | 22,883,513 B | 14.99 s/f |
| 507 | colab_rtmw_507.ipynb | 1 | f240 | 263 | 23 | 15 | 17,976,162 B | 18.26 s/f |

Pass bar for every probe: **<= 2.0 s/f** (897 pilot measured 0.142 s/f on the
same free T4). If a probe is slower, STOP after the probe cell and report.

## Per-video details

### 2504 — group track (4 women + frog, 65.8 s, one take)
- Resume: `video2504/rtmw/checkpoint-repaired-f171/` (frames 0–170, all 24
  per-person CSVs at 172 lines = 171 rows; track json frames 171).
  **NEVER** the torn dir `checkpoint-torn-20261108/` or the f210 log number.
- Video: v2504.mp4, 13,097,196 B, SHA256
  `a94b0874cfdfe554db4840f67d30f223c38d992658f22664acae1d1fe7a9e590`,
  720x1280, 30 fps, 1971 frames.
- Command: `track_rtmw.py --vid 2504 --mode performance --device cuda
  --persons 4 --resume /content/video2504/rtmw/checkpoint-repaired-f171
  --max-frames 1971 --out-dir /content/video2504/rtmw_gpu`
- Probe: 30 frames (171–200). Full: 1800 frames, ~5–15 min at pilot rate.
- Grant: 33 files in ONE batch (~27.0 MB — bigger than the pilot's 18.7 MB
  batch but under the ~80 MB proven batch limit).
- Note: repaired track json lists identity_swaps at frames 87, 121–123, 178
  (in the existing track, diagnostic only); resume restores per-person
  identity anchors. After the track: run `run2504_four.py` → overlay →
  viewer → verdict (the multi-person driver step is still owed).
- Output zip: `rtmw_2504_gpu.zip` (video2504/rtmw_gpu, 26 files: 6 kinds x
  4 persons + raw json + track json).

### 894 — thin track, 69.1 s
- Resume: `video894/rtmw/checkpoint/` (f300/2072, all 6 CSVs at 301 lines;
  track json frames 300, P1 300/300, 14.991 s/f CPU).
- Video: v894.mp4, 9,471,949 B, SHA256
  `fcb2ab622697898c2c895b9096fafc70675032626d8b5a87c63c7f84b7847733`,
  720x1280, 30 fps, 2072 frames.
- Command: `track_rtmw.py --vid 894 --mode performance --device cuda
  --resume /content/video894/rtmw/checkpoint --max-frames 2072
  --out-dir /content/video894/rtmw_gpu`
- Probe: 30 frames (300–329). Full: 1772 frames.
- Grant: 15 files, 22,883,513 B. Output zip: `rtmw_894_gpu.zip`.

### 507 — 23 frames left, 8.8 s
- Resume: `video507/rtmw/checkpoint/` (f240/263, all 6 CSVs at 241 lines;
  track json frames 240, P1 240/240, face 235, 18.256 s/f CPU).
- Video: v507.mp4, 2,097,249 B, SHA256
  `6f140e00038aa3dbaa41b14d466d92a595fd202446d461fa5e02223a0b2a65bc`,
  1440x2560, 30 fps, 263 frames.
- **Special case: only 23 frames are left, so the probe cell IS the full
  remainder** (f240–262). There is no separate full-remainder cell; the
  notebook's cell 5 is a no-op pointer to the download cell.
- Command: `track_rtmw.py --vid 507 --mode performance --device cuda
  --resume /content/video507/rtmw/checkpoint --max-frames 263
  --out-dir /content/video507/rtmw_gpu_probe`
- Grant: 15 files, 17,976,162 B. Output zip: `rtmw_507_gpu.zip`
  (zips video507/rtmw_gpu_probe).

## Shared files (identical to the pilot — SHAs unchanged)
- Scripts: track_rtmw.py 39,249 B `e30bb742…`, tracklib_v2.py 24,851 B
  `61f33d45…`, mocap_pipeline.py 75,538 B `ceceaac5…`
- Models: face_landmarker.task 3,758,596 B `64184e22…`,
  hand_landmarker.task 7,819,105 B `fbc2a300…`,
  selfie_segmenter.tflite 249,537 B `191ac952…`
- Full per-file size+SHA tables live inside each notebook's arrange cell
  (NEED + CK dicts) and in `phase2_summary.json`.

## Launch notes for the parent
- Do NOT launch any browser task from this package — notebooks + handoff
  only, parent launches.
- The pilot Colab session (tab t1) was still connected when the pilot
  finished; if that runtime is still alive, the install cell is
  idempotent and the same session can run Phase 2 back-to-back. If it is
  a fresh runtime, run all 7 cells in order.
- Suggested order: 2504 first (biggest, longest CPU debt), then 894, then
  507 (23 frames — finish it on the same session if it is still open).
- After each zip lands: unzip into `video<vid>/rtmw_gpu/` (897 pattern),
  verify all CSVs at full row counts, then copy the GPU CSVs into
  `video<vid>/rtmw/` for the driver run — move the old CPU stage outputs
  aside first (897: `rtmw/cpu60f_backup/`), NEVER overwrite a checkpoint
  dir. Then run `run_rtmw.py` + viewer + watched verdict exactly as done
  for 897. For 2504 the driver expects the per-person files in `rtmw/`
  root and renames them to the `_P1_` form itself.
- 897 result (same session): gate PASS, overlay
  `video897/rtmw/v897_overlay_v2.mp4` — see ROLLOUT-897-RTMW-2026-11-08.md.
