# Kaggle Job 1 — Adri 143 face video: exact browser steps for the parent

Job: Adri video 143 face video, first free-GPU render. Jay approved it
2026-11-05 ~09:48 (tapped option) + expanded to Colab and ~10 other
free GPU sources. Kaggle first — already verified (Google sign-in as
Mars FMMG, 2x Tesla T4, ~17 h weekly quota left at test time, draft
notebook kaggle.com/code/marsfmmg/notebooke94930f508).

## Files to upload (all in ~/workspace/free-gpu-work/, plus the blend)

| File (local path) | Upload as | Size | SHA-256 (verify after upload) |
|---|---|---|---|
| `~/workspace/video-mocap/video143/animation/adri/adri_face.blend` | `job.blend` | 263,610,451 B | `e1ca3c6fa5f542dd5979bc639334b40cb9679e8cc16e40f6dd3fa57e67046f11` |
| `~/workspace/free-gpu-work/render_lowmem_gpu.py` | `render_lowmem_gpu.py` | 6,468 B | — (small, check name only) |
| `~/workspace/free-gpu-work/assemble_video.py` | `assemble_video.py` | 2,306 B | — |
| `~/workspace/free-gpu-work/kaggle_adri143.ipynb` | the notebook itself | — | — |

## Steps (browser task, Jay's sign-in via secure flow — never a password in chat)

1. Sign in to Kaggle with Google as **Mars FMMG** (Jay said either
   account was fine; Mars FMMG is the verified one). If Kaggle asks for
   phone verification to unlock the GPU, that is Kaggle's own step and
   Jay's to do — pause here and say so plainly if it appears.
2. New Notebook → Settings → Accelerator **GPU T4**, Internet **ON**
   (the Blender download needs internet), visibility **Private**.
   Double-check Private before uploading anything.
3. Upload the notebook file `kaggle_adri143.ipynb` (or paste its cells
   into a new notebook — same thing). Upload `job.blend`,
   `render_lowmem_gpu.py`, `assemble_video.py` via the Files panel into
   `/kaggle/working/`.
4. Run cells top to bottom, in order. Do not skip cell 1.
   - Cell 1 must show an NVIDIA GPU in `nvidia-smi` (expect Tesla T4).
     If it shows no GPU, STOP — do not run the render as a GPU job.
   - Cell 2 installs Blender 5.2.0 (~2–4 min first run).
   - Cell 3 must show `job.blend` present with size 263,610,451.
     If it shows NOT FOUND, stop and re-upload.
   - Cell 4 renders: 153 frames (every 3rd of 457), 384x384, Cycles,
     24 samples, denoise. Watch `RENDERED f#### SECONDS x.x` lines.
     At the end it prints `GPU_RENDER_LOG` — `device_used` MUST read
     `GPU:CUDA` (or `GPU:OPTIX`). If it reads `CPU`, the render is NOT
     a GPU render: report that honestly, do not claim the speedup.
   - Cell 5 assembles `render.mp4` at 24 fps (~6.4 s) and prints
     ffprobe output. Expect 153 frames, 384x384, H.264.
   - Cell 6 is CLEANUP — run ONLY after downloading.
5. Download `render.mp4` + `render_log.json` from `/kaggle/working/`
   to this machine, into `~/workspace/video-mocap/video143/animation/adri/`
   as `adri_face_test.mp4` + `adri_face_test_render_log.json`.
6. Run cell 6 (cleanup). Verify the deletion line prints and
   `job.blend` is gone from `/kaggle/working/`. Report the deletion.
7. Verify on this machine before calling it done:
   `ffprobe adri_face_test.mp4` (153 frames, 384x384, ~6.4 s) and VIEW
   frames f0001 (neutral), f0368 (jaw-open), f0442/f0445 (pucker),
   f0139 (glance). Tongue stays still — no tongue channel; never fake it.

## Timing (report real numbers, never a claimed speedup)

- Record: wall time of cell 4, `total_seconds` + `seconds_per_frame`
  from render_log.json, and the local CPU comparison (local single
  frame never completed in-window; Qhala lane runs ~33 s/frame at
  480x640 32 samples on local CPU). Report the measured ratio only
  after a real GPU run — do NOT claim 70x or any number before that.

## If Kaggle queues or fails

- Fall back to Colab with `colab_adri143.ipynb` (same job, /content
  paths). Download BEFORE the Colab session ends; idle ~90 min kills it.
- If both are out, next is Lightning AI (needs Jay's phone verify in
  the browser), then Saturn Cloud. See GPU-SOURCES.md — do NOT use
  Modal (payment method required), Paperspace (privacy unverified),
  SheepIt or farm trials (need Jay's per-file OK).

## What is queued after this job (do not start until job 1 is verified)

2. Qhala back view — `kaggle_qhala_back.ipynb`, job.blend =
   v153_qhala.blend (149,908,741 B, SHA-256
   `d69290a17a982d8211e29ba5d4eeb501868bd494adaf55a78d0dbba306703872`),
   frames 1561–1800, 480x640, 32 samples, 30 fps.
3. Kiriko sign check — `kaggle_kiriko_signcheck.ipynb`, job.blend =
   kiriko_face.blend (28,604,725 B, SHA-256
   `e5aef8cbad65cf5b23e4c25d2c06330be4f85178b03671d7b415f1defe737763`),
   4 stills only (frames 1, 368, 443, 140). VIEW the stills before
   anything else: jaw MUST open at 368, lips MUST pucker at 443,
   eyes the right way at 140.
4. Kiriko full 143 — `kaggle_kiriko143.ipynb`, ONLY after the sign
   check passes.
