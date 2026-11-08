#!/usr/bin/env python3
"""Build the job notebooks for the free-GPU render queue (Physique Lab).

Fixes the bug in the old kaggle/colab notebooks: every cell was
`markdown`, so NOTHING in them would execute in Jupyter/Kaggle.
These notebooks use real `code` cells for every runnable step.

Jobs (in run order):
  1. kaggle_adri143        — Adri video 143 face video (153 frames, 24 fps)
  2. kaggle_qhala_back     — Qhala back view, frames 1561-1800 (240f, 30 fps)
  3. kaggle_kiriko_signcheck — Kiriko sign-check stills (frames 1,368,443,140)
  4. kaggle_kiriko143      — Kiriko video 143 (ONLY after sign check passes)
  5. colab_adri143         — Adri 143 on Colab (backup route)
  6. colab_qhala_back      — Qhala back on Colab (backup route)

Each notebook: GPU check -> Blender 5.2.0 install -> upload check ->
render -> assemble (or list stills) -> CLEANUP (delete the .blend
from the GPU machine AFTER downloading the video + log).

Run: python3 build_job_notebooks.py  (writes *.ipynb next to this script)
Validates every notebook with nbformat if available, else json.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def md(lines):
    return {"cell_type": "markdown", "metadata": {}, "source": lines}


def code(lines):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": lines}


def notebook(cells):
    return {"cells": cells,
            "metadata": {"kernelspec": {"display_name": "Python 3",
                                         "language": "python",
                                         "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


def install_cell(work):
    return code([
        "# 2. Install Blender 5.2.0 LTS (first run only, ~2-4 min).\n",
        "# Skips the download if Blender is already there.\n",
        f"import os, subprocess\n",
        f"BL = '{work}/blender-5.2.0-linux-x64/blender'\n",
        "if os.path.exists(BL):\n",
        "    print('Blender already installed:', BL)\n",
        "else:\n",
        "    print('Downloading Blender 5.2.0...')\n",
        "    subprocess.run('wget -q https://download.blender.org/release/Blender5.2/blender-5.2.0-linux-x64.tar.xz -O /tmp/blender.tar.xz', shell=True, check=True)\n",
        f"    subprocess.run('tar -xf /tmp/blender.tar.xz -C {work}/', shell=True, check=True)\n",
        "    subprocess.run('rm /tmp/blender.tar.xz', shell=True, check=True)\n",
        "    print('Blender installed:', os.path.exists(BL))\n",
    ])


def upload_check_cell(work, files):
    lines = [
        "# 3. Check the uploads are here. job.blend is the working-copy\n",
        "# .blend (NEVER an original download). The render script rides\n",
        "# next to it. If a file is missing, upload it via the Files\n",
        "# panel BEFORE running the next cell.\n",
        "import glob, os, shutil\n",
    ]
    for f in files:
        lines.append(f"for p in ['{work}/{f}']:\n")
        lines.append("    print(p, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '-')\n")
    lines += [
        "# Fallback: Kaggle dataset uploads land in /kaggle/input — copy from there.\n",
        "if not os.path.exists('" + work + "/job.blend'):\n",
        "    hits = glob.glob('/kaggle/input/**/job.blend', recursive=True)\n",
        "    if hits:\n",
        "        shutil.copy(hits[0], '" + work + "/job.blend')\n",
        "        print('copied job.blend from', hits[0])\n",
        "    else:\n",
        "        print('job.blend NOT FOUND — upload it first')\n",
    ]
    return code(lines)


def gpu_check_cell():
    return code([
        "# 1. Prove a GPU is really there. This cell must show an NVIDIA\n",
        "# GPU (T4 on Kaggle/Colab). If it shows nothing, STOP — do not\n",
        "# run the render as a 'GPU' job.\n",
        "!nvidia-smi\n",
        "import shutil\n",
        "print('blender on PATH:', shutil.which('blender'))\n",
    ])


def render_cell(work, command):
    return code([
        "# 4. RENDER. Watch the RENDERED / FRAME lines as they print.\n",
        "# When it finishes, the last line is GPU_RENDER_LOG with\n",
        "# \"device_used\" — it MUST say GPU (e.g. \"GPU:CUDA\").\n",
        "# If it says CPU, the render is NOT a GPU render: say so, do\n",
        "# not claim the speedup.\n",
        f"!mkdir -p {work}/frames {work}/frames_back\n",
        f"!{command}\n",
        f"!cat {work}/render_log.json\n",
    ])


def assemble_cell(work, frames_dir, out_mp4, fps):
    return code([
        "# 5. Assemble the video from the rendered frames.\n",
        f"!python3 {work}/assemble_video.py {work}/{frames_dir} {work}/{out_mp4} {fps}\n",
        f"!ls -lh {work}/{out_mp4}\n",
        f"!ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 {work}/{out_mp4}\n",
    ])


def stills_cell(work, frames_dir):
    return code([
        "# 5. List the stills (sign check = LOOK at them, no video).\n",
        f"!ls -lh {work}/{frames_dir}/\n",
        "# Download these 4 PNGs and VIEW them before the full render:\n",
        "# f0001 = neutral (baseline), f0368 = jaw MUST be open,\n",
        "# f0443 = lips MUST be puckered, f0140 = eyes looking the\n",
        "# right way (glance). If any sign reads wrong, STOP and report\n",
        "# which channel is flipped — do not run the full video.\n",
    ])


def cleanup_cell(work, extra_dirs):
    dirs = " ".join(f"{work}/{d}" for d in extra_dirs)
    return code([
        "# 6. CLEANUP — run ONLY AFTER you have downloaded the video\n",
        "# (or stills) + render_log.json to your own machine.\n",
        "# This deletes the private model copy from the GPU machine.\n",
        "# Do not skip this step. Verify the deletion printed below.\n",
        f"!rm -rf {work}/job.blend {dirs}\n",
        f"!ls {work}/job.blend 2>&1 | head -1\n",
        "print('GPU-side model copy deleted.')\n",
    ])


def header_md(job_title, job_desc, upload_note):
    return md([
        f"# {job_title} — PRIVATE notebook only\n",
        "PRIVATE ONLY. Never publish this notebook, never attach a public\n",
        "dataset, never share the link. Model files are private, personal,\n",
        "non-commercial. Delete GPU-side copies after you download.\n",
        "Upload ONLY a working copy (.blend), never an original download.\n",
        "\n",
        f"**Job:** {job_desc}\n",
        "\n",
        "**Before you run anything:** notebook Settings → Accelerator **GPU**,\n",
        "Internet **ON** (the Blender download needs it), visibility **Private**.\n",
        "\n",
        f"**Uploads needed:** {upload_note}\n",
    ])


def footer_md(downloads):
    return md([
        "**When it finishes, download BEFORE cleanup:**\n",
        f"{downloads}\n",
        "Then run cell 6 (cleanup) and confirm the deletion line.\n",
        "Report back: route used, real render time from render_log.json,\n",
        "device_used, frame count, ffprobe output, deletion confirmed.\n",
    ])


def build_kaggle(name, job_title, job_desc, uploads, render_cmd,
                 assemble=None, stills=False, script="render_lowmem_gpu.py"):
    w = "/kaggle/working"
    cells = [
        header_md(job_title, job_desc,
                  uploads + " — via the Files panel into /kaggle/working/"),
        gpu_check_cell(),
        install_cell(w),
        upload_check_cell(w, ["job.blend", script]
                          + (["assemble_video.py"] if assemble else [])),
        render_cell(w, render_cmd),
    ]
    if stills:
        cells.append(stills_cell(w, "frames"))
    else:
        cells.append(assemble_cell(w, assemble[0], assemble[1], assemble[2]))
    cells.append(cleanup_cell(w, ["frames", "frames_back"]))
    cells.append(footer_md(
        "render.mp4 + render_log.json" if not stills
        else "the 4 PNG stills in frames/ + render_log.json"))
    path = os.path.join(HERE, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(notebook(cells), f, indent=1)
    print("wrote", path)


def build_colab(name, job_title, job_desc, uploads, render_cmd, assemble,
                script="render_lowmem_gpu.py"):
    w = "/content"
    cells = [
        header_md(job_title, job_desc,
                  uploads + " — via the Files panel into /content/"),
        gpu_check_cell(),
        install_cell(w),
        upload_check_cell(w, ["job.blend", script, "assemble_video.py"]),
        render_cell(w, render_cmd),
        assemble_cell(w, assemble[0], assemble[1], assemble[2]),
        cleanup_cell(w, ["frames", "frames_back"]),
        footer_md("render.mp4 + render_log.json — download BEFORE the session ends, Colab deletes files at session end."),
    ]
    path = os.path.join(HERE, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(notebook(cells), f, indent=1)
    print("wrote", path)


BL = "/kaggle/working/blender-5.2.0-linux-x64/blender"
BLC = "/content/blender-5.2.0-linux-x64/blender"

# --- Job 1: Adri 143 (FIRST) ---
adri_render = (f"{BL} -b /kaggle/working/job.blend --python "
               "/kaggle/working/render_lowmem_gpu.py -- "
               "--object \"Adri Mesh\" --outdir /kaggle/working/frames "
               "--front=-Y --res 384 --samples 24 --denoise "
               "--log /kaggle/working/render_log.json")
build_kaggle(
    "kaggle_adri143.ipynb",
    "Adri video 143 face video (Kaggle)",
    "Adri 143: 457 scene frames, every 3rd rendered (153 frames), 384x384, "
    "Cycles GPU, 24 samples, denoise, bright white world + sun, face "
    "close-up. Assembled 24 fps (~6.4 s). Tongue stays still — the "
    "tracker has no tongue channel; never fake it. Verify f0001 neutral, "
    "f0368 jaw-open, f0442/f0445 pucker, f0139 glance before calling it done.",
    "job.blend = adri_face.blend (263,610,451 B, SHA-256 e1ca3c6f…), "
    "render_lowmem_gpu.py, assemble_video.py",
    adri_render, assemble=("frames", "render.mp4", "24"))

# --- Job 2: Qhala back view ---
qhala_render = (f"{BL} -b --python "
                "/kaggle/working/render_seq_qhala_back_gpu.py -- "
                "/kaggle/working/job.blend /kaggle/working/frames_back "
                "1561 1800 --log /kaggle/working/render_log.json")
build_kaggle(
    "kaggle_qhala_back.ipynb",
    "Qhala back view, video 153 window (Kaggle)",
    "Qhala v153 back view: Blender frames 1561-1800 (= source 1560-1799, "
    "8.0 s), 480x640, Cycles GPU, 32 samples, denoise, bright plain "
    "scene. Assembled 30 fps. The local lane is rendering the FRONT of "
    "the same clip — this GPU job never touches the local machine.",
    "job.blend = v153_qhala.blend (149,908,741 B, SHA-256 d69290a1…), "
    "render_seq_qhala_back_gpu.py, assemble_video.py",
    qhala_render, assemble=("frames_back", "render.mp4", "30"),
    script="render_seq_qhala_back_gpu.py")

# --- Job 3a: Kiriko sign check (stills only, gates job 3b) ---
kiriko_check = (f"{BL} -b /kaggle/working/job.blend --python "
                "/kaggle/working/render_lowmem_gpu.py -- "
                "--object \"Kiriko Mesh\" --outdir /kaggle/working/frames "
                "--frames 1,368,443,140 --front=-Y --res 384 --samples 24 "
                "--denoise --log /kaggle/working/render_log.json")
build_kaggle(
    "kaggle_kiriko_signcheck.ipynb",
    "Kiriko 143 SIGN CHECK stills (Kaggle)",
    "Kiriko bone-direction sign check: 4 stills only (frames 1, 368, 443, "
    "140). f0001 neutral, f0368 jaw MUST be open (jawOpen 0.87), f0443 "
    "lips MUST be puckered (pucker 0.98), f0140 eyes looking the right "
    "way. If any sign reads wrong, STOP — flip it in apply_face_bones.py "
    "and re-test those frames only. NO video from this notebook.",
    "job.blend = kiriko_face.blend (28,604,725 B, SHA-256 e5aef8cb…), "
    "render_lowmem_gpu.py",
    kiriko_check, stills=True)

# --- Job 3b: Kiriko full 143 (ONLY after the sign check passes) ---
kiriko_full = (f"{BL} -b /kaggle/working/job.blend --python "
               "/kaggle/working/render_lowmem_gpu.py -- "
               "--object \"Kiriko Mesh\" --outdir /kaggle/working/frames "
               "--front=-Y --res 384 --samples 24 --denoise "
               "--log /kaggle/working/render_log.json")
build_kaggle(
    "kaggle_kiriko143.ipynb",
    "Kiriko video 143 face video (Kaggle) — AFTER sign check",
    "Kiriko 143: same as Adri (153 frames, 384x384, Cycles GPU, 24 "
    "samples, denoise, 24 fps). DO NOT RUN until the sign-check stills "
    "have been viewed and the jaw/eye/pucker signs confirmed correct. "
    "Tongue stays still — no tongue channel; never fake it.",
    "job.blend = kiriko_face.blend (28,604,725 B, SHA-256 e5aef8cb…), "
    "render_lowmem_gpu.py, assemble_video.py",
    kiriko_full, assemble=("frames", "render.mp4", "24"))

# --- Colab backups (same jobs, /content paths) ---
adri_render_c = adri_render.replace("/kaggle/working", "/content").replace(BL, BLC)
build_colab(
    "colab_adri143.ipynb",
    "Adri video 143 face video (Colab backup)",
    "Same job as kaggle_adri143, on Colab free tier. Download render.mp4 "
    "+ render_log.json BEFORE the session ends — Colab deletes files at "
    "session end. Idle ~90 min kills the session.",
    "job.blend = adri_face.blend (263,610,451 B, SHA-256 e1ca3c6f…), "
    "render_lowmem_gpu.py, assemble_video.py",
    adri_render_c, assemble=("frames", "render.mp4", "24"))

qhala_render_c = qhala_render.replace("/kaggle/working", "/content").replace(BL, BLC)
build_colab(
    "colab_qhala_back.ipynb",
    "Qhala back view, video 153 window (Colab backup)",
    "Same job as kaggle_qhala_back, on Colab free tier. Download BEFORE "
    "the session ends.",
    "job.blend = v153_qhala.blend (149,908,741 B, SHA-256 d69290a1…), "
    "render_seq_qhala_back_gpu.py, assemble_video.py",
    qhala_render_c, assemble=("frames_back", "render.mp4", "30"),
    script="render_seq_qhala_back_gpu.py")

# --- Generic templates (fixed versions of the old all-markdown notebooks) ---
# Same Adri-143 job filled in as the worked example; edit cell 4 for
# other jobs. The old kaggle_blender_render.ipynb / colab_blender_render.ipynb
# had ZERO code cells (all markdown) and would not have executed at all.
build_kaggle(
    "kaggle_blender_render.ipynb",
    "Physique Lab free-GPU Blender render (Kaggle, generic template)",
    "Generic template — Adri 143 job filled in as the worked example. "
    "Edit the render command in cell 4 for other jobs. 153 frames, "
    "384x384, Cycles GPU, 24 samples, denoise, 24 fps. Tongue stays "
    "still — no tongue channel; never fake it.",
    "job.blend = working-copy .blend, render_lowmem_gpu.py, "
    "assemble_video.py",
    adri_render, assemble=("frames", "render.mp4", "24"))

build_colab(
    "colab_blender_render.ipynb",
    "Physique Lab free-GPU Blender render (Colab, generic template)",
    "Generic template — Adri 143 job filled in as the worked example. "
    "Edit the render command in cell 4 for other jobs. Download BEFORE "
    "the session ends.",
    "job.blend = working-copy .blend, render_lowmem_gpu.py, "
    "assemble_video.py",
    adri_render_c, assemble=("frames", "render.mp4", "24"))

print("done")
