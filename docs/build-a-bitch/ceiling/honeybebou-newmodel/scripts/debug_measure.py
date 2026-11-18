#!/usr/bin/env python3
"""Debug the teardrop + brow-arch measurements in the canonical composite
(dense_canonical.png) before re-running final_tps.py.

- Teardrop: sample HSV/RGB in a patch around the visible teardrops
  (~(130,480) and ~(890,480)) and find the blue blob with a loose threshold.
- Brow arch: pink pixel count per row (y-histogram) per side in y 120-380;
  the arch is the dense horizontal band, hair pink is sparse.
"""
import cv2
import numpy as np

BASE = "/home/hatch/workspace/_honeybebou-newmodel-20261117/paint-source"
comp = cv2.imread(BASE + "/dense_canonical.png")
rgb = cv2.cvtColor(comp, cv2.COLOR_BGR2RGB)
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)

print("== teardrop patches (HSV H/S/V + RGB median) ==")
for label, (cx, cy) in (("L(img-left)", (130, 480)), ("R(img-right)", (890, 480))):
    patch = hsv[cy - 12:cy + 13, cx - 12:cx + 13]
    patch_rgb = rgb[cy - 12:cy + 13, cx - 12:cx + 13]
    print(f"{label} patch centre ({cx},{cy}): HSV median "
          f"{np.median(patch.reshape(-1, 3), axis=0).astype(int)}, "
          f"RGB median {np.median(patch_rgb.reshape(-1, 3), axis=0).astype(int)}")
    # bluest pixel in the patch
    h, s, v = cv2.split(patch)
    i = np.argmax(s.astype(int) + (np.abs(h.astype(int) - 100) < 15) * 50)
    print(f"   max-sat px in patch: HSV {patch.reshape(-1, 3)[i]}, "
          f"RGB {patch_rgb.reshape(-1, 3)[i]}")

print("\n== loose teal blob search (hue 88-115, sat>30, val 40-230) ==")
teal = cv2.inRange(hsv, np.array([88, 30, 40]), np.array([115, 255, 230]))
valid = np.any(rgb > 0, axis=2)
teal = np.where(valid, teal, 0).astype(np.uint8)
for side, xlo, xhi in (("L(img-right)", 512, 1024), ("R(img-left)", 0, 512)):
    band = np.zeros_like(teal)
    band[250:700, xlo:xhi] = teal[250:700, xlo:xhi]
    n, _, stats, cents = cv2.connectedComponentsWithStats(band, 8)
    cands = [(int(stats[i, cv2.CC_STAT_AREA]), cents[i].tolist())
             for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 25]
    cands.sort(reverse=True)
    print(f"  {side}: {cands[:4]}")

print("\n== pink row histogram per side, y 120-380 (rows with most pink) ==")
pink = cv2.inRange(hsv, np.array([145, 80, 100]), np.array([175, 255, 255]))
for side, xlo, xhi in (("L(img-right)", 512, 1024), ("R(img-left)", 0, 512)):
    counts = pink[120:380, xlo:xhi].sum(axis=1) // 255
    # best 30px band
    best_y, best_n = -1, -1
    for y0 in range(0, len(counts) - 30):
        n = counts[y0:y0 + 30].sum()
        if n > best_n:
            best_n, best_y = n, y0
    print(f"  {side}: densest 30px band y={best_y + 120}-{best_y + 150} "
          f"({best_n} pink px); top rows:")
    top = np.argsort(counts)[::-1][:6]
    for t in sorted(top):
        print(f"    y={t + 120}: {counts[t]} px")
