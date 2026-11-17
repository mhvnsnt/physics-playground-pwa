# S1 — Solver loop study (W10 FSMP port)

Sources read ONLY (per brief): `bodyslide/src/physics/hdt/hdtSkinnedMeshSystem.{cpp,h}`,
`hdtSkinnedMeshAlgorithm.{cpp,h}`, `hdtSkinnedMeshWorld.{cpp,h}`;
`fsmp/src/hdtSkyrimSystem.cpp`, `hdtSkyrimPhysicsWorld.cpp`.
Paths below are relative to `~/workspace/_ceiling-100-20261116/build/w10-fsmp/src/`.
Line numbers are from the on-disk clones. No other file was read.

## 0. Scope gaps — what these files do NOT establish

- **Per-bone `readTransform`/`writeTransform` bodies are NOT in the listed files.**
  The base loop only calls `bone->readTransform(timeStep)` / `bone->writeTransform()`
  (`bodyslide/.../hdtSkinnedMeshSystem.cpp:11-36`). The implementations live in the
  unlisted `hdtSkinnedMeshBone.cpp` / `hdtSkyrimBone.cpp`. §4 below is therefore
  the loop-level contract + the Skyrim-side root handling only; the exact
  per-bone field copy (local vs world, velocity derivation, COM offset use)
  must be taken from those two files before the JS port can claim parity.
- **`RESET_PHYSICS`, `scaleSkyrim`, `m_timeTick`, `m_maxSubSteps` defaults are NOT
  defined in any listed file** (they live in unlisted headers). Values quoted
  below are only what the listed code/comments imply; treat as TBD, not verified:
  `RESET_PHYSICS` is a negative sentinel — `hdtSkinnedMeshWorld.cpp:81-82`
  comments "`-10` allows RESET_PHYSICS down the calls", i.e. very likely `-10.0f`;
  `m_maxSubSteps` default `4` and min-fps `60 Hz` are stated only in a comment
  (`hdtSkyrimPhysicsWorld.cpp:110-123`).
- **Bullet's `internalSingleStepSimulation` body is not in the listed files**
  (stock Bullet). The HDT overrides that run inside each substep are listed in §1.3.

## 1. Per-frame contract

### 1.1 Main-thread frame event — `SkyrimPhysicsWorld::ProcessEvent(FrameEvent)`
`fsmp/src/hdtSkyrimPhysicsWorld.cpp:325-366`

1. Pause handling: if `gamePaused || UI->GameIsPaused()` and not suspended → `suspend()`;
   unpaused → `resume()` (L329-333).
2. Wind tick: if `m_enableWind`, `WeatherManager::runWeatherTick(GetSecondsSinceLastFrame())` (L335-337).
   (This is the only wind source visible in the listed files; `setWind` itself, §5, is
   called from elsewhere — not in the listed files.)
3. `interval = m_useRealTime ? BSTimer::realTimeDelta : BSTimer::delta` (L349).
4. If `interval > FLT_EPSILON && !m_suspended && !m_systems.empty()` → `doUpdate(interval)` (L351-352).
   Else if suspended and not loading → `writeTransform()` directly, i.e. frozen pose is
   re-applied, no step (L353-354).
5. Metrics bookkeeping only (L356-364).

So the read side runs **on the main thread, in the per-frame event, after the
game has produced that frame's animated pose** (the pose is already in the
`NiNode` world transforms when `prepareForRead`/`readTransform` run — see §4);
the step itself is then handed off. The listed files contain no comment
stating "after animation / before draw" in those words; the ordering is
structural: read on FrameEvent → step on a background task → write on
FrameSyncEvent (§1.2), i.e. the write lands at the frame-sync point, which is
the last point before the frame is presented/drawn.

### 1.2 `doUpdate` — accumulation, gating, read, async step
`hdtSkyrimPhysicsWorld.cpp:95-133`

1. `m_accumulatedInterval += interval` (L99).
2. `m_averageInterval += (interval - m_averageInterval) * 0.125f` — exponential
   average, weight 1/8 (L103). Initialised to `m_timeTick` in the ctor (L49).
3. Skip entirely if `disabled` or no `activeSkeletons` (L106).
4. `tick = min(m_averageInterval, m_timeTick)` — the substep size is the
   *average* frame interval, capped at the configured tick (comment: the
   configured minimum engine value is 60 Hz, L108-111).
5. Gate: only proceed if `m_accumulatedInterval * 2.0f > tick` — i.e. at least
   half a tick has accumulated; otherwise this frame does no physics at all (L114).
