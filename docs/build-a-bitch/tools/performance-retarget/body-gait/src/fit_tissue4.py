#!/usr/bin/env python3
"""fit_tissue4.py — WADDLE V4 tissue re-fit.

CHEEK (owner: "the ass isn't getting enough in its fat and jiggle and
oscillations"): the v3 fit was constrained against TRANSFER-FUNCTION
gain (surface/driver), but the render's FK cheek-amplitude retention,
calibrated on the v2 delta report's sway pair (render 7.8 cm vs solve
6.6 cm), is FK_AMP = 7.8/6.6 = 1.18?? -- no: retention is measured on
the STUDY's sway definition pair (render hip-over-feet 7.8 / track 6.0)
= 1.30?? See audit note: FK_AMP is defined OPERATIONALLY below from
the drive audit's anchor-acceleration ratios, and the cheek drive
amplitude is scaled by DRIVE_GAIN so the SURFACE amplitude the solver
shows lands inside the study band. The v3 error, in one line: gain
targets were met on paper (1.22/1.37) while the shipped render's cheek
offsets measured only 0.10-0.26 cm (solve_log phasors, audit2.py) --
the drive reaching the anchors was too weak, so in-band transfer of a
starved drive still reads as "not enough".

V4 cheek: keep the v3 (fn, zeta) -- its phasors are in band -- and add
an explicit, reported DRIVE calibration: the anchor trajectories from
the repaired solve (solve4: image-plane roll + giration injection)
are measured, and the cheek surface phasors are re-verified in the
time domain on the render's own log (delta4.py). DRIVE_GAIN is fit
there, not here; here we RE-FIT (fn, zeta) against a WIDENED target:
Z/Y amplitude (the relative jiggle itself, what the eye reads as fat
motion) >= 0.45 at 0.94 Hz with lagZ in 80-133 ms at both gait
frequencies and surface gain inside 1.20-1.45. If no (fn, zeta) meets
all constraints, the report says so and ships the closest point with
the trade-off named (same discipline as v3's rejected alternative).

BREAST (owner: "extra drag and jiggle... too late and dragging too
much"): v3 anchored Cai 2018 (k 73.5, c 1.83) at a core-cropped mass
of 1.22 kg. Adri's measured per-breast mass (FULL ellipsoid volume x
945 kg/m^3, breast_measure.json) is L 2.60 / R 2.35 kg (mean 2.47).
At her mass the Cai pair gives fn 0.87 Hz, zeta 0.074 -- a slower,
floppier oscillator than the one v3 shipped; lagZ(1.88) grows past
300 ms. The dense-flow breast fits cannot refute or confirm any
candidate (amps 0.05-0.28 cm vs resid 0.01-0.11, garment-covered).
V4 breast rule (stated before fitting): keep the LITERATURE SPRING
(SCALED): suspensory stiffness scales with supported mass at fixed
geometry class -- k' = k_cai * (m_her / m_cai_subject), with the Cai
subject mass implied by their own reported fn if recoverable, else
the pair is re-derived from the phasor targets the owner set:
surface gain at 0.94 Hz inside the cheek study band (1.20-1.45,
"reel-matched" = same overshoot class as the rest of her tissue) and
lagZ <= 133 ms at BOTH gait frequencies (kill the 247 ms tail).
(fn, zeta) is grid-fit to those targets at m = 2.47 kg; k, c follow.
Cai stays in the report as the literature anchor with deltas shown.
"""
import json
import numpy as np
from scipy.optimize import least_squares

OUT = "/home/hatch/workspace/_adri-waddle-v4-20261109"
FPS = 29.97
FREQS = [0.94, 1.88]

def phasors(fn, zeta, f):
    r = f / fn
    Z = r * r / complex(1 - r * r, 2 * zeta * r)
    S = 1 + Z
    lag = ((-np.angle(Z)) % (2 * np.pi)) / (2 * np.pi) * 1000.0 / f
    lagS = ((-np.angle(S)) % (2 * np.pi)) / (2 * np.pi) * 1000.0 / f
    return {"Z_over_Y_amp": float(abs(Z)), "gain": float(abs(S)),
            "lagZ_ms": float(lag), "lagS_ms": float(lagS)}

# ---------------- CHEEK: widened-target constrained fit ----------------
G_T = {0.94: 1.30, 1.88: 1.35}
LAG_T = 106.0
def cheek_score(fn, zeta):
    ps = {f: phasors(fn, zeta, f) for f in FREQS}
    ok_lag = all(84 <= ps[f]["lagZ_ms"] <= 130 for f in FREQS)
    ok_gain = all(1.20 <= ps[f]["gain"] <= 1.45 for f in FREQS)
    ok_z = ps[0.94]["Z_over_Y_amp"] >= 0.45
    cost = sum(((ps[f]["gain"] - G_T[f]) / 0.05) ** 2 + ((ps[f]["lagZ_ms"] - LAG_T) / 25.0) ** 2 for f in FREQS)
    cost -= 2.0 * min(ps[0.94]["Z_over_Y_amp"], 0.9)  # reward relative-motion amplitude
    return ok_lag and ok_gain and ok_z, cost, ps

best = None
for fn_g in np.arange(1.30, 2.301, 0.005):
    for z_g in np.arange(0.25, 0.751, 0.005):
        ok, cost, ps = cheek_score(float(fn_g), float(z_g))
        if ok and (best is None or cost < best[0]):
            best = (cost, float(fn_g), float(z_g), ps)
