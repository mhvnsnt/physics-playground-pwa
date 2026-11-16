# PER-CHARACTER-FIT — the soft-tissue fitter recipe (v4)

The tissue system is **one engine for every character** (`src/tissue3.js`:
a point mass on a spring/damper per fat anchor, integrated in world
space, XPBD pair cohesion 0.8). Characters differ **only in measured
inputs and fitted parameters** — never in code. This document is the
recipe: what to measure, what to fit, what the bars are, and Adri's
worked numbers as the reference example. A fitter run that skips a
measurement states the gap and labels the parameter a design seed —
it never invents a number silently.

## Inputs (per character, all measured or labelled)

| Input | Source | Adri's values |
|---|---|---|
| Per-anchor geometry (centroid, volume, skin-weight carrier shares) | the character's own GLB, `src/measure_breast.js` pattern (≥0.5-weight core + full-ellipsoid volume) | breast: centroid spine.003-local [±0.110, 0.065, 0.173]; volume L 2.749 L / R 2.485 L; carriers breast bone 0.66 / pectoral 0.24 / spine.003 0.09. Cheek centroid [±0.129, 0.864, −0.107], shares spine 0.327 / thigh 0.673 |
| Tissue mass per anchor | volume × tissue density (breast 945 kg/m³, published) | breast **L 2.60 / R 2.35 kg** (mean 2.47 shipped — see note); cheek 2.3025 kg (repo mass law, STAR high-fat profile 4.605 kg total / 2) |
| Measurement sheet | repo data: stature, segment lengths, bust/waist/hip — used for drive scaling + per-character drive calibration | stature/sheet on file in the proving-case data |
| Biology profile | repo profile: fat distribution class per area (drives the mass-law split + gravityScale), tissue tone class | high-fat glute class → cheek gravityScale 1.48 (STAR, as wired since v2) |
| Performance video(s) | the tracked source: pose landmarks + (where the garment allows) dense-flow ROIs | the waddle reel: landmarks.json (188 fr); flow fits recorded as bounds, not fits (garment-covered) |

**Mass note (v4 correction):** v3 shipped breast mass 1.22 kg — a
half-ellipsoid over the ≥0.5-weight *core*. The fitter's mass input is
the **full ellipsoid volume** (2.49–2.75 L → 2.35–2.60 kg). The core
figure survives only as the lower bracket of the measurement record.
A 2× mass error at fixed literature stiffness halves f_n and is
exactly how v3's breast ended up late and dragging.

## The fit procedure

1. **Choose the drive frequencies** from the performance's own
   spectrum (here: sway/roll fundamental 0.94 Hz + step harmonic
   1.88 Hz, from the study's Welch analysis).
2. **Set the target band once, for every character** (the study band):
   surface gain 1.20–1.45 at both drive frequencies; relative-motion
   lag (lagZ) inside **80–133 ms** at both (15–25% of the step cycle).
   The band is a property of human soft tissue at gait cadence, not of
   the character; the character's mass/geometry move the *parameters*,
   not the band.
3. **Grid-fit (f_n, ζ)** at the character's measured mass against the
   band (`src/fit_tissue.py` pattern; v4: `src/fit_tissue4.py`).
   k = m(2πf_n)², c = 2ζ√(km) follow. If a literature anchor exists for
   the tissue class (breasts: Cai 2018 k 73.5 / c 1.83 + contact
   658 / 2.07), evaluate it **at the character's mass** and print its
   phasors next to the fit — if the anchor lands in band, prefer it;
   if not, the fit ships and the anchor stays in the report as the
   literature reference with deltas (v4 breast: Cai at Adri's mass →
   gain 4.44 @0.94 Hz, lagZ 413 ms — out of band on both counts).
4. **Check the widened target honestly**: relative-motion amplitude
   Z/Y ≥ 0.45 at the fundamental is *jointly infeasible* with the gain
   + lag band for a single-DOF point (proven by grid exhaustion,
   `fit_tissue4.py`). Do not chase it by breaking the band: the
   visible-motion deficit, when it appears, is a **drive** problem —
   go to step 5.
5. **Fit the DRIVE, in the time domain, with the real integrator.**
   Measure the drive at the anchors the pose stage actually produces
   (anchor trajectories from the solved frames + rest geometry).
   Audit the solve's pelvis channels against the strongest available
   source plane (for video: the image landmarks — MediaPipe world
   landmarks under-read roll ~2.8× and giration ~7× on this reel,
   `src/drive_audit.py`). Repair at the solve layer (image-plane roll,
   giration injection, un-halved thrust proxy), then grid-fit
   (GIR, DRIVE_GAIN, roll trim) by stepping the production FatPair on
   candidate anchor trajectories and scoring **in the pelvis frame**:
   offset-phasor error vs Z/Y × measured anchor displacement ≤ 15%,
   cheek L/R differential p2p vs the character-geometry band, lag in
   band. World-frame surface metrics over a turning clip are a
   category error (repositioning ramp) — the v2 report names it; the
   first v4 fit pass re-made it and its grid is preserved in
   `drive_fit.json` history as the cautionary record.
6. **Verify on the render**: re-derive every scored quantity from the
   render's own solve log (`src/delta4.py` pattern), eyeball stills
   (flex / point / two turn frames), and write the delta report with
   misses named. A fit that only exists in the fitter is not a result.

## What another model needs (checklist)

- [ ] Her GLB → anchor geometry + carrier shares (measure pass)
- [ ] Per-anchor masses from her volumes × densities (full ellipsoid)
- [ ] Her measurement sheet + biology profile (fat class per area)
- [ ] A tracked performance (landmarks; flow ROIs where visible)
- [ ] The band fit (step 3) + drive audit/fit on HER solve (step 5)
- [ ] Her own delta report — parameters are never copied across
      characters; only the band, the engine and the procedure are shared

## Adri's shipped v4 set (worked example)

| anchor | m (kg) | f_n (Hz) | ζ | k (N/m) | c (N·s/m) | phasors @0.94 / @1.88 |
|---|---|---|---|---|---|---|
| cheek (per side) | 2.3025 | 1.92 | 0.545 | 335.1 | 30.28 | gain 1.220 lagZ 104 ms / gain 1.369 lagZ 130 ms |
| breast (per side) | 2.47 (mean of 2.60/2.35) | 1.92 | 0.55 | 359.8 | 32.8 | gain 1.219 lagZ 104 ms / gain 1.364 lagZ 130 ms |

Drive: GIR 1.0, DRIVE_GAIN 1.4, roll trim 0.85 (fit record:
`params/drive_fit.json`). Contact spring (breast): Cai 658 / 2.07,
one-sided, gap 0.01 m — unchanged.
