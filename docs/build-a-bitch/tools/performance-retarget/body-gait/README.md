# body-gait — full-body performance retarget (gait / waddle module)

Part of the Build-A-Bitch **performance-retarget** tool. This module
recreates a tracked full-body performance — pelvis trajectory, torso/head
frames, arm solve, foot contacts, soft-tissue secondary motion — on a
roster model's own rig, and proves it against the source with numbers,
not eyeballs.

Proving case: the squishyymama leg-day waddle reel (188 frames, 29.97 fps)
recreated on Adri (`examples/adri/Adri.glb`), after the owner rejected the
v1 proof (hand-posed arms, phase-derived feet, ad-hoc glute spring) on
2026-11-09. V2 answers that rejection point by point:

- **Nothing hand-posed.** Arms, head, chest, pelvis all come from the
  tracked solve; fingers from tracked wrist→tip distances.
- **Feet by contact constraints** at inferred plant/lift phases (the
  inference rule and its error bound are stated in REEL-STUDY.md).
- **Soft tissue is the wired system, not a new spring**: a line-for-line
  port of the Physics repo's jiggle application (PR #12:
  JiggleBoneSystem / AREA_COUPLINGS / GLUTE_STUDY_BAND / STAR profile),
  carried on Adri's cheek-weight bones (she has no glute bones; measured
  shares: spine 0.327 / thigh-chain 0.673). The port reproduces the repo's
  own roll test exactly, and its band test + measured phase lag live in
  DELTA-REPORT.md — including the lag MISS (433 ms vs the study's
  80–133 ms target), reported per the no-retune rule.

## Pipeline

| step | file | what it does |
|---|---|---|
| study | `src/study_reel.py` → `REEL-STUDY.md`, `study.json` | frame-by-frame breakdown of the source: turn phases, weight shifts, arm regimes, lift inference, track-quality bounds; professional method write-up |
| solve | `src/solve.py` → `anim2.json`, `solve_series.json` | capture-space solve: orientation-delta frames (pelvis/chest/head), arm direction solve data, foot plant/lift targets, TWO global calibrations (lateral f_cal from image sway; vertical k_y from the target rig's leg span — the world track is anisotropic, see REEL-STUDY addendum) |
| tissue | `src/tissue.js` + `src/tissue.test.js` | the Physics PR #12 port (params in `params/jiggle-port.json`); `node src/tissue.test.js` runs the band tests (17 checks) |
| pose | `src/pose2.js` | applies the solve to Adri's rig: spine distribution, arm aim, two-bone leg IK with tracked-knee pole + plant holds, finger curl, cheek channels |
| render | `src/render2.js` (+ `glb.js`, `math3.js`) | headless software-rasterizer proof render (the sandbox's Chromium is unreliable); any GLB renderer can consume `anim2.json` through pose2's contract |
| delta | `src/delta.py` → `DELTA-REPORT.md`, `delta_series.json` | source-vs-render curves, per-phase table, visibility-gated FK residuals with proportion decomposition, tissue verdicts |
| proof | `src/compose.py` | side-by-side video (reel left / Adri right, same timing, curve panel with playhead) + solo render |

## Honest residuals (headline)

- Bounce 6.0 cm vs study 6.1 — PASS. Roll 8.4° vs image 10.7° frontal — PASS inside ±25%.
- Sway (hip-over-feet, frontal) 7.8 cm vs study 6.6 — marginal miss (+18%), mechanism documented.
- Tissue differential 3.55 cm at Adri's geometry — PASS vs the 2.88 cm study band.
- Tissue phase lag 433 ms vs 80–133 ms target — MISS, a property of the repo's STAR parameters; reported, not retuned.
- Wrist positional residuals are dominated by source-vs-rig segment-proportion differences (direction-based solve; directions are applied verbatim) — decomposed in DELTA-REPORT.md.
- Named limits: pelvis pitch unobservable from pose landmarks; chest twist under-read mid-turn; head roll inherited from chest; heel-raise before toe-off not captured by the lift rule; Adri renders bald (her GLB ships no hair).

## Run it

```
node src/tissue.test.js          # band tests for the soft-tissue port
python3 src/study_reel.py        # needs the glute-study landmarks (see REEL-STUDY.md)
python3 src/solve.py             # writes anim2.json + solve_series.json
node src/render2.js              # writes frames_adri/ + solve_log.json (~3 min)
python3 src/delta.py             # writes DELTA-REPORT.md + delta_series.json
python3 src/compose.py           # writes the side-by-side + solo mp4s
```
