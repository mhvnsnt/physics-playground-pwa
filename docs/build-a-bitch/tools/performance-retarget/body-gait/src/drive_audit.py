#!/usr/bin/env python3
"""drive_audit.py — WADDLE V4, FIX 2 AUDIT: where does the reel's pelvis
drive (roll / yaw-giration / vertical accel / thrust) get lost between
the tracked reel and the tissue anchors in the v3 render?

Layers compared, same series definitions throughout:
  L0 reel-image   : IMAGE landmarks (the study's trusted plane):
                    roll = hip-line angle; yaw from hip-span
                    foreshortening (branch from world yaw); hip-mid
                    vertical accel; torso lean (thrust proxy).
  L1 reel-world   : WORLD landmarks, raw (estimator output, unsmoothed).
  L2 solve        : solve.py's exact pipeline (gap-fill + box w=5,
                    frame_from, pitch = 0.5 * sm(lean,7)) recomputed.
  L3 anim2.json   : the pelvis frames + root the render actually used.
  L4 anchor       : the v3 cheek-anchor world trajectories implied by
                    L3 (Adri rest geometry), i.e. what the tissue
                    springs were actually driven by, per side.
Metrics per layer: p5-p95 range, sinusoid-fit amplitude + phase at
0.94 / 1.88 Hz (frontal window f30-84 for roll; whole clip for yaw
after slow-turn detrend), vertical-accel RMS + phasors.
"""
import json
import numpy as np

STUDY = "/home/hatch/workspace/_glute-study-20261108"
V3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
OUT = "/home/hatch/workspace/_adri-waddle-v4-20261109"
FPS = 29.97
N = 188
FRONT = slice(30, 85)
HIPL, HIPR, SHL, SHR = 23, 24, 11, 12

D = json.load(open(f"{STUDY}/landmarks.json"))
Wpx, Hpx = D["width"], D["height"]
img = np.array([[[p["x"] * Wpx, p["y"] * Hpx] for p in f["landmarks"]] for f in D["frames"]])
wld = np.array([[[p["x"], p["y"], p["z"]] for p in f["world"]] for f in D["frames"]])
vis = np.array([[p.get("v", 1.0) for p in f["landmarks"]] for f in D["frames"]])

