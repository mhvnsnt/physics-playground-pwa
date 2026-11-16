// Chimera mix-plan core: small shared rules. Original code, Node + browser friendly.
// Adults only, private, consensual. No model file, game file, or commercial code here.
'use strict';
function clamp(v, lo, hi) { const n = Number(v); if (!Number.isFinite(n)) return lo; return Math.min(hi, Math.max(lo, n)); }
function requireAdult(obj) {
  if (!obj || obj.adultsOnly !== true) return { ok: false, error: 'adultsOnly:true required' };
  return { ok: true };
}
// One spring-damper jiggle point, same shape as tools/prototype-spring-jiggle.js.
class SpringPoint {
  constructor(stiffness = 120, damping = 12) { this.x = 0; this.v = 0; this.k = stiffness; this.d = damping; }
  poke(amount) { this.v += amount; }
  step(dt = 1 / 60) { const a = -this.k * this.x - this.d * this.v; this.v += a * dt; this.x += this.v * dt; return this.x; }
  settle(steps = 600) { for (let i = 0; i < steps; i++) this.step(); return Math.abs(this.x); }
}
module.exports = { clamp, requireAdult, SpringPoint };
