// Motion Matching — database + feature extraction + search.
// Faithful TypeScript port of orangeduck/Motion-Matching database.h
// (MIT, Daniel Holden). Data lives in flat typed arrays; bone 0 is the
// Entity (simulation/root) bone, bone 1 is Hips — same layout as the C++.
// Feature vector is 27 floats, in this order:
//   LFoot pos (3) | RFoot pos (3) | LFoot vel (3) | RFoot vel (3) |
//   Hip vel (3) | trajectory pos 2D @ +20/+40/+60 frames (6) |
//   trajectory dir 2D @ +20/+40/+60 frames (6)
// Trajectory offsets are in FRAMES at the database frame rate (the C++
// database runs at 60 fps, so +20/+40/+60 = +0.33/+0.67/+1.0 s).

import {
  clampf, minf, maxf, squaref,
  type Vec3, type Quat,
  vec3, vAdd, vSub, vScale, vCross,
  qMul, qInv, qMulVec3, qInvMulVec3,
} from './vec3-quat.ts';

export const BOUND_SM_SIZE = 16;
export const BOUND_LR_SIZE = 64;
export const N_FEATURES = 27;

// Bone indices — orangeduck/Motion-Matching character.h enum Bones.
// Plain const object (not a TS enum) so node type-stripping can run it.
export const Bones = {
  Entity: 0,
  Hips: 1,
  LeftUpLeg: 2,
  LeftLeg: 3,
  LeftFoot: 4,
  LeftToe: 5,
  RightUpLeg: 6,
  RightLeg: 7,
  RightFoot: 8,
  RightToe: 9,
  Spine: 10,
  Spine1: 11,
  Spine2: 12,
  Neck: 13,
  Head: 14,
  LeftShoulder: 15,
  LeftArm: 16,
  LeftForeArm: 17,
  LeftHand: 18,
  RightShoulder: 19,
  RightArm: 20,
  RightForeArm: 21,
  RightHand: 22,
} as const;

export interface DatabaseInit {
  /** Local bone positions, frame-major: [frame][bone][xyz]. */
  bonePositions: Float32Array;
  /** Local bone velocities, same layout. */
  boneVelocities: Float32Array;
  /** Local bone rotations [w,x,y,z], frame-major: [frame][bone][wxyz]. */
  boneRotations: Float32Array;
  /** Local bone angular velocities, same layout as positions. */
  boneAngularVelocities: Float32Array;
  /** Parent index per bone (-1 = root). */
  boneParents: Int32Array;
  /** Range starts (inclusive) per clip. */
  rangeStarts: Int32Array;
  /** Range stops (exclusive) per clip. */
  rangeStops: Int32Array;
  /** Contact flags per frame per contact bone (0/1), may be empty. */
  contactStates?: Uint8Array;
  ncontacts?: number;
}

export class Database {
  bonePositions: Float32Array;
  boneVelocities: Float32Array;
  boneRotations: Float32Array;
  boneAngularVelocities: Float32Array;
  boneParents: Int32Array;
  rangeStarts: Int32Array;
  rangeStops: Int32Array;
  contactStates: Uint8Array;
  features: Float32Array = new Float32Array(0);
  featuresOffset: Float32Array = new Float32Array(0);
  featuresScale: Float32Array = new Float32Array(0);
  boundSmMin: Float32Array = new Float32Array(0);
  boundSmMax: Float32Array = new Float32Array(0);
  boundLrMin: Float32Array = new Float32Array(0);
  boundLrMax: Float32Array = new Float32Array(0);
  nframes: number;
  nbones: number;

  constructor(init: DatabaseInit) {
    this.bonePositions = init.bonePositions;
    this.boneVelocities = init.boneVelocities;
    this.boneRotations = init.boneRotations;
    this.boneAngularVelocities = init.boneAngularVelocities;
    this.boneParents = init.boneParents;
    this.rangeStarts = init.rangeStarts;
    this.rangeStops = init.rangeStops;
    this.nbones = init.boneParents.length;
    this.nframes = Math.floor(init.bonePositions.length / (this.nbones * 3));
    const nc = init.ncontacts ?? 0;
    this.contactStates = init.contactStates ?? new Uint8Array(this.nframes * nc);
  }

