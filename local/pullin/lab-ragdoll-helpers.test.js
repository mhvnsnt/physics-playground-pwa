// Node test for lab-ragdoll-helpers.js, on a PROCEDURAL point-mass
// ragdoll (no real repo model GLB was loaded in this task — Scarlett /
// Madelyn GLBs were not downloaded here, so this test says so plainly).
// Run: node ~/workspace/pullin-1to6/lab-ragdoll-helpers.test.js
'use strict';
var BalancePolish = require('./lab-ragdoll-helpers.js').BalancePolish;
var FootPlantIK = require('./lab-ragdoll-helpers.js').FootPlantIK;
var assert = require('assert');
// Balance: COM drift 0.5 > 0.3, standing -> stagger + pelvis impulse.
var pelvis = { vel: { x: 0, y: 0, z: 0 } };
var fighter = { state: 'standing', bodies: { pelvis: pelvis } };
var bp = new BalancePolish();
assert.strictEqual(bp.evaluate({ x: 0.5, z: 0 }, { x: 0, z: 0 }, fighter, 0), true);
assert.strictEqual(fighter.state, 'stagger');
assert.deepStrictEqual(pelvis.lastImpulse, { x: -40, y: 20, z: 0 });
assert.deepStrictEqual(pelvis.lastTorque, { x: 0, y: 0, z: -20 });
console.log('PASS BalancePolish: drift 0.5 triggers stagger, pelvis impulse (-40,20,0), torque (0,0,-20)');
// Balance: grounded fighter must NOT stagger.
var f2 = { state: 'grounded', bodies: {} };
assert.strictEqual(bp.evaluate({ x: 1, z: 0 }, { x: 0, z: 0 }, f2, 0), false);
console.log('PASS BalancePolish: grounded fighter does not stagger');
// Balance: drift 0.1 under threshold must NOT stagger.
var f3 = { state: 'standing', bodies: {} };
assert.strictEqual(bp.evaluate({ x: 0.1, z: 0 }, { x: 0, z: 0 }, f3, 0), false);
console.log('PASS BalancePolish: drift under 0.3 does not stagger');
// FootPlant: sliding foot at 0.5 speed gets a grip impulse; fast foot (2.0) does not.
var fp = new FootPlantIK();
var foot = { vel: { x: 0.5, y: 0, z: 0 } };
assert.strictEqual(fp.enforceGrounding(foot, 0.8), true);
assert.deepStrictEqual(foot.lastImpulse, { x: -0.4, y: 0, z: 0 });
var fast = { vel: { x: 2.0, y: 0, z: 0 } };
assert.strictEqual(fp.enforceGrounding(fast, 0.8), false);
console.log('PASS FootPlantIK: slow slide gripped (-0.4), fast slide left alone (over grip limit)');
console.log('ALL ragdoll-helper tests passed (procedural ragdoll, NOT a real model)');
