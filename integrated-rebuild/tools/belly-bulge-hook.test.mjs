// Belly-bulge hook tests — STAGED ONLY. Run: node --test tools/belly-bulge-hook.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const HERE = new URL('.', import.meta.url).pathname;
const ROOT = join(HERE, '..');
function load(name) {
  const copy = join(tmpdir(), name.replace('.js', '-under-test.mjs'));
  copyFileSync(join(ROOT, 'modules', name), copy);
  return import(pathToFileURL(copy).href);
}
const hookMod = await load('belly-bulge-hook.js');
const lust = await load('lust-engine-v2.js');

function frenzyState() {
  return lust.createLustState({ id: 'qhala', day: 1, lust: 70, relationship: 80, contactDaysInStage: 3, lastInteractionDay: 1 });
}
function fire(hook, state, event, ctx, island = null) {
  return hookMod.handleDisplacementEvent(hook, state, event, ctx, lust.attemptBellyBulge, island);
}
const goodEvent = { displacement: 1.4, area: 'belly', frame: 212 };
const goodCtx = { stage: 'Frenzy', deepZone: true, arousal: 'full', herReaction: true };

test('no threshold invented: with the OWED default the hook never fires', () => {
  const hook = hookMod.createBellyBulgeHook();
  assert.equal(hook.threshold, null);
  assert.match(hook.thresholdSource, /OWED/);
  const s = frenzyState();
  const r = fire(hook, s, goodEvent, goodCtx);
  assert.equal(r.fired, false);
  assert.equal(r.reason, 'threshold-owed');
  assert.equal(s.lust, 70);
  assert.equal(s.flags.belly_bulge, undefined);
});

test('below the supplied threshold the event does not fire', () => {
  const hook = hookMod.createBellyBulgeHook({ threshold: 2.0, thresholdSource: 'deformation pass (test value)' });
  const s = frenzyState();
  const r = fire(hook, s, { displacement: 1.4, area: 'belly', frame: 212 }, goodCtx);
  assert.equal(r.fired, false);
  assert.equal(r.reason, 'below-threshold');
  assert.equal(s.lust, 70);
});

test('at/above threshold with all conditions held, the hook fires into the lust engine', () => {
  const hook = hookMod.createBellyBulgeHook({ threshold: 1.0, thresholdSource: 'deformation pass (test value)' });
  const island = lust.createIsland();
  const s = frenzyState();
  const r = fire(hook, s, goodEvent, goodCtx, island);
  assert.equal(r.fired, true);
  assert.equal(r.result.memoryBonus, 12);
  assert.equal(s.lust, 88);
  assert.equal(s.flags.belly_bulge, true);
  assert.equal(hook.eventsFired, 1);
});

test('the displacement event firing without her reaction does not count', () => {
  const hook = hookMod.createBellyBulgeHook({ threshold: 1.0 });
  const s = frenzyState();
  const r = fire(hook, s, goodEvent, { ...goodCtx, herReaction: false });
  assert.equal(r.fired, false);
  assert.equal(r.reason, 'no-visible-reaction');
});

test('wrong area, wrong zone, low arousal, or low stage: no fire', () => {
  const hook = hookMod.createBellyBulgeHook({ threshold: 1.0 });
  const s = frenzyState();
  assert.equal(fire(hook, s, { displacement: 5, area: 'chest', frame: 1 }, goodCtx).reason, 'wrong-area');
  assert.equal(fire(hook, s, goodEvent, { ...goodCtx, deepZone: false }).reason, 'wrong-zone');
  assert.equal(fire(hook, s, goodEvent, { ...goodCtx, arousal: 'low' }).reason, 'low-arousal-refused');
  assert.equal(fire(hook, s, goodEvent, { ...goodCtx, stage: 'Awakened' }).reason, 'stage-below-frenzy');
  assert.equal(s.lust, 70);
});

test('incomplete events are refused, never guessed at', () => {
  const hook = hookMod.createBellyBulgeHook({ threshold: 1.0 });
  const s = frenzyState();
  assert.equal(fire(hook, s, { area: 'belly', frame: 1 }, goodCtx).reason, 'incomplete-event');
  assert.equal(fire(hook, s, { displacement: 2, frame: 1 }, goodCtx).reason, 'incomplete-event');
  assert.equal(fire(hook, s, null, goodCtx).reason, 'incomplete-event');
});

test('with no lust engine attached the hook reports it instead of firing', () => {
  const hook = hookMod.createBellyBulgeHook({ threshold: 1.0 });
  const s = frenzyState();
  const r = hookMod.handleDisplacementEvent(hook, s, goodEvent, goodCtx, null);
  assert.equal(r.fired, false);
  assert.equal(r.reason, 'no-lust-engine-attached');
});
