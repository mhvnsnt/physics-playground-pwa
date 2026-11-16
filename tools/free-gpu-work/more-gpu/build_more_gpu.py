#!/usr/bin/env python3
"""Build the Round-2 free-GPU launch package (2026-11-08).

Top pick: Lightning AI Studios (private workspace, no card to sign up).
Probe-first: Kaggle (best terms on paper, 7 session deaths Nov 6-7).
Fallback: Colab retry after quota reset (packages already exist).

Generates, in this directory:
  lightning_rtmw_2504.ipynb   — RTMW 2504 resume (f171, 4 persons, 1800 left)
  kaggle_rtmw_2504.ipynb      — same job, Kaggle paths
  lightning_blender_tail.ipynb — Daldri tail-motion GPU render (job #1)
  render_daldri_tail_motion_gpu.py — GPU-adapted tail script (paths + Cycles GPU)
  daldri_tail_motion.blend.partaa/ab/ac — blend split for browser grants
  more_gpu_manifest.json      — upload manifest (sizes + SHA256)

Adapted from the proven Phase-2 Colab notebooks (same NEED/CK SHA tables,
same probe bar <= 2.0 s/f). One real fix carried over: the Colab 2504
full-run cell referenced undefined `total`/`resume` in its final print —
both are now defined before use.

Validation: nbformat parse + ast.parse of every code cell + no leftover
'/content/' or 'google.colab' in the Lightning/Kaggle notebooks.
"""
import ast
import hashlib
import json
import os
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
GPU = os.path.dirname(HERE)          # ~/workspace/free-gpu-work
SRC2504 = os.path.join(GPU, "rtmw-colab-phase2", "colab_rtmw_2504.ipynb")
SRCBLEND = os.path.join(GPU, "colab_blender_render.ipynb")
TAIL_ORIG = os.path.expanduser("~/workspace/daldri-work/tail-motion/render_daldri_tail_motion.py")
TAIL_BLEND = os.path.expanduser("~/workspace/daldri-work/daldri_tail_motion.blend")
TAIL_BLEND_SHA = "5ac3c76965dee8f78e53996cb3b0d534095bf465a15c935d8eb1f39bf78ca373"
TAIL_BLEND_SIZE = 110699853


def load_nb(path):
    import nbformat
    return nbformat.read(path, as_version=4)


def src(nb, i):
    return "".join(nb["cells"][i]["source"])


def set_src(nb, i, text):
    nb["cells"][i]["source"] = text


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- RTMW job
RTMW_HEADER = """# RTMW on {platform} — video 2504 (resume from f171)
**GROUP TRACK — 4 persons.** Resumes the RTMW body track for video 2504 from its
f171 checkpoint on a {gpu_name}, using `track_rtmw.py --device cuda --resume ...`.
MediaPipe face/hands stay on CPU inside the same script. Resume checkpoint:
`checkpoint-repaired-f171/` — the VERIFIED REPAIRED checkpoint (frames 0-170;
the torn f210 checkpoint is NEVER used).

**Pass bar:** the probe must run at **<= 2.0 s/frame** (CPU baseline 2504:
22.76 s/f; the 897 Colab pilot measured 0.142 s/f on a T4). If the probe is
slower, STOP after the probe cell and report back.

**Uploads:** grant the 33 Phase-2 files (~27.0 MB, same sizes + SHA256 as the
Colab Phase-2 notebook — the verify cell checks every one). {upload_note}

**Cells in order:** 1 GPU check -> 2 installs + CUDA check -> 3 arrange
files + SHA verify -> 4 probe (30 frames) -> 5 full remainder (1800 frames,
only if the probe passed) -> 6 verify + zip + download. Download the zip
IMMEDIATELY — {session_note}
"""


