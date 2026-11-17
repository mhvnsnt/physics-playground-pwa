# S2 — Bones / Constraints / Colliders (W10 FSMP port)
Study lane S2. Scope: ONLY the 19 files listed in the brief, under
`src/bodyslide/src/physics/hdt/` (prefix `hdt/` below, `H=`hdtBulletHelper.h).
All citations are `file:line`. No XML loader, world, algorithm or
`hdtBone.h` was read — anything those files own is marked NOT-IN-SCOPE
below, not guessed.

## 0. Conventions / units
- Single precision only: `static_assert(sizeof(btScalar)==sizeof(float))` (H:41-42).
  JS port: Float32 everywhere; do not use float64 accumulators for parity.
- `btQsTransform` (H:212,257,287-297): quaternion `m_basis` + `m_originScale`
  = `(origin.xyz, scale)` in one `btVector4`; `getScale()=m_originScale[3]`,
  default scale 1. Composition:
  `(q1,t1,s1)*(q2,t2,s2) = (q1*q2, t1 + quatRotate(q1, t2*s1), s1*s2)`;
  applied to a point: `t + quatRotate(q, p*s)`.
  `RESET_PHYSICS = -10.0f` (hdtSkinnedMeshBone.h:14): any `timeStep <= -10`
  means "teleport to kinematic pose, no dynamics" (comment hdtSkinnedMeshBone.h:11-13).
- Length unit: no conversion exists in these files; distances are in whatever
  length unit the caller feeds `btRigidBodyConstructionInfo`/transforms.
  Stiffness therefore has units force/length (kg/s^2 in SI), damping
  force/(length/time) (kg/s in SI) — see §2. The Generic6Dof comment agrees:
  "target k = ma / x (kg/s^2)" (hdtGeneric6DofConstraint.cpp:45).

## 1. Physics bone -> Bullet rigid body
### What the bone class holds
`SkinnedMeshBone` (hdtSkinnedMeshBone.h:23-42) is a thin wrapper; it does
NOT build the body:
- `IDStr m_name` (:23); `btRigidBody m_rig` (:29) — the whole body, by value.
- `btTransform m_localToRig` / `m_rigToLocal` (:30-31), both identity at
  construction (hdtSkinnedMeshBone.cpp:11-12).
- `btQsTransform m_currentTransform` (:32), scale initialised to 1 (:13 in .cpp).
- Multipliers, all default 1.0 except as noted: `m_marginMultipler` (sic, :24,
  set `=1.0f` in .cpp:15), `m_boudingSphereMultipler` (sic) `=1.0f` (:25),
  `m_gravityFactor = 1.0f` (:26), `m_windFactor = 1.0f` (:27; comment: XML
  `<wind-factor>`, multiplier on global wind force, 0 = none, 2 = double).
- Collision name lists: `m_canCollideWithBone`, `m_noCollideWithBone` (:34-35).
- Pure virtuals `readTransform(float timeStep)` / `writeTransform()` (:37-38)
  — the kinematic<->dynamic sync lives in subclasses, NOT in these files.
  No rest pose, no parent link, no joint limits are stored on this class.
  Rest pose is implicit in `m_currentTransform` at construction time and in
  the `SkinnedBone::vertexToBone` stored on the body (§7).

### Construction — shape / mass / inertia / damping / activation: NOT HERE
Ctor (hdtSkinnedMeshBone.cpp:8-18) takes `const IDStr& name` and a caller-built
`btRigidBody::btRigidBodyConstructionInfo& ci` and does only
`m_rig(ci)`, identity transforms, `m_currentTransform.setScale(1)`,
`m_marginMultipler=1.0f`, `m_rig.setUserPointer(this)`. So in these files there
is **no** shape (`btSphereShape`/`btCapsuleShape`/etc. never appears), **no**
mass, **no** `calculateLocalInertia`, **no** `setDamping`,
**no** `setActivationState`/`DISABLE_DEACTIVATION`, **no** friction/restitution,
**no** collision group/mask on the bone. All of that is inside `ci` as built
by the (out-of-scope) XML/world loader. Do not invent a default shape or mass
for the JS port from this lane; the follow-up lane must read the loader.
The only kinematic test visible here is `m_rig.isStaticOrKinematicObject()`
(hdtSkinnedMeshBody.cpp:198,210) — used to mark `SkinnedBone::isKinematic`.

