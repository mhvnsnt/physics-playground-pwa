// Motion Matching — springs + inertialization.
// Faithful TypeScript port of orangeduck/Motion-Matching spring.h
// (MIT, Daniel Holden; "Spring It On" exact critically-damped springs).
// State is held in small mutable objects so the update functions can
// write back in place, matching the C++ reference semantics.

import {
  LN2_F, PI_F, lerpf, fastNegexpf,
  type Vec3, type Quat,
  vec3, vAdd, vSub, vScale, vLerp,
  qSlerpShortestApprox, qAbs, qMul, qInv, qMulVec3,
  qToScaledAngleAxis, qFromScaledAngleAxis,
} from './vec3-quat.ts';

export function damperExact(x: number, g: number, halflife: number, dt: number, eps = 1e-5): number {
  return lerpf(x, g, 1.0 - fastNegexpf((LN2_F * dt) / (halflife + eps)));
}
export function damperExactVec3(x: Vec3, g: Vec3, halflife: number, dt: number, eps = 1e-5): Vec3 {
  return vLerp(x, g, 1.0 - fastNegexpf((LN2_F * dt) / (halflife + eps)));
}
export function damperExactQuat(x: Quat, g: Quat, halflife: number, dt: number, eps = 1e-5): Quat {
  return qSlerpShortestApprox(x, g, 1.0 - fastNegexpf((LN2_F * dt) / (halflife + eps)));
}
export function dampAdjustmentExact(g: number, halflife: number, dt: number, eps = 1e-5): number {
  return g * (1.0 - fastNegexpf((LN2_F * dt) / (halflife + eps)));
}
export function dampAdjustmentExactVec3(g: Vec3, halflife: number, dt: number, eps = 1e-5): Vec3 {
  return vScale(g, 1.0 - fastNegexpf((LN2_F * dt) / (halflife + eps)));
}
export function dampAdjustmentExactQuat(g: Quat, halflife: number, dt: number, eps = 1e-5): Quat {
  // quat_slerp_shortest_approx(quat(), g, t) — identity to g.
  return qSlerpShortestApprox(new Float32Array([1, 0, 0, 0]), g, 1.0 - fastNegexpf((LN2_F * dt) / (halflife + eps)));
}

export function halflifeToDamping(halflife: number, eps = 1e-5): number {
  return (4.0 * LN2_F) / (halflife + eps);
}
export function dampingToHalflife(damping: number, eps = 1e-5): number {
  return (4.0 * LN2_F) / (damping + eps);
}
export function frequencyToStiffness(frequency: number): number {
  return (2.0 * PI_F * frequency) ** 2;
}
export function stiffnessToFrequency(stiffness: number): number {
  return Math.sqrt(stiffness) / (2.0 * PI_F);
}

// Mutable scalar spring state { x, v }.
export interface SpringScalar { x: number; v: number }
export interface SpringVec3 { x: Vec3; v: Vec3 }
export interface SpringQuat { x: Quat; v: Vec3 }

export function simpleSpringDamperExact(s: SpringScalar, xGoal: number, halflife: number, dt: number): void {
  const y = halflifeToDamping(halflife) / 2.0;
  const j0 = s.x - xGoal;
  const j1 = s.v + j0 * y;
  const eydt = fastNegexpf(y * dt);
  s.x = eydt * (j0 + j1 * dt) + xGoal;
  s.v = eydt * (s.v - j1 * y * dt);
}
export function simpleSpringDamperExactVec3(s: SpringVec3, xGoal: Vec3, halflife: number, dt: number): void {
  const y = halflifeToDamping(halflife) / 2.0;
  const j0 = vAdd(s.x, vScale(xGoal, -1));
  const j1 = vAdd(s.v, vScale(j0, y));
  const eydt = fastNegexpf(y * dt);
  s.x = vAdd(vScale(vAdd(j0, vScale(j1, dt)), eydt), xGoal);
  s.v = vScale(vAdd(s.v, vScale(j1, -y * dt)), eydt);
}
export function simpleSpringDamperExactQuat(s: SpringQuat, xGoal: Quat, halflife: number, dt: number): void {
  const y = halflifeToDamping(halflife) / 2.0;
  const j0 = qToScaledAngleAxis(qAbs(qMul(s.x, qInv(xGoal))));
  const j1 = vAdd(s.v, vScale(j0, y));
  const eydt = fastNegexpf(y * dt);
  s.x = qMul(qFromScaledAngleAxis(vScale(vAdd(j0, vScale(j1, dt)), eydt)), xGoal);
  s.v = vScale(vAdd(s.v, vScale(j1, -y * dt)), eydt);
}

