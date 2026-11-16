'use strict';
// Tests for the Chimera mixing layer. Run: node --test chimera-lab.test.js
// These tests prove the MIXING rules behave. They do not prove any game,
// teardown, or commercial file was used — none was. See chimera-scope.md.
const test = require('node:test');
const assert = require('node:assert');
const C = require('./chimera-lab');

test('mix: town + arena + lab combines systems with no duplicates, rejects unknown worlds', () => {
  const mix = C.createMix(['town', 'arena', 'lab']);
  assert.equal(mix.ok, true);
  assert.deepEqual(mix.worlds, ['Town', 'Arena', 'Lab']);
  assert.ok(mix.systems.includes('life-sim') && mix.systems.includes('fight') && mix.systems.includes('physics'));
  assert.equal(new Set(mix.systems).size, mix.systems.length);
  assert.equal(C.createMix(['nope']).ok, false);
  assert.equal(C.createMix([]).ok, false);
  assert.equal(C.createMix(['town', 'town']).worlds.length, 1);
});

test('moveset: good data passes, duplicate ids / bad frames / negative damage fail', () => {
  const good = { moves: [
    { id: 'jab', name: 'Jab', frames: { startup: 5, active: 3, recovery: 8 }, damage: 4 },
    { id: 'kick', name: 'Kick', frames: { startup: 9, active: 4, recovery: 14 }, damage: 9 },
  ] };
  assert.equal(C.validateMoveset(good).ok, true);
  assert.equal(C.validateMoveset({ moves: [] }).ok, false);
  const dup = { moves: [good.moves[0], good.moves[0]] };
  assert.equal(C.validateMoveset(dup).ok, false);
  const bad = { moves: [{ id: 'x', name: 'X', frames: { startup: -1, active: 3, recovery: 8 }, damage: -2 }] };
  assert.equal(C.validateMoveset(bad).errors.length, 2);
});

test('rival memory: results change streak and tag, and are remembered per rival', () => {
  const mem = new C.RivalMemory();
  mem.recordResult('r1', false);
  const r = mem.recordResult('r1', false);
  assert.equal(r.losses, 2);
  assert.equal(r.streak, -2);
  assert.equal(r.tag, 'heated');
  assert.equal(mem.get('nobody'), null);
  mem.recordResult('r1', true); mem.recordResult('r1', true); mem.recordResult('r1', true);
  assert.equal(mem.get('r1').wins, 3);
});

test('factions: honour moves standing through every band, flags store per faction', () => {
  const f = new C.Factions();
  assert.equal(f.standing(), 'neutral');
  f.addHonor(10);
  assert.equal(f.standing(), 'friendly');
  f.addHonor(20);
  assert.equal(f.standing(), 'allied');
  f.setFlag('town-guard', 'helped', true);
  assert.equal(f.getFlag('town-guard', 'helped'), true);
  assert.equal(f.getFlag('other', 'helped'), undefined);
  f.addHonor(-50);
  assert.equal(f.standing(), 'hostile');
});

test('calendar: days advance, weekdays cycle, bonds rank up at 10 points per rank', () => {
  const cal = new C.Calendar();
  assert.equal(cal.weekday(), 'Mon');
  for (let i = 0; i < 6; i++) cal.advanceDay();
  assert.equal(cal.day, 7);
  assert.equal(cal.weekday(), 'Sun');
  assert.deepEqual(cal.addBond('Mia', 25), { points: 25, rank: 2 });
  assert.deepEqual(cal.addBond('Mia', 1000), { points: 100, rank: 10 });
});

test('needs: hours drain energy/hunger/mood, clamp at 0, warnings fire under 25', () => {
  const out = C.tickNeeds({ energy: 50, hunger: 50, mood: 50 }, 5);
  assert.equal(out.energy, 30);
  assert.equal(out.hunger, 20);
  assert.equal(out.mood, 40);
  assert.ok(out.warnings.includes('hungry') && !out.warnings.includes('tired'));
  const empty = C.tickNeeds({ energy: 5, hunger: 5, mood: 5 }, 10);
  assert.equal(empty.energy, 0);
  assert.equal(empty.warnings.length, 3);
});

test('creature + card gate: sliders clamp, card needs a name and adultsOnly true', () => {
  assert.deepEqual(C.createCreature({ body: 999, tail: -5 }), { body: 100, limbs: 50, tail: 0, ears: 50, bulk: 50 });
  assert.equal(C.validateCharacterCard({ name: 'Mia', adultsOnly: true, sliders: {} }).ok, true);
  assert.equal(C.validateCharacterCard({ name: 'Mia', sliders: {} }).ok, false);
  assert.equal(C.validateCharacterCard({ name: '', adultsOnly: true, sliders: {} }).ok, false);
});

test('spring: a poke settles, stays finite (same rule as the tools prototype)', () => {
  const s = new C.SpringPoint({ stiffness: 120, damping: 12 });
  s.poke(1);
  let max2 = 0;
  for (let i = 0; i < 600; i++) {
    const p = s.step(1 / 60);
    assert.ok(Number.isFinite(p));
    if (i >= 300) max2 = Math.max(max2, Math.abs(p));
  }
  assert.ok(Math.abs(s.pos) < 0.05 && max2 < 0.5);
});
