# W18C — SPEC C TOOL 1 BUILD REPORT (`corrective_keys`)

**Lane:** Spec C Tool 1 · **Date:** 2026-11-16 · **Status:** LANDED (PR #___ — filled on merge)
**Spec:** `docs/build-a-bitch/ceiling/w18/NATIVE-PACKS-CLEAN-ROOM-SPEC.md` §C (Tool 1 only)
**Proof model:** Adri (workhorse GLB) — knee (4 stages) + elbow (2 stages)
**Proof video:** `~/workspace/your_files/adri-knee-corrective-w18c-tool1-20261116.mp4`
(1280×640, 6.0 s, sha256 `70e0a7b8fed1da0539267167838481991c3035c76fdb7719c1567ff87160a75d`)

## D-MAP §7 — pulled in vs built ourselves

### Pulled in (with licence)
- **Blender 5.2.3** (GPL) — the platform: shape keys, drivers, Sculpt-mode
  concepts, glTF exporter (`export_morph`, relative keys only,
  `export_apply=False`). Nothing vendored; the add-on is original code
  that drives Blender's own systems.
- **Rigify** (GPL, ships with Blender) — Adri IS Rigify (727-joint control
  rig, 189 weighted). The tool poses Rigify DEF bones and reads their
  local rotations; it does not re-implement rigging.
- **Adri workhorse GLB** (`~/workspace/_three-bodies-20261109/glb/Adri.glb`,
  14,509,328 B) — the proof rig. Licence: not recorded in repo records
  (same as R6 §1). No model data is redistributed by this PR; the PR
  carries code + a driver manifest only.
- **`measure_glb.py`** (SquishyFX inventory lane, in-workspace) — used as
  the export cross-check (morph-target counts). Not vendored.

### Built ourselves — and why
- **`corrective_keys` add-on (original Python)** — no free tool does this
  job on our rigs: pose a joint → capture the deformed mesh as a relative
  shape key → auto-create its staged driver. The paid reference
  (Auto-Rig Pro, $50 Full / $25 Lite — methods reference only, never
  bought/downloaded/cracked) publicly does corrective shape keys with
  IK-FK chains plus a shape-key driver tool; this is our own
  implementation of that *capability* on Rigify + Blender's own systems.
- **Capture method (ours):** per-vertex inverse linear-blend skinning
  (`K = M⁻¹(F − t)`, `M = Σ wᵢRᵢ`) — the evaluated posed mesh is baked
  into a relative key so key=1 at the stage angle reproduces the captured
  shape exactly. Self-verified per capture (max residual **0.000478 mm**).
- **Staged driver shape (ours, from Spec B §B.2):** one driver per stage
  key, variable = joint local rotation (TRANSFORMS, LOCAL_SPACE), LINEAR
  F-curve between stage angles — only the two adjacent stages active at
  any angle; keyed-start (BioGearZ3D pattern) below which all stages are 0.
- **Ray-star cross-section metric (ours):** radial exit distances from
  the joint centre on the evaluated mesh — the proof overlay numbers.
- **Presets (ours, measured on Adri's rig):** the five Spec B categories
  as driver-shape templates only; the sculpted delta is always the
  artist's own.
- **JCM manifest (`jcm/v1`)** — one schema shared with Spec B; the
  Blender driver and the three.js runtime read the same table.

## Numbers (headless test, `test_corrective_toolkit_results.json` — 11/11 PASS)
- Capture residuals: max **0.000478 mm** all 6 keys (skinning model:
  normalised weights, model error 0.0004 mm).
- Knee driver ramp 0→120°: analytic agreement **0.0** max error at every
  5° sample; no popping (max step 0.3334/5°, = the steepest DESIGNED
  slope on the keyed-start→30° ramp).
- Elbow driver ramp: 45° → stage-45 = 1.0; 67° → 0.51/0.49; 90° →
  stage-90 = 1.0.
- Key effect at 90° knee: max vertex delta **7.67 mm**, 39 verts > 1 mm,
  69.7 mm from the knee centre (localised at the joint).
- Ray star, knee front (patella distance): rest **76.74 mm** → bent-muted
  **62.92 mm** (collapse −13.8 mm) → bent-live **70.17 mm** (restored
  **+7.25 mm**); lateral drift 0.15 mm (control: the push is directional).
  Same +7 mm restoration at 30° (+7.13), 60° (+6.94), 120° (+7.19).
- No-clobber: bone list identical (727); shape-key delta exactly `Basis`
  + the 6 new keys; pose deviation from pre-build ~0; GNM face /
  hook-fix v3 corr absent before and after (not in the workhorse GLB).
- GLB export: all 6 corrective keys present as morph targets
  (`export_morph=True`, `export_apply=False`); measure_glb cross-check
  108 = 6 targets × 18 primitives; 22,853 verts (source 22,852, +1 split
  vertex from the exporter — recorded, not gated).
- Bend signs measured on the rig (not assumed): knee −1, elbow −1,
  thigh +1 — all match the presets. Measured inter-bone bend per stage is
  recorded in the manifest (knee 27.5/57.3/87.3/117.2°, elbow 29.7/74.4°
  — the inter-bone angle runs below the driver rotation; the staged table
  is in driver-rotation degrees by design).
- Add-on install check: zip → install → enable → all 3 operators + panel
  registered (sandboxed HOME, zero side effects).

## Proof video — own-eyes verdict: PASS (as a TOOL proof)
`adri-knee-corrective-w18c-tool1-20261116.mp4` — Adri's left knee at
0/30/60/90/120°, side view, BEFORE (keys off) vs AFTER (keys on), with
the ray-star front/lateral numbers overlaid per angle. Frames checked:
90° pair (render stills + assembled-video frame at t=4.2 s).
What the eyes see: at 90° the BEFORE knee front is pinched/flattened
with a sharp crease; the AFTER knee front is fuller and rounder, the
silhouette extending ~7 mm further forward, the crease softer — visible
on direct side-by-side comparison, and the overlaid numbers agree
(62.92 → 70.17 mm, lateral 74.81 mm both sides).
Honest limit: the effect is modest because the sculpt is the **procedural
test stand-in** (≤8 mm front push), not a final anatomical corrective.
The tool is proven; the sculpt magnitude is the Spec B lane's job.

## Acceptance (Spec §C.5, Tool 1 items)
1. **Tool 1 round-trip (knee + elbow): PASS** — capture @90°, driver,
   bend 0→120° ramps per the staged table with no popping; all 6 keys in
   the exported GLB (verified with measure_glb.py + a stdlib GLB parse).
2. **No-clobber: PASS** — see numbers above.
3. **Proof video: PASS** — fresh video of the NEW tooling only, own-eyes
   verdict above. (No existing video remade.)

## Files landed (this PR)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/__init__.py`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/corrective_keys.py`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/presets.py`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/jcm_manifest.py`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/README.md`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/test_corrective_toolkit.py`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/test_corrective_toolkit_results.json`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/render_proof_video.py`
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/install_check.py`
- `docs/build-a-bitch/ceiling/w18/correctives/adri-jcm.json`
- `docs/build-a-bitch/ceiling/w18/W18C-REPORT.md` (this file)

## Remaining gaps (exact, not presented as done)
- **Real sculpt owed (Spec B lane):** the 6 keys carry the procedural
  test sculpt, labelled as such in the manifest. The Spec B build lane
  authors the real per-model anatomical sculpt (thigh/buttock, knee,
  elbow, neck, scapula) with this tool — the tool is the unblock, not the
  corrective set itself.
- **Tools 2 and 3 are separate later lanes** (joints-fans next per Spec
  C.6, then secondary-controllers). Not built here.
- **Kiriko / Megami roll-out** follows after their rig measurements land
  (Spec C.6); the presets validate bone names per rig at use time.
- **Live GLB driving** waits on the three.js runtime reading `adri-jcm.json`
  (morphTargetInfluences from joint angles) — the manifest is the contract;
  the runtime side is a follow-up.
- **Elbow measured bend runs below driver rotation** (45° driver →
  29.7° inter-bone) — hinge-axis tilt on the Rigify arm; recorded in the
  manifest, not hidden. The staged table is in driver-rotation degrees.
- **W1 stays CLOSED — NOT FOUND** (557-key source unrecovered); Tool 1
  authors NEW corrective keys on the workhorse rig and never needed it.

## Licence notes
- Auto-Rig Pro ($50/$25, Superhive — licence stated there only as
  "multiple licenses", unresolved): methods reference only. No ARP code,
  UI layout, Smart solver, preset rigs, Remap, X-Muscle, or
  secondary-controller layout was copied. The ARP licence question does
  not gate this build (Spec C §C.0).
- Ultimate Natural Bend Morphs ($29.95, proprietary DAZ store licence):
  the five categories + staged/keyed driver *ideas* only; all numbers are
  our own measurements.
- BioGearZ3D Riley pattern (proprietary RenderHub, $19.99): the
  per-character-JCM / keyed-shin *method* only.
- Blender 5.2 / Rigify: GPL. Adri model licence: not recorded in repo
  records — no model data is redistributed by this PR.
- Native topology is the floor: no decimation, proxy, or stripping
  anywhere in this lane.