def build_rtmw(platform, gpu_name, workdir, upload_note, session_note, out_name):
    nb = load_nb(SRC2504)
    set_src(nb, 0, RTMW_HEADER.format(platform=platform, gpu_name=gpu_name,
                                      upload_note=upload_note, session_note=session_note))
    # Cell 3: arrange + verify, WORKDIR-based (original was /content-based).
    cell3 = src(nb, 3)
    cell3 = cell3.replace(
        "# Arrange the granted files into the layout track_rtmw.py expects:\n"
        "#   /content/track_rtmw.py, tracklib_v2.py, mocap_pipeline.py  (scripts)\n"
        "#   /content/video2504/v2504.mp4 + the 3 MediaPipe model files\n"
        "#   /content/video2504/rtmw/checkpoint-repaired-f171/ + the 26 checkpoint files (f171)\n"
        "# Grant all 33 files in ONE batch (~27.0 MB). Sizes + SHA256 below are\n"
        "# the coordinator-verified values from the VM — any mismatch stops us.\n",
        "# Arrange the granted files into the layout track_rtmw.py expects:\n"
        "#   WORKDIR/track_rtmw.py, tracklib_v2.py, mocap_pipeline.py  (scripts)\n"
        "#   WORKDIR/video2504/v2504.mp4 + the 3 MediaPipe model files\n"
        "#   WORKDIR/video2504/rtmw/checkpoint-repaired-f171/ + the 26 checkpoint files (f171)\n"
        "# Grant all 33 files (~27.0 MB). Sizes + SHA256 below are the\n"
        "# coordinator-verified values from the VM — any mismatch stops us.\n"
        "WORKDIR = %r\n" % workdir)
    cell3 = cell3.replace("glob.glob('/content/**/' + name, recursive=True)",
                          "glob.glob(WORKDIR + '/**/' + name, recursive=True)")
    cell3 = cell3.replace("if '/video2504/' not in h and h != '/content/' + name]",
                          "if '/video2504/' not in h and h != WORKDIR + '/' + name]")
    cell3 = cell3.replace("os.makedirs('/content/video2504/rtmw/checkpoint-repaired-f171', exist_ok=True)",
                          "os.makedirs(WORKDIR + '/video2504/rtmw/checkpoint-repaired-f171', exist_ok=True)")
    cell3 = cell3.replace("dst = '/content/' + (dest + '/' if dest != '.' else '') + name",
                          "dst = WORKDIR + '/' + (dest + '/' if dest != '.' else '') + name")
    cell3 = cell3.replace("dst = '/content/video2504/rtmw/checkpoint-repaired-f171/' + name",
                          "dst = WORKDIR + '/video2504/rtmw/checkpoint-repaired-f171/' + name")
    set_src(nb, 3, cell3)

    # Cell 4: probe — WORKDIR paths.
    cell4 = src(nb, 4)
    cell4 = cell4.replace("!cd /content && ", "!cd $WORKDIR 2>/dev/null || cd {0} && ".format(workdir))
    cell4 = cell4.replace("/content/video2504/rtmw/checkpoint-repaired-f171",
                          "{0}/video2504/rtmw/checkpoint-repaired-f171".format(workdir))
    cell4 = cell4.replace("/content/video2504/rtmw_gpu_probe",
                          "{0}/video2504/rtmw_gpu_probe".format(workdir))
    cell4 = cell4.replace("json.load(open('/content/video2504/rtmw_gpu_probe/v2504_rtmw_track.json'))",
                          "json.load(open('{0}/video2504/rtmw_gpu_probe/v2504_rtmw_track.json'))".format(workdir))
    set_src(nb, 4, cell4)

    # Cell 5: full remainder — WORKDIR paths + fix the undefined total/resume bug.
    cell5 = src(nb, 5)
    cell5 = cell5.replace("!cd /content && ", "!cd $WORKDIR 2>/dev/null || cd {0} && ".format(workdir))
    cell5 = cell5.replace("/content/video2504/rtmw/checkpoint-repaired-f171",
                          "{0}/video2504/rtmw/checkpoint-repaired-f171".format(workdir))
    cell5 = cell5.replace("/content/video2504/rtmw_gpu",
                          "{0}/video2504/rtmw_gpu".format(workdir))
    cell5 = cell5.replace("json.load(open('/content/video2504/rtmw_gpu/v2504_rtmw_track.json'))",
                          "json.load(open('{0}/video2504/rtmw_gpu/v2504_rtmw_track.json'))".format(workdir))
    cell5 = cell5.replace(
        "print(f\"FULL RUN: frames={d['frames']} s/f={d['s_per_frame']} (new frames only)\")",
        "total, resume = 1971, 171  # frames in the clip / first resumed frame\n"
        "print(f\"FULL RUN: frames={d['frames']} s/f={d['s_per_frame']} (new frames only)\")")
    set_src(nb, 5, cell5)

    # Cell 6: verify + zip + download (no google.colab on either platform).
    cell6 = src(nb, 6)
    cell6 = cell6.replace("OUT = '/content/video2504/rtmw_gpu'",
                          "OUT = '{0}/video2504/rtmw_gpu'".format(workdir))
    cell6 = cell6.replace("!cd /content && zip -r rtmw_2504_gpu.zip video2504/rtmw_gpu > /dev/null && ls -la rtmw_2504_gpu.zip",
                          "!cd {0} && zip -r rtmw_2504_gpu.zip video2504/rtmw_gpu > /dev/null && ls -la rtmw_2504_gpu.zip".format(workdir))
    cell6 = cell6.replace(
        "from google.colab import files\nfiles.download('rtmw_2504_gpu.zip')\n"
        "print('DOWNLOADED — hand the zip to the coordinator for the local gate/overlay/viewer stages')",
        "print('ZIP READY — {0}')\n"
        "print('Hand rtmw_2504_gpu.zip to the coordinator for the local gate/overlay/viewer stages')".format(
            "download rtmw_2504_gpu.zip from the Studio Files panel (right-click -> Download)"
            if platform.startswith("Lightning") else
            "download rtmw_2504_gpu.zip from the notebook Output panel"))
    set_src(nb, 6, cell6)
    nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    out = os.path.join(HERE, out_name)
    import nbformat
    nbformat.write(nb, out)
    return out


