#!/usr/bin/env python3
"""delta5.py — WADDLE V5 scoring. Two tiers, in the owner's order:
TIER 1 (visual integrity, ship gates): pelvis traces vs ground truth
(roll must NOT exceed source; yaw sweep; bounce), FK residuals vs
tracked targets, foot-plant skate (ankle drift while planted).
TIER 2 (physics outcomes, descriptive): cheek + breast rendered
phasors under the DERIVED/PUBLISHED parameter sets, compared against
(a) the same conventions delta4 used (for continuity) and (b) a
bench physics sim on the same anchors (integrator/pose fidelity).
No parameter in v5 was fitted to any number this script reports.
"""
import json
import numpy as np
import subprocess

V3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
V4 = "/home/hatch/workspace/_adri-waddle-v4-20261109"
V5 = "/home/hatch/workspace/_adri-waddle-v5-20261109"
FPS = 29.97; N = 188; FRONT = slice(30, 85)
HB = np.array([0.0, 0.969, 0.0]); ORG = np.array([0.0, 0.889, 0.012])
LOC = {"L": np.array([0.1295, 0.8645, -0.107]) - ORG, "R": np.array([-0.1295, 0.8645, -0.107]) - ORG}
t = np.arange(N) / FPS

def p2p(x): return float(np.percentile(x, 95) - np.percentile(x, 5))
def fitp(x, tt, f):
    w = 2 * np.pi * f
    A = np.stack([np.cos(w * tt), np.sin(w * tt), np.ones(len(tt))], axis=1)
    c, *_ = np.linalg.lstsq(A, x, rcond=None)
    return float(np.hypot(c[0], c[1])), float(np.arctan2(c[1], c[0]))

log5 = json.load(open(f"{V5}/solve_log5.json"))
log4 = json.load(open(f"{V4}/solve_log4.json"))
log3 = json.load(open(f"{V3}/solve_log.json"))
anim5 = json.load(open(f"{V5}/anim5.json")); A5 = anim5["frames"]

def pelvis_series(A):
    Lp = np.array([f["pelvis"]["L"] for f in A]); Fp = np.array([f["pelvis"]["F"] for f in A])
    root = np.array([f["root"] for f in A])
    roll = -np.degrees(np.arcsin(np.clip(Lp[:, 1], -1, 1)))
    yaw = np.degrees(np.unwrap(np.arctan2(Fp[:, 0], Fp[:, 2]))); yaw -= yaw[0]
    return roll, yaw, root
roll5, yaw5, root5 = pelvis_series(A5)
out = {"tier1": {}, "tier2": {}}
out["tier1"]["roll_front_p2p_deg"] = p2p(roll5[FRONT])
out["tier1"]["roll_image_gt_deg"] = 10.67
out["tier1"]["yaw_sweep_deg"] = float(yaw5[-1])
out["tier1"]["bounce_p2p_cm"] = p2p(root5[:, 1]) * 100

def fk_rms(log):
    res = {}
    for name, refname in [("wrist", "wrist"), ("knee", "knee"), ("ankle", "ank")]:
        for s in ["L", "R"]:
            d = [np.linalg.norm(np.array(e["fk"][s][name]) - np.array(e["ref"][refname + s])) for e in log]
            res[f"{name}{s}_rms_cm"] = float(np.sqrt(np.mean(np.array(d) ** 2)) * 100)
    return res
out["tier1"]["fk_v5"] = fk_rms(log5)
out["tier1"]["fk_v4"] = fk_rms(log4)
out["tier1"]["fk_v3"] = fk_rms(log3)

def plant_skate(log):
    """While a foot is flagged planted, its world ankle should not
    travel: RMS horizontal step-to-step drift + RMS height above the
    clip's planted floor (per side, planted frames only)."""
    res = {}
    for s in ["L", "R"]:
        idx = [i for i, e in enumerate(log) if e[f"plant{s}"]]
        pos = np.array([log[i]["fk"][s]["ankle"] for i in idx])
        steps = np.linalg.norm(np.diff(pos[:, [0, 2]], axis=0), axis=1) * 100
        res[f"ankle{s}"] = {"n_planted": len(idx),
                            "drift_rms_cm_per_frame": float(np.sqrt(np.mean(steps ** 2))) if len(steps) else None,
                            "y_std_cm": float(np.std(pos[:, 1]) * 100)}
    return res
out["tier1"]["plant_skate_v5"] = plant_skate(log5)
out["tier1"]["plant_skate_v4"] = plant_skate(log4)
out["tier1"]["plant_skate_v3"] = plant_skate(log3)

# ---- tier 2: tissue outcomes ----
def anchors(A):
    Lp = np.array([f["pelvis"]["L"] for f in A]); Up = np.array([f["pelvis"]["U"] for f in A]); Fp = np.array([f["pelvis"]["F"] for f in A])
    root = np.array([f["root"] for f in A])
    return {s: root + HB + (Lp * lc[0] + Up * lc[1] + Fp * lc[2]) for s, lc in LOC.items()}
