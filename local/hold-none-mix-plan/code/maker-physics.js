// Build 1: Maker sliders -> physics profile. A bigger, softer body gets lower
// stiffness and higher damping; a smaller body gets the opposite. All clamped,
// with a safe default fallback. No model file is involved here, only numbers.
'use strict';
const { clamp } = require('./chimera-core');
function makerPhysics(sliders) {
  const s = sliders || {};
  const build = clamp(s.build ?? 50, 0, 100);      // 0 slim, 100 thick
  const bust = clamp(s.bust ?? 50, 0, 100);
  const hips = clamp(s.hips ?? 50, 0, 100);
  const bulk = (build + bust + hips) / 3;
  // Base spring for a mid body: stiffness 120, damping 12 (see chimera-core).
  const stiffness = clamp(160 - bulk * 0.9, 60, 160);
  const damping = clamp(8 + bulk * 0.08, 8, 16);
  const limit = clamp(0.08 + bulk * 0.0008, 0.08, 0.16);
  return { profile: 'maker-auto', build, bust, hips, bulk: Math.round(bulk * 10) / 10, stiffness: Math.round(stiffness), damping: Math.round(damping * 10) / 10, limit: Math.round(limit * 1000) / 1000, fallback: { stiffness: 120, damping: 12, limit: 0.12 } };
}
module.exports = { makerPhysics };