# ---------------------------------------------------------------- Blender tail job
TAIL_HEADER = """# Daldri tail motion — Blender GPU render ({platform})
**Job #1 in the GPU render queue — BUT CHECK FIRST.** This notebook renders the
Daldri twin-tail sway clip (96 frames @ 24 fps, 4.0 s loop, back 3/4 view,
clothes OFF, textured, hair on, feet on the floor, bright plain background).
It uses the working COPY `daldri_tail_motion.blend` — never an original.

**CHECK BEFORE YOU RENDER:** if the local agent has already finished the tail
video (an mp4 in `~/workspace/daldri-work/tail-motion/`), SKIP this notebook and
move to the next job in the queue (Adri 454 walk resume from frame 396, then
Kimiko v151 full 160-frame render). Do not render the same clip twice.

**Uploads:** `daldri_tail_motion.blend` arrives as 3 split parts (~37 MB each —
browser grants cap at ~80 MB a batch, so grant 2 parts, then 1 part);
`render_daldri_tail_motion_gpu.py` (GPU-adapted render script) and
`assemble_video.py`. Cell 3 reassembles the blend and SHA-verifies it
(SHA256 `5ac3c769…`, 110,699,853 B).

**Cells in order:** 1 GPU check -> 2 install Blender 5.2.0 -> 3 reassemble +
verify uploads -> 4 PROBE (4 stills — LOOK at them before the full run) ->
5 FULL (96 frames, Eevee on GPU) -> 6 assemble mp4 + ffprobe -> 7 download,
then cleanup. {session_note}

**GPU note:** Eevee renders on the GPU by nature. The Cycles option in cell 5
uses the GPU too — the gpu script sets `cycles.device = "GPU"` (the local
script hard-codes CPU, which is why this adapted copy exists).
"""


