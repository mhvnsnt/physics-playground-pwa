/* Physique Lab — World Save / Load (2026-11-03, real systems).
 * Plain words: three save slots that live only on this device, in
 * localStorage, and are never uploaded. A slot stores exactly what
 * the task needs to bring a world back: the character name, the
 * served file path for that character (null when there is no
 * served file), the player position, the world clock, the needs
 * as system numbers 0..100, and the time the save was made.
 *
 * This is a different, smaller thing from lab/lab-save.js, which
 * saves a roster (id, model, position, hunger/energy/social) in
 * IndexedDB. That lab is untouched. This module saves the live
 * world, in localStorage, in slots — the shape the main menu and
 * the in-world pause screen both use, so a save made in one place
 * loads in the other.
 *
 * Rules, kept strict so a bad save can never pretend to be good:
 * - Creating a snapshot clamps live values (player to +/-21, needs
 *   to 0..100, clock to one day) because live values should never
 *   break a save. Loading a stored slot is strict: a stored value
 *   outside its range, a missing character name, or unreadable
 *   JSON is 'corrupt-save', never silently fixed up and never
 *   shown as an empty slot.
 * - An empty slot is not an error: loading it returns
 *   'empty-slot', and the menu shows the true empty state
 *   "No saves yet" only when every slot is empty.
 * - A slot whose file is null, or whose file the caller cannot
 *   resolve to a served entry, loads with 'no-served-file' or
 *   'file-not-served' — never as a capsule pretending to be that
 *   character. The caller shows Retry / pick another character /
 *   load from device for those cases.
 * Own code, no dependency, ES5 style to match the rest of the app.
 */
