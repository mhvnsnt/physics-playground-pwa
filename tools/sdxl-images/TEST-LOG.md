# sdxl-images test log

Real numbers only. A run counts when a picture is on this machine and
opens as a real image — a log line in Colab is not a delivery.

## SFW test run — 2026-11-05 (first real GPU run)

Browser task, Colab free T4, signed in as Mars FMMG. GPU check:
CUDA available, Tesla T4, 15.5 GB free of 15.6 GB VRAM. Install cell:
diffusers 0.35.2, transformers 4.57.1, accelerate 1.10.1,
safetensors 0.6.2. Model load: RealVisXL V5.0.

- Portrait 1, seed 42, 1024×1024, 30 steps, guidance 6.0 — **26 s**.
  Prompt: `ultra realistic close-up portrait of a beautiful adult
  woman with long dark hair, soft natural window light,
  photorealistic, 85mm lens, shallow depth of field`.
  File: `ultra-realistic-close-up-portrait-of-a-b_seed42_1024x1024.png`,
  1,227,136 B, SHA-256
  `c53ccd36ce888168a02e96a34285802b8829cc79a7446e2c3925df210ecbcf71`.
- Portrait 2, seed 7, 768×1024, 30 steps, guidance 6.0 — **20 s**.
  Prompt: `ultra realistic full-body portrait of a beautiful adult
  woman standing in a bright plain room, soft daylight,
  photorealistic`.
  File: `ultra-realistic-full-body-portrait-of-a-_seed7_768x1024.png`,
  769,374 B, SHA-256
  `48c908a904d2c0cbcb8b772013b241b7a5bac686799b0b261b2ffb59d6da42b0`.
- Both viewed in the notebook and confirmed as real photorealistic
  portraits, not errors or blanks. Downloads verified on disk in
  `~/workspace/free-gpu-work/sdxl-test/`. Negative prompt used:
  `worst quality, low quality, illustration, 3d, 2d, painting,
  cartoons, sketch, blurry, deformed, bad anatomy`.
- Jay's verdict: "Those aren't NSFW enough" — which is what the
  NSFW runs below were for.

## NSFW run 1 — 2026-11-05, 22:43–23:05 CST (04:43–05:05 UTC), 21 min — PICTURES LOST

Same notebook, same account, same free T4. Model load: 87 s,
VRAM used 7.1 GB. Cells run one at a time (no "Run all"). Cell 4
ran for definitions only (its final SFW generation call commented
out), so no SFW test picture was made — the zip held only the two
NSFW PNGs.

- Picture 1, seed 123, 1024×1024, 30 steps — **30 s**, 1,265 KB
  in Colab. Prompt: `ultra realistic nude portrait of a beautiful
  curvy adult woman, bare breasts, soft natural window light,
  photorealistic, detailed skin texture`. Viewed inline in Colab:
  real photorealistic nude portrait, bare breasts.
- Picture 2, seed 456, 768×1024, 30 steps — **22 s**, 1,013 KB
  in Colab. Prompt: `ultra realistic full-body nude portrait of a
  thick curvy adult woman, sensual pose lying on a bed, bare skin,
  soft warm light, photorealistic`. Viewed inline in Colab: real
  photorealistic nude full-body portrait lying on a bed.
- **Download FAILED — pictures lost.** The zip cell listed exactly
  those two PNGs and started `files.download`, no error appeared,
  but the download never landed on this machine: no
  `sdxl-nsfw-test/` directory was created, no new browser-download
  session appeared, and a separate download-capture attempt returned
  an unknown outcome. Cleanup (cell 7) then ran and deleted the
  outputs from Colab. Nothing was on disk to show Jay.
- What went wrong along the way: the first runtime disconnected
  during the first model download (UNet stalled at 22%, 1.11G/5.14G),
  then Colab showed "Too many sessions" — a separate
  `colab_sdxl_video.ipynb` session was active on the same account.
  The task terminated the other session, reconnected to a fresh T4,
  reran cells 1–3, and the model downloaded fully (100%, 18/18 files).

