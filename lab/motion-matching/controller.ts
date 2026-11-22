// Motion Matching — runtime controller (non-learned path).
// Faithful TypeScript port of the runtime core of
// orangeduck/Motion-Matching controller.cpp (MIT, Daniel Holden).
//
// What is ported: the simulation (spring-driven root), trajectory
// prediction, query construction, database search scheduling, frame
// advance, and the full inertialized pose transition/update — i.e. the
// parts that make motion matching actually run without a neural net.
// What is NOT ported (listed as remaining work in README.md):
//   - the LEARNED path (lmm.h / nnet.h projector + decompressor +
//     stepper): it needs the trained .bin weights, which are data, not
//     source, and are excluded from the vendor drop.
//   - the demo shell: raylib rendering, orbit camera, gamepad polling,
//     obstacle editing, debug drawing. The PWA supplies input itself
//     (stick vectors + camera azimuth) and renders with Three.js.
//   - contact locking / foot IK (contact_reset / contact_update in
//     controller.cpp) — the database contact_states are carried and
//     exposed so a later lane can wire foot pinning.
//
// Frame rate: the orangeduck database runs at 60 fps and the trajectory
// offsets (+20/+40/+60 frames) are in database frames. The controller
// takes `fps` (default 60); a database built from PWA clips should be
// built at the clips' own fps and the same value passed here.

import {
  clampf, squaref, fastNegexpf,
  type Vec3, type Quat,
  vec3, vAdd, vSub, vScale, vCross, vLength, vNormalize,
  qMul, qInv, qInvMul, qMulInv, qMulVec3, qInvMulVec3, qNormalize,
  qFromAngleAxis, qToScaledAngleAxis, qAbs, qDot,
} from './vec3-quat.ts';
import {
  halflifeToDamping,
  simpleSpringDamperExact, simpleSpringDamperExactQuat,
  inertializeTransitionVec3, inertializeTransitionQuat,
  inertializeUpdateVec3, inertializeUpdateQuat,
  type SpringScalar, type SpringVec3, type SpringQuat,
  type InertialVec3, type InertialQuat,
  makeInertialVec3, makeInertialQuat,
} from './springs.ts';
import {
  Database, N_FEATURES, Bones,
  databaseSearch, denormalizeFeatures,
} from './database.ts';

// --- Obstacles (controller.cpp simulation_collide_obstacles) ---

export interface Obstacle { position: Vec3; scale: Vec3 }

export function simulationCollideObstacles(
  prevPos: Vec3, nextPos: Vec3, obstacles: Obstacle[], radius = 0.6,
): Vec3 {
  const dx = vSub(nextPos, prevPos);
  let projPos = vec3(prevPos[0], prevPos[1], prevPos[2]);
  const substeps = 1 + Math.floor(vLength(dx) * 5.0);
  for (let j = 0; j < substeps; j++) {
    projPos = vAdd(projPos, vScale(dx, 1 / substeps));
    for (const ob of obstacles) {
      const lo = vSub(ob.position, vScale(ob.scale, 0.5));
      const hi = vAdd(ob.position, vScale(ob.scale, 0.5));
      const nearest = vec3(
        clampf(projPos[0], lo[0], hi[0]),
        clampf(projPos[1], lo[1], hi[1]),
        clampf(projPos[2], lo[2], hi[2]));
      const diff = vSub(projPos, nearest);
      if (vLength(diff) < radius) {
        projPos = vAdd(vScale(vNormalize(diff), radius), nearest);
      }
    }
  }
  return projPos;
}

// --- Simulation (controller.cpp, "Spring Roll Call" controller) ---

export interface SimulationState {
  position: Vec3;
  velocity: Vec3;
  acceleration: Vec3;
  rotation: Quat;
  angularVelocity: Vec3;
}

