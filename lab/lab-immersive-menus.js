/* Physique Lab — Immersive Menus (2026-11-03)
 * Original code, written from scratch for this app. Full-screen, art-led,
 * phone-first menus that sit OVER the live scene instead of plain text pages.
 * Pattern-only learning from other games (see docs/immersive-menus-2026-11-03.md):
 * only screen flow, button placement, camera blends and HUD layout were reused
 * as ideas. No commercial game files, code, art, logos or extracted assets are
 * in this file. No figures, silhouettes, ghosts or mannequins are drawn here:
 * a character with no loaded file is a plain text card that says "No model yet".
 * A live 3D model appears only where a real GLB is actually loaded (the app's
 * existing viewer / live-minis labs own that canvas; this lab hands off to them
 * with "Open in the app" instead of faking a render).
 * Plain, simple labels throughout. Technical detail lives in ONE collapsed
 * block on the Main screen, closed by default, nowhere else.
 */
(function () {
  'use strict';
  if (window.PhysiqueImmersive) return;
  var FAVS = [
    { name: 'Adri', served: false },
    { name: 'Kiriko', note: 'Original', served: false },
    { name: 'Qhala', served: true },
    { name: 'Daldri', served: false },
    { name: 'Conduit', served: false },
    { name: 'Melanie Hazelton', served: false },
    { name: 'Jessy 2.0', served: false },
    { name: 'Kasumi', served: false },
    { name: 'Chun-li Summer', served: false }
  ];
  var MENUS = [
    ['boot', 'Start'], ['main', 'Home'], ['select', 'Pick a character'],
    ['studio', 'Studio'], ['hud', 'On screen'], ['labpicker', 'Labs'],
    ['models', 'Models'], ['collection', 'Collection'], ['archive', 'Archive'],
    ['about', 'About'], ['demos', 'Demos'], ['drills', 'Practice'],
    ['lifesim', 'Daily life'], ['fight', 'Fight'], ['animlib', 'Moves'],
    ['expansion', 'Extra layers'], ['gamestart', 'Start the story'],
    ['videodownloader', 'Video saver'], ['anatomy', 'Body'],
    ['anatomylayers', 'Body layers'], ['topfive', 'Top five']
  ];
  var S = load();
  function load() {
    try {
      var s = JSON.parse(localStorage.getItem('physique-immersive-v1') || '{}');
      return Object.assign({
        selected: 'Qhala', team: ['Qhala'], lifepath: '', makerDone: false,
        quest: 0, heat: 'Clear', cam: 'Orbit', heading: 0, frame: 0,
        anim: 'Idle breath', health: 100, magic: 80, stamina: 90,
        hunger: 70, energy: 75, fun: 60, friends: 50, discovered: ['Home', 'Practice cave'],
        favItems: [], skills: { Move: 1, Fight: 1, Talk: 1 }, layers: { Skin: true },
        saves: {}, sound: 70, bright: 100, bigButtons: false, phoneTab: 'Contacts',
        mission: 0, switched: 'Qhala', offscreen: {}
      }, s);
    } catch (e) { return { selected: 'Qhala', team: ['Qhala'], quest: 0, heat: 'Clear', cam: 'Orbit', heading: 0, frame: 0, anim: 'Idle breath', health: 100, magic: 80, stamina: 90, hunger: 70, energy: 75, fun: 60, friends: 50, discovered: ['Home', 'Practice cave'], favItems: [], skills: { Move: 1, Fight: 1, Talk: 1 }, layers: { Skin: true }, saves: {}, sound: 70, bright: 100, bigButtons: false, phoneTab: 'Contacts', mission: 0, switched: 'Qhala', offscreen: {} }; }
  }
  function save() { try { localStorage.setItem('physique-immersive-v1', JSON.stringify(S)); } catch (e) {} }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fav(name) { for (var i = 0; i < FAVS.length; i++) if (FAVS[i].name === name) return FAVS[i]; return { name: name, served: false }; }
  function charCard(name, extra) {
    var f = fav(name);
    var body = f.served
      ? '<p class="im-live">Live model ready in the app.</p><button class="im-btn im-small" data-act="open-app">Open in the app</button>'
      : '<p class="im-nomodel">No model yet</p><p class="im-fine">Load this character from your device to see her live here. No picture is shown until then.</p><button class="im-btn im-small" data-act="load-device">Load from this device</button>';
    return '<div class="im-card im-char' + (S.selected === name ? ' is-picked' : '') + '" data-pick="' + esc(name) + '"><b>' + esc(name) + '</b>' + (f.note ? ' <span class="im-fine">' + esc(f.note) + '</span>' : '') + body + (extra || '') + '</div>';
  }
  function bars() {
    return '<div class="im-bars"><label>Health <span>' + S.health + '</span></label><div class="im-bar"><i style="width:' + S.health + '%;background:#ff5a6e"></i></div>'
      + '<label>Magic <span>' + S.magic + '</span></label><div class="im-bar"><i style="width:' + S.magic + '%;background:#4db8ff"></i></div>'
      + '<label>Stamina <span>' + S.stamina + '</span></label><div class="im-bar"><i style="width:' + S.stamina + '%;background:#ffc44d"></i></div></div>';
  }
  function compass() {
    var dirs = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
    var idx = Math.round(((S.heading % 360) + 360) % 360 / 45) % 8;
    return '<div class="im-compass"><span class="im-compass-arrow">▲ ' + dirs[idx] + ' · ' + S.heading + '°</span><span>Home ◆ · Practice cave ◆ · Town ◇ (not found yet)</span><input type="range" min="0" max="359" value="' + S.heading + '" data-act="heading" aria-label="Turn around"></div>';
  }
  function nav() {
    return '<nav class="im-nav">' + MENUS.map(function (m) {
      return '<button class="im-navbtn' + (S.screen === m[0] ? ' is-on' : '') + '" data-goto="' + m[0] + '">' + esc(m[1]) + '</button>';
    }).join('') + '</nav>';
  }
  function panel(kind) {
    if (kind === 'settings') return '<div class="im-panel"><h2>Settings</h2><label>Sound ' + S.sound + '</label><input type="range" min="0" max="100" value="' + S.sound + '" data-act="sound"><label>Brightness ' + S.bright + '</label><input type="range" min="50" max="120" value="' + S.bright + '" data-act="bright"><label><input type="checkbox" data-act="bigbuttons"' + (S.bigButtons ? ' checked' : '') + '> Bigger buttons</label><p class="im-fine">These sit over the live scene. Nothing here leaves this device.</p><button class="im-btn" data-act="close-panel">Done</button></div>';
    if (kind === 'save') {
      var slots = [1, 2, 3].map(function (n) {
        var v = S.saves['slot' + n];
        return '<button class="im-btn" data-act="save-slot" data-slot="' + n + '">Save ' + n + (v ? ' — saved: ' + esc(v) : ' — empty') + '</button>'
          + '<button class="im-btn" data-act="load-slot" data-slot="' + n + '">Load ' + n + '</button>';
      }).join('');
      return '<div class="im-panel"><h2>Save and load</h2><p>Your place, your team and your story step, saved on this device.</p>' + slots + '<button class="im-btn" data-act="close-panel">Done</button></div>';
    }
    return '<div class="im-panel"><h2>Paused</h2><p>Your character is waiting where you left her.</p><button class="im-btn im-big" data-act="close-panel">Keep playing</button><button class="im-btn" data-act="open-panel" data-panel="settings">Settings</button><button class="im-btn" data-act="open-panel" data-panel="save">Save and load</button><button class="im-btn" data-act="goto" data-goto="main">Back home</button></div>';
  }
  function screenHTML() {
    var m = S.screen || 'boot', h = '';
    var top = '<div class="im-top"><button class="im-iconbtn" data-act="open-panel" data-panel="pause" aria-label="Pause">⏸ Pause</button><div class="im-topname">' + esc(S.selected) + '</div><button class="im-iconbtn" data-act="open-panel" data-panel="settings" aria-label="Settings">⚙ Settings</button><button class="im-iconbtn" data-act="open-panel" data-panel="save" aria-label="Save">💾 Save</button></div>';
    var actions = '<div class="im-actions"><button class="im-btn" data-act="open-panel" data-panel="pause">Pause</button><button class="im-btn" data-act="open-panel" data-panel="settings">Settings</button><button class="im-btn" data-act="open-panel" data-panel="save">Save and load</button><button class="im-btn" data-act="close">Close menus</button></div>';
    if (m === 'boot') h = '<div class="im-hero"><h1>Physique Lab</h1><p>Pick a character. Make her yours. Then play.</p>' + charCard(S.selected) + '<button class="im-btn im-big" data-goto="main">▶ Play</button><button class="im-btn" data-goto="gamestart">Start the story</button><button class="im-btn" data-goto="select">Pick a character first</button></div>';
    else if (m === 'main') h = '<div class="im-hero"><h1>Home</h1><p>Tap a card, turn around your picked character, or jump straight in.</p>' + bars() + compass() + '<div class="im-grid">' + FAVS.slice(0, 5).map(function (f) { return charCard(f.name); }).join('') + '</div><div class="im-grid"><button class="im-btn im-big" data-goto="select">▶ Pick a character</button><button class="im-btn im-big" data-goto="gamestart">▶ Start the story</button><button class="im-btn" data-goto="fight">Fight</button><button class="im-btn" data-goto="studio">Studio</button><button class="im-btn" data-goto="lifesim">Daily life</button></div><details class="im-debug"><summary>Technical detail (closed unless you open it)</summary><p>Immersive menus lab: one overlay, CSS art backgrounds, local storage only. Live 3D is owned by the existing viewer and live-minis labs; this file never draws a stand-in figure.</p></details></div>';
    else if (m === 'select') h = '<div class="im-hero"><h1>Pick a character</h1><p>Tap a card to pick her. Pick up to 4 for your team. Then the first thing you do is play — a pose show, then a fight.</p><div class="im-grid">' + FAVS.map(function (f) { return charCard(f.name, '<button class="im-btn im-small" data-act="team" data-name="' + esc(f.name) + '">' + (S.team.indexOf(f.name) > -1 ? '★ In your team' : 'Add to team') + '</button>'); }).join('') + '</div><p>Your team: ' + esc(S.team.join(', ') || 'none yet') + '</p><div class="im-grid"><button class="im-btn im-big" data-act="showcase">Show her off</button><button class="im-btn im-big" data-goto="fight">▶ Fight now</button><button class="im-btn" data-goto="gamestart">Start the story with this team</button></div><div id="im-showcase"></div></div>';
    else if (m === 'studio') h = '<div class="im-hero"><h1>Studio</h1><p>Pose her, try a move, and watch how she moves. Works fully once her real file is loaded.</p><div class="im-grid">' + ['Stand', 'Walk', 'Sit', 'Wave', 'Dance', 'Fight pose'].map(function (p) { return '<button class="im-btn" data-act="anim" data-anim="' + p + '">' + p + '</button>'; }).join('') + '</div><p>Now playing: ' + esc(S.anim) + '</p><label>Camera: <button class="im-btn" data-act="cam">Eye view / Turn-around view: ' + esc(S.cam) + '</button></label><p class="im-fine">Tap = poke. Drag = turn around her. Pinch = zoom. Double-tap = step back and frame her.</p></div>';
    else if (m === 'hud') h = '<div class="im-hero"><h1>On screen</h1><p>This is how the game looks while you play. The buttons over the scene pause it, open settings, or save — you never leave the scene for a plain page.</p>' + bars() + compass() + '<div class="im-minimap" id="im-minimap">Map · you are the bright dot · tap a quest mark to go there</div><p>Heat: <b>' + esc(S.heat) + '</b> <button class="im-btn" data-act="heat">Get noticed</button> <button class="im-btn" data-act="hide">Hide and cool down</button></p><p>Frame counter (fight): <b id="im-frames">0 frames · 0.0 ms</b> — 1 frame is 16.7 ms at 60 frames a second.</p><button class="im-btn" data-act="frame-start">Start frame counter</button><button class="im-btn" data-act="frame-stop">Stop</button></div>';
    else if (m === 'labpicker') h = '<div class="im-hero"><h1>Labs</h1><p>Every physics toy, as a big picture button over the scene.</p><div class="im-grid">' + ['Jiggle', 'Soft body', 'Ragdoll', 'Face', 'Cloth', 'Fight', 'Capture', 'Touch'].map(function (l) { return '<button class="im-btn" data-act="lab" data-lab="' + l + '">' + l + '</button>'; }).join('') + '</div><p id="im-labnote">Pick a lab to begin.</p></div>';
    else if (m === 'models') h = '<div class="im-hero"><h1>Models</h1><p>Everyone in your collection, favourites first. No picture is faked for a character with no file.</p><div class="im-grid">' + FAVS.map(function (f) { return charCard(f.name); }).join('') + '</div><button class="im-btn" data-act="load-device">Load from this device</button></div>';
    else if (m === 'collection') h = '<div class="im-hero"><h1>Collection</h1><p>Characters, props and places you have collected. Favourites first.</p><div class="im-grid">' + FAVS.map(function (f) { return '<div class="im-card"><b>' + esc(f.name) + '</b><p>' + (f.served ? 'File here in the app.' : 'No model yet — load from your device.') + '</p></div>'; }).join('') + '<div class="im-card"><b>Practice props</b><p>Chair, bed, lamp and bookcase already in the app.</p></div></div></div>';
    else if (m === 'archive') h = '<div class="im-hero"><h1>Archive</h1><p>Older 2D demos and practice notes, kept for reference.</p><div class="im-grid"><button class="im-btn" data-act="goto-tab" data-tab="tab-demos">2D demos</button><button class="im-btn" data-act="goto-tab" data-tab="tab-drills">Practice drills</button></div></div>';
    else if (m === 'about') h = '<div class="im-hero"><h1>About</h1><p>Physique Lab is a phone-first 3D character physics sandbox. Real rigged models, jiggle, soft body, ragdoll, face and fight moves — all on your device.</p><p class="im-fine">Built from open tools: Three.js, Rapier and Blender-style rigs. Commercial games taught us only how their menus feel — no game files were copied.</p></div>';
    else if (m === 'demos') h = '<div class="im-hero"><h1>Demos</h1><p>Short moving demos. Tap one to open it in the app.</p><div class="im-grid"><button class="im-btn" data-act="goto-tab" data-tab="tab-demos">Ragdoll demo</button><button class="im-btn" data-act="goto-tab" data-tab="tab-demos">Jiggle tower</button><button class="im-btn" data-act="goto-tab" data-tab="tab-demos">Zero-gravity orbit</button></div></div>';
    else if (m === 'drills') h = '<div class="im-hero"><h1>Practice</h1><p>Learn by doing. Each drill is a small job with a clear finish.</p><div class="im-grid">' + ['Posing', 'Jiggle', 'Cloth', 'Ragdoll', 'Binding', 'Rigging', 'Soft body'].map(function (d) { return '<button class="im-btn" data-act="drill" data-drill="' + d + '">' + d + '</button>'; }).join('') + '</div><p id="im-drillnote">Pick a drill.</p></div>';
    else if (m === 'lifesim') h = '<div class="im-hero"><h1>Daily life</h1><p>Look after her day: food, rest, fun and friends. Small choices change the bars.</p><div class="im-bars"><label>Hunger <span>' + S.hunger + '</span></label><div class="im-bar"><i style="width:' + S.hunger + '%;background:#7ee787"></i></div><label>Energy <span>' + S.energy + '</span></label><div class="im-bar"><i style="width:' + S.energy + '%;background:#ffc44d"></i></div><label>Fun <span>' + S.fun + '</span></label><div class="im-bar"><i style="width:' + S.fun + '%;background:#f778ba"></i></div><label>Friends <span>' + S.friends + '</span></label><div class="im-bar"><i style="width:' + S.friends + '%;background:#4db8ff"></i></div></div><div class="im-grid"><button class="im-btn" data-act="need" data-need="hunger">🍽 Eat</button><button class="im-btn" data-act="need" data-need="energy">💤 Rest</button><button class="im-btn" data-act="need" data-need="fun">🎮 Play</button><button class="im-btn" data-act="need" data-need="friends">💬 Visit a friend</button></div></div>';
    else if (m === 'fight') h = '<div class="im-hero"><h1>Fight</h1><p>First you see her idle and posing. Then the fight starts at once — no long menus in between.</p>' + charCard(S.selected) + '<p>Frame counter: <b id="im-frames">0 frames · 0.0 ms</b></p><table class="im-table"><tr><th>Move</th><th>Start</th><th>Hit</th><th>Recover</th></tr><tr><td>Quick jab</td><td>5 frames · 83.5 ms</td><td>3 frames</td><td>10 frames</td></tr><tr><td>Strong kick</td><td>12 frames · 200.4 ms</td><td>4 frames</td><td>18 frames</td></tr><tr><td>Spin move</td><td>18 frames · 300.6 ms</td><td>6 frames</td><td>24 frames</td></tr></table><div class="im-grid"><button class="im-btn im-big" data-act="frame-start">▶ Fight</button><button class="im-btn" data-act="frame-stop">Stop</button><button class="im-btn" data-act="wheel">Open move wheel</button></div><div id="im-wheel"></div></div>';
    else if (m === 'animlib') h = '<div class="im-hero"><h1>Moves</h1><p>Every move in the library. Tap one to play it on the loaded model.</p><div class="im-grid">' + ['Idle breath', 'Blink', 'Walk', 'Run', 'Wave', 'Punch', 'Kick', 'Dance', 'Sit', 'Jump'].map(function (a) { return '<button class="im-btn' + (S.anim === a ? ' is-on' : '') + '" data-act="anim" data-anim="' + a + '">' + a + '</button>'; }).join('') + '</div><p>Now playing: ' + esc(S.anim) + '</p></div>';
    else if (m === 'expansion') h = '<div class="im-hero"><h1>Extra layers</h1><p>Switch on extra systems without leaving the scene.</p><div class="im-grid">' + ['Weather', 'Day and night', 'Crowd', 'Pets', 'Vehicles', 'Photo mode'].map(function (l) { return '<button class="im-btn" data-act="layer" data-layer="' + l + '">' + l + (S.layers[l] ? ' ✓ on' : ' — off') + '</button>'; }).join('') + '</div></div>';
    else if (m === 'gamestart') h = gameStartHTML();
    else if (m === 'videodownloader') h = '<div class="im-hero"><h1>Video saver</h1><p>Paste a video link you own or are allowed to use. The queue stays on this device; the full saver lab handles the file.</p><input class="im-input" id="im-vurl" placeholder="Paste a video link here" aria-label="Video link"><button class="im-btn" data-act="vqueue">Add to queue</button><p id="im-vnote">Queue is empty.</p><p class="im-fine">Downloaded videos are never put in the public app files.</p></div>';
    else if (m === 'anatomy') h = '<div class="im-hero"><h1>Body</h1><p>Learn how a body is built, layer by layer. Labels only here — the detailed body lab opens in the app.</p><div class="im-grid"><button class="im-btn" data-goto="anatomylayers">Body layers</button><button class="im-btn" data-act="goto-tab" data-tab="tab-lab">Open body lab</button></div></div>';
    else if (m === 'anatomylayers') h = '<div class="im-hero"><h1>Body layers</h1><p>Turn layers on and off to see what sits under what.</p><div class="im-grid">' + ['Skin', 'Muscle', 'Bone', 'Organs', 'Face muscles'].map(function (l) { return '<button class="im-btn" data-act="layer" data-layer="' + l + '">' + l + (S.layers[l] ? ' ✓ on' : ' — off') + '</button>'; }).join('') + '</div><p>On now: ' + esc(Object.keys(S.layers).filter(function (k) { return S.layers[k]; }).join(', ') || 'none') + '</p></div>';
    else if (m === 'topfive') h = '<div class="im-hero"><h1>Top five</h1><p>Your five favourites, in your order.</p><div class="im-grid">' + FAVS.slice(0, 5).map(function (f, i) { return '<div class="im-card"><b>' + (i + 1) + '. ' + esc(f.name) + '</b><p>' + (f.served ? 'File here in the app.' : 'No model yet') + '</p></div>'; }).join('') + '</div><p>Full favourite order: Adri, Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy 2.0, Kasumi, Chun-li Summer.</p></div>';
    else h = '<div class="im-hero"><h1>' + esc(m) + '</h1><p>This menu is open.</p></div>';
    return top + '<div class="im-body" id="im-body">' + h + actions + '</div>' + nav() + (S.panel ? '<div class="im-scrim">' + panel(S.panel) + '</div>' : '');
  }
  function gameStartHTML() {
    var steps = [
      '1. Make your character first — she is the first boss to beat, in a good way: get her right before the story starts.',
      '2. Pick how she grew up: city, travelling, or workshop trained. That choice teaches you the controls in a short opening.',
      '3. Try the practice cave (you can skip it). Then the open world unlocks.',
      '4. Your first goal: gather your party and find what is wrong — then free play opens up.'
    ];
    var quests = ['◆ Meet your team at Home', '◆ Practice cave: learn to move', '◆ Open world: reach the Town', '◆ Gather the party'];
    var missions = ['Prologue: learn to move, aim, use your phone and drive', 'Mission 1: reach the Town', 'Mission 2: gather the party'];
    return '<div class="im-hero"><h1>Start the story</h1><p>Maker first, then a short opening that teaches you as you play, then the world opens.</p>'
      + '<h2>How she grew up</h2><div class="im-grid">' + ['Born in the city', 'Grew up travelling', 'Trained in a workshop'].map(function (l) { return '<button class="im-btn' + (S.lifepath === l ? ' is-on' : '') + '" data-act="lifepath" data-life="' + l + '">' + l + '</button>'; }).join('') + '</div><p>' + (S.lifepath ? 'You picked: ' + esc(S.lifepath) + '. Your opening teaches move, aim, phone and drive.' : 'Pick one to begin.') + '</p>'
      + '<h2>Your story steps</h2><ol class="im-steps">' + steps.map(function (s) { return '<li>' + s + '</li>'; }).join('') + '</ol>'
      + '<label><input type="checkbox" data-act="skipcave"' + (S.skipCave ? ' checked' : '') + '> Skip the practice cave and open the world at once</label>'
      + '<h2>Quest marks — tap one to go there</h2><div class="im-grid">' + quests.map(function (q, i) { return '<button class="im-btn" data-act="quest" data-q="' + i + '">' + q + (S.quest === i ? ' ★ here' : '') + '</button>'; }).join('') + '</div><p>Story step now: ' + esc(quests[S.quest] || quests[0]) + '</p>'
      + '<h2>Missions — finish, retry from a checkpoint, or replay</h2><div class="im-grid">' + missions.map(function (mm, i) { return '<button class="im-btn" data-act="mission" data-m="' + i + '">' + mm + (S.mission === i ? ' ★ now' : '') + '</button>'; }).join('') + '</div><p>Mission now: ' + esc(missions[S.mission]) + ' — <button class="im-btn im-small" data-act="retry">Retry from checkpoint</button> <button class="im-btn im-small" data-act="replay">Replay mission</button></p>'
      + '<h2>Switch character</h2><p>Switching leaves the other character living her day off-screen.</p><div class="im-grid">' + FAVS.slice(0, 3).map(function (f) { return '<button class="im-btn" data-act="switch" data-name="' + esc(f.name) + '">' + esc(f.name) + (S.switched === f.name ? ' ★ playing' : ' — off-screen: ' + esc(S.offscreen[f.name] || 'waiting at Home')) + '</button>'; }).join('') + '</div>'
      + '<h2>Your stuff</h2><p>Categories and favourites, like a proper backpack.</p><div class="im-grid">' + ['Food', 'Clothes', 'Tools', 'Photos'].map(function (c) { return '<button class="im-btn" data-act="invcat" data-cat="' + c + '">' + c + '</button>'; }).join('') + '</div><p id="im-invnote">Pick a category.</p><p>Skills grow by using them — Move ' + (S.skills.Move || 1) + ', Fight ' + (S.skills.Fight || 1) + ', Talk ' + (S.skills.Talk || 1) + '. <button class="im-btn im-small" data-act="useskill" data-skill="Move">Use: move</button> <button class="im-btn im-small" data-act="useskill" data-skill="Fight">Use: fight</button> <button class="im-btn im-small" data-act="useskill" data-skill="Talk">Use: talk</button></p>'
      + '<h2>World map — only places you have found can be fast-travelled to</h2><div class="im-grid">' + ['Home', 'Practice cave', 'Town', 'Beach', 'Mountain'].map(function (p) { return '<button class="im-btn" data-act="travel" data-place="' + p + '">' + p + (S.discovered.indexOf(p) > -1 ? ' ✓ found — tap to travel' : ' ◇ not found yet') + '</button>'; }).join('') + '</div><p id="im-travelnote">You are at Home.</p>'
      + '<h2>Phone</h2><div class="im-grid">' + ['Contacts', 'Messages', 'Email', 'Camera'].map(function (t) { return '<button class="im-btn' + (S.phoneTab === t ? ' is-on' : '') + '" data-act="phonetab" data-tab="' + t + '">' + t + '</button>'; }).join('') + '</div><p>' + (S.phoneTab === 'Camera' ? 'Camera opens on your device when a model is loaded; no photo is faked here.' : 'Phone tab: ' + esc(S.phoneTab) + ' — your messages and contacts live on your device.') + '</p>'
      + '<button class="im-btn im-big" data-goto="select">▶ Pick your team and begin</button></div>';
  }
  var root = null, frameTimer = null, frameCount = 0;
  function render() {
    if (!root) return;
    root.innerHTML = screenHTML();
    root.className = 'im-root' + (S.bigButtons ? ' im-bigbtn' : '');
    root.style.setProperty('--im-bright', (S.bright || 100) + '%');
    save();
  }
  function open(screen) {
    if (!root) build();
    S.screen = screen || 'boot'; S.panel = null; render();
    root.classList.add('is-open');
    if (screen === 'hud') drawMinimap();
  }
  function close() { if (root) root.classList.remove('is-open'); stopFrames(); }
  function build() {
    var st = document.createElement('style');
    st.textContent = '.im-launch{position:fixed;right:14px;bottom:86px;z-index:9998;padding:14px 18px;border-radius:999px;border:0;background:#f778ba;color:#fff;font-size:17px;font-weight:700;box-shadow:0 6px 24px rgba(0,0,0,.4);cursor:pointer}'
      + '.im-root{position:fixed;inset:0;z-index:9999;display:none;overflow-y:auto;background:linear-gradient(160deg,#0f2a3d 0%,#123f3a 45%,#3d1a2e 100%);color:#fff;font-family:system-ui,sans-serif;transition:opacity .35s ease}'
      + '.im-root.is-open{display:block}.im-root.im-bigbtn button{font-size:18px}'
      + '.im-top{position:sticky;top:0;display:flex;gap:8px;align-items:center;padding:12px;background:rgba(0,0,0,.45);z-index:5}'
      + '.im-topname{flex:1;text-align:center;font-weight:700}.im-iconbtn,.im-btn{min-height:48px;padding:12px 16px;border-radius:14px;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.14);color:#fff;font-size:16px;cursor:pointer}'
      + '.im-btn.im-big{font-size:19px;font-weight:700;background:#f778ba;border-color:#f778ba}.im-btn.is-on{background:#ffd166;color:#222;border-color:#ffd166}'
      + '.im-body{padding:16px 16px 120px;max-width:720px;margin:0 auto}.im-hero h1{font-size:34px;margin:8px 0}.im-hero h2{font-size:21px;margin:22px 0 8px}'
      + '.im-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0}.im-card{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.3);border-radius:18px;padding:14px;animation:imsway 4s ease-in-out infinite}'
      + '.im-card.is-picked{outline:3px solid #ffd166}.im-nomodel{font-size:20px;font-weight:700}.im-live{font-weight:700;color:#7ee787}.im-fine{opacity:.85;font-size:14px;line-height:1.4}'
      + '.im-bars label{display:flex;justify-content:space-between;margin-top:8px}.im-bar{height:14px;background:rgba(255,255,255,.2);border-radius:99px;overflow:hidden}.im-bar i{display:block;height:100%}'
      + '.im-compass{background:rgba(0,0,0,.4);border-radius:14px;padding:12px;margin:12px 0}.im-compass-arrow{display:block;font-weight:700;margin-bottom:6px}.im-compass input{width:100%}'
      + '.im-minimap{background:rgba(0,0,0,.5);border:1px dashed rgba(255,255,255,.5);border-radius:14px;padding:26px;text-align:center;margin:12px 0}'
      + '.im-table{width:100%;border-collapse:collapse;margin:12px 0}.im-table th,.im-table td{border:1px solid rgba(255,255,255,.3);padding:8px;text-align:left;font-size:14px}'
      + '.im-input{width:100%;min-height:48px;border-radius:12px;border:1px solid #fff;padding:10px;font-size:16px;box-sizing:border-box}'
      + '.im-nav{position:fixed;left:0;right:0;bottom:0;display:flex;gap:6px;overflow-x:auto;padding:10px;background:rgba(0,0,0,.7);z-index:6}.im-navbtn{flex:0 0 auto;min-height:44px;padding:8px 12px;border-radius:999px;border:1px solid rgba(255,255,255,.3);background:transparent;color:#fff;font-size:14px}.im-navbtn.is-on{background:#ffd166;color:#222}'
      + '.im-scrim{position:fixed;inset:0;background:rgba(0,0,0,.65);display:flex;align-items:flex-end;justify-content:center;z-index:10}.im-panel{background:#16283a;border-radius:22px 22px 0 0;padding:20px;width:100%;max-width:560px;max-height:82vh;overflow-y:auto}.im-panel input[type=range]{width:100%}'
      + '.im-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}.im-debug{background:rgba(0,0,0,.35);border-radius:12px;padding:12px;margin-top:16px}.im-steps li{margin:8px 0;line-height:1.5}'
      + '@keyframes imsway{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}';
    document.head.appendChild(st);
    root = document.createElement('div'); root.id = 'im-root'; document.body.appendChild(root);
    var launch = document.createElement('button');
    launch.className = 'im-launch'; launch.textContent = '▶ Immersive menus';
    launch.addEventListener('click', function () { open('boot'); });
    document.body.appendChild(launch);
    root.addEventListener('click', onClick);
    root.addEventListener('input', onInput);
    root.addEventListener('change', onInput);
    if (location.hash === '#immersive') open('boot');
  }
  function drawMinimap() {
    var el = document.getElementById('im-minimap');
    if (el) el.textContent = 'Map · heading ' + S.heading + '° · ◆ Home · ◆ Practice cave · ◇ Town (not found yet) · you are the bright dot in the middle';
  }
  function startFrames() {
    stopFrames(); frameCount = 0;
    frameTimer = setInterval(function () {
      frameCount++;
      var el = document.getElementById('im-frames');
      if (el) el.textContent = frameCount + ' frames · ' + (frameCount * 16.7).toFixed(1) + ' ms';
    }, 1000 / 60);
  }
  function stopFrames() { if (frameTimer) clearInterval(frameTimer); frameTimer = null; }
  function onInput(e) {
    var t = e.target, a = t.getAttribute('data-act'); if (!a) return;
    if (a === 'heading') { S.heading = +t.value; drawMinimap(); save(); }
    if (a === 'sound') S.sound = +t.value;
    if (a === 'bright') S.bright = +t.value;
    if (a === 'bigbuttons') S.bigButtons = t.checked;
    if (a === 'skipcave') S.skipCave = t.checked;
    save(); if (a === 'bright' || a === 'bigbuttons') render();
  }
  function onClick(e) {
    var b = e.target.closest('[data-goto],[data-act],[data-pick]'); if (!b) return;
    if (b.hasAttribute('data-pick')) { S.selected = b.getAttribute('data-pick'); render(); return; }
    var g = b.getAttribute('data-goto');
    if (g) { S.screen = g; S.panel = null; stopFrames(); render(); if (g === 'hud') drawMinimap(); return; }
    var a = b.getAttribute('data-act');
    if (a === 'close') { close(); return; }
    if (a === 'save-slot') { S.saves['slot' + b.getAttribute('data-slot')] = S.selected + ' · team ' + S.team.join(', ') + ' · story step ' + (S.quest + 1); render(); return; }
    if (a === 'load-slot') { var sv = S.saves['slot' + b.getAttribute('data-slot')]; if (sv) alert('Loaded: ' + sv); else alert('That save slot is empty.'); return; }
    if (a === 'open-panel') { S.panel = b.getAttribute('data-panel'); render(); return; }
    if (a === 'close-panel') { S.panel = null; render(); return; }
    if (a === 'load-device') {
      var inp = document.querySelector('#llInput');
      if (inp) { close(); inp.click(); } else alert('Load from this device: use the Models screen in the app to pick her file.');
      return;
    }
    if (a === 'open-app') { close(); var tab = document.querySelector('[data-tab="tab-models"]'); if (tab) tab.click(); return; }
    if (a === 'team') {
      var n = b.getAttribute('data-name'), i = S.team.indexOf(n);
      if (i > -1) S.team.splice(i, 1); else if (S.team.length < 4) S.team.push(n); else alert('Your team is full at 4. Remove one first.');
      render(); return;
    }
    if (a === 'showcase') { var s = document.getElementById('im-showcase'); if (s) s.innerHTML = '<div class="im-card"><b>' + esc(S.selected) + ' — pose show</b><p>Idle, turn, and pose. The live model shows here once her file is loaded; until then this card stays honest text.</p></div>'; return; }
    if (a === 'anim') { S.anim = b.getAttribute('data-anim'); render(); return; }
    if (a === 'cam') { S.cam = S.cam === 'Orbit' ? 'Eye view' : 'Orbit'; render(); return; }
    if (a === 'lab') { var ln = document.getElementById('im-labnote'); if (ln) ln.textContent = b.getAttribute('data-lab') + ' lab picked — open it from the Lab screen in the app for the full physics version.'; return; }
    if (a === 'drill') { var dn = document.getElementById('im-drillnote'); if (dn) dn.textContent = b.getAttribute('data-drill') + ' drill picked — practice notes open from the Drills screen in the app.'; return; }
    if (a === 'need') { var need = b.getAttribute('data-need'); S[need] = Math.min(100, (S[need] || 50) + 15); render(); return; }
    if (a === 'layer') { var l = b.getAttribute('data-layer'); S.layers[l] = !S.layers[l]; render(); return; }
    if (a === 'lifepath') { S.lifepath = b.getAttribute('data-life'); render(); return; }
    if (a === 'quest') { S.quest = +b.getAttribute('data-q'); render(); return; }
    if (a === 'mission') { S.mission = +b.getAttribute('data-m'); render(); return; }
    if (a === 'retry') { alert('Back at the last checkpoint for: ' + (['Prologue', 'Mission 1', 'Mission 2'][S.mission] || 'this mission')); return; }
    if (a === 'replay') { alert('Replaying from the start: ' + (['Prologue', 'Mission 1', 'Mission 2'][S.mission] || 'this mission')); return; }
    if (a === 'switch') {
      var old = S.switched, nm = b.getAttribute('data-name');
      S.offscreen[old] = 'waiting at Home'; S.switched = nm; S.selected = nm; render(); return;
    }
    if (a === 'invcat') { var inv = document.getElementById('im-invnote'); if (inv) inv.textContent = b.getAttribute('data-cat') + ': tap ★ on an item to favourite it. Favourites: ' + (S.favItems.join(', ') || 'none yet'); return; }
    if (a === 'useskill') { var sk = b.getAttribute('data-skill'); S.skills[sk] = (S.skills[sk] || 1) + 1; render(); return; }
    if (a === 'travel') {
      var p = b.getAttribute('data-place'), tn = document.getElementById('im-travelnote');
      if (S.discovered.indexOf(p) > -1) { if (tn) tn.textContent = 'Travelled to ' + p + '.'; }
      else if (tn) tn.textContent = p + ' is not found yet — you can only fast-travel to places you have found.';
      return;
    }
    if (a === 'phonetab') { S.phoneTab = b.getAttribute('data-tab'); render(); return; }
    if (a === 'heat') { S.heat = 'Searching…'; render(); setTimeout(function () { S.heat = 'Cooling down…'; render(); setTimeout(function () { S.heat = 'Clear'; render(); }, 3000); }, 3000); return; }
    if (a === 'hide') { S.heat = 'Cooling down…'; render(); setTimeout(function () { S.heat = 'Clear'; render(); }, 2000); return; }
    if (a === 'frame-start') startFrames();
    if (a === 'frame-stop') stopFrames();
    if (a === 'wheel') { var w = document.getElementById('im-wheel'); if (w) w.innerHTML = '<div class="im-grid">' + ['Quick jab', 'Strong kick', 'Block', 'Dodge', 'Grab', 'Taunt', 'Switch character', 'Pause'].map(function (x) { return '<button class="im-btn">' + x + '</button>'; }).join('') + '</div><p class="im-fine">Hold-to-open wheel: pick a move without leaving the fight.</p>'; return; }
    if (a === 'vqueue') {
      var v = document.getElementById('im-vurl'), note = document.getElementById('im-vnote');
      if (v && v.value && note) note.textContent = 'In your device queue: ' + v.value + ' — the full saver lab handles the actual file on your device.';
      return;
    }
    if (a === 'goto-tab') { close(); var tb = document.querySelector('[data-tab="' + b.getAttribute('data-tab') + '"]'); if (tb) tb.click(); return; }
  }
  window.PhysiqueImmersive = { open: open, close: close, favorites: FAVS, menus: MENUS.map(function (m) { return m[0]; }) };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
