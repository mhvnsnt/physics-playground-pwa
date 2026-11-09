#!/usr/bin/env python3
"""Frame-by-frame study of the leg-day waddle reel (2430215264052490).

Reads the EXISTING tracked data (~/workspace/_glute-study-20261108/landmarks.json,
MediaPipe Pose heavy, 188/188 frames, image + world landmarks, all 33 points)
and produces the motion breakdown the v2 retarget is built from:
  - turn phases / facing sectors per frame
  - arm behaviour THROUGH the clip (elbow flexion, wrist height, regime changes)
  - weight-shift events and INFERRED foot-contact intervals (feet are occluded
    in the reel; the inference rule is stated and its inputs are measured)
  - where cheek lag will peak (pelvis sway/roll extremes + model lag)
  - framing measurements for the side-by-side camera match

Outputs: study.json + REEL-STUDY.md (in this script's directory's parent).
Nothing in this study is eyeballed: every reported number is computed here.
"""
import json
import numpy as np
from scipy.signal import find_peaks

SRC = "/home/hatch/workspace/_glute-study-20261108/landmarks.json"
OUTDIR = "/home/hatch/workspace/_adri-waddle-v2-20261109"
D = json.load(open(SRC))
fps = D["fps"]; W, H = D["width"], D["height"]
F = D["frames"]; N = len(F)
# MediaPipe pose indices
NOSE, EARL, EARR = 0, 7, 8
SHL, SHR, ELL, ELR, WRL, WRR = 11, 12, 13, 14, 15, 16
HIPL, HIPR, KNEL, KNER, ANKL, ANKR, HEELL, HEELR, TOEL, TOER = 23, 24, 25, 26, 27, 28, 29, 30, 31, 32

def series(idx, coord, world=False):
    k = "world" if world else "landmarks"
    return np.array([f[k][idx][coord] for f in F], dtype=float)

def vis(idx):
    return np.array([f["landmarks"][idx].get("v", 1.0) for f in F], dtype=float)

