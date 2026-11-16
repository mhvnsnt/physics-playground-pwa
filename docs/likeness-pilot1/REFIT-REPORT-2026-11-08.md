# Daldri Likeness Pilot 1 — Re-fit on Jay's New No-Glasses Photos (Attempt 2)

**Date:** 2026-11-08 · **Status: FIT STILL FAILS §6 — do not proceed to Phase 3. No shape
key built, no .blend touched, no likeness rendered.**
**Gate (plan §6): mean landmark error ≤3% of face width, no single landmark >6%.**

## 0. Verdict in one table

| | Attempt 1 (glasses) | Attempt 2 (no glasses) | Gate |
|---|---|---|---|
| mean | 6.40% | **3.52%** | ≤3% |
| median | 5.49% | 3.05% | — |
| max | 20.37% | **18.23%** | ≤6% |
| brows | 11.83% | **2.43%** | |
| eyes | 5.22% | 3.32% | |
| nose | 8.27% | **2.39%** | |
| lips | 5.24% | 2.53% | |
| face_other | 5.60% | 3.29% | |
| jaw_outline | 12.34% | **7.87%** | |
| occluded down-weighted | 52 | **0** | |

The no-glasses photos fixed what glasses broke: brows 11.83% → 2.43%, nose
8.27% → 2.39%, lips 5.24% → 2.53%, mean nearly halved. What remains is
**jaw/chin only** — all 5 worst landmarks are chin/jaw points:
152 (chin centre) 18.23%, 148 17.04%, 176 16.95%, 377 16.75%, 400 15.45%.

## 1. Photos — what was used, what was excluded, and why

All files in `~/workspace/user/files/`, verified as image bytes with `file`
before use (note: `1000182403_11_sxb1.png` is JPEG data despite the `.png`
name). Landmarks ran on 9 photos, all 1 face, 478 landmarks each
(`landmarks_v2/run_landmarks_v2.py`, venv python, MediaPipe Face Landmarker).

**Two catches found while checking the set:**
- `1000182411_4_p0g6.jpg` and `1000182399_10_k1pa.jpg` are **byte-identical**
  (same SHA256 `26b2526f…`, same 221,560 bytes) — Jay sent the same photo
  twice. Counted once, as photo_2411.
- `1000182403_11_sxb1.png` is a **second screenshot of the same Facebook post**
  as the excluded `1000182397_12_9aaa.jpg` ("Amii Möon, MAY 16 AT 11:22 PM",
  gallery UI "34 of 56", mirror selfie). Face cut off at the right edge,
  landmarks visibly degraded there. **Excluded entirely**, same as 2397.

**Identity average** (`landmarks_v2/average_identity_v2.py` →
`identity_landmarks_v2.json`, 468 landmarks, Procrustes-aligned on anchors
[33, 263, 133, 362, 1]):
- photo_2411 (weight 1.0): smile 0.0014/0.0016, jaw closed, straight-on, head
  straight. Mouth slightly parted (tongue tip visible, jaw closed).
- photo_2406 (weight 1.0): smile 0.0070/0.0056, jaw closed. Headwrap shot —
  face-only for the fit, not hair. Face small in frame (235 px wide), so
  landmark precision is lower.
- photo_2412 (weight 0.5): smile 0.0518/0.0837 — slight smile, down-weighted
  per the plan. Largest face in frame (657 px), straight-on.
- Excluded (weight 0.0): photo_2410 (smile 0.60/0.48), photo_2407 (0.60/0.50),
  photo_2409 (0.29/0.22), photo_2408 (0.43/0.35) — all smiling.
- Spread across the 7 usable photos: mean 4.77%, median 3.88%, max 13.52%;
  least stable are the outer-jaw points (379/365/378/400/377, ~13.4–13.5%) —
  the smile frames pulling the jaw outline, as in attempt 1.
