// elimination.test.mjs — W20 clinical runtime tests (node:test, no deps).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  RECTAL_VOLUMES_ML, BALLOON_EXPULSION_NORMAL_S, LevinLadder,
  RectoVesicalCrossInhibition,
} from './elimination.mjs';

test('RECTAL_VOLUMES_ML: cited Deshmukh 2022 medians', () => {
  assert.deepEqual(RECTAL_VOLUMES_ML.female, { firstSensation: 30, desireToDefecate: 90, maxTolerable: 140 });
  assert.deepEqual(RECTAL_VOLUMES_ML.male, { firstSensation: 40, desireToDefecate: 105, maxTolerable: 160 });
  assert.equal(RECTAL_VOLUMES_ML.source, 'CITED');
  assert.equal(BALLOON_EXPULSION_NORMAL_S.value, 60);
});

test('LevinLadder: stages follow the cited female volumes', () => {
  const ladder = new LevinLadder('female');
  assert.equal(ladder.stage, 'EMPTY');
  assert.equal(ladder.fill(10), 'FILLING');
  assert.equal(ladder.fill(25), 'FIRST_SENSATION'); // 35 mL >= 30
  assert.equal(ladder.fill(60), 'URGE'); // 95 mL >= 90
  assert.equal(ladder.fill(50), 'MAX_TOLERABLE'); // 145 mL >= 140
  assert.equal(ladder.stageFor(0), 'EMPTY');
});

test('LevinLadder: male thresholds differ (sex-parameterised)', () => {
  const ladder = new LevinLadder('male');
  assert.equal(ladder.stageFor(35), 'FILLING'); // below male first sensation 40
  assert.equal(ladder.stageFor(40), 'FIRST_SENSATION');
  assert.throws(() => new LevinLadder('other'), /female.*male/);
});

test('LevinLadder: evacuation needs a positive rectoanal gradient', () => {
  const ladder = new LevinLadder('female');
  ladder.fill(100);
  const blocked = ladder.attemptEvacuation(54, 63); // Deshmukh medians: anal > rectal
  assert.equal(blocked.evacuated, false);
  assert.equal(blocked.gradientMmHg, -9);
  assert.equal(ladder.stage, 'URGE'); // volume retained
  const ok = ladder.attemptEvacuation(80, 63);
  assert.equal(ok.evacuated, true);
  assert.equal(ok.evacuatedMl, 100);
  assert.equal(ladder.stage, 'EMPTY');
  assert.equal(ladder.volumeMl, 0);
});

test('LevinLadder: rejects negative fill', () => {
  assert.throws(() => new LevinLadder().fill(-1), /non-negative/);
});

test('RectoVesicalCrossInhibition: each organ inhibits the other', () => {
  const x = new RectoVesicalCrossInhibition();
  const fullRectum = x.step(1, 0.5);
  assert.ok(fullRectum.detrusorDrive < 0.5, 'full rectum suppresses detrusor drive');
  const fullBladder = x.step(0.2, 1);
  assert.ok(fullBladder.rectalUrge < 0.2, 'full bladder suppresses rectal urge');
  const empty = x.step(0, 0);
  assert.equal(empty.detrusorDrive, 0);
  assert.equal(empty.rectalUrge, 0);
  assert.equal(empty.inhibited, false);
  assert.equal(x.source, 'DESIGN-PARAMETER');
});

test('RectoVesicalCrossInhibition: zero gains mean no inhibition', () => {
  const x = new RectoVesicalCrossInhibition({ rectalInhibitsBladderGain: 0, bladderInhibitsRectalGain: 0 });
  const r = x.step(1, 1);
  assert.equal(r.detrusorDrive, 1);
  assert.equal(r.rectalUrge, 1);
  assert.throws(() => x.step(2, 0), /\[0, 1\]/);
});
