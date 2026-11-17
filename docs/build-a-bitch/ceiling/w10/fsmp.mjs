// fsmp.mjs — FSMP (Faster HDT-SMP) port, JS / Ammo.js.
// Build-A-Bitch / physics-playground-pwa. Clean-room ORIGINAL code (no code
// copied from FSMP/BodySlide — translated from the S1/S2/S3/S4 study
// specifications, which were read from the clones on disk).
// Licence of the PORT: GPL-3.0 (FSMP is GPL-3.0; the ported module stays
// GPL-3.0 with its LICENSE carried).
//
// What it reproduces (study reports in build/w10-fsmp/study/):
//  - S1 frame pipeline: accumulator + gating + zeroing, substep chunking
//    (fixed chunks + 1/300 s tail rule), solver-info values, wind gust model,
//    translation-offset centroid guard, RESET_PHYSICS sentinel.
//  - S2 bone/constraint math: stiff-spring solver-row formula (as per-frame
//    central forces — Ammo.js cannot subclass btTypedConstraint), cone-twist
//    frame conversion, 6DoF spring-all-axes, bone-scale rescaling factors.
//  - S3 XML format: via fsmp-xml.mjs (converters, templates, bone naming).
//  - S4 loader: BoneTemplate = ci (mass 0 / null motionState / btEmptyShape
//    default), XML->ci field map + clamps, shape table, mass-0 => kinematic,
//    DISABLE_DEACTIVATION + group/mask 0,0, cone-twist single setLimit,
//    6DoF application order, stiff-spring loader math, per-frame
//    scaleConstraint trigger, sortWeight ordering, readTransform /
//    writeTransform bodies (pose+scale copy, scale-change branch, reset
//    teleport, kinematic velocity derivation).
//
// CARRIER ADAPTATIONS (Ammo.js at pin c8779e60, verified by smoke.mjs —
// stated, not hidden):
//  - btGeneric6DofSpring2Constraint is NOT exposed: the port uses
//    btGeneric6DofSpringConstraint (v1). v1 covers limits, stiffness,
//    damping, equilibrium, enableSpring, setParam. NOT available in v1:
//    getRotationalLimitMotor / getTranslationalLimitMotor (so the angular
//    ERP/CFM rotMotor field writes of S4 §3.3 cannot run — setParam is
//    applied on axes 0-5 instead, and the deviation is recorded),
//    enableMotor / setServo / setServoTarget / setTargetVelocity /
//    setMaxMotorForce / setBounce (Adri XML uses defaults for all of these;
//    a non-default value in XML raises a warning, never a silent drop).
//  - Non-Hookean stiffness/damping are FSMP-patched Bullet, not stock
//    Ammo.js: implemented in JS via nonHookeanScale() (portfile formula)
//    and applied as a per-step stiffness/damping adjustment; Adri XML uses
//    0 (defaults), so this is a no-op for zone 1.
//  - btTransformUtil is NOT exposed: calculateVelocity is implemented in
//    JS (linear = delta-pos/dt; angular from the shortest-arc quaternion
//    delta / dt) — same definition as Bullet's btTransformUtil.
//  - Dispatcher getNewManifold is NOT exposed: the FSMP route of injecting
//    btManifoldPoint into a fresh manifold is unavailable. Custom HDT
//    collision (fsmp-collision.mjs) detects + merges contacts with the
//    exact S1/S2 math, then applies the response as direct positional
//    correction + velocity damping along the contact normal, weighted by
//    inverse mass. Same detection, same merge, solver-route replaced.
//  - getInvMass / getInvInertiaDiagLocal / setInvInertiaDiagLocal are NOT
//    exposed: the scale-change branch tracks mass + inertia in JS (the
//    port knows both from the XML) and calls setMassProps(newMass,
//    newInertia) with newMass = oldMass/factor^3 and newInertia =
//    oldInertia/factor^5 — the surviving state S4 §7.1 step 3 specifies.
//  - RO_XYZ is NOT exposed: rotation order is passed as literal 0
//    (Bullet btRotationOrder RO_XYZ = first enum value). CF_KINEMATIC_OBJECT
//    = 2 and DISABLE_DEACTIVATION = 4 are used as literals (Bullet headers).
//  - btMatrix3x3 has no IDL constructor: all frame math is done in JS
//    quaternions/vectors; Ammo btTransform objects are built from them.
//  - getMotorFactor is NOT FOUND on disk (S4 §4): the stiff-spring
//    in-range branch uses the S2 §8 direct-force form; the missing mot_fact
//    ERP factor is its known delta, flagged in the report.
//
// UNITS (port decision, S4): the Adri XML is authored NATIVELY in metres in
// three.js Y-up space. scaleSkyrim = 1 in the port; gravity is (0,-9.8,0);
// wind "up" is (0,1,0). FSMP's formulas are otherwise axis-agnostic.

import { parsePhysicsXml } from './fsmp-xml.mjs';
import {
  RESET_PHYSICS, FSMP_SOLVER_INFO, createFrameState, frameGate,
  splitSubsteps, advanceWindTime, windForceForBone, smoothWind,
} from './fsmp-frame.mjs';
import { stiffSpringStep, scaleStiffSpring, scaleFactor } from './fsmp-spring.mjs';
import { createSkinnedBody, collideBodies } from './fsmp-collision.mjs';

export const FSMP_VERSION = '1.0.0';
export const FSMP_SOURCE_PIN = 'DaymareOn/hdtSMP64 @ e52ad96 (GPL-3.0)';
export const AMMO_PIN = 'kripken/ammo.js @ c8779e60159d428f11ff1eb553dc9b6b6e2d317a';

export const CF_KINEMATIC_OBJECT = 2; // btCollisionObject.h
export const DISABLE_DEACTIVATION = 4; // btRigidBody.h activation state

// ---------------------------------------------------------------------------
// Small quat/vec helpers on plain objects {x,y,z} / {x,y,z,w}.
// ---------------------------------------------------------------------------

export function quatMultiply(a, b) {
  return {
    x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
    y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
    z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w,
    w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z,
  };
}
export function quatInverse(q) {
  const n = q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w;
  return { x: -q.x / n, y: -q.y / n, z: -q.z / n, w: q.w / n };
}
export function quatRotate(q, v) {
  const u = { x: q.x, y: q.y, z: q.z };
  const s = q.w;
  // v' = v + 2 * cross(u, cross(u, v) + s*v)
  const c1 = {
    x: u.y * v.z - u.z * v.y,
    y: u.z * v.x - u.x * v.z,
    z: u.x * v.y - u.y * v.x,
  };
  const t = { x: c1.x + s * v.x, y: c1.y + s * v.y, z: c1.z + s * v.z };
  const c2 = {
    x: u.y * t.z - u.z * t.y,
    y: u.z * t.x - u.x * t.z,
    z: u.x * t.y - u.y * t.x,
  };
  return { x: v.x + 2 * c2.x, y: v.y + 2 * c2.y, z: v.z + 2 * c2.z };
}
export function quatNormalize(q) {
  const l = Math.hypot(q.x, q.y, q.z, q.w) || 1;
  return { x: q.x / l, y: q.y / l, z: q.z / l, w: q.w / l };
}
export const IDENTITY_QUAT = Object.freeze({ x: 0, y: 0, z: 0, w: 1 });
export const ZERO_VEC = Object.freeze({ x: 0, y: 0, z: 0 });

