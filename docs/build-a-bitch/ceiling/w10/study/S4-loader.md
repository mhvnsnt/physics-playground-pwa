# S4 — Loader study (W10 FSMP port)

Study lane S4. Scope: ONLY the two clones on disk under
`~/workspace/_ceiling-100-20261116/build/w10-fsmp/src/` — `fsmp/` (DaymareOn/hdtSMP64,
per brief commit e52ad96) and `bodyslide/` (ousnius/bodyslide-and-outfit-studio
`src/physics/hdt/`). Path prefixes below: `F=` `fsmp/src/`, `B=` `bodyslide/src/physics/`.
All citations are `file:line` from the on-disk clones. S1/S2/S3 findings are cited,
not re-derived. Nothing below is guessed: anything not found on disk is marked
NOT FOUND with where it was looked for.

## 0. Loader pipeline in one paragraph

`SkyrimSystemCreator::createOrUpdateSystem` (`F/hdtSkyrimSystem.cpp:203`) reads the whole
XML file, expands `<pattern>` macros, then dispatches top-level elements in document order
(`:297-376`): `bone` → `readOrUpdateBone`, `bone-default` → template store,
`per-vertex-shape` / `per-triangle-shape` → mesh bodies, `constraint-group` /
`generic-` / `stiffspring-` / `conetwist-constraint` → constraints, the three
`*-constraint-default` → template stores, `shape` → named-shape store. Deferred shape
builds run after the loop (`:379-395`, `tbb::parallel_for_each` if > 2, else serial),
bones are sorted by `m_depth` (`:401-403`), and the system is returned iff `valid()`
(non-empty bones). Template lookup is by-value copy: `auto boneTemplate =
getBoneTemplate(templateName)` (`:685`) — `auto` strips the `const&`, so `readBoneTemplate`
mutates the copy, never the stored template.

## 1. Bone construction — `btRigidBodyConstructionInfo`, shape, mass, damping, flags

### 1.1 The template IS the construction info

`BoneTemplate : public btRigidBody::btRigidBodyConstructionInfo`
(`F/hdtSkyrimSystem.h:80-99`; identical in `B/SystemBuilder.h:193-209`):

```cpp
BoneTemplate() : btRigidBodyConstructionInfo(0, nullptr, emptyShape)
{
    m_centerOfMassTransform = btTransform::getIdentity();
    m_marginMultipler = 1.f;
}
float m_gravityFactor = 1.0f;   // :95
float m_windFactor = 1.0f;      // :96
U32 m_collisionFilter = 0;      // :98
// plus: std::shared_ptr<btCollisionShape> m_shape;  (:91)
//       m_canCollideWithBone / m_noCollideWithBone vectors;  (:92-93)
//       btTransform m_centerOfMassTransform;  (:94)
```

`static btEmptyShape emptyShape[1]` is defined at `F/hdtSkyrimSystem.cpp:49`
(same in `B/SystemBuilder.cpp:44`). So the **default bone has mass 0, motionState
`nullptr`, and shape `btEmptyShape`** — there is no default sphere/capsule/box.
A real collision shape exists only if the XML supplies a `<shape>` element (§1.3).

### 1.2 XML → construction-info field map (`readBoneTemplate`, `F/hdtSkyrimSystem.cpp:454-513`)

`B/SystemBuilder.cpp:620` is the same function field-for-field. Every value is
assigned verbatim into a `btRigidBodyConstructionInfo` member (or a FSMP-only field):

| XML element | Target | Line | Clamp / note |
|---|---|---|---|
| `<mass>` | `cinfo.m_mass` | :461 | none — no clamp, no `max(…,0)` |
| `<inertia>` (vector3) | `cinfo.m_localInertia` | :463 | assigned verbatim; **not computed** |
| `<centerOfMassTransform>` | `cinfo.m_centerOfMassTransform` | :465 | FSMP-only field, not a Bullet `ci` member |
| `<linearDamping>` | `cinfo.m_linearDamping` | :467 | scalar text |
| `<angularDamping>` | `cinfo.m_angularDamping` | :469 | scalar text |
| `<friction>` | `cinfo.m_friction` | :471 | |
| `<rollingFriction>` | `cinfo.m_rollingFriction` | :473 | |
| `<restitution>` | `cinfo.m_restitution` | :475 | |
| `<margin-multiplier>` | `cinfo.m_marginMultipler` | :477 | FSMP-only field (sic spelling) |
| `<shape>` | `cinfo.m_collisionShape` | :479-485 | `shape.get()`, else `BoneTemplate::emptyShape` (:484) |
| `<collision-filter>` | `cinfo.m_collisionFilter` | :486 | **parsed and then never read — dead field, §1.6** |
| `<can-collide-with-bone>` / `<no-collide-with-bone>` | `cinfo.m_canCollideWithBone` / `m_noCollideWithBone` | :487-501 | first such tag clears BOTH lists (`clearCollide` flag) |
| `<gravity-factor>` | `cinfo.m_gravityFactor` | :501-502 | `btClamped(…, 0.0f, 1.0f)` |
| `<wind-factor>` | `cinfo.m_windFactor` | :503-504 | `std::max(…, 0.0f)` |

### 1.3 Shape types (`readShape`, `F/hdtSkyrimSystem.cpp:514-675`)

| `type=` | Lines | Construction |
|---|---|---|
| `ref` | :517-525 | look up a named shape from `m_shapes`; unknown name → warn + `nullptr` |
| `box` | :526-546 | `btBoxShape(halfExtend)`; `setMargin(margin)`; `<margin>` default `0` |
| `sphere` | :547-562 | `btSphereShape(radius)`; **no `<margin>` element is read** |
| `capsule` | :563-581 | `btCapsuleShape(radius, height)`; **no `<margin>` element is read** |
| `hull` | :582-601 | `btConvexHullShape`, `addPoint(p, false)` per `<point>`, `setMargin(margin)` (default `0`), `recalcLocalAabb()`; `nullptr` if 0 points |
| `cylinder` | :602-629 | `btCylinderShape(btVector3(radius, height, radius))`; `setMargin(margin)` (default `0`); `nullptr` unless `radius >= 0 && height >= 0` |
| `compound` | :630-665 | `btCompoundShape`, `<child>` = `<transform>` + `<shape>` via recursive `readShape()`; `nullptr` if 0 children |
| anything else | :662-664 | warn `Unknown shape type` + `nullptr` |

Note the asymmetry: box/cylinder/hull margins come from XML with local default `0`;
sphere/capsule margins are whatever Bullet's shape ctor leaves (Bullet-side, not on disk).

### 1.4 What the body constructor does with the `ci` — and what it does NOT do

