// D/s system tests — STAGED ONLY. Run: node --test tools/ds-system.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const HERE = new URL('.', import.meta.url).pathname;
const ROOT = join(HERE, '..');
const COPY = join(tmpdir(), 'ds-system-under-test.mjs');
copyFileSync(join(ROOT, 'modules', 'ds-system.js'), COPY);
const ds = await import(pathToFileURL(COPY).href);

function state(over = {}) {
  return ds.createDsState({ id: 'qhala', stage: 'Awakened', relationship: 40, ...over });
}
function fullProposal(over = {}) {
  return {
    activities: ['bondage'], intensity: 5, duration: '20 minutes',
    safeword: 'red', aftercarePlan: 'water, blanket, hold her', role: 'follow',
    nonVerbalBackup: 'drop the held scarf', ...over,
  };
}

test('the 10 consent rules are all present', () => {
  assert.equal(ds.CONSENT_RULES.length, 10);
  assert.deepEqual(ds.CONSENT_RULES.map((r) => r.id), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
});

test('negotiation: incomplete proposal is refused; complete proposal is agreed', () => {
  const s = state();
  assert.equal(ds.negotiate(s, { activities: ['bondage'] }).ok, false);
  assert.equal(ds.negotiate(s, fullProposal()).ok, true);
  assert.equal(s.negotiation.role, 'follow');
});

test('negotiation: low needs block new negotiation outright', () => {
  const s = state({ energy: 10 });
  const r = ds.negotiate(s, fullProposal());
  assert.equal(r.ok, false);
  assert.equal(r.reason, 'low-needs-no-negotiation');
  const s2 = state({ mood: 10 });
  assert.equal(ds.negotiate(s2, fullProposal()).ok, false);
});

test('negotiation: a hard limit in the proposal is refused, never trimmed', () => {
  const s = state({ hardLimits: ['impact'] });
  const r = ds.negotiate(s, fullProposal({ activities: ['impact'] }));
  assert.equal(r.ok, false);
  assert.equal(r.reason, 'hard-limit');
});

test('no agreement, no scene: startScene without negotiation fails', () => {
  const s = state();
  assert.equal(ds.startScene(s, 'bondage').reason, 'no-negotiation-no-scene');
});

test('consent is per-scene: an act not negotiated cannot start', () => {
  const s = state();
  ds.negotiate(s, fullProposal({ activities: ['bondage'] }));
  assert.equal(ds.startScene(s, 'impact').reason, 'act-not-negotiated');
  assert.equal(ds.startScene(s, 'bondage').ok, true);
});

test('Stop always works: player stop ends the scene at once, costs nothing', () => {
  const s = state();
  ds.negotiate(s, fullProposal());
  ds.startScene(s, 'bondage');
  const r = ds.stopScene(s, 'player');
  assert.equal(r.ok, true);
  assert.equal(r.gain, 0);
  assert.equal(r.trustDelta, 0);
  assert.equal(r.lustLost, 0);
  assert.equal(r.aftercareBegins, true);
  assert.equal(s.scene, null);
  assert.equal(s.relationship, 40); // refusal/stop costs nothing
});

test('the character can stop a scene too, and the player sees her do it', () => {
  const s = state();
  ds.negotiate(s, fullProposal());
  ds.startScene(s, 'bondage');
  const r = ds.characterStopsScene(s);
  assert.equal(r.ok, true);
  assert.equal(r.stoppedBy, 'character');
  assert.match(r.message, /She called a stop/);
});

test('traffic lights: Yellow eases off, Red stops', () => {
  const s = state();
  ds.negotiate(s, fullProposal({ intensity: 6 }));
  ds.startScene(s, 'bondage');
  const y = ds.sceneCheckin(s, 'yellow');
  assert.equal(y.action, 'eased-off');
  assert.equal(y.intensity, 4);
  const red = ds.sceneCheckin(s, 'red');
  assert.equal(red.ok, true);
  assert.equal(red.stoppedBy, 'player');
  assert.equal(s.scene, null);
});

test('aftercare banks the gain: x1.5 multiplier capped at +6; skipping banks nothing and costs trust', () => {
  const s = state();
  ds.negotiate(s, fullProposal());
  ds.startScene(s, 'bondage');
  const done = ds.completeScene(s, 4);
  assert.equal(done.ok, true);
  assert.equal(done.gainPending, 6); // 4 x 1.5 = 6, capped at +6
  assert.equal(done.aftercareRequired, true);
  const banked = ds.completeAftercare(s);
  assert.equal(banked.gainBanked, 6);
  assert.equal(s.lustBanked, 6);

  const s2 = state();
  ds.negotiate(s2, fullProposal());
  ds.startScene(s2, 'bondage');
  ds.completeScene(s2, 4);
  const skipped = ds.skipAftercare(s2);
  assert.equal(skipped.gainBanked, 0);
  assert.equal(skipped.trustDelta, -5);
  assert.equal(s2.relationship, 35);
  assert.equal(s2.lustBanked, 0);
});

test('D/s never skips a stage: the multiplier is capped, never a stage jump by itself', () => {
  const s = state();
  ds.negotiate(s, fullProposal());
  ds.startScene(s, 'bondage');
  const done = ds.completeScene(s, 10); // even a base of 10 banks at most +6
  assert.equal(done.gainPending, 6);
});

test('CNC gating: below Frenzy fails; Frenzy + trust 75 + leaning discovered + explicit negotiation passes', () => {
  const s = state({ stage: 'Curious', relationship: 80, cncLeaningDiscovered: true });
  assert.equal(ds.cncGate(s).reason, 'cnc-stage-below-frenzy');
  const s2 = state({ stage: 'Frenzy', relationship: 60, cncLeaningDiscovered: true });
  assert.equal(ds.cncGate(s2).reason, 'cnc-trust-below-75');
  const s3 = state({ stage: 'Frenzy', relationship: 80, cncLeaningDiscovered: false });
  assert.equal(ds.cncGate(s3).reason, 'cnc-leaning-not-discovered');
  const s4 = state({ stage: 'Frenzy', relationship: 80, cncLeaningDiscovered: true });
  assert.equal(ds.cncGate(s4).ok, true);
  // CNC needs its own explicit negotiation for this scene.
  assert.equal(ds.negotiate(s4, fullProposal({ activities: ['cnc'] })).reason, 'cnc-needs-explicit-negotiation');
  assert.equal(ds.negotiate(s4, fullProposal({ activities: ['cnc'], cncNegotiation: true })).ok, true);
  assert.ok(ds.availableSceneTypes(s4).includes('cnc'));
});

test('restricted acts are absent, not locked: never offered, refused plainly', () => {
  assert.equal(ds.isRestricted('choking'), true);
  assert.equal(ds.isRestricted('breath_play'), true);
  assert.equal(ds.isRestricted('suspension'), true);
  const s = state({ stage: 'Insatiable', relationship: 100, cncLeaningDiscovered: true });
  const offered = ds.availableSceneTypes(s);
  for (const r of ds.RESTRICTED_ACTS) assert.ok(!offered.includes(r), r + ' must never appear as an option');
  const r = ds.negotiate(s, fullProposal({ activities: ['breath_play'] }));
  assert.equal(r.ok, false);
  assert.equal(r.reason, 'restricted-act');
  assert.equal(r.message, 'Not that — never that.');
  assert.equal(ds.startScene(s, 'choking').reason, 'restricted-act');
});

test('degradation has its own gate: needs praise history, own negotiation, banned words never offered', () => {
  const s = state({ relationship: 50 });
  assert.ok(!ds.availableSceneTypes(s).includes('degradation')); // no praise history yet
  s.praiseUsed = true;
  assert.ok(ds.availableSceneTypes(s).includes('degradation'));
  const r = ds.negotiate(s, fullProposal({ activities: ['degradation'] }));
  assert.equal(r.reason, 'degradation-needs-own-negotiation');
  const s2 = state({ relationship: 50, praiseUsed: true, bannedWords: ['word-x'] });
  const r2 = ds.negotiate(s2, fullProposal({ activities: ['degradation'], degradationTones: ['word-x'] }));
  assert.equal(r2.reason, 'banned-word');
  assert.equal(ds.negotiate(s2, fullProposal({ activities: ['degradation'], degradationTones: ['warm-tease'] })).ok, true);
});

test('scene-type gates: bondage needs Awakened+ and relationship 25; service needs 40', () => {
  const s = state({ stage: 'Curious', relationship: 50 });
  assert.ok(!ds.availableSceneTypes(s).includes('bondage'));
  assert.ok(ds.availableSceneTypes(s).includes('sensation')); // Curious+, rel 10+
  assert.ok(ds.availableSceneTypes(s).includes('praise'));
  const s2 = state({ stage: 'Awakened', relationship: 30 });
  assert.ok(ds.availableSceneTypes(s2).includes('bondage'));
  assert.ok(!ds.availableSceneTypes(s2).includes('service')); // needs 40
});

test('refused negotiation costs nothing and cools down until next day', () => {
  const s = state();
  const r = ds.refuseNegotiation(s);
  assert.equal(r.gain, 0);
  assert.equal(r.trustDelta, 0);
  assert.equal(ds.negotiate(s, fullProposal()).reason, 'negotiation-cooldown');
  s.day += 1;
  assert.equal(ds.negotiate(s, fullProposal()).ok, true);
});

test('roles are discovered per scene, never pre-assigned', () => {
  const s = state();
  assert.equal(s.negotiation, null);
  ds.negotiate(s, fullProposal({ role: 'lead' }));
  ds.startScene(s, 'bondage');
  assert.equal(s.scene.role, 'lead');
  ds.stopScene(s, 'player');
  ds.negotiate(s, fullProposal({ role: 'both' }));
  ds.startScene(s, 'bondage');
  assert.equal(s.scene.role, 'both'); // the next scene can choose a different role
});
