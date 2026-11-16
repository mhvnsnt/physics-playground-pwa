#!/usr/bin/env python3
"""Splice variant-B (backward-tracked) opening rows into canonical CSVs.

Replaces pose + body_params rows for frames 0-29 ONLY. Face/hands/blendshapes/
eyes_lips unchanged (all variants found 0 detections in 0-60 there — genuinely
too small at distance; first face frame stays f420, first hands f174).
Backs up originals to *.csv.pre-lockfix first. Verifies the f29->f30 seam.
"""
import csv, os, math, shutil
BASE = "/home/hatch/workspace/video-mocap/video454"

def load(path):
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)

def save(path, fields, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)

for name in ["v454_pose.csv", "v454_body_params.csv"]:
    src = os.path.join(BASE, name)
    bak = src + ".pre-lockfix"
    if not os.path.exists(bak):
        shutil.copy2(src, bak)
        print(f"backed up {name} -> {bak}")

for name, fixname in [("v454_pose.csv", "lockfix/B_bwd_pose.csv"),
                      ("v454_body_params.csv", "lockfix/B_bwd_body_params.csv")]:
    fields, rows = load(os.path.join(BASE, name))
    _, fix = load(os.path.join(BASE, fixname))
    fixmap = {int(r["frame"]): r for r in fix}
    by_frame = {int(r["frame"]): r for r in rows}
    replaced = 0
    for f in range(0, 30):
        new = {k: fixmap[f].get(k, "") for k in fields}
        # keep the canonical t column format (fix already has it)
        by_frame[f] = new
        replaced += 1
    rows = [by_frame[i] for i in sorted(by_frame)]
    save(os.path.join(BASE, name), fields, rows)
    print(f"{name}: replaced {replaced} rows (frames 0-29)")

# seam check: nose jump f29(B) -> f30(original)
fields, rows = load(os.path.join(BASE, "v454_pose.csv"))
by_frame = {int(r["frame"]): r for r in rows}
n29 = (float(by_frame[29]["nose_x"]), float(by_frame[29]["nose_y"]))
n30 = (float(by_frame[30]["nose_x"]), float(by_frame[30]["nose_y"]))
print(f"seam nose jump f29->f30: {math.hypot(n29[0]-n30[0], n29[1]-n30[1]):.4f}")

# before/after counts
for name in ["v454_pose.csv", "v454_body_params.csv"]:
    fields, rows = load(os.path.join(BASE, name))
    key = "detected" if "detected" in fields else "pose_detected"
    first = sum(1 for r in rows[:30] if r[key] in ("1", "True", "true"))
    all_ = sum(1 for r in rows if r[key] in ("1", "True", "true"))
    print(f"{name}: first30={first}/30 overall={all_}/{len(rows)}")