`SkinnedMeshBone` ctor (`F/hdtSkinnedMesh/hdtSkinnedMeshBone.cpp:8-18`, S2 §1) does only
`m_rig(ci)`, identity `m_localToRig`/`m_rigToLocal`, `m_currentTransform.setScale(1)`,
`m_marginMultipler = 1.0f`, `m_rig.setUserPointer(this)`. The `btRigidBody` ctor itself
consumes the `ci` fields (mass, inertia, damping, friction, restitution) — that
consumption is Bullet code, not FSMP code.

Greps over both whole clones establish the negatives (zero hits outside the cited lines):

- **No `calculateLocalInertia` call for bones anywhere.** The only
  `calculateLocalInertia` in either clone is the no-op override on the dummy
  `SkinnedMeshBody::CollisionShape` (`F/hdtSkinnedMesh/hdtSkinnedMeshBody.h:51`).
  Inertia is therefore exactly the XML `<inertia>` vector, or the Bullet `ci` default
  if XML omits it (see §1.5).
- **No `setDamping` / `setFriction` / `setRestitution` / `setRollingFriction` call
  on a bone anywhere** (the only `setDamping` hits in either clone are the 6DoF
  constraint ones, §3). Damping/friction/restitution reach the body only via the
  `ci` fields in §1.2.
- **No `setMassProps` on a bone at construction.** The only `setMassProps` is the
  scale-change branch in `readTransform` (§7).
- **No per-bone `setActivationState` in the loader.** Activation is set once, at
  world registration (§1.7).

### 1.5 Defaults when XML omits a field — NOT ESTABLISHED on disk

`BoneTemplate`'s ctor sets only `m_centerOfMassTransform` (identity),
`m_marginMultipler` (`1.f`), `m_gravityFactor` (`1.0f`), `m_windFactor` (`1.0f`),
`m_collisionFilter` (`0`). It does **not** assign `m_mass`, `m_localInertia`,
`m_linearDamping`, `m_angularDamping`, `m_friction`, `m_rollingFriction`,
`m_restitution`, or `m_collisionShape` — those keep whatever
`btRigidBodyConstructionInfo(0, nullptr, emptyShape)` leaves in them, i.e. Bullet's
own ctor defaults. **Bullet source is not on disk** (see §4 for the full search), so
those default numbers are NOT ESTABLISHED here and are not quoted. File to check:
Bullet 3.25 (pinned by `F/cmake/ports/bullet3/vcpkg.json`, `"version": "3.25"`,
`port-version 3`, fetching `bulletphysics/bullet3`) —
`src/BulletDynamics/Dynamics/btRigidBody.h` (`btRigidBodyConstructionInfo` ctor) and
`btRigidBody.cpp` (ctor consuming the `ci`). The JS port must read those two files
before hard-coding any omitted-field default; the tassel example
(`study/fsmp-example-tassel.xml`) gives the shipped reference values for a real file
instead: mass `0.5`, inertia `20/20/20`, linear/angularDamping `0.65`, friction `0.2`,
restitution `0`, gravity-factor `1`, margin-multiplier `0.2`.

### 1.6 Kinematic vs dynamic, activation, group/mask

- `SkyrimBone` ctor (`F/hdtSkyrimBone.cpp:8-22`): `if (ci.m_mass) m_rig.setCollisionFlags(0);
  else m_rig.setCollisionFlags(btCollisionObject::CF_KINEMATIC_OBJECT);` (`:10-14`).
  Mass `0` (the default) ⇒ kinematic; any non-zero mass ⇒ dynamic. No mass clamp exists,
  so a negative XML mass would also count as dynamic. `m_depth` = ancestor count (`:16-18`).
  BodySlide `PreviewBone` ctor is identical (`B/SystemBuilder.cpp:48-61`).
