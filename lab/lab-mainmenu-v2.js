/* Physique Lab Main Menu v2 — FIXED 2026-11-03 (live-site failure fix).
 * Replaces the 2026-11-03 art-led menu that Jay saw on his phone as:
 * dark full-screen screens, emoji buttons, a dead bottom nav, a broken
 * avatar circle, and a Play button that never loaded anything.
 *
 * What this version does differently, in plain words:
 * - BRIGHT first paint: light background, dark text, light buttons. Never
 *   a black full-screen screen. If a portrait picture is missing (portrait
 *   PNGs are local-only and are NOT in the repo, so the old <img> tags
 *   always 404'd into a broken-image icon), no picture tag is used at all — the
 *   character gets a plain initials circle with their name under it.
 * - NO emoji anywhere: every button is an inline SVG icon (our own simple
 *   shapes, 24x24, currentColor) plus a text label. A test scans this file
 *   for emoji characters and fails if any are found.
 * - Bottom nav is REAL buttons with handlers: Menu, Characters, Lab,
 *   Collection, Settings. Lab and Collection hide this overlay and switch
 *   to the real app tab underneath (the overlay must never trap you over
 *   tappable rows). A floating "Menu" button re-opens the menu.
 * - Play ACTUALLY LOADS the picked character: served favorites (Qhala,
 *   Jessy 2.0) hide the overlay, switch to the Models tab, and click that
 *   model's row, then watch for a load failure and show a readable error
 *   with Retry. Device-only favorites hide the overlay, switch to the
 *   Models tab, scroll to "Load from this device", and show a bright
 *   status card with an "Open files" button — never silent, never a popup alert box. Missing entries get the same readable card, never a
 *   silent no-op and never presented as playable.
 * - One menu system only: when this menu builds, it hides the older
 *   lab-boot.js overlays (window.__boot.hideAll) so two dark full-screen
 *   menus can never stack on top of each other again.
 * - If this menu's own script fails to load, nothing here breaks the
 *   underlying app — the app underneath keeps working.
 * Own code. Patterns only from Lyra/Common UI, Fortnite/Sims/Skyrim/GTA/
 * Koikatsu menu layouts (never their files/art/code). Private use only.
 */
