// vagus.test.mjs — W20 clinical runtime tests (node:test, no deps).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  hrvFromRR, classifyVagalTone, vagalThresholdGain, rmssdToTone01,
  VagusHub, DEFAULT_VAGAL_TONE_CUTS,
} from './vagus.mjs';

// Steady 1000 ms RR series: SDNN/RMSSD ~ 0, HR 60.
const STEADY_RR = Array.from({ length: 30 }, () => 1000);
// Variable RR series: alternating 900/1100 ms -> RMSSD = 200 ms.
const VARIABLE_RR = Array.from({ length: 30 }, (_, i) => (i % 2 === 0 ? 900 : 1100));

test('hrvFromRR: steady series gives HR 60, RMSSD 0', () => {
  const h = hrvFromRR(STEADY_RR);
  assert.equal(h.meanHRbpm, 60);
  assert.equal(h.rmssdMs, 0);
  assert.equal(h.sdnnMs, 0);
  assert.equal(h.count, 30);
});

test('hrvFromRR: alternating series gives RMSSD 200, pNN50 1', () => {
  const h = hrvFromRR(VARIABLE_RR);
  assert.ok(Math.abs(h.rmssdMs - 200) < 1e-9, `rmssd ${h.rmssdMs}`);
  assert.equal(h.pnn50, 1);
  assert.equal(h.pnn20, 1);
});

test('hrvFromRR: rejects bad input', () => {
  assert.throws(() => hrvFromRR([]), /at least 2/);
  assert.throws(() => hrvFromRR([1000, -5]), /positive/);
  assert.throws(() => hrvFromRR('nope'), /at least 2/);
});

test('classifyVagalTone: cuts classify low/mid/high', () => {
  assert.equal(classifyVagalTone(10), 'low');
  assert.equal(classifyVagalTone(35), 'mid');
  assert.equal(classifyVagalTone(80), 'high');
  assert.equal(DEFAULT_VAGAL_TONE_CUTS.source, 'DESIGN-PARAMETER');
});

test('rmssdToTone01: saturates at the cuts, smoothstep between', () => {
  assert.equal(rmssdToTone01(0), 0);
  assert.equal(rmssdToTone01(20), 0);
  assert.equal(rmssdToTone01(50), 1);
  assert.equal(rmssdToTone01(500), 1);
  const mid = rmssdToTone01(35);
  assert.ok(mid > 0.4 && mid < 0.6, `mid tone ${mid}`);
});

test('vagalThresholdGain: neutral tone gives gain 1, high tone raises it', () => {
  assert.equal(vagalThresholdGain(0.5).gain, 1);
  assert.ok(vagalThresholdGain(1).gain > 1);
  assert.ok(vagalThresholdGain(0).gain < 1);
  assert.equal(vagalThresholdGain(0.5).source, 'DESIGN-PARAMETER');
  assert.throws(() => vagalThresholdGain(2), /\[0, 1\]/);
});

test('VagusHub: ingestRR drives tone class + gain; ingestHR keeps tone', () => {
  const hub = new VagusHub();
  const s1 = hub.ingestRR(VARIABLE_RR);
  assert.equal(s1.vagalToneClass, 'high');
  assert.ok(s1.thresholdGain > 1);
  assert.equal(s1.hrBpm, 60);
  const s2 = hub.ingestHR(72);
  assert.equal(s2.hrBpm, 72);
  assert.equal(s2.vagalToneClass, 'high'); // HR alone does not move tone
});

test('VagusHub: ingestHRVFeatures accepts a HeartPy-style export', () => {
  const hub = new VagusHub();
  const s = hub.ingestHRVFeatures({ rmssdMs: 12, sdnnMs: 30, meanHRbpm: 68 });
  assert.equal(s.vagalToneClass, 'low');
  assert.ok(s.thresholdGain < 1);
  assert.throws(() => hub.ingestHRVFeatures({}), /rmssdMs/);
});

test('VagusHub: autonomicBalance splits sum to 1 and is labelled design', () => {
  const hub = new VagusHub();
  hub.ingestRR(STEADY_RR);
  const b = hub.autonomicBalance();
  assert.ok(Math.abs(b.parasympathetic + b.sympathetic - 1) < 1e-9);
  assert.equal(b.source, 'DESIGN-PARAMETER');
});