- **Occluded/down-weighted: 0 of 468.** No glasses in any photo, so nothing
  is down-weighted for occlusion (fit.py reads
  `occluded_landmark_indices_flat` from the identity JSON; it is empty).
  Brows are still raised (browInnerUp 0.28–0.68 in the neutral set), so brow
  height stays the weakest identity measurement — noted, not down-weighted,
  because the measurement itself is now clean.

Annotated stills checked by eye (`landmarks_v2/photo_*_annotated.jpg`):
landmarks sit on the features in the three averaged photos; no drift onto
hair or background. 2406's forehead-top points sit on skin just below the
wrap edge.

## 2. The fit (`basis/fit.py`, 13 components, λ=0.05, remapped landmark map)

`fit_real_v2/fit_report.json`: mean **3.52%**, median 3.05%, max **18.23%**,
not clamped, 0 occluded down-weighted. Per region: brows 2.43% (max 6.15%),
eyes 3.32% (max 4.85%), nose 2.39% (max 3.99%), lips 2.53% (max 6.56%),
face_other 3.29% (max 14.95%), jaw_outline 7.87% (max 18.23%).

**Sensitivity check** (`fit_real_v2_sens/`, identity from the two full-weight
photos only, 2412 excluded): mean 3.81%, max 20.86%, jaw 9.14% — **worse**.
The 3-photo weighted average is the better identity set; the slight smile in
2412 is not the problem. The verdict does not hinge on the weighting choice.

**Read against the attempt-1 perspective floor test** (known Daldri head,
perspective camera D=0.5, i.e. phone-selfie distance): mean 2.64%, jaw 7.09%,
chin points 17–20%. The real attempt-2 fit (mean 3.52%, jaw 7.87%, chin
17–18%) sits essentially **at that floor**. The remaining error is dominated
by selfie perspective + the missing chin geometry, not by basis reach on
brows/eyes/nose/lips — those regions now fit at 2.4–3.3%.

The fitted head (`fit_real_v2/fitted_head_front.png`) still visibly ends just
below the mouth: the template has no chin, and no photo can give the fitter
chin geometry that is not in the basis.

## 3. What this means — next step

Do NOT build the "Photo Face" shape key from this fit, and do NOT sculpt the
jaw from these measurements. The blocker is now cleanly isolated and it is
not the photos any more:
1. **Rebuild the house basis with the head cut lowered below the chin** — the
   template currently has no chin below the mouth (diag §1: mesh bottom
   z≈1.606, only ~5.7 px below the lower lip; the photo's lip→chin is ~24.8 px).
   This is the remaining geometry the fitter needs.
2. A farther-back, straight-on photo would cut the perspective floor (D=2.0
   control: mean 1.50%, jaw 3.28%), but it is secondary now — the chin
   geometry is the binding constraint, and these photos are still close-up
   selfies, so the perspective floor still applies.

If a re-fit on a chin-complete basis still fails, that is the clean signal the
basis cannot reach her face and the manual measured sculpt (from undistorted
measurements, re-gated by §6) or more roster heads becomes the right step.

## 4. Files (all under `~/workspace/likeness-pilot1/`)

| File | What |
|---|---|
| `landmarks_v2/run_landmarks_v2.py` | landmark harness, 9 photos (screenshot excluded) |
| `landmarks_v2/average_identity_v2.py` | averaging, weights + exclusions as §1 |
| `landmarks_v2/identity_landmarks_v2.json` | identity set used for the fit |
| `landmarks_v2/photo_*.json` + `photo_*_annotated.jpg` | per-photo landmarks + blendshapes + stills |
| `landmarks_v2/average_identity_v2_sens.py` | sensitivity variant (2412 excluded) |
| `landmarks_v2/identity_landmarks_v2_sens2photo.json` | sensitivity identity set |
| `fit_real_v2/fit_report.json` | **the gate numbers (mean 3.52%, max 18.23%)** |
| `fit_real_v2/fitted_head.*` | fitted head (measured record, NOT a deliverable) |
| `fit_real_v2_sens/fit_report.json` | sensitivity fit (mean 3.81%, max 20.86%) |
| `REFIT-REPORT-2026-11-08.md` | this report |