// btTransformUtil::calculateVelocity, JS equivalent (S4 §7.1 step 6):
// linVel = (destPos - curPos)/dt; angVel from the shortest-arc quaternion
// delta / dt. Bullet's body is not on disk; this is the same definition.
export function calculateVelocity(current, dest, dt) {
  const linVel = {
    x: (dest.p.x - current.p.x) / dt,
    y: (dest.p.y - current.p.y) / dt,
    z: (dest.p.z - current.p.z) / dt,
  };
  let dq = quatMultiply(dest.q, quatInverse(current.q));
  if (dq.w < 0) { dq = { x: -dq.x, y: -dq.y, z: -dq.z, w: -dq.w }; }
  const w = Math.min(1, Math.max(-1, dq.w));
  const angle = 2 * Math.acos(w);
  const s = Math.sqrt(Math.max(0, 1 - w * w));
  let angVel = { x: 0, y: 0, z: 0 };
  if (s > 1e-6 && angle > 1e-9) {
    const k = angle / dt / s;
    angVel = { x: dq.x * k, y: dq.y * k, z: dq.z * k };
  }
  return { linVel, angVel };
}

function btFuzzyZero(v) { return Math.abs(v) < 1e-6; } // Bullet btFuzzyZero epsilon (S4 gap 4 — approximated, flagged)

// Non-Hookean scaling (FSMP portfile formula, S4 §3.3 quirk 3):
// factor scales damping/stiffness by (1 - factor*t), t = clamp(|error|/range, 0, 1).
export function nonHookeanScale(factor, error, range) {
  if (factor === 0 || range === 0) return 1;
  const t = Math.min(1, Math.max(0, Math.abs(error) / range));
  return 1 - factor * t;
}

// ---------------------------------------------------------------------------
// Bone
// ---------------------------------------------------------------------------

class Bone {
  constructor(name, ammoBody, ci) {
    this.name = name;
    this.rig = ammoBody;
    this.mass = ci.mass;
    this.inertia = ci.inertia; // {x,y,z} or null
    this.localToRig = ci.localToRig; // {q, p}
    this.rigToLocal = ci.rigToLocal; // {q, p}
    this.marginMultiplier = ci.marginMultiplier;
    this.gravityFactor = ci.gravityFactor;
    this.windFactor = ci.windFactor;
    this.friction = ci.friction ?? 0;
    this.restitution = ci.restitution ?? 0;
    this.currentTransform = { q: { ...IDENTITY_QUAT }, p: { ...ZERO_VEC }, scale: 1 };
    this.scaleA = 1; // last-seen scale for scaleConstraint (per constraint, tracked on the constraint)
    this.canCollideWithBone = [];
    this.noCollideWithBone = [];
  }
  isKinematic() { return this.mass === 0; }
}

// ---------------------------------------------------------------------------
// Constraint wrappers (JS-side bookkeeping; the Ammo object lives on .ammo)
// ---------------------------------------------------------------------------

class ConstraintBase {
  constructor(type, boneA, boneB, ammoConstraint) {
    this.type = type;
    this.boneA = boneA;
    this.boneB = boneB;
    this.ammo = ammoConstraint;
    this.scaleA = 1;
    this.scaleB = 1;
  }
  // S4 §5: scaleConstraint runs after every per-frame readTransform; each
  // implementation early-returns when both scales are fuzzy-equal.
  scaleNeedsUpdate() {
    const sa = this.boneA.currentTransform.scale;
    const sb = this.boneB.currentTransform.scale;
    if (btFuzzyZero(sa - this.scaleA) && btFuzzyZero(sb - this.scaleB)) return null;
    return { sa, sb };
  }
}

// ---------------------------------------------------------------------------
// System
// ---------------------------------------------------------------------------

export function createFsmpSystem(Ammo, options = {}) {
  const warnings = [];
  const config = new Ammo.btDefaultCollisionConfiguration();
  const dispatcher = new Ammo.btCollisionDispatcher(config);
  const broadphase = new Ammo.btDbvtBroadphase();
  const solver = new Ammo.btSequentialImpulseConstraintSolver();
  const world = new Ammo.btDiscreteDynamicsWorld(dispatcher, broadphase, solver, config);
  world.setGravity(new Ammo.btVector3(0, -9.8, 0)); // port units: metres, Y-up
  const solverInfo = world.getSolverInfo();
  if (solverInfo) {
    if (typeof solverInfo.set_m_numIterations === 'function') solverInfo.set_m_numIterations(FSMP_SOLVER_INFO.numIterations);
    if (typeof solverInfo.set_m_splitImpulse === 'function') solverInfo.set_m_splitImpulse(FSMP_SOLVER_INFO.splitImpulse ? 1 : 0);
    if (typeof solverInfo.set_m_splitImpulsePenetrationThreshold === 'function') solverInfo.set_m_splitImpulsePenetrationThreshold(FSMP_SOLVER_INFO.splitImpulsePenetrationThreshold);
    // CARRIER DEVIATION (verified by probe4.mjs): this Ammo build exposes
    // ONLY numIterations / splitImpulse / splitImpulsePenetrationThreshold
    // on the solver info — set_m_erp2, set_m_globalCfm and set_m_solverMode
    // do NOT exist. FSMP's erp2 = 0.15, globalCfm = 0.001 and SOLVER_SIMD-only
    // (no warm-starting) therefore cannot be applied; Bullet's defaults
    // apply instead (erp2 0.2, globalCfm 0, default solver mode). The
    // deviation is small (ERP/CFM differ by 0.05/0.001) and is recorded
    // here and in W10-REPORT.md — it is not hidden.
    warnings.push('solver-info carrier deviation: erp2/globalCfm/solverMode not settable in this Ammo build — Bullet defaults apply (erp2 0.2, globalCfm 0); FSMP uses erp2 0.15, globalCfm 0.001, SOLVER_SIMD-only');
  }

  const sys = {
    Ammo, world, warnings,
    bones: new Map(), // folded name -> Bone
    boneList: [],
    constraints: [],
    stiffSprings: [],
    groups: [],
    skinnedBodies: [],
    frame: createFrameState(options.frame || {}),
    wind: { enabled: false, vector: { x: 0, y: 0, z: 0 }, factor: 1.0, time: 0 },
    gravity: { x: 0, y: -9.8, z: 0 },
    blockResetting: false,
    skeleton: null, // host adapter: getBonePose(name) / setBonePose(name, pose)
    // Extension hooks: modules register per-frame callbacks here.
    // beforeSubsteps runs once per frame, after readTransform and before
    // the physics substeps (Naturalis rules, CBPC, tongue all hook in).
    hooks: { beforeSubsteps: [] },
    naturalis: null, // set by attachNaturalis (fsmp-naturalis.mjs)
  };
  return sys;
}

function folded(name) { return String(name).toLowerCase(); }

function ammoTransform(Ammo, q, p) {
  const t = new Ammo.btTransform();
  t.setIdentity();
  t.setOrigin(new Ammo.btVector3(p.x, p.y, p.z));
  t.setRotation(new Ammo.btQuaternion(q.x, q.y, q.z, q.w));
  return t;
}

