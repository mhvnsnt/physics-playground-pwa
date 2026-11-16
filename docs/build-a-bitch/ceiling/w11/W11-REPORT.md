# W11 — LAFAN1 retarget onto Adri (CEILING Phase 3)

**Lane:** W11 · **Date:** 2026-11-16 · **Workdir:** `~/workspace/_ceiling-100-20261116/build/w11-lafan1-adri/`
**Target:** `mhvnsnt/physics-playground-pwa` · **Status:** LANDED (PR number filled on merge — see footer)

## Licence — READ FIRST

**LAFAN1 is CC BY-NC-ND 4.0** (Ubisoft La Forge Animation Dataset, SIGGRAPH 2020,
Harvey et al.). Use here is **internal motion-matching DB / proof ONLY**. These
clips are NOT shipped commercial content. Any commercial use needs an owner
decision first (NC-ND forbids commercial use and derivatives as shipped).
Adri model licence: NOT RECORDED in repo records — this lane redistributes no
model bytes in the PR (GLBs held at the workdir, same as PR #195's held Megami
GLBs); the PR carries the report + metrics only.

## What was done (extends PR #195, does not redo it)

PR #195 wired the same 4 LAFAN1 clips onto Kiriko Genesis 8 + Megami Mixamo
(zero filtering, gait FFT identical). W11 runs the **same 4 clips** onto **Adri**
(workhorse GLB `_three-bodies-20261109/glb/Adri.glb`, 727-joint Rigify,
22,852 verts, 0 morphs) through the **W5 gated pipeline** (PR #203,
`docs/build-a-bitch/tools/mocap-cleanup/`), with the W6 hands rule (PR #207):
**no invented fingers** — LAFAN1 is a 22-joint skeleton with no finger data, so
Adri's DEF finger bones ship STILL in these clips. Real finger joints exist
only where a take carries hand data.

| Clip | Source BVH window | Duration | Source root speed |
|---|---|---|---|
| LAFAN1_walk1 | walk1_subject1 f6030–6209 | 6.0 s | 1.01 m/s |
| LAFAN1_run1 | run1_subject2 f3390–3569 | 6.0 s | 2.53 m/s |
| LAFAN1_sprint1 | sprint1_subject2 f2235–2324 | 3.0 s | 4.92 m/s |
| LAFAN1_dance1 | dance1_subject1 f1770–1949 | 6.0 s | 1.07 m/s |

Windows are PR #195's, reused verbatim (trimmed BVHs copied from
`wiring-lafan1/clips/`, not re-picked). Source Mixamo GLBs reused from
`wiring-lafan1/out/LAFAN1_*_mixamo.glb` (STUDY_v5_bvh, 22 joints) — not
re-exported.

## Pulled in vs built ourselves (D-MAP §7 format)

