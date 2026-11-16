// Tests for idle_selector.mjs — run: node --test idle_selector.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { selectIdle, stageLayers, loadExpressionMap } from './idle_selector.mjs';

test('expression map: all five stages present, Unaware is neutral', () => {
  const map = loadExpressionMap();
  assert.deepEqual(Object.keys(map.stages).sort(), ['Awakened', 'Curious', 'Frenzy', 'Insatiable', 'Unaware']);
  assert.deepEqual(map.stages.Unaware.arkit, {});
  assert.ok(map.stages.Insatiable.arkit.jawOpen > map.stages.Awakened.arkit.jawOpen);
  // No dead channels are ever driven (cheekPuff / noseSneer read 0.0 everywhere).
  for (const s of Object.values(map.stages)) {
    assert.ok(!('cheekPuff' in s.arkit), 'dead channel cheekPuff must not be driven');
    assert.ok(!('noseSneerLeft' in s.arkit) && !('noseSneerRight' in s.arkit), 'dead channel noseSneer must not be driven');
  }
});

test('selectIdle: Qhala has a live clip — LIVE, no retarget needed for idle', () => {
  const r = selectIdle('Qhala', 'Awakened');
  assert.equal(r.ok, true);
  assert.equal(r.source, 'LIVE');
  assert.match(r.idleClip, /QHala_AUTHORED_LIFE/);
  assert.equal(r.expression.arkit.browInnerUp, 0.35);
});

test('selectIdle: Kiriko has no live clip — RETARGET_OWED with her own bone map plan', () => {
  const r = selectIdle('Kiriko', 'Unaware');
  assert.equal(r.source, 'RETARGET_OWED');
  assert.match(r.plan, /Genesis\/Rigify/);
  assert.equal(r.idleClip, null);
});

test('selectIdle: Adri keeps her root-bob live clip as the base layer', () => {
  const r = selectIdle('Adri', 'Curious');
  assert.equal(r.source, 'LIVE');
  assert.match(r.idleClip, /AUTHORED_idle_60/);
  assert.match(r.plan, /arms\/upper-body\/breathing layer/);
});

test('selectIdle: Daldri has no live clip — RETARGET_OWED, 1,046-bone map', () => {
  const r = selectIdle('Daldri', 'Frenzy');
  assert.equal(r.source, 'RETARGET_OWED');
  assert.match(r.plan, /1,046-bone/);
});

test('selectIdle: Jessy prop-only actions do not count as character life', () => {
  const r = selectIdle('Jessy 2.0', 'Unaware');
  assert.equal(r.source, 'RETARGET_OWED');
  assert.match(r.plan, /Rigify map/);
});

test('selectIdle: unknown character / unknown stage are reported, not faked', () => {
  const r = selectIdle('Nobody Here', 'Unaware');
  assert.equal(r.source, 'OWED');
  assert.equal(r.idleClip, null);
  assert.equal(selectIdle('Qhala', 'Asleep').ok, false);
});

test('stageLayers: Frenzy breathes faster than Unaware; Insatiable is the fullest', () => {
  const u = stageLayers('Unaware');
  const f = stageLayers('Frenzy');
  const i = stageLayers('Insatiable');
  assert.equal(u.ok, true);
  assert.match(u.breathPerMin, /12-16/);
  assert.match(f.breathPerMin, /20-28/);
  assert.match(i.jiggle, /^max/);
  assert.equal(stageLayers('Nope').ok, false);
});

test('selectIdle: inventory numbers come from the measured characters.json', () => {
  const r = selectIdle('Qhala', 'Unaware');
  assert.equal(r.inventory.bytes, 3531852);
  assert.equal(r.inventory.animations, 0);
});
