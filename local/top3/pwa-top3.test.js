// Node tests for pwa-top3-core.js: save/load round-trip + visual-test skeleton.
// Run: node ~/workspace/pwa-top3.test.js
// Also re-runs the upstream touch + funnel tests' core claims through the merged core.
'use strict';
var assert = require('assert');
var C = require('./pwa-top3-core.js');

/* 1. Save/load round-trip (schema physique-lab.top3-save/1) */
var save = C.createSave({ modelPath: 'examples/chatur/chatur.glb', selectedChain: 1, funnel: { gravity: -9.8 } });
var text = C.serializeSave(save);
var back = C.parseSave(text);
assert.strictEqual(back.schema, 'physique-lab.top3-save/1');
assert.strictEqual(back.version, 1);
assert.strictEqual(back.modelPath, 'examples/chatur/chatur.glb');
assert.strictEqual(back.selectedChain, 1);
assert.strictEqual(back.chains.length, 3);
assert.deepStrictEqual(C.validateSave(back), []);
console.log('PASS save/load round-trip, schema ' + back.schema + ', 3 chains, funnel gravity ' + back.funnel.gravity);
// Invalid saves are rejected, not silently accepted.
assert.throws(function () { C.parseSave(JSON.stringify({ schema: 'wrong', version: 1 })); }, /Invalid save/);
assert.throws(function () { C.parseSave('{not json'); });
console.log('PASS invalid save rejected (bad schema + bad JSON)');

/* 2. Touch gestures through merged core (tap -> poke wiring) */
var calls = [];
var h = C.jiggleTouchHandler({
  poke: function () { calls.push('poke'); }, pokeAll: function () { calls.push('pokeAll'); },
  grab: function () { calls.push('grab'); }, releaseGrab: function () { calls.push('release'); },
  nextLab: function () { calls.push('nextLab'); }, prevLab: function () { calls.push('prevLab'); }
});
h.gestures.down(1, 100, 100, 0); h.gestures.up(1, 100, 100, 50); h.gestures.tick(400);
assert.deepStrictEqual(calls, ['poke']);
console.log('PASS merged-core touch: tap -> poke (320 ms window)');

/* 3. Funnel rod through merged core */
var sim = new C.FunnelRodSim();
for (var i = 0; i < 600; i++) sim.step(1 / 60);
assert.ok(sim.bounces >= 1 && sim.rod.y <= sim.rod.radius + 0.001);
console.log('PASS merged-core funnel: rod settles, bounces=' + sim.bounces);

/* 4. Jiggle chains: poke moves tip, chain settles (no NaN, no runaway) */
var chains = C.makeJiggleChains();
chains[0].poke(2.0);
for (var j = 0; j < 600; j++) chains.forEach(function (c) { c.step(1 / 60); });
assert.ok(isFinite(chains[0].tipDisplacement()));
assert.ok(Math.abs(chains[0].tipDisplacement()) < 0.5, 'chain settles, tip disp=' + chains[0].tipDisplacement());
console.log('PASS jiggle chains settle after poke, tip disp=' + chains[0].tipDisplacement().toFixed(3));

/* 5. All five visual tests run + report pass/fail + hard fails (no crash, no NaN) */
var results = C.runAllVisualTests();
assert.strictEqual(results.length, 5);
results.forEach(function (r) {
  assert.strictEqual(typeof r.pass, 'boolean', r.test + ' must report pass boolean');
  assert.ok(Array.isArray(r.hardFails), r.test + ' must report hardFails');
  console.log('  ' + r.test + ': ' + (r.pass ? 'PASS' : 'FAIL') + (r.hardFails.length ? ' hardFails=' + r.hardFails.join('; ') : ''));
});
/* Visual-test numeric outputs must all be finite (no explosion/NaN leaking
 * into a report). The pendulum hard fail (>5 s) is exercised by the
 * pendulum test's own hardFails field: with heavy under-damping it must
 * report that fail rather than pass. */
var allFinite = results.every(function (r) {
  return Object.keys(r).every(function (k) { return typeof r[k] !== 'number' || isFinite(r[k]); });
});
assert.ok(allFinite, 'visual-test numeric outputs are all finite');
var slowPendulum = C.runPendulumTest({ damping: 0.3 });
assert.ok(slowPendulum.hardFails.length > 0 && /5 s/.test(slowPendulum.hardFails.join(' ')),
  'under-damped pendulum must hard-fail on >5 s oscillation, got: ' + slowPendulum.hardFails.join('; '));
console.log('PASS visual-test outputs finite; under-damped pendulum hard-fails as specified');

/* 6. Rig check: Mixamo names map to WH-Canonical-22 */
var rig = C.checkRigBoneNames(['mixamorig:Hips', 'mixamorig:Spine2', 'mixamorig:Head', 'mixamorig:LeftArm', 'mixamorig:LeftForeArm', 'mixamorig:LeftHand', 'mixamorig:RightArm', 'mixamorig:RightForeArm', 'mixamorig:RightHand', 'mixamorig:LeftUpLeg', 'mixamorig:LeftLeg', 'mixamorig:LeftFoot', 'mixamorig:RightUpLeg', 'mixamorig:RightLeg', 'mixamorig:RightFoot']);
assert.strictEqual(rig.ok, true, 'missing: ' + rig.missing.join(','));
var rigBad = C.checkRigBoneNames(['Hips', 'Head']);
assert.strictEqual(rigBad.ok, false);
assert.ok(rigBad.missing.indexOf('LeftArm') !== -1);
console.log('PASS rig check: full Mixamo set OK, partial set flags missing bones');

console.log('ALL pwa-top3 tests passed');
