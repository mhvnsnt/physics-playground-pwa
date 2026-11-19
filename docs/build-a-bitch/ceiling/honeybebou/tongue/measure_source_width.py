#!/usr/bin/env python3
"""Lane B — source-side tongue width (same transition method as
measure_rendered_width.py) + normalized tongue/mouth ratios for Adri.

Source frames: source-frames/f%03d.png (720x1280). Mouth ROI from
tracked.json landmarks (same construction as assemble_tongue_sbs.py):
mouth centre from landmarks 61/291/13/14, w = mouth width * 1.9,
h = chin + 260 - (cy - 90). The ROI is cropped and the transition method
runs inside it; widths are reported in ROI pixels AND normalized by the
mouth width (tongue/mouth ratio) so Adri and source compare despite
different camera scales.
"""
import json
import cv2
import numpy as np

HERE = '/home/hatch/workspace/_honeybebou-newmodel-20261117/tongue/harness'
SRC = f'{HERE}/source-frames'
TRK = '/home/hatch/workspace/_honeybebou-face-20261117/tracked.json'

trk = json.load(open(TRK))
frames = trk['frames']


def lm(frame, idx):
    if 'flm' not in frame:
        return None
    p = frame['flm'][idx]
    return (p[0] * 720, p[1] * 1280)


rois = []
for f in frames:
    cL = lm(f, 61); cR = lm(f, 291); up = lm(f, 13); lo = lm(f, 14); chin = lm(f, 152)
    if None in (cL, cR, up, lo, chin):
        rois.append(None)
    else:
        cx = (cL[0] + cR[0]) / 2; cy = (up[1] + lo[1]) / 2
        w = max(cR[0] - cL[0], 1) * 1.9
        h = (chin[1] + 260 - (cy - 90))
        rois.append((cx, cy, w, h))
idxs = [i for i, r in enumerate(rois) if r]
for i, r in enumerate(rois):
    if r is None:
        prev = max([j for j in idxs if j < i], default=None)
        nxt = min([j for j in idxs if j > i], default=None)
        if prev is not None and nxt is not None:
            a = rois[prev]; b = rois[nxt]; t = (i - prev) / (nxt - prev)
            rois[i] = tuple(a[k] + (b[k] - a[k]) * t for k in range(4))
        elif prev is not None:
            rois[i] = rois[prev]
        else:
            rois[i] = rois[nxt]


def protruding_tongue_roi(im, roi):
    cx, cy, w, h = roi
    x0 = int(max(0, cx - w / 2)); x1 = int(min(im.shape[1], cx + w / 2))
    y0 = int(max(0, cy - h / 2)); y1 = int(min(im.shape[0], cy + h / 2))
    sub = im[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([165, 45, 60]), np.array([179, 255, 255]))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    comp = (lab == k).astype(np.uint8)
    roww = comp.sum(axis=1)
    nz = np.where(roww > 0)[0]
    if len(nz) < 5:
        return None
    wmax = int(roww[nz].max())
    widest = int(nz[np.argmax(roww[nz])])
    trans = None
    for r in range(widest + 1, nz[-1] + 1):
        if roww[r] < 0.65 * wmax:
            trans = r
            break
    if trans is None:
        return None
    trows = roww[trans:max(nz[-1] - 2, trans + 1)]
    if len(trows) < 25:
        return None
    return {'protWidthMedianPx': float(np.median(trows)),
            'protHeightPx': int(len(trows)), 'mouthWidthPx': wmax,
            'roiW': int(x1 - x0), 'roiH': int(y1 - y0)}


print('frame  source tongue/mouth ratio  (width px / mouth px)')
src_rows = {}
for i in range(216):
    im = cv2.imread(f'{SRC}/f{i:03d}.png')
    r = protruding_tongue_roi(im, rois[i])
    if r:
        r['ratio'] = r['protWidthMedianPx'] / r['mouthWidthPx']
        src_rows[i] = r
print('source frames with a protruding tongue:', len(src_rows), '/ 216')
for f in (0, 19, 142):
    r = src_rows.get(f)
    print(f"f{f}: source ratio={r['ratio']:.3f} ({r['protWidthMedianPx']:.0f}/{r['mouthWidthPx']} px) height {r['protHeightPx']} px" if r else f"f{f}: no protrusion detected")
# Adri ratios from rendered-width.json
adri = json.load(open(f'{HERE}/rendered-width.json'))
full = [r for r in adri if 'protWidthMedianPx' in r and r['tongueOut'] > 0.9]
ratios = [r['protWidthMedianPx'] / r['mouthWidthPx'] for r in full]
print(f"Adri full-protrusion tongue/mouth ratio: mean {np.mean(ratios):.3f} median {np.median(ratios):.3f} (n={len(ratios)})")
for f in (0, 19, 142):
    r = adri[f]
    if 'protWidthMedianPx' in r:
        print(f"Adri f{f}: ratio={r['protWidthMedianPx']/r['mouthWidthPx']:.3f} ({r['protWidthMedianPx']:.0f}/{r['mouthWidthPx']} px)")
json.dump({str(k): v for k, v in src_rows.items()}, open(f'{HERE}/source-width.json', 'w'), indent=1)
print('wrote', f'{HERE}/source-width.json')
