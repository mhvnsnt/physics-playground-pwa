'use strict';
/**
 * STATUS: PROTOTYPE — honest label, do not present as finished.
 * prototype-spring-jiggle.js — a single spring-damper point.
 *
 * Pattern pulled from: Funnel repo src/hooks/useVolumetricBulge.ts and
 * physics-playground-pwa lab/lab-jiggle.js (mass-spring to a rest pose,
 * stiffness + damping), rebuilt here in original, dependency-free code.
 * What it is: one jiggle point that gets poked and settles back.
 * What it is NOT: a full softbody, a cloth sim, a skinned-mesh solver,
 * or anything tested on a phone or in Unreal. Those steps are still to do.
 * Pipeline step: phone test (spring feel) -> Unreal (Chaos cloth / jiggle
 * bones driven by the same stiffness/damping numbers, tuned by eye).
 */
class SpringPoint {
  constructor({ rest = 0, stiffness = 120, damping = 12 } = {}) {
    this.rest = rest; this.stiffness = stiffness; this.damping = damping;
    this.pos = rest; this.vel = 0;
  }
  poke(impulse) { this.vel += impulse; }
  step(dt) {
    // Semi-implicit Euler: stable for the stiffness/damping ranges used here.
    const acc = -this.stiffness * (this.pos - this.rest) - this.damping * this.vel;
    this.vel += acc * dt;
    this.pos += this.vel * dt;
    return this.pos;
  }
}

module.exports = { SpringPoint };
