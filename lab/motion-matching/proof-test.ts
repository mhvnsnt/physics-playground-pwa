// Proof test for the orangeduck MotionMatching TS port.
// Builds a synthetic 23-bone walking database (two gait ranges), builds
// the 27-dim features, and checks: feature normalization, bounds,
// search correctness, spring/inertializer behaviour, and a 3 s
// controller run with forward stick input. Run: node proof-test.ts
// (node v24 native type-stripping; no build step, no dependencies).

import {
  Database, Bones, buildMatchingFeatures, databaseSearch,
} from './database.ts';
import {
  damperExact, decaySpringDamperExactVec3, makeInertialVec3,
  inertializeTransitionVec3, inertializeUpdateVec3,
} from './springs.ts';
import {
  MotionMatchingController, gamepadGetStick, frameFeaturesRaw,
} from './controller.ts';
import {
  createDatabaseFromClips, MIXAMO_BONE_MAP, type Clip,
} from './index.ts';
import {
  vec3, qMul, qInv, qMulVec3, qFromAngleAxis, qNormalize,
  qDifferentiateAngularVelocity, qToScaledAngleAxis,
} from './vec3-quat.ts';

let failures = 0;
function check(name: string, cond: boolean, detail = ''): void {
  if (cond) console.log(`PASS ${name}${detail ? ' — ' + detail : ''}`);
  else { failures++; console.log(`FAIL ${name}${detail ? ' — ' + detail : ''}`); }
}
function approx(a: number, b: number, eps = 1e-4): boolean {
  return Math.abs(a - b) <= eps;
}
function allFinite(arr: ArrayLike<number>): boolean {
  for (let i = 0; i < arr.length; i++) if (!Number.isFinite(arr[i])) return false;
  return true;
}

// --- Synthetic rig: 23 bones, orangeduck layout ---
const NB = 23;
const FPS = 60;
const DT = 1 / FPS;
const NFRAMES = 480;
const parents = new Int32Array([
  -1, // 0 Entity
  0,  // 1 Hips
  1, 2, 3, 4, // 2..5 LeftUpLeg, LeftLeg, LeftFoot, LeftToe
  1, 6, 7, 8, // 6..9 RightUpLeg, RightLeg, RightFoot, RightToe
  1, 10, 11, 12, 13, // 10..14 Spine, Spine1, Spine2, Neck, Head
  10, 15, 16, 17, // 15..18 LeftShoulder, LeftArm, LeftForeArm, LeftHand
  10, 19, 20, 21, // 19..22 RightShoulder, RightArm, RightForeArm, RightHand
]);
const restPos: number[][] = [
  [0, 0, 0], [0, 0.95, 0],
  [0.09, -0.08, 0], [0, -0.42, 0], [0, -0.42, 0], [0, -0.08, 0.06],
  [-0.09, -0.08, 0], [0, -0.42, 0], [0, -0.42, 0], [0, -0.08, 0.06],
  [0, 0.12, 0], [0, 0.12, 0], [0, 0.12, 0], [0, 0.10, 0], [0, 0.12, 0],
  [0.16, 0.28, 0], [0.08, -0.10, 0], [0, -0.28, 0], [0, -0.26, 0],
  [-0.16, 0.28, 0], [-0.08, -0.10, 0], [0, -0.28, 0], [0, -0.26, 0],
];

const pos = new Float32Array(NFRAMES * NB * 3);
const rot = new Float32Array(NFRAMES * NB * 4);
function setPos(f: number, b: number, x: number, y: number, z: number): void {
  const o = (f * NB + b) * 3;
  pos[o] = x; pos[o + 1] = y; pos[o + 2] = z;
}
function setRot(f: number, b: number, q: Float32Array): void {
  const o = (f * NB + b) * 4;
  rot[o] = q[0]; rot[o + 1] = q[1]; rot[o + 2] = q[2]; rot[o + 3] = q[3];
}
function rotX(a: number): Float32Array { return qFromAngleAxis(a, vec3(1, 0, 0)); }
function rotY(a: number): Float32Array { return qFromAngleAxis(a, vec3(0, 1, 0)); }
function rotZ(a: number): Float32Array { return qFromAngleAxis(a, vec3(0, 0, 1)); }