export function simulationPositionsUpdate(
  s: SimulationState, desiredVelocity: Vec3, halflife: number, dt: number,
  obstacles: Obstacle[] = [],
): void {
  const y = halflifeToDamping(halflife) / 2.0;
  const j0 = vSub(s.velocity, desiredVelocity);
  const j1 = vAdd(s.acceleration, vScale(j0, y));
  const eydt = fastNegexpf(y * dt);
  const positionPrev = vec3(s.position[0], s.position[1], s.position[2]);
  // Exact critically-damped double-integrator step (controller.cpp).
  const term = vAdd(
    vScale(vAdd(vScale(j1, -1 / (y * y)), vScale(vSub(vScale(j0, -1), vScale(j1, dt)), 1 / y)), eydt),
    vAdd(vAdd(vScale(j1, 1 / (y * y)), vScale(j0, 1 / y)), vScale(desiredVelocity, dt)));
  s.position = vAdd(term, positionPrev);
  s.velocity = vAdd(vScale(vAdd(j0, vScale(j1, dt)), eydt), desiredVelocity);
  s.acceleration = vScale(vSub(s.acceleration, vScale(j1, y * dt)), eydt);
  s.position = simulationCollideObstacles(positionPrev, s.position, obstacles);
}

export function simulationRotationsUpdate(
  s: SimulationState, desiredRotation: Quat, halflife: number, dt: number,
): void {
  const spring: SpringQuat = { x: s.rotation, v: s.angularVelocity };
  simpleSpringDamperExactQuat(spring, desiredRotation, halflife, dt);
  s.rotation = spring.x;
  s.angularVelocity = spring.v;
}

// --- Gamepad sticks + orbit camera (controller.cpp) ---

/** Deadzone 0.2, magnitude squared for sensitivity; stick on floor plane. */
export function gamepadGetStick(x: number, y: number, deadzone = 0.2): Vec3 {
  const mag = Math.sqrt(x * x + y * y);
  if (mag > deadzone) {
    const clipped = mag > 1.0 ? 1.0 : mag * mag;
    return vec3((x / mag) * clipped, 0, (y / mag) * clipped);
  }
  return vec3(0, 0, 0);
}

/** Orbit camera azimuth: right stick yaws the camera (frozen while strafing). */
export function orbitCameraUpdateAzimuth(
  azimuth: number, stickRight: Vec3, desiredStrafe: boolean, dt: number,
): number {
  const axisX = desiredStrafe ? 0 : stickRight[0];
  return azimuth + 2.0 * dt * -axisX;
}

// --- Desired velocity / rotation from stick input (controller.cpp) ---

export function desiredVelocityUpdate(
  stickLeft: Vec3, cameraAzimuth: number, simulationRotation: Quat,
  fwrdSpeed: number, sideSpeed: number, backSpeed: number,
): Vec3 {
  const globalStick = qMulVec3(qFromAngleAxis(cameraAzimuth, vec3(0, 1, 0)), stickLeft);
  const localStick = qInvMulVec3(simulationRotation, globalStick);
  const localDesired = localStick[2] > 0
    ? vec3(sideSpeed * localStick[0], 0, fwrdSpeed * localStick[2])
    : vec3(sideSpeed * localStick[0], 0, backSpeed * localStick[2]);
  return qMulVec3(simulationRotation, localDesired);
}

export function desiredRotationUpdate(
  desiredRotation: Quat, stickLeft: Vec3, stickRight: Vec3,
  cameraAzimuth: number, desiredStrafe: boolean, desiredVelocity: Vec3,
): Quat {
  const yaw = qFromAngleAxis(cameraAzimuth, vec3(0, 1, 0));
  if (desiredStrafe) {
    let desiredDirection = qMulVec3(yaw, vec3(0, 0, -1));
    if (vLength(stickRight) > 0.01) {
      desiredDirection = qMulVec3(yaw, vNormalize(stickRight));
    }
    return qFromAngleAxis(Math.atan2(desiredDirection[0], desiredDirection[2]), vec3(0, 1, 0));
  }
  if (vLength(stickLeft) > 0.01) {
    const desiredDirection = vNormalize(desiredVelocity);
    return qFromAngleAxis(Math.atan2(desiredDirection[0], desiredDirection[2]), vec3(0, 1, 0));
  }
  return desiredRotation;
}

// --- Trajectory prediction (controller.cpp) ---

export const TRAJ_POINTS = 4; // now + 3 future points, 20 db-frames apart