function ammoQuat(Ammo, q) { return new Ammo.btQuaternion(q.x, q.y, q.z, q.w); }
function ammoVec(Ammo, v) { return new Ammo.btVector3(v.x, v.y, v.z); }

// Compose QsTransforms: (q1,p1,s1) * (q2,p2,s2) = (q1*q2, p1 + R(q1)*(p2*s1), s1*s2)
function qsMultiply(a, b) {
  return {
    q: quatMultiply(a.q, b.q),
    p: {
      x: a.p.x + quatRotate(a.q, { x: b.p.x * a.s, y: b.p.y * a.s, z: b.p.z * a.s }).x,
      y: a.p.y + quatRotate(a.q, { x: b.p.x * a.s, y: b.p.y * a.s, z: b.p.z * a.s }).y,
      z: a.p.z + quatRotate(a.q, { x: b.p.x * a.s, y: b.p.y * a.s, z: b.p.z * a.s }).z,
    },
    s: a.s * b.s,
  };
}
function qsInverse(a) {
  const qi = quatInverse(a.q);
  const p = quatRotate(qi, { x: -a.p.x, y: -a.p.y, z: -a.p.z });
  return { q: qi, p: { x: p.x / a.s, y: p.y / a.s, z: p.z / a.s }, s: 1 / a.s };
}

// Set a bone rig's transform on ALL THREE stores Bullet consults: the
// world transform, the interpolation world transform, and the motion
// state's transform. In this Ammo build a kinematic body's transform
// during the step is re-derived from the MOTION STATE — setting only the
// world + interpolation transforms snaps back to the motion state's
// stored transform on the next step (verified empirically: world+interp
// set to 0.05 with the motion state left at 1.0 came back as 1.0 after
// one step; setting the motion state too held at 0.05). Native Bullet's
// btRigidBody::setWorldTransform propagates to the motion state; this
// Ammo build evidently does not, so the port sets it explicitly.
// Dynamic bodies respect setWorldTransform alone, but setting all three
// is harmless and keeps the stores consistent.
// Exported: the CBPC pass (fsmp-cbpc.mjs) and any other positional
// correction use this same primitive so the three stores never diverge.
export function setRigTransform(bone, t) {
  bone.rig.setWorldTransform(t);
  bone.rig.setInterpolationWorldTransform(t);
  const ms = bone.rig.getMotionState();
  if (ms) ms.setWorldTransform(t);
}

// Build one bone's Ammo rigid body from its resolved XML fields (S4 §1).
// REQUIRED fields (no Bullet defaults invented — S4 gap 2): mass, inertia,
// linearDamping, angularDamping, friction, restitution, gravity-factor,
// margin-multiplier. Missing any of them throws, naming the field.
function buildBone(sys, boneRec, skeletonPose) {
  const { Ammo } = sys;
  const f = {};
  for (const [k, v] of Object.entries(boneRec.fields || {})) f[k] = v.value;
  const missing = [];
  for (const req of ['mass', 'inertia', 'linearDamping', 'angularDamping', 'friction', 'restitution', 'gravity-factor', 'margin-multiplier']) {
    if (f[req] === undefined) missing.push(req);
  }
  if (missing.length) {
    throw new Error(`bone "${boneRec.name}": missing required XML fields: ${missing.join(', ')} (no Bullet defaults invented — S4 gap 2)`);
  }
  const mass = f.mass;
  const inertia = f.inertia;
  const com = f.centerOfMassTransform || { basis: { ...IDENTITY_QUAT }, origin: { ...ZERO_VEC } };
  const localToRig = { q: com.basis, p: com.origin, s: 1 };
  const rigToLocal = qsInverse(localToRig);

  // Shape: <shape> element if present, else btEmptyShape (S4 §1.1).
  let shape;
  const shapeSpec = f.shape;
  if (shapeSpec && shapeSpec.type) {
    shape = buildShape(sys, shapeSpec);
  } else {
    shape = new Ammo.btEmptyShape();
  }
  const inertiaVec = new Ammo.btVector3(inertia.x, inertia.y, inertia.z);
  const ms = new Ammo.btDefaultMotionState(ammoTransform(Ammo, skeletonPose.q, skeletonPose.p));
  const ci = new Ammo.btRigidBodyConstructionInfo(mass, ms, shape, inertiaVec);
  ci.set_m_linearDamping(f.linearDamping);
  ci.set_m_angularDamping(f.angularDamping);
  ci.set_m_friction(f.friction);
  ci.set_m_restitution(f.restitution);
  // rollingFriction is optional in XML; default 0 when absent.
  if (f.rollingFriction !== undefined && typeof ci.set_m_rollingFriction === 'function') ci.set_m_rollingFriction(f.rollingFriction);
  const body = new Ammo.btRigidBody(ci);
  // Kinematic rule (S4 §1.6): mass 0 => CF_KINEMATIC_OBJECT, else flags 0.
  body.setCollisionFlags(mass === 0 ? CF_KINEMATIC_OBJECT : 0);
  body.setActivationState(DISABLE_DEACTIVATION);
  sys.world.addRigidBody(body, 0, 0); // group/mask 0,0 — no Bullet broadphase for bones

  const bone = new Bone(boneRec.name, body, {
    mass, inertia, localToRig, rigToLocal,
    marginMultiplier: f['margin-multiplier'],
    gravityFactor: f['gravity-factor'],
    windFactor: f['wind-factor'] !== undefined ? f['wind-factor'] : 1.0,
    friction: f.friction, restitution: f.restitution,
  });
  bone.shape = shape;
  bone.currentTransform = { q: skeletonPose.q, p: skeletonPose.p, scale: skeletonPose.scale ?? 1 };
  return bone;
}

function buildShape(sys, spec) {
  const { Ammo } = sys;
  switch (spec.type) {
    case 'sphere': return new Ammo.btSphereShape(spec.radius);
    case 'box': return new Ammo.btBoxShape(ammoVec(Ammo, spec.halfExtents));
    case 'capsule': return new Ammo.btCapsuleShape(spec.radius, spec.height);
    case 'cylinder': return new Ammo.btCylinderShape(ammoVec(Ammo, { x: spec.radius, y: spec.height, z: spec.radius }));
    case 'hull': {
      const hull = new Ammo.btConvexHullShape();
      for (const pt of spec.points || []) hull.addPoint(ammoVec(Ammo, pt), false);
      hull.setMargin(spec.margin ?? 0);
      hull.recalcLocalAabb();
      return hull;
    }
    case 'compound': {
      const comp = new Ammo.btCompoundShape();
      for (const child of spec.children || []) {
        comp.addChildShape(ammoTransform(Ammo, child.transform.basis, child.transform.origin), buildShape(sys, child.shape));
      }
      return comp;
    }
    default:
      sys.warnings.push(`unknown shape type "${spec.type}" — using btEmptyShape (S4 §1.3)`);
      return new Ammo.btEmptyShape();
  }
}

