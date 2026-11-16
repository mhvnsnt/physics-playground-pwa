"""Build colab_rtmw_897_pilot.ipynb — the free-Colab-GPU RTMW pilot for video 897.
Run: python3 build_notebook.py  (writes the .ipynb next to this file)
The notebook resumes 897 from its f300 checkpoint on a Colab T4 (device=cuda),
probes 30 frames first (must be <=2.0 s/f = 5x the 9.94 s/f contended CPU
baseline), then runs the remaining 552 frames and downloads the outputs.
"""
import json

MD1 = """# RTMW on free Colab GPU — pilot: video 897 (headstand, 852 frames)

**What this does:** resumes the RTMW body track for video 897 from its
f300 checkpoint (the CPU box died in a reboot) on a free Colab Tesla T4,
using `track_rtmw.py --device cuda --resume ...`. MediaPipe face/hands
stay on CPU inside the same script.

**Pass bar (set by the coordinator):** the 30-frame probe must run at
**≤ 2.0 s/frame** — that is 5x the 9.94 s/frame the CPU box managed on
897 while contended. If the probe is slower, STOP after cell 5 and
report back; do not run the full-remainder cell.

**Cells in order:** 1 GPU check → 2 installs + CUDA check → 3 arrange
granted files + SHA verify → 4 probe (30 frames) → 5 full remainder
(552 frames, only if the probe passed) → 6 verify + download.
Download the zip IMMEDIATELY — Colab sessions do not survive.
"""

C_GPU = """!nvidia-smi
!python3 --version"""

C_INSTALL = """# rtmlib pulls onnxruntime (CPU) as a dependency; installing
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

C_ARRANGE = """# Arrange the granted files into the layout track_rtmw.py expects:
#   /content/track_rtmw.py, tracklib_v2.py, mocap_pipeline.py  (scripts)
#   /content/video897/v897.mp4 + the 3 MediaPipe model files
#   /content/video897/rtmw/checkpoint/ + the 8 checkpoint files (f300)
# Grant all 15 files in ONE batch (~18.7 MB). Sizes + SHA256 below are
# the coordinator-verified values from the VM — any mismatch stops us.
import os, glob, hashlib, shutil

NEED = {  # filename -> (expected bytes, expected sha256) ; dest dir
 'v897.mp4': (5414608, 'add094780ce5b367e52ea7b05d45fe0dae6e9f48d6995ce82fcc27f0deee1d28', 'video897'),
 'face_landmarker.task': (3758596, '64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff', 'video897'),
 'hand_landmarker.task': (7819105, 'fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1', 'video897'),
 'selfie_segmenter.tflite': (249537, '191ac9529ae506ee0beefa6b2c945a172dab9d07d1e802a290a4e4038226658b', 'video897'),
 'track_rtmw.py': (39249, 'e30bb742070a717abb66e311288f3a92e807c01e188ab7aef963ddc1cac75465', '.'),
 'tracklib_v2.py': (24851, '61f33d45bf39a4f4e69c78497dbf38d35f116b0045d168b71ccc8470d7f2a1c5', '.'),
 'mocap_pipeline.py': (75538, 'ceceaac5ff8e5b53c29daf5226eb2c83504871d8256169b8484f69be0a0bbc95', '.'),
}
CK = {  # checkpoint files, all into video897/rtmw/checkpoint/
 'v897_pose.csv': (256938, '5d4f19888d3ced780d376647552d9f5f58ac9c17da69326154e0962ab0d5c994'),
 'v897_face_mesh.csv': (3608, '8188282a9c693767801221fc465d8901380878d1ec44555d383b015bec3f2ebf'),
 'v897_face_blendshapes.csv': (3608, '8188282a9c693767801221fc465d8901380878d1ec44555d383b015bec3f2ebf'),
 'v897_eyes_lips.csv': (3608, '8188282a9c693767801221fc465d8901380878d1ec44555d383b015bec3f2ebf'),
 'v897_hands.csv': (4216, '59926fb5beafdff6cd56234ca2b2f87da0369284e933303f763b14d4fe0e36ad'),
 'v897_body_params.csv': (52088, '98a3aecf35b586ab49521319b086467b4a48eb332fc6cc6afd9712b9e1cea345'),
 'v897_rtmw_track.json': (461, '315f9e29f3779b36b55c39f3cef517c2c8ec42bfe72e1804c0c3ec63d2dfb419'),
 'v897_pose_rtmw_raw.json': (994887, '4c584c467856f77bd09b44aa8fcc7067dbaba9bb61e2717edf0c553a7d3ca107'),
}
def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
def find(name):
    hits = [h for h in glob.glob('/content/**/' + name, recursive=True)
            if '/video897/' not in h and h != '/content/' + name]
    if not hits:
        raise FileNotFoundError('granted file not found: ' + name)
    return hits[0]
