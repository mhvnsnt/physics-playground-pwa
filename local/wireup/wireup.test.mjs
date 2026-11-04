// Wireup test — staged Touch & Poke claim rule + Rapier bridge default.
// Plain words: checks that a poke only claims a touch near a dot,
// that a pinch (two fingers) never claims, and that the Rapier
// helper starts switched OFF. Run with: node wireup.test.mjs
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';

const require = createRequire(import.meta.url);
const touch = require('./lab/lab-touch.js');
const bridgeMod = require('./lab/lab-rapier-bridge.js');
const save = require('./lab/lab-save.js');

const dots = [{ x: 100, y: 60 }, { x: 200, y: 60 }, { x: 300, y: 60 }];

// 1. Exactly 42 px away from a dot claims.
assert.equal(touch.shouldClaim(142, 60, dots), true, '42px must claim');
assert.equal(touch.shouldClaim(100, 102, dots), true, '42px vertical must claim');
// 2. 43 px away does not claim.
assert.equal(touch.shouldClaim(143, 60, dots), false, '43px must not claim');
assert.equal(touch.shouldClaim(100, 103, dots), false, '43px vertical must not claim');
// 3. Far away does not claim (camera keeps the touch).
assert.equal(touch.shouldClaim(0, 0, dots), false, 'far point must not claim');
assert.equal(touch.shouldClaim(150, 200, dots), false, 'far point must not claim');
// 4. No dots, no claim.
assert.equal(touch.shouldClaim(100, 60, []), false, 'no dots must not claim');
// 5. Two-pointer does not claim: first finger claims, second is refused.
const tracker = touch.createClaimTracker(() => dots);
assert.equal(tracker.down('finger-1', 100, 60), true, 'first finger near dot claims');
assert.equal(tracker.down('finger-2', 200, 60), false, 'second finger must not claim (pinch stays with camera)');
tracker.up('finger-1');
assert.equal(tracker.down('finger-2', 200, 60), true, 'after release, a finger can claim again');
// 6. Rapier bridge defaults OFF and its poke does nothing while OFF.
assert.equal(bridgeMod.rapierBridge.enabled, false, 'rapier bridge must default OFF');
assert.equal(bridgeMod.rapierBridge.poke({ x: 0.5, y: 0, z: 0 }), false, 'poke while OFF must do nothing');
// 7. Save schema is the landed one, and a bad save is refused (no migration).
assert.equal(save.SCHEMA, 'physique-lab.save/1', 'save schema must be physique-lab.save/1');
const store = new Map();
const mem = {
  getItem: (k) => (store.has(k) ? store.get(k) : null),
  setItem: (k, v) => store.set(k, v),
  removeItem: (k) => store.delete(k),
};
const good = { schema: 'physique-lab.save/1', savedAt: '2026-11-02T00:00:00Z', activeCharacter: 'kiriko', characters: [{ id: 'kiriko', model: 'Kiriko (original)', position: [0, 0, 0], pose: 'idle', needs: { hunger: 70, energy: 80, social: 50 }, activity: 'idle', relationships: {}, profile: { stiffness: 60, damping: 1.4 } }] };
save.saveFallback(mem, null, good);
assert.deepEqual(save.loadFallback(mem, null), good, 'good save must round-trip');
assert.throws(() => save.saveFallback(mem, null, { schema: 'other/9', characters: [] }), /bad schema/, 'wrong schema must be refused, not migrated');

console.log('wireup.test.mjs: ALL PASS (claim 42 yes / 43 no, two-pointer no claim, bridge OFF, save schema physique-lab.save/1)');