export function trajectoryDesiredVelocitiesPredict(
  desiredVelocities: Vec3[], trajectoryRotations: Quat[],
  desiredVelocity: Vec3, cameraAzimuth: number,
  stickLeft: Vec3, stickRight: Vec3, desiredStrafe: boolean,
  fwrdSpeed: number, sideSpeed: number, backSpeed: number, dt: number,
): void {
  desiredVelocities[0] = desiredVelocity;
  for (let i = 1; i < desiredVelocities.length; i++) {
    const az = orbitCameraUpdateAzimuth(cameraAzimuth, stickRight, desiredStrafe, i * dt);
    desiredVelocities[i] = desiredVelocityUpdate(
      stickLeft, az, trajectoryRotations[i], fwrdSpeed, sideSpeed, backSpeed);
  }
}

export function trajectoryPositionsPredict(
  positions: Vec3[], velocities: Vec3[], accelerations: Vec3[],
  position: Vec3, velocity: Vec3, acceleration: Vec3,
  desiredVelocities: Vec3[], halflife: number, dt: number,
  obstacles: Obstacle[] = [],
): void {
  positions[0] = position;
  velocities[0] = velocity;
  accelerations[0] = acceleration;
  for (let i = 1; i < positions.length; i++) {
    const s: SimulationState = {
      position: positions[i - 1], velocity: velocities[i - 1], acceleration: accelerations[i - 1],
      rotation: new Float32Array([1, 0, 0, 0]), angularVelocity: vec3(),
    };
    simulationPositionsUpdate(s, desiredVelocities[i], halflife, dt, obstacles);
    positions[i] = s.position;
    velocities[i] = s.velocity;
    accelerations[i] = s.acceleration;
  }
}

export function trajectoryDesiredRotationsPredict(
  desiredRotations: Quat[], desiredVelocities: Vec3[],
  desiredRotation: Quat, cameraAzimuth: number,
  stickLeft: Vec3, stickRight: Vec3, desiredStrafe: boolean, dt: number,
): void {
  desiredRotations[0] = desiredRotation;
  for (let i = 1; i < desiredRotations.length; i++) {
    desiredRotations[i] = desiredRotationUpdate(
      desiredRotations[i - 1], stickLeft, stickRight,
      orbitCameraUpdateAzimuth(cameraAzimuth, stickRight, desiredStrafe, i * dt),
      desiredStrafe, desiredVelocities[i]);
  }
}

export function trajectoryRotationsPredict(
  rotations: Quat[], angularVelocities: Vec3[],
  rotation: Quat, angularVelocity: Vec3,
  desiredRotations: Quat[], halflife: number, dt: number,
): void {
  for (let i = 0; i < rotations.length; i++) {
    rotations[i] = rotation;
    angularVelocities[i] = angularVelocity;
  }
  for (let i = 1; i < rotations.length; i++) {
    const s: SimulationState = {
      position: vec3(), velocity: vec3(), acceleration: vec3(),
      rotation: rotations[i], angularVelocity: angularVelocities[i],
    };
    simulationRotationsUpdate(s, desiredRotations[i], halflife, i * dt);
    rotations[i] = s.rotation;
    angularVelocities[i] = s.angularVelocity;
  }
}

// --- Query construction (controller.cpp) ---

export function queryCopyDenormalizedFeature(
  query: Float32Array, offset: number, size: number,
  features: Float32Array, featuresOffset: Float32Array, featuresScale: Float32Array,
): number {
  for (let i = 0; i < size; i++) {
    query[offset + i] = features[offset + i] * featuresScale[offset + i] + featuresOffset[offset + i];
  }
  return offset + size;
}

export function queryComputeTrajectoryPositionFeature(
  query: Float32Array, offset: number,
  rootPosition: Vec3, rootRotation: Quat, trajectoryPositions: Vec3[],
): number {
  const t0 = qInvMulVec3(rootRotation, vSub(trajectoryPositions[1], rootPosition));
  const t1 = qInvMulVec3(rootRotation, vSub(trajectoryPositions[2], rootPosition));
  const t2 = qInvMulVec3(rootRotation, vSub(trajectoryPositions[3], rootPosition));
  query[offset] = t0[0]; query[offset + 1] = t0[2];
  query[offset + 2] = t1[0]; query[offset + 3] = t1[2];
  query[offset + 4] = t2[0]; query[offset + 5] = t2[2];
  return offset + 6;
}