- Registration (`F/hdtSkinnedMesh/hdtSkinnedMeshWorld.cpp:76-102`,
  `addSkinnedMeshSystem`): meshes `addCollisionObject(mesh, 1, 1)` (`:84`); every bone
  `m_rig.setActivationState(DISABLE_DEACTIVATION)` (`:88`) then
  `addRigidBody(&rig, 0, 0)` (`:90`, comment: "0,0 mask disables the collision of this
  object on Bullet"); constraints `addConstraint(c, true)` — `disableCollisions=true`
  (`:95`, `:98`); ends with `readTransform(prepareForRead(RESET_PHYSICS))` (`:101`).
  So: bones never deactivate, never take part in Bullet broadphase (group/mask `0,0`).
- **`<collision-filter>` is dead.** `m_collisionFilter` is written at
  `F/hdtSkyrimSystem.cpp:486` and declared at `F/hdtSkyrimSystem.h:98`, and a grep over
  both clones finds no other use — it is never passed to `addRigidBody`, never read
  into a filter group/mask, never consulted. (The only group/mask test in the world,
  `F/hdtSkinnedMesh/hdtSkinnedMeshWorld.cpp:197`, reads the Bullet proxy's own
  `m_collisionFilterGroup/Mask`, not this field.) Likewise `BoneTemplate::m_shape`
  (`F/hdtSkyrimSystem.h:91`) is never assigned in FSMP — shape lifetime is held by
  `m_shapeRefs`, and the body uses the raw `ci.m_collisionShape` pointer.
- Runtime toggle (outside the loader, for completeness): `dhdtPapyrusFunctions.cpp:114`
  flips `CF_KINEMATIC_OBJECT` on/off per bone, wiping velocities/forces, and calls
  `world->updateConstraintsForBone(bone)`; it refuses to make a zero-`invMass` bone dynamic.

### 1.7 Gravity factor, margin multiplier, COM — where each actually lands

- `createBoneFromNodeName` (`F/hdtSkyrimSystem.cpp:680-704`) — the `<bone>` /
  constraint-`bodyA/B` path: after `new SkyrimBone(…, boneTemplate)` it copies
  `bone->m_localToRig = boneTemplate.m_centerOfMassTransform` (`:689`),
  `bone->m_rigToLocal = boneTemplate.m_centerOfMassTransform.inverse()` (`:690`),
  `bone->m_marginMultipler` (`:691`), `bone->m_gravityFactor` (`:692`),
  `bone->m_windFactor` (`:693`), then `bone->readTransform(RESET_PHYSICS)` (`:695`).
  Note `m_canCollideWithBone` / `m_noCollideWithBone` are **not** copied here — the
  bone's lists stay empty (they live on the template only, and are not consulted by
  the loader either; the name-filtering in S2 §1 reads the bone's own lists).
- Gravity factor is **not** applied at construction. `SkinnedMeshWorld::applyGravity`
  (`F/hdtSkinnedMesh/hdtSkinnedMeshWorld.cpp:213-224`): per bone, if not
  static/kinematic and not `BT_DISABLE_WORLD_GRAVITY`, `body->setGravity(m_gravity *
  j->m_gravityFactor)`.
- `margin-multiplier` is **not** a Bullet shape margin. It is the bone multiplier
  consumed by skinning (`m_maginMultipler`, S2 §7); the shape's `<margin>` (§1.3) is
  a separate value.
- **Asymmetry — skin-created bones.** `generateMeshBody` (`F/hdtSkyrimSystem.cpp:740-745`)
  creates bones missing from the index with `getBoneTemplate("")` and does **none** of
  the `:689-693` copies and **no** `readTransform` call: `m_localToRig`/`m_rigToLocal`
  stay identity, `m_marginMultipler`/`m_gravityFactor`/`m_windFactor` stay `1.0f`,
  even if the unnamed `<bone-default>` sets them — only the `ci` members (mass,
  inertia, damping, friction, shape) flow in via the `btRigidBody` ctor. The rig sits
  at identity until the add-time `readTransform(RESET_PHYSICS)` (§1.6).
  BodySlide differs here: its `generateMeshBody` **does** seat the bone immediately
  (`B/SystemBuilder.cpp:943`, `newBone->readTransform(RESET_PHYSICS)`), though it
  shares the missing `:689-693` copies. `findBones` (`F/hdtSkyrimSystem.cpp:1130-1174`)
  auto-creates a missing constraint bone via `createBoneFromNodeName(name)` with
  `templateName=""`, `readTemplate=false` — unnamed-default `ci` values, no XML children
  read — and skips the constraint if `bodyA == bodyB` or if both bones are kinematic.

## 2. Cone-twist limit / stiffness values

### 2.1 XML → template (`readConeTwistConstraintTemplate`, `F/hdtSkyrimSystem.cpp:1347-1373`)

| XML element (aliases) | Target | Line | Clamp |
|---|---|---|---|
| `swingSpan1` / `coneLimit` / `limitZ` | `dest.swingSpan1` | :1352-1353 | `std::max(…, 0.f)` |
| `swingSpan2` / `planeLimit` / `limitY` | `dest.swingSpan2` | :1354-1355 | `std::max(…, 0.f)` |
| `twistSpan` / `twistLimit` / `limitX` | `dest.twistSpan` | :1356-1357 | `std::max(…, 0.f)` |
| `limitSoftness` | `dest.limitSoftness` | :1358-1359 | `btClamped(…, 0.f, 1.f)` |
| `biasFactor` | `dest.biasFactor` | :1360-1361 | `btClamped(…, 0.f, 1.f)` |
| `relaxationFactor` | `dest.relaxationFactor` | :1362-1363 | `btClamped(…, 0.f, 1.f)` |

Frame tags in the same loop go through `parseFrameType` (`:1350-1351`; §3 of S3).
BodySlide: same function, `B/SystemBuilder.cpp:1543`.

### 2.2 Defaults (`ConeTwistConstraintTemplate`, `F/hdtSkyrimSystem.h:161-169`)

```cpp
btTransform frame = btTransform::getIdentity();
FrameType frameType = FrameInB;
float swingSpan1 = 0;  float swingSpan2 = 0;  float twistSpan = 0;
float limitSoftness = 1.0f;  float biasFactor = 0.3f;  float relaxationFactor = 1.0f;
```
(BodySlide identical, `B/SystemBuilder.h:269-278`.) All-zero spans = a fully locked cone
by default; the tassel file does not use cone-twist at all.

### 2.3 Application — one call, nothing else

`readConeTwistConstraint` (`F/hdtSkyrimSystem.cpp:1429-1453`):

```cpp
constraint->setLimit(cinfo.swingSpan1, cinfo.swingSpan2, cinfo.twistSpan,
                     cinfo.limitSoftness, cinfo.biasFactor, cinfo.relaxationFactor);  // :1450
```

That is the **only** limit/damping call on a cone-twist constraint in either clone.
The ctor (`F/hdtSkinnedMesh/hdtConeTwistConstraint.cpp:7-16`) builds
`btConeTwistConstraint(a->m_rig, b->m_rig, identity, identity)`, converts the caller
frames with `rigToLocal * frameIn`, `setFrames(fa, fb)`, and `enableMotor(false)` —
"motor temporary not support". No `setDamping`, no motor target, no separate
swing/twist setters. Any damping inside `setLimit`'s Bullet implementation is a Bullet
default, not set by FSMP — file to check: Bullet 3.25
`src/BulletDynamics/ConstraintSolver/btConeTwistConstraint.h/.cpp`. BodySlide applies
the identical single `setLimit` call (`B/SystemBuilder.cpp:1639`).

## 3. Generic 6DoF limit / stiffness values

### 3.1 Defaults (`GenericConstraintTemplate`, `F/hdtSkyrimSystem.h:111-150`)

```cpp
FrameType frameType = FrameInB;  bool useLinearReferenceFrameA = false;
btTransform frame = btTransform::getIdentity();
btVector3 linearLowerLimit  = btVector3(1, 1, 1);   // :116
btVector3 linearUpperLimit  = btVector3(-1, -1, -1);
btVector3 angularLowerLimit = btVector3(1, 1, 1);
btVector3 angularUpperLimit = btVector3(-1, -1, -1);
btVector3 linearStiffness = btVector3(0,0,0);  btVector3 angularStiffness = btVector3(0,0,0);
btVector3 linearDamping   = btVector3(0,0,0);  btVector3 angularDamping   = btVector3(0,0,0);
btVector3 linearEquilibrium = btVector3(0,0,0); btVector3 angularEquilibrium = btVector3(0,0,0);
btVector3 linearBounce = btVector3(0,0,0);     btVector3 angularBounce = btVector3(0,0,0);
bool enableLinearSprings = true;  bool enableAngularSprings = true;
bool linearStiffnessLimited = true;  bool angularStiffnessLimited = true;
bool springDampingLimited = true;
bool linearMotors = false;  bool angularMotors = false;
bool linearServoMotors = false;  bool angularServoMotors = false;
btVector3 linearNonHookeanDamping / angularNonHookeanDamping = (0,0,0);
btVector3 linearNonHookeanStiffness / angularNonHookeanStiffness = (0,0,0);
btVector3 linearTargetVelocity / angularTargetVelocity = (0,0,0);
btVector3 linearMaxMotorForce / angularMaxMotorForce = (0,0,0);
btScalar motorERP = 0.9f;  btScalar motorCFM = 0;  btScalar stopERP = 0.2f;  btScalar stopCFM = 0;
```
(BodySlide identical, `B/SystemBuilder.h:221-259`, `linearLowerLimit` at `:225`.)
Default limits are lower `(1,1,1)` / upper `(-1,-1,-1)` on both linear and angular axes —
lower > upper on every axis; what that means (locked) is Bullet limit-motor semantics,
not stated in the clones. The tassel file overrides to linear `0/0`, angular `-1/1`,
linearDamping `2,2,2`, everything else default.

### 3.2 XML → template (`readGenericConstraintTemplate`, `F/hdtSkyrimSystem.cpp:1042-1128`)

All fields are plain assignments, no clamps: frame tags via `parseFrameType`;
`enableLinearSprings`, `enableAngularSprings`, `linearStiffnessLimited`,
`angularStiffnessLimited`, `springDampingLimited`, `linearMotors`, `angularMotors`,
`linearServoMotors`, `angularServoMotors` (bools); `linearNonHookeanDamping`,
`angularNonHookeanDamping`, `linearNonHookeanStiffness`, `angularNonHookeanStiffness`,
`linearTargetVelocity`, `angularTargetVelocity`, `linearMaxMotorForce`,
`angularMaxMotorForce` (vector3); `stopERP`, `stopCFM`, `motorERP`, `motorCFM` (floats);
`useLinearReferenceFrameA` (bool); `linearLowerLimit`, `linearUpperLimit`,
`angularLowerLimit`, `angularUpperLimit`, `linearStiffness`, `angularStiffness`,
`linearDamping`, `angularDamping`, `linearEquilibrium`, `angularEquilibrium`,
`linearBounce`, `angularBounce` (vector3). BodySlide: same function, `B/SystemBuilder.cpp:1247`.

### 3.3 Application (`readGenericConstraint`, `F/hdtSkyrimSystem.cpp:1240-1322`)

Frames are resolved first by `calcFrame` (`:1178-1238`, FrameInA / FrameInB / FrameInLerp /
`AWith{XYZ}PointToB` — see S2 §3-4 for the frame math). If
`cinfo.useLinearReferenceFrameA`, A and B are **swapped** at construction
(`:1261-1265`, `Generic6DofConstraint(bodyB, bodyA, frameB, frameA)`).
The ctor (`F/hdtSkinnedMesh/hdtGeneric6DofConstraint.cpp:7-23`) builds
`btGeneric6DofSpring2Constraint(…, RO_XYZ)`, converts frames with `rigToLocal`,
`setFrames`, and `enableSpring(i, true)` for all `i = 0..5` (the commented-out
`m_stopERP.setValue(0.1f,0.1f,0.1f)` at `:18` is dead).

Then, in order (`:1266-1313`):

```cpp
constraint->setLinearLowerLimit(cinfo.linearLowerLimit);        // :1266
constraint->setLinearUpperLimit(cinfo.linearUpperLimit);        // :1267
constraint->setAngularLowerLimit(cinfo.angularLowerLimit);      // :1268
constraint->setAngularUpperLimit(cinfo.angularUpperLimit);      // :1269
for (int i = 0; i < 3; ++i) {                                   // :1270
    constraint->setStiffness(i,     cinfo.linearStiffness[i],  cinfo.linearStiffnessLimited);   // :1271
    constraint->setStiffness(i + 3, cinfo.angularStiffness[i], cinfo.angularStiffnessLimited);
    constraint->setDamping(i,       cinfo.linearDamping[i],    cinfo.springDampingLimited);     // :1272
    constraint->setDamping(i + 3,   cinfo.angularDamping[i],   cinfo.springDampingLimited);     // :1273
    constraint->setEquilibriumPoint(i,     cinfo.linearEquilibrium[i]);      // :1275
    constraint->setEquilibriumPoint(i + 3, cinfo.angularEquilibrium[i]);     // :1276
    constraint->setNonHookeanDamping(i,     cinfo.linearNonHookeanDamping[i]);    // :1278-1279
    constraint->setNonHookeanDamping(i + 3, cinfo.angularNonHookeanDamping[i]);
    constraint->setNonHookeanStiffness(i,     cinfo.linearNonHookeanStiffness[i]); // :1280-1281
    constraint->setNonHookeanStiffness(i + 3, cinfo.angularNonHookeanStiffness[i]);
    constraint->enableSpring(i,     cinfo.enableLinearSprings);    // :1283 (may undo the ctor's enable-all)
    constraint->enableSpring(i + 3, cinfo.enableAngularSprings);   // :1284
    constraint->enableMotor(i,     cinfo.linearMotors);            // :1286
    constraint->enableMotor(i + 3, cinfo.angularMotors);           // :1287
    constraint->setServo(i,     cinfo.linearServoMotors);          // :1288
    constraint->setServo(i + 3, cinfo.angularServoMotors);         // :1289
    constraint->setServoTarget(i,     cinfo.linearEquilibrium[i]);    // :1291-1292, HARDCODED to equilibrium
    constraint->setServoTarget(i + 3, cinfo.angularEquilibrium[i]);   // (TODO comment :1290)
    constraint->setTargetVelocity(i,     cinfo.linearTargetVelocity[i]);    // :1293
    constraint->setTargetVelocity(i + 3, cinfo.angularTargetVelocity[i]);   // :1294
    constraint->setMaxMotorForce(i,     cinfo.linearMaxMotorForce[i]);      // :1295
    constraint->setMaxMotorForce(i + 3, cinfo.angularMaxMotorForce[i]);     // :1296
    constraint->setParam(BT_CONSTRAINT_ERP,      cinfo.motorERP, i);  // :1298
    constraint->setParam(BT_CONSTRAINT_CFM,      cinfo.motorCFM, i);  // :1299
    constraint->setParam(BT_CONSTRAINT_STOP_ERP, cinfo.stopERP,  i);  // :1300
    constraint->setParam(BT_CONSTRAINT_STOP_CFM, cinfo.stopCFM,  i);  // :1301
    auto rotMotor = constraint->getRotationalLimitMotor(i);           // :1303-1308
    if (rotMotor) { rotMotor->m_motorERP = cinfo.motorERP; rotMotor->m_motorCFM = cinfo.motorCFM;
                    rotMotor->m_stopERP  = cinfo.stopERP;  rotMotor->m_stopCFM  = cinfo.stopCFM; }
}
constraint->getTranslationalLimitMotor()->m_bounce = cinfo.linearBounce;          // :1310
constraint->getRotationalLimitMotor(0)->m_bounce = cinfo.angularBounce[0];        // :1311
constraint->getRotationalLimitMotor(1)->m_bounce = cinfo.angularBounce[1];        // :1312
constraint->getRotationalLimitMotor(2)->m_bounce = cinfo.angularBounce[2];        // :1313
// commented-out m_limitSoftness = 1 block, :1314-1317, is dead.
```

Quirks the port must keep:

1. **`setParam` runs only for `i = 0..2` (linear axes).** The angular axes never get
   `BT_CONSTRAINT_ERP/CFM/STOP_ERP/STOP_CFM` via `setParam`; they get the same four
   values only through the direct `getRotationalLimitMotor(i)` field writes (`:1303-1308`).
   BodySlide is identical (`B/SystemBuilder.cpp:1498-1501` + the same rotMotor block).
2. **Servo target is hardcoded to the equilibrium point** (`:1291-1292`, TODO comment
   `:1290`); there is no XML servo-target field.
3. **Non-Hookean setters are FSMP-patched Bullet, not stock Bullet.**
   `setNonHookeanDamping` / `setNonHookeanStiffness` are added by the vendored port
   (`F/cmake/ports/bullet3/portfile.cmake`, which string-patches
   `btGeneric6DofSpring2Constraint.h/.cpp` in the Bullet 3.25 source at build time;
   see also `F/cmake/ports/bullet3/README.md`). Stock Bullet / stock Ammo.js does not
   have them — the JS port must implement the patched behaviour itself (the patch's
   solver formula is in the portfile: damping/stiffness scaled by `1 - factor*t`,
   `t = clamp(|error| / range, 0, 1)`).
4. Axis order is Bullet's: `0,1,2` = linear X,Y,Z; `3,4,5` = angular X,Y,Z (S2 §4).

### 3.4 Stiff-spring values (for completeness — the third constraint type)

`StiffSpringConstraintTemplate` defaults (`F/hdtSkyrimSystem.h:152-159`; BodySlide
`B/SystemBuilder.h:261-267`): `minDistanceFactor = 1`, `maxDistanceFactor = 1`,
`stiffness = 0`, `damping = 0`, `equilibriumFactor = 0.5`. XML
(`F/hdtSkyrimSystem.cpp:1323-1345`): `minDistanceFactor` / `maxDistanceFactor` /
`stiffness` / `damping` are `std::max(readFloat(), 0.0f)`; `equilibrium` is
`btClamped(readFloat(), 0.0f, 1.0f)`. Application (`:1407-1427`): the ctor sets
`m_minDistance = m_maxDistance = m_equilibriumPoint = |originA − originB|`
(`F/hdtSkinnedMesh/hdtStiffSpringConstraint.cpp:7-17`, S2 §2), then the loader does
`m_minDistance *= minDistanceFactor`, `m_maxDistance *= maxDistanceFactor`,
`m_stiffness = stiffness`, `m_damping = damping`,
`m_equilibriumPoint = m_minDistance * equilibriumFactor + m_maxDistance * (1 - equilibriumFactor)`
(`:1423-1427`). BodySlide identical (`B/SystemBuilder.cpp:1599-1618`).

## 4. `getMotorFactor` — NOT FOUND on disk

**Verdict: the definition is not in either clone, not in the vendored Bullet port, and
no Bullet source exists anywhere on this machine that was searched.**

Search performed:

- `grep -rn "getMotorFactor"` over the whole `fsmp/` and `bodyslide/` trees: exactly
  two hits, both the same call site — `F/hdtSkinnedMesh/hdtStiffSpringConstraint.cpp:92-93`
  and `B/hdt/hdtStiffSpringConstraint.cpp:94-95`. No declaration, no definition, no comment.
- `grep` over `F/cmake/ports/bullet3/` (portfile.cmake, the four `.diff` files, README.md,
  `usage`, vcpkg.json): no mention. The port's patches touch only
  `btGeneric6DofSpring2Constraint.h/.cpp` (non-Hookean springs), `btThreads.cpp`,
  `btQuickprof.h`, and CMake/export/OpenCL/tinyxml2 diffs.
- No Bullet headers/source on disk: no `btTypedConstraint.h` / `btRigidBody.h` under the
  ceiling tree; `/usr/include/bullet` absent; no vcpkg install on this VM. Bullet arrives
  only as a vcpkg fetch of `bulletphysics/bullet3` at build time, pinned to version
  **3.25** (`F/cmake/ports/bullet3/vcpkg.json`).

Closest verifiable statement (from the call site alone, `F/hdtSkinnedMesh/hdtStiffSpringConstraint.cpp:81-100`):

```cpp
btScalar mot_fact = getMotorFactor(distance, m_minDistance, m_maxDistance, m_targetVelocity,
                                   info->fps * info->erp);                                    // :92-93
info->m_constraintError[0] = mot_fact * m_targetVelocity
                             * (m_rbA.getInvMass() + m_rbB.getInvMass());                     // :94-95
info->m_lowerLimit[0] = -m_maxMotorForce;  info->m_upperLimit[0] = +m_maxMotorForce;          // :96-97
```

i.e. it is a helper callable unqualified from inside `StiffSpringConstraint::getInfo2`
(a `btTypedConstraint` subclass method), taking
`(currentDistance, minDistance, maxDistance, targetVelocity, fps*erp)` and returning a
`btScalar` that scales the motor target velocity into the solver-row error. Its
piecewise formula, its edge behaviour (at/beyond the limits, sign of the target velocity),
and even which Bullet file declares it are **not established from disk and are not
reconstructed here**. File to check: Bullet 3.25 release,
`src/BulletDynamics/ConstraintSolver/btTypedConstraint.h` / `btTypedConstraint.cpp`
(the `getMotorFactor` helper used by `btTypedConstraint` subclasses). Until that file is
read, the stiff-spring in-range branch cannot be ported exactly; S2 §8's per-frame
direct-force workaround stands, with the missing `mot_fact` (ERP-scaled motor factor)
as its known delta.

## 5. Scale trigger / caller — `ConstraintGroup::scaleConstraint()`

**Trigger: every `SkinnedMeshSystem::readTransform` call — i.e. once per frame (plus on
system add and on reset), unconditionally; each constraint then no-ops unless a bone
scale actually changed.** There is no scale-change event, listener, or dirty flag.

Call chain (FSMP):

- `SkinnedMeshSystem::readTransform(float timeStep)` (`F/hdtSkinnedMesh/hdtSkinnedMeshSystem.cpp:9-26`):
  early-out if `block_resetting` (`:11-13`); every bone `readTransform(timeStep)` (`:14-16`);
  then `i->scaleConstraint()` for every top-level constraint (`:18-20`) and
  `i->scaleConstraint()` for every constraint group (`:22-24`).
- `ConstraintGroup::scaleConstraint()` (`F/hdtSkinnedMesh/hdtConstraintGroup.h:9-14`)
  loops `m_constraints` and calls each member's `scaleConstraint()`.
- `SkinnedMeshSystem::readTransform` itself is called: per frame from
  `SkyrimPhysicsWorld::doUpdate` (`F/hdtSkyrimPhysicsWorld.cpp:125`, via
  `SkinnedMeshWorld::readTransform`, `F/hdtSkinnedMesh/hdtSkinnedMeshWorld.h:30-45` —
  `prepareForRead` runs synchronously for all systems first, then the per-system
  `readTransform`s run in parallel); on system add (`F/hdtSkinnedMesh/hdtSkinnedMeshWorld.cpp:101`,
  `readTransform(prepareForRead(RESET_PHYSICS))`); and on reset
  (`F/hdtSkyrimPhysicsWorld.cpp:322`, `resetSystems()`).
- Guard (identical in all three implementations — stiff-spring
  `F/hdtSkinnedMesh/hdtStiffSpringConstraint.cpp:24-25`, cone-twist `:24-25` in
  `F/hdtSkinnedMesh/hdtConeTwistConstraint.cpp`, generic-6DoF
  `F/hdtSkinnedMesh/hdtGeneric6DofConstraint.cpp:27-28`): read both bones'
  `m_currentTransform.getScale()`; if both are `btFuzzyZero`-equal to the stored
  `m_scaleA` / `m_scaleB` (initialised to `1`, `F/hdtSkinnedMesh/hdtBoneScaleConstraint.cpp:7-10`),
  return immediately. So the per-frame call is cheap when nothing scaled, and the
  rescaling (S2 §5: stiff-spring distances × factor, stiffness/damping × factor³;
  cone-twist frame origins × per-bone ratio; 6DoF origins/equilibrium/limits × factor,
  linear stiffness × factor³, angular stiffness × factor⁵) runs exactly when a bone's
  uniform scale changed since the last call. The scale itself originates in
  `SkyrimBone::readTransform` (§7) from the Ni node's scale.

BodySlide is the same: identical `SkinnedMeshSystem::readTransform`
(`B/hdt/hdtSkinnedMeshSystem.cpp:11-27`); its `Controller::Step` calls
`world.readTransform(fixedTimeStep)` once per fixed tick (`B/Controller.cpp:506`),
so the trigger there is once per tick (up to 3 ticks per `Step`).

## 6. `Vertex::sortWeight` ordering

Definition, FSMP (`F/hdtSkinnedMesh/hdtVertex.cpp:5-15`) — byte-identical in BodySlide
(`B/hdt/hdtVertex.cpp:7-17`); declared `F/hdtSkinnedMesh/hdtVertex.h:29` (`B/hdt/hdtVertex.h:31`):

```cpp
void Vertex::sortWeight()
{
    for (int i = 0; i < 4; ++i) {
        for (int j = 0; j < 3; ++j) {
            if (m_weight[j] < m_weight[j + 1]) {
                std::swap(m_weight[j], m_weight[j + 1]);
                std::swap(m_boneIdx[j], m_boneIdx[j + 1]);
            }
        }
    }
}
```

- **Sort key: weight descending, nothing else.** Four bubble-sort passes over the four
  `(weight, boneIdx)` pairs; a pair swaps iff the left weight is **strictly less** than
  the right (`<`, not `<=`). There is **no bone-index tiebreak**: equal weights are never
  swapped, so ties keep their original relative order (stable as a consequence of the
  strict comparison, not by design — no tiebreak code exists).
- **Called once per body, at load, never per frame:** `F/hdtSkyrimSystem.cpp:827-828`
  (`for (auto& i : body->m_vertices) i.sortWeight();` at the end of `generateMeshBody`,
  after all vertices of all merged meshes are filled) and `B/SystemBuilder.cpp:1009`
  (same position). Purpose in context: the skinning loop stops at the first weight
  `< FLT_EPSILON` (S2 §7), so sorting puts zero/near-zero weights last.
- Caveats the port must keep: weights beyond `bonesPerVertex` are zeroed on the AVX2 path
  (`F/hdtSkyrimSystem.cpp:813-816`; the scalar path relies on `Vertex()` zeroing the
  struct, `F/hdtSkinnedMesh/hdtVertex.h:10-15`); `m_boneIdx` slots beyond `bonesPerVertex`
  are never written and stay `0` — after the sort they sit at the end only because their
  weight is `0`, not because their index is meaningful.

## 7. Per-bone `readTransform` / `writeTransform` — exact bodies (S1 open item, closed)

`RESET_PHYSICS = -10.0f` (`F/hdtSkyrimPhysicsWorld.h:10`; BodySlide `B/hdt/hdtSkinnedMeshBone.h:14`).
`convertNi` (`F/hdtConvertNi.h`): `NiTransform` → `btQsTransform` by copying
`rotate` → basis, `translate` → origin, `scale` → scale — **no axis swap**.
`scaleSkyrim = 1 / 0.01425f` is in the same header (gravity scale, S1 §3).

### 7.1 `SkyrimBone::readTransform(float timeStep)` (`F/hdtSkyrimBone.cpp:23-90`)

In order:

1. `oldScale = m_currentTransform.getScale()` (`:25`); then
   `m_currentTransform = convertNi(m_node->world)` (`:27`) — **the whole animated
   pose (rotation + translation + node scale) is copied into `m_currentTransform`
   on every call, for every bone, dynamic or kinematic**.
2. `current = m_rig.getWorldTransform()` (`:29`); `isStaticOrKinematic` (`:30`);
   `scaleChanged = !btFuzzyZero(newScale - oldScale)` (`:31`).
3. If the scale changed (`:33-49`):
   - `factor = oldScale / newScale` (`:34`).
   - Only if NOT static/kinematic (`:35-44`): `factor2 = factor²`, `factor3 = factor³`,
     `factor5 = factor⁵`; `inertia = m_rig.getInvInertiaDiagLocal()`; then
     `m_rig.setMassProps(1.0f / (m_rig.getInvMass() * factor3), btVector3(1, 1, 1))`
     (`:41`) — i.e. new mass = old mass / factor³ (mass ∝ scale³) — followed by
     `m_rig.setInvInertiaDiagLocal(inertia * factor5)` (`:43`, inertia ∝ scale⁵);
     `m_rig.updateInertiaTensor()` (`:44`). Note the `(1,1,1)` inertia argument to
     `setMassProps` is immediately overwritten by the next line; the surviving
     inverse inertia is the old one × factor⁵.
   - For ALL bones, kinematic included (`:45-48`): `invFactor = 1.0f / factor`;
     `m_localToRig.getOrigin() *= invFactor`; `m_rigToLocal.getOrigin() *= invFactor`;
     `m_rig.getCollisionShape()->setLocalScaling(setAll(newScale))` — uniform
     `(newScale, newScale, newScale)` scaling on the Bullet shape.
4. `dest = m_currentTransform.asTransform() * m_localToRig` (`:51`) — the target rig
   transform: animated pose composed with the centre-of-mass offset. (`asTransform()`
   drops the scale; scale lives only in the shape scaling above and in
   `m_currentTransform`.)
5. **Reset / teleport path** — `if (timeStep <= RESET_PHYSICS)` (`:52-61`): `setWorldTransform(dest)`,
   `setInterpolationWorldTransform(dest)`, linear/angular velocity **and**
   interpolation linear/angular velocity all set to zero, `updateInertiaTensor()`.
   The rig is teleported exactly onto the animated pose with no velocity.
6. **Kinematic path** — `else if (isStaticOrKinematic)` (`:62-70`): velocities are
   *derived* from the pose delta:
   `btTransformUtil::calculateVelocity(current, dest, timeStep, linVel, angVel)`,
   then `setLinearVelocity` / `setAngularVelocity` / `setInterpolationLinearVelocity` /
   `setInterpolationAngularVelocity` to those values. (Bullet's `calculateVelocity`
   body is not on disk — Bullet 3.25 `btTransformUtil` — but the call and its
   arguments are exact.) The rig's world transform itself is **not** set here; the
   kinematic body is moved by Bullet integrating these velocities
   (`integrateTransforms`, S1 §1.5).
7. **Dynamic path — nothing.** There is no `else` branch for a live dynamic bone:
   the rig keeps its simulated pose; only `m_currentTransform` (step 1) was updated.
   The commented-out `else` block (`:71-89`) — a NaN-determinant guard that would
   teleport a dynamic bone — is dead code.
8. `readTransform` never touches forces and never writes back to the node.

### 7.2 `SkyrimBone::writeTransform()` (`F/hdtSkyrimBone.cpp:92-141`)

```cpp
auto transform = m_rig.getWorldTransform() * m_rigToLocal;              // :94
m_currentTransform.setBasis(transform.getBasis());                      // :96
m_currentTransform.setOrigin(transform.getOrigin());                    // :97
// scale is NOT updated here — it stays whatever readTransform last read from the node
m_node->world.rotate = convertBt(transform.getBasis());                 // :99
m_node->world.translate = convertBt(transform.getOrigin());             // :100
m_node->world = m_node->world;                                          // :101, sic — self-assignment, with the
                                                                        //   comment "Todo: Look into why the hell
                                                                        //   we're doing this lol?"
```

Then, by `m_forceUpdateType` (set in the ctor, `:20`, from
`GetForceUpdateTypeFromName(m_name)`, `F/hdtForceUpdateList.cpp:73-91`):

- type `1` — node name in the weapon/shield list (`F/hdtForceUpdateList.cpp:3-17`:
  `WeaponAxe/Mace/Sword/Dagger/Back/Bow`, `QUIVER`, left-hand variants, `ShieldBack`,
  `WeaponStaff/StaffLeft`): `updateTransformUpDown(m_node, false)` (`:104-105`).
- type `2` — `MOV`-prefixed name in `nodes_mov` (`:19-71`, ~50 `MOV …Default/Reverse/
  OnBack/SWP/FSM/NMD/…` entries): every child gets `child->world = m_node->world`
  then `updateTransformUpDown(child, false)` (`:106-121`).
- type `0` (everything else): nothing further.

Notes: the commented-out early return `if (m_rig.isStaticOrKinematicObject()) return;`
(`:93`) is dead — the skip actually happens in the caller (§7.3). `writeTransform`
does **not** recompute the node's local transform (that code is commented out,
`:131-137`), does not touch the rig, and writes **world** rotation + translation only
(no scale write-back).

