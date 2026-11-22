// Motion Matching — PWA wiring seam.
// Builds an orangeduck Database from the PWA's own animation clips
// (THREE.AnimationClip shape, as loaded from GLB by the lab runtime) and
// exposes a controller that plugs into AnimStack's composed clips.
//
// Wiring (lab/):
//   1. Load the character GLB; take its AnimationClips (e.g. the CMU
//      143_01 run clip landed in content/animations/cmu/, plus the
//      LAFAN1 clips already in the repo).
//   2. createDatabaseFromClips(clips, boneMap, restPositions, fps)
//      — boneMap maps orangeduck bone indices (0..22) to the clip track
//      bone names (e.g. 'mixamorig:Hips'); restPositions are the bind
//      local offsets per bone.
//   3. new MotionMatchingController(db, { fps }) — feed it the PWA
//      joystick/camera input each frame; apply the returned pose with
//      applyPoseToSkeleton (local rotations via poseToLocalRotations)
//      or hand the world rotations to the Three.js rig.
//   4. The controller's search picks the database frame; AnimStack
//      stays the layering system underneath — motion matching selects
//      WHAT plays, AnimStack composes HOW layers blend over the base.
//
// This file has no three.js import: clips are consumed through the
// structural ClipTrack/Clip types below, so the module also runs in
// node for tests. The PWA passes its THREE clips straight in — they
// already match this shape (name / duration / tracks[].name|times|values).

import { Database, Bones, buildMatchingFeatures, type FeatureWeights } from './database.ts';
import { MotionMatchingController, type ControllerOptions, type ControllerInput, type ControllerPose, poseToLocalRotations } from './controller.ts';
import { qDifferentiateAngularVelocity, type Quat, type Vec3 } from './vec3-quat.ts';

export interface ClipTrack {
  /** e.g. 'mixamorig:Hips.quaternion' or 'mixamorig:Hips.position'. */
  name: string;
  times: ArrayLike<number>;
  values: ArrayLike<number>;
}
export interface Clip {
  name: string;
  duration: number;
  tracks: ClipTrack[];
}

export interface BoneMap {
  /** orangeduck bone index (0..22) -> track bone name (before the '.'). */
  [boneIndex: number]: string;
}

export interface DatabaseFromClipsOptions {
  /** Frames per second to sample the clips at (orangeduck: 60). */
  fps?: number;
  /** Feature weights (default 1.0 each). */
  weights?: FeatureWeights;
  /** Rest local position per bone [x,y,z] (bind pose offsets). */
  restPositions: number[][];
  /** Contact bones (default: both feet). */
  contactBones?: number[];
}

/** Split 'bone.path' into [bone, path]. */
export function splitTrackName(name: string): [string, string] {
  const i = name.lastIndexOf('.');
  return i > 0 ? [name.slice(0, i), name.slice(i + 1)] : [name, ''];
}

function sampleTrack(track: ClipTrack | undefined, t: number): number[] {
  if (!track) return [];
  const times = track.times;
  const size = track.name.endsWith('quaternion') ? 4 : 3;
  if (times.length === 0) return new Array(size).fill(0);
  if (t <= times[0]) return Array.from(track.values.slice(0, size));
  if (t >= times[times.length - 1]) {
    const o = (times.length - 1) * size;
    return Array.from(track.values.slice(o, o + size));
  }
  let lo = 0;
  let hi = times.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (times[mid] <= t) lo = mid; else hi = mid;
  }
  const a = (t - times[lo]) / (times[hi] - times[lo]);
  const o0 = lo * size;
  const o1 = hi * size;
  const out: number[] = [];
  for (let c = 0; c < size; c++) out.push(track.values[o0 + c] * (1 - a) + track.values[o1 + c] * a);
  if (size === 4) {
    const len = Math.hypot(out[0], out[1], out[2], out[3]) || 1;
    for (let c = 0; c < 4; c++) out[c] /= len;
  }
  return out;
}

/**
 * Build a motion-matching Database from PWA clips. Each clip becomes one
 * range; frames are sampled at `fps`. The Entity bone (0) takes the root
 * motion: its local position comes from the clip's root position track
 * if present, else it stays at the origin and the clip plays in place
 * (matching the retarget pipeline, which does not transfer root
 * translation — see the CMU note). Bone velocities are finite
 * differences of the sampled locals, exactly as the C++ database
 * builder expects local-space data.
 */