export function queryComputeTrajectoryDirectionFeature(
  query: Float32Array, offset: number,
  rootRotation: Quat, trajectoryRotations: Quat[],
): number {
  const fwd = vec3(0, 0, 1);
  const d0 = qInvMulVec3(rootRotation, qMulVec3(trajectoryRotations[1], fwd));
  const d1 = qInvMulVec3(rootRotation, qMulVec3(trajectoryRotations[2], fwd));
  const d2 = qInvMulVec3(rootRotation, qMulVec3(trajectoryRotations[3], fwd));
  query[offset] = d0[0]; query[offset + 1] = d0[2];
  query[offset + 2] = d1[0]; query[offset + 3] = d1[2];
  query[offset + 4] = d2[0]; query[offset + 5] = d2[2];
  return offset + 6;
}

// --- Inertialized pose (controller.cpp inertialize_pose_*) ---

export interface Pose {
  positions: Vec3[];
  velocities: Vec3[];
  rotations: Quat[];
  angularVelocities: Vec3[];
}

export interface InertialPoseState {
  offPositions: InertialVec3[];
  offRotations: InertialQuat[];
  transitionSrcPosition: Vec3;
  transitionSrcRotation: Quat;
  transitionDstPosition: Vec3;
  transitionDstRotation: Quat;
}

export function makeInertialPoseState(nbones: number): InertialPoseState {
  return {
    offPositions: Array.from({ length: nbones }, () => makeInertialVec3()),
    offRotations: Array.from({ length: nbones }, () => makeInertialQuat()),
    transitionSrcPosition: vec3(),
    transitionSrcRotation: new Float32Array([1, 0, 0, 0]),
    transitionDstPosition: vec3(),
    transitionDstRotation: new Float32Array([1, 0, 0, 0]),
  };
}

export function inertializeRootAdjust(
  st: InertialPoseState,
  offsetPosition: { v: Vec3 },
  position: { v: Vec3 }, rotation: { v: Quat },
  inputPosition: Vec3, inputRotation: Quat,
): void {
  const positionDifference = vSub(inputPosition, position.v);
  position.v = vAdd(positionDifference, position.v);
  st.transitionDstPosition = vAdd(positionDifference, st.transitionDstPosition);
  st.transitionSrcPosition = vAdd(st.transitionSrcPosition, qMulVec3(
    st.transitionSrcRotation,
    qInvMulVec3(st.transitionDstRotation, vSub(vSub(position.v, offsetPosition.v), st.transitionDstPosition))));
  st.transitionDstPosition = position.v;
  offsetPosition.v = vec3();
  const rotationDifference = qNormalize(qMulInv(inputRotation, rotation.v));
  rotation.v = qMul(rotationDifference, rotation.v);
  st.transitionDstRotation = qMul(rotationDifference, st.transitionDstRotation);
}

export function inertializePoseReset(
  st: InertialPoseState, rootPosition: Vec3, rootRotation: Quat,
): void {
  for (const o of st.offPositions) { o.offX = vec3(); o.offV = vec3(); }
  for (const o of st.offRotations) { o.offX = new Float32Array([1, 0, 0, 0]); o.offV = vec3(); }
  st.transitionSrcPosition = vec3(rootPosition[0], rootPosition[1], rootPosition[2]);
  st.transitionSrcRotation = rootRotation;
  st.transitionDstPosition = vec3();
  st.transitionDstRotation = new Float32Array([1, 0, 0, 0]);
}

export function inertializePoseTransition(
  st: InertialPoseState,
  rootPosition: Vec3, rootVelocity: Vec3, rootRotation: Quat, rootAngularVelocity: Vec3,
  src: Pose, dst: Pose,
): void {
  st.transitionDstPosition = vec3(rootPosition[0], rootPosition[1], rootPosition[2]);
  st.transitionDstRotation = rootRotation;
  st.transitionSrcPosition = vec3(dst.positions[0][0], dst.positions[0][1], dst.positions[0][2]);
  st.transitionSrcRotation = dst.rotations[0];
  const worldDstVel = qMulVec3(st.transitionDstRotation,
    qInvMulVec3(st.transitionSrcRotation, dst.velocities[0]));
  const worldDstAngVel = qMulVec3(st.transitionDstRotation,
    qInvMulVec3(st.transitionSrcRotation, dst.angularVelocities[0]));
  inertializeTransitionVec3(st.offPositions[0], rootPosition, rootVelocity, rootPosition, worldDstVel);
  inertializeTransitionQuat(st.offRotations[0], rootRotation, rootAngularVelocity, rootRotation, worldDstAngVel);
  for (let i = 1; i < st.offPositions.length; i++) {
    inertializeTransitionVec3(st.offPositions[i], src.positions[i], src.velocities[i], dst.positions[i], dst.velocities[i]);
    inertializeTransitionQuat(st.offRotations[i], src.rotations[i], src.angularVelocities[i], dst.rotations[i], dst.angularVelocities[i]);
  }
}