  nranges(): number { return this.rangeStarts.length; }
  nfeatures(): number { return N_FEATURES; }
  ncontacts(): number {
    return this.nframes ? Math.floor(this.contactStates.length / this.nframes) : 0;
  }

  posAt(frame: number, bone: number): Vec3 {
    const o = (frame * this.nbones + bone) * 3;
    return vec3(this.bonePositions[o], this.bonePositions[o + 1], this.bonePositions[o + 2]);
  }
  velAt(frame: number, bone: number): Vec3 {
    const o = (frame * this.nbones + bone) * 3;
    return vec3(this.boneVelocities[o], this.boneVelocities[o + 1], this.boneVelocities[o + 2]);
  }
  rotAt(frame: number, bone: number): Quat {
    const o = (frame * this.nbones + bone) * 4;
    return new Float32Array([this.boneRotations[o], this.boneRotations[o + 1], this.boneRotations[o + 2], this.boneRotations[o + 3]]);
  }
  angVelAt(frame: number, bone: number): Vec3 {
    const o = (frame * this.nbones + bone) * 3;
    return vec3(this.boneAngularVelocities[o], this.boneAngularVelocities[o + 1], this.boneAngularVelocities[o + 2]);
  }

  /** Clamp frame+offset to the last frame of the range containing frame. */
  trajectoryIndexClamp(frame: number, offset: number): number {
    for (let i = 0; i < this.nranges(); i++) {
      if (frame >= this.rangeStarts[i] && frame < this.rangeStops[i]) {
        return Math.min(Math.max(frame + offset, this.rangeStarts[i]), this.rangeStops[i] - 1);
      }
    }
    throw new Error(`frame ${frame} is in no range`);
  }
}

// --- Forward kinematics (database.h) ---

export function forwardKinematics(
  db: Database, frame: number, bone: number,
): { position: Vec3; rotation: Quat } {
  const parent = db.boneParents[bone];
  if (parent !== -1) {
    const p = forwardKinematics(db, frame, parent);
    return {
      position: vAdd(qMulVec3(p.rotation, db.posAt(frame, bone)), p.position),
      rotation: qMul(p.rotation, db.rotAt(frame, bone)),
    };
  }
  return { position: db.posAt(frame, bone), rotation: db.rotAt(frame, bone) };
}

export function forwardKinematicsVelocity(
  db: Database, frame: number, bone: number,
): { position: Vec3; velocity: Vec3; rotation: Quat; angularVelocity: Vec3 } {
  const parent = db.boneParents[bone];
  if (parent !== -1) {
    const p = forwardKinematicsVelocity(db, frame, parent);
    const localPos = qMulVec3(p.rotation, db.posAt(frame, bone));
    return {
      position: vAdd(localPos, p.position),
      velocity: vAdd(vAdd(p.velocity, qMulVec3(p.rotation, db.velAt(frame, bone))),
        vCross(p.angularVelocity, localPos)),
      rotation: qMul(p.rotation, db.rotAt(frame, bone)),
      angularVelocity: vAdd(qMulVec3(p.rotation, db.angVelAt(frame, bone)), p.angularVelocity),
    };
  }
  return {
    position: db.posAt(frame, bone),
    velocity: db.velAt(frame, bone),
    rotation: db.rotAt(frame, bone),
    angularVelocity: db.angVelAt(frame, bone),
  };
}

/** FK for every bone; assumes parents are sorted before children. */
export function forwardKinematicsFull(
  db: Database, frame: number,
): { positions: Vec3[]; rotations: Quat[] } {
  const positions: Vec3[] = new Array(db.nbones);
  const rotations: Quat[] = new Array(db.nbones);
  for (let i = 0; i < db.nbones; i++) {
    const parent = db.boneParents[i];
    if (parent === -1) {
      positions[i] = db.posAt(frame, i);
      rotations[i] = db.rotAt(frame, i);
    } else {
      positions[i] = vAdd(qMulVec3(rotations[parent], db.posAt(frame, i)), positions[parent]);
      rotations[i] = qMul(rotations[parent], db.rotAt(frame, i));
    }
  }
  return { positions, rotations };
}

