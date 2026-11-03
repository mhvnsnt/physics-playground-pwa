// Build 8: biomechanics lab -> softbody profile library. The Funnel repo's
// own idea, in plain form: a soft part is a mass-spring system pulled toward
// its rest shape (stiffness/damping), a firm part is a collider that pushes
// out of overlap. Only the NUMBERS cross into the game as a named profile.
// No clinical detail is written into user-facing text, and this file holds
// no anatomy beyond "soft part" / "firm part" / "bulge amount".
'use strict';
const { clamp } = require('./chimera-core');
function biomechProfile({ softness = 50, firmness = 50, bulge = 0 } = {}) {
  const s = clamp(softness, 0, 100), f = clamp(firmness, 0, 100), b = clamp(bulge, 0, 100);
  return {
    profile: 'biomech-v1', softness: s, firmness: f, bulge: b,
    spring: { stiffness: Math.round(160 - s * 0.9), damping: Math.round((8 + s * 0.08) * 10) / 10 },
    collider: { pushOut: f >= 50, grip: Math.round(f) / 100 },
    volumePreserved: true,
  };
}
module.exports = { biomechProfile };
