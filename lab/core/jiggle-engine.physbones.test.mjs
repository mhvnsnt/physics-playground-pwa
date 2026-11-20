// PhysBones layer node tests — run: node lab/core/jiggle-engine.physbones.test.mjs
// Tests the L4 (CEILING-completion, go-ahead #11 / C-40) PhysBones layer on
// lab/core/jiggle-engine.js: SquishyBones-equivalent bone-length-change term,
// Angle/Hinge/Polar limits, sphere/capsule/plane colliders, grab & pose,
// gravity falloff, immobile, and back-compat (no physbones config).
// Minimal THREE stub with REAL rotation math (quaternion/matrix composition),
// so poseBones round-trips for real. No browser, no repo three.js needed.
// Writes results JSON next to this file; exits 1 on any failure.
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const require = createRequire(import.meta.url);
const Engine = require('./jiggle-engine.js');

const __dirname = dirname(fileURLToPath(import.meta.url));
let fails = 0;
const results = [];
function check(name, ok, detail) {
  results.push({ name, pass: !!ok, detail: detail || '' });
  console.log((ok ? 'PASS' : 'FAIL') + ' ' + name + (detail ? ' — ' + detail : ''));
  if (!ok) fails++;
}
function approx(a, b, eps) { return Math.abs(a - b) <= eps; }

