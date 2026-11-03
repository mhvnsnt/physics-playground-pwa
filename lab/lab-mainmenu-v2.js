/* Physique Lab Main Menu v2 — art-led, not words-and-boxes.
   Own code. Patterns only from Lyra/Common UI, Fortnite/Sims/Skyrim/GTA/Koikatsu
   menu layouts (never their files/art/code). UI structure pattern: Maaack Godot
   Game Template (MIT) + gohud (MIT). Character art: real renders from our own
   model files (Kiriko full render, Jessy/Adri Blender renders in this folder).
   Favorites with no model file on disk get an honest "No portrait yet" card —
   never a fake character image, never a generic substitute presented as them.
   Integration (repo, text only): load AFTER lab-videodownloader.js, add to
   sw.js ASSETS, bump cache v27 -> v28. Portrait PNGs are local/device-only
   (snapshot push rejects binaries) — in the repo they live at
   content/portraits/<name>.png and are loaded from device if present. */
(function () {
  'use strict';
  var FAVORITES = [
    { name: 'Adri', img: 'content/portraits/adri_card.png', status: 'Load from this device', served: false },
    { name: 'Kiriko (original)', img: 'content/portraits/kiriko_card.png', status: 'Load from this device · SultryRenders', served: false },
    { name: 'Qhala', img: '', status: 'No portrait yet — model file not on disk', served: true, missing: true },
    { name: 'Daldri', img: '', status: 'No portrait yet — model file not on disk', missing: true },
    { name: 'Conduit', img: '', status: 'No portrait yet — model file not on disk', missing: true },
    { name: 'Melanie Hazelton', img: '', status: 'No portrait yet — model file not on disk', missing: true },
    { name: 'Jessy 2.0', img: 'content/portraits/jessy_card.png', status: 'Device-only', served: false },
    { name: 'Kasumi', img: '', status: 'No portrait yet — model file not on disk', missing: true },
    { name: 'Chun-li Summer', img: '', status: 'No portrait yet — model file not on disk', missing: true }
  ];
  // Demo override: when running from the staging demo folder, images are in cards/
  if (location.pathname.indexOf('ui-art') >= 0 || location.pathname.indexOf('fullstack') >= 0) {
    FAVORITES.forEach(function (f) { if (f.img) f.img = f.img.replace('content/portraits/', 'cards/'); });
  }
  var ICON = { play: '▶', select: '👤', studio: '🎨', settings: '⚙', save: '💾', pause: '⏸', home: '🏠', lab: '🧪', models: '🗂', back: '‹' };
  var state = { selected: FAVORITES[1], screen: 'boot' };
  function show(screen) {
    state.screen = screen;
    ['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].forEach(function (s) {
      var el = document.getElementById('pl2-screen-' + s);
      if (el) el.classList.toggle('is-hidden', s !== screen);
    });
    var hn = document.getElementById('pl2-hud-name'); if (hn) hn.textContent = state.selected.name;
    var hi = document.getElementById('pl2-hud-img'); if (hi) hi.src = state.selected.img || '';
  }
  function cardHTML(f) {
    var img = f.img ? '<img src="' + f.img + '" alt="' + f.name + '" loading="lazy">' : '<div class="pl2-nopic">?</div>';
    return '<button type="button" class="pl2-card" data-name="' + f.name + '">' + img +
      '<span class="pl2-card-name">' + f.name + '</span><span class="pl2-card-status">' + f.status + '</span></button>';
  }
  function renderSelect() {
    var list = document.getElementById('pl2-select-list'); if (!list) return;
    list.innerHTML = FAVORITES.map(cardHTML).join('');
    list.querySelectorAll('.pl2-card').forEach(function (b) {
      b.onclick = function () {
        var f = FAVORITES.find(function (x) { return x.name === b.dataset.name; });
        if (f) { state.selected = f; document.getElementById('pl2-select-hero').src = f.img || ''; document.getElementById('pl2-select-hero-name').textContent = f.name; document.getElementById('pl2-select-hero-status').textContent = f.status; }
      };
    });
  }
  function build() {
    if (document.getElementById('pl2-root')) return;
    var root = document.createElement('div'); root.id = 'pl2-root';
    root.innerHTML =
      '<div id="pl2-screen-boot" class="pl2-screen pl2-boot"><img class="pl2-hero" src="' + FAVORITES[1].img + '" alt="Kiriko, original"><div class="pl2-scrim"></div><div class="pl2-boot-text"><h1>PHYSIQUE LAB</h1><p>Private 3D physics sandbox</p><button class="pl2-bigbtn" id="pl2-boot-start" type="button">▶ &nbsp;Tap to start</button></div></div>' +
      '<div id="pl2-screen-menu" class="pl2-screen is-hidden"><img class="pl2-hero" src="' + FAVORITES[1].img + '" alt=""><div class="pl2-scrim"></div><div class="pl2-menu-col"><h1>Main menu</h1>' +
      '<button class="pl2-menubtn" id="pl2-m-play" type="button"><span>▶</span> Play</button>' +
      '<button class="pl2-menubtn" id="pl2-m-select" type="button"><span>👤</span> Character Select</button>' +
      '<button class="pl2-menubtn" id="pl2-m-studio" type="button"><span>🎨</span> Studio / Maker</button>' +
      '<button class="pl2-menubtn" id="pl2-m-settings" type="button"><span>⚙</span> Settings</button>' +
      '<button class="pl2-menubtn" id="pl2-m-saves" type="button"><span>💾</span> Save / Load</button></div>' +
      '<nav class="pl2-bottomnav"><span>🏠 Menu</span><span>👤 Characters</span><span>🧪 Lab</span><span>🗂 Collection</span><span>⚙ Settings</span></nav></div>' +
      '<div id="pl2-screen-select" class="pl2-screen is-hidden"><h1>Character Select</h1><div class="pl2-select-head"><img id="pl2-select-hero" src="' + FAVORITES[1].img + '" alt=""><div><div id="pl2-select-hero-name">Kiriko (original)</div><div id="pl2-select-hero-status">Load from this device · SultryRenders</div></div></div><button class="pl2-bigbtn" id="pl2-s-play" type="button">▶ Play this character</button> <button class="pl2-menubtn" id="pl2-s-back" type="button">‹ Back to menu</button><div id="pl2-select-list" class="pl2-grid"></div></div>' +
      '<div id="pl2-screen-hud" class="pl2-screen is-hidden"><div class="pl2-hudtop"><img id="pl2-hud-img" src="' + FAVORITES[1].img + '" alt=""><div class="pl2-hudbars"><b id="pl2-hud-name">Kiriko (original)</b><div class="pl2-bar"><i style="width:100%"></i></div><div class="pl2-bar pl2-bar2"><i style="width:82%"></i></div></div><button class="pl2-iconbtn" id="pl2-hud-pause" type="button">⏸</button></div><p class="pl2-hint">1 finger rotate · 2 fingers pinch zoom</p><button class="pl2-menubtn" id="pl2-hud-menu" type="button">🏠 Main menu</button></div>' +
      '<div id="pl2-screen-settings" class="pl2-screen is-hidden"><h1>Settings</h1><label class="pl2-row">Quality <select id="pl2-set-quality"><option>Low</option><option selected>Medium</option><option>High</option><option>Epic</option></select></label><label class="pl2-row"><input type="checkbox" checked> Sound on</label><label class="pl2-row"><input type="checkbox" checked> Touch hints on</label><button class="pl2-bigbtn" id="pl2-set-back" type="button">Save &amp; back</button></div>' +
      '<div id="pl2-screen-saves" class="pl2-screen is-hidden"><h1>Save / Load</h1><p class="pl2-row">No saves yet in this demo. Play, then save here.</p><button class="pl2-bigbtn" id="pl2-save-back" type="button">‹ Back</button></div>' +
      '<div id="pl2-screen-pause" class="pl2-screen is-hidden"><h1>Paused</h1><button class="pl2-bigbtn" id="pl2-p-resume" type="button">▶ Resume</button><button class="pl2-menubtn" id="pl2-p-menu" type="button">🏠 Main menu</button><button class="pl2-menubtn" id="pl2-p-boot" type="button">⏻ Boot screen</button></div>';
    document.body.appendChild(root);
    var style = document.createElement('style');
    style.textContent = '#pl2-root{position:fixed;inset:0;z-index:9999;background:#0d1117;color:#fff;font-family:system-ui,sans-serif;overflow:auto}.pl2-screen{position:relative;min-height:100%;padding:20px;box-sizing:border-box}.pl2-screen.is-hidden{display:none}.pl2-hero{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.95}.pl2-scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 0%,rgba(0,0,0,.75) 70%,rgba(0,0,0,.95) 100%)}.pl2-boot-text,.pl2-menu-col{position:relative;z-index:2;padding-top:38vh}.pl2-boot-text h1,.pl2-menu-col h1,.pl2-screen h1{font-size:34px;letter-spacing:2px;text-shadow:0 2px 12px #000}.pl2-bigbtn{display:inline-block;margin:14px 0;padding:16px 28px;font-size:19px;font-weight:700;color:#fff;background:linear-gradient(180deg,#3b82f6,#1d4ed8);border:2px solid #60a5fa;border-radius:16px;box-shadow:0 6px 20px rgba(0,0,0,.6);cursor:pointer}.pl2-menubtn{display:block;width:100%;max-width:420px;margin:10px 0;padding:15px 18px;font-size:18px;color:#fff;background:rgba(20,24,32,.88);border:1.5px solid #58a6ff;border-radius:14px;text-align:left;cursor:pointer}.pl2-menubtn span{margin-right:10px}.pl2-bottomnav{position:absolute;left:0;right:0;bottom:0;z-index:2;display:flex;justify-content:space-around;gap:2px;padding:12px 4px;background:rgba(10,12,18,.92);border-top:1px solid #30363d;font-size:11px;box-sizing:border-box}.pl2-bottomnav span{white-space:nowrap}.pl2-select-head{display:flex;gap:12px;align-items:center}.pl2-select-head img{width:84px;height:84px;object-fit:cover;object-position:top;border-radius:50%;border:2px solid #58a6ff;flex-shrink:0}.pl2-select-head>div{min-width:0;overflow-wrap:anywhere}#pl2-select-hero-name{font-weight:700;font-size:18px}#pl2-select-hero-status{font-size:13px;color:#c9d1d9}.pl2-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px}.pl2-card{background:#161b22;border:1.5px solid #30363d;border-radius:14px;overflow:hidden;color:#fff;text-align:left;padding:0;cursor:pointer}.pl2-card img{width:100%;height:150px;object-fit:cover;display:block}.pl2-nopic{height:150px;display:flex;align-items:center;justify-content:center;font-size:56px;background:#222}.pl2-card-name{display:block;font-weight:700;padding:8px 10px 0}.pl2-card-status{display:block;font-size:12px;color:#9aa4b2;padding:2px 10px 10px}.pl2-hudtop{display:flex;gap:12px;align-items:center;background:rgba(0,0,0,.65);border-radius:14px;padding:10px}.pl2-hudtop img{width:56px;height:56px;object-fit:cover;border-radius:50%;border:2px solid #58a6ff}.pl2-hudbars{flex:1}.pl2-bar{height:12px;background:#333;border-radius:8px;overflow:hidden;margin:5px 0}.pl2-bar i{display:block;height:100%;background:linear-gradient(90deg,#22c55e,#86efac)}.pl2-bar2 i{background:linear-gradient(90deg,#f59e0b,#fde68a)}.pl2-iconbtn{font-size:22px;background:#21262d;color:#fff;border:1px solid #444;border-radius:12px;padding:10px 14px}.pl2-row{display:block;margin:14px 0;font-size:18px}.pl2-hint{color:#c9d1d9}';
    document.head.appendChild(style);
    document.getElementById('pl2-boot-start').onclick = function () { show('menu'); };
    document.getElementById('pl2-m-play').onclick = function () { show('hud'); };
    document.getElementById('pl2-m-select').onclick = function () { renderSelect(); show('select'); };
    document.getElementById('pl2-m-studio').onclick = function () { show('hud'); };
    document.getElementById('pl2-m-settings').onclick = function () { show('settings'); };
    document.getElementById('pl2-m-saves').onclick = function () { show('saves'); };
    document.getElementById('pl2-s-play').onclick = function () { if (state.selected.missing) { alert(state.selected.name + ' has no portrait or model file on disk yet — it is listed so it is not lost, not presented as playable.'); return; } show('hud'); };
    document.getElementById('pl2-s-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-hud-pause').onclick = function () { show('pause'); };
    document.getElementById('pl2-hud-menu').onclick = function () { show('menu'); };
    document.getElementById('pl2-set-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-save-back').onclick = function () { show('menu'); };
    document.getElementById('pl2-p-resume').onclick = function () { show('hud'); };
    document.getElementById('pl2-p-menu').onclick = function () { show('menu'); };
    document.getElementById('pl2-p-boot').onclick = function () { show('boot'); };
    renderSelect();
    var hash = (location.hash || '').replace('#', '');
    show(['boot', 'menu', 'select', 'hud', 'settings', 'saves', 'pause'].indexOf(hash) >= 0 ? hash : 'boot');
    window.PhysiqueLabMainMenuV2 = { show: show, favorites: FAVORITES };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
