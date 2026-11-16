// Lust engine v2 tests — STAGED ONLY. Run: node --test tools/lust-engine-v2.test.mjs
// (from ~/workspace/integrated-rebuild/).
// Same node quirk as devmode.test.mjs: modules are browser ES modules in a
// folder with no package.json, so the tests copy the REAL .js byte-for-byte to
// a .mjs file in the OS temp dir and import that copy.
import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const HERE = new URL('.', import.meta.url).pathname;
const ROOT = join(HERE, '..');
const COPY = join(tmpdir(), 'lust-engine-v2-under-test.mjs');
copyFileSync(join(ROOT, 'modules', 'lust-engine-v2.js'), COPY);
const lust = await import(pathToFileURL(COPY).href);

function state(over = {}) {
  return lust.createLustState({ id: 'qhala', day: 1, ...over });
}
// A state with enough contact days for a stage change (normal path: 3).
function seasoned(over = {}) {
  return state({ contactDaysInStage: 3, lastInteractionDay: 1, ...over });
}

test('stages: decided thresholds 0/20/40/60/85', () => {
  assert.equal(lust.stageForLust(0), 'Unaware');
  assert.equal(lust.stageForLust(19), 'Unaware');
  assert.equal(lust.stageForLust(20), 'Curious');
  assert.equal(lust.stageForLust(39), 'Curious');
  assert.equal(lust.stageForLust(40), 'Awakened');
  assert.equal(lust.stageForLust(59), 'Awakened');
  assert.equal(lust.stageForLust(60), 'Frenzy');
  assert.equal(lust.stageForLust(84), 'Frenzy');
  assert.equal(lust.stageForLust(85), 'Insatiable');
  assert.equal(lust.stageForLust(100), 'Insatiable');
  assert.deepEqual(lust.STAGE_CAPS, { Unaware: 3, Curious: 5, Awakened: 6, Frenzy: 6, Insatiable: 6 });
  assert.equal(lust.HARD_CAP, 6);
});

test('slow path: per-stage caps clamp big acts', () => {
  assert.equal(lust.applyInteraction(state({ lust: 0 }), 'act', { base: 10 }).gain, 3); // Unaware cap 3
  assert.equal(lust.applyInteraction(state({ lust: 25 }), 'act', { base: 10 }).gain, 5); // Curious cap 5
  assert.equal(lust.applyInteraction(state({ lust: 45 }), 'act', { base: 10 }).gain, 6); // Awakened cap 6, not 8
  assert.equal(lust.applyInteraction(state({ lust: 70 }), 'act', { base: 10 }).gain, 6); // Frenzy cap 6, not 10
});

test('slow path: needs gate halves gains when Energy or Mood is low', () => {
  assert.equal(lust.applyInteraction(state({ lust: 45, energy: 10 }), 'act', { base: 6 }).gain, 3);
  assert.equal(lust.applyInteraction(state({ lust: 45, mood: 10 }), 'act', { base: 6 }).gain, 3);
  assert.equal(lust.applyInteraction(state({ lust: 45, energy: 80, mood: 80 }), 'act', { base: 6 }).gain, 6);
});

test('slow path: talk first-of-day +2, later +1, daily talk total capped at +5', () => {
  const s = state({ lust: 0 });
  assert.equal(lust.applyInteraction(s, 'talk', { firstOfDay: true }).gain, 2);
  assert.equal(lust.applyInteraction(s, 'talk', {}).gain, 1);
  assert.equal(lust.applyInteraction(s, 'talk', {}).gain, 1);
  assert.equal(lust.applyInteraction(s, 'talk', {}).gain, 1); // total now 5
  assert.equal(lust.applyInteraction(s, 'talk', {}).gain, 0); // cap reached
  assert.equal(s.lust, 5);
});

test('slow path: studio +0 before Awakened, +2 from Awakened up', () => {
  assert.equal(lust.applyInteraction(state({ lust: 10 }), 'studio', {}).gain, 0);
  assert.equal(lust.applyInteraction(state({ lust: 45 }), 'studio', {}).gain, 2);
});

