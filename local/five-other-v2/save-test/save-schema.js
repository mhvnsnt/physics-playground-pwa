// Save/load schema for the character-wheel roster.
// Storage contract: IndexedDB in the browser, localStorage fallback.
// In Node this file uses a small in-memory store with the same API
// (getItem/setItem/removeItem) so the round-trip can be tested here;
// the browser implementation must use the same JSON shape, not a
// different one. Versioned: schema "physique-lab.save/1".
// Roster entry: id, model, position [x,y,z], pose, needs {0-100},
// activity, relationships {otherId: score}, profile {stiffness, damping}.
const SCHEMA = 'physique-lab.save/1';

function makeStore() {
  const m = new Map();
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, v),
    removeItem: (k) => m.delete(k),
  };
}
function validateRoster(roster) {
  if (!roster || roster.schema !== SCHEMA) throw new Error('bad schema');
  for (const c of roster.characters) {
    if (!c.id || !c.model) throw new Error('character missing id/model');
    if (!Array.isArray(c.position) || c.position.length !== 3) throw new Error('bad position for ' + c.id);
    for (const k of ['hunger', 'energy', 'social']) {
      const v = c.needs[k];
      if (typeof v !== 'number' || v < 0 || v > 100) throw new Error('need out of range: ' + c.id + '.' + k);
    }
  }
  return true;
}
function saveRoster(store, roster) {
  validateRoster(roster);
  store.setItem('physique-lab.roster', JSON.stringify(roster));
}
function loadRoster(store) {
  const raw = store.getItem('physique-lab.roster');
  if (!raw) return null;
  const roster = JSON.parse(raw);
  validateRoster(roster);
  return roster;
}
function exampleRoster() {
  return {
    schema: SCHEMA, savedAt: '2026-11-02T00:00:00Z', activeCharacter: 'kiriko',
    characters: [
      { id: 'kiriko', model: 'Kiriko (original)', position: [0, 0, 0], pose: 'idle',
        needs: { hunger: 70, energy: 80, social: 50 }, activity: 'idle',
        relationships: { adri: 10 }, profile: { stiffness: 60, damping: 1.4 } },
      { id: 'adri', model: 'Adri', position: [3, 0, 2], pose: 'walk',
        needs: { hunger: 40, energy: 60, social: 80 }, activity: 'walk-to-chair',
        relationships: { kiriko: 10 }, profile: { stiffness: 60, damping: 1.4 } },
    ],
  };
}
module.exports = { SCHEMA, makeStore, validateRoster, saveRoster, loadRoster, exampleRoster };