/* ---------- minimal THREE with real math ---------- */
class Vector3 {
  constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; }
  set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; }
  clone() { return new Vector3(this.x, this.y, this.z); }
  copy(v) { this.x = v.x; this.y = v.y; this.z = v.z; return this; }
  addScaledVector(v, s) { this.x += v.x * s; this.y += v.y * s; this.z += v.z * s; return this; }
  subVectors(a, b) { this.x = a.x - b.x; this.y = a.y - b.y; this.z = a.z - b.z; return this; }
  multiplyScalar(s) { this.x *= s; this.y *= s; this.z *= s; return this; }
  length() { return Math.hypot(this.x, this.y, this.z); }
  dot(v) { return this.x * v.x + this.y * v.y + this.z * v.z; }
  crossVectors(a, b) {
    this.x = a.y * b.z - a.z * b.y; this.y = a.z * b.x - a.x * b.z; this.z = a.x * b.y - a.y * b.x;
    return this;
  }
  applyQuaternion(q) {
    const x = this.x, y = this.y, z = this.z;
    const qx = q.x, qy = q.y, qz = q.z, qw = q.w;
    const ix = qw * x + qy * z - qz * y, iy = qw * y + qz * x - qx * z,
      iz = qw * z + qx * y - qy * x, iw = -qx * x - qy * y - qz * z;
    this.x = ix * qw + iw * -qx + iy * -qz - iz * -qy;
    this.y = iy * qw + iw * -qy + iz * -qx - ix * -qz;
    this.z = iz * qw + iw * -qz + ix * -qy - iy * -qx;
    return this;
  }
}
class Quaternion {
  constructor(x = 0, y = 0, z = 0, w = 1) { this.x = x; this.y = y; this.z = z; this.w = w; }
  copy(q) { this.x = q.x; this.y = q.y; this.z = q.z; this.w = q.w; return this; }
  multiply(q) {
    const ax = this.x, ay = this.y, az = this.z, aw = this.w;
    this.x = ax * q.w + aw * q.x + ay * q.z - az * q.y;
    this.y = ay * q.w + aw * q.y + az * q.x - ax * q.z;
    this.z = az * q.w + aw * q.z + ax * q.y - ay * q.x;
    this.w = aw * q.w - ax * q.x - ay * q.y - az * q.z;
    return this;
  }
  invert() {
    const n2 = this.x * this.x + this.y * this.y + this.z * this.z + this.w * this.w || 1;
    this.x = -this.x / n2; this.y = -this.y / n2; this.z = -this.z / n2; this.w = this.w / n2;
    return this;
  }
  setFromUnitVectors(vFrom, vTo) {
    let r = vFrom.dot(vTo) + 1;
    let x, y, z;
    if (r < 1e-6) {
      r = 0;
      if (Math.abs(vFrom.x) > Math.abs(vFrom.z)) { x = -vFrom.y; y = vFrom.x; z = 0; }
      else { x = 0; y = -vFrom.z; z = vFrom.y; }
    } else {
      const c = new Vector3().crossVectors(vFrom, vTo);
      x = c.x; y = c.y; z = c.z;
    }
    const l = Math.hypot(x, y, z, r) || 1;
    this.x = x / l; this.y = y / l; this.z = z / l; this.w = r / l;
    return this;
  }
}
/* Column-major 4x4, three.js conventions. */
function composeMatrix(px, py, pz, q) {
  const x = q.x, y = q.y, z = q.z, w = q.w;
  const x2 = x + x, y2 = y + y, z2 = z + z;
  const xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2;
  return [1 - (yy + zz), xy + wz, xz - wy, 0, xy - wz, 1 - (xx + zz), yz + wx, 0,
    xz + wy, yz - wx, 1 - (xx + yy), 0, px, py, pz, 1];
}
function mulMat(a, b) {
  const o = new Array(16).fill(0);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    let s = 0;
    for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
    o[c * 4 + r] = s;
  }
  return o;
}
function quatFromMatrix(m) {
  const t = m[0] + m[5] + m[10];
  let x, y, z, w;
  if (t > 0) {
    const s = Math.sqrt(t + 1) * 2;
    w = 0.25 * s; x = (m[6] - m[9]) / s; y = (m[8] - m[2]) / s; z = (m[1] - m[4]) / s;
  } else if (m[0] > m[5] && m[0] > m[10]) {
    const s = Math.sqrt(1 + m[0] - m[5] - m[10]) * 2;
    w = (m[6] - m[9]) / s; x = 0.25 * s; y = (m[1] + m[4]) / s; z = (m[8] + m[2]) / s;
  } else if (m[5] > m[10]) {
    const s = Math.sqrt(1 + m[5] - m[0] - m[10]) * 2;
    w = (m[8] - m[2]) / s; x = (m[1] + m[4]) / s; y = 0.25 * s; z = (m[6] + m[9]) / s;
  } else {
    const s = Math.sqrt(1 + m[10] - m[0] - m[5]) * 2;
    w = (m[1] - m[4]) / s; x = (m[8] + m[2]) / s; y = (m[6] + m[9]) / s; z = 0.25 * s;
  }
  return new Quaternion(x, y, z, w);
}
class Bone {
  constructor(name) {
    this.name = name; this.isBone = true; this.children = []; this.parent = null;
    this.position = new Vector3(); this.quaternion = new Quaternion();
    this.matrixWorld = composeMatrix(0, 0, 0, this.quaternion);
  }
  add(c) { c.parent = this; this.children.push(c); return this; }
  traverse(cb) { cb(this); for (const ch of this.children) ch.traverse(cb); }
  updateWorldMatrix() {
    const local = composeMatrix(this.position.x, this.position.y, this.position.z, this.quaternion);
    this.matrixWorld = this.parent ? mulMat(this.parent.matrixWorld, local) : local;
    for (const ch of this.children) ch.updateWorldMatrix();
  }
  getWorldPosition(t) {
    this.updateWorldMatrix();
    return t.set(this.matrixWorld[12], this.matrixWorld[13], this.matrixWorld[14]);
  }
  getWorldQuaternion(t) {
    this.updateWorldMatrix();
    return t.copy(quatFromMatrix(this.matrixWorld));
  }
}
const THREE = { Vector3, Quaternion };

