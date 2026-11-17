// reflex-arcs.test.mjs — W20 clinical runtime tests (node:test, no deps).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  REFLEX_TABLE, REFLEX_NAMES, ReflexArc, orgasmContractionTrain, createAllArcs,
} from './reflex-arcs.mjs';
import { VagusHub } from './vagus.mjs';

test('REFLEX_TABLE: all eleven arcs the finding names are present', () => {
  for (const name of ['gag', 'vomit', 'swallow', 'defecation', 'micturition', 'vasovagal', 'pupil', 'blush', 'orgasm', 'cough', 'sexFlush']) {
    assert.ok(name in REFLEX_TABLE, `missing ${name}`);
  }
  assert.equal(REFLEX_NAMES.length, 11);
});

test('REFLEX_TABLE: cited swallow numbers match the R8 fetch', () => {
  const s = REFLEX_TABLE.swallow;
  assert.deepEqual(s.lesRestMmHg.value, [15, 30]);
  assert.equal(s.lesRestMmHg.source, 'CITED');
  assert.equal(s.lesRelaxS.value, 5);
  assert.equal(s.lesOpeningMm.value, 13);
  assert.equal(s.pharyngealS.value, 1);
  assert.equal(s.esophagealS.value, 9);
  // Unverified values stay null, never defaulted.
  assert.equal(s.tlesrDurationS.value, null);
  assert.equal(s.tlesrDurationS.source, 'NOT-VERIFIED');
  assert.equal(s.uesPressureMmHg.value, null);
});

test('REFLEX_TABLE: cited sphincter/cough numbers match the R8 fetch', () => {
  assert.equal(REFLEX_TABLE.cough.analPressureMmHg.value, 54);
  assert.equal(REFLEX_TABLE.cough.rectalPressureMmHg.value, 38);
  assert.equal(REFLEX_TABLE.defecation.rairTriggerVolumeMl.value, 30);
  assert.equal(REFLEX_TABLE.defecation.balloonExpulsionNormalS.value, 60);
  assert.equal(REFLEX_TABLE.defecation.rectalPressurePushMmHg.value, 54);
  assert.equal(REFLEX_TABLE.blush.fluxRiseAU.value[0], 20);
  assert.equal(REFLEX_TABLE.blush.fluxRiseAU.value[1], 45);
  assert.equal(REFLEX_TABLE.blush.returnToBaselineS.value, 180);
  assert.equal(REFLEX_TABLE.orgasm.durationMeanS.value, 16.7);
  assert.deepEqual(REFLEX_TABLE.orgasm.durationRangeS.value, [7.5, 25]);
});

test('REFLEX_TABLE: concordance — pupil/orgasm carry PHYSICAL-ONLY', () => {
  assert.match(REFLEX_TABLE.pupil.interpretation, /PHYSICAL-ONLY/);
  assert.match(REFLEX_TABLE.orgasm.interpretation, /PHYSICAL-ONLY/);
  assert.match(REFLEX_TABLE.orgasm.interpretation, /Chivers 2010/);
});

test('ReflexArc: sub-threshold stimulus does not trigger; strong one runs to IDLE', () => {
  const arc = new ReflexArc('gag');
  assert.equal(arc.trigger(0.1), false);
  assert.equal(arc.state, 'IDLE');
  const result = arc.runToCompletion(0.9);
  assert.equal(result.triggered, true);
  assert.equal(arc.state, 'IDLE');
  assert.ok(result.trace.length >= 5); // AFFERENT..REFRACTORY..IDLE
  assert.deepEqual(result.trace.map((e) => e.state), ['AFFERENT', 'CENTRAL', 'EFFERENT', 'REFRACTORY', 'IDLE']);
});

test('ReflexArc: high vagal tone lowers the trigger threshold', () => {
  const hub = new VagusHub();
  hub.ingestHRVFeatures({ rmssdMs: 120 }); // high tone -> gain > 1
  const arc = new ReflexArc('gag', hub);
  assert.ok(arc.threshold() < 0.5);
  assert.equal(arc.trigger(0.45), true);
});

test('ReflexArc: swallow arc EFFERENT duration uses the cited pharyngeal time', () => {
  const arc = new ReflexArc('swallow');
  const d = arc._phaseDurations();
  assert.equal(d.EFFERENT, 1.0); // pharyngeal ~1 s (CITED)
});

test('ReflexArc: rejects bad input', () => {
  assert.throws(() => new ReflexArc('nope'), /unknown reflex/);
  const arc = new ReflexArc('cough');
  assert.throws(() => arc.trigger(2), /\[0, 1\]/);
  assert.throws(() => arc.step(0), /positive/);
});

test('orgasmContractionTrain: synchronized lumens, rise-then-fall envelope', () => {
  const { train, durationS } = orgasmContractionTrain({ count: 10, intervalS: 0.8 });
  assert.equal(train.length, 10);
  assert.equal(durationS, 7.2);
  for (const c of train) assert.deepEqual(c.lumens, ['anal', 'vaginal']);
  const amps = train.map((c) => c.amplitude);
  const peakIdx = amps.indexOf(Math.max(...amps));
  assert.ok(peakIdx > 0 && peakIdx < train.length - 1, 'peak is mid-train, not at an end');
  assert.ok(amps[0] < amps[peakIdx] && amps[train.length - 1] < amps[peakIdx]);
});

test('orgasmContractionTrain: rejects bad input', () => {
  assert.throws(() => orgasmContractionTrain({ count: 0 }), /positive integer/);
  assert.throws(() => orgasmContractionTrain({ intervalS: 0 }), /positive/);
});

test('createAllArcs: builds one arc per reflex sharing one hub', () => {
  const hub = new VagusHub();
  const arcs = createAllArcs(hub);
  assert.equal(Object.keys(arcs).length, 11);
  assert.ok(arcs.swallow.vagus === hub);
});
