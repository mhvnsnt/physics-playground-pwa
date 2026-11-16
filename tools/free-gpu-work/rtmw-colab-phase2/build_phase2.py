#!/usr/bin/env python3
"""Build the Phase 2 Colab GPU notebooks: 2504 (group, repaired f171),
894 (f300), 507 (f240). Same proven pattern as the 897 pilot
(build_notebook.py in rtmw-colab-pilot/) — reuse, do not hand-write.

Run: python3 build_phase2.py   (writes the 3 .ipynb files next to this file)
Sizes + SHA256 are read from disk at build time, so the notebook's
verify cell checks exactly what is on the VM now.

Per video:
  2504: persons 4, resume f171 (REPAIRED checkpoint, NEVER the torn dir),
        total 1971, probe 30 frames (171-200), full remainder 1800 frames.
  894:  persons 1, resume f300, total 2072, probe 30 (300-329), full 1772.
  507:  persons 1, resume f240, total 263, only 23 frames left — the
        probe IS the full remainder (no separate 30-frame probe possible).
Pass bar for every probe: <= 2.0 s/frame (897 measured 0.142 s/f on the
same T4; CPU baselines 2504 22.76 / 894 14.99 / 507 18.26 s/f).
"""
import hashlib
import json
import os

VM = os.path.expanduser("~/workspace/video-mocap")
OUTDIR = os.path.dirname(os.path.abspath(__file__))

MODELS = ["face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"]
SCRIPTS = ["track_rtmw.py", "tracklib_v2.py", "mocap_pipeline.py"]

