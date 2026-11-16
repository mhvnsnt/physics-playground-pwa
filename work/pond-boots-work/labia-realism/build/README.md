# Pond pelvic fix — build run order (labia-realism/build/)

**Status 2026-11-08 ~12:15 CST: PREP DONE, Blender work BLOCKED on the lock.**
Queue: (1) daldri-tail-motion [HOLDER, but its render was OOM-Killed at
f7/96 and NO Blender process is running — stale hold, parent must release],
(2) Daldri side view [wait loop PID 98552], (3) Adri 146 face-keys video
[wait loop PID 81664], (4) this task. Also newly queued: likeness Phase 3
(Jay's call owed on order vs Adri). Available RAM was 556 MB at last check
(need ≥900) — the RTMW 2504 CPU track is eating the box; check again before
starting. DO NOT take the lock until HOLDER says FREE + no Blender runs +
available RAM ≥900 MB. Never break another agent's render.

## Files in this dir

| File | What it is |
|---|---|
| `probe_pond_pelvis.py` | READ-ONLY probe (original + v7): mesh numbers, drivers, gaps |
| `rtx_swing_proof.py` | Proves Wiggle 2 RTX simulates on Blender 5.2 headless |
| `build_pond_pelvic.py` | The build: keys, drivers, LIFE block, Wiggle chains, bake |
| `render_clip_orbit_zoom_closed.py` | Closed re-render (spread=0, pelvic props keyed closed) |
| `run_pond_closed.sh` | Chunked runner (16f chunks, fixed camera), first-chunk gate |
| `verify_pond_closed.py` | Verify: completeness/edge/diff/sheets + HSV vulva/anus sweep + mp4 |
| `v471-pond-v8closed.blend` | BUILT BLEND (created by step 3 — not here yet) |

Vendor: `../vendor/wiggle-2-rtx/` (GPL-3.0-or-later, free). RTX zip staged
at `/tmp/w2rtx.zip` (re-create: `cd ../vendor/wiggle-2-rtx && zip -r
/tmp/w2rtx.zip Wiggle2`). springbones is reference only — never build on it.

## Run order (each step gated by the previous step's verdict)

0. **Take the lock**: `pgrep -x blender` empty + `free -m` available ≥900 +
   HOLDER.txt says FREE → write HOLDER.txt with
   `HELD — pond-pelvic-fix (this task) since <time>`.
   Verify the original SHA first:
   `sha256sum "pond-boots-work/wh-source/intake/Tsuyu Asui IK.blend"`
   must be `034d0972…c2d05`, 14,248,117 B. Work on COPIES only:
   `cp models-do-top15/out/v471-pond-v7smooth.blend build/v471-pond-v7work.blend`.
1. **Probe** (read-only, ~2 min):
   `blender -b "wh-source/intake/Tsuyu Asui IK.blend" --python probe_pond_pelvis.py -- probe_pond_pelvis.json`
   (the script opens the original, then the v7 blend itself).
   Read `probe_pond_pelvis.json`: labia/anus gaps in mm (rest + W1),
   the full PussySpread driver (expression + targets), thigh angles at
   f1868, pelvis/thigh/chest bone names. Fill these numbers into
   `../pond_labia_states.json` + `../pond_labia_states.md` (the owed
   mesh-mm section) — do not guess any of them.
2. **RTX proof** (~2 min):
   `blender -b --factory-startup --python rtx_swing_proof.py`
   Read `rtx_swing_proof.json`. GATE: verdict must be SWINGS (live scrub
   or bake moves the tip >1 mm after the root stops). If NO_SWING_DETECTED,
   STOP — do not fake jiggle with keyframed wobble; report to the parent
   (fallbacks: Wiggle 2 original v2.2.4, or the bake op alone — both need
   the same proof re-run).
3. **Build** (~10–30 min, includes the 236-frame capture):
   `blender -b build/v471-pond-v7work.blend --python build_pond_pelvic.py -- --probe probe_pond_pelvis.json --out build/v471-pond-v8closed.blend`
   Read `build_pond_pelvic_report.json`. GATES: rest gate pass (all gaps
   ≤0.5 mm), v7 action untouched (fcurve count unchanged), live sim worked,
   baked tip displacement 1–4 mm, NLA verify error ≤0.5 mm. If the rest
   gate fails, the tune loop already tried k=0.5–3.0 — report the numbers,
   do not hand-tune blind.
   Optional second pass on an original copy (keys+drivers+presets only):
   `cp "wh-source/intake/Tsuyu Asui IK.blend" build/pond-orig-work.blend`
   then run the same build script on it (bake auto-skips: no v7 action).
4. **Re-render, first-chunk gate**: `START=1868 END=1883 bash run_pond_closed.sh`
   then inspect `frames-w1-feetend-closed/frame_1868.png` (3× crop) + run
   the HSV sweep on that one frame: vulva area must be ~0 px. If it is
   still open, STOP — the keys/drivers are wrong; do not burn 236 frames.
   If closed, run the full clip: `bash run_pond_closed.sh`
   (15–17 s/frame unloaded; hours under load — detached setsid + the
   runner's resume-safe chunks; watch disk quota + the RTMW track).
5. **Verify** (watch end to end — all 236 frames, 16 contact sheets):
   `python3 verify_pond_closed.py`
   Pass bars: closed at rest (f1868 vulva ≤50 px² vs old 1627), opens only
   where the action warrants it, labia visibly move/jiggle with thrust +
   breathing, heartbeat pulse visible, no flicker, no snaps, no T-pose,
   nothing cut off (min margin ≥50 px). Write the watch verdict into
   `verify-closed/verify.json` + a short VERIFY note. A stills-only check
   is a failed check.
6. **Land (stage only — parent pushes)**: copy into
   `~/workspace/repo-push-work/docs/labia-realism/`: the built blend
   (or a note with its path + SHA — 17 MB), the re-rendered mp4 + frames
   manifest, the updated preset files, this build dir's scripts + reports.
   Do NOT push or open a PR.
7. **Release the lock**: write FREE to HOLDER.txt when done.

## Design decisions recorded here (so the next agent does not re-decide)

- `PussyOpen` deltas = `PussySpread` deltas exactly (today's look saved).
- `LabiaMajoraBulge` = +2 mm normal push, default 1.0 — the shipped closed
  look is Basis + Bulge(1.0) + Close(1.0); the gate is measured on that
  combination, not on Basis alone.
- `pelvic_spread` is thigh-driven with a DEAD ZONE at the W1 thigh angle:
  the W1 legs-apart pose maps to ~0, wider spreads open it. Without the
  dead zone the W1 rest would re-open. Numbers come from the probe.
- `penetration` is a MANUAL prop (default 0): no penetrator bone exists in
  the W1 clip, so no fake penetrator drive was invented. The driver
  expression template for a penetrator bone is in the preset JSON's notes.
- Bake = OWN capture loop into an NLA strip, NOT `wiggle.bake`: the op
  swaps the active action to a new WiggleAction AND blends the last 20%
  of frames back toward the start for a seamless loop — both wrong here.
- Chest swell = 0.5% scale driver on the chest bone (if found); belly =
  existing `BellyInflate` key on the breathe driver. Full-body chest work
  belongs to the full-body program.
- Volume squash on hard contact goes through the existing Cloth + Surface
  Deform pipeline — that is the full-body program's piece, NOT built here.
- The old Wiggle 2 Ultimate (v3.2.0, Blender 4.0) does NOT simulate on
  Blender 5.2 (prior test: tip max diff 0.0 m). Values set ≠ sim running.
  The RTX fork (v2.4.0) is the pick BECAUSE it targets 5.x — and it still
  has to pass the proof test in step 2.
- The render script's old `apply_anatomy` keyed `spread vagina`=1.0 at
  every frame — part of the open look. The closed script keys 0.0.