export function createDatabaseFromClips(
  clips: Clip[], boneMap: BoneMap, opts: DatabaseFromClipsOptions,
): Database {
  const fps = opts.fps ?? 60;
  const dt = 1 / fps;
  const nbones = 23;
  const ranges: [number, number][] = [];
  const allPos: number[] = [];
  const allRot: number[] = [];
  let frameOffset = 0;
  for (const clip of clips) {
    const nframes = Math.max(2, Math.floor(clip.duration * fps) + 1);
    const rotTracks = new Map<string, ClipTrack>();
    const posTracks = new Map<string, ClipTrack>();
    for (const tr of clip.tracks) {
      const [bone, path] = splitTrackName(tr.name);
      if (path === 'quaternion') rotTracks.set(bone, tr);
      if (path === 'position') posTracks.set(bone, tr);
    }
    for (let f = 0; f < nframes; f++) {
      const t = f * dt;
      for (let b = 0; b < nbones; b++) {
        const rest = opts.restPositions[b] ?? [0, 0, 0];
        if (b === Bones.Entity) {
          // Entity IS the BVH root: it takes the Hips track (root motion
          // + root orientation). Hips itself then sits at its rest offset
          // with identity rotation, so the root transform is applied once.
          const hipsName = boneMap[Bones.Hips] ?? '';
          const pt = posTracks.get(hipsName);
          const pv = pt ? sampleTrack(pt, t) : [0, 0, 0];
          allPos.push(pv[0] ?? 0, pv[1] ?? 0, pv[2] ?? 0);
          const rt = rotTracks.get(hipsName);
          const rv = rt ? sampleTrack(rt, t) : [0, 0, 0, 1];
          allRot.push(rv[3] ?? 1, rv[0] ?? 0, rv[1] ?? 0, rv[2] ?? 0);
          continue;
        }
        if (b === Bones.Hips) {
          allPos.push(rest[0], rest[1], rest[2]);
          allRot.push(1, 0, 0, 0);
          continue;
        }
        const boneName = boneMap[b];
        const pt = posTracks.get(boneName ?? '');
        const pv = pt ? sampleTrack(pt, t) : rest;
        allPos.push(pv[0] ?? rest[0], pv[1] ?? rest[1], pv[2] ?? rest[2]);
        const rt = rotTracks.get(boneName ?? '');
        const rv = rt ? sampleTrack(rt, t) : [0, 0, 0, 1];
        // GLB quaternions are [x,y,z,w]; orangeduck is [w,x,y,z].
        allRot.push(rv[3] ?? 1, rv[0] ?? 0, rv[1] ?? 0, rv[2] ?? 0);
      }
    }
    ranges.push([frameOffset, frameOffset + nframes]);
    frameOffset += nframes;
  }
  const nframes = frameOffset;
  const posArr = new Float32Array(allPos);
  const rotArr = new Float32Array(allRot);
  const vel = new Float32Array(nframes * nbones * 3);
  const angVel = new Float32Array(nframes * nbones * 3);
  for (let f = 0; f < nframes; f++) {
    const fp = Math.min(f + 1, nframes - 1);
    const fm = Math.max(f - 1, 0);
    const dt2 = (fp - fm) * dt;
    for (let b = 0; b < nbones; b++) {
      const o = (f * nbones + b) * 3;
      const op = (fp * nbones + b) * 3;
      const om = (fm * nbones + b) * 3;
      vel[o] = (posArr[op] - posArr[om]) / dt2;
      vel[o + 1] = (posArr[op + 1] - posArr[om + 1]) / dt2;
      vel[o + 2] = (posArr[op + 2] - posArr[om + 2]) / dt2;
      const qp = (fp * nbones + b) * 4;
      const qm = (fm * nbones + b) * 4;
      const qNext = new Float32Array([rotArr[qp], rotArr[qp + 1], rotArr[qp + 2], rotArr[qp + 3]]);
      const qCurr = new Float32Array([rotArr[qm], rotArr[qm + 1], rotArr[qm + 2], rotArr[qm + 3]]);
      const w = qDifferentiateAngularVelocity(qNext, qCurr, dt2);
      angVel[o] = w[0]; angVel[o + 1] = w[1]; angVel[o + 2] = w[2];
    }
  }
  // Bone parents follow the orangeduck 23-bone layout (character.h).
  const parents = new Int32Array([
    -1, 0, 1, 2, 3, 4, 1, 6, 7, 8, 1, 10, 11, 12, 13, 10, 15, 16, 17, 10, 19, 20, 21,
  ]);
  const contactBones = opts.contactBones ?? [Bones.LeftFoot, Bones.RightFoot];
  const contactStates = new Uint8Array(nframes * contactBones.length);
  const db = new Database({
    bonePositions: posArr,
    boneVelocities: vel,
    boneRotations: rotArr,
    boneAngularVelocities: angVel,
    boneParents: parents,
    rangeStarts: new Int32Array(ranges.map((r) => r[0])),
    rangeStops: new Int32Array(ranges.map((r) => r[1])),
    contactStates,
    ncontacts: contactBones.length,
  });
  buildMatchingFeatures(db, opts.weights ?? {});
  return db;
}

