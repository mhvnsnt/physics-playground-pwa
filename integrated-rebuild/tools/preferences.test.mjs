// Preferences tests — STAGED ONLY. Run: node --test tools/preferences.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const HERE = new URL('.', import.meta.url).pathname;
const ROOT = join(HERE, '..');
const COPY = join(tmpdir(), 'preferences-under-test.mjs');
copyFileSync(join(ROOT, 'modules', 'preferences.js'), COPY);
const pref = await import(pathToFileURL(COPY).href);

function state(over = {}) {
  return { stage: 'Awakened', relationship: 50, lightRoughHistory: 0, ...over };
}

test('gentle is the default on every dial, at every stage', () => {
  assert.equal(pref.defaultDialValue('pace'), 20);
  assert.equal(pref.defaultDialValue('firmness'), 15);
  assert.equal(pref.defaultDialValue('impact'), 'none');
  assert.equal(pref.defaultDialValue('language'), 'warm');
  assert.equal(pref.defaultDialValue('control'), 'free');
  const p = pref.createProfile();
  assert.equal(p.roughOk, false); // never assumed
  assert.equal(p.impact, 'none');
  assert.equal(p.language, 'warm');
});

test('five dials are independent: fast pace does not imply impact', () => {
  const p = pref.createProfile({ pace: 80, firmness: 20, impact: 'none', roughOk: true });
  const s = state();
  assert.equal(pref.tryDial(s, p, 'pace', 80).matched, true);
  assert.equal(pref.tryDial(s, p, 'impact', 'light').matched, false);
});

test('sweet spot: a guess inside +/-15 matches and pays +1; a miss costs trust', () => {
  const p = pref.createProfile({ pace: 70, roughOk: true });
  const s = state();
  const hit = pref.tryDial(s, p, 'pace', 80);
  assert.equal(hit.matched, true);
  assert.equal(hit.lustBonus, 1);
  assert.equal(s.relationship, 50);
  const miss = pref.tryDial(s, p, 'pace', 30);
  assert.equal(miss.matched, false);
  assert.equal(miss.trustDelta, -3);
  assert.equal(s.relationship, 47);
});

test('impact when she wants none is a hard miss: -5 trust', () => {
  const p = pref.createProfile({ impact: 'none', roughOk: true });
  const s = state();
  const r = pref.tryDial(s, p, 'impact', 'hard');
  assert.equal(r.trustDelta, -5);
  assert.equal(s.relationship, 45);
});

test('a character not into rough at all has an equally complete answer, not a puzzle', () => {
  const p = pref.createProfile({ roughOk: false });
  const s = state();
  const r = pref.tryDial(s, p, 'impact', 'light');
  assert.equal(r.matched, false);
  assert.equal(r.trustDelta, -5);
  assert.match(r.message, /not into that/);
});

test('rough stage gates: never at Unaware/Curious; light at Awakened+ with trust 25+; hard at Frenzy+ with history', () => {
  assert.equal(pref.roughAvailable(state({ stage: 'Curious', relationship: 90 }), 'light'), false);
  assert.equal(pref.roughAvailable(state({ stage: 'Awakened', relationship: 10 }), 'light'), false);
  assert.equal(pref.roughAvailable(state({ stage: 'Awakened', relationship: 25 }), 'light'), true);
  assert.equal(pref.roughAvailable(state({ stage: 'Awakened', relationship: 90, lightRoughHistory: 5 }), 'hard'), false);
  assert.equal(pref.roughAvailable(state({ stage: 'Frenzy', relationship: 90, lightRoughHistory: 5 }), 'hard'), true);
});

test('leaning hints: nothing at Unaware/Curious; hints only from Awakened on, only from her reactions', () => {
  const p = pref.createProfile({ pace: 70, roughOk: true });
  p.discovered.pace = true;
  assert.deepEqual(pref.leaningHints(state({ stage: 'Curious' }), p), []);
  assert.deepEqual(pref.leaningHints(state({ stage: 'Awakened' }), p), ['she likes the pace you found']);
});

test('dominance is two numbers: high on both means switch-leaning', () => {
  const p = pref.createProfile();
  for (let i = 0; i < 6; i++) { pref.recordDominance(p, 'lead', true); pref.recordDominance(p, 'follow', true); }
  assert.ok(p.leanDom >= 50 && p.leanSub >= 50);
  assert.ok(p.switchFlex > 0);
  const hints = pref.leaningHints(state({ stage: 'Awakened' }), p);
  assert.ok(hints.includes('she enjoys leading and following'));
});

test('false leads are possible: a joke about rough play is not a want', () => {
  const p = pref.createProfile({ roughOk: false, falseLeads: ['jokes-about-rough'] });
  assert.ok(p.falseLeads.includes('jokes-about-rough'));
  assert.equal(p.roughOk, false);
});
