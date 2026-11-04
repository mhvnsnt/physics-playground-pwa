// rapier-drop-standalone.mjs — the exact script that passed on 2026-11-02.
// HOW TO RUN (this needs the Rapier package, installed once):
//   mkdir /tmp/rapier-check && cd /tmp/rapier-check
//   npm install @dimforge/rapier3d-compat   (version used here: 0.21.0)
//   cp <this file> . && node rapier-drop-standalone.mjs
// Expected output (2026-11-02 run): drop y0=5 y60=0.44..., rest y=0.4999,
// "RAPIER DROP TEST PASS". If you run it without installing the package,
// Node will fail at the import line — that is a missing dependency, not
// a physics failure. The node:test version (rapier-drop.test.js) skips
// itself in that case instead of failing.
import RAPIER from '@dimforge/rapier3d-compat';
await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
world.createCollider(RAPIER.ColliderDesc.cuboid(10, 0.1, 10).setTranslation(0, -0.1, 0));
const ball = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, 5, 0));
world.createCollider(RAPIER.ColliderDesc.ball(0.5), ball);
const y0 = ball.translation().y;
for (let i = 0; i < 60; i++) world.step();
const y60 = ball.translation().y;
console.log('drop y0=', y0, 'y60=', y60, 'fell=', y60 < y0);
for (let i = 0; i < 300; i++) world.step();
const yEnd = ball.translation().y;
console.log('rest y=', yEnd, 'near 0.5?', Math.abs(yEnd - 0.5) < 0.2, 'finite=', Number.isFinite(yEnd));
if (!(y60 < y0) || !Number.isFinite(yEnd) || Math.abs(yEnd - 0.5) >= 0.2) process.exit(1);
console.log('RAPIER DROP TEST PASS');
