// tissue.js — port of the Physics repo jiggle standard onto Adri's rig.
//
// SOURCE OF TRUTH (ported line-for-line, not re-invented):
//   mhvnsnt/Physics-sandbox-playground- @ PR #12 (merged):
//     src/physics/jiggle/JiggleAreas.ts    — deriveParams + GLUTE_STUDY_BAND
//     src/physics/jiggle/JiggleProfiles.ts — STAR_PROFILE + AREA_COUPLINGS
//     src/physics/jiggle/JiggleBoneSystem.ts — verlet spring-bone step
//     src/physics/jiggle/JiggleConstraints.ts — XPBD pair + clampAngle
// The parameter derivation, the spring step (verlet + drag, stiffness pull
// 1-exp(-k*h), gravity*gravityPower, rigid bone-length link, angular
// amplitude clamp, 0.6 rad angular limit, phase-lag rest-history ring) and
// the pair cohesion are the repo's own formulation. THREE.Vector3 math is
// replaced by this folder's math3.js array vectors; semantics unchanged.
//
// RIG APPLICATION: Adri has NO glute bones. Her cheek surface is carried by
// DEF-spine (measured share 0.327) and the DEF-thigh chain (0.673). Two
// spring channels run per side against a virtual cheek tip anchored to the
// pelvis (rest local = the measured cheek weight-centroid):
//   channel G — glute params (STAR), drives the spine-carried share;
//   channel T — thigh params with AREA_COUPLINGS lag (0.040 s) applied to
//               its drive, drives the thigh-carried share.
// Bone offsets are composed so the cheek SURFACE offset equals
// wS*offG + wT*offT per side (see pose2.js). Verified by tissue.test.js
// against the physics repo's own roll-drive criteria.
'use strict';

// ---------------- JiggleAreas.ts port ----------------
const CURVE = {
  STIFFNESS_FAT_SOFTENING: 0.55,
  STIFFNESS_MUSCLE_GAIN: 0.9,
  DAMPING_FAT_REDUCTION: 0.3,
  DAMPING_MUSCLE_GAIN: 0.6,
  AMPLITUDE_FAT_GAIN: 1.5,
  AMPLITUDE_MUSCLE_CUT: 0.45,
  GRAVITY_FAT_GAIN: 0.45,
  GRAVITY_MUSCLE_GAIN: 0.15,
  MASS_REFERENCE_FRACTION: 0.6,
  MASS_FAT_GAIN: 0.8,
  MASS_MUSCLE_GAIN: 0.5,
};
const GLUTE_STUDY_BAND = {
  fatMin: 0.85, stiffness: [1.3, 1.8], damping: [0.30, 0.38],
  dampingFloor: 0.28, amplitudeMin: 0.11, gravity: [1.3, 1.5],
};
const JIGGLE_AREAS = {
  hips:      { baseStiffness: 3.0, baseDamping: 0.45, baseAmplitude: 0.04,  baseGravity: 0.8, baseMassKg: 2.8 },
  glutes:    { baseStiffness: 2.6, baseDamping: 0.40, baseAmplitude: 0.05,  baseGravity: 1.0, baseMassKg: 3.0,
               amplitudeFloors: [[0.85, 0.11], [0.60, 0.095]], dampingFloor: GLUTE_STUDY_BAND.dampingFloor },
  thighs:    { baseStiffness: 3.2, baseDamping: 0.50, baseAmplitude: 0.035, baseGravity: 0.9, baseMassKg: 5.5 },
  pectorals: { baseStiffness: 3.4, baseDamping: 0.55, baseAmplitude: 0.03,  baseGravity: 0.9, baseMassKg: 1.2 },
  mammary:   { baseStiffness: 2.2, baseDamping: 0.35, baseAmplitude: 0.06,  baseGravity: 1.0, baseMassKg: 0.7 },
  belly:     { baseStiffness: 2.0, baseDamping: 0.35, baseAmplitude: 0.05,  baseGravity: 1.0, baseMassKg: 2.0 },
  upperArms: { baseStiffness: 3.6, baseDamping: 0.60, baseAmplitude: 0.025, baseGravity: 0.8, baseMassKg: 1.1 },
  calves:    { baseStiffness: 4.0, baseDamping: 0.65, baseAmplitude: 0.02,  baseGravity: 0.7, baseMassKg: 1.5 },
};
const clamp01 = v => Math.min(1, Math.max(0, v));
function deriveParams(def, mass, intensity = 1) {
  const fat = clamp01(mass.fat), muscle = clamp01(mass.muscle);
  const stiffness = def.baseStiffness
    * (1 - CURVE.STIFFNESS_FAT_SOFTENING * fat)
    * (1 + CURVE.STIFFNESS_MUSCLE_GAIN * muscle);
  let damping = def.baseDamping
    * (1 - CURVE.DAMPING_FAT_REDUCTION * fat)
    * (1 + CURVE.DAMPING_MUSCLE_GAIN * muscle);
  if (def.dampingFloor !== undefined) damping = Math.max(damping, def.dampingFloor);
  let amplitude = def.baseAmplitude
    * (1 + CURVE.AMPLITUDE_FAT_GAIN * fat)
    * (1 - CURVE.AMPLITUDE_MUSCLE_CUT * muscle)
    * intensity;
  if (def.amplitudeFloors) {
    for (const [fatAtLeast, floor] of def.amplitudeFloors) {
      if (fat >= fatAtLeast) { amplitude = Math.max(amplitude, floor); break; }
    }
  }
  const gravity = def.baseGravity
    * (1 + CURVE.GRAVITY_FAT_GAIN * fat + CURVE.GRAVITY_MUSCLE_GAIN * muscle);
  const massKg = def.baseMassKg
    * (CURVE.MASS_REFERENCE_FRACTION + CURVE.MASS_FAT_GAIN * fat + CURVE.MASS_MUSCLE_GAIN * muscle);
  const frequencyHz = Math.sqrt(Math.max(0.01, stiffness) / massKg) / (2 * Math.PI);
  return { stiffness, damping, amplitude, gravity, mass: massKg, frequencyHz, phaseLagSec: 0 };
}

