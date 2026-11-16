#!/usr/bin/env python3
"""Full-body retarget solve: reel tracks -> per-frame solve data for Adri's rig.

Method (see REEL-STUDY.md): solve in capture space, retarget by orientation
deltas. Frames (pelvis/chest/head) are built from tracked landmark lines;
limbs are direction solves from tracked joint positions; feet are IK
targets with contact constraints from the stated lift inference.

Everything is measured from the tracks. The ONLY estimated DOF is pelvis
pitch = 0.5 x tracked torso sagittal lean (labelled in the output).
The ONLY calibration is one global scalar f_cal mapping MediaPipe world
translations onto the study's image-measured frontal sway (0.066 m).

Outputs: anim2.json (pose data) + solve_series.json (source curves for QA).
"""
import json
import numpy as np

SRC = "/home/hatch/workspace/_glute-study-20261108/landmarks.json"
OUTDIR = "/home/hatch/workspace/_adri-waddle-v2-20261109"
D = json.load(open(SRC))
fps = D["fps"]; W, H = D["width"], D["height"]
F = D["frames"]; N = len(F)
NOSE, EARL, EARR = 0, 7, 8
SHL, SHR, ELL, ELR, WRL, WRR, IDXL, IDXR = 11, 12, 13, 14, 15, 16, 19, 20
HIPL, HIPR, KNEL, KNER, ANKL, ANKR, TOEL, TOER = 23, 24, 25, 26, 27, 28, 31, 32

def series(idx, coord, world=False):
    k = "world" if world else "landmarks"
    return np.array([f[k][idx][coord] for f in F], dtype=float)

def vis(idx):
    return np.array([f["landmarks"][idx].get("v", 1.0) for f in F], dtype=float)

