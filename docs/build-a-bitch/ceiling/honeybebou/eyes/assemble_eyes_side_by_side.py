#!/usr/bin/env python3
"""Assemble Lane 2 eyes proof: source eye-band (top) + Adri eyes-cam (bottom).
Layout: vertical stack, each panel 1280x720, canvas 1280x1442 (2px divider).
Top = source eye band, per-frame landmark bbox expanded to 16:9 (undistorted),
resized 1280x720. Bottom = Adri eyes-cam frame 1:1 (no crop, no resize).
Labels burned: SOURCE (top), ADRI (bottom).
Outputs: honeybebou-eyes-side-by-side-20261117.mp4 (30fps, 216f, 7.2s, crf 18)
+ honeybebou-eyes-filmstrip-20261117.png (12 frames across the arc).
Run from eyes/ after the eyes capture completes (all 216 frames present).
Source frames: /tmp/honeybebou-reel/frames/f%04d.png (405x720, 1-based —
the v2 lane's reel extraction; my own src_*.jpg + reel.mp4 were wiped from
/tmp by pressure cleanup ~01:56, so the surviving v2 frames are the source).
Adri frames: frames-eyes/f%04d.png (1280x720, 0-based).
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
EYES_DIR = HERE
SRC_DIR = '/tmp/honeybebou-reel'
ADRI = os.path.join(HERE, 'frames-eyes', 'f%04d.png')
OUT = os.path.join(HERE, 'honeybebou-eyes-side-by-side-20261117.mp4')
STRIP = os.path.join(HERE, 'honeybebou-eyes-filmstrip-20261117.png')
N = 216
SW, SH = 405, 720  # source PNG size (v2 reel frames)

missing = [i for i in range(N)
           if not (os.path.exists(os.path.join(HERE, 'frames-eyes', 'f%04d.png' % i))
                   and os.path.getsize(os.path.join(HERE, 'frames-eyes', 'f%04d.png' % i)) > 20000)]
if missing:
    print('MISSING Adri frames:', len(missing), missing[:10])
    sys.exit(2)
missing_reel = [i for i in range(1, N + 1)
                if not os.path.exists(os.path.join(SRC_DIR, 'frames', 'f%04d.png' % i))]
if missing_reel:
    print('MISSING reel frames:', len(missing_reel))
    sys.exit(2)

# Per-frame eye-band bbox from tracked.json landmarks (corners 33/133, 362/263),
# gap-filled by linear interpolation on frames without flm.
trk = json.load(open('/home/hatch/workspace/_honeybebou-face-20261117/tracked.json'))
fr = trk['frames']
box = np.full((N, 4), np.nan)  # x0, y0, x1, y1 (normalized)
for i, f in enumerate(fr):
    if 'flm' not in f:
        continue
    lm = np.array(f['flm'], float)
    xs = [lm[33][0], lm[133][0], lm[362][0], lm[263][0]]
    ys = [lm[33][1], lm[133][1], lm[362][1], lm[263][1]]
    box[i] = [min(xs) - 0.055, min(ys) - 0.085, max(xs) + 0.055, max(ys) + 0.045]
idx = np.arange(N)
for j in range(4):
    col = box[:, j]
    ok = ~np.isnan(col)
    box[:, j] = np.interp(idx, idx[ok], col[ok])
# Expand each box to 16:9 aspect (undistorted), centered on the eye midpoint.
TOP = os.path.join(HERE, 'sb-top')
os.makedirs(TOP, exist_ok=True)
for i in range(N):
    x0, y0, x1, y1 = box[i]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = x1 - x0, y1 - y0
    # target aspect 16:9 in PIXELS: (w*405)/(h*720) = 16/9 -> w/h = 3.16
    if w / max(h, 1e-6) < 3.16:
        w = h * 3.16
    else:
        h = w / 3.16
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    x0, y0 = max(0.0, x0), max(0.0, y0)
    x1, y1 = min(1.0, x1), min(1.0, y1)
    im = Image.open(os.path.join(SRC_DIR, 'frames', 'f%04d.png' % (i + 1)))
    crop = im.crop((int(x0 * SW), int(y0 * SH), int(x1 * SW), int(y1 * SH)))
    crop.resize((1280, 720), Image.LANCZOS).save(os.path.join(TOP, 't%04d.png' % i))
print('source eye-band panels built:', N)

fc = (
    "[0:v]drawtext=text='SOURCE':x=12:y=12:fontsize=28:fontcolor=white:"
    "box=1:boxcolor=black@0.55:boxborderw=6[top];"
    "[1:v]drawtext=text='ADRI':x=12:y=12:fontsize=28:fontcolor=white:"
    "box=1:boxcolor=black@0.55:boxborderw=6[bot];"
    "[top][bot]vstack=inputs=2,pad=1280:1442:0:0[out]"
)
cmd = ['ffmpeg', '-y', '-v', 'error',
       '-framerate', '30', '-start_number', '0', '-i', os.path.join(TOP, 't%04d.png'),
       '-framerate', '30', '-start_number', '0', '-i', ADRI,
       '-filter_complex', fc,
       '-map', '[out]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
       '-r', '30', OUT]
subprocess.run(cmd, check=True)
print('video:', OUT, os.path.getsize(OUT), 'bytes')
probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration,size,nb_streams',
                        '-show_entries', 'stream=width,height,r_frame_rate,codec_name,nb_frames',
                        '-of', 'json', OUT], capture_output=True, text=True)
print(probe.stdout)

# filmstrip: 12 frames across the arc (every 18f), stacked 3 rows x 4 cols.
sel = [i for i in range(0, N, 18)]
assert len(sel) == 12, sel
tiles = []
for i in sel:
    tmp = os.path.join(HERE, 'strip_eyes_%03d.png' % i)
    subprocess.run(['ffmpeg', '-y', '-v', 'error',
                    '-i', os.path.join(TOP, 't%04d.png' % i),
                    '-i', os.path.join(HERE, 'frames-eyes', 'f%04d.png' % i),
                    '-filter_complex',
                    "[0:v][1:v]vstack=inputs=2[out]",
                    '-map', '[out]', '-frames:v', '1', tmp], check=True)
    tiles.append(tmp)
# tile 4x3, each tile 1280x1440 -> scale tiles to 426x480 for the strip
subprocess.run(['ffmpeg', '-y', '-v', 'error'] +
               [x for t in tiles for x in ('-i', t)] +
               ['-filter_complex',
                ''.join('[%d:v]scale=426:480[t%d];' % (k, k) for k in range(12)) +
                '[t0][t1][t2][t3]xstack=inputs=4[r0];'
                '[t4][t5][t6][t7]xstack=inputs=4[r1];'
                '[t8][t9][t10][t11]xstack=inputs=4[r2];'
                '[r0][r1][r2]vstack=inputs=3[out]',
                '-map', '[out]', '-frames:v', '1', STRIP], check=True)
print('filmstrip:', STRIP, os.path.getsize(STRIP), 'bytes')
