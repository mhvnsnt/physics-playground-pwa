#!/usr/bin/env python3
"""Build the two Adri face-keys GPU notebooks (Colab + Lightning).

Shape copied from the Kimiko v151 Colab package (7 cells) and the Daldri
tail Lightning notebook: intro markdown -> GPU check -> install Blender
5.2.0 -> reassemble + SHA-verify the blend parts -> FULL render (Cycles
GPU) -> verify frames + encode labelled mp4 -> cleanup code cell.

One deliberate fix vs the tail notebook: its cell 7 was a MARKDOWN cell
containing `!rm` lines, so it could never run. Here cleanup is a real
CODE cell (run only after downloading).

Usage: python3 build_notebooks.py
Writes colab_adri_face_keys.ipynb and lightning_adri_face_keys.ipynb
into this package dir.
"""
import json
import os

OUTDIR = os.path.dirname(os.path.abspath(__file__))
BLEND_SHA = "1ce202fb85b3290ec6e163b2590ca182fdcb4a39bc9ddf37a1635a61cfcbedda"
BLEND_SIZE = 355696902
N_PARTS = 9
TOTAL_FRAMES = 1788
BLENDER_URL = ("https://download.blender.org/release/Blender5.2/"
               "blender-5.2.0-linux-x64.tar.xz")


def md_cell(source, cid):
    return {"cell_type": "markdown", "id": cid, "metadata": {},
            "source": [l + "\n" for l in source.split("\n")]}


def code_cell(source, cid):
    return {"cell_type": "code", "execution_count": None, "id": cid,
            "metadata": {}, "outputs": [],
            "source": [l + "\n" for l in source.split("\n")]}