def sm(a, w):
    if w <= 1: return a.copy()
    k = np.ones(w) / w
    pad = (w // 2, w // 2)
    if a.ndim == 1:
        return np.convolve(np.pad(a, pad, mode="edge"), k, mode="valid")[:len(a)]
    return np.stack([np.convolve(np.pad(a[:, c], pad, mode="edge"), k, mode="valid")[:len(a)]
                     for c in range(a.shape[1])], axis=1)

def p2p(a, sl=None):
    x = a if sl is None else a[sl]
    return float(np.percentile(x, 95) - np.percentile(x, 5))

def fitp(x, t, f):
    ok = np.isfinite(x)
    w = 2 * np.pi * f
    A = np.stack([np.cos(w * t[ok]), np.sin(w * t[ok]), np.ones(ok.sum())], axis=1)
    coef, *_ = np.linalg.lstsq(A, x[ok], rcond=None)
    r = x[ok] - A @ coef
    return {"amp": float(np.hypot(coef[0], coef[1])), "phase": float(np.arctan2(coef[1], coef[0])),
            "resid": float(np.sqrt(np.mean(r ** 2)))}

def rollmed(x, w=31):
    n = len(x); h = w // 2; out = np.zeros(n)
    for i in range(n): out[i] = np.median(x[max(0, i - h):min(n, i + h + 1)])
    return out

def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

t = np.arange(N) / FPS
res = {"layers": {}}

# ---------- scale ----------
torso_px = np.linalg.norm(((img[:, SHL] + img[:, SHR]) / 2 - (img[:, HIPL] + img[:, HIPR]) / 2), axis=1)
mpp = 0.55 / float(np.median(torso_px))  # m per px (study: torso = 0.55 m)
res["mpp_mm"] = float(mpp * 1000)

# ---------- L0: reel image ----------
hipL_i, hipR_i = img[:, HIPL], img[:, HIPR]
hipmid_i = (hipL_i + hipR_i) / 2
shmid_i = (img[:, SHL] + img[:, SHR]) / 2
roll_img = -np.degrees(np.arctan2(hipL_i[:, 1] - hipR_i[:, 1], hipL_i[:, 0] - hipR_i[:, 0]))
span = np.linalg.norm(hipL_i - hipR_i, axis=1)
span_ref = float(np.percentile(span, 95))
yaw_mag = np.degrees(np.arccos(np.clip(span / span_ref, -1, 1)))
# world yaw for branch selection only
def wframe_yaw(P):
    L = norm(P[:, HIPL] - P[:, HIPR])
    F = norm(np.cross(L, np.broadcast_to([0., -1., 0.], (N, 3))))  # world y is down in MP stage coords
    return np.degrees(np.unwrap(np.arctan2(F[:, 0], F[:, 2])))
def wstage_raw(idx):
    v = wld[:, idx].copy(); v[:, 1] *= -1; v[:, 2] *= -1
    return v
Pw = {i: wstage_raw(i) for i in [HIPL, HIPR, SHL, SHR]}
Lw = norm(Pw[HIPL] - Pw[HIPR])
Fw = norm(np.cross(Lw, np.broadcast_to([0., 1., 0.], (N, 3))))
yaw_world_raw = np.degrees(np.unwrap(np.arctan2(Fw[:, 0], Fw[:, 2])))
yaw_world_raw -= yaw_world_raw[0]
cands = np.stack([yaw_mag, -yaw_mag, 180 - yaw_mag, -(180 - yaw_mag)], axis=1)
base = np.mod(yaw_world_raw + 180, 360) - 180
pick = np.argmin(np.abs(np.mod(cands - base[:, None] + 180, 360) - 180), axis=1)
yaw_img = cands[np.arange(N), pick]
yaw_img = np.unwrap(np.radians(yaw_img)); yaw_img = np.degrees(yaw_img); yaw_img -= yaw_img[0]
# vertical accel of hip-mid (image y down -> up positive), light smooth then 2nd diff
hy = -sm(hipmid_i[:, 1], 3) * mpp
acc_img = np.gradient(np.gradient(hy, 1 / FPS), 1 / FPS)
# per-hip vertical accel (the anti-phase drive)
accL_img = np.gradient(np.gradient(-sm(hipL_i[:, 1], 3) * mpp, 1 / FPS), 1 / FPS)
accR_img = np.gradient(np.gradient(-sm(hipR_i[:, 1], 3) * mpp, 1 / FPS), 1 / FPS)
# thrust proxy: torso lean in image plane (profile-readable), degrees
lean_img = np.degrees(np.arctan2(shmid_i[:, 0] - hipmid_i[:, 0], -(shmid_i[:, 1] - hipmid_i[:, 1])))
res["layers"]["L0_reel_image"] = {
    "roll_p2p_front_deg": p2p(roll_img, FRONT),
    "roll_fit_front": {str(f): fitp(roll_img[FRONT], t[FRONT], f) for f in [0.94, 1.88]},
    "yaw_sweep_deg": float(yaw_img[-1]),
    "yaw_osc_amp": {str(f): fitp(yaw_img - rollmed(yaw_img), t, f) for f in [0.94, 1.88]},
    "acc_rms_ms2": float(np.sqrt(np.mean(acc_img ** 2))),
    "acc_fit": {str(f): fitp(acc_img, t, f) for f in [0.94, 1.88]},
    "accL_fit": {str(f): fitp(accL_img, t, f) for f in [0.94, 1.88]},
    "accR_fit": {str(f): fitp(accR_img, t, f) for f in [0.94, 1.88]},
    "lean_p2p_deg": p2p(lean_img), "lean_fit": {str(f): fitp(lean_img, t, f) for f in [0.94, 1.88]},
}

# ---------- L1: reel world raw ----------
roll_w = -np.degrees(np.arcsin(np.clip(Lw[:, 1], -1, 1)))
torso_w = Pw[SHL] * 0 + (Pw[SHL] + Pw[SHR]) / 2 - (Pw[HIPL] + Pw[HIPR]) / 2
lean_w = np.degrees(np.arcsin(np.clip((torso_w * Fw).sum(axis=1) / np.maximum(np.linalg.norm(torso_w, axis=1), 1e-9), -1, 1)))
res["layers"]["L1_reel_world_raw"] = {
    "roll_p2p_front_deg": p2p(roll_w, FRONT),
    "roll_fit_front": {str(f): fitp(roll_w[FRONT], t[FRONT], f) for f in [0.94, 1.88]},
    "yaw_sweep_deg": float(yaw_world_raw[-1]),
    "yaw_osc_amp": {str(f): fitp(yaw_world_raw - rollmed(yaw_world_raw), t, f) for f in [0.94, 1.88]},
    "lean_p2p_deg": p2p(lean_w), "lean_fit": {str(f): fitp(lean_w, t, f) for f in [0.94, 1.88]},
}

# ---------- L2: solve.py pipeline recomputed ----------
def wstage(idx):
    v = wstage_raw(idx)
    bad = vis[:, idx] < 0.30
    if bad.any() and not bad.all():
        good = np.where(~bad)[0]
        for c in range(3): v[:, c] = np.interp(np.arange(N), good, v[good, c])
    return sm(v, 5)
P = {i: wstage(i) for i in [HIPL, HIPR, SHL, SHR]}
hip_mid = (P[HIPL] + P[HIPR]) / 2
sh_mid = (P[SHL] + P[SHR]) / 2
UP = np.array([0., 1., 0.])
def frame_from(L, Uhint):
    L = norm(L); F = norm(np.cross(L, Uhint)); U = np.cross(F, L)
    return L, U, F
Lp, Up0, Fp = frame_from(P[HIPL] - P[HIPR], np.broadcast_to(UP, (N, 3)))
torso_dir = sh_mid - hip_mid
lean_sag = np.degrees(np.arcsin(np.clip((torso_dir * Fp).sum(axis=1) / np.maximum(np.linalg.norm(torso_dir, axis=1), 1e-9), -1, 1)))
pitch_est = 0.5 * sm(np.radians(lean_sag), 7); pitch_est = np.degrees(pitch_est)
roll_s = -np.degrees(np.arcsin(np.clip(Lp[:, 1], -1, 1)))
yaw_s = np.degrees(np.unwrap(np.arctan2(Fp[:, 0], Fp[:, 2]))); yaw_s -= yaw_s[0]
res["layers"]["L2_solve_pipeline"] = {
    "roll_p2p_front_deg": p2p(sm(roll_s, 3), FRONT),
    "roll_fit_front": {str(f): fitp(sm(roll_s, 3)[FRONT], t[FRONT], f) for f in [0.94, 1.88]},
    "yaw_sweep_deg": float(yaw_s[-1]),
    "yaw_osc_amp": {str(f): fitp(yaw_s - rollmed(yaw_s), t, f) for f in [0.94, 1.88]},
    "lean_sag_p2p_deg": p2p(lean_sag), "lean_sag_fit": {str(f): fitp(lean_sag, t, f) for f in [0.94, 1.88]},
    "pitch_est_p2p_deg": p2p(pitch_est), "pitch_est_fit": {str(f): fitp(pitch_est, t, f) for f in [0.94, 1.88]},
}

# ---------- L3: anim2.json as rendered ----------
anim = json.load(open(f"{V3}/anim2.json"))
A = anim["frames"]
def avec(key, sub=None):
    if sub: return np.array([f[key][sub] for f in A])
    return np.array([f[key] for f in A])
Lp3, Fp3, Up3 = avec("pelvis", "L"), avec("pelvis", "F"), avec("pelvis", "U")
root3 = avec("root")
roll_3 = -np.degrees(np.arcsin(np.clip(Lp3[:, 1], -1, 1)))
yaw_3 = np.degrees(np.unwrap(np.arctan2(Fp3[:, 0], Fp3[:, 2]))); yaw_3 -= yaw_3[0]
Fh3 = norm(np.stack([Fp3[:, 0], np.zeros(N), Fp3[:, 2]], axis=1))
pitch_3 = np.degrees(np.arcsin(np.clip((Up3 * Fh3).sum(axis=1), -1, 1)))
acc_root = np.gradient(np.gradient(sm(root3[:, 1], 1), 1 / FPS), 1 / FPS)
res["layers"]["L3_anim2"] = {
    "roll_p2p_front_deg": p2p(roll_3, FRONT),
    "roll_fit_front": {str(f): fitp(roll_3[FRONT], t[FRONT], f) for f in [0.94, 1.88]},
    "yaw_sweep_deg": float(yaw_3[-1]),
    "yaw_osc_amp": {str(f): fitp(yaw_3 - rollmed(yaw_3), t, f) for f in [0.94, 1.88]},
    "pitch_p2p_deg": p2p(pitch_3), "pitch_fit": {str(f): fitp(pitch_3, t, f) for f in [0.94, 1.88]},
    "root_bounce_p2p_m": p2p(root3[:, 1]),
    "root_acc_rms_ms2": float(np.sqrt(np.mean(acc_root ** 2))),
    "root_acc_fit": {str(f): fitp(acc_root, t, f) for f in [0.94, 1.88]},
}

# ---------- L4: cheek anchor trajectories implied by L3 ----------
# Adri rest geometry (render3.log / breast_measure.json): DEF-spine
# origin [0, 0.889, 0.012]; cheek centroids [+-0.1295, 0.8645, -0.107].
# Rest pelvis frame ~ identity in stage space -> local = world - origin.
origin = np.array([0.0, 0.889, 0.012])
HIPBASE = np.array([0.0, 0.969, 0.0])
loc = {"L": np.array([0.1295, 0.8645, -0.107]) - origin,
       "R": np.array([-0.1295, 0.8645, -0.107]) - origin}
anchor = {}
for s, lc in loc.items():
    aw = root3 + HIPBASE + (Lp3 * lc[0] + Up3 * lc[1] + Fp3 * lc[2])
    anchor[s] = aw
    acc = np.gradient(np.gradient(aw[:, 1], 1 / FPS), 1 / FPS)
    res["layers"][f"L4_anchor_{s}"] = {
        "vert_acc_fit": {str(f): fitp(acc, t, f) for f in [0.94, 1.88]},
        "vert_acc_rms_ms2": float(np.sqrt(np.mean(acc ** 2))),
        "lat_p2p_m": p2p(aw[:, 0]), "vert_p2p_m": p2p(aw[:, 1]),
    }
# reel per-hip vertical accel in metres for the L4 comparison (above)
res["reel_hip_acc_phasors"] = res["layers"]["L0_reel_image"]["accL_fit"], res["layers"]["L0_reel_image"]["accR_fit"]

json.dump(res, open(f"{OUT}/drive_audit.json", "w"), indent=1)

def g(d, *path):
    for p in path: d = d[p]
    return d
print(f"scale: 1 px = {res['mpp_mm']:.2f} mm")
print(f"{'series':34s} {'L0 reel-img':>12s} {'L1 reel-wld':>12s} {'L2 solve':>12s} {'L3 anim2':>12s}")
def row(name, vals, fmt="{:12.2f}"):
    print(f"{name:34s}" + "".join(fmt.format(v) if v is not None else " " * 12 for v in vals))
L = res["layers"]
row("roll p2p frontal (deg)", [g(L, x, "roll_p2p_front_deg") for x in ["L0_reel_image", "L1_reel_world_raw", "L2_solve_pipeline", "L3_anim2"]])
row("roll amp @0.94 frontal (deg)", [g(L, x, "roll_fit_front", "0.94", "amp") for x in ["L0_reel_image", "L1_reel_world_raw", "L2_solve_pipeline", "L3_anim2"]])
row("roll amp @1.88 frontal (deg)", [g(L, x, "roll_fit_front", "1.88", "amp") for x in ["L0_reel_image", "L1_reel_world_raw", "L2_solve_pipeline", "L3_anim2"]])
row("yaw sweep total (deg)", [g(L, x, "yaw_sweep_deg") for x in ["L0_reel_image", "L1_reel_world_raw", "L2_solve_pipeline", "L3_anim2"]])
row("yaw osc amp @0.94 (deg)", [g(L, x, "yaw_osc_amp", "0.94", "amp") for x in ["L0_reel_image", "L1_reel_world_raw", "L2_solve_pipeline", "L3_anim2"]])
row("yaw osc amp @1.88 (deg)", [g(L, x, "yaw_osc_amp", "1.88", "amp") for x in ["L0_reel_image", "L1_reel_world_raw", "L2_solve_pipeline", "L3_anim2"]])
row("lean/thrust p2p (deg)", [g(L, "L0_reel_image", "lean_p2p_deg"), g(L, "L1_reel_world_raw", "lean_p2p_deg"), g(L, "L2_solve_pipeline", "pitch_est_p2p_deg"), g(L, "L3_anim2", "pitch_p2p_deg")])
row("lean/thrust amp @0.94 (deg)", [g(L, "L0_reel_image", "lean_fit", "0.94", "amp"), g(L, "L1_reel_world_raw", "lean_fit", "0.94", "amp"), g(L, "L2_solve_pipeline", "pitch_est_fit", "0.94", "amp"), g(L, "L3_anim2", "pitch_fit", "0.94", "amp")])
row("lean/thrust amp @1.88 (deg)", [g(L, "L0_reel_image", "lean_fit", "1.88", "amp"), g(L, "L1_reel_world_raw", "lean_fit", "1.88", "amp"), g(L, "L2_solve_pipeline", "pitch_est_fit", "1.88", "amp"), g(L, "L3_anim2", "pitch_fit", "1.88", "amp")])
print()
print("vertical accel: reel hip-mid RMS %.2f m/s^2, fits @0.94 %.2f @1.88 %.2f m/s^2" % (
    g(L, "L0_reel_image", "acc_rms_ms2"), g(L, "L0_reel_image", "acc_fit", "0.94", "amp"), g(L, "L0_reel_image", "acc_fit", "1.88", "amp")))
print("anim2 root: bounce p2p %.3f m, acc RMS %.2f, fits @0.94 %.2f @1.88 %.2f m/s^2" % (
    g(L, "L3_anim2", "root_bounce_p2p_m"), g(L, "L3_anim2", "root_acc_rms_ms2"),
    g(L, "L3_anim2", "root_acc_fit", "0.94", "amp"), g(L, "L3_anim2", "root_acc_fit", "1.88", "amp")))
for s in ["L", "R"]:
    print(f"anchor {s}: vert-acc fits @0.94 {g(L, f'L4_anchor_{s}', 'vert_acc_fit', '0.94', 'amp'):.2f} @1.88 {g(L, f'L4_anchor_{s}', 'vert_acc_fit', '1.88', 'amp'):.2f} m/s^2 | reel hip {s} @0.94 {g(L, 'L0_reel_image', f'acc{s}_fit', '0.94', 'amp'):.2f} @1.88 {g(L, 'L0_reel_image', f'acc{s}_fit', '1.88', 'amp'):.2f} m/s^2")
print("wrote drive_audit.json")
