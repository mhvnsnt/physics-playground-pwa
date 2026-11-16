# Colab video route — Stable Video Diffusion clips on free Colab GPU

## What this is

A Colab notebook that turns a still picture into a short moving clip with
**Stable Video Diffusion XT (SVD)**, an image-to-video model, on Colab's free
T4 GPU. Jay asked for VIDEOS, not still pictures (2026-11-05) — the SDXL
picture route is done and proven; this is the video route next to it.

- Notebook: `colab_sdxl_video.ipynb` (built by `build_colab_sdxl_video.py`)
- Model: **stabilityai/stable-video-diffusion-img2vid-xt** — UNet fp16
  (3.05 GB) + image encoder fp16 (1.26 GB) + VAE fp16 (0.20 GB), ~4.5 GB
  total download with `variant='fp16'`
- Licence: **Stability AI Community License** (free for research and
  non-commercial use; Jay's private project qualifies — see LICENSE.md on
  the repo, last updated 2024-07-05)
- Output: **25 frames at 576x1024, 7 fps = ~3.6 seconds per clip**, H.264 mp4
- Private, adult-only, non-commercial use — same rules as the rest of this
  project.

## Why this model (verified, not guessed)

Checked 2026-11-05 via the Hugging Face API (`gated` field) + repo tree
sizes + an anonymous GET on the fp16 UNet (follows the CDN redirect, returns
206, no login, no token):

| Model | Gated? | Download (diffusers) | Fits T4 16 GB? | Verdict |
|---|---|---|---|---|
| **stabilityai/stable-video-diffusion-img2vid-xt** | **No** | ~4.5 GB fp16 | Yes (~8–12 GB VRAM) | **PICKED** — image-to-video, diffusers-native, 25 frames, the classic tool for bringing a portrait to life (blink, head sway) |
| Wan-AI/Wan2.1-I2V-14B-720P | No | ~28 GB fp16 | No (14B) | Runner-up on quality, OUT on VRAM. Note: there is NO Wan 2.1 I2V 1.3B — the 1.3B is text-to-video only |
| Lightricks/LTX-Video | No | ~28 GB (T5-XXL text encoder ~19 GB) | No, not cleanly | OUT — needs CPU offload for the text encoder; standalone 2B file needs the official LTX repo, not diffusers |
| zai-org/CogVideoX-2b | (moved from THUDM) | ~14 GB | Tight | OUT — text-to-video only in diffusers, no image-to-video |
| Wan-AI/Wan2.1-T2V-1.3B-Diffusers | No | ~29 GB (text encoder 22.7 GB) | No, too tight | OUT — text-to-video only, and the text encoder alone eats the card |
| guoyww/animatediff-motion-adapter-v1-5-2 | No | small | Yes | OUT — SD 1.5-era, 512 px, 16 frames, needs a base model + adapter; lower quality, more moving parts |

- The SVD repo is a complete diffusers-format model (model_index.json,
  scheduler, UNet/VAE/image-encoder fp16 + fp32), so
  `StableVideoDiffusionPipeline.from_pretrained` loads it with no extra
  files and no token.
- The brief said SVD "IS gated" — the API now says `gated: False` and the
  anonymous file fetch works. That assumption was outdated; the check above
  is what counts.

## How to run it (parent: browser task)

Grant TWO files to the browser task:

1. `colab_sdxl_video.ipynb` (11 KB — small, no chunking needed)
2. `sdxl-test/ultra-realistic-close-up-portrait-of-a-b_seed42_1024x1024.png`
   (the test picture from the image route, 1024x1024)

Then in the browser task:

1. Open Google Colab, sign in as **Mars FMMG** via the browser's Google
   sign-in flow (never a password in chat).
2. Upload `colab_sdxl_video.ipynb`.
3. **Runtime > Change runtime type > T4 GPU** (free tier).
4. Upload the portrait PNG to Colab as **`input_portrait.png`** (Files pane,
   left side — the notebook looks for exactly that name in `/content`).
