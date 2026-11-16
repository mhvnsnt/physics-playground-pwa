#!/usr/bin/env python3
"""STEP 1 — MEASURE the real tissue motion from the source reel.

Dense point tracking (OpenCV pyramidal Lucas-Kanade, forward-backward
validated) over CHEEK-region and BREAST-region surface points, plus a
static BACKGROUND region as the noise floor. Trajectories are expressed
in the per-frame PELVIS FRAME (origin = hip midpoint; u = hip-line axis,
w = down-torso axis), so a point rigidly fixed to the pelvis has constant
(u, w) and any residual oscillation is tissue-relative (secondary) motion.

Windows:
  FRONTAL  solve frames 30..84  (the study's measurement window)
  BACK34   solve frames 130..180 (buttocks actually visible; used for
           cheek PHASE only — the turn foreshortens amplitudes)

Scale: mpp = 1.8763 mm/px (study torso calibration, +-10%).
Outputs: of_tissue.json (waveforms, fits, noise floor) + flow_seeds.png.
"""
import json
import numpy as np
import cv2

GS = "/home/hatch/workspace/_glute-study-20261108"
W3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
D = json.load(open(GS + "/landmarks.json"))
W, H = D["width"], D["height"]
MPP = 1.8763e-3  # m per px
FPS = 29.97
SHL, SHR, HIPL, HIPR, ANKL, ANKR = 11, 12, 23, 24, 27, 28

def lm(i, idx):
    p = D["frames"][i]["landmarks"][idx]
    return np.array([p["x"] * W, p["y"] * H])

def pelvis(i):
    hl, hr = lm(i, HIPL), lm(i, HIPR)
    sl, sr = lm(i, SHL), lm(i, SHR)
    o = (hl + hr) / 2
    u = hl - hr; u = u / (np.linalg.norm(u) + 1e-9)
    w = o - (sl + sr) / 2; w = w - u * (w @ u); w = w / (np.linalg.norm(w) + 1e-9)
    return o, u, w, np.linalg.norm(hl - hr), np.linalg.norm((sl + sr) / 2 - o)

def load_gray(i):
    img = cv2.imread(f"{GS}/frames/f{i + 1:04d}.png", cv2.IMREAD_GRAYSCALE)
    assert img is not None, i
    return img

LK = dict(winSize=(21, 21), maxLevel=3,
          criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))

