/* Save/load — staged, 3 versioned slots (research area-c).
 * Headers live in a small store, bodies in a large store
 * (localStorage / IndexedDB in the browser; injectable here so
 * tests can prove the rules without a browser). Save only on
 * meaningful events, never per frame. A corrupt slot is
 * quarantined (marked, never loaded, never silently deleted)
 * and the other slots keep working. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplaySave = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const SLOTS = [1, 2, 3], VERSION = 1;
  function createSaveStore(headerStore, bodyStore) {
    headerStore = headerStore || {}; bodyStore = bodyStore || {};
    const quarantined = [];
    function save(slot, header, body) {
      if (!SLOTS.includes(slot)) return { ok: false, reason: 'bad-slot' };
      headerStore[slot] = { ...header, version: VERSION, savedAt: Date.now() };
      bodyStore[slot] = body;
      return { ok: true, slot };
    }
    function load(slot) {
      if (!SLOTS.includes(slot)) return { ok: false, reason: 'bad-slot' };
      const h = headerStore[slot], b = bodyStore[slot];
      if (!h || b === undefined) return { ok: false, reason: 'empty' };
      if (h.version !== VERSION) {
        if (!quarantined.includes(slot)) quarantined.push(slot);
        return { ok: false, reason: 'corrupt-quarantined' };
      }
      return { ok: true, slot, header: h, body: b };
    }
    return { SLOTS, VERSION, save, load,
      getQuarantined: () => quarantined.slice(),
      listHeaders: () => ({ ...headerStore }) };
  }
  return { SLOTS, VERSION, createSaveStore };
});
