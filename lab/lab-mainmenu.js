/* Physique Lab Main Menu — own-build, pattern-only from Lyra/Common UI + Maaack/gohud.
   Layer order (Lyra pattern, rebuilt in plain JS): game/viewer -> menu -> modal.
   No Lyra widget files, no Unreal code, no commercial assets.
   Integration: load this script AFTER lab-videodownloader.js in index.html,
   add "lab/lab-mainmenu.js" to sw.js ASSETS, bump cache v27 -> v28.
   It never overwrites Lab.order, models-data.js, or any lab. If MODELS_DATA is
   missing or in the bare-array shape, it still works from its own favorites list
   and labels served vs device-only honestly. */
(function () {
  'use strict';
  var FAVORITES = [
    { name: 'Adri', note: 'Favorite 1 · load from this device', served: false },
    { name: 'Kiriko (original)', note: 'Favorite 2 · SultryRenders · load from this device', served: false },
    { name: 'Qhala', note: 'Favorite 3 · served', served: true },
    { name: 'Daldri', note: 'Favorite 4 · not wired yet', served: false, notWired: true },
    { name: 'Conduit', note: 'Favorite 5 · not wired yet', served: false, notWired: true },
    { name: 'Melanie Hazelton', note: 'Favorite 6 · not wired yet', served: false, notWired: true },
    { name: 'Jessy 2.0', note: 'Honorary · device-only', served: false },
    { name: 'Kasumi', note: 'Honorary · not wired yet', served: false, notWired: true },
    { name: 'Chun-li Summer', note: 'Honorary · not wired yet', served: false, notWired: true }
  ];
  var LABS = ['Model Inspector','Jiggle Bones','Soft Body','Fluids','Ragdoll','Face / Visemes','Face Parameters','Morph Studio','Rig & IK','Mocap Lab','Moveset Viewer','Fight & AI','Funnel Sandbox','Autonomic & Bio','Props & Scenes','Touch & Poke','Save & Load','Exertion & Intimacy Meter','Softbody Grab','Mobile GLB Check',"Lae'zel Biomechanics",'Video Study','Original Viewer','Physique Lab Video Downloader'];
  var SETTINGS_KEY = 'physique-lab.settings/1';
  var SAVE_KEY = 'physique-lab.mainmenu-saves/1';
  var state = { selected: FAVORITES[0], screen: 'boot' };
  function loadJSON(k, fb) { try { var v = JSON.parse(localStorage.getItem(k) || 'null'); return v === null ? fb : v; } catch (e) { return fb; } }
  function saveJSON(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  var settings = Object.assign({ quality: 'Medium', sound: true, subtitles: true, hints: true }, loadJSON(SETTINGS_KEY, {}));
  function applySettings() {
    document.body.classList.toggle('pl-no-hints', !settings.hints);
    document.body.dataset.plQuality = settings.quality;
    saveJSON(SETTINGS_KEY, settings);
  }
  function gotoTab(tabId) {
    var btn = document.querySelector('[data-tab="' + tabId + '"]');
    if (btn) { btn.click(); return true; }
    document.querySelectorAll('.tab-panel').forEach(function (p) { p.classList.toggle('is-active', p.id === tabId); });
    document.querySelectorAll('.tab-btn').forEach(function (b) { b.classList.toggle('is-active', b.dataset.tab === tabId); });
    return true;
  }
  function show(screen) {
    state.screen = screen;
    ['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].forEach(function (s) {
      var el = document.getElementById('pl-screen-' + s);
      if (el) el.classList.toggle('is-hidden', s !== screen);
    });
    var hudName = document.getElementById('pl-hud-name');
    if (hudName) hudName.textContent = state.selected.name;
  }
  function renderSelect() {
    var list = document.getElementById('pl-select-list'); if (!list) return;
    list.innerHTML = '';
    FAVORITES.forEach(function (f) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'btn pl-card';
      b.textContent = f.name + ' — ' + (f.notWired ? 'not wired yet' : f.note);
      b.setAttribute('aria-pressed', state.selected.name === f.name ? 'true' : 'false');
      b.onclick = function () { state.selected = f; renderSelect(); var n = document.getElementById('pl-select-name'); if (n) n.textContent = f.name; var d = document.getElementById('pl-select-detail'); if (d) d.textContent = f.notWired ? 'Not wired yet — no model file is served for this character yet. It is listed so it is not lost, not presented as playable.' : f.note + '. 1 finger rotate · 2 fingers pinch zoom in the full viewer.'; };
      list.appendChild(b);
    });
  }
  function renderSaves() {
    var list = document.getElementById('pl-save-list'); if (!list) return;
    var saves = loadJSON(SAVE_KEY, []);
    list.innerHTML = saves.length ? '' : 'No saves yet. Play, then Save here.';
    saves.forEach(function (s, i) {
      var row = document.createElement('div'); row.className = 'pl-card';
      row.textContent = s.name + ' · ' + s.character + ' · ' + new Date(s.when).toLocaleString();
      var load = document.createElement('button'); load.type = 'button'; load.className = 'btn'; load.textContent = 'Load';
      load.onclick = function () { var f = FAVORITES.find(function (x) { return x.name === s.character; }); if (f) state.selected = f; show('hud'); };
      var del = document.createElement('button'); del.type = 'button'; del.className = 'btn'; del.textContent = 'Delete';
      del.onclick = function () { saves.splice(i, 1); saveJSON(SAVE_KEY, saves); renderSaves(); };
      row.appendChild(load); row.appendChild(del); list.appendChild(row);
    });
  }
  function build() {
    if (document.getElementById('pl-root')) return;
    var root = document.createElement('div'); root.id = 'pl-root';
    root.innerHTML =
      '<div id="pl-screen-boot" class="pl-screen"><h1>Physique Lab</h1><p>Private 3D physics sandbox</p><button class="btn btn-primary" id="pl-boot-start" type="button">Tap to start</button><p class="fine">Boot screen — own art, not Lyra art. Models stay on your device unless you choose otherwise.</p></div>' +
      '<div id="pl-screen-menu" class="pl-screen is-hidden"><h1>Main menu</h1>' +
      '<button class="btn btn-primary" id="pl-m-play" type="button">Play</button>' +
      '<button class="btn" id="pl-m-select" type="button">Character Select</button>' +
      '<button class="btn" id="pl-m-studio" type="button">Studio / Maker</button>' +
      '<button class="btn" id="pl-m-settings" type="button">Settings</button>' +
      '<button class="btn" id="pl-m-saves" type="button">Save / Load</button>' +
      '<p class="fine">Play = last selected character in the viewer + Lab picker. Studio / Maker opens Morph Studio via the Lab tab.</p></div>' +
      '<div id="pl-screen-select" class="pl-screen is-hidden"><h1>Character Select</h1><div id="pl-select-name">Adri</div><p id="pl-select-detail">Favorite 1 · load from this device. 1 finger rotate · 2 fingers pinch zoom in the full viewer.</p><div id="pl-select-list"></div>' +
      '<button class="btn btn-primary" id="pl-s-play" type="button">Play this character</button>' +
      '<button class="btn" id="pl-s-back" type="button">Back to menu</button></div>' +
      '<div id="pl-screen-hud" class="pl-screen is-hidden"><div class="pl-hud-top"><span id="pl-hud-name">Adri</span><span>Energy <meter id="pl-hud-energy" min="0" max="100" value="100">100</meter></span><button class="btn" id="pl-hud-pause" type="button">Pause</button></div>' +
      '<p>Viewer + Lab are underneath this HUD in the full app. Use the bottom tabs: Models, Lab, Collection, Settings.</p>' +
      '<button class="btn" id="pl-hud-models" type="button">Open Models tab</button>' +
      '<button class="btn" id="pl-hud-lab" type="button">Open Lab picker</button>' +
      '<button class="btn" id="pl-hud-menu" type="button">Main menu</button></div>' +
      '<div id="pl-screen-settings" class="pl-screen is-hidden"><h1>Settings</h1>' +
      '<label>Quality <select id="pl-set-quality"><option>Low</option><option>Medium</option><option>High</option><option>Epic</option></select></label>' +
      '<label><input type="checkbox" id="pl-set-sound"> Sound on</label>' +
      '<label><input type="checkbox" id="pl-set-subtitles"> Subtitles / hints on</label>' +
      '<label><input type="checkbox" id="pl-set-hints"> Touch hints on</label>' +
      '<button class="btn btn-primary" id="pl-set-save" type="button">Save settings</button>' +
      '<button class="btn" id="pl-set-back" type="button">Back</button></div>' +
      '<div id="pl-screen-saves" class="pl-screen is-hidden"><h1>Save / Load</h1><div id="pl-save-list"></div>' +
      '<button class="btn btn-primary" id="pl-save-now" type="button">Save current character</button>' +
      '<button class="btn" id="pl-save-back" type="button">Back</button></div>' +
      '<div id="pl-screen-pause" class="pl-screen is-hidden"><h1>Paused</h1>' +
      '<button class="btn btn-primary" id="pl-p-resume" type="button">Resume</button>' +
      '<button class="btn" id="pl-p-settings" type="button">Settings</button>' +
      '<button class="btn" id="pl-p-menu" type="button">Quit to Main Menu</button>' +
      '<button class="btn" id="pl-p-boot" type="button">Quit to Boot Screen</button></div>';
    document.body.appendChild(root);
    var style = document.createElement('style');
    style.textContent = '#pl-root{position:fixed;inset:0;z-index:9999;background:#0d1117;color:#e6edf3;font-family:system-ui,sans-serif;overflow:auto}.pl-screen{padding:24px;max-width:520px;margin:0 auto}.pl-screen.is-hidden{display:none}.pl-screen h1{font-size:28px}.pl-screen .btn{display:block;width:100%;margin:8px 0;padding:14px;font-size:17px;background:#21262d;color:#e6edf3;border:1px solid #30363d;border-radius:10px}.pl-screen .btn-primary{background:#1f6feb}.pl-card{display:block;width:100%;text-align:left;margin:8px 0;padding:12px;background:#161b22;border:1px solid #30363d;border-radius:10px;color:#e6edf3}.pl-hud-top{display:flex;justify-content:space-between;align-items:center;gap:8px}.pl-hud-top .btn{width:auto}.fine{color:#8b949e;font-size:14px}body.pl-no-hints .hint-bar{display:none}';
    document.head.appendChild(style);
    document.getElementById('pl-boot-start').onclick = function () { show('menu'); };
    document.getElementById('pl-m-play').onclick = function () { show('hud'); };
    document.getElementById('pl-m-select').onclick = function () { renderSelect(); show('select'); };
    document.getElementById('pl-m-studio').onclick = function () { gotoTab('tab-lab'); root.style.display = 'none'; };
    document.getElementById('pl-m-settings').onclick = function () { document.getElementById('pl-set-quality').value = settings.quality; document.getElementById('pl-set-sound').checked = !!settings.sound; document.getElementById('pl-set-subtitles').checked = !!settings.subtitles; document.getElementById('pl-set-hints').checked = !!settings.hints; show('settings'); };
    document.getElementById('pl-m-saves').onclick = function () { renderSaves(); show('saves'); };
    document.getElementById('pl-s-play').onclick = function () { if (state.selected.notWired) { alert(state.selected.name + ' is not wired yet — pick a served or device-loaded character to play.'); return; } show('hud'); };
    document.getElementById('pl-s-back').onclick = function () { show('menu'); };
    document.getElementById('pl-hud-pause').onclick = function () { show('pause'); };
    document.getElementById('pl-hud-models').onclick = function () { root.style.display = 'none'; gotoTab('tab-models'); };
    document.getElementById('pl-hud-lab').onclick = function () { root.style.display = 'none'; gotoTab('tab-lab'); };
    document.getElementById('pl-hud-menu').onclick = function () { show('menu'); };
    document.getElementById('pl-set-save').onclick = function () { settings.quality = document.getElementById('pl-set-quality').value; settings.sound = document.getElementById('pl-set-sound').checked; settings.subtitles = document.getElementById('pl-set-subtitles').checked; settings.hints = document.getElementById('pl-set-hints').checked; applySettings(); show('menu'); };
    document.getElementById('pl-set-back').onclick = function () { show('menu'); };
    document.getElementById('pl-save-now').onclick = function () { var saves = loadJSON(SAVE_KEY, []); saves.push({ name: 'Save ' + (saves.length + 1), character: state.selected.name, when: Date.now() }); saveJSON(SAVE_KEY, saves); renderSaves(); };
    document.getElementById('pl-save-back').onclick = function () { show('menu'); };
    document.getElementById('pl-p-resume').onclick = function () { show('hud'); };
    document.getElementById('pl-p-settings').onclick = function () { show('settings'); };
    document.getElementById('pl-p-menu').onclick = function () { show('menu'); };
    document.getElementById('pl-p-boot').onclick = function () { show('boot'); };
    renderSelect(); applySettings();
    var hash = (location.hash || '').replace('#', '');
    show(['boot','menu','select','hud','settings','saves','pause'].indexOf(hash) >= 0 ? hash : 'boot');
    window.PhysiqueLabMainMenu = { show: show, favorites: FAVORITES, labs: LABS, gotoTab: gotoTab };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
