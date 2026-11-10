#!/usr/bin/env python3
"""audit2.py — second pass: (a) roll retention of the render FK chain
per frequency, from solve_log.json (v3) cheek offsets + anim2 frames;
(b) yaw-image branch reliability check via hip-span asymmetry timing;
(c) sm(5) box filter exact transfer at gait frequencies."""
import json
import numpy as np
V3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
FPS = 29.97; N = 188; FRONT = slice(30, 85)
t = np.arange(N) / FPS

def fitp(x, tt, f):
    w = 2 * np.pi * f
    A = np.stack([np.cos(w * tt), np.sin(w * tt), np.ones(len(tt))], axis=1)
    coef, *_ = np.linalg.lstsq(A, x, rcond=None)
    r = x - A @ coef
    return float(np.hypot(coef[0], coef[1])), float(np.arctan2(coef[1], coef[0])), float(np.sqrt(np.mean(r ** 2)))

def box_gain(w, f):
    return abs(np.sin(np.pi * f * w / FPS) / (w * np.sin(np.pi * f / FPS)))
print("box sm(5) gain: @0.94 %.3f  @1.88 %.3f | sm(3): @0.94 %.3f @1.88 %.3f | sm(7): @0.94 %.3f @1.88 %.3f" % (
    box_gain(5, 0.94), box_gain(5, 1.88), box_gain(3, 0.94), box_gain(3, 1.88), box_gain(7, 0.94), box_gain(7, 1.88)))

anim = json.load(open(f"{V3}/anim2.json")); A = anim["frames"]
Lp = np.array([f["pelvis"]["L"] for f in A])
roll_anim = -np.degrees(np.arcsin(np.clip(Lp[:, 1], -1, 1)))
log = json.load(open(f"{V3}/solve_log.json"))
diffY = np.array([e["surfDiffY"] for e in log]) * 100  # cm, cheek L-R vertical offset difference
span = 2 * 0.1295  # cheek centroid separation, m
FK_AMP = 0.5  # calibrated on v2 frontal cheek-amplitude retention (DELTA-REPORT)
for f in [0.94, 1.88]:
    a_roll, _, _ = fitp(roll_anim[FRONT], t[FRONT], f)
    a_diff, _, _ = fitp(diffY[FRONT], t[FRONT], f)
    implied_roll_amp = np.degrees((a_diff / 100.0) / span) / 2  # diff = 2*sin(roll)*span/2 ~ roll*span
    print(f"@{f} Hz frontal: anim roll amp {a_roll:.2f} deg | cheek-offset diff amp {a_diff:.2f} cm "
          f"-> roll-equivalent {implied_roll_amp:.2f} deg | retention {implied_roll_amp / a_roll:.2f} "
          f"| with FK_AMP {FK_AMP}: drive-side roll {a_roll * FK_AMP:.2f} deg equiv")
# breast offsets in the v3 log
bL = np.array([e["breastOffYL"] for e in log]) * 100
bR = np.array([e["breastOffYR"] for e in log]) * 100
for f in [0.94, 1.88]:
    aL, _, _ = fitp(bL, t, f); aR, _, _ = fitp(bR, t, f)
    print(f"breast offset Y amp @{f} Hz: L {aL:.2f} cm R {aR:.2f} cm (whole clip)")
sVL = np.array([e["surfVertL"] for e in log]) * 100
sVR = np.array([e["surfVertR"] for e in log]) * 100
for f in [0.94, 1.88]:
    aL, _, _ = fitp(sVL[FRONT], t[FRONT], f); aR, _, _ = fitp(sVR[FRONT], t[FRONT], f)
    print(f"cheek offset Y amp @{f} Hz frontal: L {aL:.2f} cm R {aR:.2f} cm")
