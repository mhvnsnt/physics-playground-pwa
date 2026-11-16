# Pond Pelvic Build — Verification Report (run 3, final)
**Date:** 2026-11-11 ~03:40 UTC · **Agent:** pelvic-build cd106fa1
**Base:** `v471-pond-v10-sharefix-smooth.blend` (SHA `680afb49…`, verified pristine before the run)
**Output:** `~/workspace/models-do-top15/out/v471-pond-v10-pelvic-closed.blend`
— 20,544,178 B, SHA-256 `12341b24dc19bdb5eaab4b1f00a9dd4f4ff5021230eb05caf3cb55d6785f7dd3`
**Build report JSON:** `~/workspace/pond-boots-work/labia-realism/build/build_pond_pelvic_v10_report.json`
(run 1 → `_RUN1.json`, run 2 → `_RUN2.json`; run 3 is the current file)

## What was built

- **8 shape keys** on tsuyu (20,911 verts): PussyOpen, AnusGape, LabiaMajoraBulge (default 1.0),
  LabiaMajoraThin/Flatten, LabiaMinoraButterfly (1,398 inner verts, ±2.5 mm),
  LabiaClose (k=0.5), AnusShut (k=0.5). Suit mirror: 42 labia / 158 anus verts transferred.
- **Drivers** on the `properties` bone: pelvic_open, pelvic_spread, pelvic_spread_override,
  penetration (all 0.0 = closed/rest default), life_enable 1.0, breathe 14/min amp 0.12,
  heartbeat 72/min amp 0.02. PussyOpen/LabiaClose = max(pelvic_open, penetration) / 1−that;
  AnusGape/AnusShut = penetration / 1−penetration; PussySpread/AnusSpread =
  max(pelvic_spread, pelvic_spread_override). Old PussySpread driver removed and recorded
  (was `var` ← `spread vagina`). BellyInflate breathe/heartbeat driver installed.
  pelvic_spread stays MANUAL (thigh pose is all 0.0 at f1868, so no thigh driver).
- **Presets** text block `POND_PELVIC_PRESETS`: rest/closed (default), open/dilated,
  spread, penetration.
- **Wiggle 2 RTX** chains: 8 bones (WIG_Labium_L/R_01/02, WIG_Perianal_L/R_01/02),
  2 bones × 25 mm = 50 mm chains, parented to `spine` (the pelvis bone), vertex groups
  weighted from spread-delta magnitudes. Values: root stiff 4000 / damp 41 / mass 0.3,
  tip stiff 2000 / damp 31 / mass 0.2, gravity 1.0, stretch 0.0.
  **Self-collision OFF, midline slab NOT installed** (measured: collision displaces the
  tips 20–28 mm on its own and the slab adds nothing beyond it).
- **Bake:** 236 frames (1868–2103 + 30 preroll) captured into `WiggleAction_PondPelvic`
  + NLA strip `WiggleBake`; `wiggle_freeze=True`.
- **Base action untouched:** `RETARGETED_TOP15_v471_pond_v10_sharefix_smooth`, 371 fcurves
  before and after.

## Closed-at-rest — GATE FAIL (honest, method limit)

| | rest | W1 f1868 | bar |
|---|---|---|---|
| labia midband median | 8.142 mm | 8.259 mm | 0.5 mm |
| labia overall median | 9.702 mm | 10.279 mm | — |
| anus midband median | 9.948 mm | 10.268 mm | 0.5 mm |
| anus overall median | 10.587 mm | 10.696 mm | — |

Best tuning: LabiaClose k=0.5, AnusShut k=0.5 (higher k overshoots past the midline —
labia k=3.0 midband 24.6 mm, anus k=3.0 midband 129.5 mm). Baseline before the build was
labia 17.9 mm / anus 23.3 mm, so the keys roughly halve the gap — but the `-k × spread`
method cannot reach 0.5 mm. A true closed look needs a **sculpted close key** (a bigger
job, not attempted here). Default state is closed (all open/spread props 0.0) and the
open/dilated look is saved as a preset option, not the default. The fat/hanging shape is
unchanged — only the gap was narrowed.

## Jiggle — TARGET NOT MET (locked at 0.0 mm, clean, not flailing)

True jiggle (sim tip − rigid tip, max over the thrust window): **0.002–0.004 mm** —
the chains are locked rigid. The 1–4 mm target is **not met**, and tuning proves it is
not a tuning gap:

- 14+ combinations tested (stiff 200–25000, damp 6–200, collision on/off, overdamped):
  the sim is **bimodal on these 50 mm chains** — stiff ≤3500 displaces the tips by
  exactly the chain length (~50 mm), stiff ≥4000 locks them at 0.0 mm. The cliff is
  between 3500 and 4000. No value gives 1–4 mm. Overdamping does not change it.
- Self-collision alone adds a 20–28 mm false displacement (it is a positional
  constraint, not jiggle) — hence collision OFF.
- The Wiggle chains, drivers, and NLA strip are all in place; the 1–4 mm jiggle itself
  needs **shorter chains and/or a driver-based jiggle** (procedural, keyed to the thrust).
  That is a follow-up decision, not something more stiffness values will fix.
- Live-motion tip travel 418–472 mm is the pelvis's rigid thrust motion, not jiggle.

## NLA bake — CORRECT (build script's verify number is a flawed metric)

- The build script's `nla_verify_err_mm_f1974` reads 10–49 mm in runs 2 and 3.
  That metric is **wrong**: it reads the tip while the live sim is still enabled
  (freeze does not isolate it), so it measures a sim transient, not the strip.
- **Independent check** (`diag_run3_bake.py`, sim fully disabled, strip unmuted):
  strip tip vs rigid tip at f1974 = **0.0 mm on all four chain bones**. The bake
  faithfully reproduces the pose. The bake mechanism was never broken — run 2's strip
  faithfully reproduced a flailing sim; run 3's strip faithfully reproduces a clean
  (locked) sim.

## What the re-render must check

1. The closed state: is the ~8–10 mm residual gap visibly open at rest? (If yes, the
   sculpted close key is needed before calling the closed look done.)
2. The jiggle: there is currently **no visible jiggle** (0.0 mm) — only the breathing/
   heartbeat drivers move the region. Do not expect or claim jiggle in the render.
3. The open/dilated preset, spread, and penetration states (drive the props and confirm
   the keys open as intended).
4. The W1 thrust motion still matches v7 (base action untouched, 371 fcurves).

## Files

- Output: `~/workspace/models-do-top15/out/v471-pond-v10-pelvic-closed.blend`
- Build script: `~/workspace/pond-boots-work/labia-realism/build/build_pond_pelvic_v10.py`
  (Wiggle values + collision notes updated for run 3; original `build_pond_pelvic.py` untouched)
- Reports: `build_pond_pelvic_v10_report.json` (run 3), `_RUN2.json`, `_RUN1.json`
- Tuning probes: `tune_wiggle3_probe.py`, `tune_wiggle4_probe.py`, `tune_wiggle5_probe.py`,
  `diag_run3_bake.py`, `diag_nla` (run 2)
- Work copy `v471-pond-v10-sharefix-smooth-PELVIC-WORK.blend` — deleted after verification.
- Blender lock released (owner.txt back to FREE).
