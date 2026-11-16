#!/usr/bin/env python3
"""Build the three Adri 143 v2 Colab notebooks (valid .ipynb JSON).

A. colab_adri143_v2_stills.ipynb — bake v2 + oface, render check stills,
   download stills + bake reports, cleanup. RUN FIRST. The stills must
   be viewed and approved by the parent agent before any full render.
B. colab_adri143_v2_full.ipynb — bake v2, chunked full render (153f),
   assemble render_v2.mp4, download, cleanup. RUN ONLY AFTER stills pass.
C. colab_adri143_oface_full.ipynb — same as B for the AUTHORED O-face
   branch (render_oface.mp4). RUN ONLY AFTER stills pass.

All three are self-contained (reassemble + bake + render) — Colab
sessions do not reliably persist between browser tasks. Private
notebooks only; delete GPU-side copies after download.
"""
import json

SHA = "e1ca3c6fa5f542dd5979bc639334b40cb9679e8cc16e40f6dd3fa57e67046f11"
SIZE = 263610451
BL = "/content/blender-5.2.0-linux-x64/blender"

HEADER = """# Adri 143 face video v2 — {title} (Colab) — PRIVATE notebook only
PRIVATE ONLY. Never publish this notebook, never attach a public
dataset, never share the link. Model files are private, personal,
non-commercial. Delete GPU-side copies after you download.
Upload ONLY working copies (.blend), never an original download.

**Job:** {job}

**Before you run anything:** notebook Settings → Accelerator **GPU**,
Internet **ON** (the Blender download needs it), visibility **Private**.

**Uploads needed (Files panel → /content/):**
- 26 blend parts → /content/parts/part_00 … part_25 (reassembled below
  into job.blend = adri_face.blend, {size} B, SHA-256 {sha})
- face_timeline_v2.json, face_timeline_oface.json (as needed below)
- adri_mapping.json, apply_face_timeline_v2.py
- render_lowmem_gpu_v2.py (+ render_chunked.py for full renders),
  assemble_video.py
"""

GPU_CELL = """# 1. Prove a GPU is really there. This cell must show an NVIDIA
# GPU (T4 on Colab free tier). If it shows nothing, STOP — do not
# run the render as a 'GPU' job.
!nvidia-smi
import shutil
print('blender on PATH:', shutil.which('blender'))
"""

BLENDER_CELL = """# 2. Install Blender 5.2.0 LTS (first run only, ~2-4 min).
# Skips the download if Blender is already there.
import os, subprocess
BL = '/content/blender-5.2.0-linux-x64/blender'
if os.path.exists(BL):
    print('Blender already installed:', BL)
else:
    print('Downloading Blender 5.2.0...')
    subprocess.run('wget -q https://download.blender.org/release/Blender5.2/blender-5.2.0-linux-x64.tar.xz -O /tmp/blender.tar.xz', shell=True, check=True)
    subprocess.run('tar -xf /tmp/blender.tar.xz -C /content/', shell=True, check=True)
    subprocess.run('rm /tmp/blender.tar.xz', shell=True, check=True)
    print('Blender installed:', os.path.exists(BL))
"""

REASSEMBLE_CELL = """# 3. Reassemble job.blend from the 26 uploaded parts and VERIFY it.
# STOP if the size or SHA-256 does not match — do not render a bad blend.
import hashlib, os, subprocess
parts = sorted(f'/content/parts/part_{i:02d}' for i in range(26))
missing = [p for p in parts if not os.path.exists(p)]
print('parts missing:', missing)
assert not missing, 'upload all 26 parts first'
with open('/content/job.blend', 'wb') as out:
    for p in parts:
        with open(p, 'rb') as f:
            out.write(f.read())
size = os.path.getsize('/content/job.blend')
h = hashlib.sha256()
with open('/content/job.blend', 'rb') as f:
    for chunk in iter(lambda: f.read(1 << 20), b''):
        h.update(chunk)
print('size:', size, 'expect:', 263610451)
print('sha256:', h.hexdigest())
print('REASSEMBLY OK' if size == 263610451 and h.hexdigest() == 'e1ca3c6fa5f542dd5979bc639334b40cb9679e8cc16e40f6dd3fa57e67046f11' else 'REASSEMBLY MISMATCH — STOP')
for p in ['/content/face_timeline_v2.json', '/content/adri_mapping.json',
          '/content/apply_face_timeline_v2.py', '/content/render_lowmem_gpu_v2.py']:
    print(p, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '-')
"""

