#!/usr/bin/env python3
"""Build the Colab SDXL video notebook for Physique Lab (free GPU route).

Model: Stable Video Diffusion XT (stabilityai/stable-video-diffusion-img2vid-xt)
— verified ungated (HF API: gated=False; anonymous GET on the fp16 UNet
follows the CDN redirect and returns 206, no login, no token), ~130k
downloads, Stability AI Community License (free for research + non-commercial
use; Jay's private project qualifies). Complete diffusers-format repo
(unet/vae/image-encoder fp16 + scheduler all present), so diffusers loads it
with from_pretrained and no extra files. Image-to-video: 25 frames at
576x1024, 7 fps = ~3.6 s clip. Download (fp16 variant) ~4.5 GB; VRAM
~8-12 GB on a T4, fits the free 16 GB card.

Why SVD over the others (all verified 2026-11-05 via the HF API + tree sizes):
- Wan2.1-I2V-14B-720P: ungated but 14B (~28 GB fp16) — does NOT fit a 16 GB
  T4. There is no Wan 2.1 I2V 1.3B (1.3B is text-to-video only).
- LTX-Video: ungated, but the diffusers format pulls the T5-XXL text encoder
  (~19 GB) — does not fit a T4 cleanly without CPU offload.
- CogVideoX-2b (zai-org): text-to-video only in diffusers, no image-to-video.
- Wan2.1-T2V-1.3B-Diffusers: text-to-video only; text encoder 22.7 GB.
- AnimateDiff: SD 1.5-era, 512 px, 16 frames, needs a base model + adapter —
  lower quality and more moving parts.

Run: python3 build_colab_sdxl_video.py  (writes colab_sdxl_video.ipynb
next to this script). Validates the notebook with nbformat if available,
else json; py_compile-checks every code cell's source.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "colab_sdxl_video.ipynb")


def md(lines, cid):
    return {"cell_type": "markdown", "id": cid, "metadata": {}, "source": lines}


def code(lines, cid):
    return {"cell_type": "code", "id": cid, "metadata": {}, "execution_count": None,
            "outputs": [], "source": lines}


def notebook(cells):
    return {"cells": cells,
            "metadata": {"kernelspec": {"display_name": "Python 3",
                                         "language": "python",
                                         "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


CELLS = [
    md([
        "# Make videos from pictures (free Colab GPU)\n",
        "\n",
        "This notebook turns a still picture into a short moving clip with\n",
        "Stable Video Diffusion (SVD) — an image-to-video model, free to\n",
        "download, no login needed. It animates the picture: a head turn,\n",
        "a blink, a sway — a few seconds of motion, not a full scene.\n",
        "\n",
        "**How to run it (in order, top to bottom):**\n",
        "\n",
        "1. **Runtime > Change runtime type > T4 GPU** (free tier). Run the GPU-check cell\n",
        "   first — it must say a GPU is there before you go on.\n",
        "2. Upload the test picture to Colab as `input_portrait.png` (Files pane,\n",
        "   left side — the close-up portrait from the picture notebook).\n",
        "3. Run the install cell (about 1 minute).\n",
        "4. Run the load cell — it downloads the model (about 4.5 GB, a few minutes\n",
        "   the first time) and loads it onto the GPU.\n",
        "5. Run the test-clip cell — it makes the first clip (~3.6 seconds) and\n",
        "   plays it right here.\n",
        "6. Change the picture or the motion number in the **Your clip** cell to make\n",
        "   your own clips, run it again as many times as you like.\n",
        "7. Run the download cell to save your clips, then the clean-up cell to\n",
        "   wipe the model and clips off Colab when you are done.\n",
        "\n",
        "**Heads up:**\n",
        "\n",
        "- Each clip is SHORT — 25 frames, about 3.6 seconds at 576x1024. That is\n",
        "  what this kind of model does: it brings a still to life, it does not\n",
        "  film a whole scene. Full scenes with the real characters still come\n",
        "  from Blender renders, which is the better route for Adri and Kimiko.\n",
        "- There is no text prompt here — the motion comes from the picture itself\n",
        "  plus the motion number (127 is normal, 180 is livelier, 40 is calmer).\n",
        "- Colab can cut the session if you leave it idle for about 90 minutes.\n",
        "  Download your clips before you walk away.\n",
        "- If Colab asks for phone verification or payment, STOP — do not pay anything.\n",
        "- These clips animate generic people the picture model imagined. They will\n",
        "  NOT look exactly like Adri or Kimiko — that needs a likeness file\n",
        "  trained on renders of her (a separate job, not this notebook).\n",
    ], "howto"),
    code([
        "# 1. Check the GPU is there (run this first).\n",
        "import torch\n",
        "print('CUDA available:', torch.cuda.is_available())\n",
        "if torch.cuda.is_available():\n",
        "    print('GPU:', torch.cuda.get_device_name(0))\n",
        "    free, total = torch.cuda.mem_get_info(0)\n",
        "    print(f'VRAM: {free/1e9:.1f} GB free of {total/1e9:.1f} GB')\n",
        "else:\n",
        "    raise SystemExit('NO GPU — set Runtime > Change runtime type > T4 GPU, then re-run.')\n",
    ], "gpu-check"),
    code([
        "# 2. Install the video tools (pinned versions that work together).\n",
        "# Colab already has torch with CUDA; this adds diffusers + friends.\n",
        "# imageio + imageio-ffmpeg write the mp4 files.\n",
        "import subprocess, sys\n",
        "subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet',\n",
        "                'diffusers==0.35.2', 'transformers==4.57.1',\n",
        "                'accelerate==1.10.1', 'safetensors==0.6.2',\n",
        "                'imageio==2.37.0', 'imageio-ffmpeg==0.6.0'], check=True)\n",
        "import diffusers, transformers, accelerate, safetensors, imageio\n",
        "print('diffusers', diffusers.__version__)\n",
        "print('transformers', transformers.__version__)\n",
        "print('accelerate', accelerate.__version__)\n",
        "print('safetensors', safetensors.__version__)\n",
        "print('imageio', imageio.__version__)\n",
        "# If an import above fails, do Runtime > Restart runtime, then re-run from cell 3.\n",
    ], "install"),
    code([
        "# 3. Load the model (Stable Video Diffusion XT — free, no login, no token).\n",
        "# First run downloads ~4.5 GB (a few minutes). Later runs reuse the cache.\n",
        "import time, torch\n",
        "from diffusers import StableVideoDiffusionPipeline\n",
        "t0 = time.time()\n",
        "pipe = StableVideoDiffusionPipeline.from_pretrained(\n",
        "    'stabilityai/stable-video-diffusion-img2vid-xt',\n",
        "    torch_dtype=torch.float16,\n",
        "    variant='fp16',\n",
        ")\n",
        "pipe.to('cuda')\n",
        "# NOTE (proven 2026-11-05 on free T4): diffusers 0.35.2 has NO VAE-slicing\n",
        "# method on this pipeline (AttributeError) — do not add it back.\n",
        "# CPU offload is REQUIRED, not optional: without it the 25-frame UNet step\n",
        "# OOMs on the 16 GB T4 (model alone uses ~9 GB). Slower (~6 min a clip) but fits.\n",
        "pipe.enable_model_cpu_offload()\n",
        "print(f'Model loaded in {time.time()-t0:.0f} s')\n",
        "print('VRAM used: %.1f GB' % (torch.cuda.memory_allocated(0) / 1e9))\n",
    ], "load-model"),
    code([
        "# 4. Make the first test clip — the close-up portrait, brought to life.\n",
        "# Plain and safe to show: a subtle head movement / blink, ~3.6 seconds.\n",
        "import os, re, time, torch\n",
        "from PIL import Image\n",
        "from diffusers.utils import export_to_video\n",
        "from IPython.display import Video, display\n",
        "OUT_DIR = '/content/output'\n",
        "os.makedirs(OUT_DIR, exist_ok=True)\n",
        "INPUT_IMAGE = '/content/input_portrait.png'  # upload this first (cell 2)\n",
        "\n",
        "def slug(text, n=40):\n",
        "    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')\n",
        "    return s[:n] or 'clip'\n",
        "\n",
        "def crop_9x16(img):\n",
        "    \"\"\"Centre-crop any picture to tall 9:16 (the model's home shape).\"\"\"\n",
        "    w, h = img.size\n",
        "    target = 9 / 16\n",
        "    if w / h > target:  # too wide: trim the sides\n",
        "        nw = int(h * target)\n",
        "        x0 = (w - nw) // 2\n",
        "        return img.crop((x0, 0, x0 + nw, h))\n",
        "    nh = int(w / target)  # too tall: trim top and bottom\n",
        "    y0 = (h - nh) // 2\n",
        "    return img.crop((0, y0, w, y0 + nh))\n",
        "\n",
        "def make_clip(image_path, motion=127, fps=7, num_frames=25, steps=25,\n",
        "              seed=42, name='clip'):\n",
        "    \"\"\"Animate one picture into a short mp4. Returns the file path.\"\"\"\n",
        "    if not os.path.exists(image_path):\n",
        "        raise FileNotFoundError(\n",
        "            f'{image_path} is not here yet — upload the picture to Colab '\n",
        "            f'as input_portrait.png first (Files pane, left side). '\n",
        "            f'Files in /content right now: {sorted(os.listdir(\"/content\"))}')\n",
        "    img = Image.open(image_path).convert('RGB')\n",
        "    img = crop_9x16(img).resize((576, 1024))\n",
        "    gen = torch.Generator('cuda').manual_seed(seed)\n",
        "    t0 = time.time()\n",
        "    frames = pipe(img, num_frames=num_frames, height=1024, width=576,\n",
        "                  num_inference_steps=steps,\n",
        "                  min_guidance_scale=1.0, max_guidance_scale=3.0,\n",
        "                  fps=fps, motion_bucket_id=motion,\n",
        "                  noise_aug_strength=0.02, decode_chunk_size=8,\n",
        "                  generator=gen).frames[0]\n",
        "    out = os.path.join(OUT_DIR, f'{slug(name)}_seed{seed}_'\n",
        "                       f'm{motion}_{num_frames}f.mp4')\n",
        "    export_to_video(frames, out, fps=fps)  # H.264 mp4\n",
        "    dur = len(frames) / fps\n",
        "    print(f'Saved {out} ({os.path.getsize(out)//1024} KB, '\n",
        "          f'{len(frames)} frames, {dur:.1f} s) in {time.time()-t0:.0f} s')\n",
        "    display(Video(out, width=360))\n",
        "    return out\n",
        "\n",
        "make_clip(INPUT_IMAGE, motion=127, fps=7, num_frames=25, steps=25,\n",
        "          seed=42, name='portrait-test')\n",
    ], "test-clip"),
    code([
        "# 5. YOUR clip — change the picture or the motion, then run this cell again.\n",
        "# Same seed + same settings = same clip. Change the seed for a new one.\n",
        "# MOTION: 127 is normal. 180 is livelier (bigger head/body movement).\n",
        "# 40 is calmer (barely moves — good for a slow blink). 255 is the wildest.\n",
        "# FPS: 7 is the model's home speed. NUM_FRAMES: 25 is the max (about 3.6 s).\n",
        "# If the clip runs out of memory, use decode_chunk_size=4 inside make_clip\n",
        "# (slower) or NUM_FRAMES=14 (shorter, about 2 s).\n",
        "# INPUT: any picture works — upload another one and change the path below.\n",
        "INPUT_IMAGE = '/content/input_portrait.png'\n",
        "MOTION = 127\n",
        "SEED = 7\n",
        "make_clip(INPUT_IMAGE, motion=MOTION, fps=7, num_frames=25, steps=25,\n",
        "          seed=SEED, name='my-clip')\n",
        "# A livelier version of the same picture:\n",
        "# make_clip(INPUT_IMAGE, motion=180, fps=7, num_frames=25, steps=25,\n",
        "#           seed=11, name='my-clip-lively')\n",
    ], "your-clip"),
    code([
        "# 6. Download your clips (zip them, then download the zip).\n",
        "import shutil\n",
        "from google.colab import files\n",
        "shutil.make_archive('/content/output', 'zip', '/content/output')\n",
        "print('Clips in /content/output:')\n",
        "for f in sorted(os.listdir(OUT_DIR)):\n",
        "    print(' ', f, os.path.getsize(os.path.join(OUT_DIR, f)) // 1024, 'KB')\n",
        "files.download('/content/output.zip')\n",
    ], "download"),
    code([
        "# 7. Clean up — wipe the model + clips off Colab, then check it is gone.\n",
        "import os, shutil, subprocess\n",
        "shutil.rmtree('/content/output', ignore_errors=True)\n",
        "if os.path.exists('/content/output.zip'):\n",
        "    os.remove('/content/output.zip')\n",
        "if os.path.exists('/content/input_portrait.png'):\n",
        "    os.remove('/content/input_portrait.png')\n",
        "subprocess.run('rm -rf ~/.cache/huggingface/hub/models--stabilityai--stable-video-diffusion-img2vid-xt',\n",
        "               shell=True)\n",
        "print('output dir gone:', not os.path.exists('/content/output'))\n",
        "print('output zip gone:', not os.path.exists('/content/output.zip'))\n",
        "print('input picture gone:', not os.path.exists('/content/input_portrait.png'))\n",
        "print('model cache gone:',\n",
        "      not os.path.exists(os.path.expanduser(\n",
        "          '~/.cache/huggingface/hub/models--stabilityai--stable-video-diffusion-img2vid-xt')))\n",
        "print('Done — download the zip FIRST (cell 6) before running this cell.')\n",
    ], "cleanup"),
]


def main():
    nb = notebook(CELLS)
    with open(OUT, "w") as f:
        json.dump(nb, f, indent=1)
    print("wrote", OUT)

    # Validate: JSON parses, nbformat if available, every code cell compiles.
    with open(OUT) as f:
        data = json.load(f)
    try:
        import nbformat
        nbformat.validate(data)
        print("nbformat validation: OK")
    except ImportError:
        print("nbformat not installed — JSON parse is the check")
    n_code = n_md = 0
    for i, cell in enumerate(data["cells"]):
        src = "".join(cell["source"])
        if cell["cell_type"] == "code":
            n_code += 1
            compile(src, f"<cell {i}>", "exec")
        elif cell["cell_type"] == "markdown":
            n_md += 1
        else:
            raise SystemExit(f"cell {i}: unexpected type {cell['cell_type']!r}")
    print(f"cells: {n_code} code + {n_md} markdown, all code cells compile: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