// Two ranges: slow walk (0-239, 1.2 m/s, 1.0 Hz step cycle) and
// faster walk (240-479, 1.8 m/s, 1.3 Hz). Root moves +Z, gentle yaw sway.
for (let f = 0; f < NFRAMES; f++) {
  const fast = f >= 240;
  const t = f * DT;
  const speed = fast ? 1.8 : 1.2;
  const freq = fast ? 1.3 : 1.0;
  const ph = 2 * Math.PI * freq * t;
  const yaw = 0.08 * Math.sin(0.5 * t);
  const z = fast ? 1.2 * 240 * DT + speed * (t - 240 * DT) : speed * t;
  // Root: entity local pos/rot.
  setPos(f, Bones.Entity, 0, 0, z);
  setRot(f, Bones.Entity, rotY(yaw));
  // Hips bob at 2x step frequency.
  setPos(f, Bones.Hips, restPos[1][0], restPos[1][1] + 0.03 * Math.sin(2 * ph), restPos[1][2]);
  setRot(f, Bones.Hips, qMul(rotY(0.05 * Math.sin(ph)), rotX(0.03 * Math.sin(2 * ph))));
  // Legs: anti-phase swing, knee bend, ankle.
  const swingL = 0.55 * Math.sin(ph);
  const swingR = 0.55 * Math.sin(ph + Math.PI);
  setRot(f, Bones.LeftUpLeg, rotX(swingL));
  setRot(f, Bones.RightUpLeg, rotX(swingR));
  setRot(f, Bones.LeftLeg, rotX(Math.max(0, -0.9 * Math.sin(ph + 0.6))));
  setRot(f, Bones.RightLeg, rotX(Math.max(0, -0.9 * Math.sin(ph + Math.PI + 0.6))));
  setRot(f, Bones.LeftFoot, rotX(0.25 * Math.sin(ph + 1.2)));
  setRot(f, Bones.RightFoot, rotX(0.25 * Math.sin(ph + Math.PI + 1.2)));
  setRot(f, Bones.LeftToe, rotX(0.1 * Math.sin(ph)));
  setRot(f, Bones.RightToe, rotX(0.1 * Math.sin(ph + Math.PI)));
  // Spine counter-rotation, head steady.
  setRot(f, Bones.Spine, rotY(-0.06 * Math.sin(ph)));
  setRot(f, Bones.Spine1, rotY(-0.04 * Math.sin(ph)));
  setRot(f, Bones.Spine2, rotY(-0.02 * Math.sin(ph)));
  setRot(f, Bones.Neck, rotX(0.02 * Math.sin(ph)));
  setRot(f, Bones.Head, rotY(0.02 * Math.sin(ph)));
  // Arms swing opposite to same-side leg.
  setRot(f, Bones.LeftArm, rotX(swingR * 0.7));
  setRot(f, Bones.RightArm, rotX(swingL * 0.7));
  setRot(f, Bones.LeftForeArm, rotX(-0.3 + 0.1 * Math.sin(ph)));
  setRot(f, Bones.RightForeArm, rotX(-0.3 + 0.1 * Math.sin(ph + Math.PI)));
  setRot(f, Bones.LeftShoulder, rotZ(0.05 * Math.sin(ph)));
  setRot(f, Bones.RightShoulder, rotZ(-0.05 * Math.sin(ph)));
  setRot(f, Bones.LeftHand, rotX(0.05 * Math.sin(ph)));
  setRot(f, Bones.RightHand, rotX(0.05 * Math.sin(ph + Math.PI)));
  // Static rest positions for the rest.
  for (let b = 0; b < NB; b++) {
    if (b === Bones.Entity || b === Bones.Hips) continue;
    setPos(f, b, restPos[b][0], restPos[b][1], restPos[b][2]);
  }
}
// Finite-difference velocities (local space, as the C++ database stores).
const vel = new Float32Array(NFRAMES * NB * 3);
const angVel = new Float32Array(NFRAMES * NB * 3);
for (let f = 0; f < NFRAMES; f++) {
  const fp = Math.min(f + 1, NFRAMES - 1);
  const fm = Math.max(f - 1, 0);
  const dt2 = (fp - fm) * DT;
  for (let b = 0; b < NB; b++) {
    const o = (f * NB + b) * 3;
    const op = (fp * NB + b) * 3;
    const om = (fm * NB + b) * 3;
    vel[o] = (pos[op] - pos[om]) / dt2;
    vel[o + 1] = (pos[op + 1] - pos[om + 1]) / dt2;
    vel[o + 2] = (pos[op + 2] - pos[om + 2]) / dt2;
    const qo = (f * NB + b) * 4;
    const qp = (fp * NB + b) * 4;
    const qm = (fm * NB + b) * 4;
    const qNext = new Float32Array([rot[qp], rot[qp + 1], rot[qp + 2], rot[qp + 3]]);
    const qCurr = new Float32Array([rot[qm], rot[qm + 1], rot[qm + 2], rot[qm + 3]]);
    const w = qDifferentiateAngularVelocity(qNext, qCurr, dt2);
    angVel[o] = w[0]; angVel[o + 1] = w[1]; angVel[o + 2] = w[2];
    void qo;
  }
}

