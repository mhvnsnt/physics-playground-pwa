# DELTA REPORT — Adri waddle v4 (drive repair + measured-mass breast re-fit)

Proving case: squishyymama leg-day waddle reel (188 frames, 29.97 fps)
on Adri. V4 answers the owner's verdict on v3 (2026-11-09
~14:46–14:51 CST), three complaints:

1. *"the tits have a lot of extra drag and jiggle… too late and
   dragging too much"* → breast re-fit at her MEASURED mass (§2).
2. *ass under-driven — not enough fat/jiggle/oscillation* → the loss
   was in the DRIVE reaching the tissue, not the springs (§1, §3).
3. *the pelvis drive itself (hip/waist thrusting + giration) is not
   happening in the model* → drive audit + repair (§1).

Engine unchanged: `src/tissue3.js` point masses, world-space
integration. V4 changes parameters + the solved drive (`src/solve4.py`,
`src/pose4.js`). Fits: `src/fit_tissue4.py` → `params/fit_params4.json`,
runtime set `params/tissue4.json`. Per-character recipe:
`PER-CHARACTER-FIT.md`.

## 1. Pelvis-drive audit — where the thrust actually went

Two audits, two answers, one cause chain.

**Audit A (landmark space, `measure_pelvis4.py` → `pelvis4.json`, v3
workdir):** the v3 solved drive (anim2) matches the reel's solved
series within ~0–11% on every channel in the frontal window (roll
8.30 vs 8.29°, yaw, yaw-rate 89% retained, bounce 3.9/3.9 cm,
hip-centre sway identical, detrended yaw identical). The landmark
solve itself was NOT the loss.

**Audit B (anchor space, `src/drive_audit.py`, `src/drive_diag.py`):**
what the tissue anchors actually RECEIVED in the v3 render: cheek
offsets of only **0.10–0.26 cm** against a fit that predicts ~1.4 cm
surface amplitude at 0.94 Hz. The springs were fine; the drive level
reaching the anchors was starved — carrier attenuation between the
solved pelvis and the skinned anchor (spine 0.327 / thigh 0.673 split
through leg IK) plus the solve's smoothing of the image-plane roll /
giration content. The hip-span giration witness (model-free):
DFT@1.88 Hz = 7.94 px ≫ DFT@0.94 = 3.29 px — the giration energy the
owner saw in the reel lives at the step harmonic, and the v3 drive
did not deliver it to the anchors.

**Repair (solve4):** image-plane roll restored into the drive,
giration oscillation injected at the step harmonic (frontal gate),
and a time-domain DRIVE_GAIN fit over the anchor series
(`src/drive_fit.py`, 12-point grid over GIR × GAIN × G_roll; shipped
**GIR 1.0, GAIN 1.4, G_roll 0.85**, grid error 17.67 — the minimum of
the grid; the grid is preserved in `drive_fit.json` in the v4
workdir). The pelvis pitch DOF remains an estimate (0.5 × torso
sagittal lean); audit A showed the lean itself is only ~3.7° p2p in
the frontal window, so the halving costs ≤ ~1.7° in this clip —
named, bounded, not the main loss.

## 2. Breast re-fit — the drag tail, killed at the mass input

Root cause first: v3's breast mass was **1.22 kg** — a half-ellipsoid
over the ≥0.5-weight core. Measured full-ellipsoid volumes
(`src/measure_breast.js`, `params/breast_measure.json`): L 2.749 L /
R 2.485 L at 945 kg/m³ → **L 2.60 kg / R 2.35 kg** (mean 2.47 kg).
A 2× mass error at fixed stiffness halves f_n — that IS the drag.

Cai 2018 (k 73.5, c 1.83) at her real mass gives f_n 0.87 Hz,
ζ 0.068: phasors @0.94 Hz gain 4.44 / lagZ **413 ms**, @1.88 Hz gain
0.28 / lagZ 259 ms, sag 0.33 m — the owner's sentence, in numbers.
The literature anchor cannot be shipped at her mass.

