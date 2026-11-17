// fsmp-frame.mjs — FSMP frame pipeline (JS port).
// Build-A-Bitch / physics-playground-pwa. Clean-room ORIGINAL code (no code
// copied from FSMP/BodySlide — translated from the S1 study's specification).
// Licence of the PORT: GPL-3.0.
//
// Reproduces S1 (study/S1-solver-loop.md) exactly:
//  - Accumulator + gating: accumulated += interval; avg += (interval-avg)*0.125;
//    tick = min(avg, timeTick); skip the frame unless accumulated*2 > tick;
//    remaining = min(accumulated, tick*maxSubSteps); the accumulator is ZEROED
//    after the step regardless of how much was simulated (excess time dropped).
//  - Substeps: whole fixedTimeStep chunks while remaining > fixedTimeStep,
//    then ONE variable remainder step iff remainder > 1/300 s; remainders
//    <= 1/300 s are dropped. No interpolation of the write-back.
//  - Solver-info defaults (hdtSkyrimPhysicsWorld ctor): friction 0, split
//    impulse on with threshold -0.01, erp2 0.15, globalCfm 0.001,
//    restitution-velocity threshold 0.2, solver mode SOLVER_SIMD only (no
//    warm-starting), least-squares residual 0.0001, gDisableDeactivation.
//    Solver iteration count is CONFIG-driven: numIterations 16
//    (configs.json), NOT a code literal.
//  - Wind gust model (S1 §5): applied ONCE per frame, not per substep.
//  - RESET_PHYSICS = -10.0f sentinel (confirmed by S2).
//
// Skyrim-only, dropped here: BSTimer/pause plumbing, WeatherManager wind
// source, player-camera rotation clamp/reset, tag-based mesh disabling,
// plugin hooks, m_tasks threading (the ORDER is kept; the host supplies
// its own async mechanism — in the browser the step runs synchronously
// inside requestAnimationFrame, read -> step -> write in one tick).

export const RESET_PHYSICS = -10.0;
export const MIN_POSSIBLE_PERIOD = 1 / 300; // 1/300 s tail threshold
export const FSMP_SOLVER_INFO = Object.freeze({
  friction: 0,
  splitImpulse: true,
  splitImpulsePenetrationThreshold: -0.01,
  erp2: 0.15,
  globalCfm: 0.001,
  restitutionVelocityThreshold: 0.2,
  solverModeSimdOnly: true,
  warmStarting: false,
  leastSquaresResidualThreshold: 0.0001,
  disableDeactivation: true,
  numIterations: 16, // configs.json solver.numIterations
  erp: 0.2, // configs.json solver.erp (code-set erp2=0.15 above overrides it)
});

export const FSMP_TIME = Object.freeze({
  timeTick: 1 / 60, // configs.json solver.min-fps 60
  maxSubSteps: 4, // configs.json solver.maxSubSteps
});

export function createFrameState({ timeTick = FSMP_TIME.timeTick, maxSubSteps = FSMP_TIME.maxSubSteps } = {}) {
  return {
    timeTick,
    maxSubSteps,
    accumulated: 0,
    averageInterval: timeTick, // initialised to m_timeTick (S1 §1.2)
  };
}

// One frame's gate. Returns { proceed, tick, remaining }.
// The caller MUST zero state.accumulated after the step (S1 §1.3 step 7),
// even though only `remaining` was simulated.
export function frameGate(state, interval) {
  state.accumulated += interval;
  state.averageInterval += (interval - state.averageInterval) * 0.125;
  const tick = Math.min(state.averageInterval, state.timeTick);
  if (!(state.accumulated * 2 > tick)) return { proceed: false, tick, remaining: 0 };
  const remaining = Math.min(state.accumulated, tick * state.maxSubSteps);
  return { proceed: true, tick, remaining };
}

// Split `remaining` into substep sizes: whole fixedTimeStep chunks, then one
// variable remainder iff it exceeds 1/300 s (S1 §1.5).
export function splitSubsteps(remaining, fixedTimeStep) {
  const steps = [];
  let r = remaining;
  while (r > fixedTimeStep) {
    steps.push(fixedTimeStep);
    r -= fixedTimeStep;
  }
  if (r > MIN_POSSIBLE_PERIOD) steps.push(r);
  return steps;
}

// ---------------------------------------------------------------------------
// Wind (S1 §5, hdtSkinnedMeshWorld::applyWind). Applied once per frame.
// Constants are all in the C++ function; reproduced verbatim.
// wind: {x,y,z} world wind vector. windTime: running time (advanced by
// clamp(dt,0,0.1), wraps at 4096 — the caller owns m_windTime).
// Returns { force: {x,y,z}, pressureOffset: {x,y,z} } for one bone, or null
// if the bone/system wind factor is zero or the wind is fuzzy-zero.
// ---------------------------------------------------------------------------

