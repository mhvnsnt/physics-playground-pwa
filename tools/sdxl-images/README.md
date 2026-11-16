# sdxl-images — make pictures (and edit them) with Stable Diffusion on a free GPU

Two Colab notebooks that draw pictures — and edit pictures you upload —
with **RealVisXL V5.0**, a realistic-photo style AI image model, on
Colab's free T4 GPU. Private, adult-only, non-commercial use — same
rules as the rest of this project. Nothing here is shared, published,
or sent anywhere else.

## The two notebooks

| Notebook | What it does | Built by |
|---|---|---|
| `colab_sdxl_images.ipynb` | Draws a picture from words (text-to-image) | `build_colab_sdxl_images.py` |
| `colab_sdxl_edit.ipynb` | Edits a picture you upload (image-to-image) | `build_colab_sdxl_edit.py` |

Both notebooks are **generated from their builder scripts** — edit the
builder, run `python3 build_colab_sdxl_*.py`, and the notebook is
rewritten + validated (JSON parses, `nbformat.validate` OK, every code
cell compiles). Never hand-edit the `.ipynb` and leave the builder
stale.

## The model

- **Checkpoint: SG161222/RealVisXL_V5.0** — `RealVisXL_V5.0_fp16.safetensors`
  (diffusers format, ~6.9 GB fp16), verified ungated on Hugging Face
  (`gated=False`, no login, no token), 1,272,931 downloads at check time.
- **Licence: CreativeML Open RAIL++-M.**
- RealVisXL V5.0 is a portrait specialist: the most natural-looking
  faces of the SDXL fine-tunes checked, analog-film look, best for people.
  It pulls hard toward photorealism whatever the prompt says — it will
  not do stylised/painterly output. That is the trade for its realism.
- Both notebooks run with `safety_checker=None` (private adult use).
- Fallbacks checked 2026-11-05: RunDiffusion/Juggernaut-XL-v9 (runner-up,
  great all-rounder, less portrait-specialised) and
  stabilityai/stable-diffusion-xl-base-1.0 (official base, noticeably
  less photoreal). Use them only if RealVisXL ever breaks.

## How it works — the exact method

1. A **browser task** opens Google Colab and signs in as **Mars FMMG**
   via the browser's Google sign-in flow. **Never a password in chat** —
   the sign-in happens on the browser's secure page, and any code goes
   through the approval card.
2. The notebook file is uploaded (9–12 KB — small, no chunking needed).
3. **Runtime > Change runtime type > T4 GPU** (free tier). **No paid
   runtime, no phone verification, no payment** — if Colab asks for
   any of those, STOP and report it.
4. Run the cells **one at a time, top to bottom. Never "Run all."**
   - Cell 1 (GPU check) must print a GPU name + free VRAM before going on.
   - Cell 2 installs pinned tools (~1 min): diffusers==0.35.2,
     transformers==4.57.1, accelerate==1.10.1, safetensors==0.6.2.
   - Cell 3 loads the model — first run downloads ~7 GB (a few minutes).
   - Cell 4 (images) makes the first test picture / (edit) uploads the
     picture to edit and shows it.
   - Cell 5 is **Your picture / Your edit** — change PROMPT / SEED /
     STRENGTH, run again as many times as you like.
   - Cell 6 downloads the pictures.
   - Cell 7 wipes the model + pictures off Colab (run AFTER downloading).
5. Save the downloads to `~/workspace/free-gpu-work/sdxl-test/` (or
   `sdxl-nsfw-test/`) and verify with `file` / image size before
   showing anything to Jay.
6. If the session cuts (idle ~90 min), re-upload and re-run; the model
   re-downloads from cache.

**What proves it worked:** the picture displays in the notebook, the
downloaded file opens as a real image (check size + dimensions), and
Jay can see it. A log line is not the deliverable.

## The download rule — learned the hard way

**Download-verify-before-cleanup. Always.**

2026-11-05, first NSFW run: both pictures were generated and viewed in
Colab, the zip download was triggered — and **never landed on this
machine**. The browser's download-capture came back "unknown", the
cleanup cell ran anyway, and Colab deleted both pictures. They were
lost and had to be regenerated (same seeds → same pictures).

So both notebooks now follow this rule, and the **edit notebook
enforces it in code**:

- The download cell downloads the picture **twice** (the PNG on its
  own + a zip of everything as backup) and prints every file with its
  size, then asks the operator to type `YES` **only after seeing the
  file on this machine**.
- The cleanup cell **refuses to run** until `DOWNLOAD_CONFIRMED` is
  `True` — it raises `SystemExit` otherwise. It never deletes anything
  on an unconfirmed download.
- The operator checks the download landed (Downloads folder / the
  `browser_downloads` session dir) before typing YES. Never type YES
  from memory.

## Pictures this pipeline actually made (reproduce them exactly)

Same seed + same model + same words = the same picture. All runs used
30 steps, guidance 6.0, and this negative prompt:

> `worst quality, low quality, illustration, 3d, 2d, painting, cartoons, sketch, blurry, deformed, bad anatomy`

