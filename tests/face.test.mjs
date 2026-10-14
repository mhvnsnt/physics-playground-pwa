import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const F = createRequire(import.meta.url)('../lab/core/face.js');
test('52 ARKit channels', () => assert.equal(F.ARKIT.length, 52));
test('resolves ARKit, VRM and alias names; filters explicit morphs', () => {
  const m = F.resolve(['jawOpen', 'Fcl_EYE_Close_L', 'blink_r', 'PussyOpen1', 'Smile_L', 'tongue_out']);
  assert.equal(m.jawOpen, 0); assert.equal(m.eyeBlinkLeft, 1); assert.equal(m.eyeBlinkRight, 2);
  assert.equal(m.mouthSmileLeft, 4); assert.equal(m.tongueOut, 5);
  assert.ok(Object.values(m).every(i => i !== 3));
  assert.ok(F.isExplicit('AnusOpen2') && !F.isExplicit('Eye Size'));
});
function synth(f1, f2, sr = 48000, n = 1024) {
  const mags = new Float32Array(n), hz = sr / 2 / n;
  for (let i = 0; i < n; i++) { const f = i * hz; mags[i] = 0.3 * Math.exp(-((f - f1) ** 2) / 8000) + 0.25 * Math.exp(-((f - f2) ** 2) / 20000); }
  return mags;
}
test('formant estimator separates vowels', () => {
  assert.equal(F.estimate(synth(800, 1200), 48000).viseme, 'aa');
  assert.equal(F.estimate(synth(300, 2300), 48000).viseme, 'ih');
  assert.equal(F.estimate(synth(320, 800), 48000).viseme, 'ou');
  assert.equal(F.estimate(new Float32Array(1024), 48000).viseme, 'sil');
});
test('mix clamps and combines', () => {
  const w = F.mix('Surprise', 'aa', 1);
  assert.ok(w.jawOpen <= 1 && w.jawOpen > 0.9); assert.equal(w.browInnerUp, 1);
});
