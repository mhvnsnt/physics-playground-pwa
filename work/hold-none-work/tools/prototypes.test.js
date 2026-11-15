'use strict';
// Tests for the PROTOTYPE pull-ins in this folder.
// Run: node --test prototypes.test.js
// These tests prove the prototype rules behave. They do NOT prove the
// prototypes work on a phone, in Blender, or in Unreal — those are still open.
const test = require('node:test');
const assert = require('node:assert');
const { SpringPoint } = require('./prototype-spring-jiggle');
const { claimTouch, classifyGesture } = require('./prototype-touch-claim');
const { validateFrames, mapJoints } = require('./prototype-mocap-validate');
const { runPipeline } = require('./prototype-pipeline');

test('PROTOTYPE spring: a poke settles back to rest, stays finite', () => {
  const s = new SpringPoint({ rest: 0, stiffness: 120, damping: 12 });
  s.poke(1.0);
  let firstHalfMax = 0; let secondHalfMax = 0;
  for (let i = 0; i < 600; i++) {
    const p = s.step(1 / 60);
    assert.ok(Number.isFinite(p), 'position must stay finite');
    if (i < 300) firstHalfMax = Math.max(firstHalfMax, Math.abs(p));
    else secondHalfMax = Math.max(secondHalfMax, Math.abs(p));
  }
  assert.ok(secondHalfMax < firstHalfMax, 'jiggle must decay over time');
  assert.ok(Math.abs(s.pos) < 0.05, `must settle near rest, got ${s.pos}`);
});

test('PROTOTYPE touch: nearest target inside 42px wins, outside goes to camera', () => {
  const targets = [{ id: 'a', x: 100, y: 100 }, { id: 'b', x: 200, y: 100 }];
  assert.equal(claimTouch(105, 100, targets).id, 'a');
  assert.equal(claimTouch(500, 500, targets), null);
  assert.equal(claimTouch(142, 100, targets).id, 'a'); // exactly 42px away
  assert.equal(claimTouch(143, 100, targets), null); // 43px: camera, not poke
});

test('PROTOTYPE touch: tap / hold / drag / in-between press', () => {
  assert.equal(classifyGesture({ durationMs: 100, movedPx: 0 }), 'tap');
  assert.equal(classifyGesture({ durationMs: 600, movedPx: 0 }), 'hold');
  assert.equal(classifyGesture({ durationMs: 100, movedPx: 50 }), 'drag');
  assert.equal(classifyGesture({ durationMs: 400, movedPx: 0 }), 'press');
});

test('PROTOTYPE mocap: good clip passes, NaN / wrong joints / bad fps fail', () => {
  const good = [[0, 1, 2], [0.1, 1.1, 2.1]];
  assert.equal(validateFrames(good, { jointCount: 3, fps: 60 }).ok, true);
  assert.equal(validateFrames([[0, NaN, 2]], { jointCount: 3, fps: 60 }).ok, false);
  assert.equal(validateFrames([[0, 1]], { jointCount: 3, fps: 60 }).ok, false);
  assert.equal(validateFrames(good, { jointCount: 3, fps: 12 }).ok, false);
  assert.deepEqual(mapJoints([10, 20, 30], ['hips', 'spine', 'head']), { hips: 10, spine: 20, head: 30 });
});

test('PROTOTYPE pipeline: steps run in TRIPPEDD order, failure names its step', async () => {
  const order = [];
  const ok = await runPipeline([
    { name: 'retarget', run: async (m) => { order.push('retarget'); m.retargeted = true; } },
    { name: 'render', run: async (m) => { order.push('render'); m.rendered = true; } },
    { name: 'post', run: async (m) => { order.push('post'); m.posted = true; } },
  ]);
  assert.equal(ok.ok, true);
  assert.deepEqual(order, ['retarget', 'render', 'post']);
  const bad = await runPipeline([
    { name: 'retarget', run: async () => {} },
    { name: 'render', run: async () => { throw new Error('render broke'); } },
    { name: 'post', run: async () => { throw new Error('must not run'); } },
  ]);
  assert.equal(bad.ok, false);
  assert.equal(bad.failedStep, 'render');
  assert.deepEqual(bad.ran, ['retarget']);
});