// ---------------- JiggleProfiles.ts port ----------------
const area = (fat, muscle) => ({ fat, muscle });
const STAR_PROFILE = {
  characterId: 'star', intensity: 1.25,
  areas: {
    hips: area(0.85, 0.30), glutes: area(0.95, 0.35), thighs: area(0.85, 0.50),
    pectorals: area(0.20, 0.40), mammary: area(0.80, 0.10), belly: area(0.30, 0.40),
    upperArms: area(0.40, 0.50), calves: area(0.40, 0.60),
  },
};
const AREA_COUPLINGS = [
  { follower: 'thighs', leader: 'glutes', ratioMin: 0.60, ratioMax: 0.70, ratioTarget: 0.65, lagSec: 0.040 },
];
function resolveProfile(profile) {
  const out = {};
  for (const id of Object.keys(JIGGLE_AREAS)) {
    out[id] = deriveParams(JIGGLE_AREAS[id], profile.areas[id], profile.intensity);
  }
  for (const c of AREA_COUPLINGS) {
    const follower = out[c.follower];
    const leaderAmp = out[c.leader].amplitude;
    const ratio = follower.amplitude / leaderAmp;
    if (ratio < c.ratioMin || ratio > c.ratioMax) follower.amplitude = c.ratioTarget * leaderAmp;
    follower.phaseLagSec = c.lagSec;
  }
  return out;
}