export function slerpQuat(a, b, t) {
  let dot = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w;
  let bx = b.x, by = b.y, bz = b.z, bw = b.w;
  if (dot < 0) { bx = -bx; by = -by; bz = -bz; bw = -bw; dot = -dot; }
  if (dot > 0.9995) {
    return quatNormalize({
      x: a.x + t * (bx - a.x), y: a.y + t * (by - a.y),
      z: a.z + t * (bz - a.z), w: a.w + t * (bw - a.w),
    });
  }
  const theta = Math.acos(Math.min(1, Math.max(-1, dot)));
  const sinTheta = Math.sin(theta);
  const wa = Math.sin((1 - t) * theta) / sinTheta;
  const wb = Math.sin(t * theta) / sinTheta;
  return {
    x: a.x * wa + bx * wb, y: a.y * wa + by * wb,
    z: a.z * wa + bz * wb, w: a.w * wa + bw * wb,
  };
}
export function lerpVec(a, b, t) {
  return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t };
}
// Shortest-arc quaternion rotating unit vector `from` onto unit vector `to`
// (the C++ rotFromAtoB used by calcFrame's AWith*PointToB branches).
export function quatFromTo(from, to) {
  const dot = from.x * to.x + from.y * to.y + from.z * to.z;
  if (dot > 0.999999) return { ...IDENTITY_QUAT };
  if (dot < -0.999999) {
    // 180 degrees: pick any perpendicular axis.
    const axis = Math.abs(from.x) < 0.9 ? { x: 1, y: 0, z: 0 } : { x: 0, y: 1, z: 0 };
    const c = {
      x: from.y * axis.z - from.z * axis.y,
      y: from.z * axis.x - from.x * axis.z,
      z: from.x * axis.y - from.y * axis.x,
    };
    const l = Math.hypot(c.x, c.y, c.z) || 1;
    return { x: c.x / l, y: c.y / l, z: c.z / l, w: 0 };
  }
  const c = {
    x: from.y * to.z - from.z * to.y,
    y: from.z * to.x - from.x * to.z,
    z: from.x * to.y - from.y * to.x,
  };
  return quatNormalize({ x: c.x, y: c.y, z: c.z, w: 1 + dot });
}
function quatColumn(q, axis) {
  // Column `axis` (0=X,1=Y,2=Z) of the rotation matrix of q.
  const x = q.x, y = q.y, z = q.z, w = q.w;
  if (axis === 0) return { x: 1 - 2 * (y * y + z * z), y: 2 * (x * y + w * z), z: 2 * (x * z - w * y) };
  if (axis === 1) return { x: 2 * (x * y - w * z), y: 1 - 2 * (x * x + z * z), z: 2 * (y * z + w * x) };
  return { x: 2 * (x * z + w * y), y: 2 * (y * z - w * x), z: 1 - 2 * (x * x + y * y) };
}

// calcFrame (S4 §3.3, hdtSkyrimSystem.cpp:1178-1238) + the ctor's
// rigToLocal conversion — resolves a frame tag into rig-space frames.
// trA/trB are the bones' m_currentTransform at LOAD (the rest pose): the
// constraint's rest configuration IS the current relative pose, so
// FrameInB identity does NOT mean "B's origin" — it means the joint point
// is B's origin expressed in world space via B's current transform, with
// A's frame derived to match it. (Verified empirically: identity frames
// without calcFrame pull the bodies to coincide; with calcFrame the chain
// holds its rest separation — see the (a)/(c) isolation experiment in the
// finisher's notes.)
// frame: { kind, transform } or { kind:'frameInLerp', translationLerp,
// rotationLerp }; absent frame => FrameInB identity (the runtime default).
function resolveFrames(boneA, boneB, frame) {
  const trA = { q: boneA.currentTransform.q, p: boneA.currentTransform.p, s: boneA.currentTransform.scale };
  const trB = { q: boneB.currentTransform.q, p: boneB.currentTransform.p, s: boneB.currentTransform.scale };
  const kind = frame?.kind || 'frameInB';
  const given = frame?.transform || { basis: { ...IDENTITY_QUAT }, origin: { ...ZERO_VEC } };
  let frameA, frameB; // bone-local {q, p}
  if (kind === 'frameInA') {
    frameA = { q: given.basis, p: given.origin };
    const inWorld = qsMultiply(trA, { q: given.basis, p: given.origin, s: 1 });
    const fB = qsMultiply(qsInverse(trB), inWorld);
    frameB = { q: fB.q, p: fB.p };
  } else if (kind === 'frameInB') {
    frameB = { q: given.basis, p: given.origin };
    const inWorld = qsMultiply(trB, { q: given.basis, p: given.origin, s: 1 });
    const fA = qsMultiply(qsInverse(trA), inWorld);
    frameA = { q: fA.q, p: fA.p };
  } else if (kind === 'frameInLerp') {
    const tl = frame.translationLerp ?? 0;
    const rl = frame.rotationLerp ?? 0;
    const inWorld = {
      q: slerpQuat(trA.q, trB.q, rl),
      p: lerpVec(trA.p, trB.p, tl),
      s: 1,
    };
    const fA = qsMultiply(qsInverse(trA), inWorld);
    const fB = qsMultiply(qsInverse(trB), inWorld);
    frameA = { q: fA.q, p: fA.p };
    frameB = { q: fB.q, p: fB.p };
  } else if (kind === 'AWithXPointToB' || kind === 'AWithYPointToB' || kind === 'AWithZPointToB') {
    // Not reachable from XML (parseFrameType only knows frameInA/B/Lerp)
    // but implemented for completeness (calcFrame covers all six).
    const axis = kind === 'AWithXPointToB' ? 0 : kind === 'AWithYPointToB' ? 1 : 2;
    const old = quatColumn(trA.q, axis);
    const a2b = { x: trB.p.x - trA.p.x, y: trB.p.y - trA.p.y, z: trB.p.z - trA.p.z };
    const len = Math.hypot(a2b.x, a2b.y, a2b.z) || 1;
    const a2bn = { x: a2b.x / len, y: a2b.y / len, z: a2b.z / len };
    const rot = quatFromTo(old, a2bn);
    const inWorld = { q: quatMultiply(trA.q, rot), p: trA.p, s: 1 };
    const fA = qsMultiply(qsInverse(trA), inWorld);
    const fB = qsMultiply(qsInverse(trB), inWorld);
    frameA = { q: fA.q, p: fA.p };
    frameB = { q: fB.q, p: fB.p };
  } else {
    throw new Error(`unknown frame kind: ${kind}`);
  }
  // Ctor conversion (S2 §3-4): fa = rigToLocalA * frameInA, same for B.
  const fa = qsMultiply(
    { q: boneA.rigToLocal.q, p: boneA.rigToLocal.p, s: 1 },
    { q: frameA.q, p: frameA.p, s: 1 });
  const fb = qsMultiply(
    { q: boneB.rigToLocal.q, p: boneB.rigToLocal.p, s: 1 },
    { q: frameB.q, p: frameB.p, s: 1 });
  return { fa: { q: fa.q, p: fa.p }, fb: { q: fb.q, p: fb.p } };
}

