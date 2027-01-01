/* Physique Lab Main Menu v2 — FIXED 2026-11-03 (live-site failure fix).
 * Replaces the 2026-11-03 art-led menu that Jay saw on his phone as:
 * dark full-screen screens, emoji buttons, a dead bottom nav, a broken
 * avatar circle, and a Play button that never loaded anything.
 *
 * What this version does differently, in plain words:
 * - BRIGHT first paint: light background, dark text, light buttons. Never
 *   a black full-screen screen. The Character Select hero shows the real
 *   portrait picture when content/menu-portraits/<slug>.png loads, and
 *   falls back to the plain initials circle when it does not — never a
 *   broken-image icon (the <img> hides itself on error).
 * - NO emoji anywhere: every button is an inline SVG icon (our own simple
 *   shapes, 24x24, currentColor) plus a text label. A test scans this file
 *   for emoji characters and fails if any are found.
 * - Bottom nav is REAL buttons with handlers: Menu, Characters, Lab,
 *   Collection, Settings. Lab and Collection hide this overlay and switch
 *   to the real app tab underneath (the overlay must never trap you over
 *   tappable rows). A floating "Menu" button re-opens the menu.
 * - Play ACTUALLY LOADS the picked character: served favorites hide the
 *   overlay, switch to the Models tab, and click that model's row, then
 *   watch for a load failure and show a readable error with Retry — and
 *   a loaded model bridges straight into Live World v6 with her in it.
 *   A favorite that is device-only at runtime keeps the honest status
 *   card with an "Open files" path AND a "Play with <best served alive
 *   model> instead" button, so Play never dead-ends at a file picker.
 *   Missing entries get the same readable card, never a silent no-op
 *   and never presented as playable.
 * - LOOK-FIRST Character Select: tapping a card only previews her
 *   (portrait, name, status, "Tap Play to play as <name>"). Nothing
 *   loads, no tab switches, no world switches until the Play button.
 * - BOOT AUTO-LOAD: "Tap to start" enters Live World v6 AND loads the
 *   boot pick (the stored pick when one is served, else the default —
 *   Adri while her file is served) into the Models viewer in the
 *   background, so the viewport is never empty. If she cannot load,
 *   the best served model with a real moving clip (Lae'zel, then
 *   Melanie) loads instead and a status card says so.
 * - One menu system only: when this menu builds, it hides the older
 *   lab-boot.js overlays (window.__boot.hideAll) AND removes their
 *   nodes from the DOM, so two dark full-screen menus can never stack
 *   on top of each other again. lab-boot.js itself now stands down
 *   entirely when this file's script tag is on the page.
 * - Served truth is derived at runtime from window.MODELS_DATA
 *   (content/models-data.js, loaded before this file) with a fetch
 *   refresh from content/models.json — never hardcoded. A favorite is
 *   served when its models.json entry exists, deviceOnly is not true,
 *   and source is not 'terabox'. The static table below is only the
 *   fallback, derived from content/models.json on 2026-11-05.
 * - If this menu's own script fails to load, nothing here breaks the
 *   underlying app — the app underneath keeps working.
 * LIVE FIX 2026-11-05 (boot/menu/play side): single boot path, served
 * derivation, look-first select, boot auto-load. Adri's model file,
 * clips, deform and face are owned by a separate coordinator — this
 * file never hardcodes her filename; it picks up whatever file
 * models.json points at by row name.
 * Own code. Patterns only from Lyra/Common UI, Fortnite/Sims/Skyrim/GTA/
 * Koikatsu menu layouts (never their files/art/code). Private use only.
 */