// --- Feature extraction (database.h) ---

function normalizeFeature(
  db: Database, offset: number, size: number, weight = 1.0,
): void {
  const nf = db.nfeatures();
  for (let j = 0; j < size; j++) db.featuresOffset[offset + j] = 0;
  for (let i = 0; i < db.nframes; i++) {
    for (let j = 0; j < size; j++) {
      db.featuresOffset[offset + j] += db.features[i * nf + offset + j] / db.nframes;
    }
  }
  const vars = new Float32Array(size);
  for (let i = 0; i < db.nframes; i++) {
    for (let j = 0; j < size; j++) {
      const d = db.features[i * nf + offset + j] - db.featuresOffset[offset + j];
      vars[j] += (d * d) / db.nframes;
    }
  }
  let std = 0;
  for (let j = 0; j < size; j++) std += Math.sqrt(vars[j]) / size;
  if (!(std > 0)) throw new Error(`feature block @${offset} has zero std — bad database`);
  for (let j = 0; j < size; j++) db.featuresScale[offset + j] = std / weight;
  for (let i = 0; i < db.nframes; i++) {
    for (let j = 0; j < size; j++) {
      db.features[i * nf + offset + j] =
        (db.features[i * nf + offset + j] - db.featuresOffset[offset + j]) / db.featuresScale[offset + j];
    }
  }
}

function computeBonePositionFeature(db: Database, offset: number, bone: number, weight = 1.0): number {
  const nf = db.nfeatures();
  for (let i = 0; i < db.nframes; i++) {
    const fk = forwardKinematics(db, i, bone);
    const rootRot = db.rotAt(i, 0);
    const rootPos = db.posAt(i, 0);
    const rel = qMulVec3(qInv(rootRot), vSub(fk.position, rootPos));
    db.features[i * nf + offset] = rel[0];
    db.features[i * nf + offset + 1] = rel[1];
    db.features[i * nf + offset + 2] = rel[2];
  }
  normalizeFeature(db, offset, 3, weight);
  return offset + 3;
}

function computeBoneVelocityFeature(db: Database, offset: number, bone: number, weight = 1.0): number {
  const nf = db.nfeatures();
  for (let i = 0; i < db.nframes; i++) {
    const fk = forwardKinematicsVelocity(db, i, bone);
    const rootRot = db.rotAt(i, 0);
    const rel = qMulVec3(qInv(rootRot), fk.velocity);
    db.features[i * nf + offset] = rel[0];
    db.features[i * nf + offset + 1] = rel[1];
    db.features[i * nf + offset + 2] = rel[2];
  }
  normalizeFeature(db, offset, 3, weight);
  return offset + 3;
}

function computeTrajectoryPositionFeature(db: Database, offset: number, weight = 1.0): number {
  const nf = db.nfeatures();
  for (let i = 0; i < db.nframes; i++) {
    const t0 = db.trajectoryIndexClamp(i, 20);
    const t1 = db.trajectoryIndexClamp(i, 40);
    const t2 = db.trajectoryIndexClamp(i, 60);
    const invRoot = qInv(db.rotAt(i, 0));
    const rootPos = db.posAt(i, 0);
    const p0 = qMulVec3(invRoot, vSub(db.posAt(t0, 0), rootPos));
    const p1 = qMulVec3(invRoot, vSub(db.posAt(t1, 0), rootPos));
    const p2 = qMulVec3(invRoot, vSub(db.posAt(t2, 0), rootPos));
    db.features[i * nf + offset] = p0[0];
    db.features[i * nf + offset + 1] = p0[2];
    db.features[i * nf + offset + 2] = p1[0];
    db.features[i * nf + offset + 3] = p1[2];
    db.features[i * nf + offset + 4] = p2[0];
    db.features[i * nf + offset + 5] = p2[2];
  }
  normalizeFeature(db, offset, 6, weight);
  return offset + 6;
}

