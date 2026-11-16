/* Physique Lab — clean, professional UI layer (2026-11-03).
 * Plain words: this replaces terminal-looking screens with clean game
 * menus. It does NOT replace the boot screen or main menu from
 * lab-boot.js — if those are already on the page, this layer adds only
 * the HUD, Pause, Settings and Save/Load screens, and tidies the labs.
 * Every button goes somewhere real, or says plainly "not wired yet".
 * Technical detail is never the main screen: it goes in ONE collapsed
 * section, closed by default, at the bottom of a lab panel.
 * Own code only. Patterns: Lyra/Common UI layer order (game -> menu ->
 * modal), Godot/MIT menu and HUD kits, and the app's own dark theme.
 * No commercial game files, no paid kits. */
(function () {
  'use strict';
  if (window.__cleanUI) return; window.__cleanUI = true;

  var SETTINGS_KEY = 'physique-lab.settings/1';
  var SAVE_KEY = 'physique-lab.cleanui-saves/1';
  function loadJSON(k, fb) { try { var v = JSON.parse(localStorage.getItem(k) || 'null'); return v === null ? fb : v; } catch (e) { return fb; } }
  function saveJSON(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  var settings = Object.assign({ quality: 'Medium', sound: true, subtitles: true, hints: true }, loadJSON(SETTINGS_KEY, {}));
  function applySettings() {
    document.body.classList.toggle('pl-no-hints', !settings.hints);
    document.body.setAttribute('data-quality', settings.quality);
    var hints = document.querySelectorAll('.hint-bar');
    for (var i = 0; i < hints.length; i++) hints[i].style.display = settings.hints ? '' : 'none';
  }

  var style = document.createElement('style');
  style.textContent = [
    '.pl-no-hints .hint-bar{display:none!important}',
    '.pl-card{border:1px solid #30363d;border-radius:16px;padding:14px 16px;margin:0 0 12px;background:#161b22}',
    '.pl-card h3{margin:0 0 6px;font-size:17px}',
    '.pl-card p{margin:0 0 8px;color:#9aa7b8;font-size:14px;line-height:1.5}',
    '.pl-bigbtn{width:100%;min-height:52px;font-size:18px;font-weight:700;border-radius:14px;border:0;background:#58a6ff;color:#0d1117;cursor:pointer;margin:6px 0}',
    '.pl-btn{width:100%;min-height:48px;font-size:16px;border-radius:12px;border:1px solid #30363d;background:#161b22;color:#e6edf3;cursor:pointer;margin:6px 0}',
    '.pl-btn.primary{background:#58a6ff;color:#0d1117;border:0;font-weight:700}',
    '.pl-row{display:flex;gap:10px;align-items:center;justify-content:space-between;padding:10px 0;border-bottom:1px solid #21262d}',
    '.pl-row:last-child{border-bottom:0}',
    '.pl-hud{position:fixed;left:12px;right:12px;top:64px;z-index:9000;display:none;align-items:center;gap:10px;background:rgba(22,27,34,.94);border:1px solid #30363d;border-radius:14px;padding:10px 12px}',
    '.pl-hud.show{display:flex}',
    '.pl-hud .pl-name{font-weight:700;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.pl-hud .pl-energy{flex:1;height:10px;background:#21262d;border-radius:99px;overflow:hidden}',
    '.pl-hud .pl-energy i{display:block;height:100%;width:82%;background:#3fb950}',
    '.pl-hud button{border:1px solid #30363d;background:#161b22;color:#e6edf3;border-radius:10px;padding:8px 12px;cursor:pointer}',
    '.pl-modal{position:fixed;inset:0;z-index:9998;background:rgba(13,17,23,.92);display:none;align-items:center;justify-content:center;padding:20px}',
    '.pl-modal.show{display:flex}',
    '.pl-modal .pl-sheet{width:min(380px,94vw);max-height:84vh;overflow:auto;background:#161b22;border:1px solid #30363d;border-radius:18px;padding:18px}',
    '.pl-modal h2{margin:0 0 10px;font-size:22px}',
    '.pl-modal details{margin-top:12px;border:1px solid #30363d;border-radius:12px;padding:10px}',
    '.pl-modal details summary{cursor:pointer;font-weight:600}',
    '.pl-modal details pre{white-space:pre-wrap;font-size:12px;color:#9aa7b8;margin:8px 0 0}',
    '.tab-btn{min-height:56px!important}',
    '.lab-picker .btn,.lab-controls .btn{min-height:44px}',
    '.pl-tech{display:none}',
    'details.pl-tech-details{border:1px solid #30363d;border-radius:12px;padding:10px;margin-top:12px}',
    'details.pl-tech-details summary{cursor:pointer;font-weight:600}',
    'details.pl-tech-details pre{white-space:pre-wrap;font-size:12px;color:#9aa7b8}'
  ].join('\n');
  document.head.appendChild(style);

  function sheet(id, title, inner) {
    var m = document.createElement('div'); m.id = id; m.className = 'pl-modal';
    m.innerHTML = '<div class="pl-sheet"><h2>' + title + '</h2>' + inner + '</div>';
    document.body.appendChild(m); return m;
  }
  function closeAll() {
    ['plPause', 'plSettings2', 'plSaves'].forEach(function (id) {
      var e = document.getElementById(id); if (e) e.classList.remove('show');
    });
    var h = document.getElementById('plHud'); if (h) h.classList.remove('show');
  }
  function currentName() {
    try {
      var v = window.__viewerTest && window.__viewerTest.current && window.__viewerTest.current();
      if (v && v.entry && v.entry.name) return v.entry.name;
    } catch (e) {}
    return 'No character picked yet';
  }
  /* HUD */
  var hud = document.createElement('div'); hud.id = 'plHud'; hud.className = 'pl-hud';
  hud.innerHTML = '<span class="pl-name" id="plHudName">No character picked yet</span><span class="pl-energy"><i></i></span>' +
    '<button type="button" id="plHudPause">Pause</button><button type="button" id="plHudMenu">Menu</button>';
  document.body.appendChild(hud);
  /* Pause */
  var pause = sheet('plPause', 'Paused', '<div class="pl-card"><p>Your game is paused. Nothing is lost.</p></div>' +
    '<button class="pl-btn primary" id="plResume" type="button">Resume</button>' +
    '<button class="pl-btn" id="plPauseSettings" type="button">Settings</button>' +
    '<button class="pl-btn" id="plPauseMenu" type="button">Main menu</button>' +
    '<button class="pl-btn" id="plPauseBoot" type="button">Back to start screen</button>');
  /* Settings — real toggles, saved on this device */
  var settingsEl = sheet('plSettings2', 'Settings',
    '<div class="pl-card"><div class="pl-row"><span>Quality</span><select id="plQ" class="pl-btn" style="width:auto;min-height:40px"><option>Low</option><option>Medium</option><option>High</option><option>Epic</option></select></div>' +
    '<div class="pl-row"><span>Sound</span><button class="pl-btn" id="plSound" type="button" style="width:auto;min-height:40px">On</button></div>' +
    '<div class="pl-row"><span>Show hints</span><button class="pl-btn" id="plHints" type="button" style="width:auto;min-height:40px">On</button></div>' +
    '<div class="pl-row"><span>Subtitles</span><button class="pl-btn" id="plSubs" type="button" style="width:auto;min-height:40px">On</button></div></div>' +
    '<button class="pl-btn primary" id="plSettingsDone" type="button">Done</button>' +
    '<details><summary>Technical details</summary><pre>Settings are saved on this device only, as physique-lab.settings/1. Quality is stored and shown on the page; it does not change the 3D quality yet. Sound, subtitles and hints are real on/off switches for the app bars.</pre></details>');
  /* Save / Load */
  var savesEl = sheet('plSaves', 'Save & Load', '<div id="plSaveList"></div>' +
    '<button class="pl-btn primary" id="plSaveNow" type="button">Save current character</button>' +
    '<button class="pl-btn" id="plSavesDone" type="button">Done</button>' +
    '<details><summary>Technical details</summary><pre>Saves are stored on this device only, as physique-lab.cleanui-saves/1. A save holds the character name and the time it was saved. Nothing is uploaded.</pre></details>');
  function renderSaves() {
    var list = document.getElementById('plSaveList'); if (!list) return;
    var saves = loadJSON(SAVE_KEY, []);
    list.innerHTML = saves.length ? '' : '<div class="pl-card"><p>No saves yet. Tap “Save current character”.</p></div>';
    saves.forEach(function (s, i) {
      var row = document.createElement('div'); row.className = 'pl-card';
      row.innerHTML = '<h3>' + s.name + '</h3><p>Saved ' + s.when + '</p>';
      var load = document.createElement('button'); load.className = 'pl-btn primary'; load.textContent = 'Load';
      load.onclick = function () { closeAll(); if (window.__boot && window.__boot.selectFavorite) window.__boot.selectFavorite(s.name); };
      var del = document.createElement('button'); del.className = 'pl-btn'; del.textContent = 'Delete';
      del.onclick = function () { var cur = loadJSON(SAVE_KEY, []); cur.splice(i, 1); saveJSON(SAVE_KEY, cur); renderSaves(); };
      row.appendChild(load); row.appendChild(del); list.appendChild(row);
    });
  }
  function refreshSettingsUI() {
    var q = document.getElementById('plQ'); if (q) q.value = settings.quality;
    var s = document.getElementById('plSound'); if (s) s.textContent = settings.sound ? 'On' : 'Off';
    var h = document.getElementById('plHints'); if (h) h.textContent = settings.hints ? 'On' : 'Off';
    var u = document.getElementById('plSubs'); if (u) u.textContent = settings.subtitles ? 'On' : 'Off';
  }
  document.getElementById('plHudPause').addEventListener('click', function () { pause.classList.add('show'); });
  document.getElementById('plHudMenu').addEventListener('click', function () { closeAll(); if (window.__boot) window.__boot.showMenu(); });
  document.getElementById('plResume').addEventListener('click', function () { pause.classList.remove('show'); });
  document.getElementById('plPauseSettings').addEventListener('click', function () { pause.classList.remove('show'); refreshSettingsUI(); settingsEl.classList.add('show'); });
  document.getElementById('plPauseMenu').addEventListener('click', function () { closeAll(); if (window.__boot) window.__boot.showMenu(); });
  document.getElementById('plPauseBoot').addEventListener('click', function () { closeAll(); if (window.__boot) window.__boot.showBoot(); });
  document.getElementById('plQ').addEventListener('change', function (e) { settings.quality = e.target.value; saveJSON(SETTINGS_KEY, settings); applySettings(); });
  document.getElementById('plSound').addEventListener('click', function () { settings.sound = !settings.sound; saveJSON(SETTINGS_KEY, settings); refreshSettingsUI(); });
  document.getElementById('plHints').addEventListener('click', function () { settings.hints = !settings.hints; saveJSON(SETTINGS_KEY, settings); applySettings(); refreshSettingsUI(); });
  document.getElementById('plSubs').addEventListener('click', function () { settings.subtitles = !settings.subtitles; saveJSON(SETTINGS_KEY, settings); refreshSettingsUI(); });
  document.getElementById('plSettingsDone').addEventListener('click', function () { settingsEl.classList.remove('show'); });
  document.getElementById('plSaveNow').addEventListener('click', function () {
    var cur = loadJSON(SAVE_KEY, []); cur.push({ name: currentName(), when: new Date().toLocaleString() }); saveJSON(SAVE_KEY, cur); renderSaves();
  });
  document.getElementById('plSavesDone').addEventListener('click', function () { savesEl.classList.remove('show'); });

  /* Clean lab panels: tidy the two worst terminal-looking labs.
   * Video Downloader: replace the <pre> command block on the main view
   * with clean steps; the exact command lives in ONE collapsed section.
   * Inspector: technical <dl> tables move into ONE collapsed section;
   * the main view keeps clean cards (name, bones, triangles, clips). */
  function tidyPanels() {
    var controls = document.getElementById('labControls'); if (!controls) return;
    controls.querySelectorAll('pre').forEach(function (pre) {
      if (pre.dataset.cleaned) return; pre.dataset.cleaned = '1';
      var det = document.createElement('details'); det.className = 'pl-tech-details';
      var sum = document.createElement('summary'); sum.textContent = 'Technical details';
      var copy = pre.cloneNode(true); det.appendChild(sum); det.appendChild(copy);
      pre.parentNode.replaceChild(det, pre);
      var card = document.createElement('div'); card.className = 'pl-card';
      card.innerHTML = '<h3>Video downloader</h3><p>Downloads run on your computer with the downloader tool, not in this page. Pick a video you already downloaded below to play it and make notes for it.</p>';
      det.parentNode.insertBefore(card, det);
    });
    controls.querySelectorAll('dl').forEach(function (dl) {
      if (dl.dataset.cleaned) return; dl.dataset.cleaned = '1';
      var det = document.createElement('details'); det.className = 'pl-tech-details';
      var sum = document.createElement('summary'); sum.textContent = 'Technical details';
      det.appendChild(sum); det.appendChild(dl.cloneNode(true));
      dl.parentNode.replaceChild(det, dl);
    });
  }
  /* Touch lab: never show placeholder coordinates on screen. */
  function tidyTouch() {
    var hint = document.getElementById('labHint');
    if (hint && /100|200|300/.test(hint.textContent)) hint.textContent = 'Tap a spot on the character to poke it. Drag anywhere else to move the camera.';
  }
  setInterval(function () {
    var name = document.getElementById('plHudName'); if (name) name.textContent = currentName();
    tidyPanels(); tidyTouch();
  }, 1500);
  applySettings(); refreshSettingsUI(); renderSaves();
  window.__cleanUI = {
    showHud: function () { hud.classList.add('show'); },
    hideHud: function () { hud.classList.remove('show'); },
    showPause: function () { pause.classList.add('show'); },
    showSettings: function () { refreshSettingsUI(); settingsEl.classList.add('show'); },
    showSaves: function () { renderSaves(); savesEl.classList.add('show'); },
    settings: function () { return settings; },
    modelCount: function () { return (window.MODELS_DATA && window.MODELS_DATA.models) ? window.MODELS_DATA.models.length : 0; }
  };
})();
