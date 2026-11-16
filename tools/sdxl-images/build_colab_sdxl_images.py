#!/usr/bin/env python3
"""Build the Colab SDXL image notebook for Physique Lab (free GPU route).

Checkpoint: RealVisXL V5.0 (SG161222/RealVisXL_V5.0) — verified ungated
(HF API: gated=False), 1.27M downloads, CreativeML Open RAIL++-M licence,
photorealism specialist, best for portraits. Complete diffusers-format repo
(unet/text encoders/VAE/scheduler all present), so diffusers loads it with
from_pretrained and no login, no token, no licence acceptance.

Run: python3 build_colab_sdxl_images.py  (writes colab_sdxl_images.ipynb
next to this script). Validates the notebook with nbformat if available,
else json; py_compile-checks every code cell's source.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "colab_sdxl_images.ipynb")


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
        "# Make pictures with Stable Diffusion (free Colab GPU)\n",
        "\n",
        "This notebook draws pictures with an AI image model called RealVisXL V5.0 —\n",
        "a realistic-photo style model, free to download, no login needed.\n",
        "\n",
        "**How to run it (in order, top to bottom):**\n",
        "\n",
        "1. **Runtime > Change runtime type > T4 GPU** (free tier). Run the GPU-check cell\n",
        "   first — it must say a GPU is there before you go on.\n",
        "2. Run the install cell (about 1 minute).\n",
        "3. Run the load cell — it downloads the model (about 7 GB, a few minutes\n",
        "   the first time) and loads it onto the GPU.\n",
        "4. Run the picture cell — it makes the first test picture and shows it here.\n",
        "5. Change the words in the **Your picture** cell to make your own pictures,\n",
        "   run it again as many times as you like.\n",
        "6. Run the download cell to save your pictures, then the clean-up cell to\n",
        "   wipe the model and pictures off Colab when you are done.\n",
        "\n",
        "**Heads up:**\n",
        "\n",
        "- The first picture takes a while — the model has to load first. Later\n",
        "  pictures take about 1–2 minutes each at 1024x1024.\n",
        "- Colab can cut the session if you leave it idle for about 90 minutes.\n",
        "  Download your pictures before you walk away.\n",
        "- If Colab asks for phone verification or payment, STOP — do not pay anything.\n",
        "- These pictures are generic people the model imagines. They will NOT look\n",
        "  exactly like Adri or Kimiko — that needs a likeness file trained on\n",
        "  renders of her (a separate job, not this notebook).\n",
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
        "# 3. Load the model (RealVisXL V5.0 — free, no login, no token).\n",
        "# First run downloads ~7 GB (a few minutes). Later runs reuse the cache.\n",
        "import time, torch\n",
        "from diffusers import DiffusionPipeline\n",
        "t0 = time.time()\n",
        "pipe = DiffusionPipeline.from_pretrained(\n",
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
        "# 4. Make the first test picture (plain realistic portrait — safe to show).\n",
        "import os, re, time, torch\n",
        "from IPython.display import display\n",
        "OUT_DIR = '/content/output'\n",
        "os.makedirs(OUT_DIR, exist_ok=True)\n",
        "\n",
        "def slug(text, n=40):\n",
        "    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')\n",
        "    return s[:n] or 'image'\n",
        "\n",
        "def make_picture(prompt, negative_prompt='', width=1024, height=1024,\n",
        "                 steps=30, guidance=6.0, seed=42):\n",
        "    \"\"\"Draw one picture and save it. Returns the file path.\"\"\"\n",
        "    gen = torch.Generator('cuda').manual_seed(seed)\n",
        "    t0 = time.time()\n",
        "    img = pipe(prompt=prompt, negative_prompt=negative_prompt,\n",
        "               width=width, height=height, num_inference_steps=steps,\n",
        "               guidance_scale=guidance, generator=gen).images[0]\n",
        "    name = f'{slug(prompt)}_seed{seed}_{width}x{height}.png'\n",
        "    path = os.path.join(OUT_DIR, name)\n",
        "    img.save(path)\n",
        "    print(f'Saved {path} ({os.path.getsize(path)//1024} KB) in {time.time()-t0:.0f} s')\n",
        "    display(img)\n",
        "    return path\n",
        "\n",
        "# Recommended negative prompt for this model (keeps it photographic).\n",
        "NEG = ('worst quality, low quality, illustration, 3d, 2d, painting, '\n",
        "       'cartoons, sketch, blurry, deformed, bad anatomy')\n",
        "make_picture(\n",
        "    'ultra realistic close-up portrait of a beautiful adult woman with '\n",
        "    'long dark hair, soft natural window light, photorealistic, 85mm lens, '\n",
        "    'shallow depth of field',\n",
        "    negative_prompt=NEG, width=1024, height=1024, steps=30,\n",
        "    guidance=6.0, seed=42)\n",
    ], "test-picture"),
    code([
        "# 5. YOUR picture — change the words below, then run this cell again.\n",
        "# Same seed + same words = same picture. Change the seed for a new one.\n",
        "# Width/height: 1024x1024 is the model's home size. 768x1024 is faster.\n",
        "# Steps: 30 is the sweet spot. Guidance: 5-7 (higher = stranger, plastic look).\n",
        "PROMPT = ('ultra realistic full-body portrait of a beautiful adult woman '\n",
        "          'standing in a bright plain room, soft daylight, photorealistic')\n",
        "SEED = 7\n",
        "make_picture(PROMPT, negative_prompt=NEG, width=768, height=1024,\n",
        "             steps=30, guidance=6.0, seed=SEED)\n",
        "# Make 3 more versions of the same words with different seeds:\n",
        "# for s in (11, 12, 13):\n",
        "#     make_picture(PROMPT, negative_prompt=NEG, width=768, height=1024,\n",
        "#                  steps=30, guidance=6.0, seed=s)\n",
    ], "your-picture"),
    code([
        "# 6. Download your pictures (zip them, then download the zip).\n",
        "import shutil\n",
        "from google.colab import files\n",
        "shutil.make_archive('/content/output', 'zip', '/content/output')\n",
        "print('Pictures in /content/output:')\n",
        "for f in sorted(os.listdir(OUT_DIR)):\n",
        "    print(' ', f, os.path.getsize(os.path.join(OUT_DIR, f)) // 1024, 'KB')\n",
        "files.download('/content/output.zip')\n",
    ], "download"),
    code([
        "# 7. Clean up — wipe the model + pictures off Colab, then check it is gone.\n",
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
