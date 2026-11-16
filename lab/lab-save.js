/* Physique Lab — Save & Load lab (STAGED, wiring only).
 * Plain words: saves your setup on this device so you can load it
 * back later. It does not change any save made before, and it never
 * rewrites an old save into a new shape. If an old save does not match
 * today's shape, loading simply says no — it is left alone.
 *
 * Shape, kept exactly from the landed save work (local/five-other-v2):
 * schema "physique-lab.save/1", one roster: id, model, a 3-number
 * position, and needs hunger / energy / social from 0 to 100.
 * Storage: IndexedDB first (database "physique-lab", store "roster",
 * key "physique-lab.roster"), localStorage fallback when IndexedDB
 * is not there. Named saves use the same shape under a
 * "physique-lab.save:" + name key, so list() can find them.
 *
 * Served as a lab named "save" (title "Save & Load") because lab.js
 * lists labs by name, and also as window.PhysicsLab.save =
 * { save, load, list } so other labs can use it without opening
 * this lab's screen. PARTIAL — wiring only, not phone-tested,
 * not real-model-tested.
 */
(function (root) {
  'use strict';

  var SCHEMA = 'physique-lab.save/1';
  var DB_NAME = 'physique-lab';
  var STORE = 'roster';
  var KEY = 'physique-lab.roster';
  var NAME_PREFIX = 'physique-lab.save:';

  // Same checks as the landed schema. Bad saves are refused, never
  // half-written and never silently fixed up.
  function validateRoster(roster) {
    if (!roster || roster.schema !== SCHEMA) throw new Error('bad schema');
    if (!Array.isArray(roster.characters)) throw new Error('no characters');
    for (var i = 0; i < roster.characters.length; i++) {
      var c = roster.characters[i];
      if (!c.id || !c.model) throw new Error('character missing id/model');
      if (!Array.isArray(c.position) || c.position.length !== 3) {
        throw new Error('bad position for ' + c.id);
      }
      var needs = c.needs || {};
      var keys = ['hunger', 'energy', 'social'];
      for (var j = 0; j < keys.length; j++) {
        var v = needs[keys[j]];
        if (typeof v !== 'number' || v < 0 || v > 100) {
          throw new Error('need out of range: ' + c.id + '.' + keys[j]);
        }
      }
    }
    return true;
  }

  function copy(roster) { return JSON.parse(JSON.stringify(roster)); }

  // localStorage-style fallback. `store` only needs getItem/setItem/
  // removeItem (localStorage itself, or a test store).
  function saveFallback(store, name, roster) {
    validateRoster(roster);
    store.setItem(name ? NAME_PREFIX + name : KEY, JSON.stringify(copy(roster)));
  }
  function loadFallback(store, name) {
    var raw = store.getItem(name ? NAME_PREFIX + name : KEY);
    if (!raw) return null;
    var roster = JSON.parse(raw);
    validateRoster(roster);
    return roster;
  }
  function listFallback(store) {
    var names = [];
    if (store.getItem(KEY)) names.push('(default)');
    if (typeof store.length === 'number' && typeof store.key === 'function') {
      for (var i = 0; i < store.length; i++) {
        var k = store.key(i);
        if (k && k.indexOf(NAME_PREFIX) === 0) names.push(k.slice(NAME_PREFIX.length));
      }
    }
    return names;
  }

  function openDb() {
    return new Promise(function (resolve, reject) {
      if (!root.indexedDB) { reject(new Error('indexedDB unavailable')); return; }
      var req = root.indexedDB.open(DB_NAME, 1);
      req.onupgradeneeded = function () {
        if (!req.result.objectStoreNames.contains(STORE)) {
          req.result.createObjectStore(STORE);
        }
      };
      req.onsuccess = function () { resolve(req.result); };
      req.onerror = function () { reject(req.error); };
    });
  }
  function idbPut(db, key, value) {
    return new Promise(function (resolve, reject) {
      var tx = db.transaction(STORE, 'readwrite');
      tx.objectStore(STORE).put(value, key);
      tx.oncomplete = resolve;
      tx.onerror = function () { reject(tx.error); };
    });
  }
  function idbGet(db, key) {
    return new Promise(function (resolve, reject) {
      var tx = db.transaction(STORE, 'readonly');
      var req = tx.objectStore(STORE).get(key);
      req.onsuccess = function () { resolve(req.result === undefined ? null : req.result); };
      req.onerror = function () { reject(req.error); };
    });
  }
  function idbKeys(db) {
    return new Promise(function (resolve, reject) {
      var tx = db.transaction(STORE, 'readonly');
      var req = tx.objectStore(STORE).getAllKeys();
      req.onsuccess = function () { resolve(req.result || []); };
      req.onerror = function () { reject(req.error); };
    });
  }

  // Public shape: save(roster) or save(name, roster); load() or
  // load(name); list() returns saved names. All return Promises.
  // No auto-migration: a save with another schema is refused as-is.
  var api = {
    SCHEMA: SCHEMA,
    validate: validateRoster,
    save: function (name, roster) {
      if (roster === undefined) { roster = name; name = null; }
      validateRoster(roster);
      var key = name ? NAME_PREFIX + name : KEY;
      var value = copy(roster);
      return openDb().then(function (db) { return idbPut(db, key, value); })
        .catch(function () {
          if (!root.localStorage) throw new Error('no storage available');
          saveFallback(root.localStorage, name, roster);
        });
    },
    load: function (name) {
      var key = name ? NAME_PREFIX + name : KEY;
      return openDb().then(function (db) { return idbGet(db, key); })
        .then(function (roster) {
          if (!roster) return null;
          validateRoster(roster);
          return roster;
        })
        .catch(function () {
          if (!root.localStorage) return null;
          try { return Promise.resolve(loadFallback(root.localStorage, name)); }
          catch (err) { return Promise.reject(err); }
        });
    },
    list: function () {
      return openDb().then(function (db) { return idbKeys(db); })
        .then(function (keys) {
          var names = [];
          keys.forEach(function (k) {
            if (k === KEY) names.push('(default)');
            else if (String(k).indexOf(NAME_PREFIX) === 0) {
              names.push(String(k).slice(NAME_PREFIX.length));
            }
          });
          return names;
        })
        .catch(function () {
          if (!root.localStorage) return [];
          return listFallback(root.localStorage);
        });
    },
    // Fallback helpers, exposed so they can be tested without a browser.
    saveFallback: saveFallback,
    loadFallback: loadFallback,
    listFallback: listFallback
  };

  if (typeof window !== 'undefined' && window.PhysicsLab) {
    var Lab = window.PhysicsLab;
    Lab.save = api;
    Lab.labs = Lab.labs || {};
    Lab.labs.save = {
      title: 'Save & Load',
      hint: 'Save this setup on this device, load it back later. Old saves are never rewritten.',
      enter: function (ctx) { if (ctx && ctx.setHint) ctx.setHint(this.hint); },
      exit: function () {},
      update: function () {},
      buildControls: function (el, ctx) {
        if (!Lab.ui) return;
        Lab.ui.note(el, 'Save & Load — wiring only, not phone-tested yet.');
        Lab.ui.note(el, 'Saves use shape physique-lab.save/1. A save that does not match is left alone, never converted.');
        Lab.ui.button(el, 'List saves', function () {
          api.list().then(function (names) {
            if (ctx && ctx.toast) {
              ctx.toast(names.length ? 'Saved: ' + names.join(', ') : 'No saves yet');
            }
          });
        });
      }
    };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.PhysicsLabSave = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
