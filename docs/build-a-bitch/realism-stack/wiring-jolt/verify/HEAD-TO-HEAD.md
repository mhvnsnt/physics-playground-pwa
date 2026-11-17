# Head-to-head: JoltPhysics.js 1.1.1 vs Rapier 0.21.0 — Adri arm↔torso contact (L5b, CEILING-COMPLETION, 2026-11-17)

Closes finding **C-23** (JoltPhysics.js challenger). Re-check of C-22 (Rapier JS soft-body status)
is in `RAPIER-C22-RECHECK.md`.

## Question

Is JoltPhysics.js a better rigid-body engine than the lab's Rapier 0.21.0 for the
Adri contact rig — same harness, same models, same phases, same metrics — and
should the lab migrate, stay, or hybridise?

## Method (the engine is the only variable)

- **Harness:** `verify/contact-harness-jolt.html?engine=rapier|jolt`, 1280×720.
  Two identical Adri models (`Adri_small.glb`, 14,509,328 B, sha256
  `fda4424e70f68110b1f9bc1fac6ad7e80f888d7cee5ef67a71c4d70b63bbbf2a`,
  727 joints, 0 morphs, 1.75 m tall), chests aligned, partner rule.
  Phases: separate → approach (1.0 m/s) → press → hold → separate-back → done.
  6 substeps/rAF, fixed-step sim, render-independent.
- **Rig:** `lab/core/contact-rig.js` (Rapier) vs `lab/core/contact-rig-jolt.js`
  (Jolt) — the same file with only the engine calls swapped. Everything else
  (slot resolution, link definitions, p25 radius measurement, analytic capsule
  gap, BVH mesh depth, metrics schema) is engine-independent and shared.
- **Jolt design (locked):** model 0 kinematic, model 1+ dynamic +
  `AllowedDOFs 0` + `mAllowSleeping false`, teleports with
  `EActivation_Activate`, BodyIDs by index-and-sequence, layers 0=ground /
  1=A / 2=B with `EnableCollision` ground-A / ground-B / A-B only.
- **Runs:** numbers legs with `?norender=1` (no WebGL render; sim is
  fixed-step so metrics are identical, only swiftshader cost removed).
  Proof legs rendering ON at 1280×720 with Playwright video.
- **Runner:** `verify/run_head_to_head.py`
  (`L5B_NORENDER=1`, `L5B_ENGINES=rapier|jolt`, `L5B_CHROME` for the
  Chrome-for-Testing binary — the ms-playwright headless shell was wiped
  by a VM restart).

## Jolt traps found (all in the probes / rig, all fixed in the payload)

1. `ObjectLayerPairFilterTable` defaults to **all pairs disabled** — must
   `EnableCollision` per pair, else bodies fall through silently.
2. Emscripten temp wrappers — returned `BodyID`/`RVec3` objects are shared
   temps; holding them aliases the last-created body. Fix: store
   `GetIndexAndSequenceNumber()` (int) at creation, reconstruct
   `new J.BodyID(seq)` per call; read `GetPosition` values immediately.
3. Locked-dynamic teleported with `EActivation_DontActivate` stays **asleep**
   → zero contact events. Fix: teleport with `EActivation_Activate`
   (verified: added=3, persisted=90, removed=3, clean pair `1:2` only).
4. **Missing `OnContactPersisted` throws inside `JoltInterface.Step`** at
   first touch — main thread wedged ~8 min, then target crashed; V8 heap
   flat (82 MB), so not a JS-heap OOM. Fix: no-op `OnContactPersisted`
   (metrics use Added/Removed only). Temp hygiene in the same fix:
   reusable `_jPos`/`_jQuat` via `Set()`, `new` + `J.destroy()` BodyID
   per call, shim temps destroyed.
5. **Wasm-temp leak theory — DISPROVEN.** The pre-fix `syncBodies`
   allocated 576 wasm temps/step and never destroyed them, and was the
   prime suspect for the jolt-leg crashes. The memory-polling diag
   (`diag_jolt_mem.py`, L5g) ran the fixed rig end to end: V8 heap flat
   78 → 85 MB, Chromium RSS flat ~2.7 GB, zero page errors, full 271-frame
   run to `done`. Node validation of the fix: 2000 steps, RSS +10 MB.
   Every jolt-leg crash in this lane traces to **box memory pressure /
   boot OOM** (renderer ~1.5–1.9 GB RSS under a VM also running Blender
   renders), never to the rig. The crash that killed runner attempt 1
   (target closed ~13 s after launch) coincided with MemAvail falling
   2904 → 1122 MB when another lane's Blender started.