export function inertializePoseUpdate(
  st: InertialPoseState, out: Pose, input: Pose, halflife: number, dt: number,
): void {
  const worldPos = vAdd(qMulVec3(st.transitionDstRotation,
    qInvMulVec3(st.transitionSrcRotation, vSub(input.positions[0], st.transitionSrcPosition))),
    st.transitionDstPosition);
  const worldVel = qMulVec3(st.transitionDstRotation,
    qInvMulVec3(st.transitionSrcRotation, input.velocities[0]));
  const worldRot = qNormalize(qMul(st.transitionDstRotation,
    qInvMul(st.transitionSrcRotation, input.rotations[0])));
  const worldAngVel = qMulVec3(st.transitionDstRotation,
    qInvMulVec3(st.transitionSrcRotation, input.angularVelocities[0]));
  const r0 = inertializeUpdateVec3(st.offPositions[0], worldPos, worldVel, halflife, dt);
  out.positions[0] = r0.outX; out.velocities[0] = r0.outV;
  const q0 = inertializeUpdateQuat(st.offRotations[0], worldRot, worldAngVel, halflife, dt);
  out.rotations[0] = q0.outX; out.angularVelocities[0] = q0.outV;
  for (let i = 1; i < out.positions.length; i++) {
    const rp = inertializeUpdateVec3(st.offPositions[i], input.positions[i], input.velocities[i], halflife, dt);
    out.positions[i] = rp.outX; out.velocities[i] = rp.outV;
    const rq = inertializeUpdateQuat(st.offRotations[i], input.rotations[i], input.angularVelocities[i], halflife, dt);
    out.rotations[i] = rq.outX; out.angularVelocities[i] = rq.outV;
  }
}

// --- Controller ---

export interface ControllerOptions {
  /** Database frame rate (orangeduck: 60). Trajectory offsets are in db frames. */
  fps?: number;
  /** How often to search, seconds (controller.cpp: 0.1). */
  searchTime?: number;
  /** Inertialization halflife, seconds (controller.cpp: 0.1-ish; tune per rig). */
  inertializeHalflife?: number;
  /** Root simulation halflifes. */
  velocityHalflife?: number;
  rotationHalflife?: number;
  /** Gait speeds, m/s (controller.cpp defaults: fwd 4.0, side 3.0, back 1.5). */
  fwrdSpeed?: number;
  sideSpeed?: number;
  backSpeed?: number;
  /** Velocity/rotation change thresholds that force an immediate search. */
  velocityChangeThreshold?: number;
  rotationChangeThreshold?: number;
  obstacles?: Obstacle[];
}

export interface ControllerInput {
  /** Left stick, floor plane (x = strafe, z = forward). */
  stickLeft: Vec3;
  /** Right stick, floor plane (camera yaw). */
  stickRight: Vec3;
  /** Strafe held (left trigger). */
  strafe: boolean;
  /** Camera azimuth, radians. */
  cameraAzimuth: number;
}

export interface ControllerPose {
  /** Inertialized world-space bone rotations (quat [w,x,y,z]). */
  rotations: Quat[];
  /** Inertialized world-space bone positions. */
  positions: Vec3[];
  /** Root (Entity bone) world position / rotation. */
  rootPosition: Vec3;
  rootRotation: Quat;
  /** Database frame currently playing. */
  frameIndex: number;
  /** Cost of the last search (Infinity before first search). */
  lastSearchCost: number;
}

