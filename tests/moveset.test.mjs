import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const M = createRequire(import.meta.url)('../lab/core/moveset.js');
const set = M.load(JSON.parse(readFileSync('content/movesets/sample-brawler.json', 'utf8')));
test('loads frame and seconds based moves', () => {
  assert.equal(set.moves.length, 4);
  const grab = set.moves.find(m => m.id === 'grab');
  assert.deepEqual([grab.startup, grab.active, grab.recovery], [12, 3, 36]);
});
test('phases and advantage', () => {
  const jab = set.moves.find(m => m.id === 'jab');
  assert.equal(M.phaseAt(jab, 9), 'startup'); assert.equal(M.phaseAt(jab, 10), 'active');
  assert.equal(M.phaseAt(jab, 13), 'recovery'); assert.equal(M.phaseAt(jab, 24), 'done');
  assert.equal(M.advantage(jab, false), 5); assert.equal(M.advantage(jab, true), 0);
});
test('ignores non-move keys (meta fields)', () => {
  assert.equal(M.load({ a: { startup: 0.1 }, total_moves: 3, note: 'x' }).moves.length, 1);
});
