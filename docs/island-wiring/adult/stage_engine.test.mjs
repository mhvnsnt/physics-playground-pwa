// Tests for stage_engine.mjs + studio_mode.mjs — run: node --test stage_engine.test.mjs studio_mode.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { loadActs, stageFor, revealFor, newState, performAct, performFastTrack,
         giveConsent, revokeConsent, enableDsMode, completeAftercare, endDay,
         serialize, deserialize, PROPOSED } from './stage_engine.mjs';
import { newStudioScene, setCamera, applyFraming, setLights, validateScene,
         serializeScene, deserializeScene } from './studio_mode.mjs';

const acts = loadActs();

test('stages: decided canonical thresholds 0/20/40/60/85 and stageFor maps the meter', () => {
  assert.equal(stageFor(0), 'Unaware');
  assert.equal(stageFor(19), 'Unaware');
  assert.equal(stageFor(20), 'Curious');
  assert.equal(stageFor(40), 'Awakened');
  assert.equal(stageFor(60), 'Frenzy');
  assert.equal(stageFor(80), 'Frenzy');
  assert.equal(stageFor(85), 'Insatiable');
  assert.equal(stageFor(100), 'Insatiable');
});

test('reveal: meter is hidden at Unaware, progressively revealed after', () => {
  assert.equal(revealFor('Unaware').shows, 'nothing');
  assert.equal(revealFor('Curious').shows, 'hint');
  assert.equal(revealFor('Insatiable').shows, 'full');
});

test('acts catalog: 40 motion entries with the catalog counts', () => {
  const by = (s) => acts.acts.filter((a) => a.status === s).length;
  assert.equal(acts.acts.length, 40);
  assert.equal(by('TRACKED'), 6);
  // Per-entry statuses sum to 23 AUTHORABLE / 11 OWED; the catalog's Counts
  // table says 22/12 (it counts S5 as OWED while S5's own entry says
  // AUTHORABLE). This file follows the per-entry status; see acts.json note.
  assert.equal(by('AUTHORABLE'), 23);
  assert.equal(by('OWED'), 11);
});

test('performAct: OWED acts are locked, stage-gated acts rejected, gains apply', () => {
  const s = newState('Adri');
  const owed = performAct(s, acts, 'S1');
  assert.equal(owed.ok, false);
  assert.match(owed.reason, /OWED/);
  const gated = performAct(s, acts, 'K2'); // needs Frenzy (minStage 3)
  assert.equal(gated.ok, false);
  assert.match(gated.reason, /needs stage/);
  const ok = performAct(s, acts, 'G14'); // TRACKED, minStage 0, gain 1
  assert.equal(ok.ok, true);
  assert.equal(s.meter, 1);
});

test('performAct: repeat penalty + daily cap (slow, earned escalation)', () => {
  const s = newState('Qhala');
  performAct(s, acts, 'G14'); // +1
  performAct(s, acts, 'G14'); // +0.5
  performAct(s, acts, 'G14'); // +0.25
  assert.equal(s.meter, 1.75);
  // Daily cap: push a big K2-style gain via repeated fast-track-free acts cannot exceed cap.
  for (let i = 0; i < 40; i++) performAct(s, acts, 'G6');
  assert.ok(s.meter <= PROPOSED.dailyCap, `meter ${s.meter} exceeds daily cap`);
});

test('stage change: enough acts move Unaware -> Curious and it is reported', () => {
  const s = newState('Adri');
  let changed = false;
  for (let i = 0; i < 60 && !changed; i++) {
    const r = performAct(s, acts, ['G14', 'G6', 'G8', 'G12'][i % 4]);
    if (r.stageChanged) changed = true;
    endDay(s); // reset the daily cap so the climb is not cap-blocked in the test
    s.dayGain = 0;
  }
  assert.equal(changed, true);
  assert.equal(s.stage, 'Curious');
});