export class MotionMatchingController {
  readonly db: Database;
  readonly fps: number;
  frameIndex: number;
  lastSearchCost = Number.POSITIVE_INFINITY;
  searchTimer: number;
  forceSearchTimer: number;
  readonly searchTime: number;
  readonly inertializeHalflife: number;
  readonly velocityHalflife: number;
  readonly rotationHalflife: number;
  readonly fwrdSpeed: number;
  readonly sideSpeed: number;
  readonly backSpeed: number;
  readonly velocityChangeThreshold: number;
  readonly rotationChangeThreshold: number;
  obstacles: Obstacle[];

  sim: SimulationState;
  desiredVelocity: Vec3 = vec3();
  desiredRotation: Quat = new Float32Array([1, 0, 0, 0]);
  desiredVelocityPrev: Vec3 = vec3();
  desiredRotationPrev: Quat = new Float32Array([1, 0, 0, 0]);
  gait: SpringScalar = { x: 0, v: 0 };

  trajPositions: Vec3[] = [];
  trajVelocities: Vec3[] = [];
  trajAccelerations: Vec3[] = [];
  trajRotations: Quat[] = [];
  trajAngularVelocities: Vec3[] = [];
  trajDesiredVelocities: Vec3[] = [];
  trajDesiredRotations: Quat[] = [];

  inertial: InertialPoseState;
  pose: Pose;
  private frameAcc = 0;

  constructor(db: Database, opts: ControllerOptions = {}) {
    this.db = db;
    this.fps = opts.fps ?? 60;
    this.searchTime = opts.searchTime ?? 0.1;
    this.searchTimer = this.searchTime;
    this.forceSearchTimer = this.searchTime;
    this.inertializeHalflife = opts.inertializeHalflife ?? 0.1;
    this.velocityHalflife = opts.velocityHalflife ?? 0.15;
    this.rotationHalflife = opts.rotationHalflife ?? 0.15;
    this.fwrdSpeed = opts.fwrdSpeed ?? 4.0;
    this.sideSpeed = opts.sideSpeed ?? 3.0;
    this.backSpeed = opts.backSpeed ?? 1.5;
    this.velocityChangeThreshold = opts.velocityChangeThreshold ?? 0.5;
    this.rotationChangeThreshold = opts.rotationChangeThreshold ?? 0.5;
    this.obstacles = opts.obstacles ?? [];
    this.frameIndex = db.rangeStarts[0];
    this.sim = {
      position: vec3(db.bonePositions[0], db.bonePositions[1], db.bonePositions[2]),
      velocity: vec3(),
      acceleration: vec3(),
      rotation: db.rotAt(0, 0),
      angularVelocity: vec3(),
    };
    const nb = db.nbones;
    this.inertial = makeInertialPoseState(nb);
    this.pose = {
      positions: Array.from({ length: nb }, () => vec3()),
      velocities: Array.from({ length: nb }, () => vec3()),
      rotations: Array.from({ length: nb }, () => new Float32Array([1, 0, 0, 0])),
      angularVelocities: Array.from({ length: nb }, () => vec3()),
    };
    for (let i = 0; i < TRAJ_POINTS; i++) {
      this.trajPositions.push(vec3());
      this.trajVelocities.push(vec3());
      this.trajAccelerations.push(vec3());
      this.trajRotations.push(new Float32Array([1, 0, 0, 0]));
      this.trajAngularVelocities.push(vec3());
      this.trajDesiredVelocities.push(vec3());
      this.trajDesiredRotations.push(new Float32Array([1, 0, 0, 0]));
    }
    this.reset(this.frameIndex);
  }

  reset(frameIndex: number): void {
    this.frameIndex = frameIndex;
    const p = this.dbFramePose(frameIndex);
    this.sim.position = vec3(p.positions[0][0], p.positions[0][1], p.positions[0][2]);
    this.sim.velocity = vec3();
    this.sim.acceleration = vec3();
    this.sim.rotation = p.rotations[0];
    this.sim.angularVelocity = vec3();
    inertializePoseReset(this.inertial, this.sim.position, this.sim.rotation);
    this.pose = {
      positions: p.positions.map((v) => vec3(v[0], v[1], v[2])),
      velocities: p.velocities.map((v) => vec3(v[0], v[1], v[2])),
      rotations: p.rotations.map((q) => new Float32Array(q)),
      angularVelocities: p.angularVelocities.map((v) => vec3(v[0], v[1], v[2])),
    };
    this.searchTimer = this.searchTime;
    this.forceSearchTimer = this.searchTime;
    this.frameAcc = 0;
  }

