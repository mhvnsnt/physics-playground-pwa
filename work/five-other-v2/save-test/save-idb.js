// Browser IndexedDB implementation of physique-lab.save/1.
// Same JSON shape as save-schema.js (Node/in-memory version) — the shape
// must NOT change between stores, or old saves stop loading.
// API: openSaveDb(), saveRosterIdb(db, roster), loadRosterIdb(db),
// plus a localStorage fallback (saveRosterFallback / loadRosterFallback)
// for browsers where IndexedDB is unavailable. Validation is the same
// rule set as the Node version: schema must be "physique-lab.save/1",
// every character needs id + model + a 3-number position, and the needs
// hunger/energy/social must be numbers in 0..100. Invalid rosters are
// rejected, never written in a half-broken state.
(function (root) {
  var SCHEMA = 'physique-lab.save/1';
  var DB_NAME = 'physique-lab';
  var STORE = 'roster';
  var KEY = 'physique-lab.roster';

  function validateRoster(roster) {
    if (!roster || roster.schema !== SCHEMA) throw new Error('bad schema');
    if (!Array.isArray(roster.characters)) throw new Error('no characters');
    for (var i = 0; i < roster.characters.length; i++) {
      var c = roster.characters[i];
      if (!c.id || !c.model) throw new Error('character missing id/model');
      if (!Array.isArray(c.position) || c.position.length !== 3) throw new Error('bad position for ' + c.id);
      var needs = c.needs || {};
      var k;
      for (var j = 0; j < ['hunger', 'energy', 'social'].length; j++) {
        k = ['hunger', 'energy', 'social'][j];
        var v = needs[k];
        if (typeof v !== 'number' || v < 0 || v > 100) throw new Error('need out of range: ' + c.id + '.' + k);
      }
    }
    return true;
  }

  function openSaveDb() {
    return new Promise(function (resolve, reject) {
      if (!root.indexedDB) { reject(new Error('indexedDB unavailable')); return; }
      var req = root.indexedDB.open(DB_NAME, 1);
      req.onupgradeneeded = function () {
        if (!req.result.objectStoreNames.contains(STORE)) req.result.createObjectStore(STORE);
      };
      req.onsuccess = function () { resolve(req.result); };
      req.onerror = function () { reject(req.error); };
    });
  }
  function idbPut(db, value) {
    return new Promise(function (resolve, reject) {
      var tx = db.transaction(STORE, 'readwrite');
      tx.objectStore(STORE).put(value, KEY);
      tx.oncomplete = resolve; tx.onerror = function () { reject(tx.error); };
    });
  }
  function idbGet(db) {
    return new Promise(function (resolve, reject) {
      var tx = db.transaction(STORE, 'readonly');
      var req = tx.objectStore(STORE).get(KEY);
      req.onsuccess = function () { resolve(req.result === undefined ? null : req.result); };
      req.onerror = function () { reject(req.error); };
    });
  }
  function saveRosterIdb(db, roster) {
    validateRoster(roster);
    return idbPut(db, JSON.parse(JSON.stringify(roster)));
  }
  function loadRosterIdb(db) {
    return idbGet(db).then(function (roster) {
      if (!roster) return null;
      validateRoster(roster);
      return roster;
    });
  }
  function saveRosterFallback(store, roster) {
    validateRoster(roster);
    store.setItem(KEY, JSON.stringify(roster));
  }
  function loadRosterFallback(store) {
    var raw = store.getItem(KEY);
    if (!raw) return null;
    var roster = JSON.parse(raw);
    validateRoster(roster);
    return roster;
  }

  var api = {
    SCHEMA: SCHEMA, validateRoster: validateRoster,
    openSaveDb: openSaveDb, saveRosterIdb: saveRosterIdb, loadRosterIdb: loadRosterIdb,
    saveRosterFallback: saveRosterFallback, loadRosterFallback: loadRosterFallback,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.PhysiqueSaveIdb = api;
})(typeof window !== 'undefined' ? window : globalThis);