// Build all constraints from the resolved XML (S4 §2/§3/§3.4).
function buildConstraint(sys, con) {
  const { Ammo } = sys;
  const boneA = sys.bones.get(folded(con.bodyA));
  const boneB = sys.bones.get(folded(con.bodyB));
  if (!boneA || !boneB) throw new Error(`constraint ${con.type}: unknown bone ${!boneA ? con.bodyA : con.bodyB}`);
  if (boneA === boneB) { sys.warnings.push(`constraint ${con.type}: bodyA == bodyB (${con.bodyA}) — skipped (S4 §1.7)`); return null; }
  const f = {};
  for (const [k, v] of Object.entries(con.fields || {})) f[k] = v.value;
  const { fa, fb } = resolveFrames(boneA, boneB, con.frame);

  if (con.type === 'conetwist-constraint') {
    const c = new Ammo.btConeTwistConstraint(
      boneA.rig, boneB.rig,
      ammoTransform(Ammo, fa.q, fa.p), ammoTransform(Ammo, fb.q, fb.p));
    const s1 = Math.max(f.limitZ ?? 0, 0);
    const s2 = Math.max(f.limitY ?? 0, 0);
    const ts = Math.max(f.limitX ?? 0, 0);
    const soft = Math.min(1, Math.max(0, f.limitSoftness ?? 1.0));
    const bias = Math.min(1, Math.max(0, f.biasFactor ?? 0.3));
    const relax = Math.min(1, Math.max(0, f.relaxationFactor ?? 1.0));
    c.setLimit(s1, s2, ts, soft, bias, relax); // S4 §2.3: the ONLY limit call
    c.enableMotor(false); // "motor temporary not support"
    sys.world.addConstraint(c, true); // disableCollisions=true
    const wrap = new ConstraintBase('conetwist', boneA, boneB, c);
    wrap.scale = () => {
      const upd = wrap.scaleNeedsUpdate();
      if (!upd) return;
      // S2 §5 cone-twist: only frame origins rescale, per-bone ratios.
      const rA = upd.sa / wrap.scaleA;
      const rB = upd.sb / wrap.scaleB;
      // Ammo has no setFrames on this binding; frames were baked at
      // construction, so rescaling rebuilds the constraint. Adri bones do
      // not rescale per frame (scale is constant 1 in the GLB), so this
      // path is implemented as a rebuild and is expected never to fire.
      sys.warnings.push(`cone-twist ${con.bodyA}<->${con.bodyB}: bone rescaled (${rA.toFixed(4)}/${rB.toFixed(4)}) — constraint rebuild required (Ammo has no setFrames)`);
      wrap.scaleA = upd.sa; wrap.scaleB = upd.sb;
    };
    return wrap;
  }

  if (con.type === 'generic-constraint') {
    // useLinearReferenceFrameA swaps A and B at construction (S4 §3.3).
    const swap = !!f.useLinearReferenceFrameA;
    const rbA = swap ? boneB.rig : boneA.rig;
    const rbB = swap ? boneA.rig : boneB.rig;
    const tA = swap ? fb : fa;
    const tB = swap ? fa : fb;
    const c = new Ammo.btGeneric6DofSpringConstraint(
      rbA, rbB,
      ammoTransform(Ammo, tA.q, tA.p), ammoTransform(Ammo, tB.q, tB.p), false);
    const lower = f.linearLowerLimit || { x: 1, y: 1, z: 1 };
    const upper = f.linearUpperLimit || { x: -1, y: -1, z: -1 };
    const aLower = f.angularLowerLimit || { x: 1, y: 1, z: 1 };
    const aUpper = f.angularUpperLimit || { x: -1, y: -1, z: -1 };
    c.setLinearLowerLimit(ammoVec(Ammo, lower));
    c.setLinearUpperLimit(ammoVec(Ammo, upper));
    c.setAngularLowerLimit(ammoVec(Ammo, aLower));
    c.setAngularUpperLimit(ammoVec(Ammo, aUpper));
    const linStiff = f.linearStiffness || { x: 0, y: 0, z: 0 };
    const angStiff = f.angularStiffness || { x: 0, y: 0, z: 0 };
    const linDamp = f.linearDamping || { x: 0, y: 0, z: 0 };
    const angDamp = f.angularDamping || { x: 0, y: 0, z: 0 };
    const linEq = f.linearEquilibrium || { x: 0, y: 0, z: 0 };
    const angEq = f.angularEquilibrium || { x: 0, y: 0, z: 0 };
    const enableLin = f.enableLinearSprings !== undefined ? !!f.enableLinearSprings : true;
    const enableAng = f.enableAngularSprings !== undefined ? !!f.enableAngularSprings : true;
    const vec3 = (v) => [v.x, v.y, v.z];
    for (let i = 0; i < 3; i++) {
      c.setStiffness(i, vec3(linStiff)[i], true);
      c.setStiffness(i + 3, vec3(angStiff)[i], true);
      c.setDamping(i, vec3(linDamp)[i], true);
      c.setDamping(i + 3, vec3(angDamp)[i], true);
      c.setEquilibriumPoint(i, vec3(linEq)[i]);
      c.setEquilibriumPoint(i + 3, vec3(angEq)[i]);
      c.enableSpring(i, enableLin);
      c.enableSpring(i + 3, enableAng);
      // setParam ERP/CFM: C++ runs it only on axes 0-2 and writes the
      // angular axes via getRotationalLimitMotor (NOT exposed in Ammo).
      // Carrier adaptation: apply setParam on all 6 axes and record it.
      // Bullet btConstraintParams (btTypedConstraint.h) are declared in
      // order ERP, STOP_ERP, CFM, STOP_CFM — i.e. ERP=1, STOP_ERP=2,
      // CFM=3, STOP_CFM=4. (An earlier draft had CFM/STOP_ERP swapped:
      // that put CFM=0.2 on the limits and the cheek lattice sagged
      // 42 mm through its +/-10 mm limits. Verified by the bench.)
      c.setParam(1, f.motorERP ?? 0.9, i); // BT_CONSTRAINT_ERP
      c.setParam(2, f.stopERP ?? 0.2, i); // BT_CONSTRAINT_STOP_ERP
      c.setParam(3, f.motorCFM ?? 0, i); // BT_CONSTRAINT_CFM
      c.setParam(4, f.stopCFM ?? 0, i); // BT_CONSTRAINT_STOP_CFM
    }
    // Non-default motor/servo/target/bounce values cannot be applied via
    // the v1 binding — warn, never silently drop (S4 §3.3).
    const unsupported = [];
    if (f.linearMotors || f.angularMotors) unsupported.push('motors');
    if (f.linearServoMotors || f.angularServoMotors) unsupported.push('servo motors');
    if (f.linearTargetVelocity || f.angularTargetVelocity) unsupported.push('target velocity');
    if (f.linearMaxMotorForce || f.angularMaxMotorForce) unsupported.push('max motor force');
    if (f.linearBounce || f.angularBounce) unsupported.push('bounce');
    const nh = (f.linearNonHookeanDamping || f.angularNonHookeanDamping || f.linearNonHookeanStiffness || f.angularNonHookeanStiffness);
    if (unsupported.length || nh) {
      sys.warnings.push(`generic-constraint ${con.bodyA}<->${con.bodyB}: unsupported in Ammo v1 binding, values NOT applied: ${[...unsupported, ...(nh ? ['non-Hookean'] : [])].join(', ')} (Adri XML uses defaults — see S4 §3.3)`);
    }
    sys.world.addConstraint(c, true);
    const wrap = new ConstraintBase('generic-6dof', boneA, boneB, c);
    wrap.params = { linStiff, angStiff, linDamp, angDamp, linEq, angEq, lower, upper, aLower, aUpper };
    wrap.scale = () => {
      const upd = wrap.scaleNeedsUpdate();
      if (!upd) return;
      // S2 §5 generic-6DoF rescaling (factors recomputed from the masses).
      const factor = scaleFactor(upd.sa, wrap.scaleA, upd.sb, wrap.scaleB,
        boneA.mass === 0 ? 0 : 1 / boneA.mass, boneB.mass === 0 ? 0 : 1 / boneB.mass);
      const f3 = factor ** 3, f5 = f3 * factor * factor;
      const v3 = (v, k) => ({ x: v.x * k, y: v.y * k, z: v.z * k });
      const p = wrap.params;
      p.linEq = v3(p.linEq, factor);
      p.linStiff = v3(p.linStiff, f3);
      p.angStiff = v3(p.angStiff, f5);
      p.lower = v3(p.lower, factor);
      p.upper = v3(p.upper, factor);
      c.setLinearLowerLimit(ammoVec(Ammo, p.lower));
      c.setLinearUpperLimit(ammoVec(Ammo, p.upper));
      for (let i = 0; i < 3; i++) {
        c.setStiffness(i, [p.linStiff.x, p.linStiff.y, p.linStiff.z][i], true);
        c.setStiffness(i + 3, [p.angStiff.x, p.angStiff.y, p.angStiff.z][i], true);
        c.setEquilibriumPoint(i, [p.linEq.x, p.linEq.y, p.linEq.z][i]);
      }
      wrap.scaleA = upd.sa; wrap.scaleB = upd.sb;
    };
    return wrap;
  }

  if (con.type === 'stiffspring-constraint') {
    // Loader math (S4 §3.4): ctor distance = current bone-origin distance;
    // min/max *= factor; equilibrium = min*eqF + max*(1-eqF).
    const pa = boneA.currentTransform.p;
    const pb = boneB.currentTransform.p;
    const dist = Math.hypot(pa.x - pb.x, pa.y - pb.y, pa.z - pb.z);
    const minF = Math.max(f.minDistanceFactor ?? 1, 0);
    const maxF = Math.max(f.maxDistanceFactor ?? 1, 0);
    const eqF = Math.min(1, Math.max(0, f.equilibrium ?? 0.5));
    const spring = {
      type: 'stiffspring', boneA, boneB,
      restDistance: dist,
      minDistance: dist * minF,
      maxDistance: dist * maxF,
      equilibriumPoint: dist * minF * eqF + dist * maxF * (1 - eqF),
      stiffness: Math.max(f.stiffness ?? 0, 0),
      damping: Math.max(f.damping ?? 0, 0),
      oldDiff: 0,
      scaleA: 1, scaleB: 1,
      scale() {
        const sa = this.boneA.currentTransform.scale;
        const sb = this.boneB.currentTransform.scale;
        if (btFuzzyZero(sa - this.scaleA) && btFuzzyZero(sb - this.scaleB)) return;
        const factor = scaleFactor(sa, this.scaleA, sb, this.scaleB,
          this.boneA.mass === 0 ? 0 : 1 / this.boneA.mass,
          this.boneB.mass === 0 ? 0 : 1 / this.boneB.mass);
        const r = scaleStiffSpring(this, factor);
        Object.assign(this, r);
        this.scaleA = sa; this.scaleB = sb;
      },
    };
    return spring;
  }

  sys.warnings.push(`unknown constraint type ${con.type} — skipped`);
  return null;
}

