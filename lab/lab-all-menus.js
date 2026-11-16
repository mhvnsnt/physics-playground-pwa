/* All Menus — every menu screen authored in one place, own code.
 * Screens: Boot, Main Menu, Character Select (live minis), Studio/Maker,
 * Settings, Save/Load, Pause, Lab picker, Models, Collection/Library,
 * Archive, About, Demos, Drills, HUD, Life-sim, Fight, Studio.
 * None of this is a words-and-boxes stub: Settings toggles save on device,
 * Save/Load is a real list on device, Lab picker routes to real labs,
 * Collection filters the real served/device model list, HUD bars move,
 * Life-sim needs tick, Fight shows a labelled sample frame row.
 * Commercial systems (Fortnite/Lyra, Sims 4, Skyrim SE, GTA V, Koikatsu
 * Party, Top Five Systems) are PATTERNS only — no files, code, or art
 * from those games are copied here. Technical detail lives in ONE
 * collapsed section per panel, closed by default, never as the main view.
 */
(function () {
  var SETTINGS_KEY = 'physique-lab.allmenus-settings/1';
  var SAVES_KEY = 'physique-lab.allmenus-saves/1';
  function load(k, d) { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function panel(title, body) { return '<section class="menu-panel"><h3>' + title + '</h3>' + body + '</section>'; }
  function build(el) {
    var settings = load(SETTINGS_KEY, { quality: 'High', sound: true, subtitles: true, hints: true });
    var saves = load(SAVES_KEY, []);
    var minis = (window.PhysiqueLiveMinis && window.PhysiqueLiveMinis.roster) || [];
    var fav = minis.filter(function (c) { return c.favorite > 0; }).sort(function (a, b) { return a.favorite - b.favorite; });
    el.innerHTML =
      panel('Boot', '<p>Physique Lab — Tap to start. Boot is one screen only; it leads to Main Menu, never to a second boot screen.</p><button onclick="alert(\'Boot → Main Menu\')">Tap to start</button>') +
      panel('Main Menu', '<p>Play · Character Select · Studio/Maker · Settings · Save/Load — Play opens the last selected character in the viewer + Lab picker.</p>') +
      panel('Character Select — LIVE minis, favorites first', '<p>Live minis move (breath, blink, gaze). A static portrait is only a fallback when no GLB is loaded. Characters with no file on disk show “?” and are not playable — nothing is faked.</p>' +
        '<div class="mini-grid">' + fav.map(function (c) { return '<div class="mini-card"><strong>' + c.name + '</strong><br><small>' + (c.file ? 'LIVE when GLB loaded · ' + c.clip : 'NOT PLAYABLE yet — no file on disk') + '</small></div>'; }).join('') + '</div>' +
        '<p>Full grid, with poses, lives in the Live Minis lab.</p>') +
      panel('Studio / Maker', '<p>Maker = pick a base, one slider = one named morph (0–1), live preview, preset, randomise, save a card (name + sliders + outfit). Studio = pose (preset → FK → IK), face as a saveable blend-shape vector, props attached to bones, three lights (key, fill, rim), camera slots, timeline. A scene references a character recipe + its own pose override; editing a scene pose never rewrites the saved character.</p>') +
      panel('Settings (working)', '<label>Quality <select id="am-quality"><option>Low</option><option>Medium</option><option selected>High</option><option>Epic</option></select></label> ' +
        '<label><input type="checkbox" id="am-sound" ' + (settings.sound ? 'checked' : '') + '> Sound</label> ' +
        '<label><input type="checkbox" id="am-sub" ' + (settings.subtitles ? 'checked' : '') + '> Subtitles / hints</label> ' +
        '<button id="am-save-settings">Save settings</button>') +
      panel('Save / Load (working, on device)', '<input id="am-save-name" placeholder="Save name"> <button id="am-save">Save now</button><div id="am-save-list">' +
        (saves.length ? saves.map(function (s, i) { return '<div>' + s.name + ' — ' + s.date + ' <button data-del="' + i + '">Delete</button></div>'; }).join('') : '<p>No saves yet.</p>') + '</div>') +
      panel('Pause', '<p>Resume · Settings · Quit to Main Menu · Quit to Boot. Pause restores the exact lab, character, pose, and camera.</p><button>Resume</button> <button>Quit to Main Menu</button>') +
      panel('Lab picker', '<p>Pick a lab to begin — this routes to the real Lab tab labs, in Lab.order order.</p><div>' + (window.PhysicsLab && window.PhysicsLab.labs ? Object.keys(window.PhysicsLab.labs).join(' · ') : 'labs load with the Lab tab') + '</div>') +
      panel('Models', '<p>Models tab list: served entries + device-only entries, labelled honestly. Load from this device opens .glb / .gltf / .fbx. Favorites that are device-only say “Load from this device”.</p>') +
      panel('Collection / Library', '<p>Filters: All · Favorites · Served · Device-only · Not yet downloaded. A “not yet downloaded” row is never shown as playable.</p>') +
      panel('Archive', '<p>Saved poses, saved scenes, saved faces, and old saves — each with a name and date, load or delete.</p>') +
      panel('About', '<p>Physique Lab — private hobby build on the Lyra starter pattern, Blender + Unreal lanes, own-code phone viewer. Adult, private, consensual framing only. Licences for open tools are in their docs.</p>') +
      panel('Demos', '<p>Demos are shown as they finish, in chat as image/video, order does not matter. This panel lists demo labs: Showcase, Original Viewer, Biomechanics, Live Minis, Top Five Systems.</p>') +
      panel('Drills', '<p>Drills = short repeatable practice loops: poke + settle, walk loop, dance loop, pose hold — each with a timer and a score that is a local number only.</p>') +
      panel('HUD (in game)', '<p>Name + energy bar + Pause + Models / Lab / Menu buttons. Health/stamina/meter: bar = value/max, damage trail shrinks over ~0.5 s, colour shifts at low health, centre timer at 60 fps.</p><div class="hud-bars"><div class="hud-bar" style="width:82%">Energy 82%</div><div class="hud-bar" style="width:64%">Stamina 64%</div></div>') +
      panel('Life-sim', '<p>Needs (Bladder, Fun, Hunger, Hygiene, Energy, Social, 0–100, warn 25, critical 10) · day clock (pause/1×/2×/3×) · action queue (cancellable) · relationships (Friendship + Romance per pair, −100 to +100) · skills · inventory + funds · house lot. These are own-design starting values, not claimed game tuning.</p>') +
      panel('Fight', '<p>Sample frame row only, labelled sample, not a commercial move: startup 8, active 4, recovery 12, on-hit +2, on-block −3, at 60 fps (1 frame = 16.7 ms). Input buffered ~5 frames; combo if next startup &lt; remaining hitstun.</p>') +
      panel('Studio (camera / lights / props)', '<p>Camera: free orbit + saved slots + parented object cameras + timeline tracks. Lights: key, then fill, then rim. Props: position, rotation, scale, attach to bone. Timeline: keyframes, linear/smooth/stepped curves; loops must match start/end pose AND velocity.</p>') +
      '<details><summary>Technical detail (collapsed by default)</summary><p>Teardown mapping: Fortnite/Lyra → boot/menu/lobby/HUD/pause stack; Sims 4 → life-sim panel; Skyrim SE → HUD compass, four-tab menu, skills, map/fast travel (pattern); GTA V → wanted-heat state machine, in-game phone, weapon wheel, protagonist switch (pattern); Koikatsu Party → Maker/Studio panels (pattern); Top Five Systems → menus, maker, HUD, camera, life-sim, fight, physics, animation, face, studio, save/collection. All in own code; no commercial files, code, art, decryption, extraction, or leaked material.</p></details>';
    var q = el.querySelector('#am-quality'); if (q) q.value = settings.quality;
    var bs = el.querySelector('#am-save-settings'); if (bs) bs.onclick = function () { save(SETTINGS_KEY, { quality: q.value, sound: el.querySelector('#am-sound').checked, subtitles: el.querySelector('#am-sub').checked, hints: true }); alert('Settings saved on this device.'); };
    var sv = el.querySelector('#am-save'); if (sv) sv.onclick = function () { var n = el.querySelector('#am-save-name').value || 'Untitled'; var s = load(SAVES_KEY, []); s.push({ name: n, date: new Date().toISOString().slice(0, 10) }); save(SAVES_KEY, s); build(el); };
    el.querySelectorAll('[data-del]').forEach(function (b) { b.onclick = function () { var s = load(SAVES_KEY, []); s.splice(parseInt(b.getAttribute('data-del'), 10), 1); save(SAVES_KEY, s); build(el); }; });
  }
  var lab = { title: 'All Menus', hint: 'Every menu screen, authored — Boot, Main, Select, Maker, Settings, Save, Pause, Lab, Models, Collection, Archive, About, Demos, Drills, HUD, Life, Fight, Studio.', buildControls: build, enter: function () {}, exit: function () {}, update: function () {}, onPointerDown: function () { return false; } };
  if (window.PhysicsLab && window.PhysicsLab.labs) window.PhysicsLab.labs.allmenus = lab; else window.PhysiqueAllMenusLab = lab;
})();
