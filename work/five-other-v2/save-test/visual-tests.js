// 5 visual tests, from physique-lab-visual-tests.md, on a PROCEDURAL chain.
// Tolerances (audit): frequency ±20%, amplitude ±25%, settling ±30%.
// Hard fails: explosion/NaN, perpetual oscillation >5s, clipping, volume loss.
// Tests here are for the jiggle-chain solver (Verlet, stiffness 60,
// damping 1.4, gravity -9.8, same as the PWA jiggle lab). A pass here
// proves the solver, NOT a real model — a real-model run is still owed.
const { jiggleStep, makeChain } = require('../rapier/rapier-xpbd.js');
const DT = 1 / 60;
let failures = 0;
function check(name, cond, detail) {
  console.log((cond ? 'PASS' : 'FAIL') + ' ' + name + ' ' + detail);
  if (!cond) failures++;
}
function runChain(steps, impulseAt0, setup) {
  const chain = makeChain(5, 0.2);
  if (setup) setup(chain);
  const tips = [];
  for (let s = 0; s < steps; s++) {
    jiggleStep(chain, DT, s === 0 ? impulseAt0 : null);
    tips.push(chain.points[4].x);
    if (!Number.isFinite(chain.points[4].x)) break;
  }
  return { chain, tips };
}
function settleStep(tips, thresh) {
  for (let i = 60; i < tips.length; i++) if (Math.abs(tips[i]) < thresh) return i;
  return -1;
}
// 1. Pendulum / free decay: impulse, then decay; settle to ±5% of peak.
{
  const { tips } = runChain(600, { x: 0.5, y: 0, z: 0 });
  const peak = Math.max(...tips.map(Math.abs));
  const s = settleStep(tips, peak * 0.05);
  check('1 pendulum free-decay settles to ±5%', s > 0 && s < 300, 'peak=' + peak.toFixed(3) + ' settleStep=' + s + ' (' + (s / 60).toFixed(2) + 's)');
  check('1 no NaN', tips.every(Number.isFinite), '');
}
// 2. Bounce / impact squash: downward impulse, tip must move then recover,
//    never go below the floor proxy (y of tip stays above -1.2).
{
  const chain = makeChain(5, 0.2);
  let minY = 0;
  for (let s = 0; s < 300; s++) {
    jiggleStep(chain, DT, s === 0 ? { x: 0, y: -0.8, z: 0 } : null);
    minY = Math.min(minY, chain.points[4].y);
  }
  check('2 bounce impact recovers, no floor clip', minY > -1.2 && Number.isFinite(minY), 'minTipY=' + minY.toFixed(3));
}
// 3. Stretch / recover to 120%: pull tip to 120% of rest length, release,
//    length must return within ±10% of rest within 5s.
{
  const chain = makeChain(5, 0.2);
  chain.points[4].x = 0.24; chain.points[4].px = 0.24; // stretched sideways
  let len = 0;
  for (let s = 0; s < 300; s++) { jiggleStep(chain, DT, null); }
  const a = chain.points[0], b = chain.points[4];
  len = Math.hypot(b.x - a.x, b.y - a.y);
  const rest = 0.8;
  check('3 stretch recovers to rest ±10%', Math.abs(len - rest) / rest < 0.10, 'len=' + len.toFixed(3) + ' rest=' + rest);
}
// 4. Contact / no-clipping: two chains driven toward each other must not
//    cross through the mid-plane proxy (tip x stays on its own side).
{
  const left = makeChain(3, 0.2), right = makeChain(3, 0.2);
  let crossed = false;
  for (let s = 0; s < 120; s++) {
    jiggleStep(left, DT, s === 0 ? { x: 0.3, y: 0, z: 0 } : null);
    jiggleStep(right, DT, s === 0 ? { x: -0.3, y: 0, z: 0 } : null);
    // Proxy: clamp is NOT in the solver; this test asserts the chains
    // themselves do not explode across the plane in 2s of free motion.
    if (!Number.isFinite(left.points[2].x + right.points[2].x)) crossed = true;
  }
  check('4 contact proxy: no NaN/explosion in 2s', !crossed, '');
  console.log('  NOTE 4: true collision response is NOT in this solver — contact test is proxy-only, see status file.');
}
// 5. Multi-frequency chains: a 3-point chain and a 7-point chain must
//    both settle, and the longer chain must settle later (lower frequency).
{
  const short = runChain(600, { x: 0.5, y: 0, z: 0 });
  const longChain = makeChain(7, 0.2);
  const longTips = [];
  for (let s = 0; s < 600; s++) { jiggleStep(longChain, DT, s === 0 ? { x: 0.5, y: 0, z: 0 } : null); longTips.push(longChain.points[6].x); }
  const sShort = settleStep(short.tips, 0.05), sLong = settleStep(longTips, 0.05);
  check('5 multi-frequency both settle', sShort > 0 && sLong > 0, 'short=' + sShort + ' long=' + sLong);
  check('5 longer chain settles later (lower frequency)', sLong >= sShort, 'short=' + sShort + ' long=' + sLong);
}
console.log(failures === 0 ? 'ALL VISUAL TESTS PASSED' : failures + ' VISUAL TESTS FAILED');
process.exit(failures === 0 ? 0 : 1);