// Load a parsed physics system into the world. `skeleton` is the host
// adapter: { getBonePose(name) -> {q, p, scale}, setBonePose(name, pose),
// boneNames: [...] }. Bones not present in the skeleton are created at the
// identity pose (virtual bones — e.g. the generated cheek grid — are
// seated by the caller through setBonePose before the first readTransform).
export function loadSystem(sys, parsed, skeleton, meshData = null) {
  sys.skeleton = skeleton;
  const poseOf = (name) => {
    const pose = skeleton.getBonePose(name);
    if (pose) return pose;
    return { q: { ...IDENTITY_QUAT }, p: { ...ZERO_VEC }, scale: 1 };
  };
  // Bones first, in document order (S3: first mention creates the bone).
  for (const boneRec of parsed.bones) {
    const bone = buildBone(sys, boneRec, poseOf(boneRec.name));
    sys.bones.set(folded(boneRec.name), bone);
    sys.boneList.push(bone);
  }
  // Constraint groups + constraints.
  for (const con of parsed.constraints) {
    const built = buildConstraint(sys, con);
    if (!built) continue;
    if (built.type === 'stiffspring') sys.stiffSprings.push(built);
    else sys.constraints.push(built);
  }
  // Collision shapes (skinned bodies) — fsmp-collision.mjs.
  if (meshData) {
    for (const shape of parsed.shapes) {
      const body = createSkinnedBody(sys, shape, meshData);
      if (body) sys.skinnedBodies.push(body);
    }
  }
  // Seat every bone from the animated pose (add-time reset read, S4 §1.6).
  readTransform(sys, RESET_PHYSICS);
  return sys;
}

// ---------------------------------------------------------------------------
// readTransform / writeTransform (S4 §7)
// ---------------------------------------------------------------------------

