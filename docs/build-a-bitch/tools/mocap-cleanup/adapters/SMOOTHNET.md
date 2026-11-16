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
- The other two upstream checkpoints (3DPW-SPIN, H36M-FCN) were NOT
  re-checked.
- The 11 MB weights are NOT in the repo — this PR carries the run
  contract (`smoothnet_run.py`, `smoothnet_bakeoff.py`) + results
  only. Fetch: `smoothnet_bakeoff.py --smoothnet-ckpt <zip>` per
  `PIPELINE.md`.
- Torch: system python has NO torch. CPU torch 2.15.0+cpu + numpy
  2.5.5 in a venv (the `smoothnet_run.py` subprocess target).

## Bake-off results (waddle, 2026-11-16) — RAN

jerk RMS / amplitude retention, per signal:

| signal | One Euro | SavGol | SmoothNet |
|---|---|---|---|
| root | 6.0 / 0.899 | 11.4 / 0.986 | **2.4 / 1.000** |
| ankL | 104.4 / 0.929 | 143.5 / 0.973 | 7.3 / 0.794 |
| ankR | 60.6 / 0.908 | 84.7 / 0.997 | 8.2 / 0.880 |
| kneeL | 8.0 / 0.885 | 15.0 / 0.985 | 2.9 / 0.853 |
| kneeR | 8.2 / 0.929 | 15.2 / 0.994 | 3.1 / 0.892 |

Verdict: SmoothNet wins on jerk by an order of magnitude (ankles
104 → 7), but compresses limb amplitude below the 0.90 bar
(0.79–0.89). It wins outright on the root (jerk 2.4, retention
1.000) and is a candidate for slow joints, NOT a drop-in replacement
for the limb filter under the current gate. The pipeline stays One
Euro + plant-aware SavGol for ankles. LAFAN1 walk SmoothNet
bake-off: SmoothNet wins jerk everywhere (root 6.5, ankles 24–26)
but eats amplitude everywhere — root retention 0.366 (it flattens
the 3.4 m travel), limbs 0.81–0.84 — so all winners are SavGol.
Record: lane `out/lafan1_smoothnet_bakeoff.json` +
`out/lafan1_smoothnet_bakeoff.log`.

## Metric gate

Jerk_rms must beat the One Euro chain on the same clip AND hold
≥90% amplitude retention, or the clip keeps the One Euro result. No
silent swaps.

## Status

**RAN** (2026-11-16, waddle + LAFAN1 walk bake-offs). Previously
"NOT YET RUN" (adapter + contract landed 2026-11-09) — that status
is now superseded by the runs above.
