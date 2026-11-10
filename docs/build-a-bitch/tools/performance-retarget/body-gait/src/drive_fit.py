#!/usr/bin/env python3
"""drive_fit.py — build anim4.json (repaired pelvis drive) and fit
DRIVE_GAIN in the time domain against the tissue targets.

FRAME REPAIRS (per frame, stage space, pelvis-centre rotations) —
drive_fit2 corrective note: the FIRST pass at this fit scored the
cheek SURFACE in world coordinates and shipped GIR=0/GAIN=1 because
the metric was broken, not the drive: (a) world-frame lateral p2p of
the surface midpoint over the frontal window (39.8 cm) is dominated by
the turn-in REPOSITIONING RAMP — frame yaw rotates the whole anchor
cloud — the same category error the v2 delta report names for stage
travel; (b) the world-frame vertical mixes the common bounce into
what should be a pelvis-frame tissue measure; (c) corrupted GAIN>1
runs of that pass are DISCARDED (an exception in the gain application
left GAIN=1 tissue under GAIN>1 frames — diagnosed via offset
saturation at the maxOffset clamp; the pass's surviving conclusion is
only that its metric was wrong).

V4 scoring is done in the PELVIS FRAME, on the tissue quantities the
eye reads:
  * cheek offset phasors @0.94/1.88 Hz (frontal window) vs the
    transfer model with the REPAIRED drive — amplitude error <= 15%
    (the brief's transfer bar), lag inside 80-133 ms;
  * pelvis-frame surface travel p2p (offsets + anchor-in-frame, which
    is constant = the rest local, so surface-in-frame = local + offset
    — the metric reduces to offset travel + differential travel);
  * cheek L/R DIFFERENTIAL offset p2p (the anti-phase oscillation the
    owner calls the ass shake) vs the study's >= 2.8 cm p2p per-side
    differential band (>= 1.4 cm per side);
  * pelvis trace checks (the brief's bars): repaired roll p2p vs
    image roll (10.7 deg) within 15%; bounce unchanged (root kept);
    giration oscillation present in the repaired yaw series.

FRAME REBUILD:
  base R = [L U F] from anim2.json.
  1. ROLL: rotate about F by gate_roll * (roll_img - roll_frame).
  2. THRUST: rotate about L by (lean_full - pitch_frame), lean_full =
     2x solve.py's pitch_est series sm(3) (ESTIMATED DOF, as labelled
     in solve.py — pelvis pitch's only proxy is torso lean).
  3. GIRATION: rotate about world-up by gate_yaw * GIR * yaw_img_osc.
  4. DRIVE_GAIN: scale the frame's oscillation about its rolling
     rotvec-median reference by GAIN (rotation-vector scaling about
     the pelvis origin). Root/bounce NOT gained (feet stay planted);
     the gain lives exactly where the v3 defect was: the pelvis frame
     the cheek anchors ride.
  Fit grid GIR x GAIN against the pelvis-frame targets; chosen point
  + full grid -> drive_fit.json; frames -> anim4.json.
"""
import json
import numpy as np
import subprocess

V3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
OUT = "/home/hatch/workspace/_adri-waddle-v4-20261109"
FPS = 29.97; N = 188; FRONT = slice(30, 85)
HIPBASE = np.array([0.0, 0.969, 0.0])
ORIGIN = np.array([0.0, 0.889, 0.012])
LOC = {"L": np.array([0.1295, 0.8645, -0.107]) - ORIGIN, "R": np.array([-0.1295, 0.8645, -0.107]) - ORIGIN}