export function decaySpringDamperExact(s: SpringScalar, halflife: number, dt: number): void {
  const y = halflifeToDamping(halflife) / 2.0;
  const j1 = s.v + s.x * y;
  const eydt = fastNegexpf(y * dt);
  s.x = eydt * (s.x + j1 * dt);
  s.v = eydt * (s.v - j1 * y * dt);
}
export function decaySpringDamperExactVec3(s: SpringVec3, halflife: number, dt: number): void {
  const y = halflifeToDamping(halflife) / 2.0;
  const j1 = vAdd(s.v, vScale(s.x, y));
  const eydt = fastNegexpf(y * dt);
  s.x = vScale(vAdd(s.x, vScale(j1, dt)), eydt);
  s.v = vScale(vAdd(s.v, vScale(j1, -y * dt)), eydt);
}
export function decaySpringDamperExactQuat(s: SpringQuat, halflife: number, dt: number): void {
  const y = halflifeToDamping(halflife) / 2.0;
  const j0 = qToScaledAngleAxis(s.x);
  const j1 = vAdd(s.v, vScale(j0, y));
  const eydt = fastNegexpf(y * dt);
  s.x = qFromScaledAngleAxis(vScale(vAdd(j0, vScale(j1, dt)), eydt));
  s.v = vScale(vAdd(s.v, vScale(j1, -y * dt)), eydt);
}

// Inertialization (Holden "Inertialization: High-Performance Animation
// Transitions"). off holds the transition offset; transition() computes it
// from src->dst, update() decays it and adds it to the incoming pose.
export interface InertialVec3 { offX: Vec3; offV: Vec3 }
export interface InertialQuat { offX: Quat; offV: Vec3 }

export function inertializeTransitionVec3(
  st: InertialVec3, srcX: Vec3, srcV: Vec3, dstX: Vec3, dstV: Vec3,
): void {
  st.offX = vSub(vAdd(srcX, st.offX), dstX);
  st.offV = vSub(vAdd(srcV, st.offV), dstV);
}
export function inertializeUpdateVec3(
  st: InertialVec3, inX: Vec3, inV: Vec3, halflife: number, dt: number,
): { outX: Vec3; outV: Vec3 } {
  const s: SpringVec3 = { x: st.offX, v: st.offV };
  decaySpringDamperExactVec3(s, halflife, dt);
  st.offX = s.x; st.offV = s.v;
  return { outX: vAdd(inX, st.offX), outV: vAdd(inV, st.offV) };
}
export function inertializeTransitionQuat(
  st: InertialQuat, srcX: Quat, srcV: Vec3, dstX: Quat, dstV: Vec3,
): void {
  st.offX = qAbs(qMul(qMul(st.offX, srcX), qInv(dstX)));
  st.offV = vSub(vAdd(st.offV, srcV), dstV);
}
export function inertializeUpdateQuat(
  st: InertialQuat, inX: Quat, inV: Vec3, halflife: number, dt: number,
): { outX: Quat; outV: Vec3 } {
  const s: SpringQuat = { x: st.offX, v: st.offV };
  decaySpringDamperExactQuat(s, halflife, dt);
  st.offX = s.x; st.offV = s.v;
  return { outX: qMul(st.offX, inX), outV: vAdd(st.offV, qMulVec3(st.offX, inV)) };
}

export function makeInertialVec3(): InertialVec3 {
  return { offX: vec3(), offV: vec3() };
}
export function makeInertialQuat(): InertialQuat {
  return { offX: new Float32Array([1, 0, 0, 0]), offV: vec3() };
}
