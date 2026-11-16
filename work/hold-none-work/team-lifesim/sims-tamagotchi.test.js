'use strict';
const assert = require('node:assert');
const S = require('./sims-tamagotchi.js');
const { SmartObjectWorld } = require('../tools/smart-objects.js');

let passed = 0;
function check(name, fn) { fn(); passed++; console.log(`ok - ${name}`); }

check('person sim needs an adult flag', () => {
  assert.throws(() => S.makeSim({ id: 'a', name: 'Ana' }), /adultsOnly/);
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  assert.strictEqual(sim.needs.hunger, 80);
});

check('tick decays like clock-needs and crosses midnight to a new day', () => {
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  sim.hour = 23;
  S.tickSim(sim, 2);
  assert.strictEqual(sim.hour, 1);
  assert.strictEqual(sim.day, 2);
  // hunger fell 3 per hour for 2 hours: 80 -> 74
  assert.strictEqual(sim.needs.hunger, 74);
});

check('schedule wins, critical need beats schedule', () => {
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  sim.hour = 8; // morning block -> eat
  assert.strictEqual(S.chooseAction(sim).action, 'eat');
  sim.needs.social = 10; // critical, beats the morning block
  assert.strictEqual(S.chooseAction(sim).action, 'talk');
});

check('care restores the right need and never passes 100', () => {
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  sim.needs.hunger = 95;
  const r = S.doCare(sim, 'eat');
  assert.strictEqual(r.ok, true);
  assert.strictEqual(sim.needs.hunger, 100);
  assert.strictEqual(S.doCare(sim, 'dance').ok, false);
});

check('care with a Smart Object claims and releases the slot', () => {
  const world = new SmartObjectWorld();
  world.addSlot({ id: 'chair1', tags: ['chair'], pos: [0, 0, 0] });
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  sim.needs.fun = 50;
  const r = S.doCare(sim, 'play', world, [0, 0, 0]);
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.slotId, 'chair1');
  assert.strictEqual(world.slots.get('chair1').claimedBy, null, 'slot released after use');
  assert.strictEqual(sim.needs.fun, 70);
});

check('care fails cleanly when no chair is free', () => {
  const world = new SmartObjectWorld();
  world.addSlot({ id: 'chair1', tags: ['chair'], pos: [0, 0, 0] });
  world.claim('chair1', 'someone-else');
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  assert.strictEqual(S.doCare(sim, 'eat', world, [0, 0, 0]).ok, false);
});

check('bonds rank up at 10 points and can be ended', () => {
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  assert.deepStrictEqual(S.addBond(sim, 'bo', 25), { points: 25, rank: 2 });
  assert.strictEqual(S.endBond(sim, 'bo').ok, true);
  assert.strictEqual(S.endBond(sim, 'bo').ok, false);
});

check('companion grows with good care, one stage at a time', () => {
  const pet = S.makeCompanion({ id: 'p1', name: 'Pip' });
  assert.strictEqual(pet.stage, 'baby');
  // 3 well-cared days: care score 30 -> child, not teen (one stage max per day)
  S.companionDay(pet, ['eat', 'play', 'talk']);
  S.companionDay(pet, ['eat', 'play', 'talk']);
  const after = S.companionDay(pet, ['eat', 'play', 'talk']);
  assert.strictEqual(after.careScore, 30);
  assert.strictEqual(after.stage, 'child');
});

check('neglected companion days lower the care score', () => {
  const pet = S.makeCompanion({ id: 'p1', name: 'Pip' });
  pet.needs = { hunger: 10, energy: 10, hygiene: 10, fun: 10, social: 10 };
  pet.careScore = 10;
  const after = S.companionDay(pet, []);
  assert.ok(after.mood < 30);
  assert.strictEqual(after.careScore, 5);
});

check('Yarn run reports variables, host maps them to needs once', () => {
  const script = [
    'title: Start', '---',
    'Hello there.',
    '<<set $talked = true>>',
    '<<jump ChatEnd>>', '===',
    'title: ChatEnd', '---',
    'Good talking to you.', '===',
  ].join('\n');
  const run = S.runYarn(script);
  assert.ok(run.shown.includes('Hello there.'));
  assert.strictEqual(run.varChanges.talked, 'true');
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  sim.needs.social = 50;
  const applied = S.applyYarnToSim(sim, run.varChanges);
  assert.strictEqual(applied.length, 1);
  assert.strictEqual(sim.needs.social, 65);
  // A variable that is not a need mapping is ignored, not crashed on.
  assert.deepStrictEqual(S.applyYarnToSim(sim, { favouriteColour: 'blue' }), []);
});

check('save and load round-trip keeps needs and bonds', () => {
  const sim = S.makeSim({ id: 'a', name: 'Ana', adultsOnly: true });
  S.addBond(sim, 'bo', 20);
  const back = S.loadSim(S.saveSim(sim));
  assert.strictEqual(back.needs.hunger, 80);
  assert.strictEqual(back.bonds.bo.rank, 2);
  assert.throws(() => S.loadSim('{"version": 99}'), /unknown save/);
});

check('mood is the average of the needs', () => {
  assert.strictEqual(S.moodFrom({ hunger: 100, energy: 100, hygiene: 100, fun: 100, social: 0 }), 80);
});

console.log(`\nsims-tamagotchi tests: ${passed} passed, 0 failed`);