function computeTrajectoryDirectionFeature(db: Database, offset: number, weight = 1.0): number {
  const nf = db.nfeatures();
  for (let i = 0; i < db.nframes; i++) {
    const t0 = db.trajectoryIndexClamp(i, 20);
    const t1 = db.trajectoryIndexClamp(i, 40);
    const t2 = db.trajectoryIndexClamp(i, 60);
    const invRoot = qInv(db.rotAt(i, 0));
    const fwd = vec3(0, 0, 1);
    const d0 = qMulVec3(invRoot, qMulVec3(db.rotAt(t0, 0), fwd));
    const d1 = qMulVec3(invRoot, qMulVec3(db.rotAt(t1, 0), fwd));
    const d2 = qMulVec3(invRoot, qMulVec3(db.rotAt(t2, 0), fwd));
    db.features[i * nf + offset] = d0[0];
    db.features[i * nf + offset + 1] = d0[2];
    db.features[i * nf + offset + 2] = d1[0];
    db.features[i * nf + offset + 3] = d1[2];
    db.features[i * nf + offset + 4] = d2[0];
    db.features[i * nf + offset + 5] = d2[2];
  }
  normalizeFeature(db, offset, 6, weight);
  return offset + 6;
}

export interface FeatureWeights {
  footPosition?: number;
  footVelocity?: number;
  hipVelocity?: number;
  trajectoryPositions?: number;
  trajectoryDirections?: number;
}

export function buildBounds(db: Database): void {
  const nSm = Math.floor((db.nframes + BOUND_SM_SIZE - 1) / BOUND_SM_SIZE);
  const nLr = Math.floor((db.nframes + BOUND_LR_SIZE - 1) / BOUND_LR_SIZE);
  const nf = db.nfeatures();
  db.boundSmMin = new Float32Array(nSm * nf).fill(Number.POSITIVE_INFINITY);
  db.boundSmMax = new Float32Array(nSm * nf).fill(Number.NEGATIVE_INFINITY);
  db.boundLrMin = new Float32Array(nLr * nf).fill(Number.POSITIVE_INFINITY);
  db.boundLrMax = new Float32Array(nLr * nf).fill(Number.NEGATIVE_INFINITY);
  for (let i = 0; i < db.nframes; i++) {
    const iSm = Math.floor(i / BOUND_SM_SIZE);
    const iLr = Math.floor(i / BOUND_LR_SIZE);
    for (let j = 0; j < nf; j++) {
      const v = db.features[i * nf + j];
      db.boundSmMin[iSm * nf + j] = minf(db.boundSmMin[iSm * nf + j], v);
      db.boundSmMax[iSm * nf + j] = maxf(db.boundSmMax[iSm * nf + j], v);
      db.boundLrMin[iLr * nf + j] = minf(db.boundLrMin[iLr * nf + j], v);
      db.boundLrMax[iLr * nf + j] = maxf(db.boundLrMax[iLr * nf + j], v);
    }
  }
}

export function buildMatchingFeatures(db: Database, w: FeatureWeights = {}): void {
  const weights = {
    footPosition: w.footPosition ?? 1.0,
    footVelocity: w.footVelocity ?? 1.0,
    hipVelocity: w.hipVelocity ?? 1.0,
    trajectoryPositions: w.trajectoryPositions ?? 1.0,
    trajectoryDirections: w.trajectoryDirections ?? 1.0,
  };
  db.features = new Float32Array(db.nframes * N_FEATURES);
  db.featuresOffset = new Float32Array(N_FEATURES);
  db.featuresScale = new Float32Array(N_FEATURES);
  let offset = 0;
  offset = computeBonePositionFeature(db, offset, Bones.LeftFoot, weights.footPosition);
  offset = computeBonePositionFeature(db, offset, Bones.RightFoot, weights.footPosition);
  offset = computeBoneVelocityFeature(db, offset, Bones.LeftFoot, weights.footVelocity);
  offset = computeBoneVelocityFeature(db, offset, Bones.RightFoot, weights.footVelocity);
  offset = computeBoneVelocityFeature(db, offset, Bones.Hips, weights.hipVelocity);
  offset = computeTrajectoryPositionFeature(db, offset, weights.trajectoryPositions);
  offset = computeTrajectoryDirectionFeature(db, offset, weights.trajectoryDirections);
  if (offset !== N_FEATURES) throw new Error(`feature build ended at ${offset}, expected ${N_FEATURES}`);
  buildBounds(db);
}

