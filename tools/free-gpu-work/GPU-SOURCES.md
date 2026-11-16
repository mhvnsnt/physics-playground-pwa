# Free GPU sources — verified 2026-11-05 (secondary sources; re-check at signup)

Jay approved Kaggle first, then Colab, then ~10 other free GPU sources
(2026-11-05). Standing rules: private notebooks/sessions only, blend
deleted from the service after the video is downloaded, NO paid tier,
NO credit card, NO payment method on file without Jay's separate
approval. Quotas change without notice — the number next to each source
is what secondary sources reported on 2026-11-05, not a promise.

## Order to try

| # | Source | Free GPU | Terms (as reported 2026-11-05) | Card? | Private? | Verdict |
|---|--------|----------|-------------------------------|-------|----------|---------|
| 1 | **Kaggle Notebooks** | 2x T4 (16 GB ea) or P100 | ~30 GPU-hrs/week, 12 h sessions, internet OFF by default (turn ON) | No (phone verify for GPU) | Yes — private notebook | **USE FIRST — verified working 2026-11-04** (Google sign-in Mars FMMG, 2x T4, torch CUDA True, ~17 h quota left at test) |
| 2 | **Google Colab (free)** | T4 (varies, not guaranteed) | 12 h sessions, idle disconnect ~90 min, quota unpublished / variable | No | Yes — own Drive, never shared | **Backup** — short renders only, download before session ends |
| 3 | **Lightning AI Studios** | T4 / L4 / A100 / H200 | 15 credits/mo (~22 T4 hrs; marketing says "up to 80 hrs" — use the per-GPU table, not the headline), 1 free Studio, restart every 4 h, persistent storage | No (phone verify for credits) | Yes — private workspace | **Backup #3** — best of the rest; 4-h restarts break long renders, so chunk jobs |
| 4 | **Saturn Cloud (free)** | T4 | ~30 hrs/mo free (some sources say 10 GPU hrs/mo — CONFLICTING, verify at signup), hosted Jupyter | No | Yes — private account | **Backup #4** — verify the quota number on the account page before planning on it |
| 5 | **Paperspace Gradient (free)** | M4000 (8 GB, 2015 card) | 6 h sessions, 5 GB storage, restarts allowed | Not stated | **CONFLICTING — DO NOT USE for private blends until checked.** DigitalOcean pricing docs say free GPU is for notebooks in private workspaces; other sources say free notebooks are PUBLIC and private needs Pro/Growth. Check the actual workspace in the browser first. | Hold — privacy unverified |
| 6 | **Modal (Starter)** | T4–H100, per-second | $30/mo compute credit, recurring | **Payment method REQUIRED on file** (billing docs: "you must have a payment method on file in order to use Modal") | Yes | **BLOCKED** — needs Jay's separate approval to put a payment method on file. Do not use. |
| 7 | **Intel Tiber AI Cloud** | Gaudi / Data Center GPU Max | Free, batch/queued sessions | No | Yes | Low value — NOT CUDA, so Blender Cycles GPU cannot use it; CPU render only. |
| 8 | **Lambda (1-hr trial)** | A10 (24 GB) | 1 hour, one-time | Unverified | Unverified | Possible for ONE short render; verify card + privacy at signup before any upload. |
| 9 | **OVHcloud trial** | GPU-capable per official pages | $200 one-time credit | Unverified | Unverified | Verify card + privacy at signup before any upload. |
| 10 | **Hugging Face ZeroGPU** | Shared H200-class | ~5 min/day free, Gradio Spaces only, 60-s functions | No | No (public Spaces) | **NOT for Blender** — demos only, cannot run a render job. |
| 11 | **AWS SageMaker Studio Lab** | T4 | Was free, no card | No | Yes | **CLOSED to new signups 2026-07-30.** Dead. |
| 12 | **Beam** | RTX 4090–H100 | $30/mo credit | — | — | **WITHDRAWN Sept 2026.** Dead. |
| 13 | **RunPod / Vast.ai** | Any (paid) | No free tier; paid per hour/minute | Yes | — | **NOT free.** Excluded. |
| 14 | **Thunder Compute** | A6000 / L40 | $20 student grant | No | — | US students only — not applicable. |
| 15 | **SheepIt Render Farm** | Community Blender farm | Free, points-based (earn by rendering others' jobs) | No | **PUBLIC by design** | **BLOCKED by standing rule** — private files OFF public rendering unless Jay approves a file BY NAME. Needs his per-file OK. |
| 16 | **Commercial farm trials** (Super Renders Farm $25, RebusFarm ~$29, GarageFarm $25, Fox $25) | RTX-class GPU | One-time trial credits, Blender supported | Some no-card | **Third-party farm** | **DO NOT USE without Jay's per-file OK** — uploading a private adult blend to a commercial farm is a privacy exposure; check their privacy terms first. |

## What this means for the queue

- Adri 143 + Qhala back + Kiriko sign check + Kiriko 143: Kaggle first
  (notebooks built, see below). If Kaggle queues, Colab next.
- If both are out, Lightning AI is the next real option (phone verify
  is Jay's step, in the browser). Saturn Cloud after that.
- Everything else on the list is either blocked, dead, demo-only, or
  needs a fresh approval / privacy check — say so plainly, do not
  quietly use it.

## Job packages (this dir)

- `render_lowmem_gpu.py` — GPU twin of the proven local face-render
  script (same stripping/lighting/camera, Cycles GPU probe, JSON log).
- `render_seq_qhala_back_gpu.py` — GPU twin of the Qhala back script
  (same scene/camera, 480x640, 32 samples, JSON log).
- `kaggle_adri143.ipynb` / `kaggle_qhala_back.ipynb` /
  `kaggle_kiriko_signcheck.ipynb` / `kaggle_kiriko143.ipynb` —
  job notebooks, Kaggle paths. `colab_adri143.ipynb` /
  `colab_qhala_back.ipynb` — Colab backups.
- `kaggle_blender_render.ipynb` / `colab_blender_render.ipynb` —
  generic templates (Adri job as the worked example).
- `build_job_notebooks.py` — regenerates all 8 notebooks. Run it after
  any edit; it validates code-cell counts (every runnable cell must be
  `code`, never `markdown` — the old notebooks' bug).
- `assemble_video.py` — frames -> mp4 (unchanged, proven).
- `KAGGLE-JOB1-HANDOFF.md` — exact browser steps for the parent to run
  job 1 (Adri 143) on Kaggle.

## Bug fixed 2026-11-05 (record it, don't repeat it)

The old `kaggle_blender_render.ipynb` / `colab_blender_render.ipynb`
had ALL cells as `markdown` — `!nvidia-smi`, `!wget`, render commands
and all. In Jupyter/Kaggle, markdown cells never execute, so those
notebooks would have done NOTHING if pasted and run. All 8 notebooks
now have 6 real `code` cells each (verified by the builder). Any
future notebook must pass the same check: runnable cells are `code`.
