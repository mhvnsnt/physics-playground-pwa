# Wiring Rapier — body-body contact (realism stack lane 12)

Two skinned models, real Rapier contact events, analytic capsule depth,
and a three-mesh-bvh mesh-truth layer that reports genuine mesh
penetration. This is the contact system the realism stack builds on:
bodies that touch and bounce off instead of phasing through each other
(owner ceiling-program defect 3: full-body collision).

## What landed

| File | What it is |
|---|---|
| `lab/core/contact-rig.js` | Bone→capsule rig: resolves any humanoid rig (HumanoidCore first, ragdoll regexes fallback), measures capsule radii from the model's own skinned verts in world space, builds one Rapier body per link, teleports bodies from the bones each frame. |
| `lab/core/contact-bvh.js` | Mesh-truth layer: per-region CPU skinning snapshots + three-mesh-bvh 0.7.8, closest-point penetration depth + contact point cloud for the capsule-active region pairs only. |
| `lab/lab-contact.js` | Two-model contact lab host: loads a pair, plays idles, steps the rig, exposes frame metrics + HUD. |
| `vendor/three-mesh-bvh/` | three-mesh-bvh 0.7.8 (MIT) — pinned: 0.9.18 fails at load on three r147; 0.7.8's MeshBVH + shapecast + refit + closestPointToPoint subset is verified working on r147. |
| `docs/build-a-bitch/realism-stack/wiring-rapier/verify/` | Headless-Chromium verify harness + probes + every run's log, contact-log.json and phase screenshots (runs 3–9). |

Nothing on main is modified — every file above is new. Rapier itself
(`@dimforge/rapier3d-compat` 0.21.0, Apache-2.0) was already vendored
on main under `vendor/rapier/`; it is not re-vendored here.

## Design (verified by probes, not guessed)

- **Model 0 = kinematicPositionBased; models 1+ = DYNAMIC with
  translations + rotations locked, gravity scale 0, teleported each
  frame from the bones** (`setTranslation` / `setRotation`).
  Kinematic-kinematic pairs emit NOTHING in rapier 0.21.0, so
  cross-model pairs need a dynamic body to emit real contact events.
- **Capsule depth does NOT come from `contactPair`** (dead in this
  build) — it comes from analytic capsule-capsule overlap plus BVH
  mesh depth.
- **`R.ActiveEvents` has NO `CONTACT_EVENTS` in 0.21.0** — it is
  `COLLISION_EVENTS`. `EventQueue` has no `drainIntersectionEvents`.
- **Radii are measured, not guessed**: verts skinned to the segment's
  own two bones, first-shell-gap / 25th-percentile estimator over the
  [0.02, 0.25] m band (the limb's own surface is the innermost shell;
  contaminants are always farther out). Clamp [0.03, 0.22] m.
- **Topology floor**: colliders are an overlay. Mesh, rig and topology
  are untouched — no decimation, no proxy meshes. BVH regions are
  subsets of the native verts/index, grouped by dominant skinning bone.

## Verify evidence (headless Chromium, 2 real GLBs from main)

Harness: `verify/contact-harness.html` + `verify/run_contact.py`
(Playwright, swiftshader, 480×270, 6 substeps/rAF, approach 1.0 m/s).
Phase cycle: approach → first touch → press → hold → separate-back →
done. Full per-frame logs in `verify/runN/contact-log.json`.

| Run | Pair | Press (capsule) | BVH depth | Events | Notes |
|---|---|---|---|---|---|
| 3 | businessman + knight | 60.36 mm | 0 | 6 (3 starts) | Locked-dynamic design works. BVH snapshot bug found + fixed (r147 `boneTransform` needs the vertex preloaded; `new (BVH().MeshBVH)`). |
| 4 | businessman + knight | 60.36 mm | 0 | 6 | BVH fixed: 81/81 contact frames, first touch f106. Capsule contact is a false positive — meshes never overlap. |
| 5 | businessman + knight | 64.81 mm | 0 | 4 (2 starts) | p25 estimator: radii symmetric. Active-only snapshots: bvhMs 17.5 → 9.2 ms. |
| 6 | businessman + UAL | 58.92 mm | 0 | 2 (1 start) | UAL rigs 16/16, radii sane. Still shin-first. bvhMs 2.3 ms. |
| 7 | businessman + UAL | 149.54 mm | 0 | 8 (4 starts) | Press to 120 mm. Still 0 — pair probe proved why (below). |
| 8 | businessman × 2 | 212.63 mm | **0** | 94 (47 starts) | Full-body contact, figures visibly fused — BVH still 0. **The BVH itself was broken** (below). |
| 9 | businessman × 2 | 212.63 mm | **26.45 mm** | 94 (47 starts) | **BVH depth works.** 73 frames > 0, max 29.93 mm, patch clouds 66–220 verts. Full cycle + clean separation. |

