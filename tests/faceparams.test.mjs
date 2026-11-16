// Face Parameters core: Live2D param -> ARKit channel mapping + the
// supplementary morph-name resolver for the collected models' naming.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const P = require('../lab/lab-faceparams.js');
const F = require('../lab/core/face.js');

test('parameter set covers the V1-extracted Live2D params', () => {
  const ids = P.PARAMS.map(p => p.id);
  for (const id of ['angleX', 'angleY', 'angleZ', 'eyeLOpen', 'eyeROpen', 'mouthOpenY', 'mouthForm', 'browLY', 'browRY'])
    assert.ok(ids.includes(id), id);
});

test('defaults are neutral: eyes open, no jaw, no blink', () => {
  const w = P.paramsToChannels(P.defaultParams());
  assert.equal(w.jawOpen || 0, 0);
  assert.equal(w.eyeBlinkLeft || 0, 0);
  assert.equal(w.mouthSmileLeft || 0, 0);
});

test('mouth form swings smile <-> frown; open drives jaw', () => {
  const p = P.defaultParams();
  p.mouthForm = 1; p.mouthOpenY = 0.8;
  let w = P.paramsToChannels(p);
  assert.equal(w.mouthSmileLeft, 1); assert.equal(w.jawOpen, 0.8);
  p.mouthForm = -1;
  w = P.paramsToChannels(p);
  assert.equal(w.mouthFrownRight, 1); assert.equal(w.mouthSmileLeft || 0, 0);
});

test('eye open is inverse blink; eyeball X splits look in/out per side', () => {
  const p = P.defaultParams();
  p.eyeLOpen = 0; p.eyeBallX = 0.5;
  const w = P.paramsToChannels(p);
  assert.equal(w.eyeBlinkLeft, 1);
  assert.equal(w.eyeLookOutLeft, 0.5);
  assert.equal(w.eyeLookInRight, 0.5);
});

test('presets are valid parameter sets', () => {
  for (const name of Object.keys(P.PRESETS))
    for (const k of Object.keys(P.PRESETS[name]))
      assert.ok(P.PARAMS.some(p => p.id === k), `${name}.${k}`);
});

test('extra resolver maps the collected models\' custom morph names', () => {
  const names = ['Mouth.Open.Main', 'Mouth.Open.O', 'Eye.Close.L.001', 'Eye.Wide.R', 'Smile.001', 'Frown.001', 'Brow.Up.R', 'Brow.Worry.L', 'Cheek_Inflate'];
  const m = P.resolveExtra(names, F.isExplicit);
  assert.equal(m.jawOpen[0].i, 0);
  assert.equal(m.mouthFunnel[0].i, 1);
  assert.equal(m.eyeBlinkLeft[0].i, 2);
  assert.equal(m.eyeWideRight[0].i, 3);
  assert.equal(m.mouthSmileLeft[0].i, 4); assert.equal(m.mouthSmileRight[0].i, 4);
  assert.equal(m.mouthFrownLeft[0].i, 5);
  assert.ok(m.browInnerUp.some(e => e.i === 6 || e.i === 7));
  assert.equal(m.cheekPuff[0].i, 8);
});

test('extra resolver never exposes explicit morphs', () => {
  const m = P.resolveExtra(['Smile.001'], () => true);
  assert.deepEqual(m, {});
});