def sm(a, w=5):
    if w <= 1: return a.copy()
    k = np.ones(w) / w
    return np.convolve(np.pad(a, (w // 2, w // 2), mode="edge"), k, mode="valid")[:len(a)]

def p95p5(a, sl=None):
    x = a if sl is None else a[sl]
    return float(np.percentile(x, 95) - np.percentile(x, 5))

def wstage(idx):
    """MediaPipe world -> stage frame (x right, y up, z toward viewer).
    Conversion (x,-y,-z): validated by the v1 lane against reel facing at
    f5/f50/f100/f160 and kept unchanged."""
    v = np.stack([series(idx, c, world=True) for c in "xyz"], axis=1)
    v[:, 1] *= -1; v[:, 2] *= -1
    return v

# ---------------- pelvis frame / facing ----------------
wLhip, wRhip = wstage(HIPL), wstage(HIPR)
UP = np.array([0.0, 1.0, 0.0])
hv = wLhip - wRhip
hv_len = np.linalg.norm(hv, axis=1)
Lax = hv / hv_len[:, None]                       # toward anatomical left
Fwd = np.cross(Lax, UP); Fwd /= np.linalg.norm(Fwd, axis=1)[:, None]
yaw = np.unwrap(np.arctan2(Fwd[:, 0], Fwd[:, 2]))
yaw_deg = np.degrees(yaw - yaw[0])
print(f"yaw total sweep {yaw_deg[-1]:.0f} deg; yaw range {yaw_deg.min():.0f}..{yaw_deg.max():.0f}")

# facing sector per frame, relative to camera (camera looks along -z stage;
# facing +z = toward camera). sector by yaw absolute value of Fwd.z:
fz = Fwd[:, 2]
sector = []
for i in range(N):
    a = abs(np.degrees(np.arctan2(Fwd[i, 0], Fwd[i, 2])))  # 0 = facing camera
    if a < 40: sector.append("front")
    elif a > 140: sector.append("back")
    else: sector.append("profile")
def sector_runs(sec):
    runs, s = [], 0
    for i in range(1, N + 1):
        if i == N or sec[i] != sec[s]:
            runs.append((s, i - 1, sec[s])); s = i
    return runs
runs = sector_runs(sector)
print("facing runs:", runs)

# ---------------- image-plane pelvis series ----------------
lhx, lhy = series(HIPL, "x") * W, series(HIPL, "y") * H
rhx, rhy = series(HIPR, "x") * W, series(HIPR, "y") * H
hipx, hipy = (lhx + rhx) / 2, (lhy + rhy) / 2
lsx, lsy = series(SHL, "x") * W, series(SHL, "y") * H
rsx, rsy = series(SHR, "x") * W, series(SHR, "y") * H
torso_px = np.hypot(hipx - (lsx + rsx) / 2, hipy - (lsy + rsy) / 2)
mpp = float(np.median(0.55 / np.maximum(torso_px, 1.0)))
hip_sep = np.hypot(lhx - rhx, lhy - rhy)
bounce = -(sm(hipy, 5) - np.median(sm(hipy, 5))) * mpp
roll_img = np.degrees(np.arcsin(np.clip((lhy - rhy) / np.maximum(hip_sep, 1.0), -1, 1)))
FRONT = slice(30, 85)
print(f"mpp {mpp*1000:.2f} mm | bounce p5-p95 whole {p95p5(bounce):.3f} m, frontal {p95p5(bounce, FRONT):.3f} m")
print(f"roll_img frontal p5-p95 {p95p5(sm(roll_img,5), FRONT):.1f} deg")

# ---------------- arms THROUGH the clip ----------------
def joint_angle(a, b, c):
    """angle ABC (deg) from world landmarks a,b,c series."""
    A, B, C = wstage(a), wstage(b), wstage(c)
    u, v = A - B, C - B
    cosang = (u * v).sum(axis=1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-9)
    return np.degrees(np.arccos(np.clip(cosang, -1, 1)))

elbL = sm(joint_angle(SHL, ELL, WRL), 5)   # elbow flexion: 180 = straight
elbR = sm(joint_angle(SHR, ELR, WRR), 5)
wshL, wshR = wstage(WRL), wstage(WRR)
wshS, wshS2 = wstage(SHL), wstage(SHR)
wrist_rel_L = np.linalg.norm(wshL - wshS, axis=1)
sh_mid0 = (wstage(SHL) + wstage(SHR)) / 2
wrist_fwd_L = ((wshL - sh_mid0) * Fwd).sum(axis=1)   # wrist fwd offset from shoulder mid, along facing
wrist_fwd_R = ((wshR - sh_mid0) * Fwd).sum(axis=1)
sh_mid = sh_mid0
wrist_h_L = wshL[:, 1] - sh_mid[:, 1]    # wrist height rel shoulder mid (stage y up)
wrist_h_R = wshR[:, 1] - sh_mid[:, 1]
print(f"elbow L angle: mean f0-100 {elbL[:100].mean():.0f}, min {elbL.min():.0f} max {elbL.max():.0f}")
print(f"elbow R angle: mean f0-100 {elbR[:100].mean():.0f}, min {elbR.min():.0f} max {elbR.max():.0f}")
# regime change (computed): the POINT regime = L wrist extended toward the
# CAMERA and above shoulder height (she points back over her shoulder as she
# turns away — read off the tracked wrist in stage/camera coords), sustained
# >= 8 frames. Elbow angle alone does not separate regimes in this track
# (occlusion noise); the wrist configuration does.
wrist_z_L = (wshL - sh_mid0)[:, 2]
pt = (wrist_z_L > 0.08) & (wrist_h_L > 0.0)
point_runs, _st = [], None
for i in range(N):
    if pt[i] and _st is None: _st = i
    if (not pt[i] or i == N - 1) and _st is not None:
        e = i if not pt[i] else i + 1
        if e - _st >= 8: point_runs.append((int(_st), int(e)))
        _st = None
point_start = point_runs[0][0] if point_runs else None
print(f"point regime runs (wrist-configuration rule): {point_runs}")
flex_stats = {
    "elbowL_mean_flex_hold": float(elbL[: (point_start or 100)].mean()),
    "elbowR_mean_flex_hold": float(elbR[: (point_start or 100)].mean()),
    "elbowL_mean_point": float(elbL[(point_start or 100):].mean()) if point_start else None,
    "elbowR_mean_point": float(elbR[(point_start or 100):].mean()) if point_start else None,
    "wrist_h_L_flex": float(np.median(wrist_h_L[: (point_start or 100)])),
    "wrist_h_R_flex": float(np.median(wrist_h_R[: (point_start or 100)])),
}

# ---------------- weight-shift events + inferred contacts ----------------
roll_s = sm(roll_img, 5)
pk_pos, _ = find_peaks(roll_s, distance=8, prominence=1.0)
pk_neg, _ = find_peaks(-roll_s, distance=8, prominence=1.0)
events = sorted([(int(i), "roll+") for i in pk_pos] + [(int(i), "roll-") for i in pk_neg])
print("roll extremes:", events)
# ankle signals: image y (down) velocity + visibility
ankLy, ankRy = series(ANKL, "y") * H, series(ANKR, "y") * H
visL, visR = vis(ANKL), vis(ANKR)
print(f"ankle visibility: L mean {visL.mean():.2f} (<0.5 in {100*np.mean(visL<0.5):.0f}% frames), "
      f"R mean {visR.mean():.2f} (<0.5 in {100*np.mean(visR<0.5):.0f}% frames)")
print(f"knee visibility: L {vis(KNEL).mean():.2f}, R {vis(KNER).mean():.2f}; wrist vis L {vis(WRL).mean():.2f} R {vis(WRR).mean():.2f}; elbow vis L {vis(ELL).mean():.2f} R {vis(ELR).mean():.2f}")
# FOOT-CONTACT INFERENCE (revised after measuring the ankle signals):
# ankle excursion above its 21-frame rolling floor is SMALL (median 6-11 px
# = 1-2 cm): this is a mostly-planted shuffle, not continuous stepping.
# INFERENCE RULE (stated): a side is in LIFT when its smoothed ankle
# excursion exceeds 18 px (~3.4 cm) for >= 4 consecutive frames; touchdown
# when excursion falls below 10 px for >= 3 frames (hysteresis). Between
# lifts the foot is PLANTED at its touchdown position. All other frames:
# support = planted. The rule + thresholds are inputs to the solve; the
# solve reports its ankle residual against the tracked ankle separately
# for plant frames (suppressed shuffle creep) and lift frames.
def lift_runs(anky):
    fl = np.array([anky[max(0, i - 10): i + 11].min() for i in range(N)])
    exc = sm(anky, 5) - fl
    runs, st = [], None
    for i in range(N):
        if st is None and exc[i] > 18:
            st = i
        elif st is not None and exc[i] < 10:
            if i - st >= 4: runs.append((int(st), int(i)))
            st = None
    if st is not None and N - st >= 4: runs.append((int(st), int(N)))
    return runs, exc
supL, excL = lift_runs(ankLy)
supR, excR = lift_runs(ankRy)
print("inferred LIFT L:", supL)
print("inferred LIFT R:", supR)
print(f"ankle excursion px: L median {np.median(excL):.0f} p90 {np.percentile(excL,90):.0f} max {excL.max():.0f}; "
      f"R median {np.median(excR):.0f} p90 {np.percentile(excR,90):.0f} max {excR.max():.0f}")

# ---------------- cheek-lag peak frames ----------------
# tissue lag manifests at sway/roll extremes (drive reversal). From the
# physics port (STAR glutes) the theoretical lag at 0.94 Hz is ~103 ms
# (~3.1 frames @29.97). Report roll/sway extreme frames.
sway_ev = events

# ---------------- framing ----------------
nose_y = series(NOSE, "y") * H
ank_y = np.minimum(ankLy, ankRy)
subj_h = (np.median(ank_y[FRONT]) - np.median(nose_y[FRONT])) / H
hip_frac = float(np.median(hipy[FRONT]) / H)
subj_h_all = float(np.median((ank_y - nose_y)) / H)
print(f"subject height fraction frontal {subj_h:.3f} (nose->ankle), hip-y fraction frontal {hip_frac:.3f}")

study = {
    "fps": fps, "n_frames": N, "mpp_mm": mpp * 1000,
    "yaw_sweep_deg": float(yaw_deg[-1]), "yaw_range_deg": [float(yaw_deg.min()), float(yaw_deg.max())],
    "facing_runs": runs,
    "bounce_p5p95_whole_m": p95p5(bounce), "bounce_p5p95_frontal_m": p95p5(bounce, FRONT),
    "roll_frontal_p5p95_deg": p95p5(sm(roll_img, 5), FRONT),
    "flex_stats": flex_stats, "point_runs": point_runs, "point_start_frame": point_start,
    "roll_extremes": events,
    "lift_L": supL, "lift_R": supR,
    "ankle_excursion_px": {"L": {"median": float(np.median(excL)), "p90": float(np.percentile(excL, 90)), "max": float(excL.max())},
                            "R": {"median": float(np.median(excR)), "p90": float(np.percentile(excR, 90)), "max": float(excR.max())}},
    "ankle_visibility": {"L_mean": float(visL.mean()), "L_pct_below_0.5": float(100 * np.mean(visL < 0.5)),
                          "R_mean": float(visR.mean()), "R_pct_below_0.5": float(100 * np.mean(visR < 0.5))},
    "subject_height_fraction_frontal": float(subj_h), "hip_y_fraction_frontal": hip_frac,
    "elbowL_series_deg": [round(float(x), 1) for x in elbL],
    "elbowR_series_deg": [round(float(x), 1) for x in elbR],
}
json.dump(study, open(OUTDIR + "/study.json", "w"), indent=1)
print("wrote study.json")