/* ---------- rig builders ---------- */
function makeRoot() {
  const root = new Bone('__scene__');
  root.isBone = false;
  return root;
}
function addChain(root, names, localPositions) {
  let parent = root;
  const bones = [];
  names.forEach((n, i) => {
    const b = new Bone(n);
    b.position.set(localPositions[i][0], localPositions[i][1], localPositions[i][2]);
    parent.add(b); bones.push(b); parent = b;
  });
  root.updateWorldMatrix();
  return bones;
}
/* Vertical hanging chain: rest direction (0,-1,0), 0.1 m segments. */
function verticalEngine(pb) {
  const root = makeRoot();
  addChain(root, ['DEF-breast.L', 'DEF-breast.L.001', 'DEF-breast.L.002'],
    [[0, 1, 0], [0, -0.1, 0], [0, -0.1, 0]]);
  const eng = Engine.create(THREE, root, { stiffness: 60, damping: 1.4, gravity: 0 });
  if (pb) eng.applyPhysbonesProfile({ physbones: { chains: [{ rootTransform: 'DEF-breast.L', ...pb }] } });
  return { root, eng };
}
function segAngleDeg(chain, i) {
  const a = chain.pts[i].p, b = chain.pts[i + 1].p, rd = chain.restDirs[i];
  const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
  const l = Math.hypot(dx, dy, dz) || 1e-6;
  const cos = Math.max(-1, Math.min(1, (dx * rd.x + dy * rd.y + dz * rd.z) / l));
  return Math.acos(cos) * 180 / Math.PI;
}
function segLen(chain, i) {
  const a = chain.pts[i].p, b = chain.pts[i + 1].p;
  return Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
}

/* ---------- 1. back-compat: no physbones config ---------- */
{
  const { eng } = verticalEngine(null);
  const ch = eng.chains[0];
  check('back-compat: one breast chain detected', eng.chains.length === 1 && ch.catId === 'breast', eng.chains.map(c => c.id).join(','));
  for (let s = 0; s < 60; s++) eng.step(1 / 60);
  const finite = ch.pts.every(p => [p.p.x, p.p.y, p.p.z].every(Number.isFinite));
  check('back-compat: 60 steps, all points finite', finite);
  const lenOk = ch.lens.every((L, i) => approx(segLen(ch, i), L, L * 0.02));
  check('back-compat: segment lengths stay at rest (<=2%)', lenOk,
    ch.lens.map((L, i) => segLen(ch, i).toFixed(4) + '/' + L.toFixed(4)).join(' '));
  check('back-compat: no pb state without config', ch.pb === null && ch.lenF.every(f => f === 1));
}

/* ---------- 2. stretch: motion stretches, clamped at maxStretch ---------- */
{
  const { eng } = verticalEngine({ stretchMotion: 1, maxStretch: 1.5, maxSquish: 0.5, gravity: 0 });
  const ch = eng.chains[0];
  /* Inject a strong downward axial velocity on the tip (pp above p). */
  for (let s = 0; s < 10; s++) {
    ch.pts[3].pp.y = ch.pts[3].p.y + 0.1;
    ch.pts[2].pp.y = ch.pts[2].p.y + 0.02;
    eng.step(1 / 60);
  }
  check('stretch: lenF rises above 1 under axial motion', ch.lenF[2] > 1.01, 'lenF=' + ch.lenF.map(f => f.toFixed(4)).join(','));
  check('stretch: lenF clamped at maxStretch', ch.lenF.every(f => f <= 1.5 + 1e-9));
  check('stretch: effective segment length exceeds rest', segLen(ch, 2) > ch.lens[2] * 1.005,
    segLen(ch, 2).toFixed(4) + ' vs rest ' + ch.lens[2].toFixed(4));
  const st = eng.getPhysboneState(ch.id);
  check('stretch: readout _Stretch in (0,1]', st.stretch > 0 && st.stretch <= 1, 'stretch=' + st.stretch.toFixed(3));
}

/* ---------- 3. squish: compression shrinks, clamped at maxSquish ----------
 * Single upward impulse on the middle point (not a sustained push: a
 * sustained 6 m/s shove would flip a 0.1 m segment inside-out, which is
 * what Angle limits are for — see the preset doc). */
{
  const { eng } = verticalEngine({ stretchMotion: 1, maxStretch: 1.5, maxSquish: 0.5, gravity: 0 });
  const ch = eng.chains[0];
  ch.pts[2].pp.y = ch.pts[2].p.y - 0.02;
  for (let s = 0; s < 3; s++) eng.step(1 / 60);
  check('squish: lenF falls below 1 under axial compression', ch.lenF[1] < 0.99, 'lenF=' + ch.lenF.map(f => f.toFixed(4)).join(','));
  check('squish: lenF clamped at maxSquish', ch.lenF.every(f => f >= 0.5 - 1e-9));
  const st = eng.getPhysboneState(ch.id);
  check('squish: readout _Squish in (0,1]', st.squish > 0 && st.squish <= 1, 'squish=' + st.squish.toFixed(3));
}