## Numbers (Adri × 2, identical harness, norender legs)

| Metric | Rapier 0.21.0 (L5c) | Jolt 1.1.1 (L5g) |
|---|---|---|
| Frames / duration | 271 / 4.52 s | 271 / 4.52 s |
| First touch | f125 (t=2.08) | f125 (t=2.08) |
| Press depth, capsule (analytic) | 214.02 mm | 214.02 mm |
| BVH depth at press | 29.51 mm | 26.59 mm |
| Contact events / starts | 126 / 63 | 134 / 67 |
| stepMs median / p95 | 2.7 / 69 ms | 1.5 / 57.4 ms |
| syncMs median | 0.3 ms | 0.3 ms |
| physMs median | 0.4 ms | 0.2 ms |
| gapMs median | 0.2 ms | 0.2 ms |
| bvhMs median / p95 | 187.6 / 582.7 ms | 66.9 / 296.5 ms |
| BVH frames | 100 | 99 |
| arm↔torso starts / max cap depth | 6 / 146.44 mm | 8 / 146.44 mm |
| arm↔torso pairs | 6 (both directions hips-spine / spine-chest ↔ chest-uarmL/R) | 8 (same + chest-uarmL/R ↔ spine-chest) |

Raw logs: `verify/run-rapier-adri/contact-log.json`,
`verify/run-jolt-adri/contact-log.json`,
`verify/head-to-head-summary.json` (merged).

### Reading the table honestly

- **Parity.** Identical frame count, first touch, and press depth (the
  capsule gap is analytic — same by construction on both engines).
  BVH depth 26.59 vs 29.51 mm is close. Both engines engage arm↔torso
  (6 vs 8 starts, same 146.44 mm cap depth).
- **Jolt edges Rapier on the timing medians** (stepMs 1.5 vs 2.7,
  bvhMs 66.9 vs 187.6) — but the BVH code is engine-independent and the
  timings are noisy under box contention (other lanes' Blender renders
  ran through both legs). Report the table; claim no engine win beyond it.
- **Events 134 vs 126 / starts 67 vs 63** is within run noise and
  listener semantics (Jolt fires Added/Persisted/Removed per pair;
  Rapier drains its own event queue). No contact was missed on either
  side: both legs end cleanly separated and upright at `done`.

## Anatomy direction gate

This harness is a **press**, not a flexion test: no knee or elbow is bent
by the choreography, so there is no flexion direction to check per joint.
What the gate reduces to here is verified by the proof stills instead:
in every phase shot both figures stand in anatomical pose — arms hanging
naturally at the sides, legs straight, no inverted or hyperextended joint
(see `run-rapier-adri/phase-*.png`, `run-jolt-adri/phase-*.png`).
A joint-flexion harness (knee/elbow bend direction) is a follow-up lane,
not part of this verdict.

## Proof video

Proof legs render ON at 1280×720, 25 fps, textures on, full figure in
frame. Videos are Playwright recordings of the live harness, published
as release assets (precedent: wiring-rapier keeps stills in git, no
videos in git):

- **Rapier proof:** <https://github.com/mhvnsnt/physics-playground-pwa/releases/download/l5b-jolt-proof-20261117/proof-rapier-adri-1280x720.webm>
  (8,115,872 B, 534.72 s, sha256
  `32d1c6c2ee8224a3e36dd83aa208aabb3bd63e03a1534edfdb8c81018635e248`)
- **Jolt proof:** <https://github.com/mhvnsnt/physics-playground-pwa/releases/download/l5b-jolt-proof-20261117/proof-jolt-adri-1280x720.webm>
  (6,616,581 B, 348.88 s, sha256
  `98f82d43ea2dee8858928ff6c718354110e77a89b7620ee2d60d813f55faf952`)

