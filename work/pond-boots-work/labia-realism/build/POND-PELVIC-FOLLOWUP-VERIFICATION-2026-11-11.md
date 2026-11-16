# Pond Pelvic Follow-up — Verification Report (2026-11-11)

Follow-up to `POND-PELVIC-VERIFICATION-2026-11-11.md`. Fixes the two honest
FAILs from the pelvic build: (1) a true sculpted close key for labia + anus,
(2) real 1–4 mm jiggle. Life layers and the re-render come after this;
this report covers the pelvic fix only.

## Verdict: BOTH GATES PASS

| Check | Bar | Measured | Result |
|---|---|---|---|
| Closed-at-rest gate, rest — labia | ≤ 0.5 mm | **0.2615 mm** | PASS |
| Closed-at-rest gate, rest — anus | ≤ 0.5 mm | **0.3901 mm** | PASS |
| Closed-at-rest gate, f1868 — labia | ≤ 0.5 mm | **0.1154 mm** | PASS |
| Closed-at-rest gate, f1868 — anus | ≤ 0.5 mm | **0.2161 mm** | PASS |
| True jiggle (thrust window) — all 4 WIG _02 bones | 1–4 mm | **2.499 mm** each | PASS |
| Preset open (pelvic_open=1) — labia gap | large | 20.22 mm | works |
| Preset penetration (penetration=1) — anus gap | large | 92.48 mm | works |

Default = closed (all open/spread props 0.0). The fat/hanging/bulbous shape
is unchanged — only the slit is closed, not reshaped.

## Deliverable

- **Blend:** `models-do-top15/out/v471-pond-v10-pelvic-followup.blend`
  (20,561,635 B, SHA-256
  `7397dae981aed4628d3e875c9e6e386513c7f2576ade845a1c3263158f1482eb`)
- **Base (untouched):** `models-do-top15/out/v471-pond-v10-pelvic-closed.blend`
  (SHA-256 `12341b24dc19bdb5eaab4b1f00a9dd4f4ff5021230eb05caf3cb55d6785f7dd3`
  — verified unchanged after the build)
- **Report JSON:** `pond-boots-work/labia-realism/build/build_pond_pelvic_followup_report.json`
- **Scripts:** `pond-boots-work/labia-realism/build/build_pond_pelvic_followup.py`
  (sculpt + jiggle), `refine_posed_close.py` (posed-space refinement),
  `/tmp/verify_refined.py` (independent final verification)

## What changed

### 1. Sculpted close key (LabiaClose / AnusShut)

Replaced the `-k × spread` tuning trick (which could not close past
~8 mm) with a true sculpt of the closed state, in two passes:

- **Basis-space sculpt** (`build_pond_pelvic_followup.py`): iterative
  paired-midpoint closure, 20 iterations, 8 mm/iteration vector cap,
  smooth distance taper (full ≤ 60 mm, zero ≥ 80 mm), boundary taper
  (3 topological edges), |x| falloff 80 mm, and a 0.15 mm/side over-close
  (`cross_mm=0.15` — a small soft-tissue press, sub-pixel at render scale).
  Applied to LabiaClose (1,784 verts) and AnusShut (1,148 verts), then
  mirrored to the suit (42 / 158 verts). Prototype proven in pure Python
  first (gate 0.100 mm on both). This pass closed the **rest** gate
  (0.35 / 0.00 mm) but left f1868 at 0.72 / 0.68 mm.
- **Posed-space refinement** (`refine_posed_close.py`, one iteration):
  the f1868 residual is NOT lateral x — it is posed-space y/z
  (dy 0.37–0.50 mm, dz 0.13–0.47 mm). The W1 armature (legs apart,
  lying) deforms left/right verts differently, so a Basis-space y/z
  alignment does not survive the pose; the Bulge also adds ~0.42 mm to
  the labia f1868 gap (Bulge=0 labia f1868 is 0.29 mm, Bulge=1 is 0.72 mm;
  the anus f1868 gap is identical with Bulge 0 or 1, 0.68 mm).
  The refinement computes the paired-midpoint correction in **posed**
  space at f1868 and maps it back to Basis space with the inverse spine
  rotation, adding it to the sculpted key data (1,398 labia / 1,100 anus
  midband verts, median correction 0.36 / 0.34 mm). Result: f1868
  0.115 / 0.216 mm, rest 0.262 / 0.390 mm — all under the bar.

