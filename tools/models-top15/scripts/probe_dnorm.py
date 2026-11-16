#!/usr/bin/env python3
"""Measure the lying-vs-standing discriminator d_norm from a pose CSV.
d_norm = (ankle_y - hip_y) / shoulder-to-ankle 2D distance (image coords,
y=0 top). Standing (pelvis above feet) -> d_norm ~0.55-0.62. Lying
(pelvis on the floor) -> d_norm ~0.03. Used by retarget_top15_v5.py.
Usage: python3 probe_dnorm.py <pose.csv> [label]
"""
import csv, math, sys

def load(path):
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get("detected") == "1":
                rows.append(r)
    return rows

def dnorm(r):
    try:
        hip_y = (float(r["l_hip_y"]) + float(r["r_hip_y"])) / 2
        ank_y = (float(r["l_ankle_y"]) + float(r["r_ankle_y"])) / 2
        ank_v = (float(r["l_ankle_v"]) + float(r["r_ankle_v"])) / 2
        sh_y = (float(r["l_shoulder_y"]) + float(r["r_shoulder_y"])) / 2
        sh_x = (float(r["l_shoulder_x"]) + float(r["r_shoulder_x"])) / 2
        ank_x = (float(r["l_ankle_x"]) + float(r["r_ankle_x"])) / 2
    except (KeyError, ValueError):
        return None
    if ank_v < 0.1:
        return None
    dist = math.hypot(ank_x - sh_x, ank_y - sh_y)
    if dist < 1e-6:
        return None
    return (ank_y - hip_y) / dist

if __name__ == "__main__":
    rows = load(sys.argv[1])
    vals = sorted(v for v in (dnorm(r) for r in rows) if v is not None)
    n = len(vals)
    def pct(p):
        return vals[min(n - 1, int(p * n))]
    print("%s: n=%d/%d median=%.3f p10=%.3f p90=%.3f min=%.3f max=%.3f" % (
        sys.argv[2] if len(sys.argv) > 2 else sys.argv[1],
        n, len(rows), vals[n // 2], pct(0.10), pct(0.90), vals[0], vals[-1]))