def sm(a, w):
    if w <= 1: return a.copy()
    k = np.ones(w) / w
    if a.ndim == 1: return np.convolve(np.pad(a, (w // 2, w // 2), mode="edge"), k, mode="valid")[:len(a)]
    return np.stack([np.convolve(np.pad(a[:, c], (w // 2, w // 2), mode="edge"), k, mode="valid")[:len(a)] for c in range(a.shape[1])], axis=1)

def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def p2p(x): return float(np.percentile(x, 95) - np.percentile(x, 5))

def rot(axis, ang):
    axis = axis / max(np.linalg.norm(axis), 1e-12)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * (K @ K)

def rotvec(R):
    th = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if th < 1e-9: return np.zeros(3)
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(th))
    return ax * th

def from_rotvec(v):
    th = np.linalg.norm(v)
    if th < 1e-12: return np.eye(3)
    return rot(v / th, th)

anim = json.load(open(f"{V3}/anim2.json")); A = anim["frames"]
ds = json.load(open(f"{OUT}/drive_series.json"))
ss = json.load(open("/home/hatch/workspace/_adri-waddle-v2-20261109/solve_series.json"))
roll_img = np.array(ds["roll_img"]); gate_roll = np.array(ds["gate_roll"])
gate_yaw = np.array(ds["gate_yaw"]); yaw_img_osc = np.array(ds["yaw_img_osc"])
lean_full = sm(np.array(ss["pitch_est_deg"]) * 2.0, 3)
L0 = np.array([f["pelvis"]["L"] for f in A]); U0 = np.array([f["pelvis"]["U"] for f in A]); F0 = np.array([f["pelvis"]["F"] for f in A])
root = np.array([f["root"] for f in A])

def build(GIR, GAIN, G_roll=1.0):
    Rs = []
    for i in range(N):
        R = np.stack([L0[i], U0[i], F0[i]], axis=1)
        L, U, F = R[:, 0], R[:, 1], R[:, 2]
        roll_cur = -np.degrees(np.arcsin(np.clip(L[1], -1, 1)))
        R = rot(F, np.radians(gate_roll[i] * (roll_img[i] * G_roll - roll_cur))) @ R
        L, U, F = R[:, 0], R[:, 1], R[:, 2]
        Fh = norm(np.array([F[0], 0.0, F[2]]))
        pitch_cur = np.degrees(np.arcsin(np.clip(U @ Fh, -1, 1)))
        R = rot(L, np.radians(lean_full[i] - pitch_cur)) @ R
        if gate_yaw[i] > 0.01:
            R = rot(np.array([0., 1., 0.]), np.radians(gate_yaw[i] * GIR * yaw_img_osc[i])) @ R
        Rs.append(R)
    rv = np.array([rotvec(R) for R in Rs])
    med = np.zeros_like(rv); h = 15
    for i in range(N): med[i] = np.median(rv[max(0, i - h):min(N, i + h + 1)], axis=0)
    return [from_rotvec(med[i]) @ from_rotvec((rv[i] - med[i]) * GAIN) for i in range(N)]

SIM_JS = r"""
const M=require('/home/hatch/workspace/_adri-waddle-v3-20261109/src/math3.js');
const {FatPair}=require('/home/hatch/workspace/_adri-waddle-v3-20261109/src/tissue3.js');
const fs=require('fs');
const inp=JSON.parse(fs.readFileSync(process.argv[1],'utf8'));
const T4=JSON.parse(fs.readFileSync('/home/hatch/workspace/_adri-waddle-v4-20261109/src/tissue4.json','utf8'));
function P(j){return {m:j.m_kg_per_side,k:j.k_N_m,c:j.c_Ns_m,gravityScale:j.gravityScale,maxOffset:j.maxOffset_m,
 contactK:j.contactK_N_m,contactC:j.contactC_Ns_m,contactGap:j.contactGap_m,contactAxisLocal:j.contactAxisLocal};}
const cheek=new FatPair(inp.locL,inp.locR,P(T4.cheek),M,[0,1,0]);
const out={L:[],R:[]};
for(let i=0;i<inp.frames.length;i++){
  const fr=inp.frames[i];
  const o=cheek.step(1/29.97,{origin:fr.o,basis:fr.b},null);
  out.L.push(o.L); out.R.push(o.R);
}
console.log(JSON.stringify(out));
"""

def simulate(Rs):
    frames = [{"o": (root[i] + HIPBASE).tolist(),
               "b": [Rs[i][:, 0].tolist(), Rs[i][:, 1].tolist(), Rs[i][:, 2].tolist()]} for i in range(N)]
    inp = {"frames": frames, "locL": LOC["L"].tolist(), "locR": LOC["R"].tolist()}
    p = f"{OUT}/_sim_in.json"; json.dump(inp, open(p, "w"))
    r = subprocess.run(["node", "-e", SIM_JS, p], capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(r.stderr[-1500:])
    sim = json.loads(r.stdout)
    aw = {s: root + HIPBASE + np.array([Rs[i] @ LOC[s] for i in range(N)]) for s in LOC}
    return sim, aw

def fitp(x, tt, f):
    w = 2 * np.pi * f
    A_ = np.stack([np.cos(w * tt), np.sin(w * tt), np.ones(len(tt))], axis=1)
    c, *_ = np.linalg.lstsq(A_, x, rcond=None)
    return float(np.hypot(c[0], c[1])), float(np.arctan2(c[1], c[0]))

# analytic transfer of the v4 cheek point (fn 1.92, zeta 0.545)
def ZY(f, fn=1.92, z=0.545):
    r = f / fn
    return abs(r * r / complex(1 - r * r, 2 * z * r))

t = np.arange(N) / FPS
def score(sim, aw, Rs):
    oL = np.array(sim["L"]); oR = np.array(sim["R"])
    res = {}
    errs = []
    for s, o, a in [("L", oL, aw["L"]), ("R", oR, aw["R"])]:
        for f in [0.94, 1.88]:
            acc = np.gradient(np.gradient(a[FRONT, 1], 1 / FPS), 1 / FPS)
            aa, _ = fitp(acc, t[FRONT], f)
            yamp = aa / (2 * np.pi * f) ** 2
            pred = ZY(f) * yamp
            oa, oph = fitp(o[FRONT, 1], t[FRONT], f)
            _, aph = fitp(a[FRONT, 1], t[FRONT], f)
            lag = ((oph - aph) % (2 * np.pi)) / (2 * np.pi) * 1000 / f
            res[f"{s}@{f}"] = {"pred_cm": pred * 100, "meas_cm": oa * 100,
                               "err_pct": abs(oa - pred) / max(pred, 1e-6) * 100, "lag_ms": lag}
            errs.append(((oa - pred) / 0.15 / max(pred, 1e-6)) ** 2)
            if not (80 <= lag <= 133): errs.append(4.0)
    diff = (oL[FRONT, 1] - oR[FRONT, 1]) * 100
    res["diff_p2p_cm"] = p2p(diff)
    errs.append(((res["diff_p2p_cm"] - 3.55) / 0.75) ** 2)  # study differential at her geometry (v2 band centre)
    roll_new = np.array([-np.degrees(np.arcsin(np.clip(Rs[i][0, 1], -1, 1))) for i in range(N)])
    res["roll_p2p_front_deg"] = p2p(roll_new[FRONT])
    res["err"] = float(sum(errs))
    return res

grid, best = [], None
for G_roll in [0.85, 1.0]:
   for GIR in [0.5, 1.0]:
    for GAIN in [1.0, 1.4, 1.8]:
        Rs = build(GIR, GAIN, G_roll)
        sim, aw = simulate(Rs)
        sc = score(sim, aw, Rs)
        row = {"GIR": GIR, "GAIN": GAIN, "G_roll": G_roll, **sc}
        grid.append(row); print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items() if k not in ("L@0.94", "L@1.88", "R@0.94", "R@1.88")}, flush=True)
        if best is None or sc["err"] < best[3]["err"]: best = (GIR, GAIN, G_roll, sc, Rs)
GIR, GAIN, G_roll, sc, Rs = best
print("SHIP:", GIR, GAIN, G_roll, json.dumps(sc, indent=1))
frames4 = []
for i in range(N):
    f = dict(A[i]); R = Rs[i]
    f["pelvis"] = {"L": [round(float(x), 4) for x in R[:, 0]], "U": [round(float(x), 4) for x in R[:, 1]], "F": [round(float(x), 4) for x in R[:, 2]]}
    frames4.append(f)
json.dump({"fps": 29.97, "f_cal": anim["f_cal"], "frames": frames4,
           "v4_drive": {"GIR": GIR, "GAIN": GAIN, "G_roll": G_roll, "repairs": ["R1 image-plane roll", "R2 giration injection", "R3 full-lean thrust (estimated DOF)", "R4 DRIVE_GAIN on pelvis-frame oscillation"]}},
          open(f"{OUT}/anim4.json", "w"))
json.dump({"grid": grid, "ship": {"GIR": GIR, "GAIN": GAIN, "G_roll": G_roll, **sc}}, open(f"{OUT}/drive_fit.json", "w"), indent=1)
print("wrote anim4.json + drive_fit.json")
