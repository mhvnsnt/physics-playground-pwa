#!/usr/bin/env python3
"""Build the Colab SDXL image-EDIT notebook for Physique Lab (free GPU route).

Twin of build_colab_sdxl_images.py, but for editing a picture instead of
drawing one from scratch: SDXL img2img on the same RealVisXL V5.0
(SG161222/RealVisXL_V5.0) checkpoint, same free Colab T4 GPU, same pinned
tool versions. Upload a picture, describe the change in words, pick a
strength (how much it changes) and a seed — the model redraws it.

Hard lesson baked in (2026-11-05): the first NSFW generation run made
both pictures, then the zip download silently failed and the cleanup
cell deleted them from Colab — the pictures were lost. So the download
cell here makes the operator confirm the file is on this machine
(type YES), and the cleanup cell REFUSES to run until that flag is set.

Run: python3 build_colab_sdxl_edit.py  (writes colab_sdxl_edit.ipynb
next to this script). Validates the notebook with nbformat if available,
else json; py_compile-checks every code cell's source.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "colab_sdxl_edit.ipynb")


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
        "# Edit a picture with Stable Diffusion (free Colab GPU)\n",
        "\n",
        "This notebook EDITS a picture you upload, using the same realistic-photo\n",
        "model as the picture-making notebook — RealVisXL V5.0, free to download,\n",
        "no login needed. Describe the change in words, pick how strong it is,\n",
        "and the model redraws your picture that way.\n",
        "\n",
        "**How to run it (in order, top to bottom):**\n",
        "\n",
        "1. **Runtime > Change runtime type > T4 GPU** (free tier). Run the GPU-check cell\n",
        "   first — it must say a GPU is there before you go on.\n",
        "2. Run the install cell (about 1 minute).\n",
        "3. Run the load cell — it downloads the model (about 7 GB, a few minutes\n",
        "   the first time) and loads it onto the GPU.\n",
        "4. Run the upload cell — pick the picture to edit from your machine.\n",
        "   It shows your picture so you can check it is the right one.\n",
        "5. Change the words in the **Your edit** cell, run it — it shows your\n",
        "   picture next to the edited one. Run it again with a new seed or\n",
        "   strength for more versions.\n",
        "6. Run the download cell — it downloads the edited picture AND a zip,\n",
        "   then asks you to type YES once the file is on your machine.\n",
        "7. Run the clean-up cell — it refuses to run until you confirmed the\n",
        "   download, then wipes the model and pictures off Colab.\n",
        "\n",
        "**Heads up:**\n",
        "\n",
        "- **Strength** is how much the picture changes: 0.3 = light touch\n",
        "  (same pose, small changes), 0.6 = clear change, 0.8 = near-redraw.\n",
        "- Colab can cut the session if you leave it idle for about 90 minutes.\n",
        "  Download your pictures before you walk away.\n",
        "- If Colab asks for phone verification or payment, STOP — do not pay anything.\n",
        "- The model redraws what you upload; it will NOT turn a picture into\n",
        "  an exact likeness of Adri or Kimiko — that needs a likeness file\n",
        "  trained on renders of her (a separate job, not this notebook).\n",
        "- NEVER run the clean-up cell before the download is confirmed —\n",
        "  the first NSFW run lost both pictures that way (download failed\n",
        "  silently, clean-up deleted them).\n",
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
        "# 2. Install the image tools (pinned versions that work together).\n",
        "# Colab already has torch with CUDA; this adds diffusers + friends.\n",
        "import subprocess, sys\n",
        "subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet',\n",
        "                'diffusers==0.35.2', 'transformers==4.57.1',\n",
        "                'accelerate==1.10.1', 'safetensors==0.6.2'], check=True)\n",
        "import diffusers, transformers, accelerate, safetensors\n",
        "print('diffusers', diffusers.__version__)\n",
        "print('transformers', transformers.__version__)\n",
        "print('accelerate', accelerate.__version__)\n",
        "print('safetensors', safetensors.__version__)\n",
        "# If an import above fails, do Runtime > Restart runtime, then re-run from cell 3.\n",
    ], "install"),
    code([
        "# 3. Load the model for EDITING (RealVisXL V5.0 img2img — free, no login).\n",
        "# First run downloads ~7 GB (a few minutes). Later runs reuse the cache.\n",
        "# Same checkpoint as the picture-making notebook, same licence\n",
        "# (CreativeML Open RAIL++-M), same safety_checker=None.\n",
        "import time, torch\n",
        "from diffusers import StableDiffusionXLImg2ImgPipeline\n",
        "t0 = time.time()\n",
        "pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(\n",
        "    'SG161222/RealVisXL_V5.0',\n",
        "    torch_dtype=torch.float16,\n",
        "    variant='fp16',\n",
        "    safety_checker=None,  # private adult use; no built-in filter\n",
        ")\n",
        "pipe.to('cuda')\n",
        "pipe.enable_vae_slicing()  # keeps big pictures inside T4 memory\n",
        "print(f'Model loaded in {time.time()-t0:.0f} s')\n",
        "print('VRAM used: %.1f GB' % (torch.cuda.memory_allocated(0) / 1e9))\n",
        "# If this ever runs out of memory, uncomment the next line and re-run\n",
        "# the cell (slower, but fits anywhere): pipe.enable_model_cpu_offload()\n",
    ], "load-model"),
    code([
        "# 4. Upload the picture to edit + define the edit helper.\n",
        "import io, os, re, time, torch\n",
        "from PIL import Image\n",
        "from IPython.display import display\n",
        "from google.colab import files as colab_files\n",
        "OUT_DIR = '/content/output'\n",
        "os.makedirs(OUT_DIR, exist_ok=True)\n",
        "\n",
        "def slug(text, n=40):\n",
        "    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')\n",
        "    return s[:n] or 'image'\n",
        "\n",
        "def edit_picture(image, prompt, negative_prompt='', strength=0.6,\n",
        "                 steps=30, guidance=6.0, seed=42):\n",
        "    \"\"\"Edit one picture and save it. Returns the file path.\"\"\"\n",
        "    gen = torch.Generator('cuda').manual_seed(seed)\n",
        "    t0 = time.time()\n",
        "    img = pipe(prompt=prompt, image=image, strength=strength,\n",
        "               num_inference_steps=steps, guidance_scale=guidance,\n",
        "               generator=gen).images[0]\n",
        "    s = str(strength).replace('.', 'p')\n",
        "    name = f'edited_{slug(prompt)}_seed{seed}_s{s}_{img.width}x{img.height}.png'\n",
        "    path = os.path.join(OUT_DIR, name)\n",
        "    img.save(path)\n",
        "    print(f'Saved {path} ({os.path.getsize(path)//1024} KB) in {time.time()-t0:.0f} s')\n",
        "    # Input vs edited, side by side, then the edited picture on its own.\n",
        "    base = image.resize(img.size)\n",
        "    side = Image.new('RGB', (img.width * 2 + 16, img.height), 'white')\n",
        "    side.paste(base, (0, 0))\n",
        "    side.paste(img, (img.width + 16, 0))\n",
        "    display(side)\n",
        "    display(img)\n",
        "    return path\n",
        "\n",
        "# Recommended negative prompt for this model (keeps it photographic).\n",
        "NEG = ('worst quality, low quality, illustration, 3d, 2d, painting, '\n",
        "       'cartoons, sketch, blurry, deformed, bad anatomy')\n",
        "\n",
        "print('Upload the picture to edit (PNG or JPG):')\n",
        "uploaded = colab_files.upload()\n",
        "INPUT_NAME = next(iter(uploaded))\n",
        "INPUT_IMAGE = Image.open(io.BytesIO(uploaded[INPUT_NAME])).convert('RGB')\n",
        "# SDXL needs sizes that are multiples of 8; keep the long side at 1024 max.\n",
        "w, h = INPUT_IMAGE.size\n",
        "scale = min(1.0, 1024 / max(w, h))\n",
        "nw, nh = max(8, int(w * scale) // 8 * 8), max(8, int(h * scale) // 8 * 8)\n",
        "INPUT_IMAGE = INPUT_IMAGE.resize((nw, nh))\n",
        "print(f'Input: {INPUT_NAME} -> {nw}x{nh}')\n",
        "display(INPUT_IMAGE)\n",
    ], "upload-and-define"),
    code([
        "# 5. YOUR EDIT — change the words below, then run this cell again.\n",
        "# STRENGTH is how much the picture changes: 0.3 = light touch (same\n",
        "# pose, small changes), 0.6 = clear change, 0.8 = near-redraw.\n",
        "# Same prompt + seed + strength = same edit. Change the seed for a new one.\n",
        "# Steps: 30 is the sweet spot. Guidance: 5-7 (higher = stranger, plastic look).\n",
        "EDIT_PROMPT = 'same woman, soft golden-hour light, photorealistic'\n",
        "EDIT_SEED = 123\n",
        "EDIT_STRENGTH = 0.6\n",
        "EDITED_PATH = edit_picture(INPUT_IMAGE, EDIT_PROMPT, negative_prompt=NEG,\n",
        "                         strength=EDIT_STRENGTH, steps=30, guidance=6.0,\n",
        "                         seed=EDIT_SEED)\n",
        "# More versions of the same edit with different seeds:\n",
        "# for s in (124, 125):\n",
        "#     edit_picture(INPUT_IMAGE, EDIT_PROMPT, negative_prompt=NEG,\n",
        "#                  strength=EDIT_STRENGTH, steps=30, guidance=6.0, seed=s)\n",
    ], "your-edit"),
    code([
        "# 6. Download your edited picture (+ a zip) — then CONFIRM it landed.\n",
        "# LESSON (2026-11-05): the first NSFW run made both pictures, then the\n",
        "# zip download silently failed and clean-up deleted them. The download\n",
        "# is downloaded twice here on purpose (single PNG + zip), and cell 7\n",
        "# refuses to run until you type YES below AFTER seeing the file on\n",
        "# this machine. Do not type YES from memory — check the file first.\n",
        "import shutil\n",
        "from google.colab import files\n",
        "shutil.make_archive('/content/output', 'zip', '/content/output')\n",
        "print('Files in /content/output:')\n",
        "for f in sorted(os.listdir(OUT_DIR)):\n",
        "    print(' ', f, os.path.getsize(os.path.join(OUT_DIR, f)) // 1024, 'KB')\n",
        "files.download(EDITED_PATH)  # the edited picture, on its own\n",
        "files.download('/content/output.zip')  # everything, as a backup\n",
        "print()\n",
        "print('CHECK NOW: is the edited PNG on this machine (Downloads folder)?')\n",
        "answer = input('Download on this machine? (type YES) ').strip().upper()\n",
        "DOWNLOAD_CONFIRMED = (answer == 'YES')\n",
        "print('DOWNLOAD_CONFIRMED =', DOWNLOAD_CONFIRMED)\n",
    ], "download"),
    code([
        "# 7. Clean up — ONLY after cell 6 confirmed the download landed.\n",
        "# This cell refuses to run until DOWNLOAD_CONFIRMED is True.\n",
        "if not globals().get('DOWNLOAD_CONFIRMED', False):\n",
        "    raise SystemExit('STOP — download not confirmed. Run cell 6 and type YES '\n",
        "                     'only after the file is on this machine.')\n",
        "import os, shutil, subprocess\n",
        "shutil.rmtree('/content/output', ignore_errors=True)\n",
        "if os.path.exists('/content/output.zip'):\n",
        "    os.remove('/content/output.zip')\n",
        "subprocess.run('rm -rf ~/.cache/huggingface/hub/models--SG161222--RealVisXL_V5.0',\n",
        "               shell=True)\n",
        "print('output dir gone:', not os.path.exists('/content/output'))\n",
        "print('output zip gone:', not os.path.exists('/content/output.zip'))\n",
        "print('model cache gone:',\n",
        "      not os.path.exists(os.path.expanduser(\n",
        "          '~/.cache/huggingface/hub/models--SG161222--RealVisXL_V5.0')))\n",
        "print('Done — download was confirmed before this cell ran.')\n",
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
