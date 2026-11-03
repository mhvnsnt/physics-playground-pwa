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
    { name: 'Adri', servedName: null, status: 'Load from this device' },
    { name: 'Kiriko (original)', servedName: null, status: 'Load from this device · SultryRenders' },
    { name: 'Qhala', servedName: 'Qhala', status: 'Preview model in app · final phone GLB remains device-only' },
    { name: 'Daldri', servedName: null, status: 'Load from this device' },
    { name: 'Conduit', servedName: null, status: 'Load from this device' },
    { name: 'Melanie Hazelton', servedName: null, status: 'Load from this device' },
    { name: 'Jessy 2.0', servedName: null, status: 'Load from this device' },
    { name: 'Kasumi', servedName: null, status: 'Load from this device' },
    { name: 'Chun-li Summer', servedName: null, status: 'Load from this device' }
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
  var state = { selected: FAVORITES[1], screen: 'boot' };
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
  function dismissToApp() {
    var root = document.getElementById('pl2-root'); if (root) root.style.display = 'none';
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
    var f = state.selected;
    if (!f.servedName) {
      /* Device-only: go to the real Models screen and point at the
       * device-load buttons. Never pretend a served file exists. */
      /* Keep the bright menu as the active UI. The hidden Models view is
       * already mounted underneath, so the real file picker can be invoked
       * from this top-level status card without exposing the old shell. */
      setTimeout(function () {
        var ll = document.getElementById('localLoad');
        if (ll) ll.scrollIntoView({ block: 'nearest' });
        statusCard(f.name + ' — load from this device',
          f.name + ' is not served by the app. Her file stays on your device and is never uploaded. Tap "Open files" and pick her file, then she will appear in the Models list.',
          [{ label: 'Open files', fn: function () { var b = document.getElementById('llFiles'); if (b) b.click(); } },
           { label: 'Back to menu', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); show('menu'); } }]);
      }, 150);
      return;
    }
    /* Served: click the real Models row behind the menu. The bright
     * menu remains the active UI until the world itself is ready. */
    var tries = 0;
    (function tick() {
      if (clickModelChip(f.servedName)) { watchLoad(f); return; }
      if (++tries < 40) setTimeout(tick, 250);
      else statusCard('Could not open ' + f.name,
        'Her row did not appear in the Models list. Tap Retry to try again, or load her file from this device.',
        [{ label: 'Retry', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); loadSelected(); } }]);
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
           { label: 'Load from this device', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); var ll = document.getElementById('localLoad'); if (ll) ll.scrollIntoView({ block: 'nearest' }); } }]);
        return;
      }
      if (text.indexOf('loaded') >= 0 || text.indexOf('meshes') >= 0) {
        /* NAV-RECOVERY 2026-11-03: a loaded viewer model is not the world.
         * Before this fix Play ended here, on the Models screen, and the
         * Lab world was never entered. Offer the world explicitly. */
        statusCard(f.name + ' loaded — open the Lab world',
          f.name + ' is loaded in the Models view. Tap "Open Lab world" to take her into the live town world, with figures, a D-pad, and working menus.',
          [{ label: 'Open Lab world', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); openLabWorld(); } },
           { label: 'Load final file from this device', fn: function () {
             var picker = document.getElementById('llFiles');
             if (picker) picker.click();
           } }]);
        return;
      }
      if (++seen < 120) {
        setTimeout(tick, 250);
      } else {
        statusCard('Still loading ' + f.name,
          'The model did not finish within 30 seconds. Check your connection, then tap Retry. You can also load the final file from this device.',
          [{ label: 'Retry', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); loadSelected(); } },
           { label: 'Load from this device', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); goTab('tab-models'); var ll = document.getElementById('localLoad'); if (ll) ll.scrollIntoView({ block: 'nearest' }); } }]);
      }
    })();
  }
  /* One world-entry transaction: load both lazy feature groups, refresh the
   * Lab registry, load the selected model into the Lab's own Three.js scene,
   * enter Live World v6, and verify that the world actually built figures. */
  function openLabWorld() {
    /* Switch the underlying app to Lab first, while the bright menu still
     * covers the old shell; only dismiss after the destination is selected. */
    if (!goTab('tab-lab')) { retryCard('The Lab tab is missing from the app shell.'); return; }
    dismissToApp();

    function retryCard(message, extraActions) {
      var actions = [{ label: 'Retry', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); openLabWorld(); } }];
      (extraActions || []).forEach(function (action) { actions.push(action); });
      statusCard('Lab world is not ready',
        message || 'The world did not finish loading. Tap Retry to try again.', actions);
    }
    function verifyWorld(attempt) {
      var lab = window.PhysicsLab;
      var worldState = lab && lab.getLabState ? lab.getLabState('menusv6') : null;
      var active = lab && lab.getActiveLabName ? lab.getActiveLabName() : null;
      var ready = active === 'menusv6' && worldState &&
        worldState.renderState === 'ready' && worldState.frameCount > 0 &&
        worldState.townObjectCount >= 20 && worldState.npcFigureCount >= 1 &&
        worldState.figureCount >= 2 &&
        worldState.playerModelName === state.selected.name && worldState.playerModelAttached &&
        worldState.playerModelMeshes > 0 && worldState.playerModelBones > 0;
      if (ready) return;
      if (attempt < 20) { setTimeout(function () { verifyWorld(attempt + 1); }, 100); return; }
      retryCard('The Live World v6 entry point ran, but the town, figures, or selected character did not pass its ready check. Tap Retry; no incomplete world is being reported as playable.');
    }
    function enterWorld() {
      var lab = window.PhysicsLab;
      if (!lab || typeof lab.enterLab !== 'function') { retryCard('The Lab controller did not finish loading. Tap Retry to reload the Lab features.'); return; }
      var menus = window.PhysicsLabMenusV6;
      if (menus && typeof menus.setPlayerCharacter === 'function') menus.setPlayerCharacter(state.selected.name);
      var entered = lab.enterLab('menusv6');
      if (!entered || lab.getActiveLabName() !== 'menusv6') { retryCard('Live World v6 did not register as an enterable Lab. Tap Retry to try again.'); return; }
      verifyWorld(0);
    }
    function loadSelectedIntoLab() {
      var lab = window.PhysicsLab;
      if (!lab || typeof lab.selectModelByName !== 'function') { retryCard('The Lab model handoff is not available yet. Reload the app and tap Retry.'); return; }
      var selectedName = state.selected.name;
      function loadServedPreview() {
        var servedName = state.selected.servedName;
        if (!servedName) {
          retryCard('This character is device-only and no matching local file is available yet. Use Load from this device first; the app will not substitute a placeholder player.');
          return;
        }
        if (lab.getCurrentModelName() === servedName) { enterWorld(); return; }
        var done = false;
        var timeout = setTimeout(function () {
          if (!done) { done = true; retryCard('The selected preview did not finish loading into the Lab scene within 30 seconds. Tap Retry to try again.'); }
        }, 30000);
        var started = lab.selectModelByName(servedName, function (ok) {
          if (done) return;
          done = true; clearTimeout(timeout);
          if (!ok || lab.getCurrentModelName() !== servedName) { retryCard('The selected preview could not be loaded into the Lab scene. Tap Retry or load the final file from this device.'); return; }
          enterWorld();
        });
        if (!started && !done) { done = true; clearTimeout(timeout); retryCard('The selected preview is not in the Lab model registry. Tap Retry.'); }
      }
      function tryLocalModel() {
        var local = window.PhysiqueLabLocalModels;
        if (!local) { loadServedPreview(); return; }
        var finished = false;
        var timer = setTimeout(function () {
          if (!finished) {
            finished = true;
            retryCard('The device-only character file has not finished loading into the Lab. No preview or placeholder has been substituted. Tap Retry to try again.');
          }
        }, 30000);
        function usePreviewAction() {
          return { label: 'Use served preview instead', fn: function () {
            var s = document.getElementById('pl2-status'); if (s) s.remove();
            loadServedPreview();
          } };
        }
        function onImported(ok, reason) {
          if (finished) return;
          finished = true; clearTimeout(timer);
          if (ok && lab.getCurrentModelName() === selectedName) { enterWorld(); return; }
          if (reason === 'not-found') { loadServedPreview(); return; }
          retryCard('A matching device-only file was found but could not be loaded (' + (reason || 'unknown error') + '). The app has not silently switched to the public preview.',
            [usePreviewAction()]);
        }
        if (local.isCurrentMatch && local.isCurrentMatch(selectedName) &&
            local.importCurrentToLab) {
          var currentStarted = local.importCurrentToLab(selectedName, onImported);
          if (currentStarted || finished) return;
        }
        if (local.importStoredMatching) {
          local.importStoredMatching(selectedName, selectedName, onImported);
          return;
        }
        finished = true; clearTimeout(timer); loadServedPreview();
      }
      tryLocalModel();
    }
    if (!window.PerfLoad || typeof window.PerfLoad.loadGroup !== 'function') {
      retryCard('The performance loader is missing. The Lab features cannot be opened safely.');
      return;
    }
    Promise.all([window.PerfLoad.loadGroup('lab-menus'), window.PerfLoad.loadGroup('physics')])
      .then(function () {
        if (window.PerfLoad.refreshLabPicker) window.PerfLoad.refreshLabPicker();
        else if (window.__labPickerRefresh) window.__labPickerRefresh();
        loadSelectedIntoLab();
      })
      .catch(function (e) { retryCard('A Lab feature failed to load: ' + (e && e.message ? e.message : 'network or script error') + '. Tap Retry.'); });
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
          state.selected = f;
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
      '<div id="pl2-screen-boot" class="pl2-screen pl2-boot"><div class="pl2-boot-text"><h1>PHYSIQUE LAB</h1><p>Private 3D physics sandbox</p><button class="pl2-bigbtn" id="pl2-boot-start" type="button">' + ICON.play + ' Tap to start</button><button class="pl2-menubtn" id="pl2-boot-app" type="button">Go to the app (no menu)</button></div></div>' +
      '<div id="pl2-screen-menu" class="pl2-screen is-hidden"><div class="pl2-menu-col"><h1>Main menu</h1>' +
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
      '<div id="pl2-screen-select" class="pl2-screen is-hidden"><h1>Character Select</h1><div class="pl2-select-head"><div class="pl2-avatar pl2-avatar-lg" id="pl2-select-hero-initials">KI</div><div><div id="pl2-select-hero-name">Kiriko (original)</div><div id="pl2-select-hero-status">Load from this device · SultryRenders</div></div></div><button class="pl2-bigbtn" id="pl2-s-play" type="button">' + ICON.play + ' Play this character</button> <button class="pl2-menubtn" id="pl2-s-back" type="button">Back to menu</button><div id="pl2-select-list" class="pl2-grid"></div></div>' +
      '<div id="pl2-screen-hud" class="pl2-screen is-hidden"><div class="pl2-hudtop"><div class="pl2-avatar" id="pl2-hud-initials">KI</div><div class="pl2-hudbars"><b id="pl2-hud-name">Kiriko (original)</b><div class="pl2-bar"><i style="width:100%"></i></div><div class="pl2-bar pl2-bar2"><i style="width:82%"></i></div></div><button class="pl2-iconbtn" id="pl2-hud-pause" type="button" aria-label="Pause">' + ICON.pause + '</button></div><p class="pl2-hint">1 finger rotate · 2 fingers pinch zoom</p><p class="pl2-hint">Play loads the picked character in the Models screen. If nothing loads, the status card explains why.</p><button class="pl2-menubtn" id="pl2-hud-play" type="button">' + ICON.play + ' Load this character now</button><button class="pl2-menubtn" id="pl2-hud-menu" type="button">' + ICON.home + ' Main menu</button></div>' +
      '<div id="pl2-screen-settings" class="pl2-screen is-hidden"><h1>Settings</h1><label class="pl2-row">Quality <select id="pl2-set-quality"><option>Low</option><option selected>Medium</option><option>High</option><option>Epic</option></select></label><label class="pl2-row"><input type="checkbox" checked> Sound on</label><label class="pl2-row"><input type="checkbox" checked> Touch hints on</label><button class="pl2-menubtn" id="pl2-set-update" type="button">Check for app update</button><p class="pl2-hint" id="pl2-set-update-note"></p><button class="pl2-bigbtn" id="pl2-set-back" type="button">Save &amp; back</button></div>' +
      '<div id="pl2-screen-saves" class="pl2-screen is-hidden"><h1>Save / Load</h1><p class="pl2-row">No saves yet in this demo. Play, then save here.</p><button class="pl2-bigbtn" id="pl2-save-back" type="button">Back</button></div>' +
      '<div id="pl2-screen-pause" class="pl2-screen is-hidden"><h1>Paused</h1><button class="pl2-bigbtn" id="pl2-p-resume" type="button">' + ICON.play + ' Resume</button><button class="pl2-menubtn" id="pl2-p-menu" type="button">' + ICON.home + ' Main menu</button><button class="pl2-menubtn" id="pl2-p-boot" type="button">Boot screen</button></div>';
    document.body.appendChild(root);
    var fl = document.createElement('button'); fl.type = 'button'; fl.id = 'pl2-float-menu'; fl.className = 'pl2-float-menu is-hidden';
    fl.innerHTML = ICON.home + ' Menu'; fl.addEventListener('click', function () { show('menu'); });
    document.body.appendChild(fl);
    var style = document.createElement('style');
    style.textContent = '#pl2-root{position:fixed;inset:0;z-index:9999;background:#e8eef6;color:#16202e;font-family:system-ui,sans-serif;overflow:auto}.pl2-screen{position:relative;min-height:100%;padding:20px;box-sizing:border-box}.pl2-screen.is-hidden{display:none}.pl2-boot-text,.pl2-menu-col{position:relative;z-index:2;padding-top:30vh}.pl2-boot-text h1,.pl2-menu-col h1,.pl2-screen h1{font-size:34px;letter-spacing:2px;color:#16202e}.pl2-bigbtn{display:inline-flex;align-items:center;gap:8px;margin:14px 0;padding:16px 28px;font-size:19px;font-weight:700;color:#fff;background:#2f7fe0;border:2px solid #2f7fe0;border-radius:16px;cursor:pointer}.pl2-bigbtn svg,.pl2-menubtn svg,.pl2-bottomnav svg,.pl2-iconbtn svg{width:22px;height:22px;flex-shrink:0}.pl2-menubtn{display:flex;align-items:center;gap:10px;width:100%;max-width:420px;margin:10px 0;padding:15px 18px;font-size:18px;color:#16202e;background:#ffffff;border:1.5px solid #2f7fe0;border-radius:14px;text-align:left;cursor:pointer}.pl2-bottomnav{position:absolute;left:0;right:0;bottom:0;z-index:2;display:flex;justify-content:space-around;gap:2px;padding:12px 4px;background:#ffffff;border-top:1px solid #c7d3e2;font-size:11px;box-sizing:border-box}.pl2-bottomnav button{display:flex;flex-direction:column;align-items:center;gap:2px;background:transparent;border:0;color:#16202e;font-size:11px;cursor:pointer;padding:6px 4px}.pl2-select-head{display:flex;gap:12px;align-items:center}.pl2-avatar{width:56px;height:56px;border-radius:50%;background:#2f7fe0;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px;flex-shrink:0}.pl2-avatar-lg{width:84px;height:84px;font-size:26px}.pl2-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px}.pl2-card{background:#ffffff;border:1.5px solid #c7d3e2;border-radius:14px;overflow:hidden;color:#16202e;text-align:left;padding:12px;cursor:pointer}.pl2-card-name{display:block;font-weight:700;padding:8px 0 0}.pl2-card-status{display:block;font-size:12px;color:#4a5a6e;padding:2px 0 0}.pl2-hudtop{display:flex;gap:12px;align-items:center;background:#ffffff;border:1px solid #c7d3e2;border-radius:14px;padding:10px}.pl2-hudbars{flex:1}.pl2-bar{height:12px;background:#dbe3ec;border-radius:8px;overflow:hidden;margin:5px 0}.pl2-bar i{display:block;height:100%;background:#22c55e}.pl2-bar2 i{background:#f59e0b}.pl2-iconbtn{display:inline-flex;background:#ffffff;color:#16202e;border:1px solid #c7d3e2;border-radius:12px;padding:10px 14px;cursor:pointer}.pl2-row{display:block;margin:14px 0;font-size:18px}.pl2-hint{color:#4a5a6e}#pl2-status{position:fixed;inset:0;z-index:10002;display:flex;align-items:center;justify-content:center;padding:24px;background:rgba(232,238,246,.92)}.pl2-status-card{background:#fff;border:2px solid #2f7fe0;border-radius:12px;padding:20px;max-width:420px;color:#16202e}.pl2-status-actions{display:flex;flex-direction:column;gap:8px}.pl2-float-menu{position:fixed;right:14px;bottom:86px;z-index:9998;padding:12px 18px;border-radius:999px;border:0;background:#2f7fe0;color:#fff;font-size:16px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:8px}.pl2-float-menu.is-hidden{display:none}.pl2-float-menu svg{width:20px;height:20px}';
    document.head.appendChild(style);
    document.getElementById('pl2-boot-start').onclick = function () { show('menu'); };
    document.getElementById('pl2-boot-app').onclick = dismissToApp;
    document.getElementById('pl2-m-play').onclick = loadSelected;
    document.getElementById('pl2-m-select').onclick = function () { renderSelect(); show('select'); };
    document.getElementById('pl2-m-studio').onclick = function () { openLabWorld(); };
    document.getElementById('pl2-m-world').onclick = function () { openLabWorld(); };
    document.getElementById('pl2-m-settings').onclick = function () { show('settings'); };
    document.getElementById('pl2-m-saves').onclick = function () { show('saves'); };
    document.getElementById('pl2-m-app').onclick = function () { dismissToApp(); goTab('tab-models'); };
    document.getElementById('pl2-s-play').onclick = loadSelected;
    document.getElementById('pl2-s-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-hud-pause').onclick = function () { show('pause'); };
    document.getElementById('pl2-hud-play').onclick = loadSelected;
    document.getElementById('pl2-hud-menu').onclick = function () { show('menu'); };
    document.getElementById('pl2-set-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-save-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-p-resume').onclick = function () { show('hud'); };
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
    window.addEventListener('physique:local-model-ready', function (event) {
      var name = event && event.detail && event.detail.name ? event.detail.name : '';
      if (!name || (String(name).toLowerCase().indexOf(String(state.selected.name).toLowerCase()) < 0 &&
          !(state.selected.name === 'Qhala' && /qhala/i.test(name)))) return;
      statusCard(state.selected.name + ' device-only file ready',
        'This model is stored in this device browser only. Open Lab world will prefer this local file; it is not uploaded.',
        [{ label: 'Open Lab world', fn: openLabWorld },
         { label: 'Dismiss', fn: function () { var s = document.getElementById('pl2-status'); if (s) s.remove(); } }]);
    });
    var hash = (location.hash || '').replace('#', '');
    show(['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].indexOf(hash) >= 0 ? hash : 'boot');
    window.PhysiqueLabMainMenuV2 = { show: show, dismissToApp: dismissToApp, loadSelected: loadSelected, favorites: FAVORITES };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