const WIND = Object.freeze({
  kMaxFrameStep: 0.1,
  kTimeWrap: 4096.0,
  kResponseToBodyVelocity: 0.08,
  kGustSpeedPerForce: 7.0,
  kMinGustSpeed: 180.0,
  kMaxGustSpeed: 1200.0,
  kCrosswindTimeScale: 0.004,
  kVerticalPhaseScale: 0.006,
  kPressureCenterOffset: 0.8,
});

export function advanceWindTime(windTime, dt) {
  const t = windTime + Math.min(Math.max(dt, 0), WIND.kMaxFrameStep);
  return t >= WIND.kTimeWrap ? t - WIND.kTimeWrap : t;
}

export function windForceForBone({ wind, windTime, origin, velocity, boneWindFactor, systemWindFactor }) {
  const mag = Math.hypot(wind.x, wind.y, wind.z);
  if (mag < 1e-6) return null;
  const wf = boneWindFactor * systemWindFactor;
  if (wf === 0) return null;
  const dir = { x: wind.x / mag, y: wind.y / mag, z: wind.z / mag };
  // side = wind x up(0,0,1); fallback (1,0,0) if parallel.
  let side = { x: dir.y * 1 - dir.z * 0, y: dir.z * 0 - dir.x * 1, z: dir.x * 0 - dir.y * 0 };
  // cross((dx,dy,dz),(0,0,1)) = (dy*1 - dz*0, dz*0 - dx*1, dx*0 - dy*0) = (dy, -dx, 0)
  side = { x: dir.y, y: -dir.x, z: 0 };
  const sideLen = Math.hypot(side.x, side.y, side.z);
  if (sideLen < 1e-6) side = { x: 1, y: 0, z: 0 };
  else { side.x /= sideLen; side.y /= sideLen; side.z /= sideLen; }
  const gustSpeed = Math.min(Math.max(mag * WIND.kGustSpeedPerForce, WIND.kMinGustSpeed), WIND.kMaxGustSpeed);
  const t = windTime
    - (origin.x * dir.x + origin.y * dir.y + origin.z * dir.z) / gustSpeed
    - (origin.x * side.x + origin.y * side.y + origin.z * side.z) * WIND.kCrosswindTimeScale;
  const phi = origin.z * WIND.kVerticalPhaseScale;
  const longGust = Math.sin(t * 0.55 + phi * 0.35);
  const midGust = Math.sin(t * 1.35 + phi + longGust * 0.5);
  const flutter = Math.sin(t * 4.15 + phi * 2.2 + midGust);
  const gustPulse = 0.5 + 0.5 * Math.sin(t * 0.85 + phi * 0.6);
  const gustBurst = gustPulse * gustPulse;
  const gustScale = Math.min(Math.max(
    0.68 + longGust * 0.18 + midGust * 0.12 + flutter * 0.06 + gustBurst * 0.45,
    0.35), 1.55);
  const relDot = (wind.x - velocity.x * WIND.kResponseToBodyVelocity) * dir.x
    + (wind.y - velocity.y * WIND.kResponseToBodyVelocity) * dir.y
    + (wind.z - velocity.z * WIND.kResponseToBodyVelocity) * dir.z;
  const relativeScale = Math.min(Math.max(relDot / mag, 0), 1.4);
  const force = {
    x: wind.x * wf * gustScale * relativeScale
      + side.x * (midGust * 0.13 + flutter * 0.06 + gustBurst * 0.04) * mag * wf
      + 0 * (Math.sin(t * 1.9 + phi * 1.4) * 0.018 + flutter * 0.01) * mag * wf,
    y: wind.y * wf * gustScale * relativeScale
      + side.y * (midGust * 0.13 + flutter * 0.06 + gustBurst * 0.04) * mag * wf
      + 0 * (Math.sin(t * 1.9 + phi * 1.4) * 0.018 + flutter * 0.01) * mag * wf,
    z: wind.z * wf * gustScale * relativeScale
      + side.z * (midGust * 0.13 + flutter * 0.06 + gustBurst * 0.04) * mag * wf
      + 1 * (Math.sin(t * 1.9 + phi * 1.4) * 0.018 + flutter * 0.01) * mag * wf,
  };
  const pressureOffset = {
    x: (side.x * midGust + 0 * (0.35 + flutter * 0.25)) * WIND.kPressureCenterOffset,
    y: (side.y * midGust + 0 * (0.35 + flutter * 0.25)) * WIND.kPressureCenterOffset,
    z: (side.z * midGust + 1 * (0.35 + flutter * 0.25)) * WIND.kPressureCenterOffset,
  };
  return { force, pressureOffset };
}

// setWind exponential smoothing (S1 §5): weight (samples-1)/samples on the
// old value, 1/samples on the new; samples == 0 -> ignore.
export function smoothWind(oldWind, newWind, samples) {
  if (samples === 0) return oldWind;
  const a = (samples - 1) / samples;
  const b = 1 / samples;
  return {
    x: oldWind.x * a + newWind.x * b,
    y: oldWind.y * a + newWind.y * b,
    z: oldWind.z * a + newWind.z * b,
  };
}
