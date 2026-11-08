# Own-character pipeline v2 — ORIGINAL-02

ORIGINAL-01 (skin-modifier figure) is **SUPERSEDED — prototype only, never
presented as the template again.** Jay rejected it as too procedural, too
prototype, too hand-tooled, not realistic or human enough.

ORIGINAL-02 replaces it, built from a real human base template:

- **Base:** MPFB2 (MakeHuman for Blender) CC0 base mesh + CC0 system assets
- **Rig:** MPFB2 `game_engine_with_breast`, relaxed arms in the idle action
- **Face:** real MPFB2 head with nose, brows, eyes, lips, ears + smile sweep
- **Skin:** real CC0 skin texture (`young_caucasian_female`), MAKESKIN tree
- **Motion:** authored 48-frame idle (breathing, arm sway, head turn, smile)
  — authored, labelled as such, never claimed as mocap

## Files

- `TOOLS.md` — top-10 routes evaluated, licence/cost per tool, which one
  ORIGINAL-02 used and why the others were not.
- `BASE-AUDIT.md` — base templates already on disk vs newly pulled, exact
  paths, licences, and what was deliberately not pulled.
- `build_original_02.py` — the build script (macros, targets, skin, rig,
  idle action). No child-named target file is loaded anywhere in it.
- `render_original_02.py` — proof renderer (CPU Cycles, bright white
  world, sun, grease-pencil hidden in-memory).
- `run_original_02.sh` — queue runner: waits for competing Blender jobs,
  installs MPFB2, builds, renders, assembles video. Never runs parallel.
- `tools-src/` — MPFB2 clone (commit `6ff1eb3`), GPL-3.0 code / CC0 assets.
- `makehuman_system_assets_cc0.zip` + `system_assets/` — CC0 skin/eye/
  teeth/hair/clothes pack, SHA-256 in BASE-AUDIT.md.
- `original_02.blend` + `build_report.json` — written by the build run.
- `proof/` — `original02_front.png`, `original02_three_quarter.png`,
  `original02_idle.mp4` (+ `motion_frames/`).

## Status

See `run_original_02.log` for the run record. Staged only, nothing pushed.
No collected model's mesh, texture, or rig was copied into ORIGINAL-02.
Hair + clothing packs and the phone GLB export + side-by-side check are
the next stages, not claimed here.
