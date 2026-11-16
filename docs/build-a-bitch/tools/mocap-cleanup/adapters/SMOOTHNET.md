# Adapter — SmoothNet (learned temporal de-jitter) · README pick 4

- **Upstream:** https://github.com/cure-lab/SmoothNet (ECCV 2022,
  Zeng et al.) — pin: upstream `main` @ clone time; record the commit
  in the run log. Licence: MIT (code). Weights: upstream release links.
- **What it is:** a temporal-only fully-connected refinement network
  (window 64) that takes a pose sequence from ANY estimator and returns
  the same sequence de-jittered, having learned real mocap smoothness.
  Works on 2D/3D joint positions and 6D rotations.
- **Consumes:** (T, J, 3) joint positions (our body-solve positions
  assembled per frame) or per-bone 6D rotations.
- **Emits:** same shape, smoothed. Drop-in replacement for the filter
  stage of `cleanup_pipeline.py` — chosen per clip by the bake-off:
  whichever of One Euro / spline / SmoothNet gives the lowest jerk at
  ≥90% amplitude retention wins that clip.
- **Run contract:** CPU-feasible (small MLP). Batch stage on the Kaggle/
  Colab session or locally: `python tools/inference.py --input <seq>
  --pretrained <window64 checkpoint>` per upstream README; wrap I/O in
  our JSON schema, then re-measure with `jitter_metrics.py`.
- **Metric gate:** jerk_rms must beat the One Euro chain on the same
  clip or the clip keeps the One Euro result. No silent swaps.
- **Status:** NOT YET RUN in this tree (adapter + contract landed
  2026-11-09; first bake-off run is the next step, weights fetch is
  part of it).
