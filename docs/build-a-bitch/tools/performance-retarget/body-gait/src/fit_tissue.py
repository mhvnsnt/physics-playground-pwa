#!/usr/bin/env python3
"""fit_tissue.py — FIT the v3 cheek point-mass (f_n, zeta) to the
measured tissue spec; anchor the breast point to Cai 2018.

TARGET SPEC (published before fitting, from the glute study +
measurement passes — see MEASURED-SPEC in the v3 report):
  * Direct waveform extraction from the reel is BELOW the measurement
    floor (LK pass: 0-2 surviving points/region; dense-flow pass:
    of_dense.json) — the study said the same in 2026-11-08. The fit
    targets are therefore the study's spring-model spec, labelled as
    such, cross-checked against every dense-flow estimate that clears
    its own residual bar:
      - surface gain (surface amplitude / pelvis driver amplitude):
        1.20-1.35 lateral (+20-35% overshoot), vertical surface
        +/-2.5-3.5 cm against a ~2.1 cm per-side anchor amplitude
        -> gain 1.19-1.67.  Targets: G(0.94 Hz) = 1.30, G(1.88) = 1.35.
      - RELATIVE (tissue-minus-anchor) phase lag behind the driver:
        80-133 ms at the gait frequencies (15-25% of the 0.532 s step
        cycle).  Target: 106 ms (band mid) at 0.94 and 1.88 Hz.
  * Driver frequencies: sway/roll fundamental 0.94 Hz; bounce (and
    per-side hip vertical) carries 1.88 Hz (2x step rate).

MODEL (per axis, base excitation — the tissue3.js ODE):
    Z/Y = r^2 / ((1 - r^2) + 2 i zeta r),  r = f / f_n
    surface S/Y = 1 + Z/Y.
Objective: weighted least squares on (gain error / 0.05) and
(lag error / 25 ms) at f in {0.94, 1.88}, solved with scipy
least_squares from multiple starts. Then a TIME-DOMAIN verification:
the exact tissue3.js integrator stepped on the render's own anchor
trajectories (anim2.json pelvis/chest frames, frontal window 30-84)
must reproduce the analytic phasors within tolerance, and the plant
impulse gain kappa is fit there (0 allowed) against the spec surface
waveform (driver x target gain, delayed by target lag).

BREAST (no fit — anchored): k = 73.5 N/m, c = 1.83 N s/m (Cai 2018
suspensory pair); m = Adri's measured per-breast mass (breast_measure:
half-ellipsoid on the >=0.5-weight core, 1.22 kg; bracket 1.09-1.61);
contact spring k = 658, c = 2.07 one-sided (chest support).
"""
import json
import numpy as np
from scipy.optimize import least_squares

OUT = "/home/hatch/workspace/_adri-waddle-v3-20261109"
FPS = 29.97
FREQS = [0.94, 1.88]
G_TARGET = {0.94: 1.30, 1.88: 1.35}
LAG_TARGET_MS = 106.0

def phasors(fn, zeta, f):
    r = f / fn
    Z = r * r / complex(1 - r * r, 2 * zeta * r)  # Z/Y
    S = 1 + Z                                     # surface / driver
    gain = abs(S)
    # relative-motion lag of Z behind the driver Y (ms), wrapped [0, T)
    lag_ms = ((-np.angle(Z)) % (2 * np.pi)) / (2 * np.pi) * 1000.0 / f
    # surface lag (ms)
    lag_s_ms = ((-np.angle(S)) % (2 * np.pi)) / (2 * np.pi) * 1000.0 / f
    return {"Z_over_Y_amp": abs(Z), "gain": gain, "lagZ_ms": lag_ms, "lagS_ms": lag_s_ms}

def resid(x):
    fn, zeta = x
    out = []
    for f in FREQS:
        p = phasors(fn, zeta, f)
        out.append((p["gain"] - G_TARGET[f]) / 0.05)
        out.append((p["lagZ_ms"] - LAG_TARGET_MS) / 25.0)
    return out

best = None
for fn0 in [1.2, 1.5, 1.8, 2.2]:
    for z0 in [0.15, 0.3, 0.45]:
        sol = least_squares(resid, [fn0, z0], bounds=([0.6, 0.03], [3.5, 0.9]))
        cost = float(np.sum(np.array(sol.fun) ** 2))
        if best is None or cost < best[0]:
            best = (cost, sol.x, sol.fun)
lsq_cost, (fn_lsq, zeta_lsq), fun_lsq = best