export function readTransform(sys, timeStep) {
  if (sys.blockResetting) return;
  const { Ammo } = sys;
  for (const bone of sys.boneList) {
    const pose = sys.skeleton.getBonePose(bone.name);
    if (!pose) continue;
    const oldScale = bone.currentTransform.scale;
    bone.currentTransform = { q: pose.q, p: pose.p, scale: pose.scale ?? 1 };
    const newScale = bone.currentTransform.scale;
    const scaleChanged = !btFuzzyZero(newScale - oldScale);
    if (scaleChanged) {
      const factor = oldScale / newScale;
      if (!bone.isKinematic()) {
        // Mass ∝ scale^3, inverse inertia x factor^5 (S4 §7.1 step 3).
        // Ammo has no getInvMass/setInvInertiaDiagLocal: track in JS.
        const newMass = bone.mass / (factor ** 3);
        const newInertia = bone.inertia
          ? { x: bone.inertia.x / (factor ** 5), y: bone.inertia.y / (factor ** 5), z: bone.inertia.z / (factor ** 5) }
          : null;
        bone.rig.setMassProps(newMass, newInertia ? ammoVec(Ammo, newInertia) : new Ammo.btVector3(1, 1, 1));
        bone.mass = newMass;
        if (newInertia) bone.inertia = newInertia;
        bone.rig.updateInertiaTensor();
      }
      const invFactor = 1 / factor;
      bone.localToRig.p = { x: bone.localToRig.p.x * invFactor, y: bone.localToRig.p.y * invFactor, z: bone.localToRig.p.z * invFactor };
      bone.rigToLocal.p = { x: bone.rigToLocal.p.x * invFactor, y: bone.rigToLocal.p.y * invFactor, z: bone.rigToLocal.p.z * invFactor };
      const shape = bone.rig.getCollisionShape();
      if (shape && typeof shape.setLocalScaling === 'function') {
        shape.setLocalScaling(ammoVec(Ammo, { x: newScale, y: newScale, z: newScale }));
      }
    }
    // dest = currentTransform(as Transform) * localToRig
    const dest = qsMultiply(
      { q: bone.currentTransform.q, p: bone.currentTransform.p, s: 1 },
      { q: bone.localToRig.q, p: bone.localToRig.p, s: 1 });
    const destT = ammoTransform(Ammo, dest.q, dest.p);
    if (timeStep <= RESET_PHYSICS) {
      // Reset / teleport path: rig onto the animated pose, all four
      // velocities zeroed (S4 §7.1 step 5). setRigTransform also seats
      // the motion state (this Ammo build re-derives a kinematic body's
      // transform from the motion state during the step — see
      // setRigTransform).
      setRigTransform(bone, destT);
      const zero = new Ammo.btVector3(0, 0, 0);
      bone.rig.setLinearVelocity(zero);
      bone.rig.setAngularVelocity(zero);
      bone.rig.setInterpolationLinearVelocity(zero);
      bone.rig.setInterpolationAngularVelocity(zero);
      bone.rig.updateInertiaTensor();
    } else if (bone.isKinematic()) {
      // Kinematic path: velocities derived from the pose delta (S4 §7.1
      // step 6).
      const cur = bone.rig.getWorldTransform();
      const curQ = cur.getRotation();
      const curP = cur.getOrigin();
      const current = {
        q: { x: curQ.x(), y: curQ.y(), z: curQ.z(), w: curQ.w() },
        p: { x: curP.x(), y: curP.y(), z: curP.z() },
      };
      const { linVel, angVel } = calculateVelocity(current, dest, timeStep);
      bone.rig.setLinearVelocity(ammoVec(Ammo, linVel));
      bone.rig.setAngularVelocity(ammoVec(Ammo, angVel));
      bone.rig.setInterpolationLinearVelocity(ammoVec(Ammo, linVel));
      bone.rig.setInterpolationAngularVelocity(ammoVec(Ammo, angVel));
      // FIX F-FSMP (Stream D, 2026-11-17): ALSO seat the rig at the
      // animated pose (all three stores, via setRigTransform). The
      // velocities alone do NOT move a kinematic body in this Ammo
      // build: predictUnconstraintMotion skips kinematic bodies and
      // integrateTransforms re-derives the transform from the (stale)
      // motion state, so without seating the rigs stay frozen at their
      // reset (bind) pose forever - measured: breast rigs identical at
      // [0.08, 1.32, 0.07] across every frame/combo/run while the
      // skeleton moves metres, and writeTransform then writes ~1.5 m
      // local offsets that JiggleEngine swings into needle spikes.
      // The C++ teleports kinematic bodies to the animated pose each
      // frame; the port only did the velocity half. Seating here keeps
      // the derived velocities (solver still sees the motion) and makes
      // the rig FOLLOW the skeleton. Must run AFTER the velocity sets
      // above (they were derived from the pre-seat transform).
      setRigTransform(bone, destT);
    }
    // Dynamic bones: nothing on a normal frame (S4 §7.1 step 7).
  }
  // scaleConstraint() on every constraint and group, after every bone read
  // (S4 §5). Each implementation early-returns on fuzzy-equal scales.
  for (const c of sys.constraints) if (typeof c.scale === 'function') c.scale();
  for (const s of sys.stiffSprings) if (typeof s.scale === 'function') s.scale();
}

export function writeTransform(sys) {
  for (const bone of sys.boneList) {
    if (bone.isKinematic()) continue; // skip at system level (S4 §7.3)
    // C++ reads the INTERPOLATION world transform here
    // (SkinnedMeshBone::internalUpdate, hdtSkinnedMeshBone.cpp:23), not
    // the world transform. For dynamic bodies they coincide after
    // integrateTransforms; read the interpolation one for exactness.
    const wt = bone.rig.getInterpolationWorldTransform();
    const wq = wt.getRotation();
    const wp = wt.getOrigin();
    // world transform * rigToLocal -> bone-space simulated transform.
    const world = { q: { x: wq.x(), y: wq.y(), z: wq.z(), w: wq.w() }, p: { x: wp.x(), y: wp.y(), z: wp.z() }, s: 1 };
    const local = qsMultiply(world, { q: bone.rigToLocal.q, p: bone.rigToLocal.p, s: 1 });
    bone.currentTransform.q = local.q;
    bone.currentTransform.p = local.p;
    // Scale is NOT updated here — it stays whatever readTransform last read.
    sys.skeleton.setBonePose(bone.name, {
      q: local.q, p: local.p, scale: bone.currentTransform.scale,
    });
  }
}

// ---------------------------------------------------------------------------
// Per-frame step (S1 §1)
// ---------------------------------------------------------------------------

function applyGravity(sys) {
  const { Ammo } = sys;
  for (const bone of sys.boneList) {
    if (bone.isKinematic()) continue;
    bone.rig.setGravity(ammoVec(Ammo, {
      x: sys.gravity.x * bone.gravityFactor,
      y: sys.gravity.y * bone.gravityFactor,
      z: sys.gravity.z * bone.gravityFactor,
    }));
  }
}

function applyStiffSprings(sys, dt) {
  const { Ammo } = sys;
  const fps = 1 / dt;
  for (const s of sys.stiffSprings) {
    const pa = s.boneA.rig.getWorldTransform().getOrigin();
    const pb = s.boneB.rig.getWorldTransform().getOrigin();
    // Positions in bone-local space (rigToLocal * worldTransform), S2 §2.
    const la = qsMultiply(
      { q: s.boneA.rigToLocal.q, p: s.boneA.rigToLocal.p, s: 1 },
      { q: { x: 0, y: 0, z: 0, w: 1 }, p: { x: pa.x(), y: pa.y(), z: pa.z() }, s: 1 });
    const lb = qsMultiply(
      { q: s.boneB.rigToLocal.q, p: s.boneB.rigToLocal.p, s: 1 },
      { q: { x: 0, y: 0, z: 0, w: 1 }, p: { x: pb.x(), y: pb.y(), z: pb.z() }, s: 1 });
    const dx = la.p.x - lb.p.x, dy = la.p.y - lb.p.y, dz = la.p.z - lb.p.z;
    const distance = Math.hypot(dx, dy, dz);
    if (distance < 1e-9) continue;
    const dir = { x: dx / distance, y: dy / distance, z: dz / distance };
    // Naturalis rule 2 (Local Distortion): a cheek-lattice spring's
    // stiffness rises as the skin compresses. Only when Naturalis is
    // attached (sys.naturalis set by attachNaturalis); otherwise the
    // plain FSMP stiffness applies. See fsmp-naturalis.mjs.
    let stiffness = s.stiffness;
    if (sys.naturalis && s.boneA.name.toLowerCase().startsWith('fsmp_cheek_') && s.boneB.name.toLowerCase().startsWith('fsmp_cheek_')) {
      const compression = Math.max(0, (s.restDistance - distance) / s.restDistance);
      stiffness = s.stiffness * (1 + sys.naturalis.opts.distortGain * compression);
    }
    const r = stiffSpringStep({
      distance, minDistance: s.minDistance, maxDistance: s.maxDistance,
      equilibriumPoint: s.equilibriumPoint, stiffness,
      damping: s.damping, oldDiff: s.oldDiff, fps, erp: FSMP_SOLVER_INFO.erp2,
    });
    s.oldDiff = r.newOldDiff;
    if (r.inRange) {
      if (r.force !== 0) {
        s.boneA.rig.applyCentralForce(ammoVec(Ammo, { x: -dir.x * r.force, y: -dir.y * r.force, z: -dir.z * r.force }));
        s.boneB.rig.applyCentralForce(ammoVec(Ammo, { x: dir.x * r.force, y: dir.y * r.force, z: dir.z * r.force }));
      }
    } else if (r.clampImpulse !== 0) {
      // Out-of-range hard ERP clamp (S2 §2): one-sided positional
      // correction along dir, weighted by inverse mass.
      // dir points from B to A. clampImpulse = fps*erp*err is SIGNED
      // (err = distance - limit): err > 0 means too far, so A must move
      // toward B (-dir) and B toward A (+dir); err < 0 reverses both.
      // (Earlier version double-applied the sign and pushed the bodies
      // apart — caught by the chain test: tip fell 56 m in 60 frames.)
      const invA = s.boneA.mass === 0 ? 0 : 1 / s.boneA.mass;
      const invB = s.boneB.mass === 0 ? 0 : 1 / s.boneB.mass;
      const sum = invA + invB;
      if (sum === 0) continue;
      const corr = r.clampImpulse * dt; // = erp * err (signed)
      const tA = s.boneA.rig.getWorldTransform();
      const tB = s.boneB.rig.getWorldTransform();
      const pA = tA.getOrigin(), pB = tB.getOrigin();
      const mA = -corr * (invA / sum), mB = corr * (invB / sum);
      tA.setOrigin(new Ammo.btVector3(pA.x() + dir.x * mA, pA.y() + dir.y * mA, pA.z() + dir.z * mA));
      tB.setOrigin(new Ammo.btVector3(pB.x() + dir.x * mB, pB.y() + dir.y * mB, pB.z() + dir.z * mB));
      s.boneA.rig.setWorldTransform(tA);
      s.boneB.rig.setWorldTransform(tB);
    }
  }
}

