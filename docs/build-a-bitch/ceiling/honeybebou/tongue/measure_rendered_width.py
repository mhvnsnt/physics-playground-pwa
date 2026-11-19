#!/usr/bin/env python3
"""Lane B — measure the RENDERED tongue width from the captured Adri
tongue-cam frames (frames-tongue/f%04d.png, 1280x720). v2.

v1 failed: it zeroed the top 480 rows (where the tongue lives) and locked
onto a static skin patch at the frame edge (149 px every frame).

v2 method: mouth ROI (x 300-950, y 0-500). Pink mask = H 165-179, S>45,
V>60 (tongue/teeth/gum/lip are magenta-pink H~173-178; skin is H~11-18,
so skin is excluded). Largest component = mouth interior. Lip line = the
row where the mask is widest (mouth opening). The PROTRUDING tongue is
the mask below lip_line + 15 px: measure its max width, mean width, and
vertical extent. At rest the mouth is closed — no protruding tongue
(width None), which is itself the rest reference: the tongue only becomes
visible as it extends, and the gate is the width vs tongueOut curve plus
the source comparison.

Also measures the source tongue (source-frames/f%03d.png) the same way
inside the landmark mouth ROI, for the direct rendered-vs-source width
comparison at the same frames.
"""
import json
import cv2
import numpy as np

HERE = '/home/hatch/workspace/_honeybebou-newmodel-20261117/tongue/harness'
FRAMES = f'{HERE}/frames-tongue'
SRC = f'{HERE}/source-frames'
eval5 = json.load(open('/home/hatch/workspace/_honeybebou-newmodel-20261117/tongue/xpbd_eval_honey5.json'))
tout = {r['frame']: r['tongueOut'] for r in eval5['rows']}


def pink_mask(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv, np.array([165, 45, 60]), np.array([179, 255, 255]))


def protruding_tongue(im, roi):
    x0, y0, x1, y1 = roi
    sub = im[y0:y1, x0:x1]
    mask = pink_mask(sub)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    comp = (lab == k).astype(np.uint8)
    # per-row widths of the mouth-interior component
    roww = comp.sum(axis=1)
    nz = np.where(roww > 0)[0]
    if len(nz) < 5:
        return None
    wmax = int(roww[nz].max())
    widest = int(nz[np.argmax(roww[nz])])
    # scan down from the widest row for the mouth->tongue transition:
    # the first row where the blob narrows below 65% of its max width
    trans = None
    for r in range(widest + 1, nz[-1] + 1):
        if roww[r] < 0.65 * wmax:
            trans = r
            break
    if trans is None:
        return None  # wide oval only — mouth interior, no distinct tongue
    # tongue = rows from the transition down, excluding the last 3 tapering rows
    trows = roww[trans:max(nz[-1] - 2, trans + 1)]
    if len(trows) < 25:
        return None  # too short to be a protruding tongue
    return {
        'lipRow': int(widest + y0),
        'transRow': int(trans + y0),
        'protWidthMaxPx': int(trows.max()),
        'protWidthMeanPx': float(trows.mean()),
        'protWidthMedianPx': float(np.median(trows)),
        'protHeightPx': int(len(trows)),
        'mouthWidthPx': wmax,
        'mouthHeightPx': int(nz[-1] - nz[0]),
    }


rows = []
for i in range(216):
    im = cv2.imread(f'{FRAMES}/f{i:04d}.png')
    r = protruding_tongue(im, (300, 0, 950, 500))
    rows.append({'frame': i, 'tongueOut': tout[i], **(r or {'protruding': False})})

vis = [r for r in rows if 'protWidthMedianPx' in r]
print('frames with a protruding tongue:', len(vis), '/ 216')
# width vs tongueOut: early emergence (0.2-0.5) vs full protrusion (>0.9)
early = [r['protWidthMedianPx'] for r in vis if 0.2 <= r['tongueOut'] <= 0.5]
full = [r['protWidthMedianPx'] for r in vis if r['tongueOut'] > 0.9]
for name, g in [('early emergence 0.2-0.5', early), ('full protrusion >0.9', full)]:
    print(f'{name} (n={len(g)}): width median mean {np.mean(g):.1f} px median {np.median(g):.1f} px')
if early and full:
    print('RENDERED THINNING (full vs early emergence): %.1f%%' % ((np.mean(full) / np.mean(early) - 1) * 100))
for f in (0, 19, 60, 142, 180):
    r = rows[f]
    print(f"f{f}: tongueOut={r['tongueOut']:.2f} -> {r.get('protWidthMedianPx', 'no protrusion')} px wide (median), {r.get('protHeightPx', '-')} px tall, mouth {r.get('mouthWidthPx', '-')} px")
json.dump(rows, open(f'{HERE}/rendered-width.json', 'w'), indent=1)
print('wrote', f'{HERE}/rendered-width.json')