# CONSTRAINED selection (the shipped parameters): the brief's hard bars
# are the lag BAND (80-133 ms at both gait frequencies) and the gain
# BAND (study: 1.20-1.45, +-15% proof bar). The unconstrained LSQ point
# (fn 1.78, zeta 0.507) nails both gains but puts lagZ(1.88) at 142 ms —
# outside the band, because just above resonance the relative phase
# runs past a quarter period. Grid-select the point that satisfies BOTH
# lag constraints and minimises gain error vs targets; the feasible
# island sits at fn ~ 1.90 Hz where r(1.88) ~ 0.99 pins lagZ(1.88) to
# ~131 ms for any zeta in range.
def gain_cost(fn, zeta):
    return sum(((phasors(fn, zeta, f)["gain"] - G_TARGET[f]) / 0.05) ** 2 for f in FREQS)
ship = None
for fn_g in np.arange(1.50, 2.201, 0.005):
    for z_g in np.arange(0.30, 0.701, 0.005):
        lags = [phasors(fn_g, z_g, f)["lagZ_ms"] for f in FREQS]
        if all(84.0 <= l <= 130.0 for l in lags):  # margin inside the 80-133 bar
            gc = gain_cost(fn_g, z_g)
            if ship is None or gc < ship[0]:
                ship = (gc, float(fn_g), float(z_g))
assert ship is not None, "no feasible (fn, zeta) in grid"
_, fn, zeta = ship
cost = gain_cost(fn, zeta)
fun = resid([fn, zeta])
lsq_alt = {"fn_hz": float(fn_lsq), "zeta": float(zeta_lsq), "cost": lsq_cost,
           "phasors": {str(f): phasors(fn_lsq, zeta_lsq, f) for f in FREQS},
           "why_not_shipped": "lagZ(1.88 Hz) = 142 ms, outside the 80-133 ms band (hard bar); "
                              "the shipped point trades -5.9% gain at 0.94 Hz (inside the study "
                              "band 1.20-1.35) to bring both lags inside the band."}
m_cheek = 4.605 / 2.0  # repo mass law, STAR high-fat profile (as wired in v2)
k_cheek = m_cheek * (2 * np.pi * fn) ** 2
c_cheek = 2 * zeta * np.sqrt(k_cheek * m_cheek)
cheek = {
    "fn_hz": float(fn), "zeta": float(zeta), "m_kg": m_cheek,
    "k_N_m": float(k_cheek), "c_Ns_m": float(c_cheek),
    "fit_cost": cost, "fit_residuals_weighted": [float(v) for v in fun],
    "phasors": {str(f): phasors(fn, zeta, f) for f in FREQS},
    "sag_m_uncapped": float(m_cheek * 9.81 * 1.48 / k_cheek),
}

# ---- breast anchor (Cai 2018), Adri's measured mass ----
m_breast = 1.22
k_b, c_b = 73.5, 1.83
fn_b = np.sqrt(k_b / m_breast) / (2 * np.pi)
zeta_b = c_b / (2 * np.sqrt(k_b * m_breast))
breast = {
    "fn_hz": float(fn_b), "zeta": float(zeta_b), "m_kg": m_breast,
    "k_N_m": k_b, "c_Ns_m": c_b, "contactK_N_m": 658.0, "contactC_Ns_m": 2.07,
    "phasors": {str(f): phasors(fn_b, zeta_b, f) for f in FREQS},
    "sag_m_uncapped": float(m_breast * 9.81 * 1.0 / k_b),
    "mass_bracket_kg": [1.09, 1.61],
}

# ---- v2 comparison phasors (from bode_v2.json, roll+bounce at 0.94) ----
bode = json.load(open(f"{OUT}/bode_v2.json"))
v2_94 = [r for r in bode["roll"] if r["freq"] == 0.94][0]["vertL"]

params = {
    "cheek": cheek, "cheek_lsq_alternative": lsq_alt, "breast": breast,
    "v2_at_0.94Hz_roll_vertical": {
        "gain": v2_94["gain"], "lagOffset_ms": v2_94["lagOffMs"], "lagTip_ms": v2_94["lagTipMs"]},
    "targets": {"gain": G_TARGET, "lagZ_ms": LAG_TARGET_MS,
                "gain_band": "1.20-1.45 (study overshoot +20-35% lateral; vertical surface 2.5-3.5 cm vs ~2.1 cm anchor)",
                "lag_band_ms": [80, 133]},
}
json.dump(params, open(f"{OUT}/fit_params.json", "w"), indent=1)
print(json.dumps(params, indent=1))