### 7.3 System-level callers

- `SkinnedMeshSystem::readTransform` (`F/hdtSkinnedMesh/hdtSkinnedMeshSystem.cpp:9-26`):
  early-out if `block_resetting`; all bones, then `scaleConstraint()` on constraints
  then groups (§5). `writeTransform` (`:27-36`): **skips bones whose rig
  `isKinematicObject()`** (`:30-32`); only dynamic bones get `writeTransform()`.
- World level (`F/hdtSkinnedMesh/hdtSkinnedMeshWorld.h:30-49`): `readTransform` runs
  `prepareForRead` synchronously for all systems first (comment: "must be ran
  synchronously to avoid race issues"), then the per-system reads in parallel;
  `writeTransform` is a plain sequential loop.
- Frame-level callers (S1 §1, line numbers re-verified by grep): per-frame read
  `F/hdtSkyrimPhysicsWorld.cpp:125`; add-time reset read
  `F/hdtSkinnedMesh/hdtSkinnedMeshWorld.cpp:101`; `resetSystems()`
  `F/hdtSkyrimPhysicsWorld.cpp:322`; writes at `F/hdtSkyrimPhysicsWorld.cpp:354, 382, 429`
  (suspended-frame write, FrameSyncEvent write, and the second sync path).

### 7.4 BodySlide differences

- `PreviewBone::readTransform` (`B/SystemBuilder.cpp:65-95`): **drops the whole
  scale-change branch** — comment says scale is treated as constant `1`
  (`poseScale` ignored); pose source is `m_rootMotion * animBone->xformPoseToGlobal`
  instead of the Ni node; the reset and kinematic-velocity branches are otherwise
  identical. `PreviewBone::writeTransform` (`:96-115`): does its **own** kinematic
  early-return (`if (m_rig.isKinematicObject()) return;`) and publishes the simulated
  pose to the controller's override map as `rootMotion.inverseTimes(transform)`,
  instead of writing a node world transform.
- `ProbeBone` (`B/SystemBuilder.cpp:122-152`): a kinematic sphere driven by the cursor
  position; its `readTransform` always takes the velocity branch (not only when
  kinematic — it always is), so the probe sweeps instead of teleporting.
- `Controller::Step` (`B/Controller.cpp:469-513`): fixed `1/60` ticks, max 3 per call,
  leftover time **carried** (unlike FSMP, which zeroes the accumulator — S1 §1.3);
  per tick: `readTransform` → grab forces → translation offset → `stepSimulation` →
  restore offset → `writeTransform`.

## 8. JS port — must reproduce exactly vs Skyrim-only

### Must reproduce exactly

1. **Bone construction info = the template.** `BoneTemplate` extends the Bullet
   construction info with mass `0`, motionState `null`, shape `btEmptyShape`
   (§1.1). In JS/Ammo.js: `new Ammo.btRigidBodyConstructionInfo(mass, motionState,
   shape, localInertia)` with those exact arguments when the XML supplies nothing;
   then overwrite the fields in §1.2 from XML. **Do not invent a default sphere.**
2. **XML → ci field map (§1.2), including the clamps**: gravity-factor `[0,1]`,
   wind-factor `≥ 0`, cone spans `≥ 0`, softness/bias/relaxation `[0,1]`, stiff-spring
   factors/stiffness/damping `≥ 0`, equilibrium `[0,1]`. Mass has no clamp.
3. **Shape table (§1.3)**: `ref/box/sphere/capsule/hull/cylinder/compound`, margin
   default `0` where read, no margin read for sphere/capsule, `nullptr` (no bone
   shape → keep `btEmptyShape`) on unknown type / empty hull / empty compound /
   negative cylinder dims.
4. **Kinematic rule**: mass `0` ⇒ `CF_KINEMATIC_OBJECT`, else flags `0`
   (`F/hdtSkyrimBone.cpp:10-14`); bones `DISABLE_DEACTIVATION` and group/mask `0,0`,
   meshes `1,1`, constraints `disableCollisions=true` (§1.6).
5. **Gravity factor applied per frame in `applyGravity`** (`m_gravity * factor`),
   not at construction (§1.7). Margin-multiplier is a skinning multiplier, not a
   Bullet margin. COM transform → `localToRig` / inverse `rigToLocal` (§1.7).
6. **Skin-created bone asymmetry (§1.7)**: bones created from skin data get the
   unnamed-default `ci` values but identity COM, margin/gravity/wind `1.0`, and are
   seated only by the add-time reset read — reproduce this, do not "fix" it by
   copying the COM fields.
7. **Cone-twist**: exactly one `setLimit(swingSpan1, swingSpan2, twistSpan,
   limitSoftness, biasFactor, relaxationFactor)` with defaults `0,0,0,1.0,0.3,1.0`;
   motor off (§2).
8. **Generic 6DoF**: limits first, then the per-axis loop in the exact order of §3.3,
   including: `setParam` ERP/CFM **only on axes 0–2** with the rotMotor direct field
   writes for the angular axes; servo target hardcoded to equilibrium; bounce written
   to the limit motors' `m_bounce`; defaults of §3.1 (linear/angular lower `(1,1,1)`,
   upper `(-1,-1,-1)`, stiffness/damping/equilibrium/bounce `0`, springs enabled,
   `*Limited` flags true, motors/servo off, `motorERP 0.9`, `motorCFM 0`,
   `stopERP 0.2`, `stopCFM 0`). **Non-Hookean setters are patched Bullet** — implement
   the portfile's formula, do not expect it in stock Ammo.js.