Run 9 (the proof): first touch f99 (t=1.65), hold f160–228 with
bvhDepth 29.45 / 24.38 / 29.7 / 25.9 mm across hold frames, done f282
(gap 1185.63 mm, contacts 0 — both figures standing apart, upright).
stepMs median 1.0 ms; bvhMs median 17.0 ms, p95 85.9 ms.

### The two wrong partners (probes in `verify/probe-*.html`)

- **KayKit knight is a chibi** (runs 3–5): skeleton 0.27–0.87 m
  under a 2.467 m bounding box inflated by the giant head/helmet
  meshes (head mesh 0.85–1.63 m). Its torso capsules sit at the
  businessman's shin height — shin-vs-torso "contact" is a scale
  artifact, and BVH depth 0 was correct there (meshes genuinely
  don't overlap).
- **UAL mannequin has the wrong proportions** (runs 6–7): chest bone
  y=1.081 vs businessman 1.264 — torso 0.18 m shorter (hips→chest
  0.251 vs 0.457), neck 0.301 m vs 0.126. The shin pair wins the
  race by ~124 mm of radius sum and the press stops on it long
  before the torsos meet. Also found: a bare `/idle/i` pick takes
  UAL's `Crouch_Idle_Loop` (it sorts before `Idle_Loop`) and
  crouches the model — the idle preference now names `Idle_Loop`
  explicitly.
- **Partner rule for torso-first contact: the pair must be
  proportion-matched** (chest heights aligned). Identical partners
  are the clean system test; mixed-proportion pairs need the
  chest-height alignment handled, not assumed.

### The BVH bug (run 8 → run 9)

`closestPointToPoint` in three-mesh-bvh 0.7.8 returns a **result
object `{ point, distance, faceIndex }`** — it does not write the
closest point into the passed Vector3. `directionDepth` passed `q`
as the target and measured `p.distanceTo(q)` with `q` still
(0,0,0): every vert measured ~1–1.7 m from the origin, over the
30 mm contact threshold, so the function returned depth 0 / inside 0
on **every frame of runs 3–8**. The step-2b probe had verified
shapecast/refit, never this call shape. Fix: take `hit.point` and
`hit.distance` from the returned object. Run 9 proves it.

## Known limits (honest, not papered over)

- **BVH depth saturates at ~30 mm** — `CONTACT_THRESHOLD_M` by
  design. It is a near-surface penetration measure ("at least 30 mm
  deep" when saturated), not an unbounded depth.
- **Fat limb-end capsules**: `shin→foot` (foot extends forward of the
  ankle) and `chest→uarm` (shoulder mass) carry ~30–90 mm of slack
  over the real mesh — capsule overlap is a broadphase signal, the
  BVH is the arbiter. A capsule pair can report 150 mm while the
  meshes never touch.
- **bvhMs p95 ~86 ms** under a 47-contact full-body press (median
  17 ms). The 8 ms budget halves `maxSamples` (256 → 64) and records
  it — adaptive quality, never silent.
- **Knight + UAL are documented non-partners** for torso-first
  contact (see above). The rig itself is model-agnostic — it built
  15/15 businessman links, 16/16 UAL links, and the knight's links
  without modification.
- **The harness is stage-relative**: it loads GLBs from `/assets/`
  and the payload from `/payload/` (a symlink to the workdir). To
  re-run, stage the fixtures hash-verified from main (businessman
  blob `3e97aa2c`, UAL blob `8ce67624`, three/GLTFLoader/rig/humanoid
  from main), serve the stage dir on 127.0.0.1:8471, and run
  `python3 run_contact.py <outdir>`. The stage dir itself is
  workdir-only and is not part of this payload.

## Licence

- three-mesh-bvh 0.7.8: MIT (LICENSE in `vendor/three-mesh-bvh/`).
- Rapier 0.21.0: Apache-2.0 (already vendored on main).
- Test models (not in this payload — fetched from main at verify
  time): Business Man + UAL Standard mannequin, both CC0 (Quaternius).
