// Motion Matching — vec3 / quat math.
// Faithful TypeScript port of orangeduck/Motion-Matching vec.h, quat.h and
// common.h (MIT, Daniel Holden). Only the subset the runtime needs is
// ported; operator overloads become plain functions. Quats are [w, x, y, z]
// Float32Array(4); vec3 is Float32Array(3). Same formulas, same epsilons.

export const PI_F = 3.14159265358979323846;
export const LN2_F = 0.69314718056;

export function clampf(x: number, min: number, max: number): number {
  return x > max ? max : x < min ? min : x;
}
export function minf(x: number, y: number): number { return x < y ? x : y; }
export function maxf(x: number, y: number): number { return x > y ? x : y; }
export function squaref(x: number): number { return x * x; }
export function lerpf(x: number, y: number, a: number): number { return (1 - a) * x + a * y; }
export function signf(x: number): number { return x > 0 ? 1 : x < 0 ? -1 : 0; }
// Holden's fast exp(-x) approximation (spring.h / common.h).
export function fastNegexpf(x: number): number {
  return 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x);
}
export function fastAtan(x: number): number {
  const z = Math.abs(x);
  const w = z > 1.0 ? 1.0 / z : z;
  const y = (PI_F / 4.0) * w - w * (w - 1.0) * (0.2447 + 0.0663 * w);
  const v = z > 1.0 ? PI_F / 2.0 - y : y;
  return x < 0 ? -v : v;
}

export type Vec3 = Float32Array; // length 3
export type Quat = Float32Array; // [w, x, y, z]

export function vec3(x = 0, y = 0, z = 0): Vec3 {
  return new Float32Array([x, y, z]);
}
export function quat(w = 1, x = 0, y = 0, z = 0): Quat {
  return new Float32Array([w, x, y, z]);
}
export function quatIdentity(): Quat { return new Float32Array([1, 0, 0, 0]); }

export function vAdd(a: Vec3, b: Vec3): Vec3 {
  return vec3(a[0] + b[0], a[1] + b[1], a[2] + b[2]);
}
export function vSub(a: Vec3, b: Vec3): Vec3 {
  return vec3(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
}
export function vScale(a: Vec3, s: number): Vec3 {
  return vec3(a[0] * s, a[1] * s, a[2] * s);
}
export function vDot(a: Vec3, b: Vec3): number {
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}
export function vCross(a: Vec3, b: Vec3): Vec3 {
  return vec3(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]);
}
export function vLength(a: Vec3): number {
  return Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
}
export function vNormalize(a: Vec3, eps = 1e-8): Vec3 {
  return vScale(a, 1 / (vLength(a) + eps));
}
export function vLerp(a: Vec3, b: Vec3, t: number): Vec3 {
  return vec3(lerpf(a[0], b[0], t), lerpf(a[1], b[1], t), lerpf(a[2], b[2], t));
}