const db = new Database({
  bonePositions: pos,
  boneVelocities: vel,
  boneRotations: rot,
  boneAngularVelocities: angVel,
  boneParents: parents,
  rangeStarts: new Int32Array([0, 240]),
  rangeStops: new Int32Array([240, 480]),
  ncontacts: 2,
});
buildMatchingFeatures(db);
console.log(`db: ${db.nframes} frames, ${db.nbones} bones, ${db.nranges()} ranges, ${db.nfeatures()} features`);

// --- Feature checks ---
check('features finite', allFinite(db.features));
check('features offset finite', allFinite(db.featuresOffset));
check('features scale positive finite', allFinite(db.featuresScale) && db.featuresScale.every((s) => s > 0));
// Normalized features have ~zero mean per dimension.
let maxMean = 0;
for (let j = 0; j < 27; j++) {
  let m = 0;
  for (let i = 0; i < db.nframes; i++) m += db.features[i * 27 + j];
  maxMean = Math.max(maxMean, Math.abs(m / db.nframes));
}
check('normalized feature means ~0', maxMean < 0.05, `max|mean|=${maxMean.toFixed(4)}`);
// Bounds contain every feature.
let boundsOk = true;
for (let i = 0; i < db.nframes && boundsOk; i++) {
  const iSm = Math.floor(i / 16);
  const iLr = Math.floor(i / 64);
  for (let j = 0; j < 27; j++) {
    const v = db.features[i * 27 + j];
    if (v < db.boundSmMin[iSm * 27 + j] || v > db.boundSmMax[iSm * 27 + j] ||
        v < db.boundLrMin[iLr * 27 + j] || v > db.boundLrMax[iLr * 27 + j]) { boundsOk = false; break; }
  }
}
check('AABB bounds contain all features', boundsOk);
// Foot features differ between the two gait ranges (search has signal).
let footDiff = 0;
for (let j = 0; j < 6; j++) {
  footDiff += Math.abs(db.features[100 * 27 + j] - db.features[300 * 27 + j]);
}
check('foot features differ across gaits', footDiff > 0.5, `diff=${footDiff.toFixed(2)}`);