BAKE_V2_CELL = """# 4a. BAKE the v2-improved blend from the v1 working copy.
# apply_face_timeline_v2.py keys _div2 keys at 2x value, cap 2.0 (v1
# capped at 1.0 = half the Daz morph — that is why the mouth never
# opened). Blink channels come pre-conditioned in face_timeline_v2.json.
# The input job.blend is NOT modified; output is a NEW file.
!{bl} -b /content/job.blend --python /content/apply_face_timeline_v2.py -- --timeline /content/face_timeline_v2.json --mapping /content/adri_mapping.json --out /content/adri_face_v2.blend --object "Adri Mesh" --div2-scale 2.0 --div2-cap 2.0 --report /content/bake_v2.json
!ls -lh /content/adri_face_v2.blend && cat /content/bake_v2.json
""".replace("{bl}", BL)

BAKE_OFACE_CELL = """# 4b. BAKE the AUTHORED O-face branch (same corrected base + the
# authored O-face overlay in face_timeline_oface.json). Labelled
# AUTHORED everywhere; never presented as tracked motion.
!{bl} -b /content/job.blend --python /content/apply_face_timeline_v2.py -- --timeline /content/face_timeline_oface.json --mapping /content/adri_mapping.json --out /content/adri_face_oface.blend --object "Adri Mesh" --div2-scale 2.0 --div2-cap 2.0 --report /content/bake_oface.json
!ls -lh /content/adri_face_oface.blend && cat /content/bake_oface.json
""".replace("{bl}", BL)

STILLS_CELL = """# 5. STILLS — render the check frames from BOTH blends.
# Blender frames = source frame + 1. v2: 1 neutral, 144 blink (src f143),
# 175 smile peak (src f174), 368 jaw peak (src f367), 443 pucker peak
# (src f442). O-face: 1, 144, 368, 401 (O-face held, src f400), 443.
# --surgery none is the proven job-1 winner. One Blender process per
# blend here (5 stills each, ~2 min each) — fine for stills.
!{bl} -b /content/adri_face_v2.blend --python /content/render_lowmem_gpu_v2.py -- --object "Adri Mesh" --outdir /content/stills_v2 --front=-Y --res 384 --samples 24 --denoise --log /content/stills_v2_log.json --frames 1,144,175,368,443 --surgery none
!{bl} -b /content/adri_face_oface.blend --python /content/render_lowmem_gpu_v2.py -- --object "Adri Mesh" --outdir /content/stills_oface --front=-Y --res 384 --samples 24 --denoise --log /content/stills_oface_log.json --frames 1,144,368,401,443 --surgery none
!ls -lh /content/stills_v2 /content/stills_oface
""".replace("{bl}", BL)


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(True)}


def code(src):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": src.splitlines(True)}


