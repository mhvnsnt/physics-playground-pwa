#!/usr/bin/env python3
"""Side-by-sides: v1-ON (left) vs v2-ON (right), matched crops anchored on the
hair mass bbox of each frame, banners carrying each side's own measured
inside + maxPen from its measures-after.json. Numbers are read from the JSONs
at build time — never hand-typed."""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = '/home/hatch/workspace/_afro-refit-20261110'
V1D = '/home/hatch/workspace/_collision-20261109/proof/megami-afro-v1'
V2D = f'{ROOT}/proof/megami-afro-v2'
OUT = f'{V2D}/side-by-side'
os.makedirs(OUT, exist_ok=True)

m1 = {e['frame']: e for e in json.load(open(f'{V1D}/measures-after.json'))}
m2 = {e['frame']: e for e in json.load(open(f'{V2D}/measures-after.json'))}

try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 21)
    FONT_S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)
except Exception:
    FONT = ImageFont.load_default(); FONT_S = FONT

PHASE = {0: 'settled', 30: 'head turn', 44: 'head turn (v2 peak inside)',
         60: 'head turn', 90: 'settle', 120: 'torso sway', 150: 'settle'}

def hair_bbox(im):
    a = np.asarray(im.convert('RGB')).astype(int)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    hair = (R < 115) & (G < 100) & (B < 95) & (R > B)
    ys, xs = np.where(hair)
    m = ys < 720
    ys, xs = ys[m], xs[m]
    return xs.min(), xs.max(), ys.min(), ys.max()

def matched_crop(path):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    xmin, xmax, ymin, ymax = hair_bbox(im)
    hw = xmax - xmin
    cx = (xmin + xmax) / 2
    cw = min(W, hw * 1.28)
    ch = cw * 1.30
    x0 = max(0, min(W - cw, cx - cw / 2))
    y0 = max(0, min(H - ch, ymin - 0.05 * H))
    crop = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize((512, int(512 * ch / cw)), Image.LANCZOS)

def build(n):
    left = matched_crop(f'{V1D}/frames-after/f{n:03d}.png')
    right = matched_crop(f'{ROOT}/proof/megami-afro-v2/frames-after/f{n:03d}.png')
    h = left.height
    banner_h, label_h = 46, 34
    canvas = Image.new('RGB', (1024, banner_h + label_h + h), (16, 14, 22))
    d = ImageDraw.Draw(canvas)
    d.text((12, 12), f'FRAME {n:03d} — {PHASE.get(n, "")}   ·   v1 pre-fit (left) vs v2 refit (right), collision ON both', fill=(235, 230, 220), font=FONT_S)
    e1, e2 = m1[n], m2[n]
    d.text((12, banner_h + 7), f'V1: inside {e1["inside"]:,} · maxPen {e1["maxPenM"]*1000:.1f} mm', fill=(255, 190, 120), font=FONT)
    d.text((524, banner_h + 7), f'V2: inside {e2["inside"]:,} · maxPen {e2["maxPenM"]*1000:.1f} mm', fill=(150, 220, 255), font=FONT)
    canvas.paste(left, (0, banner_h + label_h))
    canvas.paste(right, (512, banner_h + label_h))
    d.line([(512, banner_h + label_h), (512, banner_h + label_h + h)], fill=(200, 200, 200), width=2)
    out = f'{OUT}/sbs-{n:03d}.png'
    canvas.save(out)
    print(out, 'v1', e1['inside'], round(e1['maxPenM'] * 1000, 1), '| v2', e2['inside'], round(e2['maxPenM'] * 1000, 1))

for n in [int(x) for x in sys.argv[1:]] or [0, 30, 44, 60, 90, 120, 150]:
    build(n)