def nb(cells, minor):
    return {"cells": cells,
            "metadata": {"kernelspec": {"display_name": "Python 3",
                                         "language": "python",
                                         "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": minor}


def build(workdir, gpu_name, platform_note, minor):
    bl = workdir + "/blender-5.2.0-linux-x64/blender"
    intro = (
        "# Adri — all 146 face keys — Blender GPU render (%s)\n"
        "Renders Adri cycling through ALL 146 face keys, face close-up, "
        "textured, hair on, key name burned on per segment. "
        "1,788 frames @ 24 fps (74.5 s), 480x640, 32 samples, Cycles on GPU.\n"
        "\n"
        "**CHECK BEFORE YOU RENDER:** if the video already exists on the "
        "home machine (`~/workspace/adri-face-keys/adri_face_keys.mp4`), "
        "SKIP this notebook — do not render the same clip twice.\n"
        "\n"
        "**Uploads:** `adri_face_keys.blend` arrives as 9 split parts "
        "(~40 MB each — browser grants cap at ~80 MB a batch, so grant "
        "2 parts per batch, 5 batches); `render_adri_face_keys_gpu.py` "
        "(GPU-adapted render script), `encode_adri_face_keys_gpu.py`, and "
        "`keys.json`. The notebook reassembles the blend and SHA-verifies "
        "it (SHA256 `1ce202fb…`, 355,696,902 B) before rendering.\n"
        "\n"
        "**Cells in order:** 1 GPU check -> 2 install Blender 5.2.0 -> "
        "3 reassemble + verify uploads -> 4 FULL render (Cycles GPU) -> "
        "5 verify frames + encode labelled mp4 -> 6 download, then cleanup. "
        "Watch cell 4's output for `GATE PASSED` — the script aborts before "
        "rendering if the first key does not evaluate to 1.0 at its peak "
        "frame. First frames to look at: `frame_0001.png` (neutral lead-in) "
        "and `frame_0029.png` (first key at peak).\n"
        "\n"
        "**GPU note:** Cycles renders on the GPU — the gpu script sets "
        "`cycles.device = \"GPU\"` and enables ONLY the first CUDA device "
        "(single-GPU fix from the Kimiko v151 package; enabling all devices "
        "died exit 137 on Kaggle). The local script hard-codes CPU, which "
        "is why this adapted copy exists.\n"
        "\n" + platform_note
    ).split("\n")
    # md_cell adds \n per line; strip the trailing empty line handling
    intro = "\n".join(intro).rstrip("\n")

    cells = [
        md_cell(intro, "adri-intro"),
        code_cell(
            "# 1. Prove a GPU is really there. This cell must show an NVIDIA\n"
            "# GPU (%s). If it shows nothing, STOP — do not\n"
            "# run the render as a 'GPU' job.\n"
            "!nvidia-smi" % gpu_name, "adri-gpu-check"),
        code_cell(
            "# 2. Install Blender 5.2.0 LTS (first run only, ~2-4 min).\n"
            "# Skips the download if Blender is already there.\n"
            "import os, subprocess\n"
            "BL = '%s'\n"
            "if os.path.exists(BL):\n"
            "    print('Blender already installed:', BL)\n"
            "else:\n"
            "    print('Downloading Blender 5.2.0...')\n"
            "    subprocess.run('wget -q %s -O /tmp/blender.tar.xz', shell=True, check=True)\n"
            "    subprocess.run('tar -xf /tmp/blender.tar.xz -C %s/', shell=True, check=True)\n"
            "    subprocess.run('rm /tmp/blender.tar.xz', shell=True, check=True)\n"
            "    print('Blender installed:', os.path.exists(BL))" % (bl, BLENDER_URL, workdir), "adri-install"),
        code_cell(
            "# 3. Reassemble the split blend + check the uploads.\n"
            "# The blend arrives as 9 parts (browser grants cap at ~80 MB a batch).\n"
            "# Parts may land in the job dir or one level up — search both.\n"
            "import glob, hashlib, os, shutil\n"
            "WORKDIR = '%s'\n"
            "BLEND_SHA = '%s'\n"
            "BLEND_SIZE = %d\n"
            "found = sorted(glob.glob(WORKDIR + '/**/adri_face_keys.blend.part*', recursive=True))\n"
            "print('parts found:', len(found))\n"
            "for p in found:\n"
            "    if os.path.dirname(p) != WORKDIR:\n"
            "        shutil.copy(p, WORKDIR + '/' + os.path.basename(p))\n"
            "parts = sorted(glob.glob(WORKDIR + '/adri_face_keys.blend.part*'))\n"
            "print('parts in job dir:', parts)\n"
            "assert len(parts) == %d, 'need all %d blend parts before rendering'\n"
            "blend = WORKDIR + '/adri_face_keys.blend'\n"
            "if not os.path.exists(blend):\n"
            "    with open(blend, 'wb') as out:\n"
            "        for p in parts:\n"
            "            with open(p, 'rb') as f:\n"
            "                shutil.copyfileobj(f, out)\n"
            "    print('reassembled', blend)\n"
            "h = hashlib.sha256()\n"
            "with open(blend, 'rb') as f:\n"
            "    for b in iter(lambda: f.read(1 << 20), b''):\n"
            "        h.update(b)\n"
            "print('blend size', os.path.getsize(blend), 'sha', h.hexdigest()[:12])\n"
            "assert os.path.getsize(blend) == BLEND_SIZE and h.hexdigest() == BLEND_SHA, \\\n"
            "    'blend FAILED size/SHA verification — stop, do not render'\n"
            "for p in [WORKDIR + '/render_adri_face_keys_gpu.py', WORKDIR + '/encode_adri_face_keys_gpu.py', WORKDIR + '/keys.json']:\n"
            "    print(p, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '-')\n"
            "    assert os.path.exists(p), 'missing upload: ' + p\n"
            "print('ALL UPLOADS VERIFIED — ready to render')" % (
                workdir, BLEND_SHA, BLEND_SIZE, N_PARTS, N_PARTS), "adri-reassemble"),
        code_cell(
            "# 4. FULL — 1,788 frames, Cycles on GPU (32 samples, mutedrivers route).\n"
            "# Watch the output for 'GATE PASSED' — the script aborts before\n"
            "# rendering if the first key does not evaluate to 1.0 at its peak.\n"
            "# This cell runs until Blender exits; 1,788 frames takes a while.\n"
            "!ADRI_WORKDIR=%s %s -b %s/adri_face_keys.blend --python %s/render_adri_face_keys_gpu.py -- mutedrivers cycles 12 32\n"
            "import json, os\n"
            "frames = sorted(f for f in os.listdir(WORKDIR + '/frames') if f.endswith('.png'))\n"
            "print('frames on disk:', len(frames))\n"
            "log_path = WORKDIR + '/render_log.json'\n"
            "assert os.path.exists(log_path), 'no render_log.json — the render did not finish'\n"
            "d = json.load(open(log_path))\n"
            "print('render_log:', d)\n"
            "assert d['frames_rendered'] == %d, 'render log says short — STOP, do not encode'\n"
            "assert len(frames) == %d, 'frame count short — STOP, do not encode'\n"
            "print('RENDER COMPLETE — %d frames')" % (
                workdir, bl, workdir, workdir, TOTAL_FRAMES, TOTAL_FRAMES, TOTAL_FRAMES), "adri-render"),
        code_cell(
            "# 5. Verify the frames, then encode the labelled mp4.\n"
            "# The encode script burns each key's name (+ group) onto its segment\n"
            "# (drawtext from timings.json) and asserts 1,788 frames on disk.\n"
            "import os\n"
            "frames = sorted(f for f in os.listdir(WORKDIR + '/frames') if f.endswith('.png'))\n"
            "print('frames on disk:', len(frames))\n"
            "assert len(frames) == %d, 'frame count short — STOP, do not encode'\n"
            "!ADRI_WORKDIR=%s python3 %s/encode_adri_face_keys_gpu.py\n"
            "!ls -lh %s/adri_face_keys.mp4\n"
            "!ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 %s/adri_face_keys.mp4" % (
                TOTAL_FRAMES, workdir, workdir, workdir, workdir), "adri-encode"),
        code_cell(
            "# 6. CLEANUP — run ONLY AFTER you have downloaded the video\n"
            "# (adri_face_keys.mp4) + timings.json + render_log.json to your own machine.\n"
            "# This deletes the private model copy from the GPU machine.\n"
            "# Do not skip this step. Verify the deletion printed below.\n"
            "!rm -rf %s/adri_face_keys.blend %s/adri_face_keys.blend.part* %s/frames\n"
            "!ls %s/adri_face_keys.blend 2>&1 | head -1\n"
            "print('GPU-side model copy deleted.')" % (
                workdir, workdir, workdir, workdir), "adri-cleanup"),
    ]
    return nb(cells, minor)


def main():
    colab_note = (
        "**Colab note:** if Colab refuses a free GPU (\"cannot currently "
        "connect to a GPU due to usage limits\"), STOP — do not pick a paid "
        "runtime. Report the exact message and wait for the quota to reset "
        "(free quota typically resets the next day).\n"
    )
    lightning_note = (
        "**Lightning note:** Studios restart every 4 hours — download the "
        "mp4 + timings.json + render_log.json as soon as cell 5 finishes; "
        "do not leave the Studio idle. If the Studio restarts mid-render, "
        "the frames on disk are lost; re-run cell 4 from the start.\n"
    )
    colab = build("/content/adrijob", "T4 on Colab", colab_note, 4)
    lightning = build("/teamspace/studios/this_studio/adrijob",
                      "T4/L4 on Lightning", lightning_note, 5)
    for name, doc in (("colab_adri_face_keys.ipynb", colab),
                      ("lightning_adri_face_keys.ipynb", lightning)):
        path = os.path.join(OUTDIR, name)
        with open(path, "w") as f:
            json.dump(doc, f, indent=1)
        print("wrote", name, os.path.getsize(path), "B,",
              len(doc["cells"]), "cells")


if __name__ == "__main__":
    main()
