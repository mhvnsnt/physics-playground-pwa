# Free GPU pipeline for Physique Lab — plain-language report

## The problem, in one line
This VM has 7.7 GB RAM and **no GPU**. Cycles renders run out of memory,
Eevee/Workbench fail headless (EGL, no GPU), and many Blender jobs crawling
at once make everything slower. A free cloud GPU fixes the render part —
it does **not** fix phone testing, and it does **not** make Blender
physics run on a phone (those still bake to clips).

## Recommendation: use Kaggle first, Colab second
**1. Kaggle Notebooks — USE FIRST.** Free, no credit card, GPU unlocks
after phone verification. About **30 GPU hours a week** (resets weekly,
sometimes higher with demand), plus 20 TPU hours. Sessions up to **12
hours** (GPU/CPU) / 9 hours (TPU). GPU: one NVIDIA **P100 (16 GB)** or
**two T4s (32 GB combined)**. Machine: 4 CPU cores, **29 GB RAM** (vs
7.7 GB here — this alone fixes most OOM kills), 20 GB saved disk in
`/kaggle/working`. Kaggle sessions keep running when you close the
browser tab (unlike Colab free). Catch: free GPU availability is queued
at busy times; internet is OFF by default in a notebook — turn it on
in Settings or installs fail silently.
**2. Google Colab (free tier) — BACKUP.** Free, no credit card, Google
account sign-in. Usually a **T4 (16 GB)** when available — **not
guaranteed**, free limits are unpublished and "vary over time".
Sessions max **12 hours**, idle disconnect ~90 minutes, background
execution is interrupted when you stop interacting, files vanish when
the session ends (download before timeout). Use Colab when Kaggle is
queued, and for short renders only.

## Other free options — researched 2026-11-03, checked against vendor pages
| Option | Free GPU | Limits | Card? | Verdict for us |
|---|---|---|---|---|
| Lightning AI Studios | T4 16 GB / L4 24 GB | ~15 credits/month (~22 T4 hrs in some reports), free Studio restarts every 4 hrs, credits expire 12 mo | No | Usable backup, worse than Kaggle (4-hr restarts break long renders) |
| Paperspace Gradient (DigitalOcean) | Free M4000 (8 GB) | 6-hr cap on free GPU, 5 GB storage, private notebooks unclear | Unconfirmed | Weak GPU, old card — only if Kaggle+Colab both fail |
| Hugging Face ZeroGPU | Shared H200-class, half-GPU 48 GB | ~5 min/day free, Gradio Spaces only, 60-s functions | No | NOT for Blender — demos only, cannot run a render job |
| Modal (Starter) | Serverless, ~$30/mo free compute credit | Code-first, not a notebook; usage past credit is billed | Card risk | NOT recommended — billing trap, skip |
| AWS SageMaker Studio Lab | T4 16 GB | 4 hrs/session, 4 hrs/day | No | **CLOSED to new signups 2026-07-30** — only existing accounts work. Do NOT plan on it |
| Oracle Cloud free tier / Azure student / RunPod / Vast.ai | Varies | Free trials do NOT give GPU VMs; student credits need student email | Varies | NOT free-GPU routes for this job — paid rentals only after quota |
| Spheron / Lambda / other rentals | H100 etc. | Paid, per-minute/hour | Yes | NOT free — do not buy without Jay |

Bottom line: **only Kaggle and Colab are real free Blender-GPU routes
in 2026.** Everything else is closed, demo-only, too weak, or a
billing trap. Quotas change without notice — re-check the vendor page
on the day you run.

## Privacy rules — STRICT, no exceptions
- Model files are PRIVATE, personal, non-commercial. **Never** into a
  public repo, public dataset, or public notebook.
- Kaggle: notebook set to **Private**, dataset (if used) set to
  **Private**, internet ON only for the Blender download. Colab:
  notebook kept in Jay's own Drive, **never shared by link**.
- Upload ONLY a **working copy** (.blend), never an original download.
- After downloading `render.mp4` + `render_log.json`, run the notebook's
  cleanup cell: it deletes the .blend and frames from the GPU machine.
- If an option cannot be made private, **do not use it for model files**
  — say so plainly and stop. (All options above that are recommended
  CAN be made private; ZeroGPU/Spaces cannot — another reason to skip it.)

