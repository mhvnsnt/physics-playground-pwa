#!/usr/bin/env python3
"""Assemble honeybebou TWO-HAND side-by-side: reel (left) + Adri face render (right).
Lane 4, Honeybebou new-model program, 2026-11-17. Adapted from the v2 script
(~/workspace/_honeybebou-face-20261117/render/assemble_side_by_side_v2.py).

Layout: both panels 720 high. Left = reel scaled 405x720 (1440x2560 portrait,
no stretch, no crop — face already fills the frame). Right = Adri 1280x720.
Canvas 1686x720 (1 px black col at right — libx264 yuv420p needs even width).
Labels burned: SOURCE (left), ADRI TWO-HAND (right).
Outputs: honeybebou-adri-twohand-side-by-side-20261117.mp4 (30fps, 216f, 7.2s, crf 18)
+ honeybebou-adri-twohand-filmstrip-20261117.png (12 frames across the arc).
Run from the lane workdir after the face capture completes (all 216 frames present).
Source reel frames: /tmp/honeybebou-reel/frames/ (405x720, f0001..f0216, 1-based;
re-extracted from release honeybebou-face-20261117 reel.mp4, sha e53b3008...,
after the 2026-11-17 VM restart wiped /tmp).
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAPTURE = os.path.join(HERE, 'capture')
REEL = '/tmp/honeybebou-reel/frames/f%04d.png'   # 405x720, f0001..f0216 (1-based)
ADRI = os.path.join(CAPTURE, 'frames-twohand', 'f%04d.png')  # 1280x720, f0000..f0215 (0-based)
OUT = os.path.join(CAPTURE, 'honeybebou-adri-twohand-side-by-side-20261117.mp4')
STRIP = os.path.join(CAPTURE, 'honeybebou-adri-twohand-filmstrip-20261117.png')
TMP = os.path.join(CAPTURE, 'tmp')
N = 216

missing = [i for i in range(N)
           if not (os.path.exists(os.path.join(CAPTURE, 'frames-twohand', 'f%04d.png' % i))
                   and os.path.getsize(os.path.join(CAPTURE, 'frames-twohand', 'f%04d.png' % i)) > 20000)]
if missing:
    print('MISSING Adri frames:', len(missing), missing[:10])
    sys.exit(2)
missing_reel = [i for i in range(1, N + 1)
                if not os.path.exists('/tmp/honeybebou-reel/frames/f%04d.png' % i)]
if missing_reel:
    print('MISSING reel frames:', len(missing_reel))
    sys.exit(2)

fc = (
    "[0:v]drawtext=text='SOURCE':x=12:y=12:fontsize=28:fontcolor=white:"
    "box=1:boxcolor=black@0.55:boxborderw=6[l];"
    "[1:v]drawtext=text='ADRI TWO-HAND':x=1080:y=12:fontsize=28:fontcolor=white:"
    "box=1:boxcolor=black@0.55:boxborderw=6[r];"
    "[l][r]hstack=inputs=2,pad=1686:720:0:0[out]"
)
cmd = ['ffmpeg', '-y', '-v', 'error',
       '-framerate', '30', '-i', REEL,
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
os.makedirs(TMP, exist_ok=True)
tiles = []
for i in sel:
    tmp = os.path.join(TMP, 'strip2_%03d.png' % i)
    subprocess.run(['ffmpeg', '-y', '-v', 'error',
                    '-i', '/tmp/honeybebou-reel/frames/f%04d.png' % (i + 1),
                    '-i', os.path.join(CAPTURE, 'frames-twohand', 'f%04d.png' % i),
                    '-filter_complex',
                    "[0:v][1:v]hstack=inputs=2[out]",
                    '-map', '[out]', '-frames:v', '1', tmp], check=True)
    tiles.append(tmp)
subprocess.run(['ffmpeg', '-y', '-v', 'error'] +
               sum([['-i', t] for t in tiles], []) +
               ['-filter_complex',
                ''.join('[%d:v]scale=561:240[t%d];' % (k, k) for k in range(12)) +
                '[t0][t1][t2][t3][t4][t5][t6][t7][t8][t9][t10][t11]'
                'xstack=inputs=12:layout=0_0|561_0|1122_0|1683_0|'
                '0_240|561_240|1122_240|1683_240|0_480|561_480|1122_480|1683_480[out]',
                '-map', '[out]', '-frames:v', '1', STRIP], check=True)
print('filmstrip:', STRIP, os.path.getsize(STRIP), 'bytes')
