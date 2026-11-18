#!/usr/bin/env python3
"""Measure Honeybebou face-paint / hair / collar / tongue colors from the
source reel key frames, guided by MediaPipe 478-pt landmarks (tracked.json)
and tongue segmentation centroids (tongue.json).

Outputs (lane workdir):
  MEASURED-COLORS.json  — median RGB + hex per paint element, per key frame
  paint-swatches.png    — color chips with hex labels (own-eyes check)
Method: median of an N×N patch at each landmark-guided point (robust to
specular highlights); color-search (dominant-channel) for dots/glitter.
Key frames: f0, f36, f72, f108, f144, f180, f215 (key_f01..f07).
Landmark indices: MediaPipe Face Landmarker 478-pt (x,y normalized).
"""
import json, os, statistics
from PIL import Image

WORK = os.path.expanduser("~/workspace/_honeybebou-face-20261117")
OUT = os.path.expanduser("~/workspace/_honeybebou-newmodel-20261117/model")
KEYS = {0: "key_f01.png", 36: "key_f02.png", 72: "key_f03.png",
        108: "key_f04.png", 144: "key_f05.png", 180: "key_f06.png",
        215: "key_f07.png"}
W, H = 1440, 2560

tracked = json.load(open(os.path.join(WORK, "tracked.json")))
tongue = json.load(open(os.path.join(WORK, "tongue.json")))
flm_by_i = {f["i"]: f["flm"] for f in tracked["frames"] if "flm" in f}
tong_by_i = {f["i"]: f for f in tongue["frames"]}

def nearest_flm(i):
    if i in flm_by_i:
        return flm_by_i[i], i
    for d in range(1, 60):
        if i - d in flm_by_i:
            return flm_by_i[i - d], i - d
        if i + d in flm_by_i:
            return flm_by_i[i + d], i + d
    raise RuntimeError("no landmarks near %d" % i)

def px(flm, idx):
    x, y, _ = flm[idx]
    return int(round(x * W)), int(round(y * H))

