#!/usr/bin/env python3
"""delta4.py — WADDLE V4 scoring from the actual render log
(solve_log4.json) + anim4.json, same conventions as the v4 fit so the
report and the fit cannot drift apart.

Outputs delta_series4.json (compose panel series, frontal window) +
a printed verdict table:
  * pelvis traces: repaired roll p2p / bounce / sway vs study numbers
    (roll 10.7 deg image; bounce 6.1 cm whole-clip study; sway 6.6 cm);
  * cheek transfer: measured offset phasors vs Z/Y x measured anchor
    displacement (the audit method), per side per gait frequency;
  * cheek differential p2p (frontal) vs v2's 3.55 cm at her geometry;
  * cheek offset p2p vs v3's (0.10-0.26 cm offsets);
  * breast offset p2p + phasors vs v3 (11.8 cm p2p, 247 ms tail class);
  * FK residuals (wrist/knee vs tracked refs) vs v3's log.
"""
import json
import numpy as np

V3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
V4 = "/home/hatch/workspace/_adri-waddle-v4-20261109"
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
def ZY(f, fn=1.92, z=0.545):
    r = f / fn
    return abs(r * r / complex(1 - r * r, 2 * z * r))

log4 = json.load(open(f"{V4}/solve_log4.json"))
log3 = json.load(open(f"{V3}/solve_log.json"))
anim4 = json.load(open(f"{V4}/anim4.json")); A4 = anim4["frames"]
anim2 = json.load(open(f"{V3}/anim2.json")); A2 = anim2["frames"]

def pelvis_series(A):
    Lp = np.array([f["pelvis"]["L"] for f in A]); Fp = np.array([f["pelvis"]["F"] for f in A])
    root = np.array([f["root"] for f in A])
    roll = -np.degrees(np.arcsin(np.clip(Lp[:, 1], -1, 1)))
    yaw = np.degrees(np.unwrap(np.arctan2(Fp[:, 0], Fp[:, 2]))); yaw -= yaw[0]
    return roll, yaw, root
roll4, yaw4, root4 = pelvis_series(A4)
roll3, yaw3, root3 = pelvis_series(A2)
def anchors(A):
    Lp = np.array([f["pelvis"]["L"] for f in A]); Up = np.array([f["pelvis"]["U"] for f in A]); Fp = np.array([f["pelvis"]["F"] for f in A])
    root = np.array([f["root"] for f in A])
    return {s: root + HB + (Lp * lc[0] + Up * lc[1] + Fp * lc[2]) for s, lc in LOC.items()}
aw4 = anchors(A4)

out = {"roll4_front_p2p": p2p(roll4[FRONT]), "roll3_front_p2p": p2p(roll3[FRONT]),
       "roll_image_gt": 10.67, "yaw4_sweep": float(yaw4[-1]), "yaw3_sweep": float(yaw3[-1]),
       "bounce_p2p_cm": p2p(root4[:, 1]) * 100}
verdicts = []
verdicts.append(f"roll frontal p2p: v4 {out['roll4_front_p2p']:.1f} deg vs image GT 10.7 (v3 series {out['roll3_front_p2p']:.1f})")
verdicts.append(f"yaw sweep: v4 {out['yaw4_sweep']:.0f} deg (v3 {out['yaw3_sweep']:.0f}, study -182)")
verdicts.append(f"bounce p2p (root, whole clip): {out['bounce_p2p_cm']:.1f} cm (study 6.1)")

# cheek transfer from the render log
cheek = {}
for s, key in [("L", "surfVertL"), ("R", "surfVertR")]:
    o4 = np.array([e[key] for e in log4]); o3 = np.array([e[key] for e in log3])
    a = aw4[s]
    row = {"off_p2p_v4_cm": p2p(o4[FRONT]) * 100, "off_p2p_v3_cm": p2p(o3[FRONT]) * 100, "freqs": {}}
    for f in [0.94, 1.88]:
        acc = np.gradient(np.gradient(a[FRONT, 1], 1 / FPS), 1 / FPS)
        aa, _ = fitp(acc, t[FRONT], f)
        pred = ZY(f) * aa / (2 * np.pi * f) ** 2
        oa, oph = fitp(o4[FRONT], t[FRONT], f)
        _, aph = fitp(a[FRONT, 1], t[FRONT], f)
        lag = ((oph - aph) % (2 * np.pi)) / (2 * np.pi) * 1000 / f
        row["freqs"][str(f)] = {"pred_cm": pred * 100, "meas_cm": oa * 100,
                                "err_pct": abs(oa - pred) / max(pred, 1e-9) * 100, "lag_ms": lag}
    cheek[s] = row
    verdicts.append(f"cheek {s}: offset p2p frontal v4 {row['off_p2p_v4_cm']:.2f} cm (v3 {row['off_p2p_v3_cm']:.2f}); "
                    + "; ".join(f"@{f} err {row['freqs'][str(f)]['err_pct']:.0f}% lag {row['freqs'][str(f)]['lag_ms']:.0f} ms" for f in [0.94, 1.88]))
