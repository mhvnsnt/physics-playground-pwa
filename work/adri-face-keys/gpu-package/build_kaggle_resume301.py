#!/usr/bin/env python3
"""Build the Kaggle resume-from-301 notebook for Adri face-keys.

Built ANOTHER WAY, not by copying the Colab resume notebook:
the Colab resume file (colab_adri_face_keys_resume301.ipynb) could not
be read to adapt it (its read did not pass a safety check on
2026-11-15, so the Kaggle build stopped there). This builder reuses
only the public shapes already in this package — build_notebooks.py's
7-cell layout and RESUME-FROM-301.md's resume rules — and writes a
fresh Kaggle notebook from scratch:

  * workdir /kaggle/working/adrijob (Kaggle notebooks run in
    /kaggle/working, not /content)
  * render cell passes start_frame 301 and asserts 1,488 NEW frames
    (301-1788), plus start_frame == 301 in render_log.json
  * encode cell first checks frames 1-300 were uploaded back into
    frames/ (they are safe on the home machine), then asserts 1,788
    total before encoding — the encode script itself asserts 1,788
  * render order matters: frames 1-300 must NOT be in frames/ during
    the render cell, or its 1,488 assert fails (render_log counts
    whatever is in the dir). Upload them only before the encode cell.

Usage: python3 build_kaggle_resume301.py
Writes kaggle_adri_face_keys_resume301.ipynb into this package dir.
Then run: python3 validate_package.py --write-manifest
         python3 validate_package.py
(validate_package.py checks the Colab + Lightning notebooks, the GPU
scripts, the split and the manifest; it does not check this notebook,
so check_kaggle_resume301.py below is the check for this file — run
it too.)
"""
import json
import os

OUTDIR = os.path.dirname(os.path.abspath(__file__))
WORKDIR = "/kaggle/working/adrijob"
BLEND_SHA = "1ce202fb85b3290ec6e163b2590ca182fdcb4a39bc9ddf37a1635a61cfcbedda"
BLEND_SIZE = 355696902
N_PARTS = 9
TOTAL_FRAMES = 1788
NEW_FRAMES = 1488
START_FRAME = 301
BLENDER_URL = ("https://download.blender.org/release/Blender5.2/"
               "blender-5.2.0-linux-x64.tar.xz")


def md_cell(source, cid):
    return {"cell_type": "markdown", "id": cid, "metadata": {},
            "source": [l + "\n" for l in source.split("\n")]}


def code_cell(source, cid):
    return {"cell_type": "code", "execution_count": None, "id": cid,
            "metadata": {}, "outputs": [],
            "source": [l + "\n" for l in source.split("\n")]}