9. **Stiff-spring loader math (§3.4)**: ctor distance = current bone-origin distance;
   `min/max *= factor`, `stiffness/damping` assigned, `equilibrium =
   min*eqF + max*(1-eqF)`.
10. **Scale trigger (§5)**: call `scaleConstraint()` on every constraint and group
    after every per-frame `readTransform`, with the fuzzy-equal early-return; the
    rescale factors of S2 §5.
11. **`sortWeight` (§6)**: bubble sort, weight descending, strict `<`, no tiebreak,
    once per body at load after all vertices are filled.
12. **`readTransform` / `writeTransform` (§7)**: copy animated pose (rot+pos+scale)
    into `currentTransform` every call; scale-change branch with mass ∝ scale³
    (`1/(invMass·factor³)`), inverse inertia × factor⁵, COM origins × `1/factor`,
    shape local scaling `(newScale)³`; reset path teleports rig + zeroes all four
    velocities when `timeStep <= -10.0f`; kinematic path derives velocities from the
    pose delta via `calculateVelocity`; dynamic bones untouched on normal frames;
    `writeTransform` writes world rot+pos only, skips kinematic bones at the system
    level, and does the type-1/type-2 force-update fan-out for weapon/`MOV` nodes.
13. **`<collision-filter>` is dead (§1.6)** — parse and store it if you want
    round-trip fidelity, but it must not affect any group/mask.

