# Proving-case fit + matched-camera gate — Angel Fernandez → GNM

Date: 2026-11-09. Lane: Build-A-Bitch Phase 2 (ARCHITECTURE §5 item 7).
Trigger: the owner rejected the pilot-2 v2 face (MediaPipe-landmark RBF
warp) in the Western Heart chat — "the face does not look good you need top
better industry standard for the face work" — and the expression-separated
parametric GNM fitter became the required route, with Megami (Angel) as its
priority proof case. This report is that proof run: what the fitter
produces, and what the matched-camera gate says about it, unedited.

## Method

- **Model**: GNM Head v3.0 (`google/gnm-v3`, Apache-2.0), container
  generated from the sha256-verified npz by `tools/gnm/export_gnm_web.py`
  (see `tools/gnm/README.md`; the container's sections match Google's own
  published web container section-for-section).
- **Fitter**: the vendored XR Blocks code, unmodified, run headlessly by
  `tools/gnm/fit_from_landmarks.mjs` with its stock still-image settings —
  no solver knobs were tuned for this run.
- **Identity**: `fitIdentity` on the two established neutral frames
  (video 457, `f0002.png` + `f0004.png`), skull-fixed landmarks only,
  24 leading identity components, averaged. Expression was not part of
  this solve.
- **Expression**: `FaceRetargeter` with identity locked, one solve per
  frame, stored as separate sets in the params file — never folded into
  identity (ARCHITECTURE §6).
- **Gate**: `tools/gnm/matched_camera_gate.py` — fitted and template
  heads rendered through the pilot lane's matched cameras (front:
  FOV 55, camera 4.8° below the target line; 3/4: azimuth +52°), tracked
  with MediaPipe, scored with the pilot lane's gate math verbatim
  (similarity alignment on fixed anchors; mean error over 478 landmarks
  as % of reference face width; pass ≤ 3%). The renders are untextured
  (per-vertex material colours + smooth shading) — the gate therefore
  also carries a tracker-on-CG bias that the pilot lane's textured
  Blender renders did not; it applies to the fitted and template renders
  alike, so the ON/OFF comparison is internally fair.

## Fit results (3D, the fitter's own residuals)

| Frame | RMS before | RMS after | Peak \|c\| |
|---|---|---|---|
| f0002 (neutral) | 3.19 mm | 2.42 mm | 1.84 |
| f0004 (neutral) | 2.29 mm | 1.78 mm | 1.67 |
| landmark-mean frame | 2.68 mm | 2.04 mm | — |

Cross-check: fitting the landmark-averaged frame instead of averaging
coefficients lands within max \|Δc\| = 0.11 of the shipped vector — the
fit is stable, not a knife-edge solution. Top identity components are the
leading `head_*` modes (|c| ≈ 1.0–1.5); nothing hits the ±3 clamp.

## Expression sets (kept separate from identity)

| Set | Source frame | Retarget RMS | \|c\| | Δ vs neutral \|c\| |
|---|---|---|---|---|
| neutral control | f0002 | 2.90 mm | 4.53 | — |
| smile_full | detail_457_f002 | 4.85 mm | 5.87 | 6.76 |
| smile_upper_lip | f0012 | 4.86 mm | 5.77 | 6.63 |
| three_quarter | 482_f003 | 5.64 mm | 8.08 | 7.79 |

Readings:

- The **neutral control is not near zero** (|c| 4.53). By construction the
  retargeter measures a frame against (correspondence reference + fitted
  identity); whatever the 24-component identity solve could not hold —
  here chiefly her raised-brow resting state in this clip (browInnerUp
  0.84 in f0002 itself) — lands in the neutral solve. Every expression
  set is therefore also shipped as a **delta against this baseline**
  (`delta_vs_neutral_coefficients` in the params file); the deltas are
  the reusable expression signature.
- The smile deltas load most on `lower_face_region_001` (−2.70) and the
  eye regions (squint family) — the expected Duchenne pattern, not mouth
  alone.
