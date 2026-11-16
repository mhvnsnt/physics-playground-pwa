# Google Colab free GPU — SECOND fallback, not yet verified

- What it is: Colab's free GPU runtime, second in the free-GPU order
  after Kaggle.
- Licence/cost: free tier only. Colab Pro is NOT approved; no paid GPU
  without Jay.
- Measured: NOT verified in this pass — Kaggle verified first, so Colab
  was not exercised. Do not claim Colab GPU availability.
- Wiring: the same `gpu/render_on_gpu.py` runs in a Colab notebook
  (Blender install + script + frames out), and
  `~/workspace/free-gpu-work/colab_blender_render.ipynb` already exists
  as the notebook shape. The private-file gate from kaggle-gpu.md applies
  identically: Jay's separate OK before any private blend/video upload.
- Blocker (by name): Colab sign-in + GPU availability check — needs a
  browser sign-in only Jay can do, same as Kaggle's was. Not faked.