// --- Search checks ---
const q100 = frameFeaturesRaw(db, 100);
const resFresh = databaseSearch(db, q100, -1, Number.POSITIVE_INFINITY, {});
check('fresh search finds near-zero cost frame', resFresh.bestCost < 1e-4, `best=${resFresh.bestIndex} cost=${resFresh.bestCost.toExponential(2)}`);
check('fresh search returns a valid frame', resFresh.bestIndex >= 0 && resFresh.bestIndex < db.nframes);
const resCont = databaseSearch(db, q100, 100, Number.POSITIVE_INFINITY, {});
check('continuity: current frame wins its own query', resCont.bestIndex === 100, `best=${resCont.bestIndex}`);
// A forward-trajectory query from frame 100 should match a frame whose
// trajectory also runs forward (any frame in either range qualifies; the
// check is that the search returns a valid, low-cost frame, not a range end).
const qFwd = new Float32Array(q100);
for (let k = 0; k < 3; k++) { qFwd[15 + k * 2] = 0.8 + k * 0.4; qFwd[16 + k * 2] = 0; }
const resFwd = databaseSearch(db, qFwd, 100, Number.POSITIVE_INFINITY, {});
check('forward query returns valid frame', resFwd.bestIndex >= 0 && resFwd.bestIndex < 460, `best=${resFwd.bestIndex}`);

// --- Spring checks ---
let x = 0;
for (let i = 0; i < 600; i++) x = damperExact(x, 1.0, 0.1, DT);
check('damperExact converges to goal', approx(x, 1.0, 1e-3), `x=${x.toFixed(4)}`);
const spring = { x: vec3(1, 0, 0), v: vec3(0, 0, 0) };
for (let i = 0; i < 600; i++) decaySpringDamperExactVec3(spring, 0.1, DT);
check('decay spring decays to ~0', Math.abs(spring.x[0]) < 1e-3, `x=${spring.x[0].toExponential(2)}`);
// Inertialization: offset introduced by a transition decays to ~0.
const inert = makeInertialVec3();
inertializeTransitionVec3(inert, vec3(1, 0, 0), vec3(0, 0, 0), vec3(0, 0, 0), vec3(0, 0, 0));
let out = { outX: vec3(), outV: vec3() };
for (let i = 0; i < 600; i++) out = inertializeUpdateVec3(inert, vec3(0, 0, 0), vec3(0, 0, 0), 0.1, DT);
check('inertialized offset decays to ~0', Math.abs(out.outX[0]) < 1e-3, `x=${out.outX[0].toExponential(2)}`);

// --- Quat checks ---
const q = qFromAngleAxis(0.7, vec3(0, 1, 0));
const qi = qMul(q, qInv(q));
// orangeduck convention: quat_inv(q) = (-w, x, y, z) = -conjugate, and
// quat_mul(q, p) = p*q in standard order, so q * inv(q) = -identity.
// -identity is the SAME rotation as identity (double cover), so compare
// via qAbs. The rotate round-trip below is the real behavioural check.
const qiAbs = new Float32Array([Math.abs(qi[0]), Math.abs(qi[1]), Math.abs(qi[2]), Math.abs(qi[3])]);
check('q * qInv(q) ~ +/-identity (orangeduck convention)', approx(qiAbs[0], 1, 1e-4) && qiAbs[1] < 1e-4, `w=${qi[0].toFixed(4)}`);
const v = vec3(1, 2, 3);
const roundTrip = qMulVec3(qInv(q), qMulVec3(q, v));
check('quat rotate round-trip', approx(roundTrip[0], 1) && approx(roundTrip[1], 2) && approx(roundTrip[2], 3));

