# ICT-FaceKit fit — Daldri likeness Pilot 1 (2026-11-08)

**Verdict: PASS.** The ICT-FaceKit Light 3DMM fits the v2 identity landmarks
inside the §6 gate. The chin blocker is gone. Phase 3 build is next.

## What was used (industry-standard, not hand-built)

- **Model:** ICT-FaceKit Light — https://github.com/USC-ICT/ICT-FaceKit —
  commit `da5f95a607f5e6b37755b38d3385d7f2853732e5` (2020-12-01).
  **Licence: MIT** (Copyright 2020 USC Institute for Creative Technologies,
  verified from the LICENSE file in the clone). Light model only — the Full
  model is a separate USC licence and was NOT used.
- **Model facts:** 26,719 verts, 100 PCA identity modes (1-sigma units,
  sample coefficients ~N(0,1)), 53 ARKit expressions, full head incl.
  chin/jaw/neck. Units cm, X left-right, Y up, Z forward (nose +Z).
  **Chin present:** lip lowest y −3.873 cm, chin y −10.701 cm
  (lip→chin 6.83 cm); neck stub to y −19.31 cm.
- **Landmarks:** the v2 identity set
  (`landmarks_v2/identity_landmarks_v2.json`, 468 points, no-glasses photos,
  0 occluded). Landmark→ICT-vertex map built by rendering the ICT neutral
  head (numpy z-buffer shaded render, no Blender) and running MediaPipe Face
  Landmarker on it — median 0.84 px, p95 2.32 px, max 3.33 px, 0 points >8 px
  (v1 house map was median 1.22, p95 20, max 47). Chin landmarks on the map:
  152 → 2.15 px, 148 → 1.23 px, 176 → 2.51 px, 377 → 2.38 px, 400 → 1.73 px
  (house map: 35–43 px — they mapped to the cut edge).
- **Fitter:** 2D similarity (Umeyama) + ridge least-squares on the 100
  identity weights, clamped ±3σ, depth channel half weight — the same method
  as the house fit.py, re-derived for the ICT axes. `ict-fit/fit_ict.py`.

## Controls (the fitter is validated, not trusted blind)

- **Synthetic control** (known ICT identity from the repo's sample
  coefficients, projected orthographically, refit): mean 0.197%, median
  0.162%, max 0.831% — the fitter reproduces a known head almost exactly.
- **Perspective floor** (same known identity, perspective camera):
  D=50 cm (phone selfie): mean 0.929%, max 5.387%, jaw 1.98%.
  D=200 cm (far): mean 0.447%, max 1.926%, jaw 0.68%.
  Perspective alone injects ~0.93% mean and ~5.39% max at selfie distance,
  mostly in the jaw — the real fit's max (5.90%) is barely above that floor.

## Gate numbers (§6: mean ≤3%, no landmark >6%)

Final fit at **lambda 1.0** (mean-optimal — see sweep):

| | mean | median | max |
|---|---|---|---|
| **ICT fit (lam 1.0)** | **2.103%** | **2.008%** | **5.899%** |

Per-region (lam 1.0): brows 3.55% / 5.90%, eyes ~2.5% / 3.46%,
face_other 2.49% / 6.10% (at lam 0.05; lam-1.0 region maxes in report),
jaw_outline **2.76%** / 3.79%, lips 2.33% / 6.58% (lam 0.05),
nose 1.31% / 4.28%. Full per-region table in `fit_ict_real_lam1.0/fit_report.json`.

**The chin is fixed:** jaw_outline mean 2.76% (attempt 2: 7.87%),
max 3.79% (attempt 2: 18.23%). No chin landmark is in the worst 10.
The worst points are now lower-lip/brow points at ~5.7–5.9%, i.e. at the
perspective floor, not a missing-geometry failure.

## Lambda sweep (why lam 1.0, and why the pass is robust)

| lambda | mean | max | clamped |
|---|---|---|---|
| 0.01 | 3.167% | 7.680% | 46 |
| 0.02 | 2.959% | 7.147% | 37 |
| 0.05 | 2.529% | 6.576% | 20 |
| 0.10 | 2.277% | 5.986% | 14 |
| 0.15 | 2.198% | 5.781% | 7 |
| 0.20 | 2.171% | 5.746% | 6 |
| 0.30 | 2.144% | 5.774% | 4 |
| 0.50 | 2.116% | 5.807% | 4 |
| **1.00** | **2.103%** | **5.899%** | **1** |
| 2.00 | 2.199% | 5.921% | 0 |

The mean has a clear minimum at lam 1.0 (rises again at 2.0). The gate
passes at every lambda from 0.10 to 2.00 (max 5.75–5.92%) — the pass does
not depend on picking one lambda. Weak regularisation overfits (46
coefficients pinned at ±3σ, head distorted); stronger regularisation damps
the ill-conditioned 2D solve and the reprojection improves.

## How far the fitted head moved (it is a real likeness, not the mean)

- Coefficients RMS 0.68σ, mean |c| 0.42, max 3.00 (1 clamped).
- Fitted head vs ICT mean: face mean displacement 0.626 cm, p99 1.83 cm,
  max 2.06 cm (a random N(0,1) ICT identity moves the face 0.278 cm mean).
- Chin/jaw region moved 0.854 cm, nose 0.376 cm, brows 0.315 cm.

## Files

- `ict-fit/` — `ict_basis.npz` (mean + 100 modes + faces),
  `ict_landmark_map.json`, `ict_template_front.png` + `ict_template_cam.json`,
  `fit_ict.py`, `fit_ict_real_lam1.0/fit_report.json` + `fitted_head.npz/.obj`,
  `fit_ict_synth/`, `fit_ict_persp_D50/` + `fit_ict_persp_D200/`,
  `persp_test_ict.py`, `render_ict.py`, `map_ict_landmarks.py`,
  `build_ict_basis.py`, `ict_basis_info.json`.
- `ict-facekit/` — the clone (MIT, commit da5f95a…).
- `basis_v2/` — STOPPED mid-prep on Jay's order (2026-11-08 ~11:36);
  files left as-is, nothing deleted, nothing run in Blender.

## Next: Phase 3 (needs the Blender lock)

Transfer the fitted ICT delta onto Daldri as a "Photo Face" shape key
(landmark-anchored correspondence, copy of her working file only), add
piercings as toggleable props, build the purple locs (beveled-curve ropes),
render + verify (§6 gates + animation gate: her smile/blink/jaw keys must
still work). Glasses (stage 7) LAST, only after the no-glasses likeness
is shown. Blender queue at time of writing: tail render → side view →
Adri face-keys video → Phase 3.
