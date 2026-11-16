# DELTA REPORT — Adri waddle v3 (point-mass tissue, fitted springs)

Proving case: squishyymama leg-day waddle reel (188 frames, 29.97 fps)
on Adri. V3 replaces the v2 soft-tissue system — a line-for-line port of
the Physics repo's VRM-style spring tips — with true point masses
(`src/tissue3.js`): a mass on a spring/damper integrated in world space,
whose per-axis transfer function under base excitation is
Z/Y = −r²/((1−r²) + 2iζr), r = f/f_n. Parameters are derived from data
per tissue class (`src/fit_tissue.py` → `params/fit_params.json`,
runtime set in `params/tissue3.json`).

## Why v3 exists — the v2 tissue diagnosis (frequency domain)

The v2 step is an exponential pull (rate k = 1.633/s, τ ≈ 612 ms) plus
per-substep velocity drag plus a rigid-link projection. Run on the
actual ported code (`bode_v2.js` in the v3 workdir), it has **no
resonance anywhere in 0.3–3 Hz**: vertical gain falls monotonically
0.72 → 0.21, and the secondary offset at the 0.94 Hz gait drive lags
the driver by **438 ms** (the v2 band test's 433 ms differential
measurement, reproduced to 5 ms). The v2 "jiggle" was a low-pass
failure-to-follow, not an oscillation.

## Cheek fit (constrained, to the study's spring-model spec)

Direct tissue-waveform extraction from the reel is below the
measurement floor — Lucas–Kanade pass: 0–2 surviving points per region
(`src/measure_flow.py`); dense Farneback pass: vertical relative-motion
fits of 0.02–0.25 cm against residuals of the same order
(`src/measure_flow2.py` → `of_dense.json`). The glute study said the
same on 2026-11-08: this reel's tissue is garment-covered and
landmark-occluded. The fit targets are therefore the study's published
spring-model spec, labelled as such:

- surface gain targets: 1.30 @ 0.94 Hz, 1.35 @ 1.88 Hz (study band
  1.20–1.45: +20–35% lateral overshoot; vertical surface ±2.5–3.5 cm
  against a ~2.1 cm per-side anchor);
- relative (tissue-minus-anchor) lag target 106 ms, hard band
  **80–133 ms** at both gait frequencies (15–25% of the 0.532 s step
  cycle).

Shipped point: **f_n = 1.92 Hz, ζ = 0.545**, mass 2.3025 kg per cheek
(repo mass law, STAR high-fat profile: 4.605 kg total glutes / 2) →
k = 335.1 N/m, c = 30.28 N·s/m. Achieved analytic phasors:

| f | surface gain | Z/Y amp | lagZ | lagS |
|---|---|---|---|---|
| 0.94 Hz | 1.220 | 0.258 | **103.6 ms** | 20.6 ms |
| 1.88 Hz | 1.369 | 0.898 | **129.7 ms** | 60.5 ms |

Both lags inside the 80–133 ms band; both gains inside the study band.
The integrator reproduces these phasors in simulation
(`src/tissue3.test.js`: sim-vs-analytic amplitude error < 10%, lag
error < 15 ms, both classes; sag-settle and 3000-frame stability pass).

**Rejected least-squares alternative (kept on the record):** the
unconstrained fit (f_n = 1.78 Hz, ζ = 0.507, cost 2.681 vs shipped
2.694) nails both gain targets but puts lagZ(1.88 Hz) at **142 ms —
outside the 80–133 ms hard band**, because just above resonance the
relative phase runs past a quarter period. The shipped point trades
−5.9% gain at 0.94 Hz (still inside the study band 1.20–1.35) to bring
both lags inside the band. Near the boundary the fit is a trade-off,
not a free win; the trade chosen is documented here, not hidden.

## Breasts (v3: anchored, not fitted)

Constants: **Cai 2018 — suspensory k = 73.5 N/m, c = 1.83 N·s/m**;
chest support k = 658 N/m, c = 2.07 N·s/m as a one-sided contact
spring. Mass 1.22 kg per breast (half-ellipsoid on the ≥0.5-weight core
of Adri's own GLB, × 945 kg/m³; bracket 1.09–1.61 kg;
`params/breast_measure.json`). Predicted phasors: 0.94 Hz gain 2.27,
lagZ 57 ms; **1.88 Hz gain 0.77, lagZ 247 ms** — the above-resonance
regime of the published soft suspension, reported, not tuned away.
(This anchoring is what v4 re-fits — see DELTA-REPORT-V4.md: the Cai
subject geometry is far smaller than Adri's measured 2.49–2.75 L per
breast, and the 247 ms tail is the owner's "too late and dragging"
complaint in numbers.)

## Drive / pose verdicts (frontal window f30–84 unless noted)

From `params/delta_series3.json` (render FK vs source, 55 samples):

- Pelvis bounce and sway track the source series in the frontal window
  (curves ship in the side-by-side telemetry panel).
- Pelvis roll: the solve series carries the world-landmark roll
  (p5–p95 3.9°); the image-plane ground truth is 10.0–10.7°. The v2
  render's FK roll measured 8.4° against that ground truth — inside
  the ±25% proof bar of its day. **Scoring scope: the frontal window
  only (f30–84). The turn segment (f85–187) is UNSCORED for roll** —
  projected tilt is meaningless in profile/back views (study §d).
- Yaw: −183° render vs −182° tracked — PASS (whole clip).

## Parent own-eyes stills verdict (2026-11-09, frames at 2.0 s + 4.7 s)

- Body whole, no limb collapse or detachment; feet grounded at both
  beats; cheek vertical-offset curve oscillates continuously
  (± ~1.3 cm); bounce tracks the source curve.

## Defects (open, honestly carried)

1. **Hand-to-face phasing at 4.7 s** — the raised hand intersects the
   head silhouette. Collision-system scope, same family as the
   performance redo's COLLISION-PENDING marks.
2. **Point beat**: the arm crosses the face instead of the source's
   clean extended point — wrist/hand residuals improved by the v3
   two-bone IK, but the beat is not a visual match.
3. **Roll scored on the frontal window only** (~f30–84); the turn
   segment is unscored (see above).
4. Adri renders bald (her GLB ships no hair) — unchanged from v1/v2.
5. Render camera is level at 40° vs the reel's low wide phone lens —
   unchanged framing caveat.

## Files

`src/tissue3.js` (point-mass engine), `src/tissue3.test.js`,
`params/tissue3.json` (runtime parameter set + provenance),
`src/fit_tissue.py` (the fit, incl. the rejected alternative),
`params/fit_params.json` (full phasor record), `src/pose3.js`,
`src/render3.js`, `src/solve.py`, `src/measure_flow.py`,
`src/measure_flow2.py`, `src/measure_breast.js`,
`params/breast_measure.json`, `params/delta_series3.json`,
`src/compose3.py` (v3 side-by-side + solo encodes).
