import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url);
const F = req('../lab/core/fight-ai.js'), M = req('../lab/core/moveset.js');
const moves = M.load(JSON.parse(readFileSync('content/movesets/sample-brawler.json', 'utf8'))).moves;
test('a match finishes with a result and damage dealt', () => {
  const m = new F.Match({ moves, seed: 3 }).run();
  assert.ok(m.over && ['A', 'B', 'draw'].includes(m.winner));
  assert.ok(m.a.stats.attacks + m.b.stats.attacks > 0);
  assert.ok(m.a.hp < 100 || m.b.hp < 100);
});
test('deterministic for a seed', () => {
  const a = new F.Match({ moves, seed: 42 }).run(), b = new F.Match({ moves, seed: 42 }).run();
  assert.equal(a.frame, b.frame); assert.equal(a.winner, b.winner); assert.equal(a.a.hp, b.a.hp);
});
test('fighters stay on stage and never overlap', () => {
  const m = new F.Match({ moves, seed: 9, styleA: 'aggressive', styleB: 'aggressive' });
  while (!m.over) { m.step(); assert.ok(m.b.x - m.a.x >= 0.349 && Math.abs(m.a.x) <= 3.2 && Math.abs(m.b.x) <= 3.2); }
});
test('harness: defensive blocks more than aggressive; totals add up', () => {
  const r = F.batch(moves, 'aggressive', 'defensive', 40, 1);
  assert.equal(r.A + r.B + r.draw, 40);
  assert.ok(r.blockedA > r.blockedB, JSON.stringify(r));
});