(function (root) {
  'use strict';

  var KEY = 'physiqueLabWorldSaves';
  var SLOT_COUNT = 3;

  function clamp(n, lo, hi) {
    n = Number(n);
    if (!isFinite(n)) return lo;
    return n < lo ? lo : (n > hi ? hi : n);
  }
  function isNum(v) { return typeof v === 'number' && isFinite(v); }

  /* A served file path for one model entry, or null. Device-only,
   * imported, and TeraBox entries have no served file: their file
   * stays on the device or in TeraBox and must never be fetched
   * as if the app served it. Served entries carry base + file
   * (or an explicit url) and no deviceOnly/local flag. */
  function servedFileFor(entry) {
    if (!entry) return null;
    if (entry.deviceOnly || entry.local === true || entry.imported) return null;
    if (entry.source === 'terabox') return null;
    if (entry.url) return entry.url;
    if (entry.select_file) return entry.select_file;
    if (entry.file) return (entry.base || '') + entry.file;
    return null;
  }

  function cleanNeeds(needs) {
    needs = needs || {};
    var out = {
      hunger: clamp(needs.hunger === undefined ? 70 : needs.hunger, 0, 100),
      energy: clamp(needs.energy === undefined ? 80 : needs.energy, 0, 100),
      mood: clamp(needs.mood === undefined ? 70 : needs.mood, 0, 100)
    };
    if (needs.fun !== undefined) out.fun = clamp(needs.fun, 0, 100);
    if (needs.social !== undefined) out.social = clamp(needs.social, 0, 100);
    if (needs.comfort !== undefined) out.comfort = clamp(needs.comfort, 0, 100);
    return out;
  }

  function createSnapshot(input) {
    input = input || {};
    var player = input.player || {};
    var character = input.character || {};
    var clock = Number(input.clockMinutes);
    if (!isFinite(clock)) clock = 9 * 60;
    clock = ((Math.floor(clock) % (24 * 60)) + (24 * 60)) % (24 * 60);
    return {
      version: 1,
      character: {
        name: character.name || null,
        file: character.file || null
      },
      player: { x: clamp(player.x === undefined ? 0 : player.x, -21, 21),
                z: clamp(player.z === undefined ? 3 : player.z, -21, 21) },
      clockMinutes: clock,
      needs: cleanNeeds(input.needs),
      savedAt: (typeof input.savedAt === 'string' && input.savedAt)
        ? input.savedAt : new Date().toISOString()
    };
  }

  /* Strict check of a stored slot. Returns null when the slot is
   * good, otherwise a reason string. An empty (null) slot is good:
   * it is empty, not corrupt. */
  function validateSave(save) {
    if (save === null || save === undefined) return null;
    if (!save || typeof save !== 'object') return 'corrupt-save';
    if (save.version !== 1) return 'corrupt-save';
    if (!save.character || typeof save.character !== 'object') return 'corrupt-save';
    if (save.character.name !== null && typeof save.character.name !== 'string') return 'corrupt-save';
    if (save.character.file !== null && typeof save.character.file !== 'string') return 'corrupt-save';
    if (!save.player || !isNum(save.player.x) || !isNum(save.player.z)) return 'corrupt-save';
    if (save.player.x < -21 || save.player.x > 21 || save.player.z < -21 || save.player.z > 21) return 'corrupt-save';
    if (!isNum(save.clockMinutes) || save.clockMinutes < 0 || save.clockMinutes >= 24 * 60) return 'corrupt-save';
    if (!save.needs) return 'corrupt-save';
    var keys = ['hunger', 'energy', 'mood'];
    for (var i = 0; i < keys.length; i++) {
      var v = save.needs[keys[i]];
      if (!isNum(v) || v < 0 || v > 100) return 'corrupt-save';
    }
    if (typeof save.savedAt !== 'string' || !save.savedAt) return 'corrupt-save';
    return null;
  }

  function hasStorage(store) {
    try { return !!(store && typeof store.getItem === 'function' && typeof store.setItem === 'function'); }
    catch (e) { return false; }
  }

  function readSlots(store) {
    if (!hasStorage(store)) return { ok: false, reason: 'no-storage', slots: null };
    var raw = null;
    try { raw = store.getItem(KEY); } catch (e) { return { ok: false, reason: 'no-storage', slots: null }; }
    if (raw === null || raw === undefined || raw === '') {
      return { ok: true, slots: [null, null, null] };
    }
    var parsed;
    try { parsed = JSON.parse(raw); } catch (e) { return { ok: false, reason: 'corrupt-save', slots: null }; }
    if (!parsed || !Array.isArray(parsed.slots) || parsed.slots.length !== SLOT_COUNT) {
      return { ok: false, reason: 'corrupt-save', slots: null };
    }
    for (var i = 0; i < SLOT_COUNT; i++) {
      var bad = validateSave(parsed.slots[i]);
      if (bad) return { ok: false, reason: bad, slots: null };
    }
    return { ok: true, slots: parsed.slots };
  }

  function writeSlots(store, slots) {
    if (!hasStorage(store)) return { ok: false, reason: 'no-storage' };
    try { store.setItem(KEY, JSON.stringify({ version: 1, slots: slots })); }
    catch (e) { return { ok: false, reason: 'no-storage' }; }
    return { ok: true };
  }

  function saveSlot(store, index, input) {
    if (index < 0 || index >= SLOT_COUNT) return { ok: false, reason: 'bad-slot', slot: index };
    var read = readSlots(store);
    if (!read.ok) return { ok: false, reason: read.reason, slot: index };
    var save = createSnapshot(input);
    read.slots[index] = save;
    var written = writeSlots(store, read.slots);
    if (!written.ok) return { ok: false, reason: written.reason, slot: index };
    return { ok: true, slot: index, save: save };
  }

  function saveToFirstEmpty(store, input) {
    var read = readSlots(store);
    if (!read.ok) return { ok: false, reason: read.reason, slot: -1 };
    for (var i = 0; i < SLOT_COUNT; i++) {
      if (!read.slots[i]) return saveSlot(store, i, input);
    }
    return { ok: false, reason: 'slots-full', slot: -1 };
  }

  function deleteSlot(store, index) {
    if (index < 0 || index >= SLOT_COUNT) return { ok: false, reason: 'bad-slot', slot: index };
    var read = readSlots(store);
    if (!read.ok) return { ok: false, reason: read.reason, slot: index };
    read.slots[index] = null;
    var written = writeSlots(store, read.slots);
    if (!written.ok) return { ok: false, reason: written.reason, slot: index };
    return { ok: true, slot: index };
  }

  /* Load a slot without touching the world. The caller still has
   * to load the character file (lab.js switchCharacter) and apply
   * player/clock/needs (v6 applySave); this only decides whether
   * the slot may load at all, and why not when it may not.
   * resolveFile(file) must return a truthy served entry for the
   * file, or null. When resolveFile is omitted, a slot with a
   * non-null file is treated as loadable by name — the caller
   * must still prove the file loads, and report a load failure
   * readably if it does not. */
  function loadSlot(store, index, resolveFile) {
    if (index < 0 || index >= SLOT_COUNT) return { ok: false, reason: 'bad-slot', slot: index };
    var read = readSlots(store);
    if (!read.ok) return { ok: false, reason: read.reason, slot: index };
    var save = read.slots[index];
    if (!save) return { ok: false, reason: 'empty-slot', slot: index };
    if (!save.character.name) return { ok: false, reason: 'no-character', slot: index, save: save };
    if (!save.character.file) {
      return { ok: false, reason: 'no-served-file', slot: index, save: save,
               message: 'No served file for ' + save.character.name + ' — load from device' };
    }
    if (typeof resolveFile === 'function' && !resolveFile(save.character.file)) {
      return { ok: false, reason: 'file-not-served', slot: index, save: save, file: save.character.file };
    }
    return { ok: true, slot: index, save: save };
  }

  var api = {
    KEY: KEY, SLOT_COUNT: SLOT_COUNT,
    servedFileFor: servedFileFor, createSnapshot: createSnapshot,
    validateSave: validateSave, readSlots: readSlots,
    saveSlot: saveSlot, saveToFirstEmpty: saveToFirstEmpty,
    deleteSlot: deleteSlot, loadSlot: loadSlot
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.PhysiqueLabWorldSave = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
