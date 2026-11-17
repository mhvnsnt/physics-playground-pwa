// fsmp-spring.mjs — FSMP stiff-spring constraint, JS form (S2).
// Build-A-Bitch / physics-playground-pwa. Clean-room ORIGINAL code (no code
// copied from FSMP/BodySlide — translated from the S2 study's specification
// of hdtStiffSpringConstraint::getInfo2).
// Licence of the PORT: GPL-3.0.
//
// The C++ constraint is ONE motorised solver row (S2 §2): target velocity
// proportional to the spring force, capped by |force|/fps, with the damping
// term clamped so it cannot flip the force sign, and the ERP factor
// mot_fact = getMotorFactor(...) applied to the constraint error. Ammo.js
// cannot subclass btTypedConstraint, so the JS port applies the same math
// as per-frame central forces (S2 §8):
//   delta = distance - equilibriumPoint
//   vel   = (delta - oldDiff) * fps            // d(delta)/dt
//   force = (delta + oldDiff) * 0.5 * stiffness // trapezoidal Hooke
//   friction = damping * vel
//   force += (force*friction < 0) ? clamp(friction,-|force|,|force|) : friction
//   bodyA <- -dir*force (toward B), bodyB <- +dir*force (toward A)
//   oldDiff = delta (in-range branch only)
// Out of range it is a HARD ERP clamp, not a spring:
//   error = fps * erp * (distance - limit), one-sided limits.
// DIFFERENCE (stated, not hidden): the direct-force form drops the solver's
// mot_fact ERP factor and the velFactor = fps/numIterations / |force|/fps
// motor cap — those belong to the constraint-row formulation and have no
// direct-force equivalent. Expect stiffness to need retuning vs C++ and
// verify against the C++ behaviour in the world lane.
// OPEN (S4 hunts it): getMotorFactor's exact piecewise formula. If S4
// recovers it, the port can add the mot_fact scaling to the force path and
// this note is updated — the formula above does not change.

// Clamp helper (C++ clamp(friction, -|force|, |force|)).
function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

// One stiff-spring evaluation for a pair of bone origins.
// Positions are in BONE-LOCAL space (rigToLocal * worldTransform), as in S2.
//   distance: |posA - posB| (current, local space)
//   dir: unit vector from B to A (a2b normalised) in the same space
//   params: { minDistance, maxDistance, equilibriumPoint, stiffness, damping }
//   state: { oldDiff } — mutated in place (in-range branch only)
//   fps: 1/dt of this substep; erp: world ERP (FSMP solver erp2 = 0.15)
// Returns { force, inRange, err, newOldDiff } where `force` is the signed
// scalar along `dir` (positive = pulling the bones together when stretched).
// The caller applies -dir*force to A and +dir*force to B as central forces.
export function stiffSpringStep({ distance, minDistance, maxDistance, equilibriumPoint, stiffness, damping, oldDiff, fps, erp }) {
  if (distance < minDistance || distance > maxDistance) {
    const limit = distance < minDistance ? minDistance : maxDistance;
    const err = distance - limit;
    const k = fps * erp;
    // One-sided hard clamp (S2 §2 out-of-range branch). The caller applies
    // this as a positional/velocity correction along dir, not a spring force.
    return { force: 0, inRange: false, err, clampImpulse: k * err, newOldDiff: oldDiff };
  }
  const delta = distance - equilibriumPoint;
  const vel = (delta - oldDiff) * fps;
  let force = (delta + oldDiff) * 0.5 * stiffness;
  const friction = damping * vel;
  force += (force * friction < 0) ? clamp(friction, -Math.abs(force), Math.abs(force)) : friction;
  return { force, inRange: true, err: 0, clampImpulse: 0, newOldDiff: delta };
}

// Bone-scale rescaling for a stiff spring (S2 §5): distances *= factor,
// stiffness/damping *= factor^3, factor = inverse-mass-weighted mean scale
// ratio. Returns the rescaled params (does not mutate).
export function scaleStiffSpring(params, factor) {
  const f3 = factor * factor * factor;
  return {
    minDistance: params.minDistance * factor,
    maxDistance: params.maxDistance * factor,
    equilibriumPoint: params.equilibriumPoint * factor,
    stiffness: params.stiffness * f3,
    damping: params.damping * f3,
  };
}

// Inverse-mass-weighted mean scale factor (S2 §5, shared by all scalers).
export function scaleFactor(newScaleA, oldScaleA, newScaleB, oldScaleB, invMassA, invMassB) {
  const w0 = invMassA;
  const w1 = invMassB;
  return ((newScaleA / oldScaleA) * w0 + (newScaleB / oldScaleB) * w1) / (w0 + w1);
}