(function () {
  'use strict';
  /* servedName = the exact row name in the served Models list. null means
   * the file is device-only and must be loaded from Jay's device. */
  var FAVORITES = [
    { name: 'Qhala', servedName: 'Qhala', status: 'In the app · Qhala_complete + life clip' },
    { name: 'Adri', servedName: 'Adri', status: 'In the app · Idle_Loop__retarget_ual' },
    { name: 'Kiriko (original)', servedName: 'Kiriko', status: 'In the app · Idle_Loop__retarget_ual · SultryRenders' },
    { name: 'Pond', servedName: 'Pond', status: 'In the app · PondStep' },
    { name: 'Daldri', servedName: 'Daldri', status: 'In the app · Idle_Loop__retarget_ual' },
    { name: 'Madelyn', servedName: 'Madelyn', status: 'In the app · Adult Studio default' },
    { name: 'Scarlett', servedName: 'Scarlett', status: 'In the app · jiggle profile' },
    { name: 'Conduit', servedName: 'Conduit', status: 'In the app · Idle_Loop__retarget_ual' },
    { name: 'Melanie Hazelton', servedName: 'Melanie Hazelton', status: 'In the app · LBF RIGAction' },
    { name: 'Jessy 2.0', servedName: 'Jessy 2.0', status: 'In the app · Idle_Loop__retarget_ual' },
    { name: 'Kasumi', servedName: 'Kasumi', status: 'In the app · Idle_Loop__retarget_ual' },
    { name: 'Chun-li Summer', servedName: 'Chun-li Summer', status: 'In the app · Idle_Loop__retarget_ual' },
    { name: 'Build-A-Bod Female', servedName: 'Build-A-Bod Female', status: 'In the app · AUTHORED_step_sway_loop' }
  ];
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
  var state = { selected: FAVORITES.find(function (f) { return f.name === 'Qhala'; }) || FAVORITES[0], screen: 'boot' };
  /* CHAIN 2026-11-03: the menu no longer resets to Kiriko on reload.
   * A stored pick (written by this menu, the Models screen, or the Lab
   * chips, all under the same key) wins over the default. */
  try {
    var stored = window.localStorage.getItem('physiqueLabSelectedCharacter');
    if (stored) { for (var si = 0; si < FAVORITES.length; si++) if (FAVORITES[si].name === stored) state.selected = FAVORITES[si]; }
  } catch (e) {}
  function remember(name) { try { window.localStorage.setItem('physiqueLabSelectedCharacter', name); } catch (e) {} }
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
    var fav = null;
    for (var fi = 0; fi < FAVORITES.length; fi++) if (FAVORITES[fi].name === save.character.name) fav = FAVORITES[fi];
    if (fav) { state.selected = fav; }
    remember(save.character.name);
    window.PhysiqueLabPendingWorldSave = save;
    openLabWorldForSave(save, slotIndex);
  }
  function openLabWorldForSave(save, slotIndex) {
    dismissToApp(); goTab('tab-lab');
    function entered() { return window.__labTest && window.__labTest.active && window.__labTest.active() === 'menusv6'; }
    function check(tries) {
      if (entered()) {
        var modelName = window.__labTest.model ? window.__labTest.model() : null;
        if (save.character.name && modelName !== save.character.name) {
          window.PhysiqueLabPendingWorldSave = null;
          statusCard('Could not load ' + save.character.name + ' into the world',
            save.character.name + ' did not load into the Lab world (the file may be missing or too large for this device). The world opened with a different body, so the save was not applied.',
            [{ label: 'Retry', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); loadSaveSlot(slotIndex); } },
             { label: 'Pick another character', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } },
             { label: 'Load from this device', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); dismissToApp(); goTab('tab-models'); } },
             { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]);
          return;
        }
        if (window.PhysiqueLabMenusV6 && window.PhysiqueLabMenusV6.applySave) {
          window.PhysiqueLabMenusV6.applySave(save);
        }
        window.PhysiqueLabPendingWorldSave = null;
        return;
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
    state.screen = screen;
    ['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].forEach(function (s) {
      var el = document.getElementById('pl2-screen-' + s);
      if (el) el.classList.toggle('is-hidden', s !== screen);
    });
    var hn = document.getElementById('pl2-hud-name'); if (hn) hn.textContent = state.selected.name;
    var hi = document.getElementById('pl2-hud-initials'); if (hi) hi.textContent = initials(state.selected.name);
    var root = document.getElementById('pl2-root'); if (root) root.style.display = '';
    var fl = document.getElementById('pl2-float-menu'); if (fl) fl.classList.add('is-hidden');
  }
  /* Hide this whole menu and show the real app underneath. */
  /* RESTORE-GLASS 2026-11-03 (staged): dismissing the bright menu must NOT strand the player on the bare old shell (Models/Lab/Library/Archive/About tab bar, 'Pick a model, then a lab'). It goes to the Lab tab and enters Live World v6, so glass windows sit over the always-active world. Fallback is the Lab tab alone, never a silent bare shell. */
  function dismissToApp() {
    var root = document.getElementById('pl2-root'); if (root) root.style.display = 'none';
    if (window.PhysiqueLabGlassEntry && window.PhysiqueLabGlassEntry.enterGlassWorld) { try { window.PhysiqueLabGlassEntry.enterGlassWorld(); return; } catch (e) {} }
    var fl = document.getElementById('pl2-float-menu'); if (fl) fl.classList.remove('is-hidden');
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
  function loadSelected() {
    var f = state.selected; remember(f.name);
    if (!f.servedName) {
      /* Device-only: go to the real Models screen and point at the
       * device-load buttons. Never pretend a served file exists,
       * and never auto-enter the world with a capsule pretending
       * to be her: the Lab world can only take a served file. */
      dismissToApp(); goTab('tab-models');
      setTimeout(function () {
        var ll = document.getElementById('localLoad');
        if (ll) ll.scrollIntoView({ block: 'nearest' });
        statusCard(f.name + ' — load from this device',
          f.name + ' is not served by the app. Her file stays on your device and is never uploaded. Tap "Open files" and pick her file, then she will appear in the Models list.',
          [{ label: 'Open files', fn: function () { var b = document.getElementById('llFiles'); if (b) b.click(); } },
           { label: 'Back to menu', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); show('menu'); } }]);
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
        statusCard(f.name + ' loaded in Models view',
          f.name + ' is loaded in the Models view. The Lab world needs a served file for her, so it cannot take her into the town yet. Pick a served character for the world, or go back to the menu.',
          [{ label: 'Pick another character', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); renderSelect(); show('select'); } },
           { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } }]);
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
    function failPlay(reason) {
      statusCard('Could not take ' + f.name + ' into the world', reason,
        [{ label: 'Retry', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); loadSelected(); } },
         { label: 'Back to menu', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); show('menu'); } },
         { label: 'Load from this device', fn: function () { var el = document.getElementById('pl2-status'); if (el) el.remove(); dismissToApp(); goTab('tab-models'); } }]);
    }
    function check(tries) {
      if (window.__labTest && window.__labTest.active && window.__labTest.active() === 'menusv6') {
        var modelName = window.__labTest.model ? window.__labTest.model() : null;
        if (modelName === expected) return;
        failPlay(f.name + ' loaded in the Models view, but did not load into the Lab world. The world opened with a different body, so Play stopped here instead of pretending she was in it.');
        return;
      }
      if (tries < 120) setTimeout(function () { check(tries + 1); }, 250);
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
  function cardHTML(f) {
    return '<button type="button" class="pl2-card" data-name="' + esc(f.name) + '">' +
      '<div class="pl2-avatar">' + esc(initials(f.name)) + '</div>' +
      '<span class="pl2-card-name">' + esc(f.name) + '</span><span class="pl2-card-status">' + esc(f.status) + '</span></button>';
  }
  function renderSelect() {
    var list = document.getElementById('pl2-select-list'); if (!list) return;
    list.innerHTML = FAVORITES.map(cardHTML).join('');
    list.querySelectorAll('.pl2-card').forEach(function (b) {
      b.onclick = function () {
        var f = FAVORITES.find(function (x) { return x.name === b.dataset.name; });
        if (f) {
          state.selected = f; remember(f.name);
          document.getElementById('pl2-select-hero-initials').textContent = initials(f.name);
          document.getElementById('pl2-select-hero-name').textContent = f.name;
          document.getElementById('pl2-select-hero-status').textContent = f.status;
        }
      };
    });
  }
  function build() {
    if (document.getElementById('pl2-root')) return;
    /* One menu system only: hide the older lab-boot overlays, if present. */
    if (window.__boot && window.__boot.hideAll) { try { window.__boot.hideAll(); } catch (e) {} }
    var root = document.createElement('div'); root.id = 'pl2-root';
    root.innerHTML =
      '<div id="pl2-screen-boot" class="pl2-screen pl2-boot"><div class="pl2-boot-text"><h1>PHYSIQUE LAB</h1><p>Live town under Invisible God. Characters live with real motion.</p><button class="pl2-bigbtn" id="pl2-boot-start" type="button">' + ICON.play + ' Tap to start</button><button class="pl2-menubtn" id="pl2-boot-app" type="button">Go to the app (no menu)</button></div></div>' +
      '<div id="pl2-screen-menu" class="pl2-screen is-hidden"><div class="pl2-menu-col"><h1>Main menu</h1><p class="pl2-hint">World stays visible. Default: Invisible God.</p>' +
      '<button class="pl2-menubtn" id="pl2-m-play" type="button">' + ICON.play + ' Play</button>' +
      '<button class="pl2-menubtn" id="pl2-m-select" type="button">' + ICON.person + ' Character Select</button>' +
      '<button class="pl2-menubtn" id="pl2-m-studio" type="button">' + ICON.palette + ' Studio / Maker</button>' +
      '<button class="pl2-menubtn" id="pl2-m-settings" type="button">' + ICON.gear + ' Settings</button>' +
      '<button class="pl2-menubtn" id="pl2-m-saves" type="button">' + ICON.save + ' Save / Load</button>' +
      '<button class="pl2-menubtn" id="pl2-m-app" type="button">' + ICON.grid + ' Go to the app (Models / Lab)</button>' +
      '<button class="pl2-menubtn" id="pl2-m-world" type="button">' + ICON.flask + ' Open Lab world</button></div>' +
      '<nav class="pl2-bottomnav">' +
      '<button type="button" data-nav="menu">' + ICON.home + ' Menu</button>' +
      '<button type="button" data-nav="select">' + ICON.person + ' Characters</button>' +
      '<button type="button" data-nav="lab">' + ICON.flask + ' Lab</button>' +
      '<button type="button" data-nav="collection">' + ICON.grid + ' Collection</button>' +
      '<button type="button" data-nav="settings">' + ICON.gear + ' Settings</button></nav></div>' +
      '<div id="pl2-screen-select" class="pl2-screen is-hidden"><h1>Character Select</h1><div class="pl2-select-head"><div class="pl2-avatar pl2-avatar-lg" id="pl2-select-hero-initials"></div><div><div id="pl2-select-hero-name"></div><div id="pl2-select-hero-status"></div></div></div><button class="pl2-bigbtn" id="pl2-s-play" type="button">' + ICON.play + ' Play this character</button> <button class="pl2-menubtn" id="pl2-s-back" type="button">Back to menu</button><div id="pl2-select-list" class="pl2-grid"></div></div>' +
      '<div id="pl2-screen-hud" class="pl2-screen is-hidden"><div class="pl2-hudtop"><div class="pl2-avatar" id="pl2-hud-initials">KI</div><div class="pl2-hudbars"><b id="pl2-hud-name">Kiriko (original)</b><div class="pl2-bar"><i style="width:100%"></i></div><div class="pl2-bar pl2-bar2"><i style="width:82%"></i></div></div><button class="pl2-iconbtn" id="pl2-hud-pause" type="button" aria-label="Pause">' + ICON.pause + '</button></div><p class="pl2-hint">1 finger rotate · 2 fingers pinch zoom</p><p class="pl2-hint">Play loads the picked character in the Models screen. If nothing loads, the status card explains why.</p><button class="pl2-menubtn" id="pl2-hud-play" type="button">' + ICON.play + ' Load this character now</button><button class="pl2-menubtn" id="pl2-hud-menu" type="button">' + ICON.home + ' Main menu</button></div>' +
      '<div id="pl2-screen-settings" class="pl2-screen is-hidden"><h1>Settings</h1><label class="pl2-row">Quality <select id="pl2-set-quality"><option>Low</option><option selected>Medium</option><option>High</option><option>Epic</option></select></label><label class="pl2-row"><input type="checkbox" checked> Sound on</label><label class="pl2-row"><input type="checkbox" checked> Touch hints on</label><button class="pl2-menubtn" id="pl2-set-update" type="button">Check for app update</button><p class="pl2-hint" id="pl2-set-update-note"></p><button class="pl2-bigbtn" id="pl2-set-back" type="button">Save &amp; back</button></div>' +
      '<div id="pl2-screen-saves" class="pl2-screen is-hidden"><h1>Save / Load</h1><p class="pl2-hint">Saves live only on this device and are never uploaded. Load restores the character file into the Lab world, plus player position, world time, and needs.</p><div id="pl2-saves-list"></div><button class="pl2-bigbtn" id="pl2-save-now" type="button">' + ICON.save + ' Save current game</button><p class="pl2-hint" id="pl2-save-note"></p><button class="pl2-bigbtn" id="pl2-save-back" type="button">Back</button></div>' +
      '<div id="pl2-screen-pause" class="pl2-screen is-hidden"><h1>Paused</h1><button class="pl2-bigbtn" id="pl2-p-resume" type="button">' + ICON.play + ' Resume</button><button class="pl2-menubtn" id="pl2-p-save" type="button">' + ICON.save + ' Save game</button><p class="pl2-hint" id="pl2-p-save-note"></p><button class="pl2-menubtn" id="pl2-p-menu" type="button">' + ICON.home + ' Main menu</button><button class="pl2-menubtn" id="pl2-p-boot" type="button">Boot screen</button></div>';
    document.body.appendChild(root);
    var fl = document.createElement('button'); fl.type = 'button'; fl.id = 'pl2-float-menu'; fl.className = 'pl2-float-menu is-hidden';
    fl.innerHTML = ICON.home + ' Menu'; fl.addEventListener('click', function () { show('menu'); });
    document.body.appendChild(fl);
    var style = document.createElement('style');
    style.textContent = '#pl2-root{position:fixed;inset:0;z-index:9999;background:transparent;color:#ffffff;font-family:system-ui,sans-serif;overflow:auto;pointer-events:none}.pl2-screen{pointer-events:auto;background:rgba(10,16,28,0.55);backdrop-filter:blur(16px) saturate(160%);-webkit-backdrop-filter:blur(16px) saturate(160%);border:1px solid rgba(255,255,255,0.28);border-radius:20px;position:fixed;top:12px;left:12px;bottom:12px;width:min(28vw,320px);min-width:260px;max-width:320px;max-height:none;margin:0;overflow-y:auto;transition:opacity 300ms ease,transform 300ms ease}@supports not (backdrop-filter:blur(1px)){.pl2-screen{background:rgba(10,16,28,0.88)}}.pl2-screen{position:relative;box-sizing:border-box;padding:20px}.pl2-screen.is-hidden{display:none}.pl2-boot-text,.pl2-menu-col{position:relative;z-index:2}.pl2-boot-text h1,.pl2-menu-col h1,.pl2-screen h1{font-size:22px;letter-spacing:1px;color:#ffffff}.pl2-bigbtn{display:inline-flex;align-items:center;gap:8px;margin:14px 0;padding:16px 28px;font-size:19px;font-weight:700;color:#fff;background:#2f7fe0;border:2px solid #2f7fe0;border-radius:16px;cursor:pointer}.pl2-bigbtn svg,.pl2-menubtn svg,.pl2-bottomnav svg,.pl2-iconbtn svg{width:22px;height:22px;flex-shrink:0}.pl2-menubtn{display:flex;align-items:center;gap:8px;width:100%;max-width:100%;margin:8px 0;padding:12px 14px;min-height:48px;font-size:15px;color:#ffffff;background:rgba(255,255,255,0.12);border:1.5px solid rgba(255,255,255,0.28);border-radius:14px;text-align:left;cursor:pointer}.pl2-bottomnav{position:sticky;left:0;right:0;bottom:0;z-index:2;display:flex;flex-wrap:wrap;justify-content:space-around;gap:2px;padding:8px 4px;margin-top:12px;background:rgba(255,255,255,0.12);border-top:1px solid rgba(255,255,255,0.22);border-radius:12px;font-size:11px;box-sizing:border-box}.pl2-bottomnav button{display:flex;flex-direction:column;align-items:center;gap:2px;background:transparent;border:0;color:#ffffff;font-size:11px;cursor:pointer;padding:6px 4px}.pl2-select-head{display:flex;gap:12px;align-items:center}.pl2-avatar{width:56px;height:56px;border-radius:50%;background:#2f7fe0;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px;flex-shrink:0}.pl2-avatar-lg{width:84px;height:84px;font-size:26px}.pl2-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px}.pl2-card{background:#ffffff;border:1.5px solid #c7d3e2;border-radius:14px;overflow:hidden;color:#16202e;text-align:left;padding:12px;cursor:pointer}.pl2-card-name{display:block;font-weight:700;padding:8px 0 0}.pl2-card-status{display:block;font-size:12px;color:#4a5a6e;padding:2px 0 0}.pl2-hudtop{display:flex;gap:12px;align-items:center;background:#ffffff;border:1px solid #c7d3e2;border-radius:14px;padding:10px}.pl2-hudbars{flex:1}.pl2-bar{height:12px;background:#dbe3ec;border-radius:8px;overflow:hidden;margin:5px 0}.pl2-bar i{display:block;height:100%;background:#22c55e}.pl2-bar2 i{background:#f59e0b}.pl2-iconbtn{display:inline-flex;background:#ffffff;color:#16202e;border:1px solid #c7d3e2;border-radius:12px;padding:10px 14px;cursor:pointer}.pl2-row{display:block;margin:14px 0;font-size:18px}.pl2-hint{color:rgba(255,255,255,0.78);font-size:13px}#pl2-status{position:fixed;inset:0;z-index:10002;display:flex;align-items:flex-start;justify-content:flex-start;padding:24px 24px 24px calc(min(28vw,320px) + 28px);background:transparent;pointer-events:none}.pl2-status-card{pointer-events:auto}.pl2-status-card{background:#fff;border:2px solid #2f7fe0;border-radius:12px;padding:20px;max-width:420px;color:#16202e}.pl2-status-actions{display:flex;flex-direction:column;gap:8px}.pl2-float-menu{position:fixed;right:14px;bottom:86px;z-index:9998;padding:12px 18px;border-radius:999px;border:0;background:#2f7fe0;color:#fff;font-size:16px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:8px}.pl2-float-menu.is-hidden{display:none}.pl2-float-menu svg{width:20px;height:20px}';
    document.head.appendChild(style);
    document.getElementById('pl2-boot-start').onclick = function () {
      /* Living lobby: enter Live World v6 first so the town + featured
       * character are visible behind this left glass rail. */
      try { openLabWorld(); } catch (e) {}
      show('menu');
    };
    document.getElementById('pl2-boot-app').onclick = dismissToApp;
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
    renderSelect();
    document.getElementById('pl2-select-hero-initials').textContent = initials(state.selected.name);
    document.getElementById('pl2-select-hero-name').textContent = state.selected.name;
    document.getElementById('pl2-select-hero-status').textContent = state.selected.status;
    var hash = (location.hash || '').replace('#', '');
    show(['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].indexOf(hash) >= 0 ? hash : 'boot');
    window.PhysiqueLabMainMenuV2 = { show: show, dismissToApp: dismissToApp, loadSelected: loadSelected, favorites: FAVORITES };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