test('slow path: gift +1 by default, +3 only for a liked gift', () => {
  assert.equal(lust.applyInteraction(state({ lust: 0 }), 'gift', {}).gain, 1);
  assert.equal(lust.applyInteraction(state({ lust: 0 }), 'gift', { likedGift: true }).gain, 3);
});

test('decay: -1/day with no interaction, never below the stage floor', () => {
  const s = state({ lust: 41, lastInteractionDay: 0, day: 1 });
  lust.advanceDay(s);
  assert.equal(s.lust, 40); // floor of Awakened is 40
  lust.advanceDay(s);
  assert.equal(s.lust, 40); // stays at the floor, stage kept
  assert.equal(lust.stageForLust(s.lust), 'Awakened');
});

test('decay: relationship falls -2/day only after 3+ days ignored', () => {
  const s = state({ lust: 10, relationship: 50, lastInteractionDay: 0, day: 1 });
  lust.advanceDay(s); assert.equal(s.relationship, 50);
  lust.advanceDay(s); assert.equal(s.relationship, 50);
  lust.advanceDay(s); assert.equal(s.relationship, 48);
});

test('multi-day minimum: no stage change without contact days; skyrocket floor is 2', () => {
  assert.equal(lust.canStageChange(state({ lust: 10 })), false);
  assert.equal(lust.canStageChange(state({ lust: 10, contactDaysInStage: 2 })), false); // normal path needs 3
  assert.equal(lust.canStageChange(state({ lust: 10, contactDaysInStage: 2 }), true), true); // skyrocket floor 2
  assert.equal(lust.canStageChange(state({ lust: 10, contactDaysInStage: 3 })), true);
});

test('multi-day minimum: a new stage starts its own contact-day clock', () => {
  const s = state({ lust: 19, contactDaysInStage: 3, lastInteractionDay: 1 });
  lust.applyInteraction(s, 'talk', { firstOfDay: true }); // 19 -> 21, Curious
  assert.equal(lust.stageForLust(s.lust), 'Curious');
  assert.equal(s.contactDaysInStage, 1); // not the old stage's 3+1
  assert.equal(lust.canStageChange(s), false); // Curious -> Awakened needs 3 days
});

test('refusal costs nothing and cannot be retried until next day', () => {
  const s = state({ lust: 10, relationship: 40 });
  const r = lust.refuse(s, 'deep-act', 'not-ready-yet');
  assert.equal(r.gain, 0);
  assert.equal(s.relationship, 40);
  assert.equal(lust.canRetry(s, 'deep-act'), false);
  lust.advanceDay(s);
  assert.equal(lust.canRetry(s, 'deep-act'), true);
});

test('skyrocket (a) first fisting: full pass sets token, aftercare, no further acts today', () => {
  const island = lust.createIsland();
  const s = seasoned({ lust: 45, relationship: 80, fistingChain: 'ready' });
  const r = lust.attemptFirstFisting(s, { negotiationDone: true, firstTime: true, builtDays: 3, arousal: 'high' }, island);
  assert.equal(r.ok, true);
  assert.equal(r.gain, 6);
  assert.equal(r.memoryBonus, 10);
  assert.equal(r.total, 16);
  assert.equal(s.lust, 61); // completes Awakened -> Frenzy, exactly one stage
  assert.equal(r.stage, 'Frenzy');
  assert.equal(s.flags.first_fisting, true);
  assert.equal(s.aftercareRequired, true);
  assert.equal(s.nextDayCheckin, true);
  assert.equal(s.noFurtherLustActsToday, true);
  assert.equal(lust.applyInteraction(s, 'act', { base: 6 }).gain, 0); // rest after skyrocket
});

