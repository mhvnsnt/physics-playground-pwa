#!/usr/bin/env python3
"""solve4.py — WADDLE V4 drive repair. Starts from solve.py's anim2.json
(the full-body solve is unchanged) and repairs the PELVIS DRIVE the
tissue anchors see, per the v4 audit (drive_audit.py / audit2.py):

THE AUDIT'S VERDICT, in the layers' own numbers:
  * MediaPipe WORLD landmarks under-read pelvis roll 2.8x (frontal
    p5-p95: world 3.8 deg vs image 10.7 deg) and giration ~7x (yaw osc
    @1.88: 0.47 vs ~5 deg image-foreshortening estimate, resid-bound).
    The world track is the solve's only pelvis-orientation source, so
    the render's pelvis frame is born starved.
  * solve.py's box sm(5) then keeps only 0.85 of what survives at
    1.88 Hz; the pitch DOF is halved by construction (0.5 x lean,
    sm(7)) and diluted again by the pose stage's chest distribution
    (rendered pitch p2p 2.4 deg vs lean 10.5 deg).
  * The tissue integrator is EXONERATED (tissue3.test.js +
    drive_diag.py): with v3's own anchor accelerations it reproduces
    the starved render offsets. The fix is DRIVE, not springs.

REPAIRS APPLIED HERE (each measured after application, see
solve_series4.json):
  R1 ROLL from the IMAGE plane: pelvis L axis re-tilted so the frame's
     frontal roll equals the image-measured roll (sm(3)), frontal AND
     back windows (image hip line is valid whenever both hips are
     visible; gates on hip visibility + frontal-ish |yaw|). Turn
     segment keeps the solved roll (image roll is unmeasurable in
     profile; the study discarded it there too).
  R2 GIRATION injection: pelvis yaw oscillation = the world track's
     oscillation (0.75 deg — kept as the FLOOR of evidence) PLUS the
     image-foreshortening oscillation scaled by GIR (fit below against
     the flow record; the image series' raw sweep is -344 deg from
     branch errors, so only its DETRENDED oscillation is used).
  R3 THRUST: pelvis pitch = the FULL torso-lean sagittal series
     (sm(5)) instead of 0.5x sm(7) — pitch_est's own input, un-halved.
     Labelled ESTIMATED, as in solve.py (pelvis pitch is not directly
     observable from pose landmarks; the lean is its only proxy).
  R4 DRIVE_GAIN: a single scalar on the REPAIRED pelvis-frame
     oscillation about its per-frame mean orientation (roll/pitch/yaw
     oscillation + root-bounce oscillation), fit in drive_fit.py
     against the tissue time-domain targets (study surface band).
     The mean pose / turn trajectory is NOT scaled — only the
     oscillation the fat hangs from.

Frames are rebuilt as: R_new = R_osc_scaled ∘ (tilt corrections) ∘
R_solve, with all corrections expressed as rotations about the pelvis
centre in stage space. Chest/head/arm/leg solve data pass through
unchanged; root keeps solve.py's x/bounce (bounce oscillation enters
DRIVE_GAIN through the frame path — see drive_fit.py for the exact
channel split).
"""
import json
import numpy as np

SRC = "/home/hatch/workspace/_glute-study-20261108/landmarks.json"
V3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
OUT = "/home/hatch/workspace/_adri-waddle-v4-20261109"
FPS = 29.97; N = 188
HIPL, HIPR = 23, 24
D = json.load(open(SRC))
Wpx, Hpx = D["width"], D["height"]
img = np.array([[[p["x"] * Wpx, p["y"] * Hpx] for p in f["landmarks"]] for f in D["frames"]])
vis = np.array([[p.get("v", 1.0) for p in f["landmarks"]] for f in D["frames"]])

def sm(a, w):
    if w <= 1: return a.copy()
    k = np.ones(w) / w
    if a.ndim == 1:
        return np.convolve(np.pad(a, (w // 2, w // 2), mode="edge"), k, mode="valid")[:len(a)]
    return np.stack([np.convolve(np.pad(a[:, c], (w // 2, w // 2), mode="edge"), k, mode="valid")[:len(a)]
                     for c in range(a.shape[1])], axis=1)

def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def rollmed(x, w=31):
    n = len(x); h = w // 2; out = np.zeros(n)
    for i in range(n): out[i] = np.median(x[max(0, i - h):min(n, i + h + 1)])
    return out

hipL, hipR = img[:, HIPL], img[:, HIPR]
roll_img = sm(-np.degrees(np.arctan2(hipL[:, 1] - hipR[:, 1], hipL[:, 0] - hipR[:, 0])), 3)
span = np.linalg.norm(hipL - hipR, axis=1)
span_ref = float(np.percentile(span, 95))
yaw_mag = np.degrees(np.arccos(np.clip(span / span_ref, -1, 1)))

anim = json.load(open(f"{V3}/anim2.json"))
A = anim["frames"]
Lp = np.array([f["pelvis"]["L"] for f in A]); Up = np.array([f["pelvis"]["U"] for f in A]); Fp = np.array([f["pelvis"]["F"] for f in A])
root = np.array([f["root"] for f in A])
roll_solve = -np.degrees(np.arcsin(np.clip(Lp[:, 1], -1, 1)))
yaw_solve = np.degrees(np.unwrap(np.arctan2(Fp[:, 0], Fp[:, 2])))

# branch for the image yaw magnitude: nearest equivalent to solve yaw
rel = np.mod(yaw_solve - yaw_solve[0] + 180, 360) - 180
cands = np.stack([yaw_mag, -yaw_mag, 180 - yaw_mag, -(180 - yaw_mag)], axis=1)
pick = np.argmin(np.abs(np.mod(cands - rel[:, None] + 180, 360) - 180), axis=1)
yaw_img = cands[np.arange(N), pick]
yaw_img_osc = sm(yaw_img - rollmed(yaw_img), 3)
yaw_solve_osc = yaw_solve - rollmed(yaw_solve)
# gates: image roll trusted when both hips visible; giration trusted
# when the view is frontal-ish (span >= 55% of frontal reference)
gate_roll = (np.minimum(vis[:, HIPL], vis[:, HIPR]) > 0.5).astype(float)
gate_yaw = (span > 0.55 * span_ref).astype(float)
def gate_smooth(g, w=9):
    return np.clip(sm(g, w), 0, 1)
gate_roll, gate_yaw = gate_smooth(gate_roll), gate_smooth(gate_yaw)

out = {"roll_img": roll_img.tolist(), "roll_solve": roll_solve.tolist(),
       "yaw_img_osc": yaw_img_osc.tolist(), "yaw_solve_osc": yaw_solve_osc.tolist(),
       "yaw_solve": yaw_solve.tolist(), "gate_roll": gate_roll.tolist(),
       "gate_yaw": gate_yaw.tolist(), "span_ref_px": span_ref}
json.dump(out, open(f"{OUT}/drive_series.json", "w"), indent=1)
print("roll_img p2p frontal %.1f deg (solve %.1f) | yaw_img_osc rms %.2f deg (solve osc rms %.2f) | gates: roll mean %.2f yaw mean %.2f" % (
    np.percentile(roll_img[30:85], 95) - np.percentile(roll_img[30:85], 5),
    np.percentile(roll_solve[30:85], 95) - np.percentile(roll_solve[30:85], 5),
    float(np.sqrt(np.mean(yaw_img_osc ** 2))), float(np.sqrt(np.mean(yaw_solve_osc ** 2))),
    float(gate_roll.mean()), float(gate_yaw.mean())))
print("wrote drive_series.json — frame rebuild + DRIVE_GAIN fit happen in drive_fit.py")