def build_tail(platform, workdir, session_note):
    nb = load_nb(SRCBLEND)
    # Keep cells 1 (GPU check) and 2 (Blender install) as templates, re-path them.
    set_src(nb, 0, TAIL_HEADER.format(platform=platform, session_note=session_note))
    c1 = src(nb, 1)
    c1 = c1.replace("print('blender on PATH:', shutil.which('blender'))",
                    "print('blender on PATH:', shutil.which('blender'))\nprint('workdir:', os.getcwd())" if False else
                    "print('blender on PATH:', shutil.which('blender'))")
    set_src(nb, 1, c1)
    c2 = src(nb, 2)
    c2 = c2.replace("BL = '/content/blender-5.2.0-linux-x64/blender'",
                    "BL = '{0}/blender-5.2.0-linux-x64/blender'".format(workdir))
    c2 = c2.replace("tar -xf /tmp/blender.tar.xz -C /content/",
                    "tar -xf /tmp/blender.tar.xz -C {0}/".format(workdir))
    set_src(nb, 2, c2)
    # Cell 3: reassemble blend parts + verify uploads.
    set_src(nb, 3, """# 3. Reassemble the split blend + check the uploads.
# The blend arrives as 3 parts (browser grants cap at ~80 MB a batch).
import glob, hashlib, os, shutil, subprocess
WORKDIR = {0!r}
BLEND_SHA = '5ac3c76965dee8f78e53996cb3b0d534095bf465a15c935d8eb1f39bf78ca373'
BLEND_SIZE = 110699853
parts = sorted(glob.glob(WORKDIR + '/daldri_tail_motion.blend.part*'))
print('parts found:', parts)
assert len(parts) == 3, 'need all 3 blend parts before rendering'
blend = WORKDIR + '/daldri_tail_motion.blend'
if not os.path.exists(blend):
    with open(blend, 'wb') as out:
        for p in parts:
            with open(p, 'rb') as f:
                shutil.copyfileobj(f, out)
    print('reassembled', blend)
h = hashlib.sha256()
with open(blend, 'rb') as f:
    for b in iter(lambda: f.read(1 << 20), b''):
        h.update(b)
print('blend size', os.path.getsize(blend), 'sha', h.hexdigest()[:12])
assert os.path.getsize(blend) == BLEND_SIZE and h.hexdigest() == BLEND_SHA, \\
    'blend FAILED size/SHA verification — stop, do not render'
for p in [WORKDIR + '/render_daldri_tail_motion_gpu.py', WORKDIR + '/assemble_video.py']:
    print(p, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '-')
    assert os.path.exists(p), 'missing upload: ' + p
print('ALL UPLOADS VERIFIED — ready to render')
""".format(workdir))
    # Cell 4: PROBE render (4 stills).
    set_src(nb, 4, """# 4. PROBE — render stills at frames 1/25/49/73, Eevee on GPU.
# STOP after this cell and LOOK at the 4 stills (tail-motion/probe_f*.png):
# both tails must visibly sway in different directions across the frames.
# Only run cell 5 if the probe stills look right.
!mkdir -p {0}/tail-motion/frames
!{0}/blender-5.2.0-linux-x64/blender -b {0}/daldri_tail_motion.blend --python {0}/render_daldri_tail_motion_gpu.py -- probe eevee 64
!ls -lh {0}/tail-motion/probe_f*.png {0}/tail-motion/daldri_tail_motion_log_probe.json
""".format(workdir))
    # Cell 5: FULL render (96 frames, Eevee GPU). Cycles-GPU variant as comment.
    set_src(nb, 5, """# 5. FULL — 96 frames, Eevee on GPU (fast; Cycles-GPU variant below).
# Run ONLY if the probe stills looked right.
!{0}/blender-5.2.0-linux-x64/blender -b {0}/daldri_tail_motion.blend --python {0}/render_daldri_tail_motion_gpu.py -- full eevee 64
!ls {0}/tail-motion/frames | wc -l
!cat {0}/tail-motion/daldri_tail_motion_log_full.json | python3 -c "import json,sys; d=json.load(sys.stdin); print('frames_rendered', d.get('frames_rendered'), 'tip spread L/R', d.get('tip_x_spread_L'), d.get('tip_x_spread_R'))"
# Cycles-GPU variant (slower, prettier) — run INSTEAD of the Eevee line above:
# !{0}/blender-5.2.0-linux-x64/blender -b {0}/daldri_tail_motion.blend --python {0}/render_daldri_tail_motion_gpu.py -- full cycles 64
""".format(workdir))
    # Cell 6: assemble mp4 + ffprobe.
    set_src(nb, 6, """# 6. Assemble the video from the rendered frames.
!python3 {0}/assemble_video.py {0}/tail-motion/frames {0}/daldri_tail_motion.mp4 24
!ls -lh {0}/daldri_tail_motion.mp4
!ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 {0}/daldri_tail_motion.mp4
""".format(workdir))
    # Cell 7: cleanup after download.
    set_src(nb, 7, """# 7. CLEANUP — run ONLY AFTER you have downloaded the video
# (daldri_tail_motion.mp4) + daldri_tail_motion_log_full.json to your own machine.
# This deletes the private model copy from the GPU machine.
# Do not skip this step. Verify the deletion printed below.
!rm -rf {0}/daldri_tail_motion.blend {0}/daldri_tail_motion.blend.part* {0}/tail-motion/frames
!ls {0}/daldri_tail_motion.blend 2>&1 | head -1
print('GPU-side model copy deleted.')
""".format(workdir))
    # Replace the old trailing markdown with the report-back checklist.
    nb["cells"] = nb["cells"][:8]
    import nbformat
    nb["cells"].append(nbformat.v4.new_markdown_cell(
        "**When it finishes, download BEFORE cleanup:**\n"
        "`daldri_tail_motion.mp4` + `daldri_tail_motion_log_full.json` — download BEFORE "
        "the session ends.\n"
        "Then run cell 7 (cleanup) and confirm the deletion line.\n"
        "Report back: route used, real render time from the log, frame count (must be 96), "
        "ffprobe output, tip X spread L/R from the log, deletion confirmed."))
    nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    out = os.path.join(HERE, "lightning_blender_tail.ipynb")
    import nbformat
    nbformat.write(nb, out)
    return out