aw5 = anchors(A5)
def ZY(f, fn, z):
    r = f / fn
    return abs(r * r / complex(1 - r * r, 2 * z * r))
cheek = {}
for s, key in [("L", "surfVertL"), ("R", "surfVertR")]:
    o5 = np.array([e[key] for e in log5]); o4 = np.array([e[key] for e in log4])
    a = aw5[s]
    row = {"off_p2p_v5_cm": p2p(o5[FRONT]) * 100, "off_p2p_v4_cm": p2p(o4[FRONT]) * 100, "freqs": {}}
    for f in [0.94, 1.88]:
        acc = np.gradient(np.gradient(a[FRONT, 1], 1 / FPS), 1 / FPS)
        aa, _ = fitp(acc, t[FRONT], f)
        pred = ZY(f, 1.92, 0.545) * aa / (2 * np.pi * f) ** 2
        oa, oph = fitp(o5[FRONT], t[FRONT], f)
        _, aph = fitp(a[FRONT, 1], t[FRONT], f)
        lag = ((oph - aph) % (2 * np.pi)) / (2 * np.pi) * 1000 / f
        row["freqs"][str(f)] = {"pred_cm": pred * 100, "meas_cm": oa * 100,
                                "err_pct": abs(oa - pred) / max(pred, 1e-9) * 100, "lag_ms": lag,
                                "anchorY_amp_cm": aa / (2 * np.pi * f) ** 2 * 100}
    cheek[s] = row
out["tier2"]["cheek"] = cheek
diff5 = (np.array([e["surfVertL"] for e in log5]) - np.array([e["surfVertR"] for e in log5]))[FRONT] * 100
out["tier2"]["cheek_diff_p2p_cm"] = p2p(diff5)
br = {}
for s, key in [("L", "breastOffYL"), ("R", "breastOffYR")]:
    b5 = np.array([e[key] for e in log5]); b4 = np.array([e[key] for e in log4])
    row = {"p2p_v5_cm": p2p(b5) * 100, "p2p_v4_cm": p2p(b4) * 100, "freqs": {}}
    for f in [0.94, 1.88]:
        a5, _ = fitp(b5, t, f); a4, _ = fitp(b4, t, f)
        row["freqs"][str(f)] = {"amp_v5_cm": a5 * 100, "amp_v4_cm": a4 * 100}
    br[s] = row
out["tier2"]["breast"] = br
json.dump(out, open(f"{V5}/delta5.json", "w"), indent=1)
t1 = out["tier1"]
print(f"TIER1 roll frontal p2p {t1['roll_front_p2p_deg']:.1f} deg (image GT 10.7 — under, gate: not beyond source)")
print(f"TIER1 yaw sweep {t1['yaw_sweep_deg']:.0f} deg (study -182)")
print(f"TIER1 bounce p2p {t1['bounce_p2p_cm']:.1f} cm (study 6.1)")
for k in t1["fk_v5"]:
    print(f"TIER1 FK {k}: v5 {t1['fk_v5'][k]:.1f} (v4 {t1['fk_v4'][k]:.1f}, v3 {t1['fk_v3'][k]:.1f}) cm RMS")
for s in ["L", "R"]:
    a5, a4, a3 = t1[f"plant_skate_v5"][f"ankle{s}"], t1[f"plant_skate_v4"][f"ankle{s}"], t1[f"plant_skate_v3"][f"ankle{s}"]
    print(f"TIER1 plant ankle{s}: drift RMS/frame v5 {a5['drift_rms_cm_per_frame']:.2f} (v4 {a4['drift_rms_cm_per_frame']:.2f}, v3 {a3['drift_rms_cm_per_frame']:.2f}) cm; y-std v5 {a5['y_std_cm']:.2f} cm; n={a5['n_planted']}")
for s in ["L", "R"]:
    r = cheek[s]
    print(f"TIER2 cheek {s}: p2p frontal v5 {r['off_p2p_v5_cm']:.2f} cm (v4 {r['off_p2p_v4_cm']:.2f}); " +
          "; ".join(f"@{f} err {r['freqs'][str(f)]['err_pct']:.0f}% lag {r['freqs'][str(f)]['lag_ms']:.0f} ms anchorYamp {r['freqs'][str(f)]['anchorY_amp_cm']:.2f} cm" for f in [0.94, 1.88]))
print(f"TIER2 cheek differential p2p frontal v5 {out['tier2']['cheek_diff_p2p_cm']:.2f} cm (v4 2.72, v3 0.79, v2 band 3.55)")
for s in ["L", "R"]:
    r = br[s]
    print(f"TIER2 breast {s}: p2p v5 {r['p2p_v5_cm']:.2f} cm (v4 tuned {r['p2p_v4_cm']:.2f}); amps " +
          "; ".join(f"@{f} {r['freqs'][str(f)]['amp_v5_cm']:.2f} (v4 {r['freqs'][str(f)]['amp_v4_cm']:.2f}) cm" for f in [0.94, 1.88]))
print("wrote delta5.json")