### Skyrim-only — droppable (or replaceable by a JS equivalent)

- `RE::NiNode` / `convertNi` / `convertBt` / `updateTransformUpDown` / Havok
  reference-pose neutralisation at load (`F/hdtSkyrimSystem.cpp:260-290`) /
  `PlayerCharacter` / `PlayerCamera` / `ActorManager` — engine bindings. The JS host
  supplies the animated pose and consumes the simulated world transform instead.
- `prepareForRead`'s player-camera branch (S1 §4) and the `m_resetPc` / weapon-sheathed
  / first-person logic — Skyrim-player behaviour, not loader behaviour.
- Force-update types 1/2 (`hdtForceUpdateList.cpp`, §7.2) — weapon/`MOV` node names
  are Skyrim skeleton names. Keep the *mechanism* (post-write fan-out to children)
  only if the JS skeleton has an equivalent attachment concept; the name lists go.
- `dhdtPapyrusFunctions.cpp:114` kinematic toggle — a Papyrus/scripting API, not
  part of loading. (If the JS host wants it, the semantics are: flip
  `CF_KINEMATIC_OBJECT`, wipe velocities/forces, `updateConstraintsForBone`.)
- BodySlide-only: `PreviewBone`/`ProbeBone`, `rootMotion`, pose-override map,
  `Controller::Step`'s carried-leftover fixed-tick loop — preview-tool behaviour,
  not FSMP behaviour. Note the one deliberate difference: BodySlide carries leftover
  time across frames where FSMP zeroes the accumulator (S1 §1.3) — do not copy the
  BodySlide variant into the FSMP port.