/* ---------- 4. stretchMotion 0: no length change from motion ---------- */
{
  const { eng } = verticalEngine({ stretchMotion: 0, maxStretch: 1.5, maxSquish: 0.5, gravity: 0 });
  const ch = eng.chains[0];
  for (let s = 0; s < 10; s++) {
    ch.pts[3].pp.y = ch.pts[3].p.y + 0.1;
    eng.step(1 / 60);
  }
  check('stretchMotion 0: lenF stays 1.0', ch.lenF.every(f => f === 1), 'lenF=' + ch.lenF.join(','));
}

/* ---------- 5. Angle limit clamps the cone ---------- */
{
  const { eng } = verticalEngine({ limitType: 'Angle', maxAngle: 30, gravity: 0 });
  const ch = eng.chains[0];
  ch.pts[3].p.x = 0.15; ch.pts[3].p.z = 0;
  ch.pts[3].pp.copy(ch.pts[3].p);
  for (let s = 0; s < 5; s++) eng.step(1 / 60);
  const a = segAngleDeg(ch, 2);
  check('limit Angle: segment angle clamped to <=30deg (+2 tol)', a <= 32, 'angle=' + a.toFixed(2));
}

/* ---------- 6. Hinge limit keeps the direction in-plane ---------- */
{
  const { eng } = verticalEngine({ limitType: 'Hinge', maxAngle: 45, gravity: 0 });
  const ch = eng.chains[0];
  ch.pts[3].p.z = 0.1; ch.pts[3].pp.copy(ch.pts[3].p);
  for (let s = 0; s < 5; s++) eng.step(1 / 60);
  const dz = Math.abs(ch.pts[3].p.z - ch.pts[2].p.z);
  const len = segLen(ch, 2);
  check('limit Hinge: out-of-plane component removed', dz / len < 0.05, 'dz/len=' + (dz / len).toFixed(4));
}

/* ---------- 7. Polar limit clamps pitch and yaw separately ---------- */
{
  const { eng } = verticalEngine({ limitType: 'Polar', maxPitch: 20, maxYaw: 10, gravity: 0 });
  const ch = eng.chains[0];
  ch.pts[3].p.x = 0.15; ch.pts[3].p.z = 0.15; ch.pts[3].pp.copy(ch.pts[3].p);
  for (let s = 0; s < 5; s++) eng.step(1 / 60);
  const a = ch.pts[2].p, b = ch.pts[3].p;
  const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
  const l = Math.hypot(dx, dy, dz) || 1e-6;
  /* Frame identity: axis=(0,-1,0), X=(1,0,0), Y=(0,1,0). */
  const pitch = Math.abs(Math.atan2(dx / l, -dy / l)) * 180 / Math.PI;
  const yaw = Math.abs(Math.atan2(dz / l, -dy / l)) * 180 / Math.PI;
  check('limit Polar: pitch <=20 (+2 tol)', pitch <= 22, 'pitch=' + pitch.toFixed(2));
  check('limit Polar: yaw <=10 (+2 tol)', yaw <= 12, 'yaw=' + yaw.toFixed(2));
}

/* ---------- 8. Sphere collider pushes the point out ---------- */
{
  const { eng } = verticalEngine({ allowCollision: 'True', radius: 0.02, gravity: 0 });
  const ch = eng.chains[0];
  eng.applyPhysbonesProfile({ physbones: { colliders: [{ name: 'sph', shape: 'sphere', radius: 0.1, position: [0, 0.85, 0] }] } });
  ch.pts[2].p.set(0, 0.85, 0); ch.pts[2].pp.copy(ch.pts[2].p);
  for (let s = 0; s < 3; s++) eng.step(1 / 60);
  const d = Math.hypot(ch.pts[2].p.x, ch.pts[2].p.y - 0.85, ch.pts[2].p.z);
  check('collider sphere: point pushed outside radius+chain radius (-0.01 tol)', d >= 0.11, 'dist=' + d.toFixed(4));
}

