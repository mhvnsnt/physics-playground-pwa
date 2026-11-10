#!/usr/bin/env python3
"""measure_flow2.py — DENSE Farneback flow attempt (v3 measurement, pass 2).

Pass 1 (measure_flow.py, Lucas-Kanade point tracking) failed on this
material: seeded points on the smooth wrap top / baggy sweatpants died
to 0-2 survivors per region under a 1 px forward-backward gate (counts
in of_tissue.json). This pass uses ALL pixels: Farneback dense flow on
half-resolution frames, averaged over landmark-tracked ROIs, minus the
mean flow of a rigid pelvis reference strip (waistband), projected on
the pelvis axes, integrated to a relative-displacement waveform.
Windows: frontal 41-82 (breast + pelvis-front), profile 4-40 (pelvis
side), back-gait 88-116 (pelvis back, walking away). Drivers come from
the v2 solve track (solve_series.json), not the quantised landmarks.

Whatever this can and cannot resolve is reported with its evidence:
this is a bound-setting pass, not a precision instrument.
"""
import json
import numpy as np
import cv2

STUDY = "/home/hatch/workspace/_glute-study-20261108"
OUT = "/home/hatch/workspace/_adri-waddle-v3-20261109"
FPS = 29.97
F0S = [0.94, 1.88]

_lj = json.load(open(f"{STUDY}/landmarks.json"))
lm = np.array([[[p["x"] * _lj["width"], p["y"] * _lj["height"]] for p in fr["landmarks"]]
               for fr in _lj["frames"]], dtype=np.float64)
SH_L, SH_R, HIP_L, HIP_R = 11, 12, 23, 24
ss = json.load(open("/home/hatch/workspace/_adri-waddle-v2-20261109/solve_series.json"))
MPP = 1.8763 / 2.0  # half-res mm per px

def load_half(i):
    img = cv2.imread(f"{STUDY}/frames/f{i+1:04d}.png", cv2.IMREAD_GRAYSCALE)
    return cv2.resize(img, (720, 1280), interpolation=cv2.INTER_AREA)

def pelvis(i):
    p = lm[i] / 2.0
    hip_mid = (p[HIP_L] + p[HIP_R]) / 2
    sh_mid = (p[SH_L] + p[SH_R]) / 2
    u = p[HIP_L] - p[HIP_R]; u = u / (np.linalg.norm(u) + 1e-9)
    d = hip_mid - sh_mid; d = d - u * (d @ u); d = d / (np.linalg.norm(d) + 1e-9)
    torso = np.linalg.norm(hip_mid - sh_mid)
    hipspan = np.linalg.norm(p[HIP_L] - p[HIP_R])
    return hip_mid, sh_mid, u, d, torso, hipspan

_GRID = {}
def roi_mask(shape, centre, u, d, hu, hd_lo, hd_hi):
    """Box in pelvis axes: centre, half-extent hu along u, from hd_lo to
    hd_hi along d (down-torso)."""
    if shape not in _GRID:
        _GRID[shape] = np.mgrid[0:shape[0], 0:shape[1]]
    yy, xx = _GRID[shape]
    rx = xx - centre[0]; ry = yy - centre[1]
    pu = rx * u[0] + ry * u[1]
    pd = rx * d[0] + ry * d[1]
    return (np.abs(pu) <= hu) & (pd >= hd_lo) & (pd <= hd_hi)

def region_boxes(i):
    hip_mid, sh_mid, u, d, torso, hipspan = pelvis(i)
    boxes = {}
    # rigid reference: waistband strip just above the hip line
    c = hip_mid - d * (0.16 * torso)
    boxes["waist"] = (c, u, d, 0.55 * hipspan, -0.07 * torso, 0.07 * torso)
    # pelvis / cheek region: below hip line
    c = hip_mid + d * (0.14 * torso)
    boxes["cheek"] = (c, u, d, max(0.72 * hipspan, 0.34 * torso), -0.30 * torso, 0.62 * torso)
    # breast region: chest band
    c = sh_mid + d * (0.34 * torso)
    boxes["breast"] = (c, u, d, 0.55 * max(hipspan, 0.6 * torso), -0.20 * torso, 0.20 * torso)
    return boxes