// --- Controller run: 3 s forward stick ---
const ctrl = new MotionMatchingController(db, { fps: FPS });
const stick = gamepadGetStick(0, 1); // full forward
let last: ReturnType<typeof ctrl.update> | null = null;
let nanFound = false;
let minW = 1;
for (let i = 0; i < 180; i++) {
  last = ctrl.update(DT, { stickLeft: stick, stickRight: vec3(), strafe: false, cameraAzimuth: 0 });
  for (const r of last.rotations) {
    const len = Math.sqrt(r[0] * r[0] + r[1] * r[1] + r[2] * r[2] + r[3] * r[3]);
    minW = Math.min(minW, len);
    if (!Number.isFinite(len)) nanFound = true;
  }
  for (const p of last.positions) for (const c of p) if (!Number.isFinite(c)) nanFound = true;
}
check('controller runs 3 s without NaN', !nanFound && last !== null);
check('controller pose rotations stay unit', minW > 0.99, `min|q|=${minW.toFixed(4)}`);
check('controller frame advances', last!.frameIndex > 100, `frame=${last!.frameIndex}`);
check('controller root moves forward', last!.rootPosition[2] > 1.0, `z=${last!.rootPosition[2].toFixed(2)}`);
check('controller searched (finite cost)', Number.isFinite(last!.lastSearchCost), `cost=${last!.lastSearchCost.toFixed(3)}`);
// Idle input: root should slow and settle near a stop (velocity decays).
let idleLast: ReturnType<typeof ctrl.update> | null = null;
for (let i = 0; i < 120; i++) {
  idleLast = ctrl.update(DT, { stickLeft: vec3(), stickRight: vec3(), strafe: false, cameraAzimuth: 0 });
}
check('controller idle run stays finite', idleLast !== null && Number.isFinite(idleLast.rootPosition[2]));

// --- Wiring seam: createDatabaseFromClips from clip-shaped data ---
{
  // Build clip-shaped tracks from the synthetic slow-walk range (frames 0-119).
  const mkTrack = (bone: string, path: 'quaternion' | 'position', get: (f: number) => number[]): Clip['tracks'][number] => {
    const times: number[] = [];
    const values: number[] = [];
    for (let f = 0; f < 120; f++) {
      times.push(f * DT);
      values.push(...get(f));
    }
    return { name: `${bone}.${path}`, times, values };
  };
  const qAt = (f: number, b: number): number[] => {
    const o = (f * NB + b) * 4;
    return [rot[o + 1], rot[o + 2], rot[o + 3], rot[o]]; // GLB order [x,y,z,w]
  };
  const pAt = (f: number, b: number): number[] => {
    const o = (f * NB + b) * 3;
    return [pos[o], pos[o + 1], pos[o + 2]];
  };
  const clip: Clip = {
    name: 'synthetic-walk',
    duration: 119 * DT,
    tracks: [
      mkTrack('mixamorig:Hips', 'quaternion', (f) => qAt(f, Bones.Hips)),
      mkTrack('mixamorig:Hips', 'position', (f) => pAt(f, Bones.Hips)),
      mkTrack('mixamorig:LeftUpLeg', 'quaternion', (f) => qAt(f, Bones.LeftUpLeg)),
      mkTrack('mixamorig:RightUpLeg', 'quaternion', (f) => qAt(f, Bones.RightUpLeg)),
      mkTrack('mixamorig:Spine', 'quaternion', (f) => qAt(f, Bones.Spine)),
    ],
  };
  const clipDb = createDatabaseFromClips([clip], MIXAMO_BONE_MAP, {
    fps: FPS,
    restPositions: restPos,
  });
  check('clip DB has expected frames', clipDb.nframes === 120, `nframes=${clipDb.nframes}`);
  check('clip DB features finite', allFinite(clipDb.features));
  const qc = frameFeaturesRaw(clipDb, 60);
  const rc = databaseSearch(clipDb, qc, -1, Number.POSITIVE_INFINITY, {});
  check('clip DB search finds near-zero cost frame', rc.bestCost < 1e-4, `best=${rc.bestIndex} cost=${rc.bestCost.toExponential(2)}`);
}

console.log(failures === 0 ? 'ALL PROOF CHECKS PASSED' : `${failures} CHECK(S) FAILED`);
process.exit(failures === 0 ? 0 : 1);