/* ---------- 9. Capsule collider ---------- */
{
  const { eng } = verticalEngine({ allowCollision: 'True', radius: 0.02, gravity: 0 });
  const ch = eng.chains[0];
  eng.applyPhysbonesProfile({ physbones: { colliders: [{ name: 'cap', shape: 'capsule', radius: 0.05, height: 0.2, position: [0, 0.85, 0] }] } });
  ch.pts[2].p.set(0.02, 0.85, 0); ch.pts[2].pp.copy(ch.pts[2].p);
  for (let s = 0; s < 3; s++) eng.step(1 / 60);
  const d = Math.hypot(ch.pts[2].p.x, ch.pts[2].p.z);
  check('collider capsule: point pushed outside radius+chain radius (-0.01 tol)', d >= 0.06, 'radial=' + d.toFixed(4));
}

/* ---------- 10. Plane collider ---------- */
{
  const { eng } = verticalEngine({ allowCollision: 'True', radius: 0.02, gravity: 0 });
  const ch = eng.chains[0];
  eng.applyPhysbonesProfile({ physbones: { colliders: [{ name: 'pln', shape: 'plane', radius: 0.05, position: [0, 0.85, 0], normal: [0, 1, 0] }] } });
  ch.pts[2].p.set(0, 0.8, 0); ch.pts[2].pp.copy(ch.pts[2].p);
  for (let s = 0; s < 3; s++) eng.step(1 / 60);
  check('collider plane: point pushed above the plane', ch.pts[2].p.y >= 0.9, 'y=' + ch.pts[2].p.y.toFixed(4));
}

/* ---------- 11. Grab & pose ---------- */
{
  /* Reachable target (0.21 m from the root, chain total rest 0.30 m) with
   * stretch headroom, so the grabbed point can actually be held there. */
  const { eng } = verticalEngine({ grabMovement: 1, maxStretch: 2, maxSquish: 0.5, gravity: 0 });
  const ch = eng.chains[0];
  const grabbed = eng.grab(ch.id, [0.15, 0.85, 0], 1);
  check('grab: nearest point found', grabbed && grabbed.pointIndex >= 1, JSON.stringify(grabbed));
  eng.step(1 / 60);
  const gp = ch.pts[grabbed.pointIndex].p;
  const gd = Math.hypot(gp.x - 0.15, gp.y - 0.85, gp.z);
  check('grab movement 1: point snaps to grab target', gd < 0.02, 'dist=' + gd.toFixed(4));
  const st = eng.getPhysboneState(ch.id);
  check('grab: readout _IsGrabbed true', st.isGrabbed === true);
  eng.releaseGrab(ch.id);
  const tipY = ch.pts[3].p.y;
  eng.pose(ch.id);
  for (let s = 0; s < 30; s++) eng.step(1 / 60);
  check('pose: chain holds position (tip moves <5mm in 30 steps)', Math.abs(ch.pts[3].p.y - tipY) < 0.005,
    'dy=' + Math.abs(ch.pts[3].p.y - tipY).toFixed(4));
  const st2 = eng.getPhysboneState(ch.id);
  check('pose: readout _IsPosed true', st2.isPosed === true);
  eng.releasePose(ch.id);
}