6. `remainingTimeStep = min(m_accumulatedInterval, tick * m_maxSubSteps)` —
   total simulated time this frame, capped at `maxSubSteps` ticks (comment:
   default 4; "guarantee no jitter for fps greater than min-fps / maxSubSteps",
   e.g. 60/4 → 15+ fps, L117-123). Any accumulated time beyond the cap is
   **dropped** (it is not carried — see §1.3 step 5 where the accumulator is zeroed).
7. `readTransform(remainingTimeStep)` **on the main thread** (L125) — see §4.
   `m_resetPc -= (m_resetPc > 0)` (L127; set to 3 on first→third-person camera
   switch, L440-444).
8. `m_tasks.run([…]{ doUpdate2ndStep(interval, tick, remainingTimeStep); })` —
   the step runs **asynchronously on a background task** (L129).

### 1.3 `doUpdate2ndStep` — the step, on the worker
`hdtSkyrimPhysicsWorld.cpp:132-172`

1. Return immediately if `m_suspended` (L136-137). Take `m_lock`.
2. `g_pluginInterface.onPreStep({collisionObjects, remainingTimeStep})` (L150).
3. `updateActiveState()` — tag-based mesh enable/disable (§5, L152).
4. `offset = applyTranslationOffset()` — subtract the centroid of all rigid-body
   origins from every rig origin (L153, L191-213); this is a float-precision
   guard for far-from-origin actors.
5. `stepSimulation(remainingTimeStep, 0, tick)` — note `maxSubSteps` arg is
   literally `0`; the override ignores it anyway (§2) (L156).
6. `restoreTranslationOffset(offset)` (L157).
7. `m_accumulatedInterval = 0` — **unconditional reset, even though only
   `remainingTimeStep ≤ accumulated` was simulated**; excess time is discarded (L158).
8. `m_pendingTransformUpdate = true` (L159).
9. `g_pluginInterface.onPostStep(…)` (L162); metrics; `physicsprofiler::advanceFrame()`.

### 1.4 FrameSyncEvent — the write-back
`hdtSkyrimPhysicsWorld.cpp:368-424`

1. `m_tasks.wait()` — block until the background step finished (L375 / L414).
2. If `m_pendingTransformUpdate`: lock, `writeTransform()`, clear flag (L377-382 / L415-419).
3. With metrics on, the wait/write/setup times are smoothed over `m_sampleSize`
   frames and logged (L383-411).

So the full per-frame order is:

```
FrameEvent (main thread)
  pause check; wind weather tick
  interval = realTimeDelta | delta
  doUpdate(interval):
    accumulate; avgInterval += (interval-avg)*0.125
    tick = min(avgInterval, m_timeTick)
    if accumulated*2 <= tick: STOP (no physics this frame)
    remaining = min(accumulated, tick * m_maxSubSteps)
    readTransform(remaining)            // main thread, animated pose -> rigs
    spawn background task:
      onPreStep
      updateActiveState()
      applyTranslationOffset()          // centre rigs on centroid
      stepSimulation(remaining, 0, tick) // §2, substeps inside
      restoreTranslationOffset()
      accumulated = 0; pendingTransformUpdate = true
      onPostStep
FrameSyncEvent (main thread, pre-draw sync point)
  m_tasks.wait()
  if pending: writeTransform()          // simulated rigs -> NiNodes
```

`resetSystems()` (`hdtSkyrimPhysicsWorld.cpp:318-323`) is the out-of-band reset:
for every system `readTransform(prepareForRead(RESET_PHYSICS))`.

### 1.5 Inside one substep — `SkinnedMeshWorld::stepSimulation` + Bullet
`bodyslide/.../hdtSkinnedMeshWorld.cpp:131-165`, `.h:20-27,44-61`

`stepSimulation(remainingTimeStep, int /*maxSubSteps ignored*/, fixedTimeStep)`:

1. `applyGravity()` (§3) then, if `m_enableWind`, `applyWind(remainingTimeStep)` (§5) —
   **once per frame, not once per substep** (L133-135).
2. `while (remainingTimeStep > fixedTimeStep) { internalSingleStepSimulation(fixedTimeStep); remainingTimeStep -= fixedTimeStep; }` (L137-140).
3. Remainder: `constexpr minPossiblePeriod = 1.0f/300.0f; if (remainingTimeStep > minPossiblePeriod) internalSingleStepSimulation(remainingTimeStep);` (L145-150).
   The file's own comment (L141-144): steps below a 300 Hz frame are not managed;
   the final step is **variable-sized**, and "Bullet's constraint solvers
   (ERP/CFM) are sensitive to delta-time, [so] this variable tick can cause
   constraints to behave a bit differently (appearing more stiff or damping
   differently at various framerates)."