5. Run cells top to bottom:
   - Cell 1 (GPU check) must print a GPU name + free VRAM before going on.
   - Cell 2 installs pinned tools (~1 min).
   - Cell 3 loads the model — first run downloads ~4.5 GB (a few minutes).
   - Cell 4 makes the first test clip (the close-up portrait, subtle head
     movement / blink, ~3.6 s) and plays it in the notebook.
   - Cell 5 is **Your clip** — change INPUT_IMAGE / MOTION / SEED, run again.
   - Cell 6 zips + downloads all clips.
   - Cell 7 wipes the model + clips + input picture off Colab (run AFTER
     downloading).
6. Save the downloaded zip to `~/workspace/free-gpu-work/sdxl-video-test/`
   and verify with `ffprobe` + by watching the clip before showing Jay
   anything. **Do NOT run "Run all"** — run cells one at a time (the image
   job's first pass ran "Run all" and the clean-up cell fired before the
   download was confirmed; it was recovered by re-running, but don't repeat
   it).
7. If Colab asks for phone verification or payment, **STOP** — do not pay.
   If the session cuts (idle ~90 min), re-upload and re-run; the model
   re-downloads from cache.

**What proves it worked:** the test clip plays in the notebook, the
downloaded zip contains a real mp4 (ffprobe shows 25 frames, 576x1024,
H.264, ~3.6 s), and the clip visibly moves when watched — a clip Jay can
see is the deliverable, not a log line.

## Validation done here (2026-11-05)

- Notebook JSON valid; `nbformat.validate` OK; 7 code cells + 1 markdown
  how-to cell; every code cell is a real `code` cell (the old all-markdown
  bug is NOT present); cell ids present.
- `py_compile` clean on every code cell's source (builder enforces it).
- CPU smoke test of the non-model code, run against the REAL test pictures:
  `slug()` 4/4 OK; `crop_9x16()` on the 1024x1024 close-up AND the 768x1024
  full-body portrait both give exactly 576x1024; output filename under 255
  chars, ends `.mp4`.
- NOT runnable locally: anything needing torch/CUDA or the model itself
  (GPU check, pip install, model load, generation, `export_to_video` —
  imageio is not installed on this VM and torch isn't either). This VM has
  no GPU and the 4.5 GB model was not downloaded here — first real run is
  on Colab.
- Pinned versions verified to exist on PyPI: diffusers==0.35.2,
  transformers==4.57.1, accelerate==1.10.1, safetensors==0.6.2,
  imageio==2.37.0, imageio-ffmpeg==0.6.0 (latest on PyPI at check time:
  diffusers 0.42.1 / imageio 2.38.1 / imageio-ffmpeg 0.8.1 — pins stay on
  the tested late-2025 set on purpose, same as the image notebook).
- SVD pipeline file confirmed present in diffusers v0.35.2
  (`pipelines/stable_video_diffusion/pipeline_stable_video_diffusion.py`).

## Honest limits

- **Each clip is SHORT — about 3.6 seconds, 576x1024.** That is what this
  kind of model does: it animates a still (a blink, a head turn, a sway).
  It does not film a whole scene, and the motion is gentle — it will not
  do a full dance or a long act.
- **The Blender render route is still the best quality for Jay's actual
  characters.** Real models (Adri, Kimiko), real tracked motion, full
  scenes, on the same free Colab GPU. This AI-video route is for quick
  generations from pictures — fast and easy, but a different league from a
  real render.
- **No text prompt.** SVD is image-to-video only: the motion comes from the
  picture itself plus the motion number (127 normal, 180 livelier, 40
  calmer, 255 wildest). Text-to-video is a different model (Wan 2.1 T2V
  1.3B) and is NOT in this notebook — its text encoder alone is 22.7 GB.
- **Out of the box this animates generic people.** It will NOT be Kimiko's
  or Adri's exact face or body. Exact likeness needs a LoRA trained on
  renders of her — that is **phase 2, a separate job** (train on Blender
  renders of the model, SDXL LoRA trainer on the same free Colab GPU).
  Do NOT start it here; name it when Jay asks.
- If a clip runs out of memory: `decode_chunk_size=4` (slower) or
  `num_frames=14` (~2 s) — both noted in the notebook. There is also a
  commented `enable_model_cpu_offload()` fallback in the load cell.
- The notebook runs with no safety checker (private adult use, Jay's
  project). Nothing in it is shared, published, or sent anywhere else.
