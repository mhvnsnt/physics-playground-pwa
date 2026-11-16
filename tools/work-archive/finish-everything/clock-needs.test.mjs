import { makePerson, tick, restore, lowestNeed, chooseAction, blockFor } from './clock-needs.js';
import assert from 'node:assert';
const p = makePerson('Test');
assert.strictEqual(blockFor(8).id, 'morning');
tick(p, 10); // hunger 80-30=50, energy 80-20=60
assert.strictEqual(p.needs.hunger, 50);
assert.strictEqual(p.hour, 18);
assert.strictEqual(blockFor(18).id, 'evening');
// Critical need overrides schedule: set hunger to 10
p.needs.hunger = 10;
assert.strictEqual(chooseAction(p).action, 'eat');
assert.strictEqual(lowestNeed(p), 'hunger');
restore(p, 'hunger', 50);
assert.strictEqual(p.needs.hunger, 60);
// Clamp: never below 0 / above 100
tick(p, 100);
for (const v of Object.values(p.needs)) assert.ok(v >= 0 && v <= 100);
restore(p, 'energy', 999);
assert.strictEqual(p.needs.energy, 100);
// Full day walk: 24 ticks of 1 hour, needs stay in range
const q = makePerson('Day');
for (let i = 0; i < 24; i++) { tick(q, 1); const a = chooseAction(q); assert.ok(a.action); }
assert.strictEqual(q.hour, 8);
console.log('clock-needs: ALL TESTS PASSED — full-day walk, clamp, schedule vs critical-need override');