test('skyrocket (a) failures: low trust refused +0; pushed at low arousal costs -5 trust and resets the chain', () => {
  const s1 = seasoned({ lust: 45, relationship: 50, fistingChain: 'ready' });
  const r1 = lust.attemptFirstFisting(s1, { negotiationDone: true, firstTime: true, builtDays: 3, arousal: 'high' });
  assert.equal(r1.ok, false); assert.equal(r1.gain, 0); assert.equal(s1.relationship, 50);
  assert.equal(s1.flags.first_fisting, undefined); // failure never consumes the flag
  const s2 = seasoned({ lust: 45, relationship: 80, fistingChain: 'ready' });
  const r2 = lust.attemptFirstFisting(s2, { negotiationDone: true, firstTime: true, builtDays: 3, arousal: 'low', pushed: true });
  assert.equal(r2.ok, false); assert.equal(r2.trustDelta, -5); assert.equal(s2.relationship, 75);
  assert.equal(s2.fistingChain, 'none'); // chain reset
  const s3 = seasoned({ lust: 45, relationship: 80, fistingChain: 'ready' });
  const r3 = lust.attemptFirstFisting(s3, { negotiationDone: true, firstTime: true, builtDays: 3, arousal: 'low' });
  assert.equal(r3.ok, false); assert.equal(r3.reason, 'low-arousal-refused'); assert.equal(s3.relationship, 80);
});

test('skyrocket (b) giant toy: pass with matched zone/size/rhythm/spot/toy; +1 on future matched acts', () => {
  const island = lust.createIsland();
  const s = seasoned({ lust: 50, relationship: 60 });
  const r = lust.attemptGiantToy(s, {
    zoneDiscovered: true, zoneMatched: true, sizeClass: 'medium', herSizeClass: 'medium',
    rhythmMaintained: true, spotFound: true, toyOwned: true, arousal: 'high',
  }, island);
  assert.equal(r.ok, true);
  assert.equal(r.memoryBonus, 8);
  assert.equal(s.lust, 64); // 50 + 6 + 8, completes Awakened -> Frenzy
  assert.equal(s.flags.spot_found, true);
  assert.equal(lust.matchedActBonus(s, { zoneMatched: true }), 1);
  assert.equal(lust.matchedActBonus(s, { zoneMatched: false }), 0);
});

test('skyrocket (b) failures: wrong zone -3, wrong size -5, low arousal refused +0', () => {
  const base = { zoneDiscovered: true, zoneMatched: true, sizeClass: 'medium', herSizeClass: 'medium', rhythmMaintained: true, spotFound: true, toyOwned: true, arousal: 'high' };
  const s1 = seasoned({ lust: 50, relationship: 60 });
  assert.equal(lust.attemptGiantToy(s1, { ...base, zoneMatched: false }).trustDelta, -3);
  assert.equal(s1.relationship, 57);
  const s2 = seasoned({ lust: 50, relationship: 60 });
  assert.equal(lust.attemptGiantToy(s2, { ...base, sizeClass: 'large' }).trustDelta, -5);
  assert.equal(s2.relationship, 55);
  const s3 = seasoned({ lust: 50, relationship: 60 });
  const r3 = lust.attemptGiantToy(s3, { ...base, arousal: 'low' });
  assert.equal(r3.ok, false); assert.equal(r3.gain, 0); assert.equal(s3.relationship, 60);
  // A failed attempt does not consume the once-ever flag.
  assert.equal(s1.skyrocketsUsedEver.includes('giant_toy'), false);
});

test('skyrocket (c) belly bulge: largest bonus, permanent token, baseline warmth +1', () => {
  const island = lust.createIsland();
  const s = seasoned({ lust: 70, relationship: 80 });
  const r = lust.attemptBellyBulge(s, {
    deepZone: true, arousal: 'full', herReaction: true,
    displacementEvent: { displacement: 1.4, area: 'belly', frame: 212 },
  }, island);
  assert.equal(r.ok, true);
  assert.equal(r.memoryBonus, 12);
  assert.equal(s.lust, 88); // 70 + 6 + 12, completes Frenzy -> Insatiable, one stage only
  assert.equal(s.flags.belly_bulge, true);
  assert.equal(s.baselineWarmth, 1);
  assert.equal(lust.matchedActBonus(s, { deepZone: true }), 1);
});