(function () {
  'use strict';
  /* servedName = the exact row name in the served Models list.
   * Static fallback values below, derived from content/models.json
   * on 2026-11-05 (all nine favorites landed 2026-11-04). The
   * runtime truth is resolveFavorites() underneath, which re-derives
   * servedName/status from window.MODELS_DATA / models.json at build
   * and again when the models.json fetch returns — so if a file ever
   * leaves the repo, the menu corrects itself instead of going stale.
   * entryName = the exact name in models.json (the viewer row name).
   * slug = the portrait file, content/menu-portraits/<slug>.png.
   * Motion notes come from models.json notes + the 2026-11-05 brief:
   * Adri's 1 clip is frozen (coordinator is replacing her file);
   * Qhala has 0 real clips; Lae'zel / Melanie are the real-motion
   * served models. Never present a T-posed or frozen file as alive. */
  var FAVORITES = [
    { name: 'Adri', entryName: 'Adri', slug: 'adri', servedName: 'Adri', status: 'In the app · 1 clip (frozen — new motion coming)' },
    { name: 'Kiriko (original)', entryName: 'Kiriko', slug: 'kiriko', servedName: 'Kiriko', status: 'In the app · still pose (0 anims)' },
    /* PLAY FIX 2026-11-07: Pond was served (Pond.glb in models.json)
     * but missing from this list, so menu Play could never play
     * her — the pick fell back to a stale favorite. */
    { name: 'Pond', entryName: 'Pond', slug: 'pond', servedName: 'Pond', status: 'In the app' },
    { name: 'Qhala', entryName: 'Qhala', slug: 'qhala', servedName: 'Qhala', status: 'In the app · 0 real clips (T-pose only)' },
    { name: 'Daldri', entryName: 'Daldri', slug: 'daldri', servedName: 'Daldri', status: 'In the app · still pose (0 anims)' },
    { name: 'Conduit', entryName: 'Conduit', slug: 'conduit', servedName: 'Conduit', status: 'In the app · 0 anims' },
    { name: 'Melanie Hazelton', entryName: 'Melanie Hazelton', slug: 'melanie', servedName: 'Melanie Hazelton', status: 'In the app · 1 real clip (4.25 s)' },
    { name: 'Jessy 2.0', entryName: 'Jessy 2.0', slug: 'jessy', servedName: 'Jessy 2.0', status: 'In the app · 0-frame actions only' },
    { name: 'Kasumi', entryName: 'Kasumi', slug: 'kasumi', servedName: 'Kasumi', status: 'In the app · 0 anims' },
    { name: 'Chun-li Summer', entryName: 'Chun-li Summer', slug: 'chunli-summer', servedName: 'Chun-li Summer', status: 'In the app · 0 anims' },
    /* PLAY FIX 2026-11-07: Lae'zel was served with a real 5.0 s
     * clip and is the boot fallback (BEST_ALIVE_NAMES) but missing
     * from this list, so she could never be picked here. */
    { name: "Lae'zel", entryName: "Lae'zel", slug: 'laezel', servedName: "Lae'zel", status: 'In the app · 1 real clip (5.0 s)' }
  ];
  /* BUILD MARKER 2026-11-08: a short human-readable build tag, shown
   * in the menu footer (boot + main menu screens), in the in-world
   * v6 HUD, and on window.PhysiqueLabBuild, so a screenshot — or
   * one read from the tab — proves exactly which build a tab is
   * running, including at the moment Play lands in the world.
   * This ends the stale-tab guessing: three re-tests in one day
   * ran three different stale builds while the live site already
   * served the fix. Bump the trailing letter on EVERY release
   * that changes this file or any served lab file (a = first
   * release of the day, then b, c…); a new date restarts at a.
   * Never reuse a tag. */
  var BUILD_TAG = '2026-11-08-b';
  /* Motion note per served entry name, appended to "In the app".
   * Keyed by models.json entry name, not favorite display name. */
  var MOTION_NOTE = {
    'Adri': ' · 1 clip (frozen — new motion coming)',
    'Kiriko': ' · still pose (0 anims)',
    'Qhala': ' · 0 real clips (T-pose only)',
    'Daldri': ' · still pose (0 anims)',
    'Conduit': ' · 0 anims',
    'Melanie Hazelton': ' · 1 real clip (4.25 s)',
    'Jessy 2.0': ' · 0-frame actions only',
    'Kasumi': ' · 0 anims',
    'Chun-li Summer': ' · 0 anims',
    "Lae'zel": ' · 1 real clip (5.0 s)'
  };
  /* Best served models with a REAL moving clip, in order. Used as the
   * boot fallback when Adri cannot load, and as the "Play with …
   * instead" offer when Play is tapped on a device-only favorite.
   * Qhala is never here: 0 real clips, T-pose only. */
  var BEST_ALIVE_NAMES = ["Lae'zel", 'Melanie Hazelton'];
  function modelsEntries() {
    if (window.MODELS_DATA && window.MODELS_DATA.models) return window.MODELS_DATA.models;
    /* MERGE FIX 2026-11-05: content/models-data.js is a bare ARRAY
     * (window.MODELS_DATA = [52 entries]), not {models:[...]} — the
     * .models read above returns undefined and this used to return []
     * until the models.json fetch corrected it. Accept both shapes. */
    if (window.MODELS_DATA && Array.isArray(window.MODELS_DATA)) return window.MODELS_DATA;
    return [];
  }
  function findEntry(entries, name) {
    if (!entries) return null;
    for (var i = 0; i < entries.length; i++) if (entries[i].name === name) return entries[i];
    return null;
  }
  /* Served rule, mirroring lab.js PhysiqueLabChain.fileFor /
   * lab-world-save.js servedFileFor: a models.json entry counts as
   * served only when it exists, is not device-only / local / imported,
   * and is not a TeraBox pointer (a TeraBox entry has no file to fetch). */
  function entryIsServed(e) {
    return !!e && e.deviceOnly !== true && e.source !== 'terabox' && e.local !== true && !e.imported;
  }
  function resolveFavorites(entries) {
    if (!entries || !entries.length) return;
    FAVORITES.forEach(function (f) {
      var e = findEntry(entries, f.entryName || f.name) || findEntry(entries, f.name);
      if (entryIsServed(e)) {
        f.servedName = e.name;
        f.status = 'In the app' + (MOTION_NOTE[e.name] || '');
      } else if (e && e.source === 'terabox') {
        f.servedName = null;
        f.status = 'In TeraBox — load from this device';
      } else {
        f.servedName = null;
        f.status = e ? 'Load from this device' : 'Load from this device · not in the served list';
      }
    });
  }
  /* A favorite counts as served right now. When no entries data has
   * arrived yet (MODELS_DATA missing AND the fetch still out), fall
   * back to the static table above instead of claiming nothing is
   * served — the static table was derived from models.json. */
  function favoriteIsServed(f) {
    var entries = modelsEntries();
    if (!entries.length) return !!f.servedName;
    var e = findEntry(entries, f.entryName || f.name) || findEntry(entries, f.name);
    return entryIsServed(e);
  }
  function bestAliveFavorite() {
    var entries = modelsEntries();
    for (var i = 0; i < BEST_ALIVE_NAMES.length; i++) {
      var e = findEntry(entries, BEST_ALIVE_NAMES[i]);
      if (entries.length && entryIsServed(e)) {
        return { name: e.name, entryName: e.name, slug: e.name === "Lae'zel" ? 'laezel' : 'melanie', servedName: e.name, status: 'In the app' + (MOTION_NOTE[e.name] || '') };
      }
    }
    if (!entries.length) {
      /* No entries data yet: static truth from models.json — Lae'zel
       * is served with a real 5.0 s clip. Corrected at runtime once
       * MODELS_DATA / the fetch arrives. */
      return { name: "Lae'zel", entryName: "Lae'zel", slug: 'laezel', servedName: "Lae'zel", status: 'In the app · 1 real clip (5.0 s)' };
    }
    return null;
  }
  /* Boot default, focus order: Adri first while her file is served,
   * else the best served model with a real moving clip. Never Qhala
   * (0 real clips, T-pose only). Never a hardcoded filename — the
   * viewer row is clicked by entry name, so whatever file models.json
   * points at for that name is what loads. */
  function defaultFavorite() {
    var adri = null;
    for (var i = 0; i < FAVORITES.length; i++) if (FAVORITES[i].name === 'Adri') adri = FAVORITES[i];
    if (adri && favoriteIsServed(adri)) return adri;
    return bestAliveFavorite();
  }
  /* BOOT PICK 2026-11-08 (re-test #4): "Tap to start" used to load
   * the DEFAULT character and overwrite the shared pick, so a Pond
   * picked in Models became Adri by Play time — and the Play guard
   * could not catch it, because Play faithfully read the overwritten
   * key. The boot now loads the STORED pick when one is served, and
   * only falls back to the default when there is no stored served
   * pick. A stored device-only pick is NOT loaded here (no served
   * file to click): the default loads instead, exactly as before. */
  function bootPick() {
    try {
      var stored = window.localStorage.getItem('physiqueLabSelectedCharacter');
      if (stored) {
        var fav = favoriteForName(stored);
        if (fav && fav.servedName) return fav;
      }
    } catch (e) {}
    return defaultFavorite();
  }
  function setChainCharacter(name) {
    /* The world entry reads this one stored name (the same key the
     * Models screen and the Lab chain use), so the Lab scene loads
     * her file before the world opens. */
    remember(name);
    try { if (window.PhysiqueLabChain && window.PhysiqueLabChain.setCharacter) window.PhysiqueLabChain.setCharacter(name); } catch (e) {}
  }
  /* Re-derive served truth from the live models.json (same fetch the
   * Models viewer does). Silent on failure — the MODELS_DATA /
   * static values stand. Re-renders the select list + hero so a
   * changed served list shows up without a reload. */
  function refreshServedFromModelsJson() {
    try {
      fetch('content/models.json').then(function (r) { return r.ok ? r.json() : null; })
        .then(function (d) {
          if (d && d.models && d.models.length) {
            resolveFavorites(d.models);
            renderSelect();
            updateHero(state.selected);
          }
        }).catch(function () {});
    } catch (e) {}
  }
  /* Simple geometric SVG icons, our own paths, 24x24, currentColor. */
  var ICON = {
    play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>',
    person: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4" fill="currentColor"/><path d="M4 20c0-4 3.6-6 8-6s8 2 8 6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    palette: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="9" cy="10" r="1.6" fill="currentColor"/><circle cx="15" cy="10" r="1.6" fill="currentColor"/><circle cx="12" cy="15" r="1.6" fill="currentColor"/></svg>',
    gear: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    save: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3h11l3 3v15H5z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 3v6h8V3M8 21v-7h8v7" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    pause: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="5" width="3.5" height="14" fill="currentColor"/><rect x="13.5" y="5" width="3.5" height="14" fill="currentColor"/></svg>',
    home: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11l8-7 8 7M6 10v10h12V10" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    flask: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 3h6M10 3v5.2L4.6 17.6a2 2 0 0 0 1.8 2.9h11.2a2 2 0 0 0 1.8-2.9L14 8.2V3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M7.6 14.5h8.8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    grid: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="7" height="7" rx="1" fill="none" stroke="currentColor" stroke-width="1.8"/><rect x="13" y="4" width="7" height="7" rx="1" fill="none" stroke="currentColor" stroke-width="1.8"/><rect x="4" y="13" width="7" height="7" rx="1" fill="none" stroke="currentColor" stroke-width="1.8"/><rect x="13" y="13" width="7" height="7" rx="1" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
  };
  var state = { selected: FAVORITES.find(function (f) { return f.name === 'Adri'; }) || FAVORITES[0], screen: 'boot' };
  /* CHAIN 2026-11-03: the menu no longer resets to Kiriko on reload.
   * A stored pick (written by this menu, the Models screen, or the Lab
   * chips, all under the same key) wins over the default. */
  try {
    var stored = window.localStorage.getItem('physiqueLabSelectedCharacter');
    if (stored) { var bootFav = favoriteForName(stored); if (bootFav) state.selected = bootFav; }
  } catch (e) {}
  function remember(name) { try { window.localStorage.setItem('physiqueLabSelectedCharacter', name); } catch (e) {} }
  /* PLAY FIX 2026-11-07: resolve ANY stored pick to a playable
   * favorite — not just the static list. The Models screen and
   * the Lab chips write the shared key whenever Jay picks a
   * character, and the menu only read it at page load, so Play
   * could play a stale pick (Daldri, 2026-11-07) or refuse a
   * served character who is not a favorite (Pond). A served name
   * resolves to a real favorite object; anything else becomes a
   * device-only stub, so Play shows the honest device card
   * instead of playing the wrong character. */
  function favoriteForName(name) {
    if (!name) return null;
    for (var i = 0; i < FAVORITES.length; i++) {
      var f = FAVORITES[i];
      if (f.name === name || f.entryName === name || f.servedName === name) return f;
    }
    var entries = modelsEntries();
    var e = findEntry(entries, name);
    if (e && entryIsServed(e)) {
      return { name: e.name, entryName: e.name, slug: String(e.name).toLowerCase().replace(/[^a-z0-9]+/g, '-'), servedName: e.name, status: 'In the app' + (MOTION_NOTE[e.name] || '') };
    }
    if (window.PhysiqueLabChain && window.PhysiqueLabChain.fileFor && window.PhysiqueLabChain.fileFor(name)) {
      return { name: name, entryName: name, slug: String(name).toLowerCase().replace(/[^a-z0-9]+/g, '-'), servedName: name, status: 'In the app' };
    }
    return { name: name, entryName: name, slug: String(name).toLowerCase().replace(/[^a-z0-9]+/g, '-'), servedName: null, status: 'Load from this device' };
  }
  /* Re-read the shared pick right now (Play time). The menu's
   * in-memory copy goes stale the moment another screen picks a
   * character after page load. */
  function refreshSelectedFromStored() {
    try {
      var storedNow = window.localStorage.getItem('physiqueLabSelectedCharacter');
      if (!storedNow) return;
      var fav = favoriteForName(storedNow);
      if (fav) state.selected = fav;
    } catch (e) {}
  }
  function worldSave() { return window.PhysiqueLabWorldSave || null; }
  function fmtClock(mins) { var h = Math.floor(mins / 60), m = Math.floor(mins % 60); return h + ':' + (m < 10 ? '0' + m : m); }
  /* Snapshot for a menu save: the live world wins when it
   * exists (v6 snapshot), otherwise the picked character with
   * menu defaults (player spawn, 9:00, default needs). The file
   * comes from the Lab chain rule, never guessed. */
  function menuSnapshot() {
    if (window.PhysiqueLabMenusV6 && window.PhysiqueLabMenusV6.snapshotForSave) {
      try { return window.PhysiqueLabMenusV6.snapshotForSave(); } catch (e) {}
    }
    var file = null;
    if (window.PhysiqueLabChain && window.PhysiqueLabChain.fileFor) { try { file = window.PhysiqueLabChain.fileFor(state.selected.name); } catch (e) {} }
    return { character: { name: state.selected.name, file: file },
             player: { x: 0, z: 3 }, clockMinutes: 9 * 60,
             needs: { energy: 80, hunger: 70, mood: 70, fun: 60, social: 50, comfort: 75 } };
  }
  function saveFromMenu() {
    var WS = worldSave();
    if (!WS) return { ok: false, reason: 'save-module-missing' };
    try { return WS.saveToFirstEmpty(window.localStorage, menuSnapshot()); }
    catch (e) { return { ok: false, reason: 'no-storage' }; }
  }
  function renderSaves() {
    var list = document.getElementById('pl2-saves-list'); if (!list) return;
    var WS = worldSave();
    if (!WS) { list.innerHTML = '<p class="pl2-row">Save system did not load. Reload the page and try again.</p>'; return; }
    var read;
    try { read = WS.readSlots(window.localStorage); } catch (e) { read = { ok: false, reason: 'no-storage' }; }
    if (!read.ok) { list.innerHTML = '<p class="pl2-row">Saved data is damaged (' + esc(read.reason) + '). Old saves are left alone.</p>'; return; }
    var any = false, html = '';
    read.slots.forEach(function (sv, i) {
      if (!sv) {
        html += '<div class="pl2-row">Save slot ' + (i + 1) + ' — empty.</div>';
        return;
      }
      any = true;
      html += '<div class="pl2-row"><b>Save slot ' + (i + 1) + ' — ' + esc(sv.character.name) + '</b>' +
        (sv.character.file ? '' : ' (no served file)') +
        '<br>Player at ' + sv.player.x.toFixed(1) + ', ' + sv.player.z.toFixed(1) +
        ' · World time ' + fmtClock(sv.clockMinutes) +
        '<br>Hunger ' + sv.needs.hunger + ' · Energy ' + sv.needs.energy + ' · Mood ' + sv.needs.mood +
        '<br>Saved ' + esc(sv.savedAt) +
        ' <button class="pl2-menubtn" type="button" data-load-slot="' + i + '">Load</button>' +
        ' <button class="pl2-menubtn" type="button" data-del-slot="' + i + '">Delete</button></div>';
    });
    if (!any) html = '<p class="pl2-row">No saves yet</p>' + html;
    list.innerHTML = html;
    list.querySelectorAll('[data-load-slot]').forEach(function (b) {
      b.onclick = function () { loadSaveSlot(parseInt(b.getAttribute('data-load-slot'), 10)); };
    });
    list.querySelectorAll('[data-del-slot]').forEach(function (b) {
      b.onclick = function () { try { WS.deleteSlot(window.localStorage, parseInt(b.getAttribute('data-del-slot'), 10)); } catch (e) {} renderSaves(); };
    });
  }
  /* Load a menu save: set the chain character, enter the same
   * Lab world, and only then apply player/clock/needs — and
   * only if the Lab scene actually holds the saved character.
   * A mismatch is a readable failure, never a capsule world
   * pretending to be the saved character. */
  function loadSaveSlot(slotIndex) {
    var WS = worldSave();
    if (!WS) { statusCard('Save system did not load', 'Reload the page and try again.', [{ label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]); return; }
    var resolveFile = null;
    if (window.PhysiqueLabChain && window.PhysiqueLabChain.fileFor) {
      resolveFile = function (file) {
        /* A file is served only if some Lab entry serves it. */
        if (window.PhysiqueLab && window.PhysiqueLab.models) {
          for (var i = 0; i < window.PhysicsLab.models.length; i++) {
            var ent = window.PhysiqueLab.models[i];
            var f = null;
            if (window.PhysiqueLabWorldSave) f = window.PhysiqueLabWorldSave.servedFileFor(ent);
            if (f === file) return ent;
          }
        }
        return null;
      };
    }
    var loaded;
    try { loaded = WS.loadSlot(window.localStorage, slotIndex, resolveFile); } catch (e) { loaded = { ok: false, reason: 'no-storage' }; }
    if (!loaded.ok) {
      var body = '', acts = [];
      if (loaded.reason === 'empty-slot') body = 'Save slot ' + (slotIndex + 1) + ' is empty.';
      else if (loaded.reason === 'no-served-file') body = 'Save slot ' + (slotIndex + 1) + ' is for ' + (loaded.save ? loaded.save.character.name : 'a character') + ', but no served file is available for them — load from device.';
      else if (loaded.reason === 'file-not-served') body = 'Save slot ' + (slotIndex + 1) + ' points to a file that is not served any more: ' + (loaded.file || '') + '. Pick another character, or load the file from this device.';
      else if (loaded.reason === 'corrupt-save') body = 'Save slot ' + (slotIndex + 1) + ' is damaged and was left alone.';
      else body = 'Could not load save slot ' + (slotIndex + 1) + ' (' + loaded.reason + ').';
      acts.push({ label: 'Retry', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); loadSaveSlot(slotIndex); } });
      acts.push({ label: 'Pick another character', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } });
      acts.push({ label: 'Load from this device', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); dismissToApp(); goTab('tab-models'); setTimeout(function () { var ll = document.getElementById('localLoad'); if (ll) ll.scrollIntoView({ block: 'nearest' }); }, 150); } });
      acts.push({ label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } });
      statusCard('Could not load this save', body, acts);
      return;
    }
    var save = loaded.save;
    /* SAVE FIX 2026-11-07: resolve ANY served character, not just
     * the static favorites — a save for a served non-favorite
     * never set the menu pick (Pond, before she joined the list). */
    var fav = favoriteForName(save.character.name);
    if (fav) { state.selected = fav; }
    remember(save.character.name);
    window.PhysiqueLabPendingWorldSave = save;
    openLabWorldForSave(save, slotIndex);
  }
  function openLabWorldForSave(save, slotIndex) {
    dismissToApp(); goTab('tab-lab');
    /* SAVE GUARD 2026-11-07: the old check failed on the FIRST
     * poll — even when no body had loaded yet — so a save whose
     * character was still downloading failed instantly. It now
     * uses the same wait-for-readiness rule as the Play guard:
     * the body the save started with (or no body yet) is a load
     * in progress, never a wrong body; only a DIFFERENT body
     * that stays put across two polls is a real mismatch; a load
     * failure recorded after the save started fails fast. */
    var saveStartedAt = Date.now();
    var startModelSave = (window.__labTest && window.__labTest.model) ? window.__labTest.model() : null;
    var lastSeenSave = startModelSave, stableCountSave = 0;
    function entered() { return window.__labTest && window.__labTest.active && window.__labTest.active() === 'menusv6'; }
    function failSave() {
      window.PhysiqueLabPendingWorldSave = null;
      statusCard('Could not load ' + save.character.name + ' into the world',
        save.character.name + ' did not load into the Lab world (the file may be missing or too large for this device). The world opened with a different body, so the save was not applied.',
        [{ label: 'Retry', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); loadSaveSlot(slotIndex); } },
         { label: 'Pick another character', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } },
         { label: 'Load from this device', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); dismissToApp(); goTab('tab-models'); } },
         { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]);
    }
    function check(tries) {
      if (entered()) {
        var modelName = window.__labTest.model ? window.__labTest.model() : null;
        if (!save.character.name || modelName === save.character.name) {
          /* Right body (or a save with no character name): apply it. */
          if (window.PhysiqueLabMenusV6 && window.PhysiqueLabMenusV6.applySave) {
            window.PhysiqueLabMenusV6.applySave(save);
          }
          window.PhysiqueLabPendingWorldSave = null;
          return;
        }
        if (window.__labTest.modelError) {
          var err = window.__labTest.modelError();
          if (err && err.name === save.character.name && err.at > saveStartedAt) {
            failSave();
            return;
          }
        }
        if (modelName === startModelSave || !modelName) {
          /* Still the body the save started with, or no body yet —
           * the save's character may still be downloading. */
          stableCountSave = 0;
        } else if (modelName === lastSeenSave) {
          stableCountSave++;
          if (stableCountSave >= 2) { failSave(); return; }
        } else {
          lastSeenSave = modelName; stableCountSave = 1;
        }
      }
      if (tries < 120) setTimeout(function () { check(tries + 1); }, 250);
      else {
        window.PhysiqueLabPendingWorldSave = null;
        statusCard('Lab world is still loading',
          'The world files did not finish loading. Tap Retry to try again. If it keeps failing, check your connection and reload the page.',
          [{ label: 'Retry', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); openLabWorldForSave(save, slotIndex); } },
           { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]);
      }
    }
    function enter() {
      if (window.__labTest && window.__labTest.enter) { window.__labTest.enter('menusv6'); check(0); return true; }
      return false;
    }
    if (window.PerfLoad && window.PerfLoad.loadGroup) {
      window.PerfLoad.loadGroup('lab-menus').then(function () {
        if (window.__labPickerRefresh) { try { window.__labPickerRefresh(); } catch (e) {} }
        if (!enter()) check(0);
      }).catch(function () { check(0); });
    } else if (!enter()) { check(0); }
  }
  function initials(name) {
    return name.split(/[\s()]+/).filter(Boolean).slice(0, 2).map(function (w) { return w[0]; }).join('').toUpperCase();
  }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function show(screen) {
    /* PanelManager (owner front-end law 2026-11-08): when the menu
     * opens, every in-world panel closes — one panel at a time,
     * never the stacked pile from the rejected build. */
    if (window.PanelManager) window.PanelManager.closeAll();
    state.screen = screen;
    ['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].forEach(function (s) {
      var el = document.getElementById('pl2-screen-' + s);
      if (el) el.classList.toggle('is-hidden', s !== screen);
    });
    var hn = document.getElementById('pl2-hud-name'); if (hn) hn.textContent = state.selected.name;
    var hi = document.getElementById('pl2-hud-initials'); if (hi) hi.textContent = initials(state.selected.name);
    var root = document.getElementById('pl2-root'); if (root) root.style.display = '';
    var fl = document.getElementById('pl2-float-menu'); if (fl) fl.classList.add('is-hidden');
    /* SCREEN-1 FIX 2026-12-31: while a pl2 screen is up, the app
     * shell (header / tab bar / model sheet) must not stack under
     * it in portrait — styles.css keys that off body.pl2-open.
     * dismissToApp() removes the class and the shell returns. */
    if (document.body) document.body.classList.add('pl2-open');
  }
  /* Hide this whole menu and show the real app underneath. */
  /* RESTORE-GLASS 2026-11-03 (staged): dismissing the bright menu must NOT strand the player on the bare old shell (Models/Lab/Library/Archive/About tab bar, 'Pick a model, then a lab'). It goes to the Lab tab and enters Live World v6, so glass windows sit over the always-active world. Fallback is the Lab tab alone, never a silent bare shell. */
  function dismissToApp() {
    var root = document.getElementById('pl2-root'); if (root) root.style.display = 'none';
    if (document.body) document.body.classList.remove('pl2-open');
    /* SCREEN-1 FIX 2026-12-31: the float Menu pill is the way back
     * to this menu once it is dismissed, so it shows FIRST. It used
     * to sit after the glass-entry early return below and never
     * appeared on the live path. */
    var fl = document.getElementById('pl2-float-menu'); if (fl) fl.classList.remove('is-hidden');
    if (window.PhysiqueLabGlassEntry && window.PhysiqueLabGlassEntry.enterGlassWorld) { try { window.PhysiqueLabGlassEntry.enterGlassWorld(); return; } catch (e) {} }
  }
  function goTab(tabId) {
    var btn = document.querySelector('.tab-btn[data-tab="' + tabId + '"]');
    if (btn) { btn.click(); return true; }
    return false;
  }
  function clickModelChip(servedName) {
    var chips = document.querySelectorAll('#modelList .model-chip');
    for (var i = 0; i < chips.length; i++) {
      var n = chips[i].querySelector('.mc-name');
      if (n && n.textContent.trim() === servedName) { chips[i].click(); return true; }
    }
    return false;
  }
  /* Bright status card: readable, dismissible, with working buttons.
   * Used for every Play outcome that is not a clean model load, so a
   * failure is never silent. */
  function statusCard(title, body, actions) {
    var old = document.getElementById('pl2-status'); if (old) old.remove();
    var d = document.createElement('div'); d.id = 'pl2-status';
    d.innerHTML = '<div class="pl2-status-card"><h2>' + esc(title) + '</h2><p>' + esc(body) + '</p><div class="pl2-status-actions"></div></div>';
    var box = d.querySelector('.pl2-status-actions');
    (actions || []).forEach(function (a) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'pl2-menubtn'; b.textContent = a.label;
      b.addEventListener('click', a.fn); box.appendChild(b);
    });
    var dismiss = document.createElement('button'); dismiss.type = 'button'; dismiss.className = 'pl2-menubtn';
    dismiss.textContent = 'Dismiss'; dismiss.addEventListener('click', function () { d.remove(); });
    box.appendChild(dismiss);
    document.body.appendChild(d);
    return d;
  }
  /* Play starts the game: the picked character ends up loaded in the
   * Live World. Served = click her real Models row, watch the load,
   * bridge into the world. Device-only at runtime = honest status
   * card with "Open files" AND "Play with <best served alive model>
   * instead", so Play never dead-ends at a file picker. */
  /* PLAY FIX 2026-11-07: re-read the shared pick at Play time so
   * Play uses the character Jay actually picked, not the copy the
   * menu cached at page load. */
  function loadSelected() {
    refreshSelectedFromStored();
    /* PLAY RECEIPT (playthrough fix v2): record exactly what Play
     * started with, so a re-test can READ it from the tab instead
     * of guessing whether the pick reached Play. expected = the
     * favorite Play is about to load; keyAtPlay = what the shared
     * key said the moment refresh() ran. Stored on window (the
     * menu owns it, so the Lab script never overwrites it) and
     * mirrored onto __labTest when it exists. */
    try {
      var receipt = { expected: state.selected ? state.selected.name : null,
        keyAtPlay: window.localStorage ? window.localStorage.getItem('physiqueLabSelectedCharacter') : null,
        at: new Date().toISOString() };
      window.PhysiqueLabLastPlay = receipt;
      if (window.__labTest) window.__labTest.lastPlay = receipt;
    } catch (e) {}
    loadFavorite(state.selected);
  }
  function playBestAliveInstead() {
    var b = bestAliveFavorite();
    var s = document.getElementById('pl2-status'); if (s) s.remove();
    if (!b) {
      statusCard('No live character is served right now',
        'No served model with a real moving clip is available. Pick a character in Character Select, or load a file from this device.',
        [{ label: 'Character Select', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } },
         { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]);
      return;
    }
    loadFavorite(b);
  }
  function fallbackPlayAction() {
    var b = bestAliveFavorite();
    if (!b) return null;
    return { label: 'Play with ' + b.name + ' instead', fn: function () { playBestAliveInstead(); } };
  }
  function loadFavorite(f) {
    remember(f.name);
    if (!f.servedName) {
      /* Device-only: go to the real Models screen and point at the
       * device-load buttons. Never pretend a served file exists,
       * and never auto-enter the world with a capsule pretending
       * to be her: the Lab world can only take a served file. */
      dismissToApp(); goTab('tab-models');
      setTimeout(function () {
        var ll = document.getElementById('localLoad');
        if (ll) ll.scrollIntoView({ block: 'nearest' });
        var acts = [{ label: 'Open files', fn: function () { var b = document.getElementById('llFiles'); if (b) b.click(); } }];
        var fb = fallbackPlayAction();
        if (fb) acts.push(fb);
        acts.push({ label: 'Back to menu', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); show('menu'); } });
        statusCard(f.name + ' — load from this device',
          f.name + ' is not served by the app. Her file stays on your device and is never uploaded. Tap "Open files" and pick her file, then she will appear in the Models list. Or play right now with a served character who really moves instead.',
          acts);
        watchDeviceLoad(f);
      }, 150);
      return;
    }
    /* Served: click the real row, then watch for a failed load. */
    dismissToApp(); goTab('tab-models');
    var tries = 0;
    (function tick() {
      if (clickModelChip(f.servedName)) { watchLoad(f); return; }
      if (++tries < 40) setTimeout(tick, 250);
      else statusCard('Could not open ' + f.name,
        'Her row did not appear in the Models list. Tap Retry to try again, or load her file from this device.',
        [{ label: 'Retry', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); loadSelected(); } }]);
    })();
  }
  /* If a device file actually loads in the viewer, say plainly
   * what that does and does not mean: she is in the Models view,
   * but the Lab world still needs a served file for her, so Play
   * does not auto-enter a capsule world in her name. */
  function watchDeviceLoad(f) {
    var seen = 0;
    (function tick() {
      if (!document.getElementById('pl2-status')) return;
      var head = document.getElementById('viewerName');
      var text = head ? head.textContent : '';
      if (text.indexOf('loaded') >= 0 || text.indexOf('meshes') >= 0) {
        var old = document.getElementById('pl2-status'); if (old) old.remove();
        var acts2 = [{ label: 'Pick another character', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } }];
        var fb2 = fallbackPlayAction();
        if (fb2) acts2.push(fb2);
        acts2.push({ label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } });
        statusCard(f.name + ' loaded in Models view',
          f.name + ' is loaded in the Models view. The Lab world needs a served file for her, so it cannot take her into the town yet. Pick a served character for the world, or play right now with a served character who really moves instead.',
          acts2);
        return;
      }
      if (++seen < 240) setTimeout(tick, 250);
    })();
  }
  function watchLoad(f) {
    var seen = 0;
    (function tick() {
      var head = document.getElementById('viewerName');
      var text = head ? head.textContent : '';
      if (text.indexOf('Load failed') >= 0) {
        statusCard('Could not load ' + f.name,
          'The app tried to load her and it failed. Check your connection, then tap Retry. If the file is device-only, use "Load from this device" instead.',
          [{ label: 'Retry', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); loadSelected(); } },
           { label: 'Load from this device', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); var ll = document.getElementById('localLoad'); if (ll) ll.scrollIntoView({ block: 'nearest' }); } },
           { label: 'Back to menu', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); show('menu'); } }]);
        return;
      }
      if (text.indexOf('loaded') >= 0 || text.indexOf('meshes') >= 0) {
        /* PLAY BRIDGE 2026-11-03: one-tap success. A loaded viewer
         * model now goes straight into the world — the old
         * second-tap card is gone. If the Lab world does not
         * actually hold her, openLabWorldForPlay shows a readable
         * failure card instead of a capsule world in her name. */
        openLabWorldForPlay(f);
        return;
      }
      if (++seen < 120) setTimeout(tick, 250); /* up to 30s, then stay silent-free: the viewer panel itself shows progress */
    })();
  }
  /* NAV-RECOVERY 2026-11-03: the one entry into the playable world.
   * Dismiss the menu, switch to the Lab tab, load the lazy menu groups,
   * rebuild the Lab picker, then ENTER menusv6 (Live World v6). Entering
   * is the proof step — a script load or a tab click alone is not. If the
   * world cannot be entered, show a readable card with Retry, never silence. */
  function openLabWorld() {
    dismissToApp(); goTab('tab-lab');
    function enter() {
      if (window.__labTest && window.__labTest.enter) { window.__labTest.enter('menusv6'); return true; }
      return false;
    }
    function failed() {
      statusCard('Lab world is still loading',
        'The world files did not finish loading. Tap Retry to try again. If it keeps failing, check your connection and reload the page.',
        [{ label: 'Retry', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); openLabWorld(); } }]);
    }
    if (window.PerfLoad && window.PerfLoad.loadGroup) {
      window.PerfLoad.loadGroup('lab-menus').then(function () {
        if (window.__labPickerRefresh) { try { window.__labPickerRefresh(); } catch (e) {} }
        if (!enter()) failed();
      }).catch(function () { failed(); });
    } else if (!enter()) { failed(); }
  }
  /* Play bridge, verified: enter the world, then prove the Lab
   * scene holds the played character. Success = world showing,
   * no card. Failure = a readable card with the exact problem
   * plus Retry, Back to menu, and Load from device — never a
   * silent card and never a fake "loaded" state. */
  function openLabWorldForPlay(f) {
    dismissToApp(); goTab('tab-lab');
    var expected = f.servedName || f.name;
    /* PLAY FIX 2026-11-07: the Lab scene loads the new body
     * asynchronously — the world can go active while it still
     * holds the body Play started with. Judge a mismatch only
     * after the body has actually changed and settled: a body
     * that is still the Play-start body is a load in progress,
     * never a wrong body. A load failure surfaces at once through
     * __labTest.modelError instead of waiting out the 30 s clock.
     * The 30 s timeout stays as the failure path. */
    var playStartedAt = Date.now();
    var startModel = window.__labTest && window.__labTest.model ? window.__labTest.model() : null;
    var lastSeen = startModel, stableCount = 0;
    function failPlay(reason) {
      var acts = [{ label: 'Retry', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); loadFavorite(f); } },
         { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } },
         { label: 'Load from this device', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); dismissToApp(); goTab('tab-models'); } }];
      var fb = fallbackPlayAction();
      if (fb && fb.label.indexOf(f.name) < 0) acts.push(fb);
      statusCard('Could not take ' + f.name + ' into the world', reason, acts);
    }
    function check(tries) {
      if (window.__labTest && window.__labTest.active && window.__labTest.active() === 'menusv6') {
        var modelName = window.__labTest.model ? window.__labTest.model() : null;
        if (modelName === expected) return;
        if (window.__labTest.modelError) {
          var err = window.__labTest.modelError();
          if (err && err.name === expected && err.at > playStartedAt) {
            failPlay(f.name + ' failed to load into the Lab world (her file could not be fetched). Check your connection and tap Retry.');
            return;
          }
        }
        if (modelName === startModel || !modelName) {
          /* Still the body Play started with — or no body yet.
           * Either way the new file may still be downloading.
           * Keep waiting; never judge a missing body as a wrong
           * body. (A null body on two polls used to count toward
           * a mismatch; it no longer does.) */
          stableCount = 0;
        } else if (modelName === lastSeen) {
          stableCount++;
          if (stableCount >= 2) {
            /* A different body actually loaded and stayed put
             * across two 500 ms polls — now it is a real mismatch. */
            failPlay(f.name + ' loaded in the Models view, but did not load into the Lab world. The world opened with a different body, so Play stopped here instead of pretending she was in it.');
            return;
          }
        } else {
          lastSeen = modelName; stableCount = 1;
        }
      }
      if (tries < 60) setTimeout(function () { check(tries + 1); }, 500);
      else failPlay('The Lab world files did not finish loading. Check your connection and try again.');
    }
    function enter() {
      if (window.__labTest && window.__labTest.enter) { window.__labTest.enter('menusv6'); check(0); return true; }
      return false;
    }
    if (window.PerfLoad && window.PerfLoad.loadGroup) {
      window.PerfLoad.loadGroup('lab-menus').then(function () {
        if (window.__labPickerRefresh) { try { window.__labPickerRefresh(); } catch (e) {} }
        if (!enter()) check(0);
      }).catch(function () { check(0); });
    } else if (!enter()) { check(0); }
  }
  /* BOOT AUTO-LOAD 2026-11-05 (P0-1): "Tap to start" must never land
   * on an empty viewport. The default character's Models row is
   * clicked in the background (the viewer loads even while the Lab
   * tab is showing — the GLB fetch does not need its tab visible),
   * while openLabWorld() enters Live World v6 with the same pick
   * (the world entry reads the stored name and loads her file into
   * the Lab scene). If the default cannot load, the best served
   * model with a real moving clip loads instead and a status card
   * says so — never an empty viewport, never a T-posed placeholder
   * presented as alive. */
  function autoLoadDefaultIntoViewer(def) {
    if (!def) {
      statusCard('No character is served right now',
        'No served character file is available, so nothing could load on its own. Pick a character in Character Select, or load a file from this device.',
        [{ label: 'Character Select', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } },
         { label: 'Load from this device', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); dismissToApp(); goTab('tab-models'); } }]);
      return;
    }
    setChainCharacter(def.name);
    var tries = 0;
    (function tick() {
      if (clickModelChip(def.servedName)) { watchBootLoad(def); return; }
      if (++tries < 40) setTimeout(tick, 250);
      else fallbackBootLoad(def, 'Her row did not appear in the Models list.');
    })();
  }
  /* SCREEN-1 FIX 2026-12-31: the boot screen is a title screen —
   * the character stands in the viewer behind the logo while it
   * loads (reference rule: boot is the loading state of the same
   * screen, never a panel over an empty grid). So the boot pick
   * starts loading when the boot screen first shows, exactly the
   * load Tap to start used to start; this guard keeps the tap
   * from starting it twice. */
  var bootPickStarted = false;
  function startBootPickOnce() {
    if (bootPickStarted) return;
    bootPickStarted = true;
    try { autoLoadDefaultIntoViewer(bootPick()); } catch (e) {}
  }
  function watchBootLoad(def) {
    var seen = 0;
    (function tick() {
      var head = document.getElementById('viewerName');
      var text = head ? head.textContent : '';
      if (text.indexOf('Load failed') >= 0) { fallbackBootLoad(def, def.name + ' failed to load.'); return; }
      if (text.indexOf('loaded') >= 0 || text.indexOf('meshes') >= 0) return; /* viewer holds her; the world entry loads the same pick into the Lab scene */
      if (++seen < 120) setTimeout(tick, 250); /* up to 30 s (Adri's file is 85 MB), then a stall counts as cannot-load and falls back */
      else fallbackBootLoad(def, def.name + ' was still loading after 30 seconds.');
    })();
  }
  function fallbackBootLoad(def, reason) {
    var b = bestAliveFavorite();
    if (!b || b.name === def.name) {
      statusCard('Could not load ' + def.name,
        reason + ' No other live character is served right now — pick a character in Character Select, or load a file from this device.',
        [{ label: 'Retry', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); autoLoadDefaultIntoViewer(def); } },
         { label: 'Character Select', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } },
         { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]);
      return;
    }
    /* NO SUBSTITUTION (owner law, source-first method PRs #49/#50;
     * re-ordered 2026-11-08 after his playtest screenshot "Adri did
     * not load — playing with Lae'zel instead"): a failed load NEVER
     * swaps in a different character. The failure is named for THIS
     * character, with a working Retry for THIS character. The old
     * code silently re-picked a fallback body and opened the world
     * with her — that behaviour is removed, not hidden. */
    statusCard('Could not load ' + def.name,
      reason + ' No other character has been substituted. ' + def.name + ' stays the pick — retry her load, or choose a character yourself in Character Select.',
      [{ label: 'Retry ' + def.name, fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); autoLoadDefaultIntoViewer(def); } },
       { label: 'Character Select', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } },
       { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]);
  }
  function cardHTML(f) {
    return '<button type="button" class="pl2-card" data-name="' + esc(f.name) + '">' +
      '<div class="pl2-avatar">' + esc(initials(f.name)) + '</div>' +
      '<span class="pl2-card-name">' + esc(f.name) + '</span><span class="pl2-card-status">' + esc(f.status) + '</span></button>';
  }
  var heroSlug = null;
  function heroPortraitSrc(f) { return 'content/menu-portraits/' + (f.slug || 'unknown') + '.png'; }
  /* Hero preview for Character Select. Shows the live portrait when
   * content/menu-portraits/<slug>.png loads; on any error the <img>
   * hides itself and the initials circle shows instead — never a
   * broken-image icon. Also states the look-first rule in plain
   * words, so the screen itself says a tap only previews. */
  function updateHero(f) {
    if (!f) return;
    var ini = document.getElementById('pl2-select-hero-initials');
    var img = document.getElementById('pl2-select-hero-img');
    var nm = document.getElementById('pl2-select-hero-name');
    var st = document.getElementById('pl2-select-hero-status');
    var hint = document.getElementById('pl2-select-hero-playhint');
    if (ini) ini.textContent = initials(f.name);
    if (nm) nm.textContent = f.name;
    if (st) st.textContent = f.status;
    if (hint) hint.textContent = 'Look first — nothing loads until you tap Play. Tap Play to play as ' + f.name + '.';
    if (img && heroSlug !== f.slug) {
      heroSlug = f.slug;
      img.style.display = 'none';
      if (ini) ini.style.display = '';
      img.onerror = function () { img.style.display = 'none'; if (ini) ini.style.display = ''; };
      img.onload = function () { if (img.naturalWidth) { img.style.display = 'block'; if (ini) ini.style.display = 'none'; } };
      img.src = heroPortraitSrc(f);
    }
  }
  function renderSelect() {
    var list = document.getElementById('pl2-select-list'); if (!list) return;
    list.innerHTML = FAVORITES.map(cardHTML).join('');
    list.querySelectorAll('.pl2-card').forEach(function (b) {
      b.classList.toggle('is-selected', b.dataset.name === state.selected.name);
      b.onclick = function () {
        var f = FAVORITES.find(function (x) { return x.name === b.dataset.name; });
        if (f) {
          /* LOOK-FIRST (P1-1): a card tap ONLY previews her — hero
           * portrait, name, status, and the "Tap Play" line. It
           * never loads a model, never switches tab, never enters
           * the world. Only the separate Play button loads. */
          state.selected = f; remember(f.name);
          list.querySelectorAll('.pl2-card').forEach(function (c) { c.classList.toggle('is-selected', c === b); });
          updateHero(f);
        }
      };
    });
  }
  function build() {
    if (document.getElementById('pl2-root')) return;
    /* SINGLE BOOT PATH 2026-11-05: v2 owns the boot. If the older
     * lab-boot.js overlays are already in the DOM (v1 runs first in
     * script order, and its own guard normally stops it building),
     * hide them AND remove their nodes, so v1 can never cover the
     * screen. Hiding alone left v1's wording ("Private 3D physics
     * sandbox") on screen in the 2026-11-05 playthrough. plFavBox
     * is v1's favorites box in the Models panel; v2 has its own
     * Character Select, so it goes too. */
    if (window.__boot && window.__boot.hideAll) { try { window.__boot.hideAll(); } catch (e) {} }
    ['plBoot', 'plMenu', 'plChars', 'plSettings', 'plFavBox'].forEach(function (id) {
      var n = document.getElementById(id);
      if (n && n.parentNode) n.parentNode.removeChild(n);
    });
    var root = document.createElement('div'); root.id = 'pl2-root';
    /* BUILD MARKER: the tag is stamped on the window too, so a re-test
     * can read window.PhysiqueLabBuild from the tab instead of
     * guessing from behaviour. */
    try { window.PhysiqueLabBuild = BUILD_TAG; } catch (e) {}
    root.innerHTML =
      '<div id="pl2-screen-boot" class="pl2-screen pl2-boot"><div class="pl2-boot-text"><h1>PHYSIQUE LAB</h1><p>Live town under Invisible God.</p><button class="pl2-bigbtn" id="pl2-boot-start" type="button">' + ICON.play + ' Tap to start</button><button class="pl2-menubtn" id="pl2-boot-app" type="button">Go to the app (no menu)</button><p class="pl2-build">Build ' + BUILD_TAG + '</p></div></div>' +
      '<div id="pl2-screen-menu" class="pl2-screen is-hidden"><div class="pl2-menu-col"><h1>Main menu</h1><p class="pl2-hint">World stays visible. Default: Invisible God.</p>' +
      '<button class="pl2-menubtn" id="pl2-m-play" type="button">' + ICON.play + ' Play</button>' +
      '<button class="pl2-menubtn" id="pl2-m-select" type="button">' + ICON.person + ' Character Select</button>' +
      '<button class="pl2-menubtn" id="pl2-m-studio" type="button">' + ICON.palette + ' Studio / Maker</button>' +
      '<button class="pl2-menubtn" id="pl2-m-settings" type="button">' + ICON.gear + ' Settings</button>' +
      '<button class="pl2-menubtn" id="pl2-m-saves" type="button">' + ICON.save + ' Save / Load</button>' +
      '<button class="pl2-menubtn" id="pl2-m-app" type="button">' + ICON.grid + ' Go to the app (Models / Lab)</button>' +
      '<button class="pl2-menubtn" id="pl2-m-world" type="button">' + ICON.flask + ' Open Lab world</button><p class="pl2-build">Build ' + BUILD_TAG + '</p></div>' +
      '<nav class="pl2-bottomnav">' +
      '<button type="button" data-nav="menu">' + ICON.home + ' Menu</button>' +
      '<button type="button" data-nav="select">' + ICON.person + ' Characters</button>' +
      '<button type="button" data-nav="lab">' + ICON.flask + ' Lab</button>' +
      '<button type="button" data-nav="collection">' + ICON.grid + ' Collection</button>' +
      '<button type="button" data-nav="settings">' + ICON.gear + ' Settings</button></nav></div>' +
      '<div id="pl2-screen-select" class="pl2-screen is-hidden"><h1>Character Select</h1><div class="pl2-select-head"><img id="pl2-select-hero-img" class="pl2-hero-img" alt=""><div class="pl2-avatar pl2-avatar-lg" id="pl2-select-hero-initials"></div><div><div id="pl2-select-hero-name"></div><div id="pl2-select-hero-status"></div><div id="pl2-select-hero-playhint" class="pl2-hint"></div></div></div><button class="pl2-bigbtn" id="pl2-s-play" type="button">' + ICON.play + ' Play this character</button> <button class="pl2-menubtn" id="pl2-s-back" type="button">Back to menu</button><div id="pl2-select-list" class="pl2-grid"></div></div>' +
      '<div id="pl2-screen-hud" class="pl2-screen is-hidden"><div class="pl2-hudtop"><div class="pl2-avatar" id="pl2-hud-initials">KI</div><div class="pl2-hudbars"><b id="pl2-hud-name">Kiriko (original)</b><div class="pl2-bar"><i style="width:100%"></i></div><div class="pl2-bar pl2-bar2"><i style="width:82%"></i></div></div><button class="pl2-iconbtn" id="pl2-hud-pause" type="button" aria-label="Pause">' + ICON.pause + '</button></div><p class="pl2-hint">1 finger rotate · 2 fingers pinch zoom</p><p class="pl2-hint">Play loads the picked character in the Models screen. If nothing loads, the status card explains why.</p><button class="pl2-menubtn" id="pl2-hud-play" type="button">' + ICON.play + ' Load this character now</button><button class="pl2-menubtn" id="pl2-hud-menu" type="button">' + ICON.home + ' Main menu</button></div>' +
      '<div id="pl2-screen-settings" class="pl2-screen is-hidden"><h1>Settings</h1><label class="pl2-row">Quality <select id="pl2-set-quality"><option>Low</option><option selected>Medium</option><option>High</option><option>Epic</option></select></label><label class="pl2-row"><input type="checkbox" checked> Sound on</label><label class="pl2-row"><input type="checkbox" checked> Touch hints on</label><button class="pl2-menubtn" id="pl2-set-update" type="button">Check for app update</button><p class="pl2-hint" id="pl2-set-update-note"></p><button class="pl2-bigbtn" id="pl2-set-back" type="button">Save &amp; back</button></div>' +
      '<div id="pl2-screen-saves" class="pl2-screen is-hidden"><h1>Save / Load</h1><p class="pl2-hint">Saves live only on this device and are never uploaded. Load restores the character file into the Lab world, plus player position, world time, and needs.</p><div id="pl2-saves-list"></div><button class="pl2-bigbtn" id="pl2-save-now" type="button">' + ICON.save + ' Save current game</button><p class="pl2-hint" id="pl2-save-note"></p><button class="pl2-bigbtn" id="pl2-save-back" type="button">Back</button></div>' +
      '<div id="pl2-screen-pause" class="pl2-screen is-hidden"><h1>Paused</h1><button class="pl2-bigbtn" id="pl2-p-resume" type="button">' + ICON.play + ' Resume</button><button class="pl2-menubtn" id="pl2-p-save" type="button">' + ICON.save + ' Save game</button><p class="pl2-hint" id="pl2-p-save-note"></p><button class="pl2-menubtn" id="pl2-p-menu" type="button">' + ICON.home + ' Main menu</button><button class="pl2-menubtn" id="pl2-p-boot" type="button">Boot screen</button></div>';
    document.body.appendChild(root);
    var fl = document.createElement('button'); fl.type = 'button'; fl.id = 'pl2-float-menu'; fl.className = 'pl2-float-menu is-hidden';
    fl.innerHTML = ICON.home + ' Menu'; fl.addEventListener('click', function () { show('menu'); });
    document.body.appendChild(fl);
    var style = document.createElement('style');
    style.textContent = '#pl2-root{position:fixed;inset:0;z-index:9999;background:transparent;color:#ffffff;font-family:system-ui,sans-serif;overflow:auto;pointer-events:none}.pl2-screen{pointer-events:auto;background:rgba(10,16,28,0.55);backdrop-filter:blur(16px) saturate(160%);-webkit-backdrop-filter:blur(16px) saturate(160%);border:1px solid rgba(255,255,255,0.28);border-radius:20px;position:fixed;top:12px;left:12px;bottom:12px;width:min(28vw,320px);min-width:260px;max-width:320px;max-height:none;margin:0;overflow-y:auto;box-sizing:border-box;padding:20px;transition:opacity 300ms ease,transform 300ms ease}@supports not (backdrop-filter:blur(1px)){.pl2-screen{background:rgba(10,16,28,0.88)}}.pl2-screen.is-hidden{display:none}.pl2-boot-text,.pl2-menu-col{position:relative;z-index:2}.pl2-boot-text h1,.pl2-menu-col h1,.pl2-screen h1{font-size:22px;letter-spacing:1px;color:#ffffff}.pl2-bigbtn{display:inline-flex;align-items:center;gap:8px;margin:14px 0;padding:16px 28px;font-size:19px;font-weight:700;color:#fff;background:#2f7fe0;border:2px solid #2f7fe0;border-radius:16px;cursor:pointer}.pl2-bigbtn svg,.pl2-menubtn svg,.pl2-bottomnav svg,.pl2-iconbtn svg{width:22px;height:22px;flex-shrink:0}.pl2-menubtn{display:flex;align-items:center;gap:8px;width:100%;max-width:100%;margin:8px 0;padding:12px 14px;min-height:48px;font-size:15px;color:#ffffff;background:rgba(255,255,255,0.12);border:1.5px solid rgba(255,255,255,0.28);border-radius:14px;text-align:left;cursor:pointer}.pl2-bottomnav{position:sticky;left:0;right:0;bottom:0;z-index:2;display:flex;flex-wrap:wrap;justify-content:space-around;gap:2px;padding:8px 4px;margin-top:12px;background:rgba(255,255,255,0.12);border-top:1px solid rgba(255,255,255,0.22);border-radius:12px;font-size:11px;box-sizing:border-box}.pl2-bottomnav button{display:flex;flex-direction:column;align-items:center;gap:2px;background:transparent;border:0;color:#ffffff;font-size:11px;cursor:pointer;padding:6px 4px}.pl2-select-head{display:flex;gap:12px;align-items:center}.pl2-avatar{width:56px;height:56px;border-radius:50%;background:#2f7fe0;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px;flex-shrink:0}.pl2-avatar-lg{width:84px;height:84px;font-size:26px}.pl2-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px}.pl2-card{background:#ffffff;border:1.5px solid #c7d3e2;border-radius:14px;overflow:hidden;color:#16202e;text-align:left;padding:12px;cursor:pointer}.pl2-card-name{display:block;font-weight:700;padding:8px 0 0}.pl2-card-status{display:block;font-size:12px;color:#4a5a6e;padding:2px 0 0}.pl2-hudtop{display:flex;gap:12px;align-items:center;background:#ffffff;border:1px solid #c7d3e2;border-radius:14px;padding:10px}.pl2-hudbars{flex:1}.pl2-bar{height:12px;background:#dbe3ec;border-radius:8px;overflow:hidden;margin:5px 0}.pl2-bar i{display:block;height:100%;background:#22c55e}.pl2-bar2 i{background:#f59e0b}.pl2-iconbtn{display:inline-flex;background:#ffffff;color:#16202e;border:1px solid #c7d3e2;border-radius:12px;padding:10px 14px;cursor:pointer}.pl2-row{display:block;margin:14px 0;font-size:18px}.pl2-hint{color:rgba(255,255,255,0.78);font-size:13px}#pl2-status{position:fixed;inset:0;z-index:10002;display:flex;align-items:flex-start;justify-content:flex-start;padding:24px 24px 24px calc(min(28vw,320px) + 28px);background:transparent;pointer-events:none}.pl2-status-card{pointer-events:auto}.pl2-status-card{background:#fff;border:2px solid #2f7fe0;border-radius:12px;padding:20px;max-width:420px;color:#16202e}.pl2-status-actions{display:flex;flex-direction:column;gap:8px}.pl2-float-menu{position:fixed;right:14px;bottom:86px;z-index:9998;padding:12px 18px;border-radius:999px;border:0;background:#2f7fe0;color:#fff;font-size:16px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:8px}.pl2-float-menu.is-hidden{display:none}.pl2-float-menu svg{width:20px;height:20px}.pl2-hero-img{width:84px;height:84px;border-radius:50%;object-fit:cover;display:none;flex-shrink:0}.pl2-card.is-selected{outline:3px solid #2f7fe0;outline-offset:1px}.pl2-build{margin:14px 0 0;font-size:12px;color:rgba(255,255,255,0.6)}@media (orientation:portrait){.pl2-screen{left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));top:auto;width:auto;min-width:0;max-width:none;max-height:55vh;padding:16px}#pl2-status{padding:16px;align-items:flex-end}.pl2-bottomnav{position:static}.pl2-float-menu{top:calc(8px + env(safe-area-inset-top,0px));right:12px;bottom:auto;min-height:44px;padding:10px 16px}#pl2-screen-boot{left:0;right:0;top:0;bottom:0;width:auto;min-width:0;max-width:none;max-height:none;background:transparent;border:0;border-radius:0;backdrop-filter:none;-webkit-backdrop-filter:none;overflow:hidden;padding:calc(20px + env(safe-area-inset-top,0px)) 20px calc(16px + env(safe-area-inset-bottom,0px));pointer-events:none}#pl2-screen-boot::before{content:\'\';position:absolute;left:0;right:0;bottom:0;height:42%;background:linear-gradient(to bottom,rgba(5,10,20,0),rgba(5,10,20,0.62));pointer-events:none}#pl2-screen-boot .pl2-boot-text{display:flex;flex-direction:column;height:100%}#pl2-screen-boot h1{font-size:40px;letter-spacing:3px;text-align:center;margin:5vh 0 2px;text-shadow:0 2px 18px rgba(0,0,0,0.55)}#pl2-screen-boot .pl2-boot-text p{text-align:center;text-shadow:0 1px 10px rgba(0,0,0,0.6)}#pl2-boot-start{margin-top:auto}#pl2-boot-app{background:transparent;border-color:transparent;justify-content:center;color:rgba(255,255,255,0.88);text-shadow:0 1px 10px rgba(0,0,0,0.6)}#pl2-screen-boot .pl2-build{text-align:center;font-size:11px;margin-top:4px}}#pl2-boot-start{width:100%;min-height:64px;justify-content:center;font-size:21px;pointer-events:auto;box-shadow:0 10px 28px rgba(0,0,0,0.35)}#pl2-boot-app{pointer-events:auto}';
    document.head.appendChild(style);
    document.getElementById('pl2-boot-start').onclick = function () {
      /* SINGLE BOOT PATH 2026-11-05: "Tap to start" enters Live World
       * v6 AND auto-loads the boot pick into the Models viewer, so
       * arrival is never an empty viewport. The boot pick is the
       * stored pick when one is served (BOOT PICK 2026-11-08) — it
       * used to be the default every time, which overwrote a Pond
       * picked in Models with Adri before Play ever ran. The menu
       * shows at once — neither step blocks it. The world canvas
       * renders behind this left glass rail (the root is transparent
       * with pointer-events:none outside the rail). */
      startBootPickOnce();
      try { openLabWorld(); } catch (e) {}
      /* SCREEN-1 FIX 2026-12-31 (audit Change 1): no show('menu')
       * here. It re-displayed this menu root on top of the live
       * world openLabWorld() had just entered — the stacked
       * rail-over-window-over-room-list screen from the owner's
       * 2026-12-31 playtest. Tap to start now lands in the world;
       * the float Menu pill is the way back to the main menu. */
    };
    document.getElementById('pl2-boot-app').onclick = function () {
      /* Same never-empty rule for "Go to the app": the Models tab
       * she lands on already has the boot pick loading. */
      startBootPickOnce();
      dismissToApp();
    };
    document.getElementById('pl2-m-play').onclick = loadSelected;
    document.getElementById('pl2-m-select').onclick = function () { renderSelect(); show('select'); };
    document.getElementById('pl2-m-studio').onclick = function () {
      /* PLAYER-FIRST 2026-11-05: Studio opens Adult Studio with a served
       * character + live jiggle — not the empty Lab world. */
      if (window.PhysicsLab && window.PhysicsLab.openAdultStudio) {
        dismissToApp();
        window.PhysicsLab.openAdultStudio({ character: 'Madelyn' });
      } else {
        openLabWorld();
      }
    };
    document.getElementById('pl2-m-world').onclick = function () { openLabWorld(); };
    document.getElementById('pl2-m-settings').onclick = function () { show('settings'); };
    document.getElementById('pl2-m-saves').onclick = function () { renderSaves(); show('saves'); };
    document.getElementById('pl2-save-now').onclick = function () {
      var r = saveFromMenu();
      var note = document.getElementById('pl2-save-note');
      if (r.ok) { note.textContent = 'Saved to slot ' + (r.slot + 1) + '.'; renderSaves(); }
      else if (r.reason === 'slots-full') note.textContent = 'All 3 save slots are full — delete one first.';
      else note.textContent = 'Could not save: ' + r.reason + '.';
    };
    document.getElementById('pl2-m-app').onclick = function () { dismissToApp(); goTab('tab-models'); };
    document.getElementById('pl2-s-play').onclick = loadSelected;
    document.getElementById('pl2-s-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-hud-pause').onclick = function () { show('pause'); };
    document.getElementById('pl2-hud-play').onclick = loadSelected;
    document.getElementById('pl2-hud-menu').onclick = function () { show('menu'); };
    document.getElementById('pl2-set-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-save-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-p-resume').onclick = function () { show('hud'); };
    document.getElementById('pl2-p-save').onclick = function () {
      var r = saveFromMenu();
      var note = document.getElementById('pl2-p-save-note');
      if (r.ok) note.textContent = 'Saved to slot ' + (r.slot + 1) + '.';
      else if (r.reason === 'slots-full') note.textContent = 'All 3 save slots are full — delete one in Save / Load first.';
      else note.textContent = 'Could not save: ' + r.reason + '.';
    };
    document.getElementById('pl2-p-menu').onclick = function () { show('menu'); };
    document.getElementById('pl2-p-boot').onclick = function () { show('boot'); };
    document.getElementById('pl2-set-update').onclick = function () {
      var note = document.getElementById('pl2-set-update-note');
      if (!('serviceWorker' in navigator) || !navigator.serviceWorker.getRegistration) { note.textContent = 'No service worker on this browser.'; return; }
      note.textContent = 'Checking for an update…';
      navigator.serviceWorker.getRegistration().then(function (reg) {
        if (!reg) { note.textContent = 'No app update installed yet.'; return; }
        return reg.update().then(function () { note.textContent = 'Update checked. If a new version arrived, reload the page to use it.'; });
      }).catch(function (e) { note.textContent = 'Update check failed: ' + (e && e.message || e); });
    };
    root.querySelectorAll('[data-nav]').forEach(function (b) {
      b.addEventListener('click', function () {
        var nav = b.getAttribute('data-nav');
        if (nav === 'menu') show('menu');
        else if (nav === 'select') { renderSelect(); show('select'); }
        else if (nav === 'settings') show('settings');
        else if (nav === 'lab') { openLabWorld(); }
        else if (nav === 'collection') { dismissToApp(); goTab('tab-library'); }
      });
    });
    /* Served truth first: derive servedName/status from MODELS_DATA
     * before the first render, then refresh from models.json. */
    resolveFavorites(modelsEntries());
    renderSelect();
    updateHero(state.selected);
    var hash = (location.hash || '').replace('#', '');
    var firstScreen = ['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].indexOf(hash) >= 0 ? hash : 'boot';
    show(firstScreen);
    if (firstScreen === 'boot') startBootPickOnce();
    refreshServedFromModelsJson();
    window.PhysiqueLabMainMenuV2 = { show: show, dismissToApp: dismissToApp, loadSelected: loadSelected, favorites: FAVORITES, defaultFavorite: defaultFavorite, bestAlive: bestAliveFavorite };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