/* ---------- 12. Gravity falloff: less sag at rest ---------- */
{
  function horizontal(falloff) {
    const root = makeRoot();
    addChain(root, ['DEF-breast.L', 'DEF-breast.L.001', 'DEF-breast.L.002'],
      [[0, 1, 0], [0.1, 0, 0], [0.1, 0, 0]]);
    const eng = Engine.create(THREE, root, { stiffness: 60, damping: 1.4, gravity: 1 });
    eng.applyPhysbonesProfile({ physbones: { chains: [{ rootTransform: 'DEF-breast.L', gravity: 1, gravityFalloff: falloff }] } });
    return eng;
  }
  const engA = horizontal(0), engB = horizontal(1);
  const tipA0 = engA.chains[0].pts[3].p.y, tipB0 = engB.chains[0].pts[3].p.y;
  for (let s = 0; s < 30; s++) { engA.step(1 / 60); engB.step(1 / 60); }
  const dropA = tipA0 - engA.chains[0].pts[3].p.y;
  const dropB = tipB0 - engB.chains[0].pts[3].p.y;
  check('gravityFalloff: falloff 1 sags less than falloff 0 at rest', dropB < dropA * 0.6,
    'drop0=' + dropA.toFixed(4) + ' drop1=' + dropB.toFixed(4));
}

/* ---------- 13. Immobile: root motion damped ---------- */
{
  function immobileEngine(immobile) {
    const root = makeRoot();
    const bones = addChain(root, ['DEF-breast.L', 'DEF-breast.L.001', 'DEF-breast.L.002'],
      [[0, 1, 0], [0, -0.1, 0], [0, -0.1, 0]]);
    const eng = Engine.create(THREE, root, { stiffness: 60, damping: 1.4, gravity: 0 });
    eng.applyPhysbonesProfile({ physbones: { chains: [{ rootTransform: 'DEF-breast.L', immobile, gravity: 0 }] } });
    return { root, bones, eng };
  }
  const A = immobileEngine(0), B = immobileEngine(1);
  const xA0 = A.eng.chains[0].pts[1].p.x, xB0 = B.eng.chains[0].pts[1].p.x;
  for (let s = 0; s < 40; s++) {
    const dx = 0.005;
    A.bones[0].position.x += dx; B.bones[0].position.x += dx;
    A.root.updateWorldMatrix(); B.root.updateWorldMatrix();
    A.eng.step(1 / 60); B.eng.step(1 / 60);
  }
  const moveA = Math.abs(A.eng.chains[0].pts[1].p.x - xA0);
  const moveB = Math.abs(B.eng.chains[0].pts[1].p.x - xB0);
  check('immobile 0: child follows the root', moveA > 0.06, 'move=' + moveA.toFixed(4));
  check('immobile 1: child barely moves', moveB < 0.01, 'move=' + moveB.toFixed(4));
}

/* ---------- 14. normalizePhysbones clamps ---------- */
{
  const n = Engine.normalizePhysbones({ pull: 5, maxStretch: 0.5, maxSquish: 2, limitType: 'Bogus', maxAngle: 999 });
  check('normalize: pull clamped to 1', n.pull === 1, 'pull=' + n.pull);
  check('normalize: maxStretch floored at 1', n.maxStretch === 1);
  check('normalize: maxSquish clamped to 1', n.maxSquish === 1);
  check('normalize: bad limitType falls back to None', n.limitType === 'None');
  check('normalize: maxAngle clamped to 180', n.maxAngle === 180);
}

/* ---------- 15. applyPhysbonesProfile matches by rootTransform ---------- */
{
  const { eng } = verticalEngine(null);
  const ch = eng.chains[0];
  eng.applyPhysbonesProfile({
    physbones: {
      defaults: { pull: 0.3 },
      chains: [{ rootTransform: 'DEF-breast.L', pull: 0.9, limitType: 'Angle', maxAngle: 45, parameter: 'Breast' }]
    }
  });
  check('profile: chain matched by rootTransform', ch.pb && ch.pb.pull === 0.9 && ch.pb.limitType === 'Angle' && ch.pb.maxAngle === 45);
  check('profile: parameter prefix kept', ch.pb.parameter === 'Breast');
  const st = eng.getPhysboneState(ch.id);
  check('profile: state exposes parameter prefix', st.parameter === 'Breast');
}

console.log(fails === 0 ? 'ALL PASS' : fails + ' FAILURES');
writeFileSync(join(__dirname, 'jiggle-engine.physbones.test.results.json'),
  JSON.stringify({ date: new Date().toISOString(), engine: 'lab/core/jiggle-engine.js', checks: results, failures: fails }, null, 1) + '\n');
process.exit(fails ? 1 : 0);