def run_window(f0, f1, label):
    prev = load_half(f0)
    acc = {k: [] for k in ["cheek", "breast", "waist"]}
    for i in range(f0, f1):
        nxt = load_half(i + 1)
        flow = cv2.calcOpticalFlowFarneback(prev, nxt, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        boxes = region_boxes(i)
        for name in ["cheek", "breast", "waist"]:
            c, u, d, hu, lo, hi = boxes[name]
            m = roi_mask(prev.shape, c, u, d, hu, lo, hi)
            if m.sum() < 50:
                acc[name].append([np.nan, np.nan]); continue
            fx = flow[..., 0][m].mean(); fy = flow[..., 1][m].mean()
            acc[name].append([fx * u[0] + fy * u[1], fx * d[0] + fy * d[1]])
        prev = nxt
    n = f1 - f0
    t = np.arange(n) / FPS
    out = {"label": label, "frames": [f0, f1]}
    waist = np.array(acc["waist"])
    for name in ["cheek", "breast"]:
        rel_v = (np.array(acc[name]) - waist) * MPP / 10.0  # cm per frame
        disp = np.cumsum(rel_v, axis=0) / FPS * FPS  # cm (per-frame step = 1 frame)
        disp = np.cumsum(rel_v, axis=0)  # cm, sum of per-frame cm steps
        # detrend: rolling median 15
        detr = disp.copy()
        for cix in range(2):
            s = pd_roll_med(disp[:, cix], 15)
            detr[:, cix] = disp[:, cix] - s
        out[f"{name}_rel_u_cm"] = detr[:, 0].tolist()
        out[f"{name}_rel_w_cm"] = detr[:, 1].tolist()
        out[f"{name}_fits"] = {f"{f}": fit(detr[:, 1], t, f) for f in F0S}
        out[f"{name}_fits_u"] = {f"{f}": fit(detr[:, 0], t, f) for f in F0S}
        out[f"{name}_p2p_w_cm"] = float(np.nanpercentile(detr[:, 1], 95) - np.nanpercentile(detr[:, 1], 5))
        out[f"{name}_rms_w_cm"] = float(np.sqrt(np.nanmean(detr[:, 1] ** 2)))
    # drivers: solve_series.json already carries the study's driver
    # series (meters / degrees, full clip) — slice the same window
    nfr = f1 - f0
    bounce = np.array(ss["bounce_m"][f0:f0 + nfr], dtype=np.float64) * 100.0
    sway = np.array(ss["sway_lat_m"][f0:f0 + nfr], dtype=np.float64) * 100.0
    roll = np.array(ss["roll_deg"][f0:f0 + nfr], dtype=np.float64)
    out["driver_fits"] = {}
    for nm, srs in [("bounce", bounce), ("sway", sway), ("roll", roll)]:
        sd = srs - pd_roll_med(srs, 15)
        out[f"driver_{nm}"] = sd.tolist()
        out["driver_fits"][nm] = {f"{f}": fit(sd, t, f) for f in F0S}
        out["driver_fits"][nm]["dom"] = dom_freq(sd)
    return out

def pd_roll_med(x, w):
    n = len(x); h = w // 2; out = np.zeros(n)
    for i in range(n):
        out[i] = np.nanmedian(x[max(0, i - h):min(n, i + h + 1)])
    return out

def fit(x, t, f):
    ok = np.isfinite(x)
    if ok.sum() < 12:
        return {"amp": float("nan"), "phase": float("nan"), "resid": float("nan")}
    w = 2 * np.pi * f
    A = np.stack([np.cos(w * t[ok]), np.sin(w * t[ok]), np.ones(ok.sum())], axis=1)
    coef, *_ = np.linalg.lstsq(A, x[ok], rcond=None)
    r = x[ok] - A @ coef
    return {"amp": float(np.hypot(coef[0], coef[1])), "phase": float(np.arctan2(coef[1], coef[0])),
            "resid": float(np.sqrt(np.mean(r ** 2)))}

def dom_freq(x):
    ok = np.isfinite(x)
    xx = np.where(ok, x, 0.0)
    xx = xx - np.mean(xx)
    X = np.abs(np.fft.rfft(xx * np.hanning(len(xx))))
    fr = np.fft.rfftfreq(len(xx), 1 / FPS)
    band = (fr >= 0.4) & (fr <= 4.0)
    return float(fr[band][np.argmax(X[band])])

def lag_ms(ph_t, ph_d, f):
    d = (ph_t - ph_d) % (2 * np.pi)
    return float(d / (2 * np.pi) * 1000 / f)

if __name__ == "__main__":
    res = {}
    for (a, b, lab) in [(41, 82, "frontal"), (4, 40, "profile"), (88, 116, "backgait")]:
        res[lab] = run_window(a, b, lab)
        json.dump(res, open(f"{OUT}/of_dense.json", "w"), indent=1)  # save per window
        print("done", lab, flush=True)
    # lags: tissue w (vertical-ish) vs bounce; tissue u vs sway
    for lab, o in res.items():
        for f in F0S:
            tf = o["cheek_fits"][str(f)]; df_ = o["driver_fits"]["bounce"][str(f)]
            if np.isfinite(tf["amp"]) and np.isfinite(df_["amp"]):
                print(lab, "cheek_w vs bounce", f, "Hz: tissue amp", round(tf["amp"], 2),
                      "cm, resid", round(tf["resid"], 2), "| lag", round(lag_ms(tf["phase"], df_["phase"], f)), "ms")
            tf = o["breast_fits"][str(f)]
            if np.isfinite(tf["amp"]) and np.isfinite(df_["amp"]):
                print(lab, "breast_w vs bounce", f, "Hz: tissue amp", round(tf["amp"], 2),
                      "cm, resid", round(tf["resid"], 2), "| lag", round(lag_ms(tf["phase"], df_["phase"], f)), "ms")
    json.dump(res, open(f"{OUT}/of_dense.json", "w"), indent=1)
    print("wrote of_dense.json")