  /** Raw database pose at a frame (local bone data, animation space). */
  dbFramePose(frame: number): Pose {
    const nb = this.db.nbones;
    const positions: Vec3[] = new Array(nb);
    const velocities: Vec3[] = new Array(nb);
    const rotations: Quat[] = new Array(nb);
    const angularVelocities: Vec3[] = new Array(nb);
    for (let b = 0; b < nb; b++) {
      positions[b] = this.db.posAt(frame, b);
      velocities[b] = this.db.velAt(frame, b);
      rotations[b] = this.db.rotAt(frame, b);
      angularVelocities[b] = this.db.angVelAt(frame, b);
    }
    return { positions, velocities, rotations, angularVelocities };
  }

  /** Build the 27-float query: current frame's foot/hip features + predicted trajectory. */
  buildQuery(): Float32Array {
    const query = new Float32Array(N_FEATURES);
    const nf = this.db.nfeatures();
    const cur = this.db.features.subarray(this.frameIndex * nf, (this.frameIndex + 1) * nf);
    let offset = 0;
    // Feet positions / velocities + hip velocity come from the CURRENT frame,
    // denormalized back to raw units (controller.cpp query_copy_denormalized_feature).
    offset = queryCopyDenormalizedFeature(query, offset, 3, cur, this.db.featuresOffset, this.db.featuresScale);
    offset = queryCopyDenormalizedFeature(query, offset, 3, cur, this.db.featuresOffset, this.db.featuresScale);
    offset = queryCopyDenormalizedFeature(query, offset, 3, cur, this.db.featuresOffset, this.db.featuresScale);
    offset = queryCopyDenormalizedFeature(query, offset, 3, cur, this.db.featuresOffset, this.db.featuresScale);
    offset = queryCopyDenormalizedFeature(query, offset, 3, cur, this.db.featuresOffset, this.db.featuresScale);
    offset = queryComputeTrajectoryPositionFeature(query, offset, this.pose.positions[0], this.pose.rotations[0], this.trajPositions);
    offset = queryComputeTrajectoryDirectionFeature(query, offset, this.pose.rotations[0], this.trajRotations);
    if (offset !== N_FEATURES) throw new Error(`query build ended at ${offset}`);
    return query;
  }