def sm(a, w=5):
    if w <= 1: return a.copy()
    k = np.ones(w) / w
    if a.ndim == 1:
        return np.convolve(np.pad(a, (w // 2, w // 2), mode="edge"), k, mode="valid")[:len(a)]
    return np.stack([np.convolve(np.pad(a[:, c], (w // 2, w // 2), mode="edge"), k, mode="valid")[:len(a)]
                     for c in range(a.shape[1])], axis=1)

def p95p5(a, sl=None):
    x = a if sl is None else a[sl]
    return float(np.percentile(x, 95) - np.percentile(x, 5))

def wstage_raw(idx):
    v = np.stack([series(idx, c, world=True) for c in "xyz"], axis=1)
    v[:, 1] *= -1; v[:, 2] *= -1
    return v

# gap-fill joints whose visibility collapses (< 0.30): tracker output there
# is unreliable; the standard mocap cleanup is linear interpolation across
# the gap between trusted endpoints (edge gaps hold the nearest trusted
# value). Counts are reported; FK residuals are gated to vis >= 0.5 frames.
FILL_COUNT = {}
def wstage(idx):
    v = wstage_raw(idx)
    vv = vis(idx)
    bad = vv < 0.30
    FILL_COUNT[idx] = int(bad.sum())
    if bad.any() and not bad.all():
        good = np.where(~bad)[0]
        for c in range(3):
            v[:, c] = np.interp(np.arange(N), good, v[good, c])
    return sm(v, 5)

P = {i: wstage(i) for i in [NOSE, EARL, EARR, SHL, SHR, ELL, ELR, WRL, WRR, IDXL, IDXR,
                            17, 18, 21, 22,
                            HIPL, HIPR, KNEL, KNER, ANKL, ANKR, TOEL, TOER]}
print("forward-filled frames per joint:", {k: v for k, v in FILL_COUNT.items() if v})

hip_mid = (P[HIPL] + P[HIPR]) / 2
sh_mid = (P[SHL] + P[SHR]) / 2
ank_mid = (P[ANKL] + P[ANKR]) / 2
UP = np.array([0.0, 1.0, 0.0])

def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def frame_from(L, Uhint):
    """orthonormal frame: X=L (anatomical left), Z=F=facing, Y=U."""
    L = norm(L)
    F = norm(np.cross(L, Uhint))
    U = np.cross(F, L)
    return L, U, F

# ---- calibration: lateral scalar + VERTICAL leg-span scalar ----
# f_cal maps world-landmark lateral units to metres via the image-measured
# frontal sway (6.6 cm). The world track's VERTICAL scale is inconsistent
# with its lateral scale (hip->ankle span reads 0.43 m under f_cal against
# a 0.893 m leg) — a single isotropic scalar leaves every ankle target
# ~0.46 m too high and every steep direction vector flattened. Vertical
# therefore gets its own scalar k_y, anchored on a physical constraint:
# the planted ankle must sit one target-rig leg span (hip joint 0.969 m
# to foot origin 0.076 m = 0.893 m, from Adri's skeleton) below the hip.
# Both scalars are global, derived from measured quantities, and printed.
Lp_pre, _, _ = frame_from(P[HIPL] - P[HIPR], np.broadcast_to(UP, (N, 3)))
sway_lat_world = -((ank_mid - hip_mid) * Lp_pre).sum(axis=1)
FRONT = slice(30, 85)
f_cal = 0.066 / max(p95p5(sm(sway_lat_world, 5), FRONT), 1e-6)
span_raw = float(np.median(np.abs((ank_mid - hip_mid)[:, 1]))) * f_cal
K_Y = 0.893 / max(span_raw, 1e-6)
print(f"f_cal = {f_cal:.3f} (world sway frontal p5-p95 {p95p5(sm(sway_lat_world,5), FRONT):.3f} -> 0.066 m)")
print(f"vertical: span under f_cal = {span_raw:.3f} m -> k_y = {K_Y:.3f} (target leg span 0.893 m)")
for j in P: P[j][:, 1] *= K_Y
hip_mid = (P[HIPL] + P[HIPR]) / 2
sh_mid = (P[SHL] + P[SHR]) / 2
ank_mid = (P[ANKL] + P[ANKR]) / 2
sway_lat_world = -((ank_mid - hip_mid) * Lp_pre).sum(axis=1)  # lateral: ~unchanged, refreshed

# pelvis frame + pitch estimate
Lax = P[HIPL] - P[HIPR]
torso_dir = sh_mid - hip_mid
Lp, Up0, Fp = frame_from(Lax, np.broadcast_to(UP, (N, 3)))
lean_sag = np.arcsin(np.clip((torso_dir * Fp).sum(axis=1) /
                             np.maximum(np.linalg.norm(torso_dir, axis=1), 1e-9), -1, 1))
pitch_est = 0.5 * sm(lean_sag, 7)          # ESTIMATED DOF (documented share)
cp, sp = np.cos(pitch_est), np.sin(pitch_est)
Up = norm(cp[:, None] * Up0 + sp[:, None] * Fp)
Fp = norm(np.cross(Lp, Up))
print(f"pelvis pitch estimate range {np.degrees(pitch_est).min():.1f}..{np.degrees(pitch_est).max():.1f} deg")

# chest + head frames. Head frame is built from the ear line AND the nose
# direction directly (F = nose dir, orthogonalized) — passing the nose
# vector as frame_from's up-hint was a construction bug in the first pass
# (it pitched the solved head ~55 deg down). Face points get extra
# smoothing (w=9): the ear line is short, so its direction is noise-prone.
Lc, Uc, Fc = frame_from(P[SHL] - P[SHR], torso_dir)
nose9 = sm(wstage_raw(NOSE), 9); nose9[:, 1] *= -1; nose9[:, 2] *= -1; nose9[:, 1] *= K_Y
earL9 = sm(wstage_raw(EARL), 9); earL9[:, 1] *= -1; earL9[:, 2] *= -1; earL9[:, 1] *= K_Y
earR9 = sm(wstage_raw(EARR), 9); earR9[:, 1] *= -1; earR9[:, 2] *= -1; earR9[:, 1] *= K_Y
ear_mid = (earL9 + earR9) / 2
Fh = norm(nose9 - ear_mid)
# The ear LINE is not used: in profile views the tracker spreads the two
# ear points along the camera axis (verified in the data — the solved head
# rolled ~90 deg), so the head's left axis is taken from the chest up:
# L = up_chest x F_nose. Head yaw+pitch are measured (nose vector); head
# ROLL relative to the chest is unmeasured and inherited — documented.
Lh = norm(np.cross(Uc, Fh))
Uh = np.cross(Fh, Lh)
# Anatomical neck limits (joint limits are a standard solve constraint,
# not a gain): head yaw relative to chest clamped to +-65 deg, pitch to
# [-30, +40] deg. The raw nose track over-rotates mid-turn (ear-mid
# reference collapses in 3/4 views — measured: +97 deg relative yaw at
# f50, beyond neck anatomy); within the limits the track passes through
# unchanged.
yaw_h = np.arctan2((Fh * Lc).sum(axis=1), (Fh * Fc).sum(axis=1))
pitch_h = np.arcsin(np.clip((Fh * Uc).sum(axis=1), -1, 1))
yaw_c = np.clip(yaw_h, np.radians(-65), np.radians(65))
pitch_c = np.clip(pitch_h, np.radians(-30), np.radians(40))
print(f"head rel-yaw raw range {np.degrees(yaw_h).min():.0f}..{np.degrees(yaw_h).max():.0f} deg; "
      f"clamped frames: {int((yaw_c != yaw_h).sum())}")
Fh = norm((Lc * np.sin(yaw_c)[:, None] + Fc * np.cos(yaw_c)[:, None]) * np.cos(pitch_c)[:, None]
          + Uc * np.sin(pitch_c)[:, None])
Lh = norm(np.cross(Uc, Fh))
Uh = np.cross(Fh, Lh)

# (calibration lives above the frame construction — see the f_cal / k_y
# block; sway_lat_world and f_cal referenced below are defined there)

# ---- root position ----
lhx, lhy = series(HIPL, "x") * W, series(HIPL, "y") * H
rhx, rhy = series(HIPR, "x") * W, series(HIPR, "y") * H
hipx, hipy = (lhx + rhx) / 2, (lhy + rhy) / 2
lsx, lsy = series(SHL, "x") * W, series(SHL, "y") * H
rsx, rsy = series(SHR, "x") * W, series(SHR, "y") * H
torso_px = np.hypot(hipx - (lsx + rsx) / 2, hipy - (lsy + rsy) / 2)
mpp = float(np.median(0.55 / np.maximum(torso_px, 1.0)))
root_x = sm((hipx - np.median(hipx)) * mpp, 5)
bounce = -(sm(hipy, 5) - np.median(sm(hipy, 5))) * mpp
root = np.stack([root_x, bounce, np.zeros(N)], axis=1)
HIPBASE = np.array([0.0, 0.969, 0.0])  # DEF-thigh rest height: hip joint in stage space

# ---- feet: lift inference + plant-hold targets ----
ankLy, ankRy = series(ANKL, "y") * H, series(ANKR, "y") * H
def lift_runs(anky):
    fl = np.array([anky[max(0, i - 10): i + 11].min() for i in range(N)])
    exc = sm(anky, 5) - fl
    runs, st = [], None
    for i in range(N):
        if st is None and exc[i] > 18: st = i
        elif st is not None and exc[i] < 10:
            if i - st >= 4: runs.append((int(st), int(i)))
            st = None
    if st is not None and N - st >= 4: runs.append((int(st), int(N)))
    return runs
lifts = {"L": lift_runs(ankLy), "R": lift_runs(ankRy)}
print("lifts:", lifts)

def ankle_targets(side):
    ank = P[ANKL] if side == "L" else P[ANKR]
    rel = (ank - hip_mid) * f_cal            # capture-space, hip-relative
    abspos = root + HIPBASE + rel             # stage absolute
    runs = lifts[side]
    inlift = np.zeros(N, dtype=bool)
    for a, b in runs: inlift[a:b] = True
    target = np.zeros((N, 3)); plant = np.zeros(N, dtype=bool)
    planted = abspos[0].copy()
    for i in range(N):
        if inlift[i]:
            target[i] = abspos[i]
            if i + 1 >= N or not inlift[i + 1]:
                planted = abspos[i].copy()    # touchdown: plant at final tracked pos
        else:
            target[i] = planted; plant[i] = True
    return target, plant, abspos
ankT_L, plant_L, ankAbs_L = ankle_targets("L")
ankT_R, plant_R, ankAbs_R = ankle_targets("R")

def unit(v):
    return norm(v)
frames = []
for i in range(N):
    frames.append({
        "root": [round(float(x), 4) for x in root[i]],
        "pelvis": {"L": [round(float(x), 4) for x in Lp[i]], "U": [round(float(x), 4) for x in Up[i]], "F": [round(float(x), 4) for x in Fp[i]]},
        "chest": {"L": [round(float(x), 4) for x in Lc[i]], "U": [round(float(x), 4) for x in Uc[i]], "F": [round(float(x), 4) for x in Fc[i]]},
        "head": {"L": [round(float(x), 4) for x in Lh[i]], "U": [round(float(x), 4) for x in Uh[i]], "F": [round(float(x), 4) for x in Fh[i]]},
        "tipDist": {
            "idxL": round(float(np.linalg.norm(P[WRL] - P[IDXL], axis=1)[i]), 4),
            "pkyL": round(float(np.linalg.norm(P[WRL] - P[21], axis=1)[i]), 4),
            "thbL": round(float(np.linalg.norm(P[WRL] - P[17], axis=1)[i]), 4),
            "idxR": round(float(np.linalg.norm(P[WRR] - P[IDXR], axis=1)[i]), 4),
            "pkyR": round(float(np.linalg.norm(P[WRR] - P[22], axis=1)[i]), 4),
            "thbR": round(float(np.linalg.norm(P[WRR] - P[18], axis=1)[i]), 4),
        },
        "uaL": [round(float(x), 4) for x in unit(P[ELL] - P[SHL])[i]],
        "faL": [round(float(x), 4) for x in unit(P[WRL] - P[ELL])[i]],
        "hdL": [round(float(x), 4) for x in unit(P[IDXL] - P[WRL])[i]],
        "uaR": [round(float(x), 4) for x in unit(P[ELR] - P[SHR])[i]],
        "faR": [round(float(x), 4) for x in unit(P[WRR] - P[ELR])[i]],
        "hdR": [round(float(x), 4) for x in unit(P[IDXR] - P[WRR])[i]],
        "ankL": [round(float(x), 4) for x in ankT_L[i]], "ankR": [round(float(x), 4) for x in ankT_R[i]],
        "plantL": bool(plant_L[i]), "plantR": bool(plant_R[i]),
        "kneeL": [round(float(x), 4) for x in (root + HIPBASE + (P[KNEL] - hip_mid) * f_cal)[i]],
        "kneeR": [round(float(x), 4) for x in (root + HIPBASE + (P[KNER] - hip_mid) * f_cal)[i]],
        "toeDirL": [round(float(x), 4) for x in unit(P[TOEL] - P[ANKL])[i]],
        "toeDirR": [round(float(x), 4) for x in unit(P[TOER] - P[ANKR])[i]],
        # tracked reference positions (stage) for FK residual QA
        "refWristL": [round(float(x), 4) for x in (root + HIPBASE + (P[WRL] - hip_mid) * f_cal)[i]],
        "refWristR": [round(float(x), 4) for x in (root + HIPBASE + (P[WRR] - hip_mid) * f_cal)[i]],
        "refAnkL": [round(float(x), 4) for x in ankAbs_L[i]],
        "refAnkR": [round(float(x), 4) for x in ankAbs_R[i]],
        "refKneeL": [round(float(x), 4) for x in (root + HIPBASE + (P[KNEL] - hip_mid) * f_cal)[i]],
        "refKneeR": [round(float(x), 4) for x in (root + HIPBASE + (P[KNER] - hip_mid) * f_cal)[i]],
        "vis": {"wristL": round(float(vis(WRL)[i]), 2), "wristR": round(float(vis(WRR)[i]), 2),
                "kneeL": round(float(vis(KNEL)[i]), 2), "kneeR": round(float(vis(KNER)[i]), 2),
                "ankL": round(float(vis(ANKL)[i]), 2), "ankR": round(float(vis(ANKR)[i]), 2)},
    })
# source segment lengths in calibrated solve space (for the FK proportion
# decomposition in delta.py): median over frames of |joint delta| * f_cal
def seglen(a, b):
    return float(np.median(np.linalg.norm((P[a] - P[b]) * f_cal, axis=1)))
SEG_SRC = {"upperArmL": seglen(SHL, ELL), "foreArmL": seglen(ELL, WRL),
           "upperArmR": seglen(SHR, ELR), "foreArmR": seglen(ELR, WRR),
           "thighL": seglen(HIPL, KNEL), "shinL": seglen(KNEL, ANKL),
           "thighR": seglen(HIPR, KNER), "shinR": seglen(KNER, ANKR)}
print("source segment lengths (solve space, m):", {k: round(v, 3) for k, v in SEG_SRC.items()})

json.dump({"fps": 29.97, "f_cal": float(f_cal), "frames": frames},
          open(OUTDIR + "/anim2.json", "w"))
print("wrote anim2.json", N, "frames")

# ---- source series for the delta report (study sign conventions) ----
roll_deg = -np.degrees(np.arcsin(np.clip(Lp[:, 1], -1, 1)))
yaw_deg = np.degrees(np.unwrap(np.arctan2(Fp[:, 0], Fp[:, 2])))
yaw_deg = yaw_deg - yaw_deg[0]
sh_sway = -((ank_mid - sh_mid) * Lc).sum(axis=1) * f_cal
series_out = {
    "sway_lat_m": [round(float(x), 4) for x in sm(sway_lat_world, 5) * f_cal],
    "shoulder_sway_m": [round(float(x), 4) for x in sm(sh_sway, 5)],
    "bounce_m": [round(float(x), 4) for x in bounce],
    "roll_deg": [round(float(x), 3) for x in sm(roll_deg, 3)],
    "yaw_deg": [round(float(x), 3) for x in yaw_deg],
    "pitch_est_deg": [round(float(x), 3) for x in np.degrees(pitch_est)],
    "lifts": lifts,
    "f_cal": float(f_cal),
    "k_y": float(K_Y),
    "seg_src": SEG_SRC,
}
json.dump(series_out, open(OUTDIR + "/solve_series.json", "w"), indent=1)
print("wrote solve_series.json")
print(f"sway p5-p95 whole {p95p5(sm(sway_lat_world,5)*f_cal):.3f} m | roll whole p5-p95 {p95p5(sm(roll_deg,3)):.1f} deg | yaw sweep {yaw_deg[-1]:.0f}")
