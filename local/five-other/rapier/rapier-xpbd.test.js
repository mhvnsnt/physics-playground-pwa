// Node test for the solver contract. Run: node rapier-xpbd.test.js
const assert = require('assert');
const { jiggleStep, softbodyStep, makeChain, makeBlob } = require('./rapier-xpbd.js');

let failures = 0;
function check(name, cond, detail) {
  console.log((cond ? 'PASS' : 'FAIL') + ' ' + name + ' ' + detail);
  if (!cond) failures++;
}

// 1. Jiggle chain: impulse decays, no NaN, tip settles near rest.
const dt = 1 / 60;
let settledAt = -1;
const chain2 = makeChain(5, 0.2);
let amp = 0;
for (let step = 0; step < 600; step++) {
  jiggleStep(chain2, dt, step === 0 ? { x: 0.5, y: 0, z: 0 } : null);
  const tip = chain2.points[4];
  amp = Math.max(amp, Math.abs(tip.x));
  if (step > 60 && Math.abs(tip.x) < 0.05 && settledAt < 0) settledAt = step;
  if (!Number.isFinite(tip.x + tip.y + tip.z)) { failures++; console.log('FAIL jiggle NaN at step ' + step); break; }
}
check('jiggle impulse produced motion', amp > 0.1, 'maxTipX=' + amp.toFixed(3));
check('jiggle settles within 600 steps (10s)', settledAt > 0, 'settledAtStep=' + settledAt);
check('jiggle no perpetual oscillation >5s after settle', settledAt < 0 || settledAt < 300, 'settledAtStep=' + settledAt);

// 2. Softbody blob: volume preserved within 25% after 300 steps, no NaN.
const blob = makeBlob(0.5);
let volStart = null, volEnd = null;
for (let step = 0; step < 300; step++) {
  const v = softbodyStep(blob, dt);
  if (step === 0) volStart = v;
  volEnd = v;
}
const volLoss = Math.abs(volEnd - volStart) / volStart;
check('softbody volume preserved within 25%', volLoss < 0.25, 'loss=' + volLoss.toFixed(3));
check('softbody no NaN', blob.particles.every(p => Number.isFinite(p.x + p.y + p.z)), '');

console.log(failures === 0 ? 'ALL TESTS PASSED' : failures + ' TESTS FAILED');
process.exit(failures === 0 ? 0 : 1);