os.makedirs('/content/video897/rtmw/checkpoint', exist_ok=True)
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
    dst = '/content/video897/rtmw/checkpoint/' + name
    if not os.path.exists(dst):
        shutil.copy2(find(name), dst)
    got_size, got_sha = os.path.getsize(dst), sha256(dst)
    good = got_size == size and got_sha == sha
    ok &= good
    print(('OK  ' if good else 'FAIL'), 'checkpoint/' + name, got_size, got_sha[:12])
assert ok, 'a file failed size/SHA verification — stop, do not run the track'
print('ALL 15 FILES VERIFIED — checkpoint is f300/852, ready to resume')"""

C_PROBE = """# PROBE: resume from f300, track 30 frames only (300-329), GPU.
# This must come in at <= 2.0 s/frame (5x the 9.94 s/f CPU baseline).
# The probe writes to its own out-dir so the full run stays clean.
!cd /content && PYTHONDONTWRITEBYTECODE=1 python3 track_rtmw.py --vid 897 --mode performance --device cuda --resume /content/video897/rtmw/checkpoint --max-frames 330 --out-dir /content/video897/rtmw_gpu_probe 2>&1 | grep -E "resume|TRACK DONE|frame 3[0-2][0-9]/|s_per_frame" | tail -20
import json
d = json.load(open('/content/video897/rtmw_gpu_probe/v897_rtmw_track.json'))
spf = d['s_per_frame']
print(f"PROBE RESULT: frames={d['frames']} resumed_from={d.get('resumed_from_frame')} det P1={d['rtmw_det']['P1']}/330 s/f={spf}")
print(f"CPU baseline 897 (contended): 9.94 s/f  ->  speedup = {9.94/spf:.1f}x")
print('PROBE PASS: >=5x faster — run the full-remainder cell next' if spf <= 2.0 else 'PROBE FAIL: not 5x — STOP, do not run the full cell, report the s/f back')"""

C_FULL = """# FULL REMAINDER — run ONLY if the probe cell said PASS (<= 2.0 s/f).
# Resumes from the SAME f300 checkpoint (not the probe output) and runs
# frames 300-851: 552 frames, ~3-5 min on a T4 at the probe rate.
!cd /content && PYTHONDONTWRITEBYTECODE=1 python3 track_rtmw.py --vid 897 --mode performance --device cuda --resume /content/video897/rtmw/checkpoint --max-frames 852 --out-dir /content/video897/rtmw_gpu 2>&1 | grep -E "resume|TRACK DONE|checkpoint frame|frame [0-9]+/852" | tail -30
import json
d = json.load(open('/content/video897/rtmw_gpu/v897_rtmw_track.json'))
print(f"FULL RUN: frames={d['frames']} det P1={d['rtmw_det']['P1']}/852 s/f={d['s_per_frame']} (new frames only)")
print(f"CPU would have needed ~{(852-300)*9.94/60:.0f} min for these 552 frames; GPU took ~{(852-300)*d['s_per_frame']/60:.1f} min")"""

C_DOWNLOAD = """# Verify the full output, then download IMMEDIATELY (sessions die).
import csv, json, os
OUT = '/content/video897/rtmw_gpu'
for name in ['v897_pose.csv', 'v897_face_mesh.csv', 'v897_face_blendshapes.csv',
             'v897_eyes_lips.csv', 'v897_hands.csv', 'v897_body_params.csv']:
    with open(os.path.join(OUT, name), newline='') as f:
        n = sum(1 for _ in f) - 1
    print(name, n, 'rows', 'OK' if n == 852 else 'MISMATCH — report back')
d = json.load(open(os.path.join(OUT, 'v897_rtmw_track.json')))
print('track json: frames', d['frames'], 's/f', d['s_per_frame'], 'det P1', d['rtmw_det']['P1'])
!cd /content && zip -r rtmw_897_gpu.zip video897/rtmw_gpu > /dev/null && ls -la rtmw_897_gpu.zip
from google.colab import files
files.download('rtmw_897_gpu.zip')
print('DOWNLOADED — hand the zip to the coordinator for the local gate/overlay/viewer stages')"""

cells = []
for src, typ in [(MD1, 'markdown'), (C_GPU, 'code'), (C_INSTALL, 'code'),
                 (C_ARRANGE, 'code'), (C_PROBE, 'code'), (C_FULL, 'code'),
                 (C_DOWNLOAD, 'code')]:
    cells.append({'cell_type': typ,
                  'metadata': {},
                  'source': src.splitlines(keepends=True) if typ == 'code' else src.splitlines(keepends=True),
                  **({'execution_count': None, 'outputs': []} if typ == 'code' else {})})

nb = {'nbformat': 4, 'nbformat_minor': 5,
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'name': 'python3'},
                   'language_info': {'name': 'python', 'version': '3.11.0'},
                   'accelerator': 'GPU'},
      'cells': cells}
with open('colab_rtmw_897_pilot.ipynb', 'w') as f:
    json.dump(nb, f, indent=1)
print('wrote colab_rtmw_897_pilot.ipynb,', len(cells), 'cells')