# ---------------------------------------------------------------- GPU tail script
def build_tail_script():
    orig = open(TAIL_ORIG).read()
    assert 'scene.cycles.device = "CPU"' in orig
    assert 'COPY = "/home/hatch/workspace/daldri-work/daldri_tail_motion.blend"' in orig
    new = orig.replace(
        '"""Daldri twin-tail motion clip — author tail sway on her own rig, render a\n'
        'loopable ~4 s video (96 frames @ 24 fps), back 3/4 view, clothes off.\n',
        '"""Daldri twin-tail motion clip — GPU-ADAPTED COPY of render_daldri_tail_motion.py.\n'
        'Changes vs the local script (only these three):\n'
        '  1. Paths come from env vars TAIL_WORKDIR / TAIL_BLEND (default: current dir),\n'
        '     so it runs on a GPU Studio instead of the VM\'s /home/hatch paths.\n'
        '  2. Cycles renders on the GPU (device = "GPU" + CUDA devices enabled) —\n'
        '     the local script hard-codes cycles.device = "CPU".\n'
        '  3. Eevee path unchanged (Eevee is GPU by nature).\n'
        'Everything else — toggles, motion authoring, checks, camera — is identical.\n'
        '\n'
        'Loopable ~4 s video (96 frames @ 24 fps), back 3/4 view, clothes off.\n')
    new = new.replace(
        'COPY = "/home/hatch/workspace/daldri-work/daldri_tail_motion.blend"\n'
        'OUTDIR = "/home/hatch/workspace/daldri-work/tail-motion"',
        'WORKDIR = os.environ.get("TAIL_WORKDIR", os.getcwd())\n'
        'COPY = os.environ.get("TAIL_BLEND", os.path.join(WORKDIR, "daldri_tail_motion.blend"))\n'
        'OUTDIR = os.path.join(WORKDIR, "tail-motion")')
    new = new.replace(
        '    scene.cycles.device = "CPU"\n',
        '    scene.cycles.device = "GPU"\n'
        '    # Enable the GPU for Cycles (the local script hard-codes CPU).\n'
        '    prefs = bpy.context.preferences.addons.get("cycles")\n'
        '    if prefs is not None:\n'
        '        cprefs = prefs.preferences\n'
        '        cprefs.compute_device_type = "CUDA"\n'
        '        for dev in cprefs.devices:\n'
        '            dev.use = True\n'
        '        print("CYCLES GPU devices:", [(d.name, d.use) for d in cprefs.devices])\n')
    out = os.path.join(HERE, "render_daldri_tail_motion_gpu.py")
    open(out, "w").write(new)
    return out, orig, new