4. `clearForces()`; clear the `_bodies`/`_shapes` scratch vectors; return 0 —
   the return value is meaningless (always 0, L152-164).

Each `internalSingleStepSimulation` (stock Bullet) invokes the HDT overrides,
in Bullet's order:

- `predictUnconstraintMotion(timeStep)` — `hdtSkinnedMeshWorld.cpp:294-321`:
  non-static bodies `applyDamping(timeStep)` then `predictIntegratedTransform(timeStep, interpolationWorldTransform)`.
  Upstream `btParallelFor` is deliberately NOT used (asserts on stock
  non-`BT_THREADSAFE` Bullet); the loop body runs directly (L315-318).
- `performDiscreteCollisionDetection()` — `hdtSkinnedMeshWorld.cpp:170-201`:
  **first calls `system->internalUpdate()` for every system (§5)**, then
  refreshes the broadphase AABBs only for objects whose filter group/mask
  are non-zero (bone rigs are group/mask 0,0 — see §3 — so they are skipped
  here), `calculateOverlappingPairs`, `dispatchAllCollisionPairs`.
  Comment (L174-178): persistent manifolds are not used, there are no static
  objects; the optimisation must be revisited if non-skinned objects are added.
- `calculateSimulationIslands()` — `hdtSkinnedMeshWorld.cpp:355-411`: island
  manager update, then union-find unites (a) predictive-manifold pairs,
  (b) enabled-constraint pairs, (c) active-manifold pairs — both-dynamic only.
  Comment (L387-388): two colliding dynamic bones MUST share an island or the
  solver reads `m_tmpSolverBodyPool` out of bounds (access violation).
- `solveConstraints(solverInfo)` — `hdtSkinnedMeshWorld.cpp:416-442`: disable
  any enabled constraint whose both ends are static/kinematic (re-checked every
  cycle), call `btDiscreteDynamicsWorld::solveConstraints`, then
  `CollisionDispatcher::clearAllManifold()` — **all HDT manifolds are recreated
  every frame; stale data is never kept** (L440-441).
- `integrateTransforms(timeStep)` — `hdtSkinnedMeshWorld.cpp:323-353`:
  kinematic objects are integrated via `btTransformUtil::integrateTransform`
  from interpolation linear/angular velocity and their world transform is set
  to the interpolation transform; non-static bodies get linear/angular velocity
  clamped to ±1e9 (`setMax(-1e9)`/`setMin(1e9)` — a clamp, not a limit in the
  usual sense), then `btDiscreteDynamicsWorld::integrateTransforms`.

Custom collision itself is `SkinnedMeshAlgorithm::processCollision`
(`hdtSkinnedMeshAlgorithm.cpp:498-531`, `.h:14-15`): per body pair, at most
`MaxCollisionCount = 512` results (`.h:15`); triangle-vs-vertex and
vertex-vs-vertex paths are dispatched by shape type (L511-525); results are
sorted by depth (deepest first, L489-493) before merging. Merge
(`doMerge`, L373-430): weight `w = flexible * depth`, cubic `w²`/`w³`
(`normScaled = norm * w * w²`); per bone-pair cells accumulate weighted
normal + positions, skipping pairs below `weightThreshold`, both-kinematic
pairs, and contacts whose normal opposes an already-accumulated direction
(dot < 0 — prevents vector cancellation, L410-419). `apply` (L431-483):
per touched cell, weighted-average world positions, convert to local with
`rig.getWorldTransform().invXform(world)`, depth is the (negated) length of
the averaged normal (depth was baked into normal magnitude), and a
`btManifoldPoint(localA, localB, normal, depth)` is added to a fresh manifold
from the dispatcher, with combined friction/restitution/rolling-friction
taken as the **product** of the two rigs' values (L474-476).
Sphere-vs-sphere core (`checkCollide`, L108-131): `dist² > (r0+r1)²` → no hit;
`depth = len - radiusSum` (negative = penetration); contact points offset by
each sphere's radius along the normal; degenerate `len ≈ 0` → normal `(1,0,0)`.

## 2. Timestep

- **Variable overall, fixed-size substeps with a variable tail.** Frame time is
  real (`BSTimer::delta` or `realTimeDelta`, `hdtSkyrimPhysicsWorld.cpp:349`).