def nb(cells):
    return {"cells": cells,
            "metadata": {"kernelspec": {"display_name": "Python 3",
                                         "language": "python", "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


def full_render_cells(blend, tag):
    render_cell = f"""# 5. FULL RENDER — chunked driver, one Blender process per frame
# (the job-1 winner: 153 frames, 0 failures, ~70 min on Colab T4).
# Resumable: re-running skips frames whose PNG already exists.
# {tag}: every 3rd of 457 = 153 frames, 384x384, 24 samples, denoise.
!python3 /content/render_chunked.py --blend /content/{blend} --script /content/render_lowmem_gpu_v2.py --object "Adri Mesh" --outdir /content/frames_{tag} --logdir /content/logs_{tag} --log /content/render_log_{tag}.json --blender {BL} --front=-Y --res 384 --samples 24 --denoise
!cat /content/render_log_{tag}.json
"""
    assemble_cell = f"""# 6. Assemble the video from the rendered frames.
!python3 /content/assemble_video.py /content/frames_{tag} /content/render_{tag}.mp4 24
!ls -lh /content/render_{tag}.mp4
!ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 /content/render_{tag}.mp4
"""
    return [code(render_cell), code(assemble_cell)]


def download_md(files):
    return md(f"""**Download BEFORE cleanup:** {files} — download BEFORE the
session ends, Colab deletes files at session end. Then run the cleanup
cell and confirm the deletion lines. Report back: device_used from the
log(s), frame count, ffprobe output, deletion confirmed.""")


def cleanup_cell(extra=""):
    return code(f"""# CLEANUP — run ONLY AFTER you have downloaded the video
# (or stills) + render_log.json to your own machine.
# This deletes the private model copies from the GPU machine.
# Do not skip this step. Verify the deletion printed below.
!rm -rf /content/job.blend /content/parts /content/adri_face_v2.blend /content/adri_face_oface.blend /content/frames_v2 /content/frames_oface /content/stills_v2 /content/stills_oface {extra}
!ls /content/job.blend 2>&1 | head -1
!ls /content/adri_face_v2.blend /content/adri_face_oface.blend 2>&1 | head -2
print('GPU-side model copies deleted.')
""")


OUT = "/home/hatch/workspace/free-gpu-work"

# --- Notebook A: stills ---
a = nb([
    md(HEADER.format(title="STILLS — verify before any full render",
                     job="Bake v2-improved + AUTHORED O-face blends and render "
                         "check stills. The stills MUST be viewed and approved "
                         "before the full renders run. No full render in this notebook.",
                     size=SIZE, sha=SHA)),
    code(GPU_CELL), code(BLENDER_CELL), code(REASSEMBLE_CELL),
    code(BAKE_V2_CELL), code(BAKE_OFACE_CELL), code(STILLS_CELL),
    download_md("stills_v2/*.png (f0001, f0144, f0175, f0368, f0443) + "
                "stills_oface/*.png (f0001, f0144, f0368, f0401, f0443) + "
                "bake_v2.json + bake_oface.json + stills_*_log.json"),
    cleanup_cell(),
])
json.dump(a, open(f"{OUT}/colab_adri143_v2_stills.ipynb", "w"), indent=1)

# --- Notebook B: full v2-improved ---
b = nb([
    md(HEADER.format(title="FULL RENDER — v2-improved",
                     job="Bake the v2-improved blend and render the full "
                         "153-frame video. RUN ONLY AFTER the stills pass.",
                     size=SIZE, sha=SHA)),
    code(GPU_CELL), code(BLENDER_CELL), code(REASSEMBLE_CELL),
    code(BAKE_V2_CELL),
    *full_render_cells("adri_face_v2.blend", "v2"),
    download_md("render_v2.mp4 + render_log_v2.json"),
    cleanup_cell(),
])
json.dump(b, open(f"{OUT}/colab_adri143_v2_full.ipynb", "w"), indent=1)

# --- Notebook C: full O-face ---
c = nb([
    md(HEADER.format(title="FULL RENDER — AUTHORED O-face branch",
                     job="Bake the AUTHORED O-face blend and render the full "
                         "153-frame video. RUN ONLY AFTER the stills pass. "
                         "This video is an AUTHORED variant, never tracked motion.",
                     size=SIZE, sha=SHA)),
    code(GPU_CELL), code(BLENDER_CELL), code(REASSEMBLE_CELL),
    code(BAKE_OFACE_CELL),
    *full_render_cells("adri_face_oface.blend", "oface"),
    download_md("render_oface.mp4 + render_log_oface.json"),
    cleanup_cell(),
])
json.dump(c, open(f"{OUT}/colab_adri143_oface_full.ipynb", "w"), indent=1)

# validate all three parse as notebooks
for f in ["colab_adri143_v2_stills.ipynb", "colab_adri143_v2_full.ipynb",
          "colab_adri143_oface_full.ipynb"]:
    d = json.load(open(f"{OUT}/{f}"))
    ncode = sum(1 for cell in d["cells"] if cell["cell_type"] == "code")
    print(f, "cells:", len(d["cells"]), "code:", ncode, "nbformat:", d["nbformat"])
print("built 3 notebooks in", OUT)
