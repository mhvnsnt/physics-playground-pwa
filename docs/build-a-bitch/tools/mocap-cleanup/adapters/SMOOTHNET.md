# Adapter — SmoothNet (learned temporal de-jitter) · README pick 4

- **Upstream:** https://github.com/cure-lab/SmoothNet (ECCV 2022,
  Zeng et al.) — commit `c03e93e8a14f55b9aa087dced2751a7a5e2d50b0`,
  429★. Licence: **Apache-2.0** (code + checkpoint weights per
  upstream repo). (The 2026-11-09 draft of this file said MIT — that
  was wrong; the upstream licence is Apache-2.0, verified 2026-11-16.)
- **What it is:** a temporal-only fully-connected refinement network
  that takes a pose sequence from ANY estimator and returns the same
  sequence de-jittered, having learned real mocap smoothness. Works on
  2D/3D joint positions and 6D rotations. Architecture: Linear(window
  → 512) → res blocks → Linear(512 → window); the wrapper reads the
  window / hidden / res sizes from the checkpoint weight shapes, never
  assumes them.
- **Consumes:** (T, J, 3) joint positions (our body-solve positions
  assembled per frame) or per-bone 6D rotations.
- **Emits:** same shape, smoothed. Drop-in replacement for the filter
  stage of `cleanup_pipeline.py` — chosen per clip by the bake-off:
  whichever of One Euro / SavGol / SmoothNet gives the lowest jerk at
  ≥90% amplitude retention wins that clip.
- **Run contract:** `smoothnet_run.py` (thin wrapper over the upstream
  code; locates it via `SMOOTHNET_SRC` or a sibling
  `smoothnet-upstream/` dir) + `smoothnet_bakeoff.py` (harness).
  Sliding-window inference, step 1, overlap averaging; edge padding
  by replicating first/last frame. Runs in a subprocess under a torch
  python (`--torch-python`). CPU-feasible (small MLP) but SLOW on CPU
  (~7 min per clip) — a GPU session per the ai-animation runbook is
  the fast route.

## Checkpoint — VERIFIED 2026-11-16 (supersedes the "Drive-gated" note)

- AIST-VIBE-3D checkpoint, Drive file
  `101TH_Z8uiXD58d_xkuFTh5bI4NtRm_cK`, direct `uc?export=download`,
  no login: **11,103,523 bytes, sha256
  `e466a6a697709a0b1c8644467f99de3b2923b09a8d889316b5c25a7daa297635`**,
  valid PyTorch zip archive (`data.pkl` + encoder weights).
  Re-verified by L5a on 2026-11-17 (same bytes, same sha256).
- The other two upstream checkpoints (3DPW-SPIN, H36M-FCN) were NOT
  re-checked.
- The 11 MB weights are NOT in the repo — this PR carries the run
  contract (`smoothnet_run.py`, `smoothnet_bakeoff.py`) + results
  only. Fetch: `smoothnet_bakeoff.py --smoothnet-ckpt <zip>` per
  `PIPELINE.md`.
- Torch: system python has NO torch. CPU torch 2.15.0+cpu + numpy
  2.5.5 in a venv (the `smoothnet_run.py` subprocess target).

## Bake-off results (waddle) — RAN, re-run 2026-11-17 (L5a, C-31)

jerk RMS / amplitude retention, per signal. Input: 188 frames @
29.97 fps, raw MediaPipe world landmarks from the waddle source
(Facebook reel 2430215264052490, squishyymama). Landed record:
`docs/build-a-bitch/tools/mocap-cleanup/proof/waddle_body_solve.json.bakeoff.json`
(input `waddle_body_solve.json`, same directory).

| signal | One Euro | SavGol | SmoothNet |
|---|---|---|---|
| root | 0.77 / 0.838 | 1.14 / 0.978 | **0.11 / 0.442** |
| ankL | 123.4 / 0.950 | 169.1 / 0.968 | **18.4 / 0.811** |
| ankR | 121.2 / 0.880 | 162.8 / 0.990 | **20.6 / 0.918** |
| kneeL | 58.5 / 0.891 | 88.6 / 0.982 | **9.8 / 0.803** |
| kneeR | 65.4 / 0.868 | 90.7 / 0.991 | **11.0 / 0.884** |

Winners (lowest jerk at ≥90% retention): root SavGol, ankL One
Euro, ankR SmoothNet, kneeL SavGol, kneeR SavGol.

Verdict: SmoothNet wins on jerk by an order of magnitude (ankles
123 → 18), but compresses limb amplitude below the 0.90 bar on 4/5
signals (root 0.442 — it flattens root travel). It wins outright
only on ankR (jerk 20.6, retention 0.918). The pipeline stays One
Euro + plant-aware SavGol for ankles. NOTE on the superseded
2026-11-16 table (root 6.0 / ankL 104.4 / …): that table was
doc-only — no bake-off JSON ever landed — and used a different
input (the W5 body-solve, not raw MediaPipe landmarks), so its
numbers are not comparable frame-for-frame. The table above, backed
by the landed JSON, supersedes it. The verdict shape is unchanged.

## Bake-off results (LAFAN1 walk) — RAN

jerk RMS / amplitude retention, per signal. Input: 180 frames @
30 fps, LAFAN1 walk1 BVH → body-solve. Landed record:
`docs/build-a-bitch/tools/mocap-cleanup/proof/lafan1_walk1_body_solve.json.bakeoff.json`.

| signal | One Euro | SavGol | SmoothNet |
|---|---|---|---|
| root | 14.2 / 0.729 | 28.1 / 0.986 | **6.5 / 0.366** |
| ankL | 38.5 / 0.798 | 58.7 / 0.994 | **24.2 / 0.831** |
| ankR | 40.1 / 0.803 | 62.1 / 0.996 | **25.7 / 0.836** |
| kneeL | 25.6 / 0.777 | 42.5 / 0.988 | **16.4 / 0.808** |
| kneeR | 29.2 / 0.769 | 46.7 / 0.990 | **17.9 / 0.815** |

Winners: ALL SavGol. SmoothNet wins jerk everywhere (root 6.5,
ankles 24–26) but eats amplitude everywhere — root retention 0.366
(it flattens the 3.4 m travel), limbs 0.81–0.84 — so all winners are
SavGol. Re-run 2026-11-17 (L5a) reproduced these numbers from the
same BVH → body-solve input; the landed JSON above is that run's
record. (The 2026-11-16 record cited `lane
out/lafan1_smoothnet_bakeoff.json`, which never landed in the repo.)

Combined verdict (both clips): SmoothNet wins jerk on 10/10
signals but loses amplitude on 9/10 — it over-flattens. Pipeline
stays One Euro + plant-aware SavGol; SmoothNet only for ankR-class
cases where amplitude loss is acceptable.

## Metric gate

Jerk_rms must beat the One Euro chain on the same clip AND hold
≥90% amplitude retention, or the clip keeps the One Euro result. No
silent swaps.

## Status

**RAN** (2026-11-16, waddle + LAFAN1 walk bake-offs; re-run and
landed 2026-11-17 by L5a, closing C-31). Previously "NOT YET RUN"
(adapter + contract landed 2026-11-09) — that status is now
superseded by the runs above. Landed proof:
`docs/build-a-bitch/tools/mocap-cleanup/proof/waddle_body_solve.json.bakeoff.json`
and `docs/build-a-bitch/tools/mocap-cleanup/proof/lafan1_walk1_body_solve.json.bakeoff.json`.