### Per-frame bone update
`internalUpdate()` (hdtSkinnedMeshBone.cpp:20-25):
`t = m_rigToLocal * m_rig.getInterpolationWorldTransform();`
`m_currentTransform.setBasis(t.getBasis()); m_currentTransform.setOrigin(t.getOrigin());`
i.e. the rig transform is pulled back into local (bone) space; scale is NOT
updated here — scale comes from `readTransform`/kinematic pose.

### Bone-bone collision filter (name based, not Bullet groups)
`canCollideWith(rhs)` (hdtSkinnedMeshBone.cpp:27-36):
- if `m_canCollideWithBone` non-empty → whitelist: collide iff `rhs->m_name`
  is in the list;
- else → blacklist: collide iff `rhs->m_name` is NOT in `m_noCollideWithBone`.
Asymmetric by construction (only `this` side's lists are consulted).

## 2. Stiff spring constraint — the exact math
Class: `StiffSpringConstraint : BoneScaleConstraint, btTypedConstraint`
(hdtStiffSpringConstraint.h). Custom solver constraint (`MAX_CONSTRAINT_TYPE`,
.cpp:8). `setParam`/`getParam` are no-ops returning 0 (.h: setParam/getParam)
— no ERP/CFM override.

### Parameters (hdtStiffSpringConstraint.h)
`float m_minDistance, m_maxDistance, m_stiffness, m_damping, m_equilibriumPoint;`
protected `float m_oldDiff;` (previous frame's `delta`).

### Defaults (ctor, .cpp:7-17)
`distance = |originA - originB|` from `m_currentTransform` at construction;
`m_equilibriumPoint = m_minDistance = m_maxDistance = distance;`
`m_oldDiff = 0; m_stiffness = 0; m_damping = 0;`
(The commented-out `m_minDistance *= 0.8; m_maxDistance /= 0.8;` at :15-16
is dead — default band is a single point, i.e. a rigid distance unless the
loader widens it.)

### Solver row — `getInfo1` (.cpp:42-51)
Positions in local space: `a = boneA.m_rigToLocal * rbA.getWorldTransform()`,
same for `b`; `a2b = a.origin - b.origin; distance = |a2b|`.
`info->m_numConstraintRows = !btFuzzyZero(distance); info->nub = 0;`
One row, only if the bones are not coincident.

### Solver row — `getInfo2` (.cpp:53-118)
`dir = a2b.normalized()`; Jacobians are pure linear, no angular part:
`J1linearAxis = dir`, `J2linearAxis = -dir` (:61-66).
Limit selection (:68-79):
- `distance < m_minDistance` → `currentLimit=2`, `err = distance - m_minDistance` (<0);
- `distance > m_maxDistance` → `currentLimit=1`, `err = distance - m_maxDistance` (>0);
- else `currentLimit=0, err=0`.

**In-range (spring) branch** (:81-100) — this is the "stiff spring":
```
delta = distance - m_equilibriumPoint
vel   = (delta - m_oldDiff) * info->fps            // d(delta)/dt, fps = 1/dt
force = (delta + m_oldDiff) * 0.5 * m_stiffness    // trapezoidal Hooke, NOT delta*k
friction = m_damping * vel
force += (force*friction < 0) ? clamp(friction, -|force|, |force|) : friction
       // damping may shrink but never reverse the spring force
velFactor      = info->fps / info->m_numIterations
m_targetVelocity = velFactor * force
m_maxMotorForce  = |force| / info->fps
mot_fact = getMotorFactor(distance, m_minDistance, m_maxDistance,
                          m_targetVelocity, info->fps * info->erp)
info->m_constraintError[0] = mot_fact * m_targetVelocity
                             * (rbA.getInvMass() + rbB.getInvMass())
info->m_lowerLimit[0] = -m_maxMotorForce
info->m_upperLimit[0] = +m_maxMotorForce
m_oldDiff = delta
```
`getMotorFactor` is a Bullet `btTypedConstraint` helper — its definition is
NOT in the listed files, so its piecewise formula is NOT cited here (gap for
the port; see §8). "Stiff" vs an ordinary spring: it is not a
`btGeneric6DofSpring2Constraint` spring and not a direct force — it is a
single motorised solver row whose target velocity is proportional to the
spring force, capped by `|force|/fps`, with the damping term clamped so it
cannot flip the force sign. Note the force uses the *average* of current and
previous stretch `(delta+m_oldDiff)/2`, and `m_oldDiff` is updated only in
this branch.

**Out-of-range (hard limit) branch** (:101-117):
```
k = info->fps * info->erp
info->m_constraintError[0] = k * currentLimitError
if (m_minDistance == m_maxDistance):  limits [-inf, +inf]   // both sides at once
elif currentLimit==1 (too far):       limits [-inf, 0]
else (currentLimit==2, too close):    limits [0, +inf]
```
i.e. a one-sided ERP position correction, not a spring.

### Scale behaviour — see §5 (stiffness/damping scale as factor^3).

## 3. Cone twist constraint
Class: `ConeTwistConstraint : BoneScaleConstraint, btConeTwistConstraint`
(hdtConeTwistConstraint.h). Ctor (hdtConeTwistConstraint.cpp:7-16):
base `btConeTwistConstraint(a->m_rig, b->m_rig, identity, identity)`, then
```
fa = a->m_rigToLocal * frameInA;  fb = b->m_rigToLocal * frameInB;
setFrames(fa, fb);
enableMotor(false);   // "motor temporary not support"
```
So the anchor frames supplied by the caller (in bone-local space) are
converted into rig space by left-multiplying with each bone's `m_rigToLocal`
— the frames are stored on the *rigid bodies*, not on the bones.
**Parameters set in this file: none.** No `setLimit` call, no swing/twist
span, no softness, bias factor, relaxation factor, damping or motor target
appears here. Those values are either Bullet `btConeTwistConstraint`
defaults or set by the out-of-scope loader after construction — a port must
not invent them from this lane. The only behavioural choice made here is
motor OFF.
Scale: `scaleConstraint()` (:18-33) scales only the frame *origins*:
`frameA.origin *= newScaleA/m_scaleA`, same for B, then `setFrames`; the
frame orientations and the (externally set) swing/twist limits are untouched.

## 4. Generic 6DoF constraint
Class: `Generic6DofConstraint : BoneScaleConstraint, btGeneric6DofSpring2Constraint`
(hdtGeneric6DofConstraint.h). Ctor (hdtGeneric6DofConstraint.cpp:7-23):
base `btGeneric6DofSpring2Constraint(a->m_rig, b->m_rig, identity, identity, RO_XYZ)`
(rotation order XYZ), then the same `rigToLocal * frameIn` conversion and
`setFrames(fa, fb)` as §3, then:
```
for (int i = 0; i < 6; ++i) enableSpring(i, true);
```
i.e. **all six axes are sprung** (Bullet axis order: 0,1,2 = linear X,Y,Z;
3,4,5 = angular X,Y,Z). No limit is set in this file: no
`setLinearLowerLimit`/`setLinearUpperLimit`, no `setAngularLowerLimit`/
`setAngularUpperLimit`, no stiffness/damping/equilibrium assignment.
The commented-out `m_linearLimits.m_stopERP.setValue(0.1f,0.1f,0.1f)` (:18)
is dead. Which axes are locked vs free is therefore decided entirely by the
limits the loader writes into `m_linearLimits`/`m_angularLimits` afterwards
(out of scope) — from this file the only statement possible is "6DoF-Spring2,
RO_XYZ, spring enabled on all 6 axes". The members the loader/scaler touches
are `m_linearLimits.m_equilibriumPoint` (btVector3),
`m_linearLimits.m_springStiffness` (btVector3), `m_linearLimits.m_upperLimit` /
`.m_lowerLimit` (btVector3), and `m_angularLimits[0..2].m_springStiffness`
(scalar per axis) — see §5.
Scale: §5.

## 5. Bone scale constraint — what it does, when it fires
`BoneScaleConstraint` (hdtBoneScaleConstraint.h:12-23) is the common base of
all three constraints above. It stores `m_boneA, m_boneB`,
`btTypedConstraint* m_constraint`, and the last-seen scales
`m_scaleA, m_scaleB`, both initialised to 1 (hdtBoneScaleConstraint.cpp:7-10).
Pure virtual `scaleConstraint()`; `ConstraintGroup::scaleConstraint()`
(hdtConstraintGroup.h:10-15) loops `m_constraints` and calls each one.
**Trigger:** no caller of `ConstraintGroup::scaleConstraint()` is in the
listed files, so the exact trigger (per-frame? on scale change?) is NOT
established here. What IS established is the guard every implementation
shares: read both bones' `m_currentTransform.getScale()`; if both are
fuzzy-equal to the stored scales, return immediately (e.g.
hdtStiffSpringConstraint.cpp:24-25). So it is idempotent and cheap when
nothing scaled; it fires (does work) exactly when a bone's uniform scale
has changed since the last call.

Per-type rescaling (all use inverse-mass-weighted factors):
- **StiffSpring** (.cpp:19-40): `w0=invMassA, w1=invMassB`;
  `factor = (newScaleA/m_scaleA*w0 + newScaleB/m_scaleB*w1)/(w0+w1)`;
  `factor3 = factor^3`; `m_minDistance, m_maxDistance, m_equilibriumPoint *= factor`;
  `m_stiffness, m_damping *= factor3`; store new scales.
- **ConeTwist** (.cpp:18-33): only frame origins scale, per-bone ratios
  (`newScaleA/m_scaleA`, `newScaleB/m_scaleB`); limits untouched.
- **Generic6Dof** (.cpp:25-55): `factorA=newScaleA/m_scaleA`,
  `factorB=newScaleB/m_scaleB`;
  `factor=(factorA*w0+factorB*w1)/(w0+w1)`, `factor2=factor^2`,
  `factor3=factor^3`, `factor5=factor3*factor2`;
  frame origins scale by their own `factorA`/`factorB`;
  `m_linearLimits.m_equilibriumPoint *= factor`;
  `m_linearLimits.m_springStiffness *= factor3` (comment: k = ma/x);
  `m_linearLimits.m_upperLimit/m_lowerLimit *= factor`;
  `m_angularLimits[i].m_springStiffness *= factor5` for i=0..2
  (angular stiffness scales as length^5: torque/angle ~ k·L^2·L^3).

## 6. Colliders
### What a "collider" is here — NOT a Bullet shape
`Collider` (hdtCollider.h:17-36) is a 16-byte struct: a union of one vertex
index (`U32 vertex`, "vertexshape") or three (`U32 vertices[3]`,
"triangleshape"), plus `float flexible`. There is **no sphere/capsule/box/
convex fitting anywhere in these files**. Collision geometry is a per-
collider **AABB** (see §7) organised in a `ColliderTree` (hdtCollider.h:38-87):
`Aabb aabbAll / aabbMe`, `isKinematic`, `numCollider/dynCollider/dynChild`,
`children`, `colliders`, `key`. `insertCollider(keys, keyCount, c)` (: .cpp:11-25)
walks/creates at most 4 tree levels keyed by bone indices.

### The two collider types (hdtSkinnedMeshShape.h)
- `PerVertexShape`: one collider per mesh vertex; `getBonePerCollider()=4`
  (:52); bone weight/index of collider `c`, slot `i`: vertex `c->vertex`,
  `m_weight[i]` / `getBoneIdx(i)` (:53-54); `baryCoord` returns `(1,1,1)`
  (:55), `baryWeight` returns 1 (:56). `ShapeProp { float margin = 1.0f }` (:63-65).
- `PerTriangleShape`: one collider per mesh triangle; `getBonePerCollider()=12`
  (:79) — 3 vertices × 4 weights; slot `i` maps to vertex
  `c->vertices[i/4]`, weight slot `i%4` (:80-81). `baryCoord` is the true
  barycentric coordinate from cross-product sub-areas (:82-102); `baryWeight(w,i)=w[i/4]`
  (:103). `ShapeProp { float margin = 1.0f; float penetration = 1.f }` (:111-114).
  It also owns a secondary `PerVertexShape m_verticesCollision` built in
  `finishBuild` (hdtSkinnedMeshShape.cpp:190-200).

### How the shape is fitted / updated (no Bullet shape fitting)
- `PerVertexShape::internalUpdate` (hdtSkinnedMeshShape.cpp:52-78): for each
  collider, `AABB = vertexPos ± (VertexPos.w * m_shapeProp.margin)` where
  `VertexPos.w` is the margin multiplier carried in the skinned position
  (hdtVertex.h:56-57); then `m_tree.updateAabb()`.
- `PerTriangleShape::internalUpdate` (.cpp:118-149): AABB = componentwise
  min/max of the 3 vertex positions, expanded by
  `max( (w0+w1+w2)/3 * margin, |penetration| )` broadcast to xyz, where `wi`
  are the vertices' `VertexPos.w` lanes.
- `SkinnedMeshBody` itself is a `btCollisionObject` whose shape is a dummy
  marker: `CollisionShape : btCollisionShape`, `m_shapeType =
  CUSTOM_CONCAVE_SHAPE_TYPE`, `getMargin()=0`, `calculateLocalInertia` no-op,
  `getAabb` returns the tree's `aabbAll` (hdtSkinnedMeshBody.h:30-61;
  assigned in hdtSkinnedMeshBody.cpp:12; AABB refreshed in
  `internalUpdate` :173-174). Real collision is HDT's own AABB-tree walk
  (below), not Bullet narrowphase against this shape.
- `clipColliders` (hdtSkinnedMeshShape.cpp:16-27): a collider is dropped
  unless some bone slot has `weight > FLT_EPSILON` AND `weight >
  m_skinnedBones[boneIdx].weightThreshold` (`SkinnedBone::weightThreshold`,
  hdtSkinnedMeshBody.h:71).
- `flexible(v)` (hdtSkinnedMeshBody.cpp:177-187): sum of the vertex's weights
  over **non-kinematic** bones only (stops at first weight `< FLT_EPSILON`).
  `updateKinematic` (hdtCollider.cpp:125-...) sets `Collider::flexible` from
  this, sorts colliders/children so dynamic entries come first, and sets
  `isKinematic` / `dynChild` / `dynCollider` split points.
- `finishBuild` (PerVertex .cpp:42-58; PerTriangle .cpp:147-171): `optimize()`,
  `updateKinematic(...)`, set body collision flags (below), `exportColliders`,
  resize/remap AABBs. Body `finishBuild` (hdtSkinnedMeshBody.cpp:202-237)
  drops vertices no collider uses, remaps indices (`m_sourceVertices`
  records original indices), and sets `m_useBoundingSphere =
  (m_colliders.size() > 10)` (:237).

### Collision filtering — three independent layers, no Bullet group/mask
1. **Body↔body, tag based** — `SkinnedMeshBody::canCollideWith(body)`
   (hdtSkinnedMeshBody.cpp:240-256): if both bodies fully kinematic → false.
   If `m_canCollideWithTags` empty → false iff any of the other body's
   `m_tags` is in `m_noCollideWithTags`; else true iff any tag is in
   `m_canCollideWithTags`. Tags/sets: hdtSkinnedMeshBody.h:96-100.
   (Note `isBoundingSphereCollided` :270-277 only checks the two-way tag test;
   the actual sphere test is not in these files.)
2. **Body↔bone, pointer sets** — `SkinnedMeshBody::canCollideWith(bone)`
   (hdtSkinnedMeshBody.h:104-110): whitelist `m_canCollideWithBones` if
   non-empty, else blacklist `m_noCollideWithBones`. Plus the bone-side
   name lists in §1. No `btCollisionObject::m_collisionFilterGroup/Mask`
   is ever set in these files.
3. **Tree walk, kinematic culling + pair cap** —
   `ColliderTree::checkCollisionL` (hdtCollider.cpp:29-105): iterative stack
   over `(a, b, mode)`; skips a pair if both sides kinematic; when one side
   is kinematic only the other side's *dynamic* children
   (`dynChild` prefix) are descended; broadphase is `aabbAll`/`aabbMe`
   overlap; **stops entirely once `ret.size() > MaxCollisionPairs = 6024`**
   (hdtCollider.h:8, hdtCollider.cpp:47-49). `collapseCollideL` (:242-...) is
   the boolean early-exit twin. `checkCollisionR`/`collapseCollideR` are
   marked dead code (kept for API).
- **Bullet flags:** the only flag set is on the *body*:
  `m_owner->setCollisionFlags(m_tree.isKinematic ? CF_KINEMATIC_OBJECT : 0)`
  (hdtSkinnedMeshShape.cpp:49 and :157). No group/mask, no
  `CF_NO_CONTACT_RESPONSE`, no per-bone flags in these files.

## 7. Cloth grid (SkinnedMeshShape) — there is no grid in these files
The "smpify-style grid" does **not** exist in the listed code: no grid
dimensions, no (i,j) neighbour links, no structural/shear/bend springs.
What exists is the mesh itself, skinned per vertex:

### Vertex structure (hdtVertex.h:10-31,61)
- `Vertex { btVector3 m_skinPos; float m_weight[4]; U32 m_boneIdx[4]; }`
  — rest (skin-space) position + up to 4 bone influences. `getBoneIdx(i)` /
  `setBoneIdx(i, idx)`; `sortWeight()` is *declared* (:31) but its definition
  is in `hdtVertex.cpp`, which was NOT listed — its ordering guarantee is
  not cited here.
- `VertexPos { __m128 m_data; }` — the skinned position: `pos()` = xyz lanes
  (:55); the **w lane is the margin multiplier**
  (`marginMultiplier()` / `marginMultiplier4()`, :56-57).

### Skinning (hdtSkinnedMeshBody.cpp:42-174)
Per bone: `bonesDst[i].m_vertexToWorld = btMatrix4x3T(bone.m_currentTransform)
* skinnedBones[i].vertexToBone` (:54-55) and
`bonesDst[i].m_maginMultipler (sic) = bone.m_marginMultipler * boneScale` (:56).
Per vertex: `vpos = Σ_{k=0..3} w_k * (bone_{idx_k}.m_vertexToWorld * m_skinPos)`
(:77-103 AVX2/FMA and scalar paths identical in form; the w lane survives via
blend with `bone.m_reserved`). `m_shape->internalUpdate()` then rebuilds
collider AABBs (§6); `m_bulletShape.m_aabb = m_shape->m_tree.aabbAll` (:173-174).
`SkinnedBone` (hdtSkinnedMeshBody.h:65-73): `vertexToBone` (btMatrix4x3T),
`localBoundingSphere` / `worldBoundingSphere`, `ptr` to the
`SkinnedMeshBone`, `weightThreshold`, `isKinematic`. `addBone`
(hdtSkinnedMeshBody.cpp:190-200) appends it and returns its index;
`isKinematic = bone->m_rig.isStaticOrKinematicObject()`.

### How vertices become "physics bones" / colliders
They don't become rigid bodies. A vertex becomes a *collider* (PerVertex)
or a triangle becomes a collider (PerTriangle):
- `PerVertexShape::autoGen` (hdtSkinnedMeshShape.cpp:81-96): for every vertex,
  keys = bone indices with `weight > FLT_EPSILON` (≤4), insert
  `Collider(vertexIndex)` into the tree under those keys.
- `PerTriangleShape::addTriangle` (.cpp:213-253): keys = up to 12 unique bone
  indices from the 3 vertices (weights summed per bone), insertion-sorted by
  weight descending, ties by bone index ascending; insert
  `Collider(a,b,c)` under those keys (≤4 tree levels — `insertCollider`
  caps `keyCount` at 4, hdtCollider.cpp:14).
- Bounding-sphere path: `updateBoundingSphereAabb`
  (hdtSkinnedMeshBody.cpp:258-268) transforms each bone's
  `localBoundingSphere` by its current transform (`centre` transformed,
  `radius * scale`) and merges into the body AABB; if `!m_useBoundingSphere`
  it falls through to full `internalUpdate()`.

## 8. JS port on Ammo.js — stock vs per-frame JS
Ammo.js = Emscripten Bullet. Stock bindings expose the Bullet classes below
(names as in `ammo.js`); the custom HDT subclasses and the custom solver
row are NOT expressible in stock Ammo.js.

| Item | Stock Ammo.js? | Port approach |
|---|---|---|
| `btRigidBody` (+ `btRigidBodyConstructionInfo`, `btSphereShape` etc. if the loader uses them) | YES — `Ammo.btRigidBody`, `Ammo.btRigidBodyConstructionInfo`. But shape/mass/damping/activation are set by the out-of-scope loader (§1) — port those from the loader lane, not this one. `setUserPointer` is not exposed; keep a JS `Map<bodyPtr, bone>`. | Stock, plus JS-side bookkeeping for `m_rigToLocal/m_localToRig/m_currentTransform` (quaternion + origin + uniform scale; Ammo `btTransform` has no scale — store scale separately in JS, mirroring `btQsTransform`). |
| `SkinnedMeshBone` wrapper | NO (HDT class) — JS object holding the `btRigidBody`, transforms, the four multipliers, name lists. | JS object. `internalUpdate`: `t = rigToLocal * body.getInterpolationWorldTransform()` (Ammo exposes `getInterpolationWorldTransform`). `canCollideWith`: implement §1 whitelist/blacklist in JS and use it in the custom collision dispatch, not Bullet groups. |
| `StiffSpringConstraint` (`btTypedConstraint` subclass, `getInfo1/2`) | NO — Ammo.js cannot subclass `btTypedConstraint` or override `getInfo1/getInfo2` from JS; there is no `Ammo.btTypedConstraint` constructor usable for this, and `getMotorFactor` is not exposed. | **Per-frame force/torque in JS** (see formula below). Do NOT try `btGeneric6DofSpring2Constraint` as a substitute — its spring law differs (see §2). |
| `btConeTwistConstraint` | YES — `Ammo.btConeTwistConstraint(rbA, rbB, frameA, frameB)`, `setFrames`, `setLimit(swingSpan1, swingSpan2, twistSpan, softness, biasFactor, relaxationFactor)`, `enableMotor`. | Stock. Frames: `fa = rigToLocalA * frameInA` (compute in JS with quaternions/vectors; Ammo `btTransform` multiply via `op_mul` or manual quat math). Set `enableMotor(false)`. Limits/softness/damping must come from the loader lane — this lane found no values. `scaleConstraint`: rescale frame origins in JS. |
| `btGeneric6DofSpring2Constraint` | YES — `Ammo.btGeneric6DofSpring2Constraint(rbA, rbB, frameA, frameB, useLinearReferenceFrameA)`; Ammo exposes `enableSpring(index, onOff)`, `setStiffness(index, stiffness)`, `setDamping(index, damping)`, `setEquilibriumPoint(index, val)`, `setLinearLowerLimit/UpperLimit`, `setAngularLowerLimit/UpperLimit`. (Ammo's `RO_XYZ` enum value is exposed as `Ammo.RO_XYZ` in recent builds; if absent, pass the rotation-order int from the loader lane.) | Stock. `enableSpring(i,true)` for i=0..5; limits/stiffness/damping/equilibrium from the loader lane (not in these files). `scaleConstraint`: implement §5 factors in JS against the Ammo getters/setters. |
| `BoneScaleConstraint` / `ConstraintGroup` | NO (HDT classes) — trivial JS. | JS: store `scaleA/scaleB` (init 1), group loops constraints; early-return on fuzzy-equal scales (`btFuzzyZero` ≈ `|d| < 1e-6` — Bullet's `btFuzzyZero` uses `BT_EPSILON`-scale threshold; use `Math.abs(d) < 1e-6` and note it as an approximation). |
| `Collider` / `ColliderTree` / `SkinnedMeshShape` / `SkinnedMeshBody` | NO — HDT custom soft-body collision; Ammo has no equivalent. `SkinnedMeshBody`'s dummy `CUSTOM_CONCAVE_SHAPE_TYPE` shape must NOT be recreated as a Bullet shape in Ammo (it would collide as a box/AABB, not as the tree). | **Implement in JS**: per-vertex/per-triangle AABB tree (§6-7), `flexible`/kinematic partition, `MaxCollisionPairs=6024` cap, tag/name filtering (§6). The body can be an Ammo `btCollisionObject` with `CF_KINEMATIC_OBJECT` when its tree is kinematic, or omitted from the Ammo world entirely with HDT collision resolved in JS — decide in the world lane; do not let Ammo narrowphase double-count it. |
| Skinning (`Vertex`/`VertexPos`, `btQsTransform`) | NO — pure JS/math. | JS Float32: `vpos = Σ w_k * (T_k * skinPos)`, `T_k = QsTransform(bone) * vertexToBone`; w-lane = margin multiplier. |

### JS formula for the stiff spring (per-frame force, §2 in-range branch)
Run once per step, before `stepSimulation`, with `dt` = step, `fps = 1/dt`,
`dir = normalize(posA - posB)`, `distance = |posA - posB|` (positions in
*bone-local* space, i.e. after `rigToLocal * worldTransform`, as in §2):
```
delta = distance - m_equilibriumPoint
vel   = (delta - m_oldDiff) * fps
force = (delta + m_oldDiff) * 0.5 * m_stiffness
friction = m_damping * vel
force += (force * friction < 0) ? clamp(friction, -Math.abs(force), Math.abs(force)) : friction
// central forces, equal and opposite, pulling together when stretched (force>0):
bodyA.applyCentralForce(dir.clone().multiplyScalar(-force))   // toward B
bodyB.applyCentralForce(dir.clone().multiplyScalar(+force))   // toward A
m_oldDiff = delta
```
Notes: (a) this drops the solver's `mot_fact` (ERP) factor and the
`velFactor = fps/numIterations` / `|force|/fps` motor cap — those belong to
the constraint-row formulation and have no direct-force equivalent; expect
stiffness to need retuning vs C++ and verify against the C++ behaviour in
the world lane. (b) No torque: Jacobians are linear-only (§2).
**Out-of-range branch (JS):** if `distance < m_minDistance` or
`> m_maxDistance`, apply a hard distance clamp, not a spring: positional
error `err = distance - limit` (limit = min or max), target correction
`k * err` with `k = fps * erp` (erp from the world; Bullet default erp is
0.2 — confirm in the world lane, it is not in these files). Implement as a
velocity/impulse along `dir` clamped one-sided (`[-inf,0]` when too far,
`[0,+inf]` when too close; both sides when `min==max`), or as a direct
position projection of the two bodies by `err` weighted by inverse mass.
Do not reuse the spring force there.

## Gaps / NOT established from the listed files (do not fill by guessing)
1. Bone shape, mass, inertia, damping, friction, restitution, activation
   state, collision group/mask — all inside the caller-built
   `btRigidBodyConstructionInfo` (§1). Needs the loader/world lane.
2. Cone-twist swing/twist spans, softness, bias/relaxation, damping; and
   6DoF linear/angular limits, stiffness/damping/equilibrium values — no
   `setLimit`/limit call in these files (§3-4). Needs the XML loader lane.
3. `getMotorFactor` formula (§2) — Bullet-internal, definition not in scope.
4. Who calls `ConstraintGroup::scaleConstraint()` and when (§5); who calls
   `readTransform/writeTransform` and the `RESET_PHYSICS` teleport path (§1);
   `Vertex::sortWeight()` ordering (§7) — definitions/callers not listed.
5. `Bone::m_reserved` (the w-lane source in skinning, §7) — `hdtBone.h`
   was not listed.
6. No smpify grid / neighbour springs exist in these files (§7) — if the
   JS port needs cloth internal springs, that is a different subsystem
   (presumably `hdtSkinnedMeshAlgorithm`, not listed) and must be studied
   separately, not inferred from `SkinnedMeshShape`.
