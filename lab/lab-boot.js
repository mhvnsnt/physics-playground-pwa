/* Physique Lab — boot screen, main menu, favorites-first (2026-11-03).
 * LIVE FIX 2026-11-03: bright theme (was #0d1117 dark full-screen) and a
 * 'Go to the app' button that dismisses these overlays, so they can never
 * trap the user over the Models/Lab rows. When the fixed main menu
 * (lab-mainmenu-v2.js) loads, it hides these overlays outright, so only
 * one menu system is ever on screen.
 * Plain-language version of what this does:
 * - Shows a boot screen first: "Physique Lab", one big "Tap to start" button.
 * - Then shows a main menu: Play, Character Select, Studio/Maker, Settings.
 * - Character Select and the top of the Models list both show Jay's
 *   favorites FIRST, in his confirmed order, instead of Scarlett first.
 * - Honest limit, corrected 2026-11-05: all nine favorites are served
 *   in the repo (content/models.json, landed 2026-11-04). The old note
 *   saying only Qhala was served was stale and is removed.
 * Vanilla JS, no build step. Safe to load last: it only adds overlays
 * and one favorites box; it never rewrites the served model list. */
(function () {
  'use strict';
  /* SINGLE BOOT PATH 2026-11-05 (P0-1): lab-mainmenu-v2.js owns the
   * boot. If its script tag is on the page, v2 is the menu — do NOT
   * build the v1 overlays at all, return before any node is created.
   * The tag check works because both files are defer scripts: they
   * run after the page is parsed, so v2's <script> tag is already in
   * the DOM when this file runs (v2 loads after v1 in index.html).
   * v2 also hides AND removes any v1 nodes if they somehow exist.
   * If v2's script tag is ever removed from the page, v1 builds
   * again as the fallback menu — it is not deleted, only stood down.
   * Trade-off, stated plainly: if v2's file itself failed to load
   * (404), no menu appears at all and the player lands on the bare
   * app tabs, which still work. v2 is a local file in the same
   * deploy, so a 404 there would mean the deploy itself is broken. */
  if (document.querySelector('script[src*="lab-mainmenu-v2"]') ||
      document.getElementById('pl2-root') || window.PhysiqueLabMainMenuV2) return;
  var FAVORITES = [
    { name: 'Adri', servedName: 'Adri', note: 'In the app' },
    { name: 'Kiriko', servedName: 'Kiriko', note: 'Original, SultryRenders — In the app' },
    { name: 'Qhala', servedName: 'Qhala', note: 'In the app' },
    { name: 'Daldri', servedName: 'Daldri', note: 'In the app' },
    { name: 'Conduit', servedName: 'Conduit', note: 'In the app' },
    { name: 'Melanie Hazelton', servedName: 'Melanie Hazelton', note: 'In the app' },
    { name: 'Jessy 2.0', servedName: 'Jessy 2.0', note: 'In the app' },
    { name: 'Kasumi', servedName: 'Kasumi', note: 'In the app' },
    { name: 'Chun-li Summer', servedName: 'Chun-li Summer', note: 'In the app' }
  ];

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
  function openFavorite(f) {
    hideAll();
    goTab('tab-models');
    if (f.servedName) {
      // The model list may still be rendering; retry briefly.
      var tries = 0;
      (function tick() {
        if (clickModelChip(f.servedName)) return;
        if (++tries < 20) setTimeout(tick, 250);
      })();
    } else {
      var ll = document.getElementById('localLoad');
      if (ll) ll.scrollIntoView({ block: 'nearest' });
      var toast = document.getElementById('modelToast');
      if (toast) { toast.textContent = f.name + ' — load her file from this device.'; toast.classList.add('show'); setTimeout(function () { toast.classList.remove('show'); }, 2500); }
    }
  }
  function favRow(f, rank) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'fav-row';
    b.setAttribute('data-fav', f.name);
    var tag = document.createElement('span'); tag.className = 'fav-rank'; tag.textContent = rank + '.';
    var nm = document.createElement('span'); nm.className = 'fav-name'; nm.textContent = f.name;
    var nt = document.createElement('span'); nt.className = 'fav-note'; nt.textContent = f.note;
    b.append(tag, nm, nt);
    b.addEventListener('click', function () { openFavorite(f); });
    return b;
  }

  var style = document.createElement('style');
  style.textContent = [
    '.pl-overlay{position:fixed;inset:0;z-index:9999;background:#e8eef6;color:#16202e;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:24px;text-align:center}',
    '.pl-overlay.is-hidden{display:none}',
    '.pl-logo{width:96px;height:96px;border-radius:50%;border:3px solid #58a6ff;display:flex;align-items:center;justify-content:center;font-size:44px}',
    '.pl-title{font-size:34px;font-weight:700;margin:0}',
    '.pl-sub{color:#4a5a6e;max-width:320px}',
    '.pl-big{font-size:20px;padding:16px 28px;border-radius:12px;border:0;background:#2f7fe0;color:#ffffff;font-weight:700;cursor:pointer}',
    '.pl-menu-btn{width:min(320px,88vw);font-size:19px;padding:15px;border-radius:12px;border:1.5px solid #2f7fe0;background:#ffffff;color:#16202e;cursor:pointer}',
    '.pl-menu-btn.primary{background:#2f7fe0;color:#ffffff;border:0;font-weight:700}',
    '.pl-panel{width:min(360px,92vw);max-height:78vh;overflow:auto;text-align:left}',
    '.fav-box{border:1px solid #c7d3e2;border-radius:12px;padding:10px 12px;margin-bottom:12px;background:#ffffff}',
    '.fav-box h3{margin:0 0 8px;font-size:15px}',
    '.fav-box p{margin:0 0 8px;color:#4a5a6e;font-size:13px}',
    '.fav-row{display:flex;gap:8px;align-items:center;width:100%;text-align:left;padding:9px 6px;border:0;border-bottom:1px solid #dbe3ec;background:transparent;color:#16202e;cursor:pointer}',
    '.fav-rank{color:#2f7fe0;font-weight:700;min-width:22px}',
    '.fav-name{font-weight:600}',
    '.fav-note{margin-left:auto;color:#4a5a6e;font-size:12px;text-align:right}',
    '.pl-menu-open{margin-left:auto;background:#ffffff;border:1px solid #c7d3e2;color:#16202e;border-radius:8px;padding:6px 10px;cursor:pointer}',
    /* Portrait fix: without this, the Models 3D window collapses to ~0px
     * tall on a phone held upright, because the side panel below it is
     * tall. Give it a real height so the model is actually visible. */
    '#tab-models .canvas-wrap{flex:0 0 38vh;min-height:38vh}'
  ].join('\n');
  document.head.appendChild(style);

  function overlay(id, inner) {
    var d = document.createElement('div');
    d.id = id; d.className = 'pl-overlay';
    d.innerHTML = inner;
    document.body.appendChild(d);
    return d;
  }
  var boot = overlay('plBoot', '<div class="pl-logo">◎</div><h1 class="pl-title">Physique Lab</h1><p class="pl-sub">Your private 3D physics sandbox. Tap to start.</p><button class="pl-big" id="plStart" type="button">Tap to start</button><p class="pl-sub">Models stay on your device unless you load them.</p>');
  var menu = overlay('plMenu', '<h1 class="pl-title">Main menu</h1><button class="pl-menu-btn primary" id="plPlay" type="button">Play</button><button class="pl-menu-btn" id="plChars" type="button">Character Select</button><button class="pl-menu-btn" id="plStudio" type="button">Studio / Maker</button><button class="pl-menu-btn" id="plSettings" type="button">Settings</button><button class="pl-menu-btn" id="plGoApp" type="button">Go to the app (Models / Lab)</button>');
  menu.classList.add('is-hidden');
  var chars = overlay('plChars', '<div class="pl-panel"><h1 class="pl-title">Character Select</h1><p class="pl-sub">Your favorites first. Tap one to preview it. 1 finger to spin · 2 fingers to pinch zoom.</p><div id="plCharList"></div><button class="pl-menu-btn" id="plCharsBack" type="button">‹ Back to menu</button></div>');
  chars.classList.add('is-hidden');
  var settings = overlay('plSettings', '<div class="pl-panel"><h1 class="pl-title">Settings</h1><p class="pl-sub">Sound: off by default. Physics: jiggle and soft-body use the live defaults. Saves stay on this device. Nothing is uploaded.</p><button class="pl-menu-btn" id="plSettingsBack" type="button">‹ Back to menu</button></div>');
  settings.classList.add('is-hidden');

  var charList = document.getElementById('plCharList');
  FAVORITES.forEach(function (f, i) { charList.appendChild(favRow(f, i + 1)); });

  function showBoot() { boot.classList.remove('is-hidden'); menu.classList.add('is-hidden'); chars.classList.add('is-hidden'); settings.classList.add('is-hidden'); }
  function showMenu() { boot.classList.add('is-hidden'); menu.classList.remove('is-hidden'); chars.classList.add('is-hidden'); settings.classList.add('is-hidden'); }
  function hideAll() { boot.classList.add('is-hidden'); menu.classList.add('is-hidden'); chars.classList.add('is-hidden'); settings.classList.add('is-hidden'); }
  document.getElementById('plStart').addEventListener('click', showMenu);
  document.getElementById('plPlay').addEventListener('click', function () { hideAll(); goTab('tab-models'); });
  document.getElementById('plChars').addEventListener('click', function () { menu.classList.add('is-hidden'); chars.classList.remove('is-hidden'); });
  document.getElementById('plCharsBack').addEventListener('click', showMenu);
  document.getElementById('plStudio').addEventListener('click', function () { hideAll(); goTab('tab-lab'); });
  document.getElementById('plSettings').addEventListener('click', function () { menu.classList.add('is-hidden'); settings.classList.remove('is-hidden'); });
  document.getElementById('plSettingsBack').addEventListener('click', showMenu);
  document.getElementById('plGoApp').addEventListener('click', hideAll);

  // "Menu" button in the top bar, so you can get back to the main menu.
  var header = document.querySelector('.app-header .brand');
  if (header) {
    var mb = document.createElement('button');
    mb.type = 'button'; mb.className = 'pl-menu-open'; mb.textContent = '☰ Menu';
    mb.addEventListener('click', showMenu);
    header.parentNode.appendChild(mb);
  }

  // Favorites box at the TOP of the Models side panel (before #modelList,
  // never inside it — the app wipes #modelList when it re-renders).
  var listEl = document.getElementById('modelList');
  if (listEl) {
    var box = document.createElement('div');
    box.className = 'fav-box'; box.id = 'plFavBox';
    var h = document.createElement('h3'); h.textContent = '★ Favorites — your picks first';
    var p = document.createElement('p'); p.textContent = 'Tap a favorite. “In the app” opens her now. “Load from this device” takes you to your device files.';
    box.append(h, p);
    FAVORITES.forEach(function (f, i) { box.appendChild(favRow(f, i + 1)); });
    listEl.parentNode.insertBefore(box, listEl);
  }

  window.__boot = {
    favorites: FAVORITES.map(function (f) { return f.name; }),
    showBoot: showBoot, showMenu: showMenu, hideAll: hideAll,
    selectFavorite: function (name) {
      var f = FAVORITES.filter(function (x) { return x.name === name; })[0];
      if (f) openFavorite(f);
    },
    state: function () {
      return {
        bootVisible: !boot.classList.contains('is-hidden'),
        menuVisible: !menu.classList.contains('is-hidden'),
        charsVisible: !chars.classList.contains('is-hidden'),
        favRows: document.querySelectorAll('#plFavBox .fav-row').length
      };
    }
  };
})();