**Pulled in (licence logged):**
- LAFAN1 (CC BY-NC-ND 4.0) — the 4 clips, already in-repo via PR #195.
- W5 gated pipeline (PR #203, our own code on main): `bvh_glb_adapter.py`,
  `pop_repair.py`, `cleanup_pipeline.py` (One Euro on quaternions + fused
  contact-aware ankle filter), `jitter_metrics.py`, `retarget_noamp.py`.
- three.js r147 viewer + meshopt decoder (MIT, from main) for the mesh renders.

**Built ourselves (this lane, original code, workdir only — not PR payload):**
- `measure_adri.py` / `swing_skate.py` / `delta_check.py` — GLB measurement:
  clip/channel audit, gait FFT, per-frame world-delta check, foot-derived
  drive speeds, ankle-height audit.
- `stickfig_adri.py` (adapted from PR #195's `verify/stickfig.py` for the Adri
  target), `footheight.py` (PIL foot-height curves — matplotlib is broken in
  this sandbox, numpy 1.x vs 2.x), `shoot_adri.py` (adapted from PR #195's
  `verify/shoot.py`), `make_video.py` (proof-video composer).

**Why built:** the W5 pipeline has no JSON→GLB bake-back and no per-frame
world-delta checker — both gaps are recorded below, not hidden. Nothing was
bought, nothing paid, nothing cracked. Paid tools are methods reference only.

## W5 gate (run on all 4 clips, before retarget)

`bvh_glb_adapter.py` BVH → body-solve JSON → `cleanup_pipeline.py`
(pop repair BEFORE filtering, mandatory order) → metrics + gate.

| Clip | Skate raw → cleaned (m/s, L/R) | Head jerk raw → cleaned | Wrist p95 raw → cleaned (mm) | Root amplitude |
|---|---|---|---|---|
| walk1 | 0.045/0.048 → 0.0/0.0 | 3,787 → 978 | 61.2/55.5 → 61.6/55.6 | 0.9997 |
| run1 | 0.081/0.067 → 0.0/0.0 | 19,875 → 2,821 | 128.5/151.6 → 128.9/151.6 | 1.0056 |
| sprint1 | null/null (flight phase) | 15,769 → 3,237 | 262.4/315.9 → unchanged | 0.9952 |
| dance1 | 0.039/0.034 → 0.0/0.0 | 25,811 → 4,338 | 137.6/151.8 → 137.9/152.0 | 0.9950 |

Pop repair ran first on all 4 (flagged: walk 69/70 frames wrist L/R, run 52/32,
sprint 3/3, dance 28/30; pelvis/chest 0; dance head 2 — all Hermite-bridged
≤12f, no long gaps). Before/after wrist p95 moves ≤0.4 mm on every clip:
**no teleports were present**; the flagged frames were genuine swing and the
repair is a no-op in effect. Sprint skate is null raw and cleaned (2–3%
plant — flight phase, same as PR #195).

**Gate overall: pass:false SOLELY on the wrist-p95 hook bar** (free-swinging
clips, genuine 55–316 mm/frame swing) + sprint skate null. Skate + amplitude
checks all pass. Same honest-gate framing as W5 PROOF.md §3 — not fudged.
The hook bar (≤~18 mm) is a held-hand-plant bar; it does not apply to a
free-swinging run/sprint/dance arm.

## Retarget (W5 `retarget_noamp.py` — the default retargeter)

- **Mapped 20/20 ORDER bones** on Adri's Rigify DEF rig:
  hips→`hips`, spine1→`DEF-spine.001`, spine2→`DEF-spine.002`,
  chest→`DEF-spine.003`, neck→`DEF-spine.004`, head→`DEF-spine.006`,
  shoulder/upperarm/forearm/hand/thigh/shin/foot .L/.R → the matching
  `DEF-*` bones. **20 channels, 0 secondaries** on all 4 clips. No AMP code
  path exists in the tool — AMP cannot be re-enabled by a flag.
- Pre-existing `AUTHORED_idle_60` (2,183 ch) carried over in every output;
  the LAFAN1 clip is `animations[0]`. 0 morphs in = 0 morphs out (W1 still
  blocked — nothing invented).
- Native topology is the floor: mesh, materials, textures, rig untouched —
  only the animation was added.

## Proof — numbers

- **Gait FFT identical source vs Adri on all 4 clips** (FFT of L–R
  foot-height difference): walk **0.66 Hz**, run **1.33 Hz**, sprint
  **1.98 Hz**, dance **0.99 Hz** — the same numbers PR #195 measured on
  Kiriko + Megami.
- **Per-frame world-delta check (the AMP check): max 0.042°** on every clip,
  every mapped bone. It is a CONSTANT offset (max == mean, identical every
  frame) on the spine/leg chain; arms/head read 0.000°. That is a rest-pose
  alignment residual, not motion error — the motion itself is identical.
  (Local-excursion ratios are NOT 1.0 on spine1/shoulder/upperarm/thigh —
  up to 24× — because Adri's Rigify A-pose rest orientations differ from
  Mixamo's T-pose rest; the retargeter's A-alignment exists precisely to
  absorb that. World space is what the eye sees, and world space matches.)
- **Durations exact:** 6.000 s (walk/run/dance), 3.000 s (sprint);
  three.js reports 6.00006 / 3.00003 s. 20 moving skin joints per clip.
- **Foot-derived drive speeds** (in-place retarget — drive the character at
  these, NOT source root speeds, or feet slide): walk **0.97 / 1.04**,
  run **1.84 / 1.70**, sprint **4.02 / 4.37**, dance **1.37 / 1.45 m/s**
  (L/R). Source root speeds for comparison: 1.01 / 2.53 / 4.92 m/s.
- **Ankle min height (measured, not hidden):** Adri's ankle rides ~3 cm
  higher at stance bottom in run (0.128 vs 0.095 m) — in-place limb-length
  effect; walk matches within 5 mm (0.099 vs 0.104 m).
- **True foot skate (source, root motion on):** walk 0.045/0.048, run
  0.081/0.067, dance 0.039/0.034 m/s — at the cleaned level (stack band
  0.035/0.047; raw-tracker band 0.10–0.50). Sprint unmeasurable (flight).

## Proof — own-eyes verdict (read by me, 2026-11-16)

**ALL 4 CLIPS PASS. Walk reads as walk, run as run, sprint as sprint,
dance as dance — on Adri. No T-pose, no frozen clip, no detached limb,
no torn shoulder, no robotic timing seen in any sheet.**

Evidence (all in the workdir `verify/`):
1. **Stick-figure sheets** (`LAFAN1_*_Adri_stick.png`, 4 sheets): source
   (blue) vs Adri (red) side by side at 0/25/50/75/99%, sagittal + frontal.
   Every Adri pose phase-matches its source at the same fraction.
   - WALK: upright, alternating steps, arms hanging with slight swing.
     Same phase-aliasing caveat as PR #195 (5 samples 1.5 s apart land near
     the same gait phase) — the foot-height curves are the stepping proof.
   - RUN: alternating leg drive, knee lift, arm counter-swing, forward lean.
   - SPRINT: deeper lean, full rear-leg extension, hard arm pump — visibly
     faster/more aggressive than run.
   - DANCE: non-locomotor — bent torso, arms wide (t=75%), leg kicked out
     (t=99%), torso twists.
2. **three.js mesh sheets** (`LAFAN1_*_Adri.png`, 4 sheets): the repo's own
   three r147 viewer, full mesh — clean deformation in every frame. (Unlike
   PR #195's Megami sheets, Adri's rendered fine here: 22,852 verts vs
   Megami's 311k tris.)
3. **Foot-height curves** (`LAFAN1_*_Adri_footheight.png`, 4): alternating
   L/R swings, regular period, stance flats; source and Adri curves overlap
   closely. FFT peaks identical (above).
4. **Proof video** (`~/workspace/your_files/adri-lafan1-w11-sbs-20261116.mp4`,
   1280×720, 27.97 s, 607,617 B, sha256
   `99aa4461b3ef8bad18774402f6860e85d3a9235faa1d5bacff932f2ad134e55c`):
   title + per clip (stick sheet → mesh sheet → foot-height curve) + verdict
   card. Own-eyes checked on extracted frames (title, walk mesh, dance
   foot-height, verdict — text fits, no truncation; two caption fixes were
   made and re-verified during the build).
5. **Framing limits (named plainly):** the three.js camera sits far (figure
   small in frame — same as PR #195); the run/sprint/dance subjects TURN
   during the take (hips world excursion ~178°), so in the in-place retarget
   the body rotates on the spot and some sampled frames catch it edge-on.
   That is faithful to the source (world-delta 0.042°), not a retarget
   defect — but it means the mesh sheets read best as a sequence, not as
   single frames.

## Staged GLBs (held at workdir — NOT in the PR)

Following PR #195's pattern for its held Megami GLBs (18.6 MB each, held;
Kiriko 5.5 MB each went in the PR): Adri GLBs are ~14.6 MB each, so they are
**held at the workdir, not in the PR**. Pull-back: the PR's report + metrics
name them by sha256; the files live at
`~/workspace/_ceiling-100-20261116/build/w11-lafan1-adri/out/`.

| File | Bytes | sha256 (first 16) |
|---|---|---|
| LAFAN1_walk1_Adri.glb | 14,573,604 | 1efda11592239235… |
| LAFAN1_run1_Adri.glb | 14,573,604 | ab4230369831b97b… |
| LAFAN1_sprint1_Adri.glb | 14,544,428 | b4db1fb61a013a92… |
| LAFAN1_dance1_Adri.glb | 14,573,608 | 35c7b43e95bfba6b… |

Full hashes in `w11-metrics.json` (workdir; same file staged in the PR).

## Gaps / things NOT done (exact, not presented as done)

1. **Cleaned JSON is not baked back into a GLB.** The W5 pipeline cleans
   body-solve JSON; the retarget consumes the source GLB. No JSON→GLB writer
   exists. W11 follows W5's own precedent (its LAFAN1 smoke test retargeted
   the raw source GLB after the gate showed the clip already at cleaned
   level). If a future clip measures dirty, the pipeline needs a bake-back
   stage — that is a W5 follow-up, not this lane.
2. **Fingers ship still** (above). First real finger data on a LAFAN1 clip
   needs a take that carries hand data (W6 MediaPipe Hands) — out of scope.
3. **Ankle rides ~3 cm high at stance bottom in run** (above) — in-place
   limb-length effect; a runtime foot-plant pass would close it, not this lane.
4. **No Megami/Kiriko re-run** — PR #195's clips stand; W11 extends them to
   Adri only, per the brief. No existing video was remade.
5. **W1 still blocked** (Adri blend not found, closed 2026-11-16): 0 morphs
   in the served Adri GLB, so no face work rides on these clips.

## Files

- PR payload: `docs/build-a-bitch/ceiling/w11/W11-REPORT.md` (this file),
  `docs/build-a-bitch/ceiling/w11/w11-metrics.json`.
- Workdir: gate JSONs (`gate/*.bodysolve.json`, `*.cleaned.json`,
  `*.cleaned.json.metrics.json`), outputs (`out/LAFAN1_*_Adri.glb`),
  verification (`verify/` — stick sheets, mesh sheets, foot-height curves,
  `shoot_results.json`), scripts (`measure_adri.py`, `swing_skate.py`,
  `delta_check.py`, `stickfig_adri.py`, `footheight.py`, `shoot_adri.py`,
  `make_video.py`), W5 modules (`w5/` — copies from main at PR #203).
- Proof video: `~/workspace/your_files/adri-lafan1-w11-sbs-20261116.mp4`.

## Laws honored

- LICENCE: CC BY-NC-ND 4.0 logged above; internal proof only.
- NO-DOWNGRADE / TOPOLOGY-FLOOR: native Rigify rig + topology, nothing
  decimated/proxied/stripped. Only animation channels added.
- REAL-SOURCE-ONLY: real BVH in, real GLB clips out; no AMP, no procedural
  secondaries (0), no invented fingers.
- CHECKPOINT-AND-SAVE: checkpoint updated after every step; outputs staged
  at the workdir as they landed.

---
- PR #213 — branch `w11-lafan1-adri-20261116`, merged 2026-11-16T21:40:44Z, merge commit 114b7a7d8ca4c4a59ddc0ec8234b434cd4d84669.
