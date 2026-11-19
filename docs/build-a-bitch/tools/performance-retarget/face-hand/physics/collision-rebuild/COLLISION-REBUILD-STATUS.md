# Tongue collision rebuild — PARTIAL STAGE (assembly pending, solve incomplete)

Owner rejection of PR #152's collision verdict (2026-11-09 ~20:39 CST): the tongue
visibly intersects the lower teeth row + lower lip in the delivered plates — "there's
no collision." PR #152's metric tested tongue verts vs LIP hulls only (2D Y-Z hull +
1.5 mm margin); teeth never appeared in any collision code. This rebuild is the
true mesh-level hard contact: colliders = upper/lower teeth + upper/lower lip as 3D
obstacle surfaces, margin 0, all 391 frames must be 0 penetrating verts/depth.

## What is staged here (finished artifacts only)

- `gaze_report.json` — GAZE SECTION SOLVED (2026-11-10): worst iris-centroid error
  f344: 1.20 -> 1.075 mm; mean 0.715 -> 0.646 mm. Per-eye: RIGHT improves on worst
  frames (1.20 -> 0.88); LEFT already at its rig floor. `solve_gaze.py` + `gaze.py`
  + `gaze_solve.log`.
- `pass6_cache*.json` — 6/158 unique tongue frames solved (f165, f166, f244, f245,
  f293, f301). f165 FAIL (1/27, 3.36 mm); f166 FAIL (1/27, 2.83 mm); f293 near-miss
  PASS=false (0/1, 0.89 mm). Each frame cost ~10-50 min of compute — these caches
  are the preserved work, do not re-solve them (tiles re-solving cached frames is a
  known quirk, see the checkpoint).
- Solver sources (`src2/`): `pass6.py` (current, trimmed: max_iter 150, Phase B 200
  evals), `colliders.py`, `measure_collision.py`, `measure_core.py`, `metric2.py`,
  `metric_full.py`, `pass2.py`-`pass5.py`, `solve_cheek.py` (cheek solver; its
  report is missing — see below).
- Finish tooling (`fin/`): `land.sh`, `merge_caches.py`, `build_report.py`,
  `guardian.sh`, `monitor.sh`, `after_assembly.sh`, `extend_wait.sh`,
  `launch_tiles.sh`, `poll.sh`, `validate_kiriko.py`, `test_lip.py`.
- `CHECKPOINT-COLLISION-REBUILD.md` — the lane's full log (diagnosis, fixes,
  quirks, decisions).

## What is NOT done (owed — needs a successor-relaunch decision, do NOT restart here)

- 152/158 pass6 frames unsolved. Serial cost was ~26 h; the parallel-tile plan
  (8 disjoint shards, `PASS6_SHARD=n/k`, per-shard caches) is in the checkpoint.
  All 11 checkpoint pids (monitor/waiter/8 tiles/cheek) are dead (S4 verified);
  newest file Nov 16 16:59 UTC.
- `cheek_report.json` MISSING — the cheek solve (finger seats on inner cheek wall,
  cheek-wall + corner driven by finger pull) never ran to completion; its log-only
  evidence (cheek seats f100 0.37 / f160 0.49 / f180 0.37 mm) must be re-earned.
- Assembly gates unmet: 158 unique cached frames + gaze_report.json +
  cheek_report.json. When they fire: merge -> v5 verify -> regression -> plates
  (Adri f244/f300/f324 side-by-side + solos, Kiriko validation) -> own-eyes plate
  inspection -> `fin/land.sh` -> PR -> merge -> full readback. `PERFORMANCE-STANDARD.md`
  was staged in a lane clone that no longer exists on disk — it must be
  re-created at landing time if still wanted.
- The main program (PR #152, merge 1899bcc3, readback 32/32) already landed at
  `docs/build-a-bitch/tools/performance-retarget/face-hand/physics/`; this
  collision-rebuild is its follow-up, staged here as the preserved partial state.