def build():
    bl = WORKDIR + "/blender-5.2.0-linux-x64/blender"
    intro = (
        "# Adri — all 146 face keys — RESUME from frame 301 (Kaggle GPU)\n"
        "Renders ONLY frames 301-1788 — the 1,488 frames still owed after "
        "the Colab run died on 2026-11-11. Frames 1-300 are already safe "
        "on the home machine (verified, CRC clean) and are NOT re-rendered.\n"
        "\n"
        "**Kaggle quota, checked 2026-11-15 ~09:54 EST: 18h 51m of 30h "
        "left. Re-check Settings > Account > Quotas before launching — "
        "if it shows 0, STOP and wait for the reset. Free GPU only; "
        "never pick a paid runtime.**\n"
        "\n"
        "**Kaggle setup before you run anything:** pick the GPU "
        "accelerator (T4) and turn Internet ON in the notebook settings "
        "(right panel) — the Blender download needs it.\n"
        "\n"
        "**Uploads:** `adri_face_keys.blend` as 9 split parts (~40 MB "
        "each) + `render_adri_face_keys_gpu.py` + "
        "`encode_adri_face_keys_gpu.py` + `keys.json`, all into "
        "`/kaggle/working/adrijob`. The notebook reassembles the blend "
        "and SHA-verifies it (SHA256 `1ce202fb…`, 355,696,902 B) before "
        "rendering.\n"
        "\n"
        "**Cells in order:** 1 GPU check -> 2 install Blender 5.2.0 -> "
        "3 reassemble + verify uploads -> 4 RESUME render, frames "
        "301-1788 only (Cycles GPU) -> 5 bring back frames 1-300, "
        "verify all 1,788, encode labelled mp4 -> 6 download, then "
        "cleanup. Watch cell 4's output for `GATE PASSED`.\n"
        "\n"
        "**Do NOT upload frames 1-300 before cell 4.** The render cell "
        "asserts exactly 1,488 frames in the frames folder. Upload the "
        "300 local frames only before cell 5 — or skip that and encode "
        "the mp4 locally after downloading frames 301-1788.\n"
        "\n"
        "**Download in batches as they land, every ~300 frames.** The "
        "301-405 loss on 2026-11-11 happened because frames sat on the "
        "runtime disk. If the session dies, frames on its disk are lost.\n"
        "\n"
        "**GPU note:** Cycles renders on the GPU — the gpu script sets "
        "`cycles.device = \"GPU\"` and enables ONLY the first CUDA device "
        "(single-GPU fix from the Kimiko v151 package; enabling all "
        "devices died exit 137 on Kaggle).\n"
        "\n"
        "**EGL FIX (2026-11-15):** the first attempt (12:47 PM) died ~8 s "
        "in with 'EGL Error (0x3009): EGL_BAD_MATCH', 0 frames. Cell 2 "
        "now installs the Mesa GL libraries Blender needs for EGL. "
        "**EGL FIX v2 — Xvfb (2026-11-15):** the Mesa + surfaceless retry "
        "(3:19 PM) died the same way at ~8 s, before the gate — so cell 2 "
        "also installs Xvfb and cell 4 runs Blender under xvfb-run, giving "
        "it a virtual screen. This is the third attempt — still frames "
        "301-1788 only, frames 1-300 are safe on the home machine and are "
        "NOT re-rendered."
    )
    cells = [
        md_cell(intro, "adri-kaggle-intro"),
        code_cell(
            "# 1. Prove a GPU is really there. This cell must show an NVIDIA\n"
            "# GPU (T4 on Kaggle). If it shows nothing, STOP — do not\n"
            "# run the render as a 'GPU' job.\n"
            "!nvidia-smi",
            "adri-kaggle-gpu-check"),
        code_cell(
            "# 2. Install Blender 5.2.0 LTS (first run only, ~2-4 min).\n"
            "# Skips the download if Blender is already there.\n"
            "import os, subprocess\n"
            "BL = '" + bl + "'\n"
            "if os.path.exists(BL):\n"
            "    print('Blender already installed:', BL)\n"
            "else:\n"
            "    print('Downloading Blender 5.2.0...')\n"
            "    subprocess.run('wget -q " + BLENDER_URL + " -O /tmp/blender.tar.xz', shell=True, check=True)\n"
            "    subprocess.run('tar -xf /tmp/blender.tar.xz -C " + WORKDIR + "/', shell=True, check=True)\n"
            "    subprocess.run('rm /tmp/blender.tar.xz', shell=True, check=True)\n"
            "    print('Blender installed:', os.path.exists(BL))\n"
            "# Mesa GL libraries — Blender 5.x needs these for EGL, or the render\n"
            "# dies ~8 s in with 'EGL Error (0x3009): EGL_BAD_MATCH' (first attempt\n"
            "# 2026-11-15 12:47 PM died this way, 0 frames). After these install,\n"
            "# the EGL_BAD_MATCH lines are harmless noise and the render proceeds.\n"
            "# Xvfb (2026-11-15, second failure): the Mesa + surfaceless fix did\n"
            "# NOT work — the retry (3:19 PM) died the same way at ~8 s, before\n"
            "# the gate. EGL needs a real display, so give Blender one: Xvfb is a\n"
            "# virtual screen, and the render runs under xvfb-run (cell 4).\n"
            "print('Installing Mesa GL libraries + Xvfb for EGL...')\n"
            "subprocess.run('apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libegl-mesa0 libgl1-mesa-dri libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 xvfb', shell=True, check=True)\n"
            "subprocess.run('ldconfig -p | grep -i libegl', shell=True, check=True)\n"
            "subprocess.run('which Xvfb xvfb-run', shell=True, check=True)\n"
            "print('Mesa GL libraries + Xvfb installed')",
            "adri-kaggle-install"),
        code_cell(
            "# 3. Reassemble the split blend + check the uploads.\n"
            "# Parts may land in the job dir or one level up — search both.\n"
            "import glob, hashlib, os, shutil\n"
            "WORKDIR = '" + WORKDIR + "'\n"
            "BLEND_SHA = '" + BLEND_SHA + "'\n"
            "BLEND_SIZE = " + str(BLEND_SIZE) + "\n"
            "found = sorted(glob.glob(WORKDIR + '/**/adri_face_keys.blend.part*', recursive=True))\n"
            "print('parts found:', len(found))\n"
            "for p in found:\n"
            "    if os.path.dirname(p) != WORKDIR:\n"
            "        shutil.copy(p, WORKDIR + '/' + os.path.basename(p))\n"
            "parts = sorted(glob.glob(WORKDIR + '/adri_face_keys.blend.part*'))\n"
            "print('parts in job dir:', parts)\n"
            "assert len(parts) == " + str(N_PARTS) + ", 'need all " + str(N_PARTS) + " blend parts before rendering'\n"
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
            "print('ALL UPLOADS VERIFIED — ready to render')",
            "adri-kaggle-reassemble"),
        code_cell(
            "# 4. RESUME — 1,488 frames only (301-1788), Cycles on GPU\n"
            "# (32 samples, mutedrivers route). Watch the output for\n"
            "# 'GATE PASSED' — the script aborts before rendering if the\n"
            "# first key does not evaluate to 1.0 at its peak.\n"
            "# EGL FIX v2 — Xvfb (2026-11-15): the Mesa + surfaceless fix did\n"
            "# NOT work — the retry (3:19 PM) died the same way at ~8 s, before\n"
            "# the gate. EGL needs a real display, so this run gives Blender one:\n"
            "# xvfb-run starts a virtual screen and Blender runs under it.\n"
            "# (EGL_PLATFORM=surfaceless is NOT set here — with a display present\n"
            "# EGL uses the normal X11 path.) Frames 1-300 must NOT be in\n"
            "# frames/ yet — this cell asserts exactly 1,488 new frames.\n"
            "# Download in batches as they land.\n"
            "!ADRI_WORKDIR=" + WORKDIR + " xvfb-run -a " + bl + " -b " + WORKDIR + "/adri_face_keys.blend --python " + WORKDIR + "/render_adri_face_keys_gpu.py -- mutedrivers cycles 12 32 301\n"
            "import json, os\n"
            "frames = sorted(f for f in os.listdir(WORKDIR + '/frames') if f.endswith('.png'))\n"
            "print('frames on disk:', len(frames))\n"
            "log_path = WORKDIR + '/render_log.json'\n"
            "assert os.path.exists(log_path), 'no render_log.json — the render did not finish'\n"
            "d = json.load(open(log_path))\n"
            "print('render_log:', d)\n"
            "assert d['start_frame'] == 301, 'render log start_frame is not 301 — this was not a resume run'\n"
            "assert d['frames_rendered'] == 1488, 'render log says short — STOP, do not encode'\n"
            "assert len(frames) == 1488, 'frame count short — STOP, do not encode'\n"
            "print('RENDER COMPLETE — 1488 new frames (301-1788)')",
            "adri-kaggle-render301"),
        code_cell(
            "# 5. Bring back frames 1-300, then verify all 1,788 and encode.\n"
            "# Upload frames/frame_0001.png ... frame_0300.png from the home\n"
            "# machine into this session's frames/ folder FIRST (they are\n"
            "# safe at ~/workspace/adri-face-keys/frames/). Only then does\n"
            "# the 1,788 assert hold. Alternative: skip this cell, download\n"
            "# frames 301-1788, and encode the mp4 locally.\n"
            "import os\n"
            "frames = sorted(f for f in os.listdir(WORKDIR + '/frames') if f.endswith('.png'))\n"
            "print('frames on disk:', len(frames))\n"
            "old = [f for f in frames if int(f[6:10]) <= 300]\n"
            "new = [f for f in frames if int(f[6:10]) >= 301]\n"
            "print('old frames 1-300:', len(old), 'new frames 301-1788:', len(new))\n"
            "assert len(old) == 300, 'frames 1-300 are not all here — upload them before encoding'\n"
            "assert len(new) == 1488, 'new frames short — do not encode'\n"
            "assert len(frames) == 1788, 'frame count short — STOP, do not encode'\n"
            "!ADRI_WORKDIR=" + WORKDIR + " python3 " + WORKDIR + "/encode_adri_face_keys_gpu.py\n"
            "!ls -lh " + WORKDIR + "/adri_face_keys.mp4\n"
            "!ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 " + WORKDIR + "/adri_face_keys.mp4",
            "adri-kaggle-encode"),
        code_cell(
            "# 6. CLEANUP — run ONLY AFTER you have downloaded the video\n"
            "# (adri_face_keys.mp4) + timings.json + render_log.json + the\n"
            "# new frames to your own machine. This deletes the private\n"
            "# model copy from the GPU machine. Do not skip this step.\n"
            "!rm -rf " + WORKDIR + "/adri_face_keys.blend " + WORKDIR + "/adri_face_keys.blend.part* " + WORKDIR + "/frames\n"
            "!ls " + WORKDIR + "/adri_face_keys.blend 2>&1 | head -1\n"
            "print('GPU-side model copy deleted.')",
            "adri-kaggle-cleanup"),
    ]
    doc = {"cells": cells,
           "metadata": {"kernelspec": {"display_name": "Python 3",
                                        "language": "python",
                                        "name": "python3"},
                        "language_info": {"name": "python"}},
           "nbformat": 4, "nbformat_minor": 4}
    return doc


def main():
    doc = build()
    path = os.path.join(OUTDIR, "kaggle_adri_face_keys_resume301.ipynb")
    with open(path, "w") as f:
        json.dump(doc, f, indent=1)
    print("wrote", os.path.basename(path), os.path.getsize(path), "B,",
          len(doc["cells"]), "cells")


if __name__ == "__main__":
    main()