- `m_shapeRefs` / `m_shapes` lifetime bookkeeping — a C++ ownership detail; the JS
  port needs the equivalent (keep shapes alive while bones reference them) but not
  the same structures.

## 9. Gaps / NOT established (do not fill by guessing)

1. **`getMotorFactor` formula — NOT FOUND.** Definition absent from both clones, from
   the vendored Bullet port, and from the machine (§4). Check Bullet 3.25
   `src/BulletDynamics/ConstraintSolver/btTypedConstraint.h/.cpp`. Until read, the
   stiff-spring in-range branch is not exactly portable.
2. **Bullet `ci` defaults when XML omits a bone field — NOT ESTABLISHED on disk.**
   Mass/inertia/damping/friction/restitution/rolling-friction defaults live in
   Bullet 3.25 `btRigidBody.h` (`btRigidBodyConstructionInfo` ctor) — not on disk (§1.5).
   Same for sphere/capsule shape margins and any damping inside `btConeTwistConstraint::setLimit`.
3. **`btTransformUtil::calculateVelocity` body — NOT on disk.** Call and arguments are
   exact (§7.1 step 6); the velocity derivation itself is Bullet 3.25
   `src/LinearMath/btTransformUtil.h/.cpp` (or the header-inline version in that release).
4. **`btFuzzyZero` threshold** — used for the scale-change test (§7.1) and the
   `scaleConstraint` early-return (§5). Its numeric epsilon is a Bullet constant, not
   defined in the clones; check Bullet 3.25 `btScalar.h` / `btVector3.h`.
5. **`setMassProps(mass, (1,1,1))` + `setInvInertiaDiagLocal(inertia*factor5)` ordering
   (§7.1 step 3)** is quoted verbatim from the code, but what `setMassProps` does to
   the inverse inertia tensor internally (before the overwrite) is Bullet-side; check
   `btRigidBody.cpp` if the JS port reimplements rather than calls Ammo's `setMassProps`.
6. **Whether `m_canCollideWithBone` / `m_noCollideWithBone` on the *template* are ever
   consumed by the loader** — no: the loader never copies them onto the bone (§1.7),
   and the only consumer found is the bone-side `canCollideWith` (S2 §1) reading the
   bone's own (empty) lists. If a shipped XML relies on bone-level collide lists, the
   path by which they reach a bone is not in the loader code read here — flag for the
   parent, do not assume.
7. **XSD-ONLY bone/constraint children** (S3 §1.5): the full per-element field inventory
   still needs `hdtSMP64.xsd`/`.sch` from an FSMP install; this lane closes only the
   fields the loader code reads.
