# Motion Matching — TypeScript port of orangeduck/Motion-Matching

Runtime motion matching for the Physique Lab PWA, ported from the actual
orangeduck source. MIT licence — see the licence log at the bottom.

The original C++/Python source is ALREADY vendored in this repo by Lane
G (PULL-WORKING-COMPLETE, PR #298, merged 2026-11-22) at
`tools/motion-matching/` — byte-identical to upstream at pinned commit
`57b7250e0d34a4e456a34d47e24c2f05fdcc711e`, with its own licence log in
`tools/motion-matching/SOURCE.md`. This directory holds ONLY the
TypeScript port + proof; it does not re-vendor the source. (Lane G's
SOURCE.md names this exact follow-up: "port the matching query into
the PWA's animation layer in JS over OUR retargeted clip DB".)

## What this is

Daniel Holden's Learned Motion Matching demo, ported to dependency-free
TypeScript: a database of motion clips is turned into 27-dim feature
vectors per frame (foot positions/velocities, hip velocity, future
trajectory positions/directions); every frame the controller predicts
where the character wants to go, builds a query from the current pose
plus the predicted trajectory, searches the database for the closest
frame (two-level AABB acceleration), and blends into it with
inertialization — exact critically-damped springs, no crossfade pop.

## Files

| File | Source | What it does |
|---|---|---|
| `vec3-quat.ts` | `vec.h`, `quat.h`, `common.h` | vec3/quat math in Holden's convention (see note below) |
| `springs.ts` | `spring.h` | damper_exact, spring-damper exact, inertialize transition/update |
| `database.ts` | `database.h` | Database, FK (+velocity), 27-dim features, bounds, search |
| `controller.ts` | `controller.cpp` (runtime core) | simulation, trajectory prediction, query, search schedule, inertialized pose |
| `index.ts` | PWA seam (ours) | Build a Database from GLB AnimationClips; apply a pose to a Three.js rig |
| `proof-test.ts` | ours | 24 checks, runs with `node proof-test.ts` (node v24, no build step) |
| `tools/motion-matching/` (repo root) | orangeduck/Motion-Matching @ `57b7250e…` | Original C++/Python source + LICENSE + README, vendored whole by Lane G (PR #298); the port's source basis, verified byte-identical (blob SHAs match) |

## Proof (2026-11-22, node v24.22.1, this box)

`node proof-test.ts` → **ALL PROOF CHECKS PASSED** (24/24, exit 0):

- Synthetic 23-bone walking database: 480 frames, 2 gait ranges
  (1.2 m/s @ 1.0 Hz / 1.8 m/s @ 1.3 Hz), 27 features.
- Features finite, scales positive, normalized means ~0 (max 0.0000),
  AABB bounds contain every feature.
- Fresh search on a copied frame: best=100, cost 0.00e+0. Continuity:
  current frame wins its own query. Forward-trajectory query returns a
  valid frame (best=219).
- Springs: damper converges to goal (x=1.0000); decay spring → 2.8e-45;
  inertialized offset → 2.8e-45.
- Controller, 3 s full-forward stick: no NaN, rotations stay unit
  (min |q| = 1.0000), frame advances 0 → 421 (jumps to the faster gait,
  as designed — the 4 m/s desired speed matches the 1.8 m/s range better
  than the 1.2 m/s range), root moves +Z 5.31 m. Idle run stays finite.
- Wiring seam: a clip-shaped DB builds 120 frames, features finite,
  search finds its own frame at cost 0.00e+0.

Note on the 3 s controller cost (5787): the synthetic DB only has 1.2 /
1.8 m/s gaits while the desired speed is 4.0 m/s, so no frame matches
the trajectory well — the search still returns the closest frame. With
real clips (walk/run/sprint) the cost drops; the number is a property
of the test database, not the search.

## Wiring into the lab

```ts
import { createDatabaseFromClips, MIXAMO_BONE_MAP, createController, applyPoseToSkeleton } from './index.ts';

// clips: THREE.AnimationClip[] from the character GLB (e.g. the CMU
// 143_01 run clip + LAFAN1 walk/run). restPositions: bind-pose local
// offsets per orangeduck bone index (23 x [x,y,z]).
const db = createDatabaseFromClips(clips, MIXAMO_BONE_MAP, { fps: 60, restPositions });
const ctrl = createController(db, { fps: 60 });
// every frame:
const pose = ctrl.update(dt, { stickLeft, stickRight, strafe, cameraAzimuth });
applyPoseToSkeleton(pose, db.boneParents, boneObjects, rootObject);
```

`AnimStack` stays the layering system underneath: motion matching
selects WHAT plays, AnimStack composes HOW layers blend over the base.
The controller returns world-space pose; `poseToLocalRotations`
converts to local quats for the rig.

## Convention note (important)

Holden's quat code is NOT the standard conjugate convention:
`quat_inv(q) = (-w, x, y, z)` (negated conjugate) and `quat_mul(q, p)`
computes `p*q` in standard Hamilton order. So `q * inv(q) = -identity`
— the same rotation as identity (double cover). The port keeps this
convention EXACTLY, because every downstream formula (springs, FK,
inertialization) is written against it. Do not "fix" `qInv` to the
standard conjugate: the rotate round-trip test proves the behaviour is
correct as ported.

## What remains (precise list — not a gap, a scope boundary)

1. **Learned path** (`lmm.h` / `nnet.h` projector + decompressor +
   stepper, and the trained `.bin` weights): not ported. The weights
   are data, not source; four of them (`database.bin`, `features.bin`,
   `latent.bin`, `projector.bin`) are excluded from the repo by Lane G
   as regenerable (see `tools/motion-matching/SOURCE.md`). The
   non-learned search path ported here is the complete runtime
   Holden's demo falls back to (`lmm_enabled == false`).
2. **Contact locking / foot IK** (`contact_reset` / `contact_update` in
   controller.cpp): the database carries `contactStates` and exposes
   them, but no foot pinning runs yet. Needs the per-frame contact
   flags from a real clip build (generate_database.py output).
3. **Real clip database**: build a Database from the PWA's real clips
   (CMU 143_01 run + LAFAN1 walk/run/sprint/dance) with
   `createDatabaseFromClips` and verify the controller picks sensible
   frames on live stick input in the lab. The proof test uses synthetic
   data; the seam is proven, the real-data run is not yet.
4. **Live lab UI hookup**: a lab panel that mounts the controller on a
   loaded model (drive with joystick/keys, show current frame + cost).
   The module is ready; the panel is a follow-up lane.
5. **Demo shell**: raylib rendering, orbit camera, gamepad polling,
   obstacle editing — intentionally NOT ported; the PWA already has a
   renderer, camera and input.

## Licence log

- Source: https://github.com/orangeduck/Motion-Matching (public repo,
  default branch main). Licence: **MIT**. Pinned upstream commit
  `57b7250e0d34a4e456a34d47e24c2f05fdcc711e` — see
  `tools/motion-matching/SOURCE.md` (Lane G, PR #298) for the full
  vendoring record, file list, and byte-identity verification. The TS
  files in this directory are a port written for this repo; they carry
  the same MIT licence.
- Trained binaries (`resources/database.bin` 64 MB, `features.bin`,
  `latent.bin`, `projector.bin`) are NOT in the repo: Lane G excluded
  them as regenerable prebuilt data (see SOURCE.md), and the learned
  path that needs them is out of scope (item 1 above). The
  `character.bin` / `decompressor.bin` / `stepper.bin` /
  `simulation_*.bin` files ARE vendored at `tools/motion-matching/
  resources/` — the learned path additionally needs the four excluded
  files regenerated via `train_*.py` + `generate_database.py`.
- Related: the CMU mocap clip this database is built to consume
  (143_01 run) is CMU Graphics Lab Motion Capture Database material,
  retargeted per `docs/build-a-bitch/realism-stack/CMU-RETARGET-NOTE.md`.