# vid -> (persons, resume_frame, total_frames, checkpoint_dir_name, cpu_baseline_s_f)
VIDS = {
    "2504": (4, 171, 1971, "checkpoint-repaired-f171", 22.76),
    "894": (1, 300, 2072, "checkpoint", 14.99),
    "507": (1, 240, 263, "checkpoint", 18.26),
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def file_rec(path):
    return (os.path.getsize(path), sha256(path))


def checkpoint_files(vid, ckdir):
    d = os.path.join(VM, f"video{vid}", "rtmw", ckdir)
    names = sorted(os.listdir(d))
    return [(n, file_rec(os.path.join(d, n))) for n in names]


def build(vid):
    persons, resume, total, ckdir, cpu_base = VIDS[vid]
    vdir = os.path.join(VM, f"video{vid}")
    need = {}
    need[f"v{vid}.mp4"] = (*file_rec(os.path.join(vdir, f"v{vid}.mp4")), f"video{vid}")
    for m in MODELS:
        need[m] = (*file_rec(os.path.join(vdir, m)), f"video{vid}")
    for s in SCRIPTS:
        need[s] = (*file_rec(os.path.join(VM, s)), ".")
    ck = checkpoint_files(vid, ckdir)
    # sanity: every CSV in the checkpoint has resume data rows
    for name, (size, _sha) in ck:
        if name.endswith(".csv"):
            with open(os.path.join(vdir, "rtmw", ckdir, name)) as f:
                rows = sum(1 for _ in f) - 1
            assert rows == resume, f"{name}: {rows} rows, expected {resume}"
    total_bytes = sum(v[0] for v in need.values()) + sum(v[0] for _n, v in ck)
    n_files = len(need) + len(ck)

    probe_frames = min(30, total - resume)
    probe_end = resume + probe_frames
    is_probe_only_full = (total - resume) <= 30  # 507: probe == full remainder

    md1 = f"""# RTMW on free Colab GPU — Phase 2: video {vid}
{'**GROUP TRACK — 4 persons.** ' if persons > 1 else ''}**What this does:** resumes the RTMW body track for video {vid} from its
f{resume} checkpoint on a free Colab Tesla T4, using `track_rtmw.py
--device cuda --resume ...`. MediaPipe face/hands stay on CPU inside
the same script. Resume checkpoint: `{ckdir}/` — this is the VERIFIED
{'REPAIRED checkpoint (frames 0-170; the torn f210 checkpoint is NEVER used)' if vid == '2504' else 'checkpoint'}.

**Pass bar:** the probe must run at **<= 2.0 s/frame** (CPU baseline
{vid}: {cpu_base} s/f; the 897 pilot measured 0.142 s/f on the same T4).
If the probe is slower, STOP after the probe cell and report back.

**Cells in order:** 1 GPU check -> 2 installs + CUDA check -> 3 arrange
granted files + SHA verify -> 4 probe ({probe_frames} frames) -> 5 full
remainder ({total - resume} frames, only if the probe passed) -> 6 verify
+ download. Download the zip IMMEDIATELY — Colab sessions do not survive.
{'**507 NOTE:** only 23 frames are left, so the probe cell IS the full remainder — there is no separate cell 5.' if is_probe_only_full else ''}
"""

    c_gpu = "!nvidia-smi\n!python3 --version"

    c_install = """# rtmlib pulls onnxruntime (CPU) as a dependency; installing
# onnxruntime-gpu AFTER it replaces the CPU build with the GPU build,
# which is what rtmlib needs for device=cuda. pip will warn about the
# dependency change — that warning is expected, ignore it.
!pip install -q rtmlib==0.0.16 mediapipe opencv-python-headless numpy
!pip install -q onnxruntime-gpu
import onnxruntime as ort, mediapipe
print('providers:', ort.get_available_providers())
assert 'CUDAExecutionProvider' in ort.get_available_providers(), 'NO CUDA EXECUTION PROVIDER — stop here, the GPU is not usable for RTMW'
print('mediapipe', mediapipe.__version__)
print('CUDA provider present — RTMW can run on the T4')"""

    need_lit = "{\n" + ",\n".join(
        f" {n!r}: ({size}, {sha!r}, {dest!r})" for n, (size, sha, dest) in need.items()
    ) + "\n}"
    ck_lit = "{\n" + ",\n".join(
        f" {n!r}: ({size}, {sha!r})" for n, (size, sha) in ck
    ) + "\n}"

    c_arrange = f"""# Arrange the granted files into the layout track_rtmw.py expects:
#   /content/track_rtmw.py, tracklib_v2.py, mocap_pipeline.py  (scripts)
#   /content/video{vid}/v{vid}.mp4 + the 3 MediaPipe model files
#   /content/video{vid}/rtmw/{ckdir}/ + the {len(ck)} checkpoint files (f{resume})
# Grant all {n_files} files in ONE batch (~{total_bytes / 1e6:.1f} MB). Sizes + SHA256 below are
# the coordinator-verified values from the VM — any mismatch stops us.
import os, glob, hashlib, shutil

NEED = {need_lit}
CK = {ck_lit}
def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
def find(name):
    hits = [h for h in glob.glob('/content/**/' + name, recursive=True)
            if '/video{vid}/' not in h and h != '/content/' + name]
    if not hits:
        raise FileNotFoundError('granted file not found: ' + name)
    return hits[0]
os.makedirs('/content/video{vid}/rtmw/{ckdir}', exist_ok=True)
ok = True
for name, (size, sha, dest) in NEED.items():
    dst = '/content/' + (dest + '/' if dest != '.' else '') + name
    if not os.path.exists(dst):
        shutil.copy2(find(name), dst)
    got_size, got_sha = os.path.getsize(dst), sha256(dst)
    good = got_size == size and got_sha == sha
    ok &= good
    print(('OK  ' if good else 'FAIL'), name, got_size, got_sha[:12])
for name, (size, sha) in CK.items():
    dst = '/content/video{vid}/rtmw/{ckdir}/' + name
    if not os.path.exists(dst):
        shutil.copy2(find(name), dst)
    got_size, got_sha = os.path.getsize(dst), sha256(dst)
    good = got_size == size and got_sha == sha
    ok &= good
    print(('OK  ' if good else 'FAIL'), 'checkpoint/' + name, got_size, got_sha[:12])
assert ok, 'a file failed size/SHA verification — stop, do not run the track'
print('ALL {n_files} FILES VERIFIED — checkpoint is f{resume}/{total}, ready to resume')"""

    persons_flag = f" --persons {persons}" if persons > 1 else ""
    resume_path = f"/content/video{vid}/rtmw/{ckdir}"
    probe_cmd = (
        f"!cd /content && PYTHONDONTWRITEBYTECODE=1 python3 track_rtmw.py --vid {vid} "
        f"--mode performance --device cuda{persons_flag} --resume {resume_path} "
        f"--max-frames {probe_end} --out-dir /content/video{vid}/rtmw_gpu_probe 2>&1 | "
        f"grep -E \"resume|TRACK DONE|frame [0-9]+/{total}|s_per_frame\" | tail -20"
    )
    if is_probe_only_full:
        c_probe = f"""# PROBE = FULL REMAINDER for 507: only {total - resume} frames are left
# (f{resume}-{total - 1}), so this cell runs them all. Bar: <= 2.0 s/f.
{probe_cmd}
import json
d = json.load(open('/content/video{vid}/rtmw_gpu_probe/v{vid}_rtmw_track.json'))
spf = d['s_per_frame']
print(f"RESULT: frames={{d['frames']}} resumed_from={{d.get('resumed_from_frame')}} det P1={{d['rtmw_det']['P1']}}/{total} s/f={{spf}}")
print(f"CPU baseline {vid}: {cpu_base} s/f  ->  speedup = {{{cpu_base}/spf:.1f}}x")
print('PASS — download the zip in the next cell' if spf <= 2.0 else 'FAIL: not fast enough — report the s/f back')"""
        c_full = """# No separate full-remainder cell for 507 — the probe cell already ran
# the last 23 frames. Go straight to the verify + download cell.
print('507 has no separate full cell — probe cell was the full remainder')"""
    else:
        c_probe = f"""# PROBE: resume from f{resume}, track {probe_frames} frames only ({resume}-{probe_end - 1}), GPU.
# This must come in at <= 2.0 s/frame (CPU baseline {cpu_base} s/f).
# The probe writes to its own out-dir so the full run stays clean.
{probe_cmd}
import json
d = json.load(open('/content/video{vid}/rtmw_gpu_probe/v{vid}_rtmw_track.json'))
spf = d['s_per_frame']
print(f"PROBE RESULT: frames={{d['frames']}} resumed_from={{d.get('resumed_from_frame')}} s/f={{spf}}")
print(f"CPU baseline {vid}: {cpu_base} s/f  ->  speedup = {{{cpu_base}/spf:.1f}}x")
print('PROBE PASS — run the full-remainder cell next' if spf <= 2.0 else 'PROBE FAIL — STOP, do not run the full cell, report the s/f back')"""
        c_full = f"""# FULL REMAINDER — run ONLY if the probe cell said PASS (<= 2.0 s/f).
# Resumes from the SAME f{resume} checkpoint (not the probe output) and runs
# frames {resume}-{total - 1}: {total - resume} frames, ~{(total - resume) * 0.15 / 60:.0f}-{(total - resume) * 0.5 / 60:.0f} min on a T4 at the 897 probe rate.
!cd /content && PYTHONDONTWRITEBYTECODE=1 python3 track_rtmw.py --vid {vid} --mode performance --device cuda{persons_flag} --resume {resume_path} --max-frames {total} --out-dir /content/video{vid}/rtmw_gpu 2>&1 | grep -E "resume|TRACK DONE|checkpoint frame|frame [0-9]+/{total}" | tail -30
import json
d = json.load(open('/content/video{vid}/rtmw_gpu/v{vid}_rtmw_track.json'))
print(f"FULL RUN: frames={{d['frames']}} s/f={{d['s_per_frame']}} (new frames only)")
print(f"CPU would have needed ~{{(total - resume) * {cpu_base} / 60:.0f}} min for these {total - resume} frames; GPU took ~{{(total - resume) * d['s_per_frame'] / 60:.1f}} min")"""

    kinds = ["pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params"]
    if persons > 1:
        names = [f"v{vid}_{k}_P{p}.csv" for k in kinds for p in range(1, persons + 1)]
    else:
        names = [f"v{vid}_{k}.csv" for k in kinds]
    names_lit = "[" + ", ".join(repr(n) for n in names) + "]"
    out_dir = f"/content/video{vid}/rtmw_gpu_probe" if is_probe_only_full else f"/content/video{vid}/rtmw_gpu"
    zip_name = f"rtmw_{vid}_gpu.zip"
    c_download = f"""# Verify the output, then download IMMEDIATELY (sessions die).
import csv, json, os
OUT = '{out_dir}'
for name in {names_lit}:
    with open(os.path.join(OUT, name), newline='') as f:
        n = sum(1 for _ in f) - 1
    print(name, n, 'rows', 'OK' if n == {total} else 'MISMATCH — report back')
d = json.load(open(os.path.join(OUT, 'v{vid}_rtmw_track.json')))
print('track json: frames', d['frames'], 's/f', d['s_per_frame'], 'det', d['rtmw_det'])
!cd /content && zip -r {zip_name} video{vid}/rtmw_gpu{'_probe' if is_probe_only_full else ''} > /dev/null && ls -la {zip_name}
from google.colab import files
files.download('{zip_name}')
print('DOWNLOADED — hand the zip to the coordinator for the local gate/overlay/viewer stages')"""

    cells = []
    for src, typ in [(md1, "markdown"), (c_gpu, "code"), (c_install, "code"),
                     (c_arrange, "code"), (c_probe, "code"), (c_full, "code"),
                     (c_download, "code")]:
        cells.append({"cell_type": typ, "metadata": {},
                      "source": src.splitlines(keepends=True),
                      **({"execution_count": None, "outputs": []} if typ == "code" else {})})
    nb = {"nbformat": 4, "nbformat_minor": 5,
          "metadata": {"kernelspec": {"display_name": "Python 3", "name": "python3"},
                       "language_info": {"name": "python", "version": "3.11.0"},
                       "accelerator": "GPU"},
          "cells": cells}
    path = os.path.join(OUTDIR, f"colab_rtmw_{vid}.ipynb")
    with open(path, "w") as f:
        json.dump(nb, f, indent=1)
    print(f"wrote {path} ({len(cells)} cells, {n_files} files, {total_bytes} bytes)")
    return {"vid": vid, "persons": persons, "resume": resume, "total": total,
            "ckdir": ckdir, "n_files": n_files, "total_bytes": total_bytes,
            "probe_frames": probe_frames, "full_frames": total - resume}


if __name__ == "__main__":
    summary = [build(v) for v in ("2504", "894", "507")]
    with open(os.path.join(OUTDIR, "phase2_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("phase2_summary.json written")
