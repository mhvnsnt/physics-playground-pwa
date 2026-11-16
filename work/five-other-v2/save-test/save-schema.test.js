// Run: node save-schema.test.js
const assert = require('assert');
const { makeStore, saveRoster, loadRoster, exampleRoster, validateRoster } = require('./save-schema.js');
const store = makeStore();
const roster = exampleRoster();
saveRoster(store, roster);
const loaded = loadRoster(store);
assert.deepStrictEqual(loaded, roster);
console.log('PASS save/load round-trip, characters=' + loaded.characters.length + ' active=' + loaded.activeCharacter);
// Invalid roster must be rejected, not silently saved.
const bad = exampleRoster(); bad.characters[0].needs.hunger = 150;
let rejected = false;
try { saveRoster(store, bad); } catch (e) { rejected = true; console.log('PASS invalid roster rejected: ' + e.message); }
assert(rejected, 'invalid roster was not rejected');
console.log('ALL SAVE TESTS PASSED');