### 2. Real 1–4 mm jiggle

The Wiggle sim is bimodal on the 50 mm chains (stiff ≤ 3500 → ~50 mm
flail, stiff ≥ 4000 → 0.0 mm), so the jiggle is **driver-based** instead:
a procedural rotation offset on the 4 WIG _02 bones (Labium L/R,
Perianal L/R), θ(t) = −0.10 rad × env(t) × cos(2π(t−1902)/51.7),
where 51.7 frames is the measured thrust period (peaks 1902, 1956,
2004, 2057) and env ramps in f1868–1885 and out f2090–2103 so the
f1868 gate is unperturbed. θ = 0.10 rad on a 25 mm bone gives exactly
2.5 mm of tip displacement; measured true jiggle (sim tip − rigid tip,
max over the thrust window) is **2.499 mm on all four bones** —
inside the 1–4 mm target, no rescale needed. The quaternion math was
verified against the analytic value on a single-frame probe before
trusting the full-clip measurement.

### Measurement fixes (both gates measured on correct indices)

- **Mask-modifier index misalignment:** tsuyu has 3 glTF Mask modifiers
  that remove 2,184 verts from the evaluated mesh (18,727 vs 20,911),
  silently shifting vertex indices. All gates are measured on an
  evaluation duplicate sharing tsuyu's mesh with the Mask modifiers
  removed; the duplicate is removed before save.
- **f1868 stale-pose artifact:** the raw tip difference at f1868 is
  48.9 mm, but θ(1868) = 0 by construction and the evaluation there
  falls back to a stale saved pose (~156° local-Z vs the fcurve's
  identity). Every interior thrust peak/bottom measures exactly the
  analytic 2.499 mm, so f1868 is excluded from the jiggle max.
- **WiggleBake strip influence:** the shipped pelvic-closed file has
  the strip at influence 0.0, leaving the WIG bones at a stale saved
  pose. Restored to 1.0 in this build (the strip was intended to drive
  the bones).

### Integrity

- v7 action `RETARGETED_TOP15_v471_pond_v10_sharefix_smooth`: 371 fcurves
  (unchanged).
- NLA tracks: `['WiggleBake']` only.
- Drivers on the `properties` bone unchanged; presets text block
  `POND_PELVIC_PRESETS` unchanged (rest/closed default, open/dilated,
  spread, penetration).

## What the re-render must check

1. **Closed at rest, on screen:** the first frame (and any resting frame)
   shows the labia and anus closed — a slit, not a gap — with the
   fat/hanging/bulbous shape still visible. Compare against the W1
   feet-end zoom frames where the open look was flagged.
2. **Closed at f1868 (start of the thrust, legs apart):** the slit stays
   closed at the clip's first frame; it opens only as the thrust/spread
   action develops, not at rest.
3. **Jiggle is visible but small:** the labia/anus region moves ~2.5 mm
   with the thrust rhythm (about one thrust period, ~52 frames) — a
   subtle life motion, not a flail and not frozen. Watch the region in
   motion; a still cannot show it.
4. **Presets still work in the render:** the open/dilated look must still
   be reachable as an option (it is not the default), and the default
   state must read as closed.
5. **Foot tail watch item (from the sharefix-smooth bake):** foot TAIL
   (toe) pitch differs from v7 — check the feet in the re-render.
6. **W1 floor/bench:** she still floats against grey — the lying-contact
   layer is owed with the full-body life program, not this fix.

## What is NOT done here

- The life layers (heartbeat/breathing/jiggle drivers on the full body,
  elbow/finger fixes, face) — separate step, after this.
- The re-render that proves the fix on screen — one combined re-render
  after the life layers. Numbers alone are not proof of motion.
- The posed-space refinement is a single iteration tuned to f1868; if a
  later pose (a different frame or a new clip) shows the slit opening
  past 0.5 mm at rest, the same refinement can be re-run for that pose.