def med_patch(img, cx, cy, r=7):
    vals = []
    for yy in range(max(0, cy - r), min(H, cy + r + 1)):
        for xx in range(max(0, cx - r), min(W, cx + r + 1)):
            vals.append(img.getpixel((xx, yy))[:3])
    vals.sort()
    n = len(vals)
    med = tuple(vals[n // 2][c] for c in range(3))
    return med

def med_region(img, box, pred=None, r=0):
    x0, y0, x1, y1 = box
    vals = []
    for yy in range(y0, y1, 2):
        for xx in range(x0, x1, 2):
            p = img.getpixel((xx, yy))[:3]
            if pred is None or pred(p):
                vals.append(p)
    if not vals:
        return None
    vals.sort()
    n = len(vals)
    return tuple(vals[n // 2][c] for c in range(3))

def hx(rgb):
    return "#%02X%02X%02X" % rgb if rgb else None

results = {}
for fi, fname in KEYS.items():
    img = Image.open(os.path.join(WORK, fname)).convert("RGB")
    assert img.size == (W, H), (fname, img.size)
    flm, used_i = nearest_flm(fi)
    r = {}
    # --- white matte base: forehead + cheek (away from dots/shadow)
    fx, fy = px(flm, 10)
    r["white_base_forehead"] = med_patch(img, fx, fy - 25)
    cx, cy = px(flm, 205)
    r["white_base_cheek_L"] = med_patch(img, cx, cy - 40)
    cx, cy = px(flm, 425)
    r["white_base_cheek_R"] = med_patch(img, cx, cy - 40)
    # --- hot-pink brow line: above brow mid (105 L / 334 R), offset up
    for side, brow in (("L", 105), ("R", 334)):
        bx, by = px(flm, brow)
        r["pink_browline_%s" % side] = med_patch(img, bx, by - 32, r=5)
    # --- shadow: pink between brow and upper lid (L: 105->159, R: 334->386)
    for side, brow, lid in (("L", 105, 159), ("R", 334, 386)):
        bx, by = px(flm, brow)
        lx, ly = px(flm, lid)
        r["shadow_pink_%s" % side] = med_patch(img, (bx + lx) // 2, (by + ly) // 2, r=6)
    # --- shadow orange under eye: between lower lid and cheek
    for side, lid, chk in (("L", 145, 205), ("R", 374, 425)):
        lx, ly = px(flm, lid)
        kx, ky = px(flm, chk)
        r["shadow_orange_%s" % side] = med_patch(img, (lx + kx) // 2, (ly + ky) // 2, r=6)
    # --- cyan nose tip
    nx, ny = px(flm, 1)
    r["cyan_nose_tip"] = med_patch(img, nx, ny, r=6)
    # --- lips (best on closed-smile frames f180/f215; still sample all)
    ux, uy = px(flm, 13)
    lx, ly = px(flm, 14)
    r["lip_hot_pink_upper"] = med_patch(img, ux, uy, r=5)
    r["lip_hot_pink_lower"] = med_patch(img, lx, ly, r=5)
    # --- blue teardrop cheek dots: color-search cheek bands
    for side, box in (("L", (60, 950, 320, 1250)), ("R", (1120, 950, 1380, 1250))):
        got = med_region(img, box, pred=lambda p: p[2] > 110 and p[2] > p[0] + 25 and p[0] < 130)
        r["blue_teardrop_%s" % side] = got
    # --- black outer-eye dots: dark pixels just outside outer corners
    for side, corner, dx in (("L", 33, -28), ("R", 263, 28)):
        ex, ey = px(flm, corner)
        got = med_region(img, (ex + dx - 12, ey - 12, ex + dx + 12, ey + 12),
                         pred=lambda p: sum(p) < 210)
        r["black_outer_dot_%s" % side] = got
    # --- silver glitter lower lid: bright pixels just below lower lid
    for side, lid in (("L", 145), ("R", 374)):
        lx, ly = px(flm, lid)
        got = med_region(img, (lx - 25, ly + 6, lx + 25, ly + 26),
                         pred=lambda p: min(p) > 150)
        r["silver_glitter_%s" % side] = got
    # --- tongue: green top (centroid) + pink edges (centroid +/- 95px x)
    tb = tong_by_i.get(fi)
    if tb and tb.get("green_px", 0) > 5000:
        cx, cy = int(tb["cx"]), int(tb["cy"])
        r["tongue_green_center"] = med_patch(img, cx, cy, r=10)
        r["tongue_green_upper"] = med_patch(img, cx, cy - 220, r=10)
        r["tongue_pink_edge_L"] = med_patch(img, cx - 105, cy + 40, r=8)
        r["tongue_pink_edge_R"] = med_patch(img, cx + 105, cy + 40, r=8)
        r["tongue_tip_y"] = tb["tip_y"]
        r["tongue_green_px"] = tb["green_px"]
    # --- hair brown: top band, dark-brown dominant pixels
    got = med_region(img, (350, 30, 1100, 260),
                     pred=lambda p: p[0] < 130 and p[0] > 40 and p[1] < 95 and p[2] < 75)
    r["hair_brown"] = got
    # --- flower clip pink (top-left, f01 area; search pink-dominant)
    got = med_region(img, (40, 120, 260, 330),
                     pred=lambda p: p[0] > 150 and p[1] < 110 and p[2] > 60 and p[2] < 170)
    r["flower_clip_pink"] = got
    # --- collar white pleats + pink lining (bottom band)
    got = med_region(img, (250, 1900, 1200, 2350),
                     pred=lambda p: min(p) > 185)
    r["collar_white"] = got
    got = med_region(img, (250, 1900, 1200, 2350),
                     pred=lambda p: p[0] > 190 and 60 < p[1] < 140 and 120 < p[2] < 210)
    r["collar_pink_lining"] = got
    # --- neck/chest skin
    got = med_region(img, (450, 2400, 1000, 2540),
                     pred=lambda p: 90 < p[0] < 220 and 50 < p[1] < 160 and 30 < p[2] < 120)
    r["skin_neck_chest"] = got
    # --- braces metal: bright grey pixels in upper-teeth band (mouth interior)
    mx, my = px(flm, 13)
    got = med_region(img, (mx - 130, my - 45, mx + 130, my + 10),
                     pred=lambda p: min(p) > 120 and abs(p[0] - p[2]) < 35 and max(p) - min(p) < 40)
    r["braces_metal_upper"] = got
    results[fi] = {"frame_file": fname, "landmarks_from_frame": used_i,
                   "colors": {k: (list(v) if isinstance(v, tuple) else v)
                              for k, v in r.items()}}

# aggregate medians across key frames (RGB channels separately, median of medians)
agg = {}
keys = set()
for fi in results:
    keys |= set(results[fi]["colors"].keys())
for k in sorted(keys):
    vals = [results[fi]["colors"][k] for fi in results
            if isinstance(results[fi]["colors"].get(k), list)]
    if vals:
        agg[k] = [int(statistics.median([v[c] for v in vals])) for c in range(3)]

out = {"source": "reel 2375345066557785 key frames f0/36/72/108/144/180/215 (1440x2560)",
       "method": "median of landmark-guided patches (MediaPipe 478-pt, tracked.json); "
                 "color-search medians for dots/glitter/clips; f36 landmarks from nearest tracked frame",
       "per_frame": {str(k): {"frame_file": v["frame_file"],
                              "landmarks_from_frame": v["landmarks_from_frame"],
                              "colors_hex": {kk: hx(tuple(vv)) if isinstance(vv, list) else vv
                                             for kk, vv in v["colors"].items()}}
                     for k, v in results.items()},
       "aggregate_median_rgb": agg,
       "aggregate_hex": {k: hx(tuple(v)) for k, v in agg.items()}}
json.dump(out, open(os.path.join(OUT, "MEASURED-COLORS.json"), "w"), indent=1)
print(json.dumps(out["aggregate_hex"], indent=1))
print("per-frame:")
for fi in sorted(results):
    print(" f%d (%s, lm f%d):" % (fi, KEYS[fi], results[fi]["landmarks_from_frame"]),
          {k: hx(tuple(v)) if isinstance(v, list) else v
           for k, v in results[fi]["colors"].items()})