## NSFW run 2 — 2026-11-05, 23:05–23:22 CST (05:05–05:22 UTC), 16 min — DELIVERED

Re-run with the SAME prompts and seeds (same seed + same model =
same pictures). Same account, free T4. Install: 32 s. Model load:
73 s, VRAM used 7.1 GB. Cell 4 definitions only, no SFW picture.

- Picture 1, seed 123, 1024×1024, 30 steps, guidance 6.0 — **34 s**.
  Same prompt as run 1. Viewed inline: photorealistic nude
  portrait, bare breasts, window light.
- Picture 2, seed 456, 768×1024, 30 steps, guidance 6.0 — **25 s**.
  Same prompt as run 1. Viewed inline: nude woman lying on a bed,
  bare skin, warm light.
- **Downloads CONFIRMED on this machine BEFORE cleanup** (the step
  that failed in run 1): `output.zip`, 2,335,148 B, plus both PNGs
  downloaded individually via the Colab Files pane.
  - `nude_portrait_seed123_1024x1024.png` — 1,296,106 B, SHA-256
    `fd0d7b78d8eb82a8ddaabcfe178e439fd29a3d6737c979d38fb3c6678d7e7352`
  - `nude_fullbody_seed456_768x1024.png` — 1,038,024 B, SHA-256
    `2d3468b98b24b3bb3904d5ada6a873c6f415b534822743f55feec4f5d9f5330a`
  - Both saved to `~/workspace/free-gpu-work/sdxl-nsfw-test/` and
    viewed from disk by the parent before being shown to Jay.
- Cleanup (cell 7) ran after the downloads were confirmed: output
  dir gone, output zip gone, model cache gone — all True.
- One issue, resolved: the first connection attempt failed with
  "Too many sessions are running simultaneously" — a stale session
  from run 1. Terminated via Manage sessions, reconnected, run
  proceeded normally.

## Colab free-GPU quota block — 2026-11-06, ~00:36 CST

A new browser task tried to start the Colab GPU render for the
Kimiko v151 video (different notebook, same account). Colab refused
the free T4: "Cannot connect to a GPU backend — You cannot
currently connect to a GPU due to usage limits in Colab. To get
more access to GPUs, consider purchasing Colab compute units with
Pay As You Go." The Active sessions list was empty — no stale
session to terminate, so this is a quota block, not a session
conflict. Retried once, same refusal. No paid runtime was selected
(not approved). **Consequence for this pipeline: no image or edit
run can start on Colab until the free quota lifts** (Colab usage
limits typically lift after a period of time; the exact reset time
is not published). Nothing was uploaded, nothing was rendered,
nothing was charged.

## Edit notebook (img2img) — structure-validated only, NO GPU run yet

`colab_sdxl_edit.ipynb` + `build_colab_sdxl_edit.py` were built
2026-11-06 (see README.md for the design). Validation done here:

- Builder runs clean: notebook written, `nbformat.validate` OK,
  7 code cells + 1 markdown how-to cell, every code cell compiles.
- `py_compile` clean on both builders.
- Name-reference check (AST, cells in order): every name loaded in
  the edit notebook — and in the images notebook — is defined in an
  earlier-or-current cell, a builtin, or a function-local. No
  undefined names in either notebook.
- **NOT run on a GPU.** The Colab free-GPU quota is blocked tonight
  (see above), so img2img end to end — upload → edit → download →
  cleanup — is unproven. The first real run must be observed and
  its numbers added here before the edit notebook is called proven.
  Do not claim a GPU run that did not happen.

## Still owed

- First GPU run of the edit notebook (blocked on the Colab quota
  lifting): one uploaded picture, one edit at strength 0.6, download
  confirmed on disk before cleanup, cleanup verified.
- A LoRA likeness job (phase 2) — only when Jay asks for it.