| Picture | Prompt | Seed | Size | Time | File (on disk, not in repo) |
|---|---|---|---|---|---|
| SFW test portrait 1 | `ultra realistic close-up portrait of a beautiful adult woman with long dark hair, soft natural window light, photorealistic, 85mm lens, shallow depth of field` | 42 | 1024×1024 | 26 s | `sdxl-test/ultra-realistic-close-up-portrait-of-a-b_seed42_1024x1024.png` — 1,227,136 B, SHA-256 `c53ccd36…` |
| SFW test portrait 2 | `ultra realistic full-body portrait of a beautiful adult woman standing in a bright plain room, soft daylight, photorealistic` | 7 | 768×1024 | 20 s | `sdxl-test/ultra-realistic-full-body-portrait-of-a-_seed7_768x1024.png` — 769,374 B, SHA-256 `48c908a9…` |
| NSFW portrait | `ultra realistic nude portrait of a beautiful curvy adult woman, bare breasts, soft natural window light, photorealistic, detailed skin texture` | 123 | 1024×1024 | 30 s (run 1) / 34 s (run 2) | `sdxl-nsfw-test/nude_portrait_seed123_1024x1024.png` — 1,296,106 B, SHA-256 `fd0d7b78…` |
| NSFW full-body | `ultra realistic full-body nude portrait of a thick curvy adult woman, sensual pose lying on a bed, bare skin, soft warm light, photorealistic` | 456 | 768×1024 | 22 s (run 1) / 25 s (run 2) | `sdxl-nsfw-test/nude_fullbody_seed456_768x1024.png` — 1,038,024 B, SHA-256 `2d3468b9…` |

Full SHA-256s, run timings, and the lost-download story are in
`TEST-LOG.md` in this directory. **Generated pictures are NOT in the
repo** — notebooks + scripts + docs only. The PNGs stay on this machine.

## The edit version — how to use it

`colab_sdxl_edit.ipynb` uses `StableDiffusionXLImg2ImgPipeline` with
the same checkpoint, same pinned versions, same free T4.

1. Run cells 1–3 (GPU check → install → load model).
2. Cell 4: upload the picture to edit (PNG or JPG). It is resized so
   the long side is at most 1024 px and both sides are multiples of 8
   (SDXL's requirement), then shown so you can check it is the right one.
3. Cell 5 — **Your edit**. Change these three at the top of the cell:
   - `EDIT_PROMPT` — describe the change in words, e.g.
     `same woman, soft golden-hour light, photorealistic`.
     (Default: `same woman, soft golden-hour light, photorealistic`.)
   - `EDIT_SEED` — same prompt + seed + strength = same edit.
     Change the seed for a new version. (Default: 123.)
   - `EDIT_STRENGTH` — how much the picture changes:
     `0.3` = light touch (same pose, small changes),
     `0.6` = clear change (default),
     `0.8` = near-redraw (the original barely survives).
   The cell shows your picture next to the edited one, then the edited
   picture on its own. Run it again with a new seed or strength for
   more versions.
4. Cell 6: downloads the edited PNG + a zip, then asks for the YES
   confirmation (see the download rule above).
5. Cell 7: cleanup — refuses to run until the download is confirmed.

Edited files are named
`edited_<prompt-slug>_seed<seed>_s<strength>_<WxH>.png`
(e.g. `edited_same-woman-soft-golden-hour-light_seed123_s0p6_768x1024.png`).

## Honest limits

- **Out of the box this makes generic people.** It will NOT be
  Kimiko's or Adri's exact face. Exact likeness needs a LoRA trained
  on renders of her — that is **phase 2, a separate job** (train on
  Blender renders of the model, ~20–50 images, SDXL LoRA trainer on
  the same free Colab GPU). Do NOT start it here; name it when Jay asks.
- **The edit notebook has never run on a GPU yet** (2026-11-06):
  it is structure-validated only (JSON, nbformat, every code cell
  compiles, name-reference check clean). It needs a Colab session
  with a free GPU to prove img2img end to end — see TEST-LOG.md.
- Speed on free Colab T4: ~1–2 min per 1024×1024 picture at 30 steps;
  the first picture is slower (model load, 73–87 s measured).
  768×1024 is faster. SDXL is 1024-native; going much bigger than
  1024 on a T4 risks running out of memory (both notebooks have
  `enable_vae_slicing()` on, and a commented
  `enable_model_cpu_offload()` fallback).
- **Colab's free GPU quota is not guaranteed.** On 2026-11-06 Colab
  refused the free T4 outright ("You cannot currently connect to a
  GPU due to usage limits in Colab") — no stale session, just the
  quota used up. The quota lifts after a period of time; a paid
  runtime is NOT approved. Kaggle is the standing first free GPU for
  Blender renders, but these image notebooks are Colab-shaped; do not
  paste them into Kaggle without adapting the paths.
- Colab can cut the session if left idle ~90 minutes. Download before
  walking away.

## Files

- `colab_sdxl_images.ipynb` — text-to-image notebook (generate).
- `build_colab_sdxl_images.py` — builds + validates it.
- `colab_sdxl_edit.ipynb` — image-to-image notebook (edit).
- `build_colab_sdxl_edit.py` — builds + validates it.
- `README.md` — this file.
- `TEST-LOG.md` — every run with real numbers, including the failures.