// ---------------- JiggleConstraints.ts port ----------------
function clampAngle(tip, parentPos, restDir, boneLength, maxAngleRad, M) {
  const d = M.vsub(tip, parentPos);
  const len = M.vlen(d);
  if (len < 1e-9) return;
  const dn = M.vscale(d, 1 / len);
  const cosA = Math.min(1, Math.max(-1, M.vdot(dn, restDir)));
  const ang = Math.acos(cosA);
  if (ang > maxAngleRad) {
    const t = 1 - maxAngleRad / ang;
    const sinA = Math.sin(ang);
    if (sinA < 1e-9) return;
    const w0 = Math.sin((1 - t) * ang) / sinA, w1 = Math.sin(t * ang) / sinA;
    const nd = M.vnorm(M.vadd(M.vscale(dn, w0), M.vscale(restDir, w1)));
    tip[0] = parentPos[0] + nd[0] * boneLength;
    tip[1] = parentPos[1] + nd[1] * boneLength;
    tip[2] = parentPos[2] + nd[2] * boneLength;
  }
}
class DistanceConstraint {
  constructor(ia, ib, restDistance, stiffness = 0.5) {
    this.ia = ia; this.ib = ib; this.restDistance = restDistance;
    this.stiffness = Math.min(1, Math.max(0, stiffness));
  }
  solve(positions, M) {
    const pa = positions[this.ia], pb = positions[this.ib];
    if (!pa || !pb) return;
    const d = M.vsub(pb, pa);
    const dist = M.vlen(d);
    if (dist < 1e-9) return;
    const diff = (dist - this.restDistance) / dist;
    const k = 0.5 * this.stiffness;
    pa[0] += d[0] * diff * k; pa[1] += d[1] * diff * k; pa[2] += d[2] * diff * k;
    pb[0] -= d[0] * diff * k; pb[1] -= d[1] * diff * k; pb[2] -= d[2] * diff * k;
  }
}

// ---------------- JiggleBoneSystem.ts port (single-tip form) ----------------
const REST_HISTORY_LEN = 32;
const GRAV = [0, -9.81, 0];
class SpringTip {
  /** restLocal: tip position in parent-local space; params: resolved jiggle params. */
  constructor(restLocal, params, M) {
    this.M = M;
    this.restLocal = restLocal.slice();
    this.params = params;
    this.boneLength = Math.max(1e-4, M.vlen(restLocal));
    this.restDir = M.vlen(restLocal) > 1e-12 ? M.vnorm(restLocal) : [0, 0, -1];
    this.pos = null; this.prev = null; this.initialized = false;
    this.restHistory = Array.from({ length: REST_HISTORY_LEN }, () => [0, 0, 0]);
    this.restHistoryHead = 0; this.restHistoryCount = 0;
    this.maxAngleRad = 0.6;
  }
  /** parentPos: world pos of the parent (pelvis origin); restWorld: world rest
   *  tip position riding the current pelvis frame; parentRot: function mapping
   *  a parent-local direction to world (for the angular limit's rest dir). */
  step(h, parentPos, restWorld, restDirWorld) {
    const M = this.M, p = this.params;
    if (!this.initialized) {
      this.pos = restWorld.slice(); this.prev = restWorld.slice();
      for (const v of this.restHistory) { v[0] = restWorld[0]; v[1] = restWorld[1]; v[2] = restWorld[2]; }
      this.restHistoryHead = 0; this.restHistoryCount = 0; this.initialized = true;
    }
    let driveRest = restWorld;
    if (p.phaseLagSec > 0) {
      const hist = this.restHistory;
      hist[this.restHistoryHead] = restWorld.slice();
      this.restHistoryHead = (this.restHistoryHead + 1) % REST_HISTORY_LEN;
      this.restHistoryCount = Math.min(this.restHistoryCount + 1, REST_HISTORY_LEN);
      const delaySteps = Math.min(this.restHistoryCount - 1, Math.round(p.phaseLagSec / h));
      const idx = (this.restHistoryHead - 1 - delaySteps + REST_HISTORY_LEN) % REST_HISTORY_LEN;
      driveRest = hist[idx];
    }
    const drag = Math.min(0.99, Math.max(0, p.damping));
    const vx = (this.pos[0] - this.prev[0]) * (1 - drag);
    const vy = (this.pos[1] - this.prev[1]) * (1 - drag);
    const vz = (this.pos[2] - this.prev[2]) * (1 - drag);
    this.prev = this.pos.slice();
    const h2 = h * h;
    this.pos[0] += vx + GRAV[0] * p.gravity * h2;
    this.pos[1] += vy + GRAV[1] * p.gravity * h2;
    this.pos[2] += vz + GRAV[2] * p.gravity * h2;
    const t = 1 - Math.exp(-p.stiffness * h);
    this.pos = M.vlerp(this.pos, driveRest, Math.min(1, Math.max(0, t)));
    // rigid link
    let d = M.vsub(this.pos, parentPos);
    const dl = M.vlen(d);
    if (dl > 1e-9) this.pos = M.vadd(parentPos, M.vscale(d, this.boneLength / dl));
    else this.pos = restWorld.slice();
    // angular amplitude clamp (chord <= amplitude)
    d = M.vsub(this.pos, parentPos);
    const curLen = M.vlen(d);
    if (curLen > 1e-9) {
      const dir = M.vscale(d, 1 / curLen);
      const restDirW = M.vnorm(M.vsub(restWorld, parentPos));
      const cosAng = Math.min(1, Math.max(-1, M.vdot(dir, restDirW)));
      const ang = Math.acos(cosAng);
      const L = this.boneLength;
      const chord = 2 * L * Math.sin(ang / 2);
      if (chord > p.amplitude && ang > 1e-6) {
        const targetAng = 2 * Math.asin(Math.min(1, p.amplitude / (2 * L)));
        const tt = Math.min(1, Math.max(0, 1 - targetAng / ang));
        const sinAng = Math.sin(ang);
        const w0 = Math.sin((1 - tt) * ang) / sinAng, w1 = Math.sin(tt * ang) / sinAng;
        const nd = M.vnorm(M.vadd(M.vscale(dir, w0), M.vscale(restDirW, w1)));
        this.pos = M.vadd(parentPos, M.vscale(nd, L));
        const vn = M.vdot(nd, M.vsub(this.pos, this.prev));
        if (vn > 0) this.prev = M.vadd(this.prev, M.vscale(nd, vn * 0.5));
      }
    }
    clampAngle(this.pos, parentPos, restDirWorld, this.boneLength, this.maxAngleRad, M);
    if (!Number.isFinite(this.pos[0] + this.pos[1] + this.pos[2])) {
      this.pos = restWorld.slice(); this.prev = restWorld.slice();
    }
  }
}

