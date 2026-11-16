# Kaggle free GPU — VERIFIED, with a private-file gate

- What it is: Kaggle's free GPU notebooks — first in the free-GPU order
  (Kaggle first, Colab second, Colab Pro NOT approved, no paid GPU
  without Jay).
- Licence/cost: free tier only. No purchase, no paid upgrade accepted.
- VERIFIED 2026-11-04 (recorded in MEMORY.md by the parent's browser job):
  signed in via Google as Mars FMMG (Jay said either account was fine),
  GPU = Tesla T4 x2 (~15 GB each), torch CUDA True, weekly quota 30 h
  with ~17 h remaining at test time. Test session was stopped to preserve
  quota. A draft notebook is saved in the free-GPU pipeline.
- GATE (do not cross without Jay): the test uploaded NO private files.
  A real render/tracking job on Kaggle needs Jay's SEPARATE OK before
  any private blend or video is uploaded. Until that OK, GPU scripts
  below are ready-to-run but idle, and local CPU is the fallback.
- Wiring: `gpu/kaggle_gpu_check.py` (probe first — prints GPU/CUDA/disk
  as JSON; the job decides from this, never from an assumption) and
  `gpu/render_on_gpu.py` (Blender script: uses CUDA devices when found,
  prints the device actually used, falls back to CPU otherwise,
  grease-pencil hidden in memory, resume-safe frame skipping).
- Existing pipeline (not re-built here): `~/workspace/free-gpu-work/`
  (kaggle_blender_render.ipynb, colab_blender_render.ipynb, gpu_render.py,
  assemble_video.py).
- Before/after: before = every render ground out on a GPU-less VM and
  died on libEGL/OOM; after = GPU path verified and ready, CPU path
  hardened — but the GPU speedup is NOT claimed measured until a real
  job runs on it (timing then gets recorded against the CPU time).