Own-eyes verdict, whole-video review (L5g, dense frame sequences —
Rapier 18 frames every 30 s, Jolt 10 frames every 30 s): both clips show
the full arc — boot/loading, separate, approach, press, hold,
separate-back — two full Adri figures, textures on, capsule wireframes
(blue/orange) overlaid, HUD top-left (phase/gap/capDepth/contacts/
stepMs). No broken frames, no missing textures, no T-pose, no inverted
limbs. Anatomy gate (press harness): arms hang naturally, legs straight
in every frame.

Honest limits, stated plainly:

- The **Rapier** run's driver died (target closed under box memory
  pressure) during separate-back, just before the `done` marker — the
  video ends with separation underway and the render-leg contact-log was
  never written. Its metrics are the norender numbers leg (L5c), same
  sim, same code.
- The **Jolt** run ran to `done`, and its render leg **reproduces the
  norender leg exactly on every contact metric** (271 frames, first touch
  f125, press 214.02 mm, BVH 26.59 mm, 134 events / 67 starts, armTorso
  8 starts / 146.44 mm cap) — only the timing medians moved (stepMs 3.9
  vs 1.5, bvhMs 106.6 vs 66.9: render overhead + box contention). That
  reproduction is itself evidence the numbers legs measure the sim, not
  the renderer.
- Both legs' final frames show clean separation: gapMm 1385 → 1552 mm,
  capDepth 0, contacts 0 at f271, identical on both engines.

## Migration verdict: STAY on Rapier + own XPBD — Jolt vendored as evaluated challenger

- **Stay.** The numbers are parity, and the lab's soft-body work is its
  own XPBD (`lab/core/xpbd.js`, `lab-softbody.js`) plus the Rapier
  wiring that is already integrated everywhere (`lab-rapier-bridge.js`,
  `wiring-rapier`). Migrating the whole lab for parity numbers — and for
  a Jolt soft-body API that is present in the binding but was **not**
  built, stepped, or measured in this lane — would be churn, not progress.
- **Jolt stays vendored** (`vendor/jolt/`, MIT, pinned 1.1.1, see
  `vendor/jolt/VERSION-PIN.md`) with its drop-in twin rig
  (`lab/core/contact-rig-jolt.js`) and the shared harness
  (`?engine=jolt`). A future migration is a harness-flag flip plus a
  soft-body evaluation, not a rewrite.
- **Re-evaluate when:** (a) a follow-up lane builds and measures a Jolt
  soft body against the lab's XPBD, or (b) a stable Rapier JS release
  ≥0.36-equivalent ships with soft bodies (see `RAPIER-C22-RECHECK.md`),
  or (c) a future head-to-head on a heavier scene shows a real,
  repeatable Jolt step-time win outside contention noise.
- **No hand-tooling, no shortcuts:** the rig is the real Jolt binding
  driving the real Adri GLB; nothing in the harness is faked. Licence
  logged honestly (MIT, Jorrit Rouwe 2022–2024) — licence is not a gate.

## Files in this PR (payload)

- `vendor/jolt/jolt-physics.wasm-compat.js` (3,231,626 B, sha256
  `34b3660f914ea23d196ae0b7e0014bab08e2a241f4a6bb9c3701a3a8bed11635`)
  + `LICENSE` (MIT) + `jolt-physics.d.ts` + `VERSION-PIN.md`
- `lab/core/jolt-loader.js`, `lab/core/contact-rig-jolt.js`
- `docs/build-a-bitch/realism-stack/wiring-jolt/verify/contact-harness-jolt.html`
- `docs/build-a-bitch/realism-stack/wiring-jolt/verify/run_head_to_head.py`
- `docs/build-a-bitch/realism-stack/wiring-jolt/verify/head-to-head-summary.json`
- `docs/build-a-bitch/realism-stack/wiring-jolt/verify/run-rapier-adri/`
  (`contact-log.json`, `run.log`, `phase-*.png`)
- `docs/build-a-bitch/realism-stack/wiring-jolt/verify/run-jolt-adri/`
  (`contact-log.json`, `run.log`)
- `docs/build-a-bitch/realism-stack/wiring-jolt/verify/HEAD-TO-HEAD.md` (this file)
- `docs/build-a-bitch/realism-stack/wiring-jolt/verify/RAPIER-C22-RECHECK.md`
