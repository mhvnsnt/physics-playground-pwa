// Rapier wiring (adapter, honest about availability).
// Rapier is Apache-2.0; the JS package is @dimforge/rapier3d-compat.
// If it is installed, this adapter runs a real drop test (ball rests at
// radius height, same check as tools/rapier-drop-standalone.mjs). If it is
// NOT installed, it reports available:false instead of faking physics --
// the spring in chimera-core.js is the fallback, not a Rapier claim.
'use strict';
async function rapierDrop() {
  let R;
  try { R = require('@dimforge/rapier3d-compat'); } catch (e) {
    return { available: false, reason: 'package @dimforge/rapier3d-compat is not installed in this environment' };
  }
  await R.init();
  const world = new R.World({ x: 0, y: -9.81, z: 0 });
  const ground = R.ColliderDesc.cuboid(10, 0.5, 10).setTranslation(0, -0.5, 0);
  world.createCollider(ground);
  const body = world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(0, 5, 0));
  world.createCollider(R.ColliderDesc.ball(0.5), body);
  for (let i = 0; i < 360; i++) world.step();
  const y = body.translation().y;
  return { available: true, restY: Math.round(y * 10000) / 10000, expectedRestY: 0.5, pass: Math.abs(y - 0.5) < 0.01 };
}
module.exports = { rapierDrop };
