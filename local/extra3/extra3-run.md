# Extra-3 run — Mixamo + Yarn/Smart Objects + MediaPipe/VRM

Date: 2026-11-02. Scope, exactly as assigned: research + skeleton code
only, under `~/workspace/` only. No GitHub push, no paid clips/assets,
no third-party face service. (`~/workspace` is not a git repo in this
environment, and no push was attempted.)

Plain version: the lists and starter code for the three gap-fillers
are done and tested where code exists. Nothing is claimed to be
playing on a real character yet — that needs real clips, a real
camera, and a real model, which are listed as blocked/next steps
below, not faked as done.

## Verdicts

### A. Mixamo animation library — DONE (list + map + checklist) / BLOCKED (real clips)

- DONE: 27 clip TYPES in priority order (10 P0 life-sim, 7 P1
  social/dance, 10 P2 work/play), each mapped to primary jobs of the
  21 canonical bone jobs, plus a 12-step per-clip retarget checklist.
- DONE: Machine-readable map of all 21 jobs to Mixamo bone names
  (Spine+Spine1 -> spine, Spine2 -> chest, fingers follow Hand),
  with required-vs-optional jobs from the source maps.
- BLOCKED (user's step, not bypassed): downloading any clip. If
  Mixamo requires Adobe ID sign-in, the user signs in with their own
  account. No clip was downloaded, retargeted, or played on a model
  in this run, and no Mixamo price, licence, or download button was
  verified here — read Mixamo's terms at download time.
- Sources used (read, not copied as code): `physique-lab-universal-
  skeleton.json` (21 `standard_jobs`, Mixamo map) and
  `pullin-1to6/wh-canonical-map.json` (WH-Canonical-22, mixamo49 map,
  required_for_rig_check).

### B. Yarn Spinner dialogue + Smart Object life-sim — DONE (skeleton + tests) / PARTIAL (real runtimes)

- DONE: One short Yarn script (Start -> Talk / EatTogether /
  RestTogether -> End), Yarn ONLY — no Ink anywhere in Extra-3.
- DONE: One JS dialogue runner stub for the documented subset only
  (lines, options, `<<set>>`, `<<jump>>`, `<<if>>/<<else>>/<<endif>>`).
  It is NOT a full Yarn Spinner and must not be described as one.
- DONE: One Smart Object pattern — chair: find -> claim -> sit ->
  release, with release in `finally` so it always happens, including
  on failure. Wired to `finish-everything/life-sim/clock-needs.js`
  (needs only via `restore()`, so the 0..100 clamp stays in one place;
  dialogue variables reach needs only through the host mapping).
- PARTIAL (not done, named as future work): real Yarn Spinner runtime
  / editor / Unreal plugin, Unreal Smart Object subsystem, save/load
  (claimed chairs are in-memory only), and further Smart Objects
  (bed, desk, TV seat are copies of this pattern, not present here).

### C. MediaPipe Pose/Face + VRM capture — DONE (mapping + skeleton + tests) / BLOCKED (live capture)

- DONE: Mapping doc + JS skeleton: 33 pose landmarks -> all 21
  canonical bone jobs as segment directions (Y-up copy included,
  lengths explicitly NOT metres), 478 face landmarks' 52 blendshapes
  -> ARKit-52 sliders 1:1 by name with per-key clipping (clip 0..1,
  deadzones, jaw/mouth caps, smoothing), and VRM spring bones ->
  Physique Lab jiggle chains as STARTING values only.
- DONE: Privacy by design in the skeleton: on-device MediaPipe
  Landmarkers only, no cloud, no face upload, no third-party face
  service, no face recognition/identity, no face template stored.
- BLOCKED / future host steps: camera permission (user's step in the
  app), MediaPipe `.task` model files (user-fetched from MediaPipe's
  own distribution, none bundled or downloaded here), live camera
  host wiring, full joint rotations/IK from pose directions, neck /
  finger / toe refinement beyond the documented proxies, real VRM
  file import, and all tuning measurements (bounce frequency,
  damping, overshoot, settle +/-5% per the universal pipeline).
  Every frequency, damping, deadzone, cap, and smoothing number in C
  is a starting value until measured on a real model with a real camera.
- Correction found by testing (kept, not hidden): the first draft
  listed 53 face keys by adding `_neutral`. MediaPipe/ARKit output is
  52 keys with no neutral entry (neutral = all scores near 0), so
  `_neutral` was removed from code, doc, and test. The test now
  asserts exactly 52 unique keys.

## Evidence (commands run, outputs)

From `~/workspace/extra3/`:

```
$ node B-dialogue-chair.test.mjs
extra3 B: ALL TESTS PASSED — Yarn subset (3 choices, if/else), host needs mapping, chair claim/release incl. release-on-failure

$ node C-mediapipe.test.mjs
extra3 C: ALL TESTS PASSED — 21 pose jobs + unit dirs + Y-up flip + low-confidence flag, 52 sliders + clipping/deadzone/cap/smoothing, VRM spring -> jiggle starting values + clamps

$ node --check B-dialogue-runner.js && node --check B-smart-object-chair.js && node --check C-mediapipe-skeleton.js
syntax: all PASS

$ python3 -m json.tool A-mixamo-map.json
A json: valid
```

Two test failures on the first run were fixed in the code (not in
the tests to hide them): (1) double-release returned false after a
chair was already free — `release()` now returns success for an
already-free chair; (2) the 53-vs-52 face-key count above. Both
tests pass after the fixes, re-run as shown.

Re-run any time with:

```
cd ~/workspace/extra3
node B-dialogue-chair.test.mjs
node C-mediapipe.test.mjs
```

## Landing list (all outputs)

- `~/workspace/extra3/A-mixamo-clip-types.md` — 27 clip types, 21-job table, 12-step retarget checklist
- `~/workspace/extra3/A-mixamo-map.json` — machine-readable 21-job Mixamo map + clip types
- `~/workspace/extra3/B-dialogue.yarn` — one short Yarn script (Yarn only)
- `~/workspace/extra3/B-dialogue-runner.js` — Yarn runner stub (documented subset only)
- `~/workspace/extra3/B-smart-object-chair.js` — chair find -> claim -> sit -> release
- `~/workspace/extra3/B-dialogue-chair.test.mjs` — node tests for B (pass)
- `~/workspace/extra3/B-life-sim-wiring.md` — how B wires to clock-needs, failure rules, limits
- `~/workspace/extra3/C-mediapipe-vrm-mapping.md` — Pose/Face/VRM mapping doc + clipping notes + host steps
- `~/workspace/extra3/C-mediapipe-skeleton.js` — pose/face/VRM pure-function skeleton
- `~/workspace/extra3/C-mediapipe.test.mjs` — node tests for C (pass)
- `~/workspace/extra3-run.md` — this file

## What was NOT done (so nobody over-reads this run)

No Mixamo clips downloaded. No Yarn Spinner runtime installed. No
Unreal project touched. No camera opened. No MediaPipe model
downloaded. No VRM file imported. No model animated. No file pushed
to GitHub. No paid asset bought. No face data sent anywhere. No
credential collected or stored.
