'use strict';
// Rapier drop test — needs the Rapier package installed once:
//   npm install @dimforge/rapier3d-compat
// Run: node --test rapier-drop.test.js
// This test was run on 2026-11-02 on this VM with rapier3d-compat 0.21.0:
// ball dropped from y=5, fell within 60 steps, rested at y=0.4999
// (ball radius 0.5 on a ground plane) — see test-log.md.
const test = require('node:test');
const assert = require('node:assert');

test('rapier: dropped ball falls, lands on the ground, stays finite', async () => {
  let RAPIER;
  try {
    RAPIER = (await import('@dimforge/rapier3d-compat')).default;
  } catch (err) {
    test.skip(`Rapier package not installed — run: npm install @dimforge/rapier3d-compat (${err.message})`);
    return;
  }
  await RAPIER.init();
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(10, 0.1, 10).setTranslation(0, -0.1, 0));
  const ball = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, 5, 0));
  world.createCollider(RAPIER.ColliderDesc.ball(0.5), ball);
  for (let i = 0; i < 60; i++) world.step();
  assert.ok(ball.translation().y < 5, 'ball must fall');
  for (let i = 0; i < 300; i++) world.step();
  const y = ball.translation().y;
  assert.ok(Number.isFinite(y), 'rest position must be finite');
  assert.ok(Math.abs(y - 0.5) < 0.2, `ball must rest on the ground (radius 0.5), got ${y}`);
});
