/* Physique Lab — Ragdoll helpers, pull-in item 3.
 *
 * RE-IMPLEMENTED for Physique Lab from the CONCEPTS in
 * mhvnsnt/M-Hero-Simulator- src/physics/BalancePolish.ts and
 * src/physics/FootPlantIK.ts. No M-Hero code is copied verbatim, no
 * M-Hero patch scripts, no game.ts, no Rapier world is assumed.
 * Both helpers accept EITHER:
 *  - Rapier-style bodies: { linvel(), applyImpulse(v, wake) }, or
 *  - verlet point masses: { pos: {x,y,z}, vel: {x,y,z} } (the form
 *    Physique Lab's lab-ragdoll.js already uses: point masses joined by
 *    bone-length distance constraints).
 * That dual adapter is the point: the same helper works in the existing
 * verlet ragdoll lab and in a future Rapier ragdoll lab, without a
 * second copy of the logic.
 *
 * BalancePolish (M-Hero concept): if the centre of mass drifts more
 * than 0.3 from the support polygon centre, and the fighter is neither
 * grounded nor slammed, trigger a stagger step: pelvis impulse
 * (-dx*80, +20, -dz*80) + torque (dz*40, 0, -dx*40), state returns to
 * standing after 400 ms.
 * FootPlantIK (M-Hero concept): only slide when the hit overpowers the
 * grip limit — if horizontal foot speed is between 0.01 and 1.0, apply
 * a grip impulse of -velocity * friction, damping the slide instead of
 * letting the foot skate.
 */
'use strict';
function BalancePolish(opts) {
  this.driftThreshold = (opts && opts.driftThreshold) || 0.3;
  this.staggerMs = (opts && opts.staggerMs) || 400;
}
BalancePolish.prototype.evaluate = function (com, support, fighter, nowMs) {
  var dx = com.x - support.x, dz = com.z - support.z;
  var drift = Math.hypot(dx, dz);
  if (drift <= this.driftThreshold) return false;
  if (fighter.state === 'grounded' || (fighter.state || '').indexOf('slammed') !== -1) return false;
  if (isNaN(dx) || isNaN(dz)) return false;
  fighter.state = 'stagger';
  var pelvis = fighter.bodies && (fighter.bodies.get ? fighter.bodies.get('pelvis') : fighter.bodies.pelvis);
  if (pelvis) {
    applyImpulseTo(pelvis, { x: -dx * 80, y: 20, z: -dz * 80 });
    applyTorqueTo(pelvis, { x: dz * 40, y: 0, z: -dx * 40 });
  }
  var self = this;
  setTimeout(function () { if (fighter.state === 'stagger') fighter.state = 'standing'; }, this.staggerMs);
  return true;
};
function FootPlantIK() {}
FootPlantIK.prototype.enforceGrounding = function (footBody, friction) {
  if (!footBody) return false;
  var v = velocityOf(footBody);
  var speed = Math.hypot(v.x, v.z);
  if (speed < 1.0 && speed > 0.01) {
    var grip = { x: -v.x * friction, y: 0, z: -v.z * friction };
    if (!isNaN(grip.x) && !isNaN(grip.z)) { applyImpulseTo(footBody, grip); return true; }
  }
  return false;
};
function velocityOf(body) {
  if (typeof body.linvel === 'function') return body.linvel();
  return body.vel || { x: 0, y: 0, z: 0 };
}
function norm0(v) { return v === 0 ? 0 : v; } // -0 is not a real direction
function applyImpulseTo(body, imp) {
  imp = { x: norm0(imp.x), y: norm0(imp.y), z: norm0(imp.z) };
  try {
    if (typeof body.applyImpulse === 'function') { body.applyImpulse(imp, true); return; }
  } catch (e) { /* fall through to verlet form */ }
  if (body.vel) { body.vel.x += imp.x * 0.01; body.vel.y += imp.y * 0.01; body.vel.z += imp.z * 0.01; }
  body.lastImpulse = imp; // observable for tests / verlet labs without a solver
}
function applyTorqueTo(body, torque) {
  try { if (typeof body.applyTorqueImpulse === 'function') { body.applyTorqueImpulse(torque, true); return; } } catch (e) {}
  body.lastTorque = torque;
}
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { BalancePolish: BalancePolish, FootPlantIK: FootPlantIK };
}