  update(dt: number, input: ControllerInput): ControllerPose {
    // 1. Desired velocity / rotation from input + change detection.
    const desiredVelocityCurr = desiredVelocityUpdate(
      input.stickLeft, input.cameraAzimuth, this.sim.rotation,
      this.fwrdSpeed, this.sideSpeed, this.backSpeed);
    const desiredRotationCurr = desiredRotationUpdate(
      this.desiredRotation, input.stickLeft, input.stickRight,
      input.cameraAzimuth, input.strafe, desiredVelocityCurr);
    const velChangeCurr = vLength(vSub(desiredVelocityCurr, this.desiredVelocity)) / dt;
    const velChangePrev = vLength(vSub(this.desiredVelocity, this.desiredVelocityPrev)) / dt;
    const rotChangeCurr = vLength(qToScaledAngleAxis(qAbs(qMulInv(desiredRotationCurr, this.desiredRotation)))) / dt;
    const rotChangePrev = vLength(qToScaledAngleAxis(qAbs(qMulInv(this.desiredRotation, this.desiredRotationPrev)))) / dt;
    this.desiredVelocityPrev = this.desiredVelocity;
    this.desiredRotationPrev = this.desiredRotation;
    this.desiredVelocity = desiredVelocityCurr;
    this.desiredRotation = desiredRotationCurr;

    let forceSearch = false;
    if (this.forceSearchTimer <= 0 &&
      ((velChangePrev >= this.velocityChangeThreshold && velChangeCurr < this.velocityChangeThreshold) ||
       (rotChangePrev >= this.rotationChangeThreshold && rotChangeCurr < this.rotationChangeThreshold))) {
      forceSearch = true;
      this.forceSearchTimer = this.searchTime;
    } else if (this.forceSearchTimer > 0) {
      this.forceSearchTimer -= dt;
    }

    // 2. Simulate root + predict trajectory (20 db-frames per step).
    const trajDt = 20.0 / this.fps;
    simulationPositionsUpdate(this.sim, this.desiredVelocity, this.velocityHalflife, dt, this.obstacles);
    simulationRotationsUpdate(this.sim, this.desiredRotation, this.rotationHalflife, dt);
    trajectoryDesiredRotationsPredict(
      this.trajDesiredRotations, this.trajDesiredVelocities, this.desiredRotation,
      input.cameraAzimuth, input.stickLeft, input.stickRight, input.strafe, trajDt);
    trajectoryRotationsPredict(
      this.trajRotations, this.trajAngularVelocities,
      this.sim.rotation, this.sim.angularVelocity,
      this.trajDesiredRotations, this.rotationHalflife, trajDt);
    trajectoryDesiredVelocitiesPredict(
      this.trajDesiredVelocities, this.trajRotations, this.desiredVelocity,
      input.cameraAzimuth, input.stickLeft, input.stickRight, input.strafe,
      this.fwrdSpeed, this.sideSpeed, this.backSpeed, trajDt);
    trajectoryPositionsPredict(
      this.trajPositions, this.trajVelocities, this.trajAccelerations,
      this.sim.position, this.sim.velocity, this.sim.acceleration,
      this.trajDesiredVelocities, this.velocityHalflife, trajDt, this.obstacles);

    // 3. Query + search (every searchTime, on force, or at range end).
    const query = this.buildQuery();
    const endOfAnim = this.db.trajectoryIndexClamp(this.frameIndex, 1) === this.frameIndex;
    this.searchTimer -= dt;
    if (forceSearch || this.searchTimer <= 0 || endOfAnim) {
      const res = databaseSearch(this.db, query, this.frameIndex, this.lastSearchCost, {});
      if (res.bestIndex !== -1 && res.bestIndex !== this.frameIndex) {
        const src = this.dbFramePose(this.frameIndex);
        const dst = this.dbFramePose(res.bestIndex);
        inertializePoseTransition(this.inertial,
          this.pose.positions[0], this.pose.velocities[0],
          this.pose.rotations[0], this.pose.angularVelocities[0],
          src, dst);
        this.frameIndex = res.bestIndex;
      }
      this.lastSearchCost = res.bestCost;
      this.searchTimer = this.searchTime;
    }

    // 4. Advance one database frame per accumulated dt, then inertialize.
    this.frameAcc += dt * this.fps;
    while (this.frameAcc >= 1) {
      this.frameAcc -= 1;
      this.frameIndex = this.db.trajectoryIndexClamp(this.frameIndex, 1);
    }
    const framePose = this.dbFramePose(this.frameIndex);
    inertializePoseUpdate(this.inertial, this.pose, framePose, this.inertializeHalflife, dt);

    return {
      rotations: this.pose.rotations,
      positions: this.pose.positions,
      rootPosition: this.pose.positions[0],
      rootRotation: this.pose.rotations[0],
      frameIndex: this.frameIndex,
      lastSearchCost: this.lastSearchCost,
    };
  }
}

/**
 * Convert world-space bone rotations to LOCAL rotations for a Three.js
 * skeleton (local[i] = inv(world[parent]) * world[i]; root passes through
 * relative to the simulation root). Parents: -1 for the Entity bone.
 */
export function poseToLocalRotations(worldRotations: Quat[], parents: Int32Array): Quat[] {
  const local: Quat[] = new Array(worldRotations.length);
  for (let i = 0; i < worldRotations.length; i++) {
    const p = parents[i];
    local[i] = p === -1
      ? worldRotations[i]
      : qMul(qInv(worldRotations[p]), worldRotations[i]);
  }
  return local;
}

/** Denormalized feature row of a database frame (for debugging / UI). */
export function frameFeaturesRaw(db: Database, frame: number): Float32Array {
  const nf = db.nfeatures();
  return denormalizeFeatures(
    db.features.subarray(frame * nf, (frame + 1) * nf),
    db.featuresOffset, db.featuresScale);
}