/** Default Mixamo track-name map for the 23 orangeduck bones.
 * NOTE: Entity (0) is intentionally NOT mapped — createDatabaseFromClips
 * gives it the Hips track (BVH root = Entity), and Hips itself sits at
 * its rest offset with identity rotation so the root transform applies once. */
export const MIXAMO_BONE_MAP: BoneMap = {
  [Bones.Hips]: 'mixamorig:Hips',
  [Bones.LeftUpLeg]: 'mixamorig:LeftUpLeg',
  [Bones.LeftLeg]: 'mixamorig:LeftLeg',
  [Bones.LeftFoot]: 'mixamorig:LeftFoot',
  [Bones.LeftToe]: 'mixamorig:LeftToeBase',
  [Bones.RightUpLeg]: 'mixamorig:RightUpLeg',
  [Bones.RightLeg]: 'mixamorig:RightLeg',
  [Bones.RightFoot]: 'mixamorig:RightFoot',
  [Bones.RightToe]: 'mixamorig:RightToeBase',
  [Bones.Spine]: 'mixamorig:Spine',
  [Bones.Spine1]: 'mixamorig:Spine1',
  [Bones.Spine2]: 'mixamorig:Spine2',
  [Bones.Neck]: 'mixamorig:Neck',
  [Bones.Head]: 'mixamorig:Head',
  [Bones.LeftShoulder]: 'mixamorig:LeftShoulder',
  [Bones.LeftArm]: 'mixamorig:LeftArm',
  [Bones.LeftForeArm]: 'mixamorig:LeftForeArm',
  [Bones.LeftHand]: 'mixamorig:LeftHand',
  [Bones.RightShoulder]: 'mixamorig:RightShoulder',
  [Bones.RightArm]: 'mixamorig:RightArm',
  [Bones.RightForeArm]: 'mixamorig:RightForeArm',
  [Bones.RightHand]: 'mixamorig:RightHand',
};

export function createController(
  db: Database, opts: ControllerOptions = {},
): MotionMatchingController {
  return new MotionMatchingController(db, opts);
}

/**
 * Apply a controller pose to a Three.js skeleton: converts the
 * controller's world-space rotations to local rotations for the bone
 * objects (each bone object gets .quaternion.set(x, y, z, w) from the
 * local [w,x,y,z] quat) and sets the root object's position from the
 * root bone. `boneObjects` is indexed by orangeduck bone index; pass
 * the rig's bone objects in that order. The Entity bone (0) is the
 * simulation root — it maps to the character's root object, not a bone.
 */
export function applyPoseToSkeleton(
  pose: ControllerPose,
  parents: Int32Array,
  boneObjects: { quaternion: { set: (x: number, y: number, z: number, w: number) => void } }[],
  rootObject?: { position: { set: (x: number, y: number, z: number) => void } },
): void {
  const local = poseToLocalRotations(pose.rotations, parents);
  for (let i = 1; i < local.length && i < boneObjects.length; i++) {
    const q = local[i];
    boneObjects[i].quaternion.set(q[1], q[2], q[3], q[0]);
  }
  if (rootObject) {
    const p = pose.rootPosition;
    rootObject.position.set(p[0], p[1], p[2]);
  }
}

export type { ControllerOptions, ControllerInput, ControllerPose, Quat, Vec3 };
export { Database, MotionMatchingController, Bones };