export function qLength(q: Quat): number {
  return Math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]);
}
export function qNormalize(q: Quat, eps = 1e-8): Quat {
  const s = 1 / (qLength(q) + eps);
  return quat(q[0] * s, q[1] * s, q[2] * s, q[3] * s);
}
export function qInv(q: Quat): Quat {
  // NOTE: orangeduck quat_inv is the conjugate with w negated:
  // quat(-w, x, y, z) — it assumes unit quats and their mul convention.
  return quat(-q[0], q[1], q[2], q[3]);
}
export function qMul(q: Quat, p: Quat): Quat {
  // Matches quat.h quat_mul exactly (note argument order).
  return quat(
    p[0] * q[0] - p[1] * q[1] - p[2] * q[2] - p[3] * q[3],
    p[0] * q[1] + p[1] * q[0] - p[2] * q[3] + p[3] * q[2],
    p[0] * q[2] + p[1] * q[3] + p[2] * q[0] - p[3] * q[1],
    p[0] * q[3] - p[1] * q[2] + p[2] * q[1] + p[3] * q[0],
  );
}
export function qInvMul(q: Quat, p: Quat): Quat { return qMul(qInv(q), p); }
export function qMulInv(q: Quat, p: Quat): Quat { return qMul(q, qInv(p)); }
export function qMulVec3(q: Quat, v: Vec3): Vec3 {
  const u = vec3(q[1], q[2], q[3]);
  const t = vScale(vCross(u, v), 2.0);
  return vAdd(vAdd(v, vScale(t, q[0])), vCross(u, t));
}
export function qInvMulVec3(q: Quat, v: Vec3): Vec3 { return qMulVec3(qInv(q), v); }
export function qAbs(q: Quat): Quat {
  return q[0] < 0 ? quat(-q[0], -q[1], -q[2], -q[3]) : quat(q[0], q[1], q[2], q[3]);
}
export function qExp(v: Vec3, eps = 1e-8): Quat {
  const halfangle = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
  if (halfangle < eps) return qNormalize(quat(1.0, v[0], v[1], v[2]));
  const c = Math.cos(halfangle);
  const s = Math.sin(halfangle) / halfangle;
  return quat(c, s * v[0], s * v[1], s * v[2]);
}
export function qLog(q: Quat, eps = 1e-8): Vec3 {
  const len = Math.sqrt(q[1] * q[1] + q[2] * q[2] + q[3] * q[3]);
  if (len < eps) return vec3(q[1], q[2], q[3]);
  const halfangle = Math.acos(clampf(q[0], -1, 1));
  const s = halfangle / len;
  return vec3(q[1] * s, q[2] * s, q[3] * s);
}
export function qFromScaledAngleAxis(v: Vec3, eps = 1e-8): Quat {
  return qExp(vScale(v, 0.5), eps);
}
export function qToScaledAngleAxis(q: Quat, eps = 1e-8): Vec3 {
  return vScale(qLog(q, eps), 2.0);
}
export function qDifferentiateAngularVelocity(next: Quat, curr: Quat, dt: number, eps = 1e-8): Vec3 {
  return vScale(qToScaledAngleAxis(qAbs(qMul(next, qInv(curr))), eps), 1 / dt);
}
export function qIntegrateAngularVelocity(vel: Vec3, curr: Quat, dt: number, eps = 1e-8): Quat {
  return qMul(qFromScaledAngleAxis(vScale(vel, dt), eps), curr);
}
export function qFromAngleAxis(angle: number, axis: Vec3): Quat {
  const c = Math.cos(angle / 2);
  const s = Math.sin(angle / 2);
  return quat(c, s * axis[0], s * axis[1], s * axis[2]);
}
export function qDot(q: Quat, p: Quat): number {
  return q[0] * p[0] + q[1] * p[1] + q[2] * p[2] + q[3] * p[3];
}
export function qNlerp(q: Quat, p: Quat, alpha: number): Quat {
  return qNormalize(quat(
    lerpf(q[0], p[0], alpha), lerpf(q[1], p[1], alpha),
    lerpf(q[2], p[2], alpha), lerpf(q[3], p[3], alpha)));
}
export function qNlerpShortest(q: Quat, p: Quat, alpha: number): Quat {
  if (qDot(q, p) < 0) p = quat(-p[0], -p[1], -p[2], -p[3]);
  return qNlerp(q, p, alpha);
}
export function qSlerpShortest(q: Quat, p: Quat, alpha: number, eps = 1e-5): Quat {
  if (qDot(q, p) < 0) p = quat(-p[0], -p[1], -p[2], -p[3]);
  const dot = qDot(q, p);
  const theta = Math.acos(clampf(dot, -1, 1));
  if (theta < eps) return qNlerp(q, p, alpha);
  const r = qNormalize(quat(
    p[0] - q[0] * dot, p[1] - q[1] * dot, p[2] - q[2] * dot, p[3] - q[3] * dot));
  const c = Math.cos(theta * alpha), s = Math.sin(theta * alpha);
  return quat(
    q[0] * c + r[0] * s, q[1] * c + r[1] * s,
    q[2] * c + r[2] * s, q[3] * c + r[3] * s);
}
// Zeux approx slerp (quat.h) — used by the spring damper.
export function qSlerpShortestApprox(q: Quat, p: Quat, alpha: number): Quat {
  let ca = qDot(q, p);
  if (ca < 0) { p = quat(-p[0], -p[1], -p[2], -p[3]); }
  const d = Math.abs(ca);
  const a = 1.0904 + d * (-3.2452 + d * (3.55645 - d * 1.43519));
  const b = 0.848013 + d * (-1.06021 + d * 0.215638);
  const k = a * (alpha - 0.5) * (alpha - 0.5) + b;
  const oalpha = alpha + alpha * (alpha - 0.5) * (alpha - 1) * k;
  return qNlerp(q, p, oalpha);
}
export function qAngleBetween(q: Quat, p: Quat): number {
  const diff = qAbs(qMulInv(q, p));
  return 2.0 * Math.acos(clampf(diff[0], -1, 1));
}
export function qBetween(p: Vec3, q: Vec3): Quat {
  const c = vCross(p, q);
  return qNormalize(quat(
    Math.sqrt(vDot(p, p) * vDot(q, q)) + vDot(p, q), c[0], c[1], c[2]));
}
