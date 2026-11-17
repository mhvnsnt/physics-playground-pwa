// sphincter_state_machine.test.mjs — W20 clinical runtime tests (node:test, no deps).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  CARRINGTON_HRAM, SHARMA_PORTABLE_FEMALE_UNDER_50, DESHMUKH_HRAM_2022,
  SphincterStateMachine,
} from './sphincter_state_machine.mjs';

test('CARRINGTON_HRAM: cited 2014 normals', () => {
  assert.equal(CARRINGTON_HRAM.restingPressureMmHg.mean, 45);
  assert.deepEqual(CARRINGTON_HRAM.restingPressureMmHg.range, [33, 101]);
  assert.equal(CARRINGTON_HRAM.squeezeIncrementMmHg.mean, 118);
  assert.deepEqual(CARRINGTON_HRAM.squeezeIncrementMmHg.range, [45, 315]);
  assert.equal(CARRINGTON_HRAM.canalLengthCm.mean, 3.6);
  assert.deepEqual(CARRINGTON_HRAM.canalLengthCm.range, [2.3, 4.9]);
  assert.equal(CARRINGTON_HRAM.coughAnalMmHg, 54);
  assert.equal(CARRINGTON_HRAM.coughRectalMmHg, 38);
  assert.equal(CARRINGTON_HRAM.source, 'CITED');
});

test('SHARMA preset: carries its manometry-system tag, never mixed silently', () => {
  assert.equal(SHARMA_PORTABLE_FEMALE_UNDER_50.manometrySystem.includes('Sharma 2021'), true);
  assert.deepEqual(SHARMA_PORTABLE_FEMALE_UNDER_50.restingPressureMmHg.range, [58, 90]);
  assert.equal(SHARMA_PORTABLE_FEMALE_UNDER_50.source, 'FROM-FINDING-C-74');
});

test('DESHMUKH_HRAM_2022: cited medians by sex', () => {
  assert.equal(DESHMUKH_HRAM_2022.female.restingMedian, 94);
  assert.equal(DESHMUKH_HRAM_2022.female.maxSqueezeMedian, 147);
  assert.equal(DESHMUKH_HRAM_2022.male.restingMedian, 88);
  assert.equal(DESHMUKH_HRAM_2022.female.rectalPushMedian, 54);
  assert.equal(DESHMUKH_HRAM_2022.female.analPushMedian, 63);
});

test('SphincterStateMachine: starts tonic-closed at Carrington resting mean', () => {
  const s = new SphincterStateMachine();
  assert.equal(s.state, 'TONIC_CLOSED');
  assert.equal(s.pressureMmHg, 45);
  assert.equal(s.manometrySystem, CARRINGTON_HRAM.manometrySystem);
});

test('SphincterStateMachine: RAIR triggers at the cited 30 mL threshold', () => {
  const s = new SphincterStateMachine();
  const no = s.rair(29);
  assert.equal(no.triggered, false);
  assert.equal(s.state, 'TONIC_CLOSED');
  const yes = s.rair(30);
  assert.equal(yes.triggered, true);
  assert.equal(yes.state, 'RELAXING');
  assert.equal(yes.pressureMmHg, 45 * 0.5); // design drop fraction 0.5
  assert.equal(yes.dropFractionSource, 'DESIGN-PARAMETER');
});

test('SphincterStateMachine: squeeze adds the cited increment; open/close round-trip', () => {
  const s = new SphincterStateMachine();
  const sq = s.squeeze();
  assert.equal(sq.state, 'SQUEEZING');
  assert.equal(sq.pressureMmHg, 45 + 118);
  const op = s.open();
  assert.equal(op.state, 'OPEN');
  assert.equal(s.pressureMmHg, 0);
  assert.equal(op.apertureSource, 'DESIGN-PARAMETER');
  assert.match(op.note, /No citable diameter-vs-pressure/);
  const cl = s.close();
  assert.equal(cl.state, 'TONIC_CLOSED');
  assert.equal(cl.pressureMmHg, 45);
});

test('SphincterStateMachine: gradient check matches Deshmukh medians', () => {
  const s = new SphincterStateMachine();
  const g = s.gradient(54, 63);
  assert.equal(g.gradientMmHg, -9);
  assert.equal(g.canEvacuate, false);
  assert.equal(s.gradient(80, 63).canEvacuate, true);
});

test('SphincterStateMachine: custom config + bad input', () => {
  const s = new SphincterStateMachine({ restingPressureMmHg: 60, squeezeIncrementMmHg: 100 });
  assert.equal(s.squeeze().pressureMmHg, 160);
  assert.throws(() => s.rair(-1), /non-negative/);
  assert.throws(() => s.step(0), /positive/);
});
