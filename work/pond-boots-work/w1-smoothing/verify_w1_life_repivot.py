#!/usr/bin/env python3
"""Verify the W1 LIFE+REPIVOT render — full 236 frames (Blender 1868-2103).
Adapted from verify_w1feetend_zoom.py (2026-11-07/08) for the combined
re-render. Checks, all measured from the rendered PNGs:
  1. completeness: all 236 frame files exist, 540x960.
  2. body bbox: CHROMATIC mask (skin pink / hair green) — the floor,
     step and grey background are neutral grey and excluded, so the
     bbox is the BODY, not the 6x6 floor plane. Min margin to any
     frame edge across the whole clip (cut-off check).
  3. frame-diff: mean abs pixel diff between consecutive frames —
     top spikes (snaps / camera pops) listed with frame numbers.
  4. contact sheets: 15 consecutive frames per sheet (16 sheets).
Usage: python3 verify_w1_life_repivot.py
"""
import json
import os
import numpy as np
from PIL import Image, ImageDraw

W = "/home/hatch/workspace/pond-boots-work/w1-smoothing"
FRAMES = os.path.join(W, "frames-w1-life-repivot")
OUT = os.path.join(W, "life-repivot-verify")
os.makedirs(OUT, exist_ok=True)

frames = list(range(1868, 2104))
missing = [f for f in frames if not os.path.exists(os.path.join(FRAMES, f"frame_{f:04d}.png"))]
print(f"frames present: {len(frames) - len(missing)}/236  missing: {missing[:10]}")

prev = None
diffs = []
bboxes = []
min_margin = {"left": 999, "right": 999, "top": 999, "bottom": 999}
worst_edge = None
for f in frames:
    p = os.path.join(FRAMES, f"frame_{f:04d}.png")
    if not os.path.exists(p):
        continue
    im = np.asarray(Image.open(p).convert("RGB"), dtype=np.int16)
    assert im.shape == (960, 540, 3), (f, im.shape)
    # body mask: chromatic (skin R>G>B, hair G>R) or very dark (hair
    # shadows). Neutral grey floor/step/background excluded.
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    chroma = np.maximum(np.abs(r - g), np.abs(g - b))
    mask = (chroma > 12) | (im.max(axis=2) < 110)
    ys, xs = np.where(mask)
    if len(xs):
        x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
        bboxes.append((f, x0, x1, y0, y1, x1 - x0 + 1, y1 - y0 + 1))
        m = {"left": x0, "right": 539 - x1, "top": y0, "bottom": 959 - y1}
        for k, v in m.items():
            if v < min_margin[k]:
                min_margin[k] = v
                worst_edge = (f, k, v, x0, x1, y0, y1)
    if prev is not None:
        d = float(np.abs(im - prev).mean())
        diffs.append((f - 1, f, d))
    prev = im

diffs_sorted = sorted(diffs, key=lambda t: -t[2])
med = float(np.median([d for _, _, d in diffs]))
print(f"frame-diff median={med:.3f} mean={float(np.mean([d for _, _, d in diffs])):.3f} "
      f"max={diffs_sorted[0][2]:.3f} (frames {diffs_sorted[0][0]}->{diffs_sorted[0][1]})")
print("top 10 diffs (prev->cur : value):")
for a, b, d in diffs_sorted[:10]:
    print(f"  {a}->{b}: {d:.3f}")
print(f"body bbox min margin to frame edge over all frames: {min_margin}  worst: {worst_edge}")
ws = [b[5] for b in bboxes]; hs = [b[6] for b in bboxes]
print(f"body bbox width px: min {min(ws)} max {max(ws)} median {int(np.median(ws))}")
print(f"body bbox height px: min {min(hs)} max {max(hs)} median {int(np.median(hs))}")
widest = max(bboxes, key=lambda b: b[5]); tallest = max(bboxes, key=lambda b: b[6])
print(f"widest frame: {widest}   tallest frame: {tallest}")

report = {
    "frames_present": len(frames) - len(missing),
    "missing": missing,
    "frame_diff_median": med,
    "frame_diff_mean": float(np.mean([d for _, _, d in diffs])),
    "frame_diff_max": diffs_sorted[0][2],
    "frame_diff_max_pair": [diffs_sorted[0][0], diffs_sorted[0][1]],
    "top10_diffs": [[a, b, round(d, 3)] for a, b, d in diffs_sorted[:10]],
    "min_margin": min_margin,
    "worst_edge": worst_edge,
    "bbox_width_min_max_median": [min(ws), max(ws), int(np.median(ws))],
    "bbox_height_min_max_median": [min(hs), max(hs), int(np.median(hs))],
    "widest_frame": list(widest),
    "tallest_frame": list(tallest),
}
with open(os.path.join(OUT, "verify.json"), "w") as fh:
    json.dump(report, fh, indent=2)

CH = 15
for si in range(0, len(frames), CH):
    chunk = frames[si:si + CH]
    tw, th = 180, 320
    sheet = Image.new("RGB", (tw * 5, th * 3), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        im = Image.open(os.path.join(FRAMES, f"frame_{f:04d}.png")).convert("RGB")
        im = im.resize((tw, th))
        x, y = (i % 5) * tw, (i // 5) * th
        sheet.paste(im, (x, y))
        dr.text((x + 4, y + 4), f"f{f}", fill=(255, 255, 0))
    sheet.save(os.path.join(OUT, f"sheet_{si // CH + 1:02d}_f{chunk[0]}-{chunk[-1]}.png"))
print(f"sheets written: {len(range(0, len(frames), CH))} in {OUT}")
print("verify.json written")
