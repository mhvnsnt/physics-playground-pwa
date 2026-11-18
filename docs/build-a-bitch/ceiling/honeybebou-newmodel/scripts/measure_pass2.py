#!/usr/bin/env python3
"""Pass 2 refinements for contaminated pass-1 samples. Same sources.
Fixes: tongue pink rim (pink-dominant search in tongue bbox), blue teardrop
(stricter blue dominance), shadow orange (just below lower lid, not midway
to cheek), braces metal (low-saturation grey in teeth band), plus
outlier-trimmed aggregates for cyan nose + forehead white.
Writes refined values into MEASURED-COLORS.json under "refined".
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
        return flm_by_i[i]
    for d in range(1, 60):
        if i - d in flm_by_i:
            return flm_by_i[i - d]
        if i + d in flm_by_i:
            return flm_by_i[i + d]
    raise RuntimeError(i)

def px(flm, idx):
    x, y, _ = flm[idx]
    return int(round(x * W)), int(round(y * H))

def med_region(img, box, pred, step=1):
    x0, y0, x1, y1 = box
    vals = []
    for yy in range(y0, y1, step):
        for xx in range(x0, x1, step):
            p = img.getpixel((xx, yy))[:3]
            if pred(p):
                vals.append(p)
    if not vals:
        return None, 0
    vals.sort()
    n = len(vals)
    return tuple(vals[n // 2][c] for c in range(3)), n

def hx(rgb):
    return "#%02X%02X%02X" % rgb if rgb else None

ref = {}
for fi, fname in KEYS.items():
    img = Image.open(os.path.join(WORK, fname)).convert("RGB")
    flm = nearest_flm(fi)
    r = {}
    # tongue pink rim: pink-dominant pixels inside tongue bbox
    tb = tong_by_i.get(fi)
    if tb and tb.get("green_px", 0) > 5000:
        cx, cy = int(tb["cx"]), int(tb["cy"])
        got, n = med_region(img, (cx - 180, cy - 320, cx + 180, cy + 420),
                            lambda p: p[0] > 130 and p[0] - p[1] > 45 and p[0] - p[2] > 25 and p[1] < 150,
                            step=2)
        r["tongue_pink_rim"] = got
        r["tongue_pink_rim_n"] = n
        # tongue green highlight: 95th-percentile green-channel pixels
        vals = []
        for yy in range(cy - 320, cy + 420, 3):
            for xx in range(cx - 150, cx + 150, 3):
                p = img.getpixel((xx, yy))[:3]
                if p[1] > 110 and p[1] > p[0] + 40 and p[1] > p[2] + 30:
                    vals.append(p)
        vals.sort(key=lambda p: p[1])
        if vals:
            r["tongue_green_bright_p95"] = list(vals[int(len(vals) * 0.95)])
    # blue teardrop: strict blue dominance in cheek bands
    for side, box in (("L", (60, 950, 320, 1250)), ("R", (1120, 950, 1380, 1250))):
        got, n = med_region(img, box,
                            lambda p: p[2] > p[0] + 40 and p[2] > p[1] + 15 and p[2] > 110,
                            step=1)
        r["blue_teardrop_strict_%s" % side] = got
        r["blue_teardrop_strict_n_%s" % side] = n
    # shadow orange: 8-16px below lower lid (145 L / 374 R)
    for side, lid in (("L", 145), ("R", 374)):
        lx, ly = px(flm, lid)
        got, n = med_region(img, (lx - 30, ly + 8, lx + 30, ly + 18),
                            lambda p: p[0] > 150 and p[0] - p[2] > 25 and p[1] > 90,
                            step=1)
        r["shadow_orange_lid_%s" % side] = got
    # braces metal: low-saturation mid-grey in teeth band below upper lip
    ux, uy = px(flm, 13)
    got, n = med_region(img, (ux - 150, uy + 12, ux + 150, uy + 75),
                        lambda p: max(p) - min(p) < 28 and 70 < sum(p) / 3 < 175,
                        step=1)
    r["braces_metal_grey"] = got
    r["braces_metal_grey_n"] = n
    ref[fi] = r
    print("f%d:" % fi, {k: (hx(tuple(v)) if isinstance(v, list) else v)
                        for k, v in r.items()})

# trimmed aggregates: cyan nose + forehead white from pass 1, dropping outliers
m1 = json.load(open(os.path.join(OUT, "MEASURED-COLORS.json")))
def trim_median(frame_list, key):
    vals = [m1["per_frame"][str(f)]["colors_hex"][key] for f in frame_list]
    vals = [v for v in vals if v]
    rgbs = [[int(v[i:i + 2], 16) for i in (1, 3, 5)] for v in vals]
    return [int(statistics.median([c[ch] for c in rgbs])) for ch in range(3)]

cyan = trim_median([72, 108, 144, 180, 215], "cyan_nose_tip")
fore = trim_median([0, 36, 72, 108, 144], "white_base_forehead")
lips = trim_median([0, 108, 144], "lip_hot_pink_upper")
print("cyan nose trimmed (f72-215):", hx(tuple(cyan)))
print("forehead white trimmed (f0-144):", hx(tuple(fore)))
print("lip hot pink trimmed (f0/108/144):", hx(tuple(lips)))

agg2 = {}
for k in ["tongue_pink_rim", "tongue_green_bright_p95", "blue_teardrop_strict_L",
          "blue_teardrop_strict_R", "shadow_orange_lid_L", "shadow_orange_lid_R",
          "braces_metal_grey"]:
    vals = [ref[f][k] for f in ref if isinstance(ref[f].get(k), list)]
    if vals:
        agg2[k] = [int(statistics.median([v[c] for v in vals])) for c in range(3)]
print("refined aggregates:", {k: hx(tuple(v)) for k, v in agg2.items()})

m1["refined_pass2"] = {
    "note": "Pass 2 fixes contaminated pass-1 samples (see method). "
            "tongue_pink_rim: pink-dominant search in tongue bbox. "
            "blue_teardrop_strict: B>R+40, B>G+15. "
            "shadow_orange_lid: 8-18px below lower lid. "
            "braces_metal_grey: low-saturation mid-grey in teeth band.",
    "per_frame": {str(f): {k: (hx(tuple(v)) if isinstance(v, list) else v)
                           for k, v in ref[f].items()} for f in ref},
    "aggregate_hex": {k: hx(tuple(v)) for k, v in agg2.items()},
    "trimmed_aggregates_hex": {
        "cyan_nose_tip_f72_215": hx(tuple(cyan)),
        "white_base_forehead_f0_144": hx(tuple(fore)),
        "lip_hot_pink_upper_f0_108_144": hx(tuple(lips)),
    },
    "dropped_outliers": {
        "cyan_nose_tip": "f0 #495982 + f36 #42090B dropped — landmark offset (f0 used f2 landmarks, f36 used f26; head moved)",
        "white_base_forehead": "f180 #7F4539 + f215 #6F2E24 dropped — forehead covered by hair in final frames",
        "lip_hot_pink": "f36/f180/f215 dropped — landmark fell on teeth/dark mouth interior",
        "tongue_pink_edge_L_R_pass1": "superseded — samples landed on green/yellow transition, not the pink rim",
        "shadow_orange_pass1": "superseded — midway lid-to-cheek point landed on white base, not the orange band",
        "braces_metal_upper_pass1": "superseded — teeth-band box caught pink lip highlights",
    },
}
json.dump(m1, open(os.path.join(OUT, "MEASURED-COLORS.json"), "w"), indent=1)
print("MEASURED-COLORS.json updated")
