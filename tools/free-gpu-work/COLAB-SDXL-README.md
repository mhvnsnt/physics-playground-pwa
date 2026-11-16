# Colab image route — Stable Diffusion pictures on free Colab GPU

## What this is

A Colab notebook that draws pictures with **RealVisXL V5.0**, a realistic-photo
style AI image model, on Colab's free T4 GPU. Jay approved it 2026-11-05:
he wants NSFW generations as good as the avatar tool. This is the route.

- Notebook: `colab_sdxl_images.ipynb` (built by `build_colab_sdxl_images.py`)
- Checkpoint: **SG161222/RealVisXL_V5.0** — `RealVisXL_V5.0_fp16.safetensors`
  (diffusers format, ~6.9 GB fp16)
- Licence: **CreativeML Open RAIL++-M** (`openrail++` on the repo page)
- Private, adult-only, non-commercial use — same rules as the rest of this project.

## Why this checkpoint (verified, not guessed)

Checked 2026-11-05 via the Hugging Face API (`gated` field) + anonymous
HEAD requests (200, no login, no token):

| Checkpoint | Gated? | Downloads | Licence | Verdict |
|---|---|---|---|---|
| **SG161222/RealVisXL_V5.0** | No | 1,272,931 | Open RAIL++ | **PICKED** — portrait specialist, most natural-looking faces, analog-film look, best for people |
| RunDiffusion/Juggernaut-XL-v9 | No | 543,010 (6M+ claimed all-time) | CreativeML Open RAIL-M | Runner-up — most-downloaded SDXL overall, great all-rounder + portraits; less portrait-specialised than RealVisXL; v13 Ragnarok is Civitai-first, not verified on HF |
| stabilityai/stable-diffusion-xl-base-1.0 | No | 4,574,581 | Open RAIL++ | Runner-up — official base, but raw base: noticeably less photoreal than the fine-tunes; fallback if a fine-tune ever breaks |

- The repo is a complete diffusers-format model (model_index.json, scheduler,
  both text encoders, tokenizers, UNet fp16 + fp32, VAE fp16 + fp32), so
  `DiffusionPipeline.from_pretrained` loads it with no extra files.
- RealVisXL V5.0 fixed V4's small-face problem; wants CFG 5–7 on the standard
  build (notebook default: 6.0, 30 steps, 1024×1024).

## How to run it (parent: browser task)

1. Open Google Colab, sign in as **Mars FMMG** via the browser's Google
   sign-in flow (never a password in chat).
2. Upload `colab_sdxl_images.ipynb` (9 KB — small, no chunking needed).
3. **Runtime > Change runtime type > T4 GPU** (free tier).
4. Run cells top to bottom:
   - Cell 1 (GPU check) must print a GPU name + free VRAM before going on.
   - Cell 2 installs pinned tools (~1 min).
   - Cell 3 loads the model — first run downloads ~7 GB (a few minutes).
   - Cell 4 makes the first test picture (plain realistic portrait, SFW) and
     shows it in the notebook.
   - Cell 5 is **Your picture** — change PROMPT / SEED, run again.
   - Cell 6 zips + downloads all pictures.
   - Cell 7 wipes the model + pictures off Colab (run AFTER downloading).
5. Save the downloaded zip to `~/workspace/free-gpu-work/sdxl-test/` and
   verify with `file` / image size before showing Jay anything.
6. If Colab asks for phone verification or payment, **STOP** — do not pay.
   If the session cuts (idle ~90 min), re-upload and re-run; the model
   re-downloads from cache.

**What proves it worked:** the test picture displays in the notebook, the
downloaded zip contains PNGs, and one opens as a real image (check size +
dimensions). A picture Jay can see is the deliverable, not a log line.

## Validation done here (2026-11-05)

- Notebook JSON valid; `nbformat.validate` OK; 7 code cells + 1 markdown
  how-to cell; every code cell is a real `code` cell (the old all-markdown
  bug is NOT present); cell ids present.
- `py_compile` clean on every code cell's source (builder enforces it).
- CPU smoke test of the non-model code: `slug()` filename helper — 3/3 cases
  OK (long prompt truncates to 40 chars, punctuation → dashes, empty → `image`);
  filename length under 255; negative-prompt constant present.
- NOT runnable locally: anything needing torch/CUDA or the model itself
  (GPU check, pip install, model load, generation). This VM has no GPU and
  the 7 GB model was not downloaded here — first real run is on Colab.
- Pinned versions verified to exist on PyPI: diffusers==0.35.2,
  transformers==4.57.1, accelerate==1.10.1, safetensors==0.6.2
  (latest on PyPI at check time: 0.42.1 / 5.22.1 / 1.15.0 / 0.8.0 — pins
  stay on the tested late-2025 set on purpose).

## Honest limits

- **Out of the box this makes generic people.** It will NOT be Kimiko's or
  Adri's exact face. Exact likeness needs a LoRA trained on renders of her —
  that is **phase 2, a separate job** (train on Blender renders of the model,
  ~20–50 images, SDXL LoRA trainer on the same free Colab GPU). Do NOT start
  it here; name it when Jay asks.
- Speed on free Colab T4: ~1–2 min per 1024×1024 picture at 30 steps; the
  first picture is slower (model load). 768×1024 is faster.
- SDXL is 1024-native; going much bigger than 1024 on a T4 risks running
  out of memory (the notebook has `enable_vae_slicing()` on, and a commented
  `enable_model_cpu_offload()` fallback).
- The notebook runs with `safety_checker=None` (private adult use, Jay's
  project). Nothing in it is shared, published, or sent anywhere else.
- RealVisXL pulls hard toward photorealism whatever the prompt says — it
  will not do stylised/painterly output. That is the trade for its realism.