V4 grid-fits (f_n, ζ) at m = 2.47 kg to the same band as her other
tissue (surface gain 1.20–1.45, lagZ 80–133 ms at both gait
frequencies): **f_n 1.92 Hz, ζ 0.55 → k 359.8 N/m, c 32.8 N·s/m**;
phasors @0.94 gain 1.219 / lagZ 104 ms, @1.88 gain 1.364 / lagZ
130 ms. **The 247 ms tail is gone** (worst shipped lag 130 ms).
Cai retained as the literature anchor and as the one-sided contact
spring (658 N/m / 2.07). Rendered result: breast offset amplitude
@0.94 Hz **L 1.96 cm (v3: 0.47), R 1.79 cm (v3: 0.52)** — motion is
now at the step frequency, in phase band, instead of a late swell.
Dense-flow breast fits cannot adjudicate between parameter sets
(amps 0.05–0.28 cm vs residuals 0.01–0.11, garment-covered) — stated
in `params/tissue4.json`, not hidden. Shipped set uses the mean mass
for both sides; per-side k (207/187 N/m) is the recorded next
refinement (the v4 engine takes one parameter set per pair).

## 3. Cheek — an infeasibility, proven, and routed around honestly

The v4 widened target (surface Z/Y ≥ 0.45 at 0.94 Hz jointly with
gain 1.20–1.45 and lagZ 80–133 ms at BOTH gait frequencies) is
**mathematically infeasible for a single-DOF spring**
(`src/fit_tissue4.py` grid: `feasible_with_Z_floor_0.45: false`).
V3's fit had picked the low-gain corner of the feasible island. The
cheek springs therefore ship UNCHANGED (f_n 1.92, ζ 0.545; phasors
@0.94 gain 1.220 / lagZ 104 ms, @1.88 gain 1.369 / lagZ 130 ms — in
band), and the missing amplitude is supplied where audit B found it
lost: the drive. Rendered (delta4):

| metric | v3 | v4 | target / reference |
|---|---|---|---|
| cheek offset p2p L (frontal) | 1.46 cm | 1.79 cm | ↑ |
| cheek offset p2p R (frontal) | 1.70 cm | 1.92 cm | ↑ |
| cheek L/R differential p2p | 0.79 cm | **2.72 cm** | v2 band 3.55 cm |
| amp error @0.94 L / R | — | 13% / 32% | ≤15%: L PASS, R MISS |
| amp error @1.88 L / R | — | 14% / 24% | ≤15%: L PASS, R MISS |
| lag @0.94 L | 104 ms (fit) | 130 ms | band 80–133: PASS |
| lag @1.88 L | 130 ms (fit) | 264 ms* | *amp 0.20 cm — below the reel's measurement floor; flagged, not hidden |
| lag R | — | 279 ms @0.94 / 132 ms @1.88 | mixed — R-side phase is the open cheek defect |

## 4. Whole-clip deltas (delta4, vs the glute study)

| metric | study/reel | v3 | v4 | verdict |
|---|---|---|---|---|
| bounce p2p (root, whole clip) | 6.1 cm | 6.0 | 6.0 cm | PASS |
| pelvis roll frontal p2p | 10.7° (image GT) | 8.3° (series) | **19.6°** | **OVERSHOOT — known defect**: the image-plane roll restoration + GAIN 1.4 over-delivers roll in the render's frontal measure; next pass rebalances G_roll against the image GT, not the series |
| yaw sweep (whole clip) | −182° | −183° | −150° | under-rotation in the turn segment — named, not tuned away silently |
| FK wrist L RMS vs v3 pose | — | ~0 cm | 9.0 cm | regression under the new drive — arm solve (performance/collision lane scope) |
| FK knee L/R RMS | — | 4.5 / 8.6 cm | 11.8 / 14.7 cm | regression — leg-IK under giration injection; named for the same lane |

## 5. What v4 does NOT claim

- R-cheek phase and the sub-floor 1.88 Hz L lag are open defects,
  reported above, not averaged away.
- Roll overshoot (19.6° vs 10.7° GT) means fix 3 over-corrected in
  the roll channel while fixing the anchor starvation; the drive
  gains are per-channel separable in `solve4.py` for the next pass.
- Adri still renders bald (her GLB ships no hair) and the render
  camera remains level/40° vs the reel's low wide phone lens —
  carried from v3, unchanged.
- Hand-to-face phasing in the point beat remains collision-system
  scope (owner's universal contact order), not this module.

Proof: `adri-waddle-sidebyside-v4-20261109.mp4` (reel | render |
6-row telemetry: sway, roll, bounce, giration, cheek offset +
differential, breast offset) and `adri-waddle-v4-solo-20261109.mp4`,
188 frames @ 29.97 fps, ffprobe-verified.