## How to run a render (Jay's steps, one-tap / secure flow only)
### Kaggle (first choice)
1. Sign in to Kaggle with Jay's Google account (normal Kaggle sign-in,
   in the browser — Muse never asks for a password in chat, and never
   stores a code). Phone-verify once if GPU is locked (Kaggle asks for
   a phone number for GPU unlock — that is Kaggle's own step).
2. New Notebook → Settings → Accelerator **GPU**, Internet **ON**,
   visibility **Private**.
3. Upload `kaggle_blender_render.ipynb` (or paste its cells), plus
   `gpu_render.py` and `assemble_video.py` and the working-copy
   `job.blend` (rename your working copy to `job.blend` before upload).
4. Run cells top to bottom. Cell 1 must show an NVIDIA GPU in
   `nvidia-smi`. Cell 4's log must say `"device_used": "GPU"` —
   **if it says CPU, it is NOT a GPU render** (the script reports
   honestly and falls back, it never lies about the device).
5. Download `render.mp4` + `render_log.json` from `/kaggle/working`,
   then run the cleanup cell.
### Colab (backup)
Same steps, notebook in Jay's Drive, Runtime → Change runtime type →
GPU (T4). Download BEFORE the session times out — Colab deletes files
at session end. Idle ~90 min kills the session, so start the render
and stay nearby.

## What is already built and tested HERE (not on a GPU)
- `gpu_render.py` — Blender render driver: bright lights + light-grey
  world added if the scene has none, camera added if none, GPU probe
  (CUDA/OptiX/HIP/Metal/ONEAPI) with honest CPU fallback, JSON log.
  Tested locally 2026-11-03 on this VM with a cube scene: rendered
  1 frame, 240×320, Cycles 8 samples, denoised, and correctly logged
  `"device_used": "CPU"` (no GPU here — exactly the honest behaviour
  the GPU run must beat). Blender 5.2.0 LTS.
- `assemble_video.py` — frames → mp4, handles Blender's `####`
  filename quirk (some builds save the literal `####` in the name):
  sorts PNGs, renames to frame_0001… and runs ffmpeg. Tested locally:
  1-frame mp4 produced, 1,621 bytes, ffprobe-clean.
- `kaggle_blender_render.ipynb` / `colab_blender_render.ipynb` —
  valid JSON notebooks, cells: GPU check → Blender 5.2.0 install →
  upload check → GPU render → assemble → cleanup (Kaggle) / download
  reminder (Colab).

## BLOCKER — what still needs a browser + Jay's sign-in (parent must do)
**End-to-end GPU test NOT done.** As a subagent I have no live browser
and cannot sign in to Kaggle/Colab, create accounts in Jay's name, or
enter codes. The pipeline is built and locally validated, but no render
has come back from a real GPU yet, and **I do not claim it works on a
GPU until one does**. Parent steps:
1. Start a browser task with Jay's Kaggle sign-in (one-tap/secure flow;
   Jay approves any code on its card — never ask for a password in chat).
2. Upload a SMALL test first (the cube scene, or a 1-frame Qhala still)
   in a PRIVATE Kaggle notebook, run cells 1–4, and confirm
   `nvidia-smi` shows a GPU and `render_log.json` says `"device_used": "GPU"`.
3. Only then move the real queue below, one job at a time, PRIVATE
   notebook each time, cleanup after each download.

## UPDATE 2026-11-05 — Jay approved the GPU renders; packages are ready

Jay approved (tapped option, ~09:48): Kaggle first, then Colab, then
~10 other free GPU sources, for Adri 143 first, Qhala back second,
Kiriko 143 only after her sign check. Rules stand: private only,
delete the blend from the service after download, no paid tier/card,
real render time reported, never claim a speedup until measured.

**Bug fixed in this pass — the old notebooks would not have run at
all.** `kaggle_blender_render.ipynb` / `colab_blender_render.ipynb`
had ALL cells as `markdown`, so `!nvidia-smi`, the Blender install,
and the render commands would never have executed. All 8 notebooks
now have 6 real `code` cells each (verified by `build_job_notebooks.py`).

Ready now (see `GPU-SOURCES.md` + `KAGGLE-JOB1-HANDOFF.md`):
- `render_lowmem_gpu.py` — GPU twin of the proven face-render script.
- `render_seq_qhala_back_gpu.py` — GPU twin of the Qhala back script.
- Job notebooks: `kaggle_adri143`, `kaggle_qhala_back`,
  `kaggle_kiriko_signcheck` (4 stills, gates the full Kiriko render),
  `kaggle_kiriko143`, `colab_adri143`, `colab_qhala_back` + fixed
  generic templates. `build_job_notebooks.py` regenerates + validates.
- `GPU-SOURCES.md` — 16 sources checked: Kaggle/Colab/Lightning AI/
  Saturn Cloud usable; Paperspace privacy UNVERIFIED (do not upload
  until checked); Modal BLOCKED (payment method required); SageMaker
  Studio Lab CLOSED; Beam credit withdrawn; ZeroGPU demo-only;
  SheepIt + farm trials need Jay's per-file OK.

## First jobs to move to GPU once proven (owed renders queue)
1. **Qhala Pass 2 video** — `qhala_pass2_work.blend`, action
   `QHala_AUTHORED_LIFE_v01`, frames 1–144 step 2 (72 frames),
   480×640, Cycles, 64 samples, denoised, 24 fps, bright, arms fixed
   (never T-pose in motion). Notebook cell 4 already uses this range
   as its example — change `--start/--end` only if the action changes.
2. **Kiriko walk video** — `kiriko_walk.blend`, 33 frames,
   `WALK_RETARGETED_CMU07_01`, Workbench loop failed headless (EGL);
   GPU Cycles or Eevee both allowed — Eevee on GPU is fast, Cycles is
   the quality route. Bright, textured, full figure.
3. **Belly poke v2 (textured, side angle)** — Kiriko deformation
   working copy, SIDE camera (profile, poker + surface + contact
   visible), textured model (never flat/clay again), high quality,
   poke in → contact → deform → withdraw → recoil.
4. **Bare-base proofs** — corrected Qhala full-figure textured Cycles
   reframe + Adri proof PNG (both OOM-killed locally, exit 137).
   Single-frame jobs: `--start N --end N` for one frame each.
5. Then: Adri/Jessy feminine walk v2 videos (full textured, from
   original blends), Daldri animated phone GLB is NOT a render job —
   that stays on Blender export locally, not on the GPU.

## Cost / account summary
- Kaggle: $0, no card, phone verification for GPU. Colab free: $0,
  no card, Google account. **Nothing bought, no account created in
  Jay's name by this job.** Paid upgrades (Colab Pro $9.99/mo, etc.)
  are NOT approved — Jay decides separately if a quota ever runs out.