test('fast-track: gated by stage + consent, first time skyrockets + sets memory + aftercare', () => {
  const s = newState('Adri');
  s.meter = 45; s.stage = 'Awakened';
  const noConsent = performFastTrack(s, acts, 'FT1');
  assert.equal(noConsent.ok, false);
  assert.match(noConsent.reason, /consent/);
  assert.equal(giveConsent(s, 'act').ok, true);
  const first = performFastTrack(s, acts, 'FT1');
  assert.equal(first.ok, true);
  assert.equal(first.firstTime, true);
  assert.equal(first.memoryFlag, 'unforgettable_first_breakthrough');
  assert.ok(s.memoryFlags.includes('unforgettable_first_breakthrough'));
  assert.equal(s.aftercarePending, true);
  assert.equal(s.meter, 45 + 20); // firstGain 20
  // Next fast-track blocked until aftercare completes.
  assert.equal(performFastTrack(s, acts, 'FT2').ok, false);
  const ac = completeAftercare(s);
  assert.equal(ac.ok, true);
  assert.equal(s.aftercarePending, false);
  // Repeat of FT1 is a normal gain, not a second skyrocket.
  const repeat = performFastTrack(s, acts, 'FT1');
  assert.equal(repeat.firstTime, false);
  assert.ok(repeat.granted < 20);
});

test('D/s mode: needs Awakened + its own consent step, never a stage', () => {
  const s = newState('Adri');
  assert.equal(enableDsMode(s).ok, false); // Unaware
  s.meter = 45; s.stage = 'Awakened';
  assert.equal(enableDsMode(s).ok, false); // no ds consent yet
  assert.equal(giveConsent(s, 'ds').ok, true);
  assert.equal(enableDsMode(s).ok, true);
  assert.equal(s.dsMode, true);
  assert.equal(s.stage, 'Awakened'); // mode, not a stage jump
  revokeConsent(s, 'ds');
  assert.equal(s.consent.ds, false);
});

test('endDay: resets daily counters; no decay by default (PROPOSED.decayPerDay = 0)', () => {
  const s = newState('Adri');
  performAct(s, acts, 'G14');
  endDay(s);
  assert.equal(s.dayGain, 0);
  assert.equal(s.meter, 1); // meter kept — no decay by default
});

test('serialize round-trip keeps state', () => {
  const s = newState('Adri');
  performAct(s, acts, 'G14');
  const s2 = deserialize(serialize(s));
  assert.equal(s2.meter, 1);
  assert.equal(s2.character, 'Adri');
});

// ---- studio mode ----

test('studio: framing presets apply and camera clamps to limits', () => {
  const scene = newStudioScene({ area: 'lake', characters: ['Adri'] });
  assert.equal(applyFraming(scene, 'portrait').ok, true);
  assert.equal(scene.camera.fov, 35);
  assert.equal(applyFraming(scene, 'nope').ok, false);
  setCamera(scene, { fov: 200, distance: 99, tiltDeg: -90 });
  assert.equal(scene.camera.fov, 70);
  assert.equal(scene.camera.distance, 12);
  assert.equal(scene.camera.tiltDeg, -60);
  assert.deepEqual(validateScene(scene), { ok: true, errors: [] });
});

test('studio: light presets apply; custom values clamp; unknown preset rejected', () => {
  const scene = newStudioScene();
  assert.equal(setLights(scene, { preset: 'candlelit' }).ok, true);
  assert.equal(scene.lights.tempK, 2700);
  assert.equal(setLights(scene, { preset: 'nope' }).ok, false);
  setLights(scene, { key: 99, tempK: 100 });
  assert.equal(scene.lights.key, 5);
  assert.equal(scene.lights.tempK, 2700);
  assert.equal(scene.lights.preset, 'custom');
});

test('studio: scene serializes and re-validates', () => {
  const scene = newStudioScene({ area: 'forest', characters: ['Qhala', 'Kiriko'] });
  applyFraming(scene, 'wideScene');
  const back = deserializeScene(serializeScene(scene));
  assert.equal(back.area, 'forest');
  assert.equal(back.camera.fov, 55);
  assert.throws(() => deserializeScene('{"area":"village","camera":{"fov":999}}'), /invalid studio scene/);
});