// --- Search (database.h: motion_matching_search + database_search) ---

export interface SearchOptions {
  transitionCost?: number;
  ignoreRangeEnd?: number;
  ignoreSurrounding?: number;
}

/**
 * Search the database for the frame whose normalized features are closest
 * to the query. bestIndex/bestCost are in/out: pass the current frame to
 * keep it as a candidate (continuity), or -1 to search fresh.
 * Returns { bestIndex, bestCost }.
 */
export function motionMatchingSearch(
  db: Database,
  queryNormalized: Float32Array,
  bestIndex: number,
  bestCost: number,
  opts: SearchOptions = {},
): { bestIndex: number; bestCost: number } {
  const transitionCost = opts.transitionCost ?? 0.0;
  const ignoreRangeEnd = opts.ignoreRangeEnd ?? 20;
  const ignoreSurrounding = opts.ignoreSurrounding ?? 20;
  const nf = db.nfeatures();
  const currIndex = bestIndex;

  if (bestIndex !== -1) {
    bestCost = 0;
    for (let i = 0; i < nf; i++) {
      bestCost += squaref(queryNormalized[i] - db.features[bestIndex * nf + i]);
    }
  }

  for (let r = 0; r < db.nranges(); r++) {
    let i = db.rangeStarts[r];
    const rangeEnd = db.rangeStops[r] - ignoreRangeEnd;
    while (i < rangeEnd) {
      const iLr = Math.floor(i / BOUND_LR_SIZE);
      const iLrNext = (iLr + 1) * BOUND_LR_SIZE;
      let currCost = transitionCost;
      for (let j = 0; j < nf; j++) {
        currCost += squaref(queryNormalized[j] - clampf(queryNormalized[j],
          db.boundLrMin[iLr * nf + j], db.boundLrMax[iLr * nf + j]));
        if (currCost >= bestCost) break;
      }
      if (currCost >= bestCost) { i = iLrNext; continue; }

      while (i < iLrNext && i < rangeEnd) {
        const iSm = Math.floor(i / BOUND_SM_SIZE);
        const iSmNext = (iSm + 1) * BOUND_SM_SIZE;
        currCost = transitionCost;
        for (let j = 0; j < nf; j++) {
          currCost += squaref(queryNormalized[j] - clampf(queryNormalized[j],
            db.boundSmMin[iSm * nf + j], db.boundSmMax[iSm * nf + j]));
          if (currCost >= bestCost) break;
        }
        if (currCost >= bestCost) { i = iSmNext; continue; }

        while (i < iSmNext && i < rangeEnd) {
          if (currIndex !== -1 && Math.abs(i - currIndex) < ignoreSurrounding) { i++; continue; }
          currCost = transitionCost;
          for (let j = 0; j < nf; j++) {
            currCost += squaref(queryNormalized[j] - db.features[i * nf + j]);
            if (currCost >= bestCost) break;
          }
          if (currCost < bestCost) { bestIndex = i; bestCost = currCost; }
          i++;
        }
      }
    }
  }
  return { bestIndex, bestCost };
}

/** Normalize the raw query with the database offset/scale, then search. */
export function databaseSearch(
  db: Database,
  query: Float32Array,
  bestIndex: number,
  bestCost: number,
  opts: SearchOptions = {},
): { bestIndex: number; bestCost: number } {
  const nf = db.nfeatures();
  const queryNormalized = new Float32Array(nf);
  for (let i = 0; i < nf; i++) {
    queryNormalized[i] = (query[i] - db.featuresOffset[i]) / db.featuresScale[i];
  }
  return motionMatchingSearch(db, queryNormalized, bestIndex, bestCost, opts);
}

/** Denormalize a feature vector back to raw units (database.h). */
export function denormalizeFeatures(
  features: Float32Array, offset: Float32Array, scale: Float32Array,
): Float32Array {
  const out = new Float32Array(features.length);
  for (let i = 0; i < features.length; i++) out[i] = features[i] * scale[i] + offset[i];
  return out;
}