test('skyrocket (c) failures: low arousal refused, wrong zone +0, no event no fire', () => {
  const s = seasoned({ lust: 70, relationship: 80 });
  assert.equal(lust.attemptBellyBulge(s, { deepZone: true, arousal: 'low', herReaction: true, displacementEvent: { displacement: 1.4, area: 'belly', frame: 1 } }).ok, false);
  assert.equal(lust.attemptBellyBulge(s, { deepZone: false, arousal: 'full', herReaction: true, displacementEvent: { displacement: 1.4, area: 'belly', frame: 1 } }).reason, 'wrong-zone');
  assert.equal(lust.attemptBellyBulge(s, { deepZone: true, arousal: 'full', herReaction: true }).reason, 'no-measured-displacement-event');
  assert.equal(s.lust, 70);
});

test('rarity: once per character ever, once per stage, once island-wide per day', () => {
  const island = lust.createIsland();
  const ctx = { zoneDiscovered: true, zoneMatched: true, sizeClass: 'medium', herSizeClass: 'medium', rhythmMaintained: true, spotFound: true, toyOwned: true, arousal: 'high' };
  const s = seasoned({ lust: 50, relationship: 60 });
  assert.equal(lust.attemptGiantToy(s, ctx, island).ok, true);
  // Same kind again: once per character ever.
  const s2 = seasoned({ lust: 50, relationship: 60 });
  s2.skyrocketsUsedEver = ['giant_toy'];
  assert.equal(lust.attemptGiantToy(s2, ctx, island).reason, 'already-used-ever');
  // A different kind on the same island day: once island-wide per day.
  const s3 = seasoned({ lust: 45, relationship: 80, fistingChain: 'ready' });
  assert.equal(lust.attemptFirstFisting(s3, { negotiationDone: true, firstTime: true, builtDays: 3, arousal: 'high' }, island).reason, 'island-skyrocket-already-today');
  // A different kind in the same stage: max one per character per stage.
  const s4 = seasoned({ lust: 50, relationship: 80, fistingChain: 'ready', skyrocketStagesUsed: { giant_toy: 'Awakened' } });
  assert.equal(lust.attemptFirstFisting(s4, { negotiationDone: true, firstTime: true, builtDays: 3, arousal: 'high' }).reason, 'skyrocket-already-used-this-stage');
});

test('aftercare: completing banks the moment, skipping costs trust', () => {
  const s = seasoned({ lust: 45, relationship: 80, fistingChain: 'ready', aftercareRequired: true });
  assert.equal(lust.completeAftercare(s).ok, true);
  assert.equal(s.aftercareRequired, false);
  const s2 = seasoned({ lust: 45, relationship: 80, aftercareRequired: true });
  const r = lust.skipAftercare(s2);
  assert.equal(r.trustDelta, -5);
  assert.equal(s2.relationship, 75);
});

test('memory tokens are capped at the last 5 and never decay', () => {
  const s = state({ lust: 45 });
  for (let i = 0; i < 7; i++) lust.refuse(s, 'req-' + i, 'test');
  assert.equal(s.tokens.length, 5);
  lust.advanceDay(s);
  assert.equal(s.tokens.length, 5); // decay touches the number only
});

test('progressive reveal: nothing at Unaware, hint at Curious, name at Awakened, bar at Frenzy, number at Insatiable', () => {
  assert.deepEqual(lust.whatPlayerSees(state({ lust: 5 })), { hint: null, stageName: null, meterBar: false, number: null });
  assert.equal(lust.whatPlayerSees(state({ lust: 25 })).hint, 'She seems restless lately.');
  assert.equal(lust.whatPlayerSees(state({ lust: 45 })).stageName, 'Awakened');
  assert.equal(lust.whatPlayerSees(state({ lust: 70 })).meterBar, true);
  assert.equal(lust.whatPlayerSees(state({ lust: 91 })).number, 91);
});

test('source honesty: no majority default anywhere in the new lust modules', () => {
  for (const f of ['lust-engine-v2.js', 'preferences.js', 'ds-system.js', 'belly-bulge-hook.js', 'scene-builder.js']) {
    const src = readFileSync(join(ROOT, 'modules', f), 'utf8');
    assert.ok(!/\bmost\b/i.test(src), f + ' must never use a majority word as a default');
  }
});