# ---------------------------------------------------------------- split blend
def split_blend():
    parts = []
    with open(TAIL_BLEND, "rb") as f:
        data = f.read()
    assert len(data) == TAIL_BLEND_SIZE and hashlib.sha256(data).hexdigest() == TAIL_BLEND_SHA
    chunk = 40 * 1024 * 1024
    for i in range(0, len(data), chunk):
        name = os.path.join(HERE, "daldri_tail_motion.blend.part%s" % chr(ord("a") + len(parts)))
        with open(name, "wb") as out:
            out.write(data[i:i + chunk])
        parts.append(name)
    return parts


# ---------------------------------------------------------------- validation
def validate(path):
    import nbformat
    nb = nbformat.read(path, as_version=4)
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "code":
            # Notebook cells legitimately contain !shell lines (nvidia-smi,
            # pip, blender, ffmpeg) — strip those before the Python parse.
            py_lines = [ln for ln in "".join(c["source"]).splitlines()
                        if not ln.lstrip().startswith(("!", "%"))]
            ast.parse("\n".join(py_lines))
    text = open(path).read()
    assert "google.colab" not in text, path
    assert "/content/" not in text, path
    return len(nb["cells"])


def main():
    outs = {}
    outs["lightning_rtmw_2504"] = build_rtmw(
        "Lightning AI Studios", "Lightning T4 (16 GB)",
        "/teamspace/studios/this_studio/rtmw2504",
        "Upload via the Studio Files panel (drag the 33 files into the rtmw2504 folder).",
        "Lightning Studios restart every 4 hours — the 2504 run is ~10 min, so it fits easily; download the zip before the restart.",
        "lightning_rtmw_2504.ipynb")
    outs["kaggle_rtmw_2504"] = build_rtmw(
        "Kaggle (probe first)", "Kaggle 2x T4 (16 GB each)",
        "/kaggle/working",
        "Grant the 33 files via Add Data, or attach them as a private dataset — notebook visibility must be Private.",
        "Kaggle sessions run up to 12 hours; the 2504 run is ~10 min. Internet must be ON.",
        "kaggle_rtmw_2504.ipynb")
    outs["lightning_blender_tail"] = build_tail(
        "Lightning AI Studios", "/teamspace/studios/this_studio/tailjob",
        "Lightning Studios restart every 4 hours — the 96-frame Eevee render fits inside one Studio session; download before the restart.")
    script, orig, new = build_tail_script()
    outs["tail_gpu_script"] = script
    # sanity: only the three intended changes differ from the original
    import difflib
    diff = [l for l in difflib.unified_diff(orig.splitlines(), new.splitlines(), lineterm="") if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
    print("tail script diff lines:", len(diff))
    parts = split_blend()
    outs["blend_parts"] = parts
    for name, path in outs.items():
        if isinstance(path, list):
            for p in path:
                print(name, os.path.basename(p), os.path.getsize(p), sha256(p)[:12])
        else:
            print(name, os.path.basename(path), os.path.getsize(path), sha256(path)[:12])
    for nb_path in [outs["lightning_rtmw_2504"], outs["kaggle_rtmw_2504"], outs["lightning_blender_tail"]]:
        print("validated", os.path.basename(nb_path), validate(nb_path), "cells")
    ast.parse(open(script).read())
    print("validated tail gpu script (ast.parse OK)")
    # reassembly check of the split parts
    joined = b"".join(open(p, "rb").read() for p in parts)
    assert hashlib.sha256(joined).hexdigest() == TAIL_BLEND_SHA and len(joined) == TAIL_BLEND_SIZE
    print("blend parts reassemble to the verified SHA — OK")
    manifest = {"built": "2026-11-08", "files": {}}
    for root, _, files in os.walk(HERE):
        for fn in sorted(files):
            if fn.startswith("build_more_gpu") or fn == "more_gpu_manifest.json":
                continue
            p = os.path.join(root, fn)
            manifest["files"][os.path.relpath(p, HERE)] = {
                "size": os.path.getsize(p), "sha256": sha256(p)}
    json.dump(manifest, open(os.path.join(HERE, "more_gpu_manifest.json"), "w"), indent=2)
    print("manifest written:", len(manifest["files"]), "files")


if __name__ == "__main__":
    main()