def seed_points(gray, roi, grid_step=26):
    """goodFeatures + regular grid inside roi=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = [int(v) for v in roi]
    mask = np.zeros_like(gray)
    mask[y0:y1, x0:x1] = 255
    gf = cv2.goodFeaturesToTrack(gray, 160, 0.01, 8, mask=mask, blockSize=7,
                                 useHarrisDetector=False)
    pts = []
    if gf is not None:
        pts += [p[0] for p in gf]
    for gx in range(x0 + grid_step // 2, x1, grid_step):
        for gy in range(y0 + grid_step // 2, y1, grid_step):
            pts.append(np.array([gx, gy], float))
    return np.array(pts, dtype=np.float32).reshape(-1, 1, 2)

def track_window(frames_idx, roi_fn, label):
    """Track seeded points across the window; returns per-frame point
    arrays (survivors, FB error < 1 px at every step)."""
    i0 = frames_idx[0]
    gray0 = load_gray(i0)
    roi = roi_fn(i0)
    pts = seed_points(gray0, roi)
    n0 = len(pts)
    traj = {i0: pts.reshape(-1, 2).copy()}
    prev_gray, prev_pts = gray0, pts
    alive = np.ones(n0, bool)
    for i in frames_idx[1:]:
        gray = load_gray(i)
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev_gray, gray, prev_pts, None, **LK)
        bak, st2, _ = cv2.calcOpticalFlowPyrLK(gray, prev_gray, nxt, None, **LK)
        fb = np.linalg.norm((bak - prev_pts).reshape(-1, 2), axis=1)
        ok = (st.reshape(-1) == 1) & (st2.reshape(-1) == 1) & (fb < 1.0)
        alive &= ok
        cur = prev_pts.copy()
        cur[ok] = nxt[ok]
        traj[i] = cur.reshape(-1, 2).copy()
        prev_gray, prev_pts = gray, cur
    keep = alive
    out = {i: traj[i][keep] for i in frames_idx}
    print(f"{label}: seeded {n0}, survived FB<1px through window {int(keep.sum())}")
    return out, seed_xy if False else None

def roi_breast(i):
    o, u, w, hspan, torso = pelvis(i)
    sl, sr = lm(i, SHL), lm(i, SHR)
    c = (sl + sr) / 2 + (o - (sl + sr) / 2) * 0.34
    hw = np.linalg.norm(sl - sr) * 0.52
    hh = torso * 0.20
    return (c[0] - hw, c[1] - hh, c[0] + hw, c[1] + hh)

def roi_cheek(i):
    o, u, w, hspan, torso = pelvis(i)
    c = o + w * torso * 0.16
    hw = hspan * 0.72
    hh = torso * 0.26
    return (c[0] - hw, c[1] - hh * 0.35, c[0] + hw, c[1] + hh)

def roi_bg(i):
    return (40, 120, 330, 700)  # wall/door area, left of subject

def rel_series(traj, frames_idx):
    """median pelvis-frame coords per frame + per-side splits by u sign."""
    U, Wv = [], []
    for i in frames_idx:
        o, u, w, _, _ = pelvis(i)
        rel = np.stack([(traj[i] - o) @ u, (traj[i] - o) @ w], axis=1)  # (n,2) px
        U.append(rel[:, 0]); Wv.append(rel[:, 1])
    return U, Wv

def detrend(x, w=21):
    x = np.asarray(x, float); out = np.empty_like(x)
    for i in range(len(x)):
        out[i] = x[i] - np.median(x[max(0, i - w // 2): i + w // 2 + 1])
    return out

def fit_at(x, t, f0):
    """least-squares sin/cos fit at f0 -> (amplitude, phase_rad) with the
    convention x ~ A*cos(w t - phi); larger phi = later peak = lag."""
    w0 = 2 * np.pi * f0
    A = np.stack([np.cos(w0 * t), np.sin(w0 * t), np.ones_like(t)], axis=1)
    coef, *_ = np.linalg.lstsq(A, x, rcond=None)
    amp = float(np.hypot(coef[0], coef[1]))
    phi = float(np.arctan2(coef[1], coef[0]))
    resid = x - A @ coef
    return amp, phi, float(np.sqrt((resid ** 2).mean()))

def lag_ms(phi_t, phi_d, f0):
    d = (phi_t - phi_d) % (2 * np.pi)
    return float(d / (2 * np.pi) * 1000.0 / f0)

def analyze(frames_idx, label):
    t = np.arange(len(frames_idx)) / FPS
    # drivers from landmarks
    hip_y = np.array([pelvis(i)[0][1] for i in frames_idx])
    hip_x = np.array([pelvis(i)[0][0] for i in frames_idx])
    ank_x = np.array([(lm(i, ANKL)[0] + lm(i, ANKR)[0]) / 2 for i in frames_idx])
    roll = np.array([np.degrees(np.arctan2(*(lambda d: (d[1], d[0]))(lm(i, HIPL) - lm(i, HIPR)))) for i in frames_idx])
    bounce = detrend(-(hip_y - np.median(hip_y))) * MPP * 100  # cm, up +
    sway = detrend((hip_x - ank_x)) * MPP * 100                 # cm
    rolld = detrend(roll)
    # dominant freq of bounce (Welch-ish via rfft on windowed series)
    X = np.fft.rfft((bounce - bounce.mean()) * np.hanning(len(bounce)))
    freqs = np.fft.rfftfreq(len(bounce), 1 / FPS)
    f_dom = float(freqs[1 + np.argmax(np.abs(X[1:]))])
    f0 = 0.94
    res = {"label": label, "frames": [int(frames_idx[0]), int(frames_idx[-1])],
           "f_dom_bounce_hz": f_dom}
    for nm, s in [("bounce", bounce), ("sway", sway), ("roll", rolld)]:
        a, p, r = fit_at(s, t, f0)
        res[f"driver_{nm}"] = {"amp": a, "phase": p, "resid_rms": r,
                               "p2p": float(np.percentile(s, 95) - np.percentile(s, 5))}
    out = {"drivers": res, "bounce_cm": bounce.tolist(), "sway_cm": sway.tolist(),
           "roll_deg": rolld.tolist()}
    for region, roi_fn in [("breast", roi_breast), ("cheek", roi_cheek), ("bg", roi_bg)]:
        traj, _ = track_window(frames_idx, roi_fn, f"{label}/{region}")
        U, Wv = rel_series(traj, frames_idx)
        n_pts = [len(u) for u in U]
        def agg(idxs_side=None, comp=1):
            vals = []
            for k in range(len(frames_idx)):
                u, w = U[k], Wv[k]
                if idxs_side is not None:
                    sel = (u > 0) if idxs_side == "L" else (u < 0)
                    if sel.sum() < 3: vals.append(np.nan); continue
                    vals.append(np.median((w if comp == 1 else u)[sel]))
                else:
                    vals.append(np.median(w if comp == 1 else u))
            return np.array(vals)
        entry = {"n_points_median": float(np.median(n_pts))}
        series = {}
        if region == "bg":
            v = detrend(-(agg(None, 1) - np.nanmedian(agg(None, 1)))) * MPP * 100
            a, p, r = fit_at(np.nan_to_num(v), t, f0)
            entry["noise"] = {"rel_w_rms_cm": float(np.sqrt(np.nanmean((detrend(agg(None, 1)) * MPP * 100) ** 2))),
                              "fit_amp_at_f0_cm": a}
            series["bg_w"] = v.tolist()
        elif region == "breast":
            vv = detrend(-(agg(None, 1) - np.nanmedian(agg(None, 1)))) * MPP * 100
            a, p, r = fit_at(vv, t, f0)
            entry["vert_all"] = {"amp_cm": a, "phase": p, "resid_rms_cm": r,
                                 "p2p_cm": float(np.percentile(vv, 95) - np.percentile(vv, 5)),
                                 "lag_vs_bounce_ms": lag_ms(p, res["driver_bounce"]["phase"], f0)}
            series["breast_vert_cm"] = vv.tolist()
        else:  # cheek: per-side vertical + lateral
            for side in ["L", "R"]:
                vv = detrend(-(agg(side, 1) - np.nanmedian(agg(side, 1)))) * MPP * 100
                ll = detrend((agg(side, 0) - np.nanmedian(agg(side, 0)))) * MPP * 100
                av, pv, rv = fit_at(vv, t, f0)
                al, pl, rl = fit_at(ll, t, f0)
                entry[f"vert_{side}"] = {"amp_cm": av, "phase": pv, "resid_rms_cm": rv,
                                         "p2p_cm": float(np.percentile(vv, 95) - np.percentile(vv, 5))}
                entry[f"lat_{side}"] = {"amp_cm": al, "phase": pl, "resid_rms_cm": rl,
                                        "p2p_cm": float(np.percentile(ll, 95) - np.percentile(ll, 5))}
                series[f"cheek_vert_{side}_cm"] = vv.tolist()
                series[f"cheek_lat_{side}_cm"] = ll.tolist()
            # vertical differential phase vs roll (anti-phase driver)
            entry["vert_L_lag_vs_roll_ms"] = lag_ms(entry["vert_L"]["phase"], res["driver_roll"]["phase"], f0)
            entry["vert_R_lag_vs_roll_ms"] = lag_ms(entry["vert_R"]["phase"], res["driver_roll"]["phase"], f0)
            entry["vert_L_lag_vs_bounce_ms"] = lag_ms(entry["vert_L"]["phase"], res["driver_bounce"]["phase"], f0)
            entry["vert_R_lag_vs_bounce_ms"] = lag_ms(entry["vert_R"]["phase"], res["driver_bounce"]["phase"], f0)
            entry["lat_L_lag_vs_sway_ms"] = lag_ms(entry["lat_L"]["phase"], res["driver_sway"]["phase"], f0)
            entry["lat_R_lag_vs_sway_ms"] = lag_ms(entry["lat_R"]["phase"], res["driver_sway"]["phase"], f0)
        out[region] = entry
        out[f"series_{region}"] = series
    return out

def main():
    frontal = list(range(30, 85))
    back = list(range(130, 181))
    result = {"frontal": analyze(frontal, "frontal"),
              "back34": analyze(back, "back34"),
              "mpp_mm": MPP * 1000, "fps": FPS}
    json.dump(result, open(W3 + "/of_tissue.json", "w"), indent=1)
    # seed overlay still for eyeball QA (frontal f60)
    i = 60
    img = cv2.imread(f"{GS}/frames/f{i + 1:04d}.png")
    for roi_fn, col in [(roi_breast, (0, 255, 0)), (roi_cheek, (255, 120, 0)), (roi_bg, (0, 0, 255))]:
        x0, y0, x1, y1 = [int(v) for v in roi_fn(i)]
        cv2.rectangle(img, (x0, y0), (x1, y1), col, 4)
    cv2.imwrite(W3 + "/flow_rois_f60.png", cv2.resize(img, (720, 1280)))
    print("wrote of_tissue.json + flow_rois_f60.png")
    f = result["frontal"]
    print(json.dumps(f["drivers"], indent=1)[:800])
    print("breast:", json.dumps(f["breast"], indent=1))
    print("cheek lags:", {k: round(v, 1) for k, v in f["cheek"].items() if "lag" in k})
    print("bg noise:", f["bg"]["noise"])

if __name__ == "__main__":
    main()