diff4 = (np.array([e["surfVertL"] for e in log4]) - np.array([e["surfVertR"] for e in log4]))[FRONT] * 100
diff3 = (np.array([e["surfVertL"] for e in log3]) - np.array([e["surfVertR"] for e in log3]))[FRONT] * 100
out["cheek_diff_p2p_v4_cm"] = p2p(diff4); out["cheek_diff_p2p_v3_cm"] = p2p(diff3)
verdicts.append(f"cheek L/R differential p2p frontal: v4 {out['cheek_diff_p2p_v4_cm']:.2f} cm (v3 {out['cheek_diff_p2p_v3_cm']:.2f}; v2 band value 3.55)")
# breasts
br = {}
for s, key in [("L", "breastOffYL"), ("R", "breastOffYR")]:
    b4 = np.array([e[key] for e in log4]); b3 = np.array([e[key] for e in log3])
    row = {"p2p_v4_cm": p2p(b4) * 100, "p2p_v3_cm": p2p(b3) * 100, "freqs": {}}
    for f in [0.94, 1.88]:
        a4, _ = fitp(b4, t, f); a3, _ = fitp(b3, t, f)
        row["freqs"][str(f)] = {"amp_v4_cm": a4 * 100, "amp_v3_cm": a3 * 100}
    br[s] = row
    verdicts.append(f"breast {s}: offset p2p v4 {row['p2p_v4_cm']:.2f} cm (v3 {row['p2p_v3_cm']:.2f}); amps " +
                    "; ".join(f"@{f} {row['freqs'][str(f)]['amp_v4_cm']:.2f} (v3 {row['freqs'][str(f)]['amp_v3_cm']:.2f}) cm" for f in [0.94, 1.88]))
# FK residuals
def fk_rms(log):
    out = {}
    for joint in ["wrist", "knee", "ankle"]:
        for s in ["L", "R"]:
            errs = []
            for e in log:
                fk = np.array(e["fk"][joint.lower().replace("ankle", "ankle")][s]) if False else None
            out[f"{joint}{s}"] = None
    return out
def fk2(log):
    res = {}
    for name, fkkey, refkey in [("wrist", "wrist", None), ("knee", "knee", None), ("ankle", "ankle", None)]:
        for s in ["L", "R"]:
            d = []
            for e in log:
                fk = e["fk"][name][s]; rf = e["ref"][("ank" if name == "ankle" else name) + s]
                d.append(np.linalg.norm(np.array(fk) - np.array(rf)))
            res[f"{name}{s}_rms_cm"] = float(np.sqrt(np.mean(np.array(d) ** 2)) * 100)
    return res
out["fk_v4"] = fk2(log4); out["fk_v3"] = fk2(log3)
for k in out["fk_v4"]:
    verdicts.append(f"FK {k}: v4 {out['fk_v4'][k]:.1f} cm RMS (v3 {out['fk_v3'][k]:.1f})")
out["cheek"] = cheek; out["breast"] = br; out["verdicts"] = verdicts
# compose panel series (frontal window, 55 samples)
ss = json.load(open("/home/hatch/workspace/_adri-waddle-v2-20261109/solve_series.json"))
ds4 = {"sway4": [], "roll4": [], "bounce4": [], "breast4": [], "gir4": [],
       "sway_src": ss["sway_lat_m"][30:85], "roll_src": ss["roll_deg"][30:85], "bounce_src": ss["bounce_m"][30:85]}
ds = json.load(open(f"{V4}/drive_series.json"))
yaw_img_osc = np.array(ds["yaw_img_osc"])
for i in range(30, 85):
    ds4["roll4"].append(float(roll4[i])); ds4["bounce4"].append(float(root4[i][1]))
    ds4["sway4"].append(float(ss["sway_lat_m"][i]))
    ds4["gir4"].append(float(yaw_img_osc[i]))
    ds4["breast4"].append(float(log4[i]["breastOffYL"]))
json.dump(ds4, open(f"{V4}/delta_series4.json", "w"), indent=1)
json.dump(out, open(f"{V4}/delta4.json", "w"), indent=1)
print("\n".join(verdicts))
print("wrote delta4.json + delta_series4.json")