- Substep size ("tick") = `min(exponential-average frame interval, m_timeTick)`,
  average weight 0.125 (`hdtSkyrimPhysicsWorld.cpp:103,111`). The configured
  tick is the 60 Hz value per the comment at L108-111 ("minimum engine value
  (60 Hz) … max increments of 1/60s") — the literal `m_timeTick` default is in
  the unlisted header, not verified here.
- `SkinnedMeshWorld::stepSimulation` signature default is
  `maxSubSteps = 1, fixedTimeStep = 1/60` (`hdtSkinnedMeshWorld.h:20-21`) but
  **the override ignores `maxSubSteps`** (unnamed parameter,
  `hdtSkinnedMeshWorld.cpp:131`) and the caller passes `0`
  (`hdtSkyrimPhysicsWorld.cpp:156`). The real substep cap is applied one level
  up: `remaining = min(accumulated, tick * m_maxSubSteps)`, default 4 per the
  comment at `hdtSkyrimPhysicsWorld.cpp:117-123`.
- Inside `stepSimulation`: whole `fixedTimeStep` chunks while
  `remaining > fixedTimeStep`, then one final variable step if the remainder
  exceeds `1/300 s` (`hdtSkinnedMeshWorld.cpp:137-150`). Remainders ≤ 1/300 s
  are dropped (not simulated, not carried — accumulator is zeroed in §1.3).
- **Interpolation: effectively OFF as a feature.** No interpolation flag is set
  in the listed files. `stepSimulation` returns 0 and does not run Bullet's
  interpolation path; `predictUnconstraintMotion` does fill
  `interpolationWorldTransform`, and `integrateTransforms` uses it for kinematic
  bodies only. The write-back is the raw simulated transform at the sync point,
  not an interpolated one. (Bullet's default `m_numIterations` is likewise
  never assigned in the listed files — see §3.)

## 3. World setup

`hdtSkyrimPhysicsWorld.cpp:11-50` (ctor) and `bodyslide/.../hdtSkinnedMeshWorld.cpp:17-35` (base ctor):

| Item | Value | Source |
|---|---|---|
| Gravity | `(0, 0, -9.8f * scaleSkyrim)` — Z-down; `scaleSkyrim` value not in listed files | `hdtSkyrimPhysicsWorld.cpp:15` |
| Deactivation | `gDisableDeactivation = true` (global Bullet flag) | L13 |
| Broadphase | `btDbvtBroadphase` | `hdtSkinnedMeshWorld.cpp:33` |
| Dispatcher | custom `CollisionDispatcher` over `btDefaultCollisionConfiguration` | L29-32 |
| Solver | `btSequentialImpulseConstraintSolver` (passed to `btDiscreteDynamicsWorld` ctor) | L19-24 |
| Friction | `m_friction = 0` | `hdtSkyrimPhysicsWorld.cpp:19` |
| Split impulse | `true`; `m_splitImpulsePenetrationThreshold = -0.01f` (Bullet default −0.04) | L22-26 |
| ERP | `m_erp2 = 0.15f` (Bullet default 0.2) — non-contact constraint error reduction | L28-30 |
| CFM | `m_globalCfm = 0.001f` (Bullet default 0) | L32-35 |
| Restitution threshold | `m_restitutionVelocityThreshold = 0.2f` (Bullet default 0.2) | L38-40 |
| Solver mode | `SOLVER_SIMD` **only** — explicitly NOT warm-starting ("we don't even use warm starts since we delete the manifolds every frame"); `SOLVER_RANDMIZE_ORDER` measured as a heavy perf hit, not used | L42-46 |
| Least-squares residual | `m_leastSquaresResidualThreshold = 0.0001f` | L47 |
| Solver iterations | **NOT set anywhere in the listed files** — Bullet default applies; must be confirmed from Bullet defaults / unlisted code, not assumed | — (grep: no `m_numIterations`) |
| Per-constraint ERP/CFM | per-constraint `stopERP/stopCFM/motorERP/motorCFM` are read from XML and applied via `setParam(BT_CONSTRAINT_ERP/CFM/STOP_ERP/STOP_CFM, …)` and the rotational-motor fields (`hdtSkyrimSystem.cpp:1086-1093,1298-1308`) — values are data-driven, no global default in the listed files | — |

Per-bone gravity: `SkinnedMeshWorld::applyGravity()` (`hdtSkinnedMeshWorld.cpp:205-219`)
sets each non-static, non-kinematic rig's gravity to `m_gravity * bone->m_gravityFactor`
(skipping bodies with `BT_DISABLE_WORLD_GRAVITY`), then calls the base
`applyGravity()`. `m_gravityFactor` is clamped to `[0,1]` at XML load
(`hdtSkyrimSystem.cpp:501-502`).

Registration (`addSkinnedMeshSystem`, `hdtSkinnedMeshWorld.cpp:55-85`):
bones `DISABLE_DEACTIVATION` and `addRigidBody(&rig, 0, 0)` — group/mask 0
means **bone rigs never participate in Bullet broadphase collision** (their
collisions come only from the custom `SkinnedMeshAlgorithm`); meshes
`addCollisionObject(mesh, 1, 1)`; constraints added with `disableCollisions=true`;
then `readTransform(prepareForRead(RESET_PHYSICS))` — a full reset on add.
`updateConstraintsForBone` (L143-164) and the per-cycle check in
`solveConstraints` disable constraints whose both ends are static/kinematic.

## 4. readTransform / writeTransform — animated pose in, simulated pose out

### Base loop (`bodyslide/.../hdtSkinnedMeshSystem.cpp:11-36`)

`readTransform(timeStep)`:
1. Early-out if `block_resetting` (L12-13).
2. For every bone: `bone->readTransform(timeStep)` (L15-17).
3. Then `scaleConstraint()` on every `BoneScaleConstraint` and every
   `ConstraintGroup` (L19-25).

`writeTransform()`:
1. For every bone: **skip if `m_rig.isKinematicObject()`** (L30-33);
   otherwise `bone->writeTransform()` (L35).

`SkinnedMeshWorld::readTransform` (`.h:33-49`): `prepareForRead(timeStep)` is
run **synchronously, in order, for all systems first** (comment: "must be ran
synchronously to avoid race issues"), the per-system timesteps are stored in
`m_timeSteps`, and only then are the `readTransform`s run in parallel
(`par::for_range`). `writeTransform` (`.h:51-54`) is a plain sequential loop
over systems.

### What the per-bone copy actually is — LIMIT OF THESE FILES

The listed files do **not** contain the bone-level copy. What they do show:

- The animated source is the **NiNode world transform**: `prepareForRead`
  reads `m_skeleton->world.rotate` via `convertNi` (Ni → Bullet quaternion)
  and writes back `m_skeleton->world.rotate = convertBt(...)`
  (`hdtSkyrimSystem.cpp:111-149`). `updateTransformUpDown(node, true)`
  recomputes world transforms down the skeleton after any edit (same lines).
- At bone creation the rigid body gets `bone->m_rigToLocal =
  boneTemplate.m_centerOfMassTransform.inverse()`
  (`hdtSkyrimSystem.cpp:690`) and the bone is initialised with
  `bone->readTransform(RESET_PHYSICS)` (L695) — so a rig↔local frame offset
  exists and the reset path seeds the rig from the animated pose.
- Coordinate frame: Bullet world = Skyrim world after `convertNi`/`convertBt`
  (Ni `world.rotate`/`world.translate` ↔ `btTransform`); gravity is Z-down
  in that frame (§3). The `NiPoint3`→`btVector3` wind path (§5) uses the same
  frame directly (`a_point.x/y/z` → `btVector3`, no axis swap in the listed code).
- **Not determinable here:** whether `readTransform` copies position+rotation
  both, or rotation only with position derived; how linear/angular velocity is
  derived from the animated delta (the `timeStep` argument exists precisely
  for that); what `writeTransform` writes back (world rotation only? full
  local transform?); the role of `m_rigToLocal` at read/write time. Those are
  in the unlisted bone files. Do not port the copy from this study alone.

### `prepareForRead` — Skyrim override (`hdtSkyrimSystem.cpp:90-156`)

Base (`hdtSkinnedMeshSystem.h:18`): identity — `return timeStep`.
Skyrim override, in order:

1. Walk to the skeleton root; if the root changed since last frame →
   `timeStep = RESET_PHYSICS` (L92-99).
2. If `!m_initialized` → `RESET_PHYSICS`, set initialised (L101-104).
3. If `timeStep <= RESET_PHYSICS`: if not `block_resetting`,
   `updateTransformUpDown(m_skeleton, true)`; snapshot
   `m_lastRootRotation = convertNi(m_skeleton->world.rotate)` (L106-111).
4. Else, only for the **player** skeleton (`m_skeleton->parent ==
   PlayerCharacter::Get3D2()`):
   - if `m_resetPc > 0` (camera 1st→3rd switch sets it to 3) → full reset as
     in (3) (L113-116);
   - else if weapon sheathed is false OR camera is first-person →
     just update `m_lastRootRotation` (L117-120);
   - else (third-person, weapon sheathed): compute the root-rotation delta
     (`calculateDiffAxisAngleQuaternion`, L121-125). If `m_clampRotations`:
     clamp the angle to `± m_rotationSpeedLimit * timeStep`, rotate the
     stored root rotation by the clamped delta, write it back into
     `m_skeleton->world.rotate`, and `updateTransformUpDown` every child
     (L126-141). If instead `m_unclampedResets`: if the angle exceeds
     `m_unclampedResetAngle * timeStep` → full `RESET_PHYSICS` (L143-150).
     The clamp/reset limit constants are not defined in the listed files.
5. Store the new root; return the (possibly reset) timestep (L153-156).

Net effect: a root-rotation spike (e.g. fast player turn in third person)
either gets clamped into the skeleton itself or forces a full physics reset —
this is a Skyrim/player-camera behaviour, not a generic solver behaviour.

## 5. prepareForRead / internalUpdate / applyWind

- **`prepareForRead`** — base: identity (§4). Skyrim: root-change /
  first-frame / player-camera reset-or-clamp logic above
  (`hdtSkyrimSystem.cpp:90-156`).
- **`internalUpdate`** — `SkinnedMeshSystem::internalUpdate`
  (`hdtSkinnedMeshSystem.cpp:38-45`): for every bone `bone->internalUpdate()`;
  for every mesh `updateBoundingSphereAabb()`. Called from
  `performDiscreteCollisionDetection` (`hdtSkinnedMeshWorld.cpp:179-182`) —
  i.e. **once per substep, immediately before broadphase**, so the collision
  shapes' bounds track the current simulated pose each substep.
- **`applyWind`** — `SkinnedMeshWorld::applyWind`
  (`hdtSkinnedMeshWorld.cpp:221-290`), called once per frame from
  `stepSimulation` iff `m_enableWind` (L133-135; default `false`,
  `hdtSkinnedMeshWorld.h:28`). Constants (all in the function):
  `kMaxFrameStep = 0.1f`, `kTimeWrap = 4096.0f`,
  `kResponseToBodyVelocity = 0.08f`, `kGustSpeedPerForce = 7.0f`,
  `kMinGustSpeed = 180.0f`, `kMaxGustSpeed = 1200.0f`,
  `kCrosswindTimeScale = 0.004f`, `kVerticalPhaseScale = 0.006f`,
  `kPressureCenterOffset = 0.8f`.
  Behaviour: early-out if wind magnitude is fuzzy-zero (L224-226); advance
  `m_windTime` by `clamp(timeStep, 0, 0.1f)`, wrap at 4096 (L228-230);
  direction = normalised wind, `up = (0,0,1)`, `side = wind × up`
  (fallback `(1,0,0)` if parallel, L232-240); gust speed =
  `clamp(|wind| * 7, 180, 1200)` (L242). Per system (skip if system
  `m_windFactor` is fuzzy-zero) and per non-kinematic bone (skip if bone
  `m_windFactor` fuzzy-zero): `windFactor = bone * system` (L251-255);
  advected time = `m_windTime − origin·windDir/gustSpeed − origin·side*0.004`
  (L257); vertical phase = `origin.z * 0.006` (L258); gust field =
  `longGust = sin(t*0.55 + φ*0.35)`, `midGust = sin(t*1.35 + φ + longGust*0.5)`,
  `flutter = sin(t*4.15 + φ*2.2 + midGust)`,
  `gustPulse = 0.5+0.5*sin(t*0.85 + φ*0.6)`, `gustBurst = gustPulse²`,
  `gustScale = clamp(0.68 + longGust*0.18 + midGust*0.12 + flutter*0.06 + gustBurst*0.45, 0.35, 1.55)` (L260-266);
  `relativeScale = clamp((wind − velocity*0.08)·windDir / |wind|, 0, 1.4)` (L268-270);
  force = `wind * windFactor * gustScale * relativeScale`
  `+ side * (midGust*0.13 + flutter*0.06 + gustBurst*0.04) * |wind| * windFactor`
  `+ up * (sin(t*1.9 + φ*1.4)*0.018 + flutter*0.01) * |wind| * windFactor` (L272-277);
  applied with `body->applyForce(windForce, pressureOffset)` where
  `pressureOffset = (side*midGust + up*(0.35 + flutter*0.25)) * 0.8` (L279-281).
  `m_windFactor` defaults: system `1.0f` (`hdtSkinnedMeshSystem.h:26`);
  per-bone factor is XML data (`gravity-factor`/`wind-factor` parsed at
  `hdtSkyrimSystem.cpp:501-504`; wind factor `max(readFloat(), 0)`).
  **Wind source:** `SkyrimPhysicsWorld::setWind(NiPoint3, scale, smoothingSamples)`
  (`hdtSkyrimPhysicsWorld.cpp:216-235`) — exponential smoothing with weight
  `(samples−1)/samples` on the old value, `1/samples` on the new, applied only
  if the target differs (fuzzy-zero check); `samples == 0` → error + ignore.
  Who calls `setWind` and where the `NiPoint3` comes from is NOT in the listed
  files; the only in-list caller chain is `ProcessEvent(FrameEvent)` →
  `WeatherManager::runWeatherTick(secondsSinceLastFrame)` when `m_enableWind`
  (`hdtSkyrimPhysicsWorld.cpp:335-337`).
- **`updateActiveState`** (`hdtSkyrimPhysicsWorld.cpp:237-284`, called from
  `doUpdate2ndStep`): per skeleton, meshes carrying a `disableTag` are disabled
  if any mesh in the same skeleton carries that tag, else only the
  highest-`disablePriority` mesh in the tag group stays enabled. Skyrim-only
  tag logic; the JS port needs an equivalent only if it keeps the tag system.

## 6. JS port — reproduce exactly vs Skyrim-only

### Must reproduce exactly

1. **Frame pipeline order**: read (main thread, FrameEvent) → async step →
   write (FrameSyncEvent, after `m_tasks.wait()`, only if pending); suspended
   frames write without stepping (`hdtSkyrimPhysicsWorld.cpp:325-366,368-424`).
2. **Accumulator + gating**: `accumulated += interval`; `avg += (interval−avg)*0.125`;
   `tick = min(avg, m_timeTick)`; skip frame unless `accumulated*2 > tick`;
   `remaining = min(accumulated, tick*m_maxSubSteps)`; **zero the accumulator
   after the step regardless of how much was simulated** (L95-133, L158).
3. **Substepping**: fixed `tick` chunks while `remaining > tick`, then one
   variable remainder step iff remainder > `1/300 s`; remainders ≤ 1/300 s
   dropped (`hdtSkinnedMeshWorld.cpp:131-150`). No interpolation of the
   write-back.
4. **Gravity**: `(0,0,−9.8·scaleSkyrim)`, per-bone `* m_gravityFactor`
   (clamped `[0,1]`), applied in `applyGravity` before the step, skipping
   static/kinematic and `BT_DISABLE_WORLD_GRAVITY` bodies
   (`hdtSkyrimPhysicsWorld.cpp:15`; `hdtSkinnedMeshWorld.cpp:205-219`).
5. **Solver info**: friction `0`; split impulse on, threshold `−0.01`;
   `erp2 = 0.15`; `globalCfm = 0.001`; restitution-velocity threshold `0.2`;
   solver mode `SOLVER_SIMD` only (no warm-starting); least-squares residual
   `0.0001` (`hdtSkyrimPhysicsWorld.cpp:19-47`). Plus: manifolds cleared every
   frame (`hdtSkinnedMeshWorld.cpp:440-441`), `gDisableDeactivation = true`,
   bones `DISABLE_DEACTIVATION`, bone rigs added with group/mask `0,0`
   (no Bullet broadphase for bones), meshes `1,1`
   (`hdtSkinnedMeshWorld.cpp:55-85`).
6. **Per-substep hooks in Bullet's order**: `internalUpdate` (bones +
   bounding-sphere/AABB refresh) inside `performDiscreteCollisionDetection`
   before broadphase; island union-find uniting predictive-manifold,
   constraint, and active-manifold dynamic pairs; both-static/kinematic
   constraints disabled every cycle before solving
   (`hdtSkinnedMeshWorld.cpp:170-201,355-442`).
7. **Custom collision**: sphere-sphere `depth = len − (r0+r1)`, contact points
   offset by radii, `(1,0,0)` fallback normal; cap `512` results per pair,
   sort deepest-first; merge with cubic depth weighting
   (`w = flexible·depth`, normal scaled by `w³`), skip below
   `weightThreshold` / both-kinematic / opposing-normal contacts; manifold
   point with combined friction/restitution/rolling-friction as **products**
   (`hdtSkinnedMeshAlgorithm.cpp:108-131,373-483,498-531`; `.h:15`).
8. **Wind**: the full gust field + constants in §5, applied once per frame
   (not per substep), `m_windTime` advance clamped to `0.1`, wrap `4096`,
   `applyForce(force, pressureOffset)` with offset `0.8`; `setWind`
   exponential smoothing `(samples−1)/samples` old vs `1/samples` new
   (`hdtSkinnedMeshWorld.cpp:221-290`; `hdtSkyrimPhysicsWorld.cpp:216-235`).
   Note `m_enableWind` defaults `false`.
9. **Translation offset**: centre all rig origins on their centroid before
   the step, restore after (`hdtSkyrimPhysicsWorld.cpp:191-213,153-157`).
10. **Reset semantics**: `RESET_PHYSICS` sentinel (negative; comment implies
    −10) forces `prepareForRead` reset path + `readTransform(RESET_PHYSICS)`
    on system add and on `resetSystems()`; `prepareForRead` runs synchronously
    for all systems before any parallel `readTransform`
    (`hdtSkinnedMeshWorld.h:33-49`; `hdtSkinnedMeshWorld.cpp:81-82`;
    `hdtSkyrimPhysicsWorld.cpp:318-323`).
11. **Velocity clamps in `integrateTransforms`**: linear/angular velocity
    clamped to ±1e9; kinematic bodies integrated from interpolation
    velocities (`hdtSkinnedMeshWorld.cpp:323-353`). Damping applied in
    `predictUnconstraintMotion` for non-static bodies only (L294-321).
12. **`readTransform` order**: all bones, then `scaleConstraint()` on
    constraints then constraint groups; `writeTransform` skips kinematic
    bones (`hdtSkinnedMeshSystem.cpp:11-36`).

### Skyrim-only — droppable (or replaceable by a JS equivalent)

- `BSTimer` / `realTimeDelta` vs `delta` selection, `RE::UI::GameIsPaused`,
  `m_suspended` pause plumbing, `FLT_EPSILON` frame gate
  (`hdtSkyrimPhysicsWorld.cpp:325-366`) — replace with the host's own
  frame clock / pause.
- `WeatherManager::runWeatherTick` and the whole `setWind` caller chain;
  Skyrim weather → wind vector is engine data, not solver logic
  (L335-337, L216-235). Keep the wind *model* (§5), drop the weather source.
- Player-specific `prepareForRead`: root-change reset is generic, but the
  player-camera branch (weapon-sheathed / first-person / `m_resetPc`,
  rotation clamp vs unclamped reset) is Skyrim-player logic
  (`hdtSkyrimSystem.cpp:113-151`). Keep only if the JS host has an equivalent
  "fast root turn" problem; otherwise use the generic reset path.
- `updateActiveState` tag/priority mesh disabling (L237-284) — Skyrim
  outfit-slot logic; keep only if the tag system is ported.
- `g_pluginInterface.onPreStep/onPostStep`, `hdtPhysicsProfiler`, metrics
  smoothing (`hdtSkyrimPhysicsWorld.cpp:150-172,383-411`) — host hooks/metrics.
- `RE::NiNode` / `convertNi`/`convertBt`, `updateTransformUpDown`,
  Havok reference-pose neutralisation at load
  (`hdtSkyrimSystem.cpp:260-290`), `PlayerCharacter`/`PlayerCamera` lookups,
  `ActorManager::activeSkeletons` gating (L106) — all engine bindings.
- `m_tasks` background-task plumbing: the *ordering* (read main-thread →
  step async → write at sync) must be kept, but the JS host's own worker/
  task mechanism replaces `m_tasks`/`m_lock`/`lockSimulation()`.

### Open items for the parent / next lane (not answerable from the listed files)

1. Exact per-bone `readTransform`/`writeTransform` copy — read
   `hdtSkinnedMeshBone.cpp` + `hdtSkyrimBone.cpp` (unlisted here).
2. Literal values: `RESET_PHYSICS`, `scaleSkyrim`, `m_timeTick`,
   `m_maxSubSteps`, `m_rotationSpeedLimit`, `m_unclampedResetAngle` —
   read `hdtSkyrimPhysicsWorld.h` / `hdtBulletHelper.h` (unlisted here).
3. Bullet solver iteration count (`m_numIterations`) — not set in the listed
   files; confirm against the Bullet version's default.
4. Who calls `setWind` (wind source) — outside the listed files
   (`WeatherManager.cpp` not listed).
5. `internalSingleStepSimulation` internals — stock Bullet; the JS port
   either uses a Bullet-equivalent (e.g. ammo.js) with the §3 solver info,
   or reimplements the §1.5 override sequence around it.