/**
 * The cheek system: channels G (glutes) and T (thighs, lagged) x sides L/R,
 * XPBD cohesion inside each channel (stiffness 0.8, the tested value).
 * step(dt, drive) where drive = { parentPos, restL, restR, restDirWorldL,
 * restDirWorldR } — rest positions from the CURRENT pelvis frame.
 */
class CheekSystem {
  constructor(restLocalL, restLocalR, M) {
    this.M = M;
    const res = resolveProfile(STAR_PROFILE);
    this.paramsG = res.glutes; this.paramsT = res.thighs;
    this.tips = {
      GL: new SpringTip(restLocalL, res.glutes, M), GR: new SpringTip(restLocalR, res.glutes, M),
      TL: new SpringTip(restLocalL, res.thighs, M), TR: new SpringTip(restLocalR, res.thighs, M),
    };
    const restDist = M.vlen(M.vsub(restLocalL, restLocalR));
    this.cons = [new DistanceConstraint(0, 1, restDist, 0.8), new DistanceConstraint(2, 3, restDist, 0.8)];
    this.substeps = 2;
  }
  step(dt, drive) {
    const h = Math.min(dt, 1 / 20) / this.substeps;
    const T = this.tips;
    for (let s = 0; s < this.substeps; s++) {
      T.GL.step(h, drive.parentPos, drive.restL, drive.restDirWorldL);
      T.GR.step(h, drive.parentPos, drive.restR, drive.restDirWorldR);
      T.TL.step(h, drive.parentPos, drive.restL, drive.restDirWorldL);
      T.TR.step(h, drive.parentPos, drive.restR, drive.restDirWorldR);
      const positions = [T.GL.pos, T.GR.pos, T.TL.pos, T.TR.pos];
      for (let it = 0; it < 3; it++) for (const c of this.cons) c.solve(positions, this.M);
    }
  }
  /** offsets per channel/side: tip - current rest */
  offsets(drive) {
    const T = this.tips, M = this.M;
    return {
      GL: M.vsub(T.GL.pos, drive.restL), GR: M.vsub(T.GR.pos, drive.restR),
      TL: M.vsub(T.TL.pos, drive.restL), TR: M.vsub(T.TR.pos, drive.restR),
    };
  }
}

module.exports = { CURVE, GLUTE_STUDY_BAND, JIGGLE_AREAS, deriveParams, STAR_PROFILE, AREA_COUPLINGS, resolveProfile, SpringTip, CheekSystem, DistanceConstraint };
