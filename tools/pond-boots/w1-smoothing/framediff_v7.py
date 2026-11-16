#!/usr/bin/env python3
"""Frame-diff + contact sheets for the v7 W1 render (same meter as the
smoothing delivery: mean abs grayscale diff on 270x480, snap = diff /
median of the surrounding 10-frame window)."""
import json
import cv2
import numpy as np
from PIL import Image
import os

FRAMES = "/home/hatch/workspace/models-do-top15/out/v471-pond-w1v7-frames"
OUT = "/home/hatch/workspace/pond-boots-work/w1-smoothing"
files = sorted(f for f in os.listdir(FRAMES) if f.endswith(".png"))
assert len(files) == 236, len(files)

diffs = []
prev = None
for f in files:
    g = cv2.imread(os.path.join(FRAMES, f), cv2.IMREAD_GRAYSCALE)
    g = cv2.resize(g, (270, 480))
    if prev is not None:
        diffs.append(float(np.mean(np.abs(g.astype(np.int16) - prev.astype(np.int16)))))
    prev = g
s = np.array(diffs)
med = float(np.median(s))
snaps = []
for i, v in enumerate(s):
    lo, hi = max(0, i - 5), min(len(s), i + 6)
    neigh = np.concatenate([s[lo:i], s[i + 1:hi]]) if i + 1 < hi else s[lo:i]
    m = np.median(neigh) if len(neigh) else med
    snaps.append(v / m if m > 0.05 else 0.0)
snaps = np.array(snaps)
res = {"n": len(s), "median": round(med, 3), "mean": round(float(np.mean(s)), 3),
       "p95": round(float(np.percentile(s, 95)), 3),
       "max": round(float(s.max()), 3),
       "near_frozen": int(np.sum(s < 0.5)),
       "top_diff": [(int(i + 1), round(float(s[i]), 2))
                    for i in np.argsort(s)[::-1][:15]],
       "top_snap": [(int(i + 1), round(float(snaps[i]), 2), round(float(s[i]), 2))
                    for i in np.argsort(snaps)[::-1][:15]]}
print(json.dumps(res, indent=1))
json.dump(res, open(os.path.join(OUT, "framediff_v7.json"), "w"), indent=1)

# contact sheets: 15 consecutive clip frames (1-indexed in the clip),
# 5 cols x 3 rows of 180x320 thumbnails.
ranges = {"start": (1, 15), "snap1_f1941": (68, 82), "peak_f1985": (112, 126),
          "snap2_f2041": (168, 182), "end": (222, 236)}
for name, (a, b) in ranges.items():
    thumbs = []
    for clip in range(a, b + 1):
        bf = 1867 + clip  # Blender frame = 1868 + (clip-1)
        im = Image.open(os.path.join(FRAMES, "frame_%04d.png" % bf))
        thumbs.append(im.resize((180, 320)))
    sheet = Image.new("RGB", (5 * 180, 3 * 320), (255, 255, 255))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % 5) * 180, (i // 5) * 320))
    p = os.path.join(OUT, "sheet_v7_%s.png" % name)
    sheet.save(p)
    print("wrote", p, sheet.size)