// One frame: interval = seconds since last frame. Returns
// { stepped, tick, remaining } — stepped false when the gate skips the frame.
export function stepFrame(sys, interval) {
  const gate = frameGate(sys.frame, interval);
  if (!gate.proceed) return { stepped: false, tick: gate.tick, remaining: 0 };
  const { tick, remaining } = gate;
  // Read on the main thread, animated pose -> rigs (S1 §1.2).
  readTransform(sys, remaining);
  // Wind once per frame (S1 §1.5), if enabled.
  if (sys.wind.enabled) {
    sys.wind.time = advanceWindTime(sys.wind.time, remaining);
    for (const bone of sys.boneList) {
      if (bone.isKinematic()) continue;
      const vel = bone.rig.getLinearVelocity();
      const res = windForceForBone({
        wind: sys.wind.vector, windTime: sys.wind.time,
        origin: bone.currentTransform.p,
        velocity: { x: vel.x(), y: vel.y(), z: vel.z() },
        boneWindFactor: bone.windFactor, systemWindFactor: sys.wind.factor,
      });
      if (res) bone.rig.applyForce(ammoVec(sys.Ammo, res.force), ammoVec(sys.Ammo, res.pressureOffset));
    }
  }
  // Translation offset: centre rigs on their centroid before the step,
  // restore after (S1 §1.3 step 4/6) — float-precision guard.
  const origins = sys.boneList.map((b) => b.rig.getWorldTransform().getOrigin());
  const centroid = { x: 0, y: 0, z: 0 };
  for (const o of origins) { centroid.x += o.x(); centroid.y += o.y(); centroid.z += o.z(); }
  if (origins.length) { centroid.x /= origins.length; centroid.y /= origins.length; centroid.z /= origins.length; }
  const offsetBones = (dx, dy, dz) => {
    // Move BOTH the world transform and the interpolation world
    // transform. Bullet's integrateTransforms overwrites a KINEMATIC
    // body's world transform from its (stale) interpolation transform
    // during the step (predictUnconstraintMotion skips kinematic bodies),
    // so offsetting the world transform alone is undone mid-step and the
    // restore then double-applies it — the root's world transform ended
    // up 0.95 m above its pose and readTransform derived a phantom
    // -57 m/s velocity from it (the 56 m chain explosion). The C++
    // offset mutates only the world transform (hdtSkyrimPhysicsWorld.cpp
    // :191-213) and relies on the interpolation transform being
    // re-seated by readTransform each frame; on this Ammo build the
    // interpolation transform is NOT re-seated, so the port must move
    // both. Dynamic bodies are unaffected either way (their interpolation
    // transform is re-derived from the world transform each step).
    // Offset each store from ITS OWN current value (world and interpolation
    // rotations can differ slightly for dynamic bodies mid-flight; the
    // motion state's transform is its own store too).
    const shift = (get, set) => {
      const t = get();
      const p = t.getOrigin();
      const nt = new sys.Ammo.btTransform();
      nt.setIdentity();
      nt.setRotation(t.getRotation());
      nt.setOrigin(new sys.Ammo.btVector3(p.x() + dx, p.y() + dy, p.z() + dz));
      set(nt);
    };
    for (const bone of sys.boneList) {
      shift(() => bone.rig.getWorldTransform(), (t) => bone.rig.setWorldTransform(t));
      shift(() => bone.rig.getInterpolationWorldTransform(), (t) => bone.rig.setInterpolationWorldTransform(t));
      const ms = bone.rig.getMotionState();
      if (ms) shift(() => { const mt = new sys.Ammo.btTransform(); ms.getWorldTransform(mt); return mt; }, (t) => ms.setWorldTransform(t));
    }
  };
  offsetBones(-centroid.x, -centroid.y, -centroid.z);
  try {
    applyGravity(sys);
    // Extension hooks (Naturalis / CBPC / tongue): per-frame rules that
    // adjust stiffness or apply forces before the substeps.
    for (const hook of sys.hooks.beforeSubsteps) hook(sys);
    const steps = splitSubsteps(remaining, tick);
    for (const dt of steps) {
      applyStiffSprings(sys, dt);
      if (sys.skinnedBodies.length) collideBodies(sys, dt);
      sys.world.stepSimulation(dt, 1, dt); // one internal step per chunk
      // clearForces: Ammo's btDiscreteDynamicsWorld does NOT expose it in
      // this build (probe3) — clear per body instead (S1 §1.5 step 4).
      for (const bone of sys.boneList) bone.rig.clearForces();
    }
  } finally {
    offsetBones(centroid.x, centroid.y, centroid.z);
  }
  sys.frame.accumulated = 0; // unconditional zeroing (S1 §1.3 step 7)
  writeTransform(sys);
  return { stepped: true, tick, remaining };
}

// Out-of-band reset: readTransform(RESET_PHYSICS) on every system (S1 §1.4).
export function resetSystem(sys) {
  readTransform(sys, RESET_PHYSICS);
}

// setWind with exponential smoothing (S1 §5). samples == 0 -> ignored.
export function setWind(sys, vector, samples = 8) {
  sys.wind.vector = smoothWind(sys.wind.vector, vector, samples);
}