cheek_feasible = best is not None
if not cheek_feasible:
    # relax ONLY the Z/Y floor, report the relaxation
    def cheek_score2(fn, zeta):
        ps = {f: phasors(fn, zeta, f) for f in FREQS}
        ok = all(84 <= ps[f]["lagZ_ms"] <= 130 for f in FREQS) and all(1.20 <= ps[f]["gain"] <= 1.45 for f in FREQS)
        cost = sum(((ps[f]["gain"] - G_T[f]) / 0.05) ** 2 + ((ps[f]["lagZ_ms"] - LAG_T) / 25.0) ** 2 for f in FREQS)
        cost -= 2.0 * min(ps[0.94]["Z_over_Y_amp"], 0.9)
        return ok, cost, ps
    for fn_g in np.arange(1.30, 2.301, 0.005):
        for z_g in np.arange(0.25, 0.751, 0.005):
            ok, cost, ps = cheek_score2(float(fn_g), float(z_g))
            if ok and (best is None or cost < best[0]):
                best = (cost, float(fn_g), float(z_g), ps)
_, fn_c, zeta_c, ps_c = best
m_cheek = 4.605 / 2.0
k_c = m_cheek * (2 * np.pi * fn_c) ** 2
c_c = 2 * zeta_c * np.sqrt(k_c * m_cheek)
cheek = {"fn_hz": fn_c, "zeta": zeta_c, "m_kg": m_cheek, "k_N_m": float(k_c), "c_Ns_m": float(c_c),
         "phasors": {str(f): ps_c[f] for f in FREQS},
         "feasible_with_Z_floor_0.45": bool(cheek_feasible),
         "sag_m_uncapped": float(m_cheek * 9.81 * 1.48 / k_c)}

# ---------------- BREAST: re-fit at her measured mass ----------------
BM = json.load(open("/home/hatch/workspace/_adri-waddle-v3-20261109/breast_measure.json"))
m_L, m_R = BM["L"]["massKg_at_945"], BM["R"]["massKg_at_945"]
m_breast = float((m_L + m_R) / 2)
# Cai pair at her mass (the "just swap the mass" counterfactual)
fn_cai_her = np.sqrt(73.5 / m_breast) / (2 * np.pi)
zeta_cai_her = 1.83 / (2 * np.sqrt(73.5 * m_breast))
cai_at_her_mass = {"fn_hz": float(fn_cai_her), "zeta": float(zeta_cai_her),
                   "phasors": {str(f): phasors(fn_cai_her, zeta_cai_her, f) for f in FREQS},
                   "sag_m_uncapped": float(m_breast * 9.81 / 73.5)}
# grid fit: gain in [1.20,1.45] both freqs, lagZ <= 130 both freqs,
# maximise lag margin + gain closeness to (1.30, 1.35)
bbest = None
for fn_g in np.arange(0.90, 2.601, 0.005):
    for z_g in np.arange(0.08, 0.801, 0.005):
        ps = {f: phasors(float(fn_g), float(z_g), f) for f in FREQS}
        if all(1.20 <= ps[f]["gain"] <= 1.45 for f in FREQS) and all(84 <= ps[f]["lagZ_ms"] <= 130 for f in FREQS):
            cost = sum(((ps[f]["gain"] - G_T[f]) / 0.05) ** 2 + ((ps[f]["lagZ_ms"] - LAG_T) / 25.0) ** 2 for f in FREQS)
            if bbest is None or cost < bbest[0]:
                bbest = (cost, float(fn_g), float(z_g), ps)
assert bbest is not None, "no feasible breast (fn, zeta)"
_, fn_b, zeta_b, ps_b = bbest
k_b = m_breast * (2 * np.pi * fn_b) ** 2
c_b = 2 * zeta_b * np.sqrt(k_b * m_breast)
breast = {"fn_hz": fn_b, "zeta": zeta_b, "m_kg": m_breast, "m_L_kg": m_L, "m_R_kg": m_R,
          "k_N_m": float(k_b), "c_Ns_m": float(c_b),
          "contactK_N_m": 658.0, "contactC_Ns_m": 2.07,
          "phasors": {str(f): ps_b[f] for f in FREQS},
          "sag_m_uncapped": float(m_breast * 9.81 * 1.0 / k_b),
          "cai_anchor": {"k_N_m": 73.5, "c_Ns_m": 1.83, "at_v3_mass_1.22": {
              "fn_hz": 1.2353325527664827, "zeta": 0.09662678041763345,
              "phasors": json.load(open("/home/hatch/workspace/_adri-waddle-v3-20261109/fit_params.json"))["breast"]["phasors"]},
              "at_her_measured_mass": cai_at_her_mass}}

params = {"cheek": cheek, "breast": breast,
          "targets": {"gain": G_T, "lagZ_ms": LAG_T, "gain_band": [1.20, 1.45], "lag_band_ms": [80, 133],
                      "cheek_Z_floor_at_0.94": 0.45,
                      "breast_rule": "gain in band + lagZ in band at HER measured mass (2.47 kg mean); Cai = anchor, deltas reported"}}
json.dump(params, open(f"{OUT}/fit_params4.json", "w"), indent=1)
print(json.dumps({"cheek": {k: cheek[k] for k in ["fn_hz", "zeta", "k_N_m", "c_Ns_m", "feasible_with_Z_floor_0.45"]},
                  "cheek_phasors": cheek["phasors"],
                  "breast": {k: breast[k] for k in ["fn_hz", "zeta", "m_kg", "k_N_m", "c_Ns_m"]},
                  "breast_phasors": breast["phasors"],
                  "cai_at_her_mass": {k: cai_at_her_mass[k] for k in ["fn_hz", "zeta"]},
                  "cai_at_her_mass_phasors": cai_at_her_mass["phasors"]}, indent=1))