- The 3/4 solve recovers the head turn: solved yaw −0.926 rad ≈ −53°,
  against the established +52° azimuth of that view (sign is the
  solver's convention; magnitude matches).

## Gate results (2D matched camera, % of reference face width)

**Front** (reference: Procrustes mean of f0002+f0004):

| | Mean | Max | oval_jaw | lips | eye_L | eye_R | brow_L | brow_R | nose |
|---|---|---|---|---|---|---|---|---|---|
| fitted (ON) | **2.17** | 5.98 | 2.99 | 2.27 | 0.77 | 1.56 | 3.62 | 3.22 | 2.85 |
| template (OFF) | 2.28 | 7.05 | 3.52 | 2.02 | 0.89 | 1.80 | 4.51 | 4.16 | 3.01 |

**Front verdict: PASS** against the ≤ 3% bar — but a weak pass. The fit
improves the mean by only 0.11 points. It helps most where the identity
evidence is strongest (jaw oval 3.52 → 2.99, brows 4.51/4.16 → 3.62/3.22)
and slightly *hurts* the lips (2.02 → 2.27), which the rigid-landmark
identity solve never sees. The brows remain the worst region in both
renders: her brow rest position sits higher than either head places it,
and brow points are not skull-fixed, so the identity solve cannot claim
them — that residual is expression-territory by the fitter's design.

**Three-quarter** (reference: 482_f003):

| | Mean | Max | oval_jaw | lips | eye_L | eye_R | brow_L | brow_R | nose |
|---|---|---|---|---|---|---|---|---|---|
| fitted (ON) | **4.04** | 18.57 | 8.93 | 2.76 | 6.30 | 0.93 | 8.95 | 2.11 | 1.59 |
| template (OFF) | 3.30 | 16.04 | 7.61 | 1.64 | 5.20 | 0.98 | 8.81 | 1.25 | 1.78 |

**3/4 verdict: FAIL** — over the 3% bar, and the fitted head scores worse
than the template at this view. The mirrored −52° renders gate at
25.2% / 28.0%, confirming +52° is the correct side; the failure is not a
mirroring error.

Residual pattern, named plainly:

1. **oval_jaw (8.93, worse than template's 7.61)** — the jaw/face-outline
   change that helps frontally disagrees with her silhouette at 52°.
   The identity was fitted from near-frontal evidence only; nothing in
   the two neutral frames constrains her profile-side outline.
2. **Far-side brow/eye (brow_L 8.95, eye_L 6.30; near-side eye_R 0.93)** —
   at 52° the far eye/brow is tracker extrapolation across an untextured
   render; both heads suffer it (template: 8.81 / 5.20), the fitted head
   slightly more.
3. The 482 reference itself is not expression-neutral (mouthDimple 0.40
   is its top blendshape) and carries pitch/roll/gaze the fixed gate
   camera does not reproduce — the pilot lane's q34 gate had the same
   property and the same front-vs-3/4 quality drop (their v2: front
   0.95%, 3/4 2.91%).

## Context against the rejected v2

Same gate math, pilot lane's own on-disk metrics: v2 (RBF warp on the
textured Megami model) gated front 0.95% / 3/4 2.91% — better numbers
than this run's. Two honest qualifications: the v2 warp was fitted
directly in 2D image space against these same references, i.e. it
optimizes this metric by construction, and the owner still rejected the
face on sight; and its renders were textured, removing the tracker bias
this run carries. This GNM run is the opposite trade: a parametric 3D
identity, reusable and expression-separated, whose front view passes and
whose 3/4 view does not yet. **Neither number set overrides the owner's
eyes; the proof sheets are the deliverable he judges.**

Files: `proof_sheet_front.png`, `proof_sheet_q34.png` (reference |
fitted | template), the six `gate_*.png` renders, `gate_metrics.json`,
`angel-fernandez-gnm-params-v1.json` (identity coefficients + expression
sets + control).

## What remains for the Western Heart lane

1. Apply the identity vector to the shipping Megami GLB (replace the v2
   AngelFace key as the shipping candidate; v2 stays as comparison
   baseline) and re-gate **there**, on the textured model — that removes
   the untextured-render bias from the comparison and is the number
   that counts for the game asset.
2. The 3/4 failure points at the real fix, in order: (a) add a
   profile-side constraint to the identity evidence — the 482 frame's
   landmarks can enter the identity solve as a second view (the fitter
   solves per frame; a multi-view identity pass is wiring, not new
   math); (b) only then re-judge. Do not tune solver knobs against the
   gate.
3. Expression sets ship as data in the params file (raw + delta forms);
   the WH creation suite consumes `delta_vs_neutral_coefficients` for
   her reusable expression/talk set.
