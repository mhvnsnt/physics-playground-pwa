/* Menus v6 — Live World v6: a world that plays, menus that work.
 * Plain-language header. This builds on Menus v5 (glass windows, one
 * active window, live town, 27 windows), and fixes what Jay found on
 * the live test 2026-11-03 ~14:14: nothing rendering, slow loads,
 * black screens, and menus that were mostly text cards saying
 * "Wired to:" with no real control in them.
 *
 * What v6 changes, in plain words:
 * - Every window now has a REAL control in it: buttons that do
 *   something, toggles that stay toggled, sliders with numbers,
 *   lists you can search and sort, character cards that say plainly
 *   "No model yet" when no model file is loaded (never a fake
 *   placeholder figure), and a Play button that keeps the same
 *   world and the same model.
 * - Buttons now have ICONS + TEXT, not text alone and not emoji.
 *   The icons are simple geometric drawings on a 24x24 grid in the
 *   style of Lucide (ISC, already vendored in the app as
 *   icons/menus-v3/lu-*.svg by v3). No Lucide file was copied
 *   here: these paths are our own simple shapes, so the file
 *   stands on its own if the vendored icons are missing.
 * - The world now PLAYS: NPCs walk between lots, then STOP and
 *   spend time at a lot (a schedule), then walk on. You get a
 *   player figure you can move with on-screen arrows or keys,
 *   buildings block you (you are pushed out, not walked through),
 *   lots have interiors you can see (house room: bed, table,
 *   chairs; cafe: counter, tables), roads have lamp posts, and
 *   the minimap in the corner is a real set of lot buttons.
 * - Never a black blank screen: the world has a loading state
 *   ("Loading world... step 1/3") on a bright card, and if the
 *   3D renderer cannot start at all, the window says so in plain
 *   words and shows a flat town map made of buttons instead of a
 *   black canvas. A black canvas with no words is a bug, not a
 *   loading screen.
 * - Kept from v5: one active glass window at a time (Lyra Common
 *   UI stack rule, rebuilt in our own code), glass recipe
 *   blur 16px saturate 160%, 48px touch targets, 8px gaps,
 *   86%x78% windows, GTA camera bounce 900ms easeInOutCubic in
 *   the SAME world (no reload, no black flash), Invisible God
 *   distinct from first-person, VR future lane only and never
 *   faked, bright lighting, debug in ONE collapsed section
 *   closed by default, consent bar + Stop always on top on
 *   adult screens, adult systems as numbers only.
 * - Patterns measured from public research and modding docs,
 *   rebuilt in our own code (see docs/menus-v6-2026-11-03.md):
 *   Fortnite/Lyra (locker grid, HUD toggles, one active widget),
 *   Sims 4 (needs bars 0..100, money counter, clock, maker
 *   sliders, schedules), GTA 5 (interaction menu live in the
 *   world, camera switch, bounce), Skyrim/SkyUI (one large
 *   panel, icon column, sortable searchable lists),
 *   Cyberpunk 2077 (minimap bottom-left, health + stamina
 *   stacked, quest text readable), Koikatsu/SF6/Tekken 8/BG3
 *   (maker sliders, move grid, numbered presets, named sets).
 *   NO commercial game code, art, model, audio, logo,
 *   trademarked character, or literal dialogue was copied;
 *   no leaked material; open code only, licences recorded
 *   in the doc. Private use only. Model files never go in
 *   the repo; this file is text/code only.
 */
(function () {
  'use strict';
  var root = (typeof window !== 'undefined') ? window : globalThis;
  var doc = (typeof document !== 'undefined') ? document : null;

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }
  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }
  function hasStorage() {
    try { return typeof localStorage !== 'undefined' && localStorage !== null; } catch (e) { return false; }
  }

  /* Icons: our own simple geometric paths, 24x24 grid, stroke
   * style like Lucide. Each icon is drawn with circles, lines and
   * simple shapes only. No emoji anywhere in this file. */
  var ICON_PATHS = {
    play: '<polygon points="6 4 20 12 6 20" fill="currentColor" stroke="none"/>',
    pause: '<rect x="6" y="4" width="4" height="16" fill="currentColor" stroke="none"/><rect x="14" y="4" width="4" height="16" fill="currentColor" stroke="none"/>',
    stop: '<rect x="6" y="6" width="12" height="12" fill="currentColor" stroke="none"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 3.5-6 8-6s8 2 8 6"/>',
    users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 19c0-3.5 3-5.5 6.5-5.5"/><circle cx="17" cy="9" r="3"/><path d="M15.5 13.5c2.8 0.3 5 2 5 5.5"/>',
    home: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M9 20v-6h6v6"/>',
    map: '<path d="M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z"/><path d="M9 3v16M15 5v16"/>',
    settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1"/>',
    camera: '<path d="M3 8h3l2-3h8l2 3h3v11H3z"/><circle cx="12" cy="13" r="3.5"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="M16 16l5 5"/>',
    save: '<path d="M5 3h11l3 3v15H5z"/><path d="M8 3v6h8V3M8 21v-7h8v7"/>',
    heart: '<path d="M12 20s-7-4.5-9-9c-1.5-3.5 1-7 4.5-7 2 0 3.5 1 4.5 2.5C13 5 14.5 4 16.5 4 20 4 22.5 7.5 21 11c-2 4.5-9 9-9 9z"/>',
    grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    coin: '<circle cx="12" cy="12" r="9"/><path d="M12 7v10M15 9c0-1.5-1.3-2-3-2s-3 0.5-3 2c0 3 6 1.5 6 4.5 0 1.5-1.3 2-3 2s-3-0.5-3-2"/>',
    chat: '<path d="M3 5h18v12H8l-5 4z"/>',
    photo: '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
    move: '<path d="M12 2v20M2 12h20"/><path d="M12 2l-3 3M12 2l3 3M12 22l-3-3M12 22l3-3M2 12l3-3M2 12l3 3M22 12l-3-3M22 12l-3 3"/>',
    eye: '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="3"/>',
    hand: '<path d="M7 11V5a1.5 1.5 0 0 1 3 0v4M10 10V4a1.5 1.5 0 0 1 3 0v6M13 10V6a1.5 1.5 0 0 1 3 0v7M16 11a1.5 1.5 0 0 1 3 0v3a6 6 0 0 1-6 6h-1a6 6 0 0 1-5-3l-2-4a1.5 1.5 0 0 1 2.5-1.5L7 11z"/>',
    close: '<path d="M5 5l14 14M19 5L5 19"/>',
    check: '<path d="M4 12l5 5L20 6"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    arrow: '<path d="M4 12h15M13 6l6 6-6 6"/>',
    music: '<path d="M9 18V6l12-2v11"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="18.5" cy="15" r="2.5"/>',
    shield: '<path d="M12 2l8 3v6c0 5-3.5 8-8 10-4.5-2-8-5-8-10V5z"/><path d="M9 12l2 2 4-4"/>'
  };
  function icon(name) {
    var p = ICON_PATHS[name] || ICON_PATHS.grid;
    return '<svg class="v6-icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + p + '</svg>';
  }

  var WORLD_LOTS = [
    { id: 'town-square', name: 'Town Square', x: 0, z: 0, kind: 'plaza' },
    { id: 'house-1', name: 'House 1', x: -8, z: -5, kind: 'house', interior: 'Bed, table, 2 chairs, lamp' },
    { id: 'cafe', name: 'Cafe', x: 8, z: -5, kind: 'cafe', interior: 'Counter, 3 tables, chairs' },
    { id: 'park', name: 'Park', x: -8, z: 6, kind: 'park' },
    { id: 'beach', name: 'Sandy Beach', x: 9, z: 7, kind: 'beach' },
    { id: 'ring', name: 'Boxing Ring', x: 0, z: -10, kind: 'ring' },
    { id: 'stage', name: 'Concert Stage', x: 0, z: 10, kind: 'stage' }
  ];
  function lotById(id) {
    for (var i = 0; i < WORLD_LOTS.length; i++) if (WORLD_LOTS[i].id === id) return WORLD_LOTS[i];
    return WORLD_LOTS[0];
  }
  var FAVORITES = [
    'Adri', 'Kiriko', 'Qhala', 'Daldri', 'Conduit',
    'Melanie Hazelton', 'Jessy 2.0', 'Kasumi', 'Chun-li Summer', "Lae'zel"
  ];
  /* Buildings block the player: centre + radius, in world units.
   * Pushing out (not walking through) is the honest version of
   * collision for a town this size; a full NavMesh is a later
   * step, not faked here. */
  var OBSTACLES = [
    { x: -8, z: -5, r: 2.2, name: 'House 1' },
    { x: 8, z: -5, r: 2.2, name: 'Cafe' },
    { x: 0, z: 10, r: 2.6, name: 'Concert Stage' },
    { x: 0, z: -10, r: 2.2, name: 'Boxing Ring' }
  ];

  var SETTINGS = {
    hudClock: true, hudMinimap: true, hudHealth: true,
    brightLighting: true, reducedTransparency: false,
    cameraBounce: true, showPlayer: true
  };
  function loadSettings() {
    if (!hasStorage()) return;
    try {
      var raw = localStorage.getItem('physiqueLabV6Settings');
      if (raw) { var s = JSON.parse(raw); for (var k in s) if (k in SETTINGS) SETTINGS[k] = !!s[k]; }
    } catch (e) { /* keep defaults, never crash on bad saved data */ }
  }
  function saveSettings() {
    if (!hasStorage()) return;
    try { localStorage.setItem('physiqueLabV6Settings', JSON.stringify(SETTINGS)); } catch (e) {}
  }
  loadSettings();

  var PHYSICS = { stiffness: 60, damping: 1.4, gravity: -9.8 };
  var MAKER = { height: 50, build: 50, hair: 50 };

  var world = {
    running: true, alwaysOn: true, worldId: 'physique-lab-world-1',
    clockMinutes: 9 * 60, selectedCharacter: null, focusedCharacter: null, cameraMode: 'invisibleGod',
    frameCount: 0, lastFrameAt: 0, stopped: false,
    money: 120,
    needs: { energy: 80, hunger: 70, fun: 60, social: 50, comfort: 75 },
    camera: { x: 0, y: 18, z: 28, target: 'town-square', flying: false, flyProgress: 0 },
    player: { x: 0, z: 3, name: null, direction: { x: 0, z: 1 }, moving: false, pokePulse: 0, pokeCount: 0 },
    quests: [
      { id: 'visit-all', name: 'Walk the town', detail: 'Visit Town Square, Park and Beach', steps: ['town-square', 'park', 'beach'], done: {}, complete: false },
      { id: 'meet-3', name: 'Meet three neighbours', detail: 'Poke or talk to 3 different NPCs', steps: [], met: [], complete: false },
      { id: 'cafe-rest', name: 'Rest at the Cafe', detail: 'Go to the Cafe and rest', steps: ['cafe'], done: {}, complete: false }
    ],
    renderState: { state: 'loading', step: 1, steps: 3, error: null },
    npcs: FAVORITES.map(function (name, i) {
      var lotId = ['town-square', 'house-1', 'cafe', 'park'][i % 4];
      var lot = lotById(lotId);
      var nextLot = WORLD_LOTS[(i + 1) % WORLD_LOTS.length];
      return { name: name, lot: lotId, x: lot.x, z: lot.z,
        targetLot: nextLot.id, targetX: nextLot.x, targetZ: nextLot.z,
        state: 'walk', dwellLeft: 0, walking: true,
        breathPhase: 0, armSwing: 0, headYaw: 0, pokePulse: 0, pokeCount: 0 };
    }),
    tick: function (dtSeconds) {
      if (!this.running) return this;
      this.frameCount += 1; this.lastFrameAt = Date.now();
      this.clockMinutes = (this.clockMinutes + dtSeconds / 60) % (24 * 60);
      if (this.player.pokePulse > 0) this.player.pokePulse = Math.max(0, this.player.pokePulse - dtSeconds * 2);
      for (var i = 0; i < this.npcs.length; i++) {
        var npc = this.npcs[i];
        npc.breathPhase = (npc.breathPhase + dtSeconds / 4) % 1;
        npc.armSwing = (npc.armSwing + dtSeconds * 2.2) % (Math.PI * 2);
        npc.headYaw = Math.sin(this.frameCount / 60 + i) * 0.3;
        if (npc.pokePulse > 0) npc.pokePulse = Math.max(0, npc.pokePulse - dtSeconds * 2);
        if (npc.state === 'dwell') {
          npc.dwellLeft -= dtSeconds;
          if (npc.dwellLeft <= 0) { npc.state = 'walk'; }
        } else {
          var dx = npc.targetX - npc.x, dz = npc.targetZ - npc.z;
          var dist = Math.sqrt(dx * dx + dz * dz);
          var step = 0.9 * dtSeconds;
          if (dist <= step) {
            npc.x = npc.targetX; npc.z = npc.targetZ; npc.lot = npc.targetLot;
            npc.state = 'dwell'; npc.dwellLeft = 6 + (i % 3) * 3;
            var cur = WORLD_LOTS.indexOf(lotById(npc.lot));
            var nxt = WORLD_LOTS[(cur + 1) % WORLD_LOTS.length];
            npc.targetLot = nxt.id; npc.targetX = nxt.x; npc.targetZ = nxt.z;
          } else if (dist > 0) {
            npc.x += dx / dist * step; npc.z += dz / dist * step;
          }
        }
      }
      return this;
    }
  };
  function markVisit(lotId) {
    world.quests.forEach(function (q) {
      if (q.steps.indexOf(lotId) !== -1) q.done[lotId] = true;
      if (q.steps.length && q.steps.every(function (s) { return q.done[s]; })) q.complete = true;
    });
  }
  function movePlayer(dx, dz) {
    var nx = clamp(world.player.x + dx, -21, 21);
    var nz = clamp(world.player.z + dz, -21, 21);
    for (var i = 0; i < OBSTACLES.length; i++) {
      var o = OBSTACLES[i];
      var ox = nx - o.x, oz = nz - o.z, d = Math.sqrt(ox * ox + oz * oz);
      if (d < o.r && d > 0) { nx = o.x + ox / d * o.r; nz = o.z + oz / d * o.r; }
    }
    world.player.x = nx; world.player.z = nz; world.player.moving = (dx !== 0 || dz !== 0);
    if (dx !== 0 || dz !== 0) world.player.direction = { x: dx, z: dz };
    var lot = nearestLot(nx, nz);
    if (lot) markVisit(lot.id);
    return { ok: true, x: nx, z: nz, lot: lot ? lot.id : null };
  }
  function nearestLot(x, z) {
    var best = null, bd = 1e9;
    WORLD_LOTS.forEach(function (lot) {
      var d = Math.sqrt((lot.x - x) * (lot.x - x) + (lot.z - z) * (lot.z - z));
      if (d < bd) { bd = d; best = lot; }
    });
    return bd <= 4 ? best : null;
  }
  function pokeFigure(name) {
    if (name === 'player') {
      world.player.pokePulse = 1; world.player.pokeCount += 1;
      return { ok: true, name: 'player', pokeCount: world.player.pokeCount };
    }
    for (var i = 0; i < world.npcs.length; i++) {
      if (world.npcs[i].name === name) {
        world.npcs[i].pokePulse = 1; world.npcs[i].pokeCount += 1;
        var q = world.quests[1];
        if (q.met.indexOf(name) === -1) q.met.push(name);
        if (q.met.length >= 3) q.complete = true;
        return { ok: true, name: name, pokeCount: world.npcs[i].pokeCount };
      }
    }
    return { ok: false, reason: 'unknown-figure', name: name };
  }
  function doAction(action) {
    var n = world.needs;
    if (action === 'eat') { n.hunger = clamp(n.hunger + 25, 0, 100); n.energy = clamp(n.energy - 5, 0, 100); }
    else if (action === 'rest') { n.energy = clamp(n.energy + 30, 0, 100); n.fun = clamp(n.fun - 5, 0, 100); markVisit('cafe'); }
    else if (action === 'chat') { n.social = clamp(n.social + 20, 0, 100); }
    else if (action === 'play') { n.fun = clamp(n.fun + 25, 0, 100); n.energy = clamp(n.energy - 10, 0, 100); }
    else return { ok: false, reason: 'unknown-action', action: action };
    return { ok: true, action: action, needs: { energy: n.energy, hunger: n.hunger, fun: n.fun, social: n.social, comfort: n.comfort } };
  }
  function setPlayerCharacter(name) {
    if (typeof name !== 'string' || !name.trim()) return { ok: false, reason: 'invalid-character' };
    world.selectedCharacter = name.trim();
    world.player.name = world.selectedCharacter;
    return { ok: true, character: world.selectedCharacter, player: world.player.name };
  }
  function pickCharacter(name, fromCamera) {
    if (FAVORITES.indexOf(name) === -1) return { ok: false, reason: 'unknown-character', name: name };
    var from = fromCamera || world.camera;
    var npc = null;
    for (var i = 0; i < world.npcs.length; i++) if (world.npcs[i].name === name) npc = world.npcs[i];
    var lot = npc ? lotById(npc.lot) : WORLD_LOTS[0];
    var to = { x: lot.x + 2, y: 2, z: lot.z + 5, target: name };
    /* Focusing a resident must not silently replace the controlled player. */
    world.focusedCharacter = name;
    world.camera.flying = true; world.camera.flyProgress = 0;
    var plan = { ok: true, character: name, worldId: world.worldId, keepsWorld: true,
      keepsModel: true, blackScreen: false, reload: false,
      camera: { from: from, to: to, durationMs: SETTINGS.cameraBounce ? 900 : 0, easing: 'easeInOutCubic' } };
    world.flyPlan = plan; world.flyElapsedMs = 0;
    return plan;
  }
  function flyStep(plan, t) {
    var k = easeInOutCubic(clamp(t, 0, 1));
    var f = plan.camera.from, to = plan.camera.to;
    return { x: f.x + (to.x - f.x) * k, y: f.y + (to.y - f.y) * k, z: f.z + (to.z - f.z) * k,
      target: to.target, done: t >= 1 };
  }
  function goToLot(lotId) {
    var lot = lotById(lotId);
    var from = world.camera;
    var plan = { ok: true, lot: lot.id, worldId: world.worldId, keepsWorld: true, blackScreen: false, reload: false,
      camera: { from: from, to: { x: lot.x, y: 8, z: lot.z + 8, target: lot.id }, durationMs: 900, easing: 'easeInOutCubic' } };
    world.flyPlan = plan; world.flyElapsedMs = 0; world.camera.flying = true;
    markVisit(lot.id);
    return plan;
  }
  var CAMERA_MODES = {
    invisibleGod: { id: 'invisibleGod', label: 'Invisible God', isCharacter: false, visibleAvatar: false, freeCamera: true, description: 'You are invisible. Free god camera, move anywhere, zoom, direct characters. You are not a character and you are not seen.' },
    firstPerson: { id: 'firstPerson', label: 'First Person', isCharacter: true, visibleAvatar: false, freeCamera: false, description: 'You are in the world as the player, seeing through the player eyes at 1.6m height.' },
    lifeSim: { id: 'lifeSim', label: 'Tomodachi / Sims Life', isCharacter: false, visibleAvatar: false, freeCamera: true, description: 'Characters live their lives. You guide them through needs, schedules, relationships, houses, and town windows.' },
    vrFuture: { id: 'vrFuture', label: 'VR (future lane)', isCharacter: true, visibleAvatar: false, freeCamera: false, working: false, description: 'VR camera shape, future lane only. VR is NOT working on a phone here and is never faked.' }
  };
  function setCameraMode(modeId) {
    var mode = CAMERA_MODES[modeId];
    if (!mode) return { ok: false, reason: 'unknown-camera-mode', mode: modeId };
    if (modeId === 'vrFuture') {
      return { ok: false, reason: 'vr-not-working-yet', mode: modeId, working: false, currentMode: world.cameraMode };
    }
    world.cameraMode = modeId;
    world.camera.flying = false; world.flyPlan = null;
    return { ok: true, mode: mode, worldId: world.worldId };
  }
  function setRenderState(state, error) {
    world.renderState.state = state;
    world.renderState.error = error || null;
    if (state === 'ready') world.renderState.step = 3;
    return world.renderState;
  }
  /* Character card model state: default is NO model loaded, said
   * plainly in text. Nothing here invents a loaded model. The app
   * sets a name true only when a real GLB is loaded from device. */
  var modelLoaded = {};
  function setModelLoaded(name, loaded) { modelLoaded[name] = !!loaded; return modelLoaded[name]; }
  function modelState(name) { return modelLoaded[name] ? 'live-3d' : 'no-model-yet'; }

  /* Windows: 29 separate windows, each with an explicit live, preview or research status.
   * "kind" tells the window builder what real control to build:
   * a list, toggles, sliders, cards, a D-pad, or buttons that
   * actually change state. No window is allowed to be only a
   * "Wired to:" card any more. */
  var WINDOWS = [
    { id: 'boot', title: 'Boot', layer: 'Menu', icon: 'play', kind: 'buttons', pattern: 'Fortnite', measured: 'HUD scale 100%, top bar 56px, fade 300ms' },
    { id: 'main', title: 'Main Menu', layer: 'Menu', icon: 'home', kind: 'buttons', pattern: 'Fortnite', measured: 'Locker-style grid, 12px gap, 48px targets' },
    { id: 'character', title: 'Character Select', layer: 'GameMenu', icon: 'user', kind: 'character-cards', pattern: 'Fortnite', measured: 'Grid cards, 2 cols phone, 12px gap, live model behind panel' },
    { id: 'maker', title: 'Maker', layer: 'GameMenu', icon: 'settings', kind: 'maker-sliders', pattern: 'Sims 4', measured: 'Character-creator controls are live preview values; rig morph binding is not yet complete' },
    { id: 'studio', title: 'Pose & Photo Studio', layer: 'GameMenu', icon: 'photo', kind: 'list', pattern: 'Cyberpunk 2077', measured: 'Photo-mode pose cards, grid, 12px gap, 48px targets', items: ['Pose/photo workflow is a preview shell; no pose is applied to the rig yet', 'Stand / sit / lean / dance / lie pose taxonomy', 'Camera framing and screenshot capture still require runtime integration'] },
    { id: 'animation', title: 'Animation Library', layer: 'GameMenu', icon: 'play', kind: 'list', pattern: 'SkyUI', measured: 'Single large panel, icon column, sortable list, search, 15px body', items: ['CMU BVH locomotion candidates — not yet retargeted into this PWA', 'Mixamo locomotion candidates — source/license review required', 'Western Heart clip index — 5,762 No Mercy + 170 WMXIX entries; not playback-verified', 'TRIPPEDD retargeter is a separate tool; target-rig validation still required'] },
    { id: 'poses', title: 'Pose Library', layer: 'GameMenu', icon: 'grid', kind: 'list', pattern: 'SkyUI', measured: 'Single large panel, icon column, 12px gap', items: ['Stand / sit / lean / dance / lie are pose categories only', 'No pose is marked playable until the rig actually changes and frame QC passes'] },
    { id: 'wardrobe', title: 'Wardrobe', layer: 'GameMenu', icon: 'user', kind: 'list', pattern: 'SkyUI', measured: 'Single panel, icon column, extra columns (weight/value), search', items: ['No saved outfits yet', 'Tekken 7 reference: 16 equipment slots (IDs 1–15 and 17)', 'Western Heart parts registry: 1,148 entries; PWA equip/preview/save binding is not complete'] },
    { id: 'emotes', title: 'Emotes (research)', layer: 'GameMenu', icon: 'heart', kind: 'list', pattern: 'GTA 5', measured: 'Emote playback is not connected to the rig', items: ['Emote library is a reference list; no rig animation is triggered yet', 'Wave', 'Smile', 'Blink', 'Poke'] },
    { id: 'collection', title: 'Collection', layer: 'GameMenu', icon: 'grid', kind: 'list', pattern: 'BG3', measured: 'Camp wardrobe: named saved sets, grid, 12px gap', items: ['Roster index: Adri', 'Roster index: Kiriko', 'Roster index: Qhala (served preview; final phone GLB stays local)', 'Roster index: Daldri', 'Roster index: Jessy 2.0 (device-only)'] },
    { id: 'saves', title: 'Saves', layer: 'Menu', icon: 'save', kind: 'list', pattern: 'Skyrim', measured: 'Favorites-style fast list, single panel, 15px body', items: ['Save/load persistence is not connected yet', 'No sample save is presented as a real saved game'] },
    { id: 'settings', title: 'Settings', layer: 'Menu', icon: 'settings', kind: 'toggles', pattern: 'Fortnite', measured: 'HUD Layout Tool: toggles per element, 48px rows, 8px gaps' },
    { id: 'pause', title: 'Pause', layer: 'Modal', icon: 'pause', kind: 'buttons', pattern: 'GTA 5', measured: 'Pause = Esc, menu over live world, world keeps running behind glass' },
    { id: 'hud', title: 'HUD', layer: 'Game', icon: 'eye', kind: 'toggles', pattern: 'Cyberpunk 2077', measured: 'Health bar + stamina directly under, minimap bottom-left, weapon top-right, toggles per element' },
    { id: 'fight', title: 'Fight & Moves', layer: 'GameMenu', icon: 'move', kind: 'list', pattern: 'SF6', measured: 'Move list grid, 12px gap, 48px rows', items: ['Research only — no move is playable from this panel yet', 'Tekken 3: 20 motion banks, 3,247 indexed rows and branch graphs', 'WWF No Mercy: 176 positional slots (front/back, weak/strong, ground, turnbuckle, ringside, tag)', 'Move-to-clip matching requires hip height, limb trajectory and root-motion review', 'No Mercy clip count discrepancy: 5,762 in Western Heart index vs 5,787 in GRE status'] },
    { id: 'story', title: 'Story & Daily Life', layer: 'GameMenu', icon: 'clock', kind: 'needs', pattern: 'Sims 4', measured: 'Bottom clock centre, needs bars 0..100, bottom-right panel' },
    { id: 'town', title: 'Town & Quests', layer: 'GameMenu', icon: 'map', kind: 'town', pattern: 'GTA 5', measured: 'Live map inside menu, zoom/pan, icons for shops/jobs, world keeps playing' },
    { id: 'relationships', title: 'Relationships & Scenes', layer: 'GameMenu', icon: 'users', kind: 'relationships', pattern: 'Mass Effect', measured: 'Loyalty/affection scores 0..100, dialogue options as list, consent bar on top' },
    { id: 'facevoice', title: 'Face & Voice', layer: 'GameMenu', icon: 'user', kind: 'maker-sliders', pattern: 'Koikatsu', measured: 'Face/voice values are preview state only; no face morph or voice playback binding yet' },
    { id: 'physics', title: 'Soft Body & Motion', layer: 'GameMenu', icon: 'move', kind: 'physics-sliders', pattern: 'Jolt/Godot', measured: 'Profile sliders are editable preview state; not yet connected to the v6 navigation controller' },
    { id: 'addons', title: 'Add-ons & Worlds', layer: 'Menu', icon: 'grid', kind: 'list', pattern: 'Lyra', measured: 'Common UI stack: one active widget, layers Game/GameMenu/Menu/Modal', items: ['Live World v6', 'Live World Glass (v5)', 'Live World Windows (v4)'] },
    { id: 'videosaver', title: 'Video Capture (not wired)', layer: 'Menu', icon: 'play', kind: 'list', pattern: 'Sims 4', measured: 'Capture/export controls are not connected', items: ['Video recording and export are not implemented in this PWA yet'] },
    { id: 'topfive', title: 'Top Five Systems (reference)', layer: 'Menu', icon: 'grid', kind: 'list', pattern: 'Tekken 8', measured: 'Preset slots are not connected to saved gameplay states', items: ['Preset slots are a design reference; no preset is saved or applied yet'] },
    { id: 'demos', title: 'Demos & Drills (catalog)', layer: 'Menu', icon: 'play', kind: 'list', pattern: 'Lyra', measured: 'Reference catalog only; no demo runner is connected', items: ['Demo runner is not connected yet', 'Existing physics demos remain available from the legacy Lab modules'] },
    { id: 'library', title: 'Library', layer: 'Menu', icon: 'grid', kind: 'list', pattern: 'Lyra', measured: 'Searchable resource index, one active menu window', items: [
      'Moveset research — Tekken 3: 20 decoded motion banks, 3,247 rows and branch graphs; clip-to-move verification is still required',
      'Wrestling research — WWF No Mercy: 176 positional move slots; Western Heart index has 5,762 clips while GRE status says 5,787 (reconcile before playback)',
      'Customization research — Tekken 7: 16 equipment slots (IDs 1–15 and 17); Western Heart parts registry has 1,148 entries',
      'Animation sources — CMU mocap, Mixamo and Quaternius; source, license and retarget confidence must travel with every clip',
      'World and arena research — Eastern Mind 5 lands, No Mercy 17 arenas, Virtua Fighter 5 38 stages; not yet imported into this PWA',
      'Physics stack — Rapier is available to Lab modules; the Live World v6 town controller still uses bounded navigation, not rigid-body character physics',
      'Character generation — MB-Lab, rig tools and the local-only GLB import path'
    ] },
    { id: 'archive', title: 'Archive', layer: 'Menu', icon: 'search', kind: 'list', pattern: 'Skyrim', measured: 'Scrollable legacy index, preserved without becoming the startup shell', items: ['2D physics demos', 'Practice drills', 'Earlier menu prototypes v3–v5', 'Legacy examples and experiments'] },
    { id: 'about', title: 'About', layer: 'Menu', icon: 'eye', kind: 'about', pattern: 'Lyra', measured: 'Readable project, provenance and licensing notes' },
    { id: 'camera', title: 'Camera Modes', layer: 'Menu', icon: 'camera', kind: 'camera', pattern: 'GTA 5', measured: 'V key camera switch rebuilt as mode buttons, 48px targets, live world behind' },
    { id: 'worldpreview', title: 'Live World Preview', layer: 'Game', icon: 'map', kind: 'dpad', pattern: 'GTA 5', measured: 'World preview before pick, camera bounce 900ms easeInOutCubic, same world' }
  ];
  function getWindow(id) {
    for (var i = 0; i < WINDOWS.length; i++) if (WINDOWS[i].id === id) return WINDOWS[i];
    return null;
  }
  var GLASS = {
    panelBg: 'rgba(10,16,28,0.55)', panelBgFallback: 'rgba(10,16,28,0.88)',
    textBoxBg: 'rgba(255,255,255,0.10)', border: '1px solid rgba(255,255,255,0.28)',
    radiusPx: 20, blurPx: 16, saturatePct: 160,
    shadow: '0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.25)',
    hudHeightPx: 56, dockHeightPx: 64, paddingPx: 16, gapPx: 12,
    minTouchPx: 48, minGapPx: 8, titlePx: 20, bodyPx: 15, lineHeight: 1.5,
    windowTransitionMs: 300, cameraFlyMs: 900, maxWidthPct: 86, maxHeightPct: 78
  };
  var WINDOW_RULE = {
    neverFullscreen: true, singleActiveWindow: true,
    maxWidthPct: GLASS.maxWidthPct, maxHeightPct: GLASS.maxHeightPct,
    minTouchPx: GLASS.minTouchPx, minGapPx: GLASS.minGapPx,
    paddingPx: GLASS.paddingPx, gapPx: GLASS.gapPx,
    titlePx: GLASS.titlePx, bodyPx: GLASS.bodyPx,
    hudTotalPxPortrait: GLASS.hudHeightPx + GLASS.dockHeightPx,
    windowTransitionMs: GLASS.windowTransitionMs, cameraFlyMs: GLASS.cameraFlyMs,
    cameraFlyEasing: 'easeInOutCubic', iconsRequired: true, emojiAllowed: false
  };
  function windowMaxPx(viewW, viewH) {
    return { width: Math.floor(viewW * WINDOW_RULE.maxWidthPct / 100), height: Math.floor(viewH * WINDOW_RULE.maxHeightPct / 100) };
  }
  var GLASS_CSS = [
    '.v6-root{position:relative;width:100%;box-sizing:border-box}',
    '.v6-hud{display:flex;flex-wrap:wrap;gap:8px;align-items:center;min-height:56px;padding:8px 12px;box-sizing:border-box}',
    '.v6-dock{display:flex;gap:8px;overflow-x:auto;padding:8px 12px;min-height:64px;box-sizing:border-box}',
    '.v6-glass{background:rgba(10,16,28,0.55);backdrop-filter:blur(16px) saturate(160%);-webkit-backdrop-filter:blur(16px) saturate(160%);border:1px solid rgba(255,255,255,0.28);border-radius:20px;box-shadow:0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.25);color:#ffffff}',
    '@supports not (backdrop-filter:blur(1px)){.v6-glass{background:rgba(10,16,28,0.88)}}',
    '@media (prefers-reduced-transparency:reduce){.v6-glass{background:#141a26;backdrop-filter:none;-webkit-backdrop-filter:none}}',
    '.v6-window{width:86%;max-width:86%;max-height:78%;margin:12px auto;overflow-y:auto;overflow-x:hidden;padding:16px;box-sizing:border-box}',
    '.v6-window-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px}',
    '.v6-window-title{font-size:20px;font-weight:700;line-height:1.3;overflow-wrap:break-word}',
    '.v6-window-body{display:grid;grid-template-columns:1fr;gap:12px}',
    '@media (min-width:520px){.v6-window-body{grid-template-columns:1fr 1fr}}',
    '.v6-card{background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.22);border-radius:12px;padding:12px;overflow-wrap:break-word;font-size:15px;line-height:1.5}',
    '.v6-btn{min-width:48px;min-height:48px;padding:10px 14px;border-radius:12px;font-size:15px;line-height:1.3;display:inline-flex;align-items:center;gap:8px}',
    '.v6-icon{width:24px;height:24px;flex:none}',
    '.v6-textbox{background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.22);border-radius:8px;padding:10px 12px;color:#ffffff;font-size:15px;line-height:1.5;overflow-wrap:break-word;white-space:normal}',
    '.v6-debug{margin-top:12px}.v6-debug summary{min-height:48px;display:flex;align-items:center}',
    '.v6-minimap{display:flex;flex-wrap:wrap;gap:8px;padding:8px 12px;box-sizing:border-box}',
    '.v6-bar{height:12px;background:rgba(255,255,255,0.18);border-radius:6px;overflow:hidden}.v6-bar-fill{height:100%;background:#58d68d}',
    '.v6-loading{background:#eef3f8;color:#101828;border-radius:12px;padding:16px;font-size:15px;line-height:1.5}',
    '.v6-consent{background:rgba(255,220,120,0.18);border:1px solid rgba(255,220,120,0.5);border-radius:12px;padding:12px;font-size:15px}',
    '.v6-dpad{display:grid;grid-template-columns:48px 48px 48px;gap:8px;justify-content:center}.v6-dpad .v6-btn{touch-action:none;user-select:none;-webkit-user-select:none}',
    '.v6-slider{display:block;width:100%;min-height:44px;accent-color:#9fd3ff;touch-action:pan-y}',
    '.v6-slider-label{display:flex;justify-content:space-between;align-items:center;gap:8px;font-weight:600}'
  ].join('\n');

  /* Window content, as plain data the DOM builder and the tests
   * both read. Every window returns at least one real control:
   * buttons, toggles, sliders, cards, or a D-pad — never only a
   * "Wired to:" card. */
  function windowContent(id) {
    var w = getWindow(id);
    if (!w) return { ok: false, reason: 'unknown-window', id: id, controls: [] };
    var controls = [];
    if (w.kind === 'character-cards') {
      controls = FAVORITES.map(function (name) {
        return { type: 'character-card', name: name, icon: 'user',
          modelState: modelState(name),
          statusText: modelState(name) === 'live-3d' ? 'Live 3D ready' : 'No model yet',
          actions: ['Pick'] };
      });
    } else if (w.kind === 'toggles') {
      var keys = (id === 'hud') ? ['hudClock', 'hudMinimap', 'hudHealth'] : ['hudClock', 'hudMinimap', 'hudHealth', 'brightLighting', 'reducedTransparency', 'cameraBounce', 'showPlayer'];
      controls = keys.map(function (k) { return { type: 'toggle', key: k, value: SETTINGS[k], label: k }; });
    } else if (w.kind === 'needs') {
      controls = [
        { type: 'needs-bar', key: 'energy', value: world.needs.energy },
        { type: 'needs-bar', key: 'hunger', value: world.needs.hunger },
        { type: 'needs-bar', key: 'fun', value: world.needs.fun },
        { type: 'needs-bar', key: 'social', value: world.needs.social },
        { type: 'needs-bar', key: 'comfort', value: world.needs.comfort },
        { type: 'button', action: 'eat', label: 'Eat' },
        { type: 'button', action: 'rest', label: 'Rest' },
        { type: 'button', action: 'chat', label: 'Chat' },
        { type: 'button', action: 'play', label: 'Play' }
      ];
    } else if (w.kind === 'town') {
      controls = WORLD_LOTS.map(function (lot) {
        return { type: 'lot-card', id: lot.id, name: lot.name, kind: lot.kind, interior: lot.interior || '', actions: ['Go'] };
      }).concat(world.quests.map(function (q) {
        return { type: 'quest-card', id: q.id, name: q.name, detail: q.detail, complete: q.complete };
      }));
    } else if (w.kind === 'camera') {
      controls = Object.keys(CAMERA_MODES).map(function (m) {
        return { type: 'camera-card', id: m, label: CAMERA_MODES[m].label, description: CAMERA_MODES[m].description,
          working: CAMERA_MODES[m].working !== false, current: world.cameraMode === m };
      });
    } else if (w.kind === 'dpad') {
      controls = [
        { type: 'dpad', actions: ['up', 'down', 'left', 'right'] },
        { type: 'button', action: 'poke-player', label: 'Poke player' },
        { type: 'button', action: 'frame-player', label: 'Frame player' },
        { type: 'readout', text: 'Player at ' + world.player.x.toFixed(1) + ', ' + world.player.z.toFixed(1) }
      ];
    } else if (w.kind === 'maker-sliders' || w.kind === 'physics-sliders') {
      var group = (w.kind === 'physics-sliders') ? 'physics' : 'maker';
      var src = (group === 'physics') ? PHYSICS : MAKER;
      var note = group === 'physics'
        ? 'Preview profile only. These values are not yet connected to the Live World v6 movement or a rigid-body solver.'
        : (id === 'facevoice'
          ? 'Preview values only. Face morphs and voice playback are not yet bound to the selected character rig.'
          : 'Preview values only. The selected rig is not yet being changed by these creator sliders.');
      controls = [{ type: 'about', text: note }].concat(Object.keys(src).map(function (k) {
        return { type: 'slider', group: group, key: k, value: src[k],
          min: (k === 'gravity' ? -20 : 0), max: (k === 'gravity' ? 0 : 100) };
      }));
    } else if (w.kind === 'relationships') {
      controls = world.npcs.slice(0, 5).map(function (npc) {
        return { type: 'relationship-card', name: npc.name, affection: 50, trust: 50, actions: ['Talk', 'Poke'] };
      });
      controls.unshift({ type: 'consent-bar', text: 'Consent on. Stop ends the scene at once.', actions: ['Stop'] });
    } else if (w.kind === 'about') {
      controls = [{ type: 'about', text: 'Physique Lab is a Three.js browser PWA, not an Unreal Lyra build. Its bright menu and state-gated experience handoff use Lyra-like modular feature patterns; the world and UI are our own implementation. Research inputs include the game-reverse-engineering repository and Western Heart teardown, moveset and creation-suite audits. Proprietary game code and extracted game assets are not copied into the public runtime. The served Qhala GLB is a preview; the final phone GLB remains device-only. Live World v6 currently provides town navigation and D-pad movement; Rapier rigid-body character physics, full moveset playback and the complete creation suite remain separate integration work.' }];
    } else if (w.kind === 'buttons') {
      var btns = (id === 'pause') ? ['Resume', 'Settings', 'Main Menu']
        : (id === 'main') ? ['Play', 'Character Select', 'Town', 'Library', 'Archive', 'About', 'Settings']
        : (id === 'boot') ? ['Play', 'Continue', 'Settings']
        : (id === 'emotes') ? ['Wave', 'Smile', 'Blink', 'Poke']
        : (id === 'videosaver') ? ['Save video', 'Open folder']
        : (id === 'demos') ? ['Run demo', 'Stop demo'] : ['Open'];
      controls = btns.map(function (b) { return { type: 'button', label: b }; });
    } else {
      var items = w.items || [];
      controls = [{ type: 'search', placeholder: 'Search this list' }].concat(items.map(function (it) {
        return { type: 'list-row', name: it, icon: w.icon };
      }));
      if (!items.length) controls.push({ type: 'button', label: 'Open' });
    }
    return { ok: true, id: id, title: w.title, icon: w.icon, kind: w.kind, pattern: w.pattern, measured: w.measured, controls: controls };
  }
  function toggleSetting(key) {
    if (!(key in SETTINGS)) return { ok: false, reason: 'unknown-setting', key: key };
    SETTINGS[key] = !SETTINGS[key]; saveSettings();
    return { ok: true, key: key, value: SETTINGS[key] };
  }
  function setSlider(group, key, value) {
    var src = (group === 'physics') ? PHYSICS : MAKER;
    if (!(key in src)) return { ok: false, reason: 'unknown-slider', key: key };
    src[key] = clamp(Number(value), (key === 'gravity' ? -20 : 0), (key === 'gravity' ? 0 : 100));
    return { ok: true, key: key, value: src[key] };
  }

  var api = {
    FAVORITES: FAVORITES, WORLD_LOTS: WORLD_LOTS, lotById: lotById,
    WINDOWS: WINDOWS, CAMERA_MODES: CAMERA_MODES, GLASS: GLASS,
    WINDOW_RULE: WINDOW_RULE, GLASS_CSS: GLASS_CSS, world: world,
    SETTINGS: SETTINGS, PHYSICS: PHYSICS, MAKER: MAKER,
    ICONS: ICON_PATHS, icon: icon, OBSTACLES: OBSTACLES,
    windowMaxPx: windowMaxPx, pickCharacter: pickCharacter, flyStep: flyStep,
    setCameraMode: setCameraMode, getWindow: getWindow, goToLot: goToLot,
    movePlayer: movePlayer, setPlayerCharacter: setPlayerCharacter, pokeFigure: pokeFigure, doAction: doAction,
    windowContent: windowContent, toggleSetting: toggleSetting, setSlider: setSlider,
    setModelLoaded: setModelLoaded, modelState: modelState, setRenderState: setRenderState,
    easeInOutCubic: easeInOutCubic,
    consent: { barAlwaysOnTop: true, stopEndsSceneAtOnce: true, adultScreensGated: true }
  };

  function el(tag, cls, html) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }
  function btn(label, iconName, onClick) {
    var b = el('button', 'v6-btn');
    b.type = 'button';
    b.innerHTML = icon(iconName) + '<span>' + label + '</span>';
    if (onClick) b.addEventListener('click', onClick);
    return b;
  }
  api.mount = function (hostEl) {
    if (!doc || !hostEl) return { ok: false, reason: 'no-dom' };
    var rootEl = el('div', 'v6-root'); rootEl.id = 'menusV6Root';
    var style = doc.createElement('style'); style.textContent = GLASS_CSS;
    rootEl.appendChild(style);
    /* Loading / error state first: bright card, never black blank. */
    var loading = el('div', 'v6-loading'); loading.id = 'v6Loading';
    loading.textContent = 'Loading world... step ' + world.renderState.step + ' of ' + world.renderState.steps + '. Town, roads, lots and neighbours are being built.';
    rootEl.appendChild(loading);
    var hud = el('div', 'v6-hud v6-glass');
    hud.innerHTML = '<span class="v6-textbox" id="v6HudClock"></span>' +
      '<span class="v6-textbox" id="v6HudMoney"></span>' +
      '<span class="v6-textbox" id="v6HudCamera"></span>' +
      '<span class="v6-textbox" id="v6HudPicked"></span>';
    hud.appendChild(btn('Stop', 'stop', function () { world.stopped = true; renderHud(); }));
    rootEl.appendChild(hud);
    /* Minimap, Cyberpunk pattern rebuilt as DOM: bottom-left lot
     * buttons + NPC names, not copied art. */
    var minimap = el('div', 'v6-minimap v6-glass'); minimap.id = 'v6Minimap';
    WORLD_LOTS.forEach(function (lot) {
      minimap.appendChild(btn(lot.name, 'map', function () { goToLot(lot.id); renderHud(); }));
    });
    rootEl.appendChild(minimap);
    var win = el('section', 'v6-window v6-glass'); win.id = 'menusV6Window';
    win.innerHTML = '<div class="v6-window-head"><span class="v6-window-title" id="v6WindowTitle">Live World</span></div>' +
      '<div class="v6-window-body" id="v6WindowBody"></div>' +
      '<details class="v6-debug"><summary>Debug (collapsed)</summary><div class="v6-card" id="v6DebugBody">Debug detail lives here, closed by default, never as the main view.</div></details>';
    var closeBtn = btn('Close', 'close', function () { api.closeWindow(); });
    win.appendChild(closeBtn);
    rootEl.appendChild(win);
    var dock = el('div', 'v6-dock v6-glass');
    WINDOWS.forEach(function (w) {
      dock.appendChild(btn(w.title, w.icon, function () { api.openWindow(w.id); }));
    });
    rootEl.appendChild(dock);
    hostEl.appendChild(rootEl);
    function renderHud() {
      var hh = Math.floor(world.clockMinutes / 60), mm = Math.floor(world.clockMinutes % 60);
      var c = doc.getElementById('v6HudClock'); if (c) c.textContent = 'World time ' + hh + ':' + (mm < 10 ? '0' + mm : mm);
      var m = doc.getElementById('v6HudMoney'); if (m) m.textContent = 'Money ' + world.money;
      var cam = doc.getElementById('v6HudCamera'); if (cam) cam.textContent = 'Camera: ' + CAMERA_MODES[world.cameraMode].label;
      var pk = doc.getElementById('v6HudPicked'); if (pk) pk.textContent = 'Picked: ' + (world.selectedCharacter || 'none yet — world still playing');
      var dbg = doc.getElementById('v6DebugBody'); if (dbg) dbg.textContent = 'Frames: ' + world.frameCount + ' · world: ' + world.worldId + ' · camera: ' + world.cameraMode + ' · render: ' + world.renderState.state;
      var ld = doc.getElementById('v6Loading');
      if (ld) {
        if (world.renderState.state === 'ready') ld.textContent = 'World ready. Town, roads, lots and neighbours are playing.';
        else if (world.renderState.state === 'webgl-unavailable') ld.textContent = '3D could not start on this device: ' + (world.renderState.error || 'unknown renderer error') + '. The flat town map below still works — pick a lot to open it.';
        else ld.textContent = 'Loading world... step ' + world.renderState.step + ' of ' + world.renderState.steps + '. Town, roads, lots and neighbours are being built.';
      }
    }
    function renderBody(content) {
      var body = doc.getElementById('v6WindowBody');
      if (!body) return;
      body.innerHTML = '';
      content.controls.forEach(function (ctl) {
        var card = el('div', 'v6-card');
        if (ctl.type === 'character-card') {
          card.innerHTML = icon('user') + '<b>' + ctl.name + '</b><br>' + ctl.statusText;
          card.appendChild(btn('Pick', 'play', function () { pickCharacter(ctl.name); renderHud(); }));
        } else if (ctl.type === 'toggle') {
          card.innerHTML = '<b>' + ctl.label + '</b>: ' + (ctl.value ? 'On' : 'Off');
          card.appendChild(btn(ctl.value ? 'Turn off' : 'Turn on', 'settings', function () { toggleSetting(ctl.key); api.openWindow(world.activeWindow || 'settings'); }));
        } else if (ctl.type === 'needs-bar') {
          card.innerHTML = '<b>' + ctl.key + '</b> ' + ctl.value + '<div class="v6-bar"><div class="v6-bar-fill" style="width:' + ctl.value + '%"></div></div>';
        } else if (ctl.type === 'lot-card') {
          card.innerHTML = icon('map') + '<b>' + ctl.name + '</b>' + (ctl.interior ? '<br>Inside: ' + ctl.interior : '');
          card.appendChild(btn('Go', 'arrow', function () { goToLot(ctl.id); renderHud(); }));
        } else if (ctl.type === 'quest-card') {
          card.innerHTML = '<b>' + ctl.name + '</b><br>' + ctl.detail + '<br>' + (ctl.complete ? 'Done' : 'In progress');
        } else if (ctl.type === 'camera-card') {
          card.innerHTML = '<b>' + ctl.label + '</b><br>' + ctl.description + (ctl.working ? '' : '<br>Not working yet');
          card.appendChild(btn(ctl.current ? 'Current' : 'Use this camera', 'camera', function () { setCameraMode(ctl.id); renderHud(); }));
        } else if (ctl.type === 'slider') {
          var label = doc.createElement('label'); label.className = 'v6-slider-label';
          var keyText = doc.createElement('span'); keyText.textContent = ctl.key;
          var valueText = doc.createElement('output'); valueText.textContent = String(ctl.value);
          label.appendChild(keyText); label.appendChild(valueText);
          var range = doc.createElement('input'); range.type = 'range';
          range.min = String(ctl.min); range.max = String(ctl.max);
          range.step = ctl.key === 'gravity' ? '0.1' : '1'; range.value = String(ctl.value);
          range.className = 'v6-slider'; range.setAttribute('aria-label', ctl.key + ' preview value');
          range.addEventListener('input', function () {
            var result = setSlider(ctl.group, ctl.key, range.value);
            if (result.ok) valueText.textContent = String(result.value);
          });
          card.appendChild(label); card.appendChild(range);
        } else if (ctl.type === 'list-row') {
          card.innerHTML = icon(ctl.icon) + ctl.name;
        } else if (ctl.type === 'search') {
          var inp = doc.createElement('input'); inp.type = 'search'; inp.placeholder = ctl.placeholder; inp.className = 'v6-textbox';
          inp.setAttribute('aria-label', ctl.placeholder || 'Search this list');
          inp.addEventListener('input', function () {
            var q = inp.value.trim().toLowerCase();
            Array.prototype.forEach.call(body.children, function (row) {
              if (row === card) return;
              row.style.display = !q || row.textContent.toLowerCase().indexOf(q) >= 0 ? '' : 'none';
            });
          });
          card.appendChild(inp);
        } else if (ctl.type === 'dpad') {
          card.innerHTML = '<b>Move the player</b>';
          var pad = el('div', 'v6-dpad');
          function bindMove(button, dx, dz) {
            var pointerId = null, frame = 0, last = 0;
            function stop(e) {
              if (pointerId === null || (e && e.pointerId !== undefined && e.pointerId !== pointerId)) return;
              pointerId = null;
              if (frame && root.cancelAnimationFrame) root.cancelAnimationFrame(frame);
              frame = 0; last = 0; world.player.moving = false; renderHud();
            }
            function step(now) {
              if (pointerId === null) return;
              if (!last) last = now;
              var dt = Math.min((now - last) / 1000, 0.05); last = now;
              if (dt > 0) movePlayer(dx * 3.5 * dt, dz * 3.5 * dt);
              renderHud();
              frame = root.requestAnimationFrame(step);
            }
            button.addEventListener('pointerdown', function (e) {
              if (e.button !== undefined && e.button !== 0) return;
              e.preventDefault();
              pointerId = e.pointerId;
              if (button.setPointerCapture) { try { button.setPointerCapture(pointerId); } catch (err) {} }
              movePlayer(dx * 0.15, dz * 0.15); renderHud();
              last = 0; frame = root.requestAnimationFrame(step);
            });
            button.addEventListener('pointerup', stop);
            button.addEventListener('pointercancel', stop);
            button.addEventListener('lostpointercapture', stop);
            button.addEventListener('click', function (e) {
              if (e.detail === 0) { movePlayer(dx * 0.75, dz * 0.75); renderHud(); }
            });
          }
          var up = btn('Up', 'arrow'), left = btn('Left', 'arrow');
          var right = btn('Right', 'arrow'), down = btn('Down', 'arrow');
          bindMove(up, 0, -1); bindMove(left, -1, 0);
          bindMove(right, 1, 0); bindMove(down, 0, 1);
          pad.appendChild(up); pad.appendChild(left); pad.appendChild(right); pad.appendChild(down);
          card.appendChild(pad);
        } else if (ctl.type === 'consent-bar') {
          card.className = 'v6-consent'; card.innerHTML = '<b>' + ctl.text + '</b>';
          card.appendChild(btn('Stop', 'stop', function () { world.stopped = true; renderHud(); }));
        } else if (ctl.type === 'relationship-card') {
          card.innerHTML = '<b>' + ctl.name + '</b><br>Affection ' + ctl.affection + ' · Trust ' + ctl.trust;
          card.appendChild(btn('Talk', 'chat', function () { doAction('chat'); renderHud(); }));
          card.appendChild(btn('Poke', 'hand', function () { pokeFigure(ctl.name); renderHud(); }));
        } else if (ctl.type === 'button') {
          if (ctl.action === 'eat' || ctl.action === 'rest' || ctl.action === 'chat' || ctl.action === 'play') {
            card.appendChild(btn(ctl.label, 'heart', function () { doAction(ctl.action); api.openWindow('story'); }));
          } else if (ctl.action === 'poke-player') {
            card.appendChild(btn(ctl.label, 'hand', function () { pokeFigure('player'); renderHud(); }));
          } else if (ctl.action === 'frame-player') {
            card.appendChild(btn(ctl.label, 'camera', function () { goToLot('town-square'); renderHud(); }));
          } else if (ctl.label === 'Resume') {
            card.appendChild(btn(ctl.label, 'play', function () { api.closeWindow(); }));
          } else if (ctl.label === 'Settings') {
            card.appendChild(btn(ctl.label, 'settings', function () { api.openWindow('settings'); }));
          } else if (ctl.label === 'Main Menu' || ctl.label === 'Character Select' || ctl.label === 'Town' ||
                     ctl.label === 'Library' || ctl.label === 'Archive' || ctl.label === 'About') {
            card.appendChild(btn(ctl.label, 'home', function () {
              var target = ctl.label === 'Main Menu' ? 'main' : ctl.label === 'Town' ? 'town' :
                ctl.label === 'Character Select' ? 'character' : ctl.label.toLowerCase();
              api.openWindow(target);
            }));
          } else if (ctl.label === 'Play' || ctl.label === 'Continue') {
            card.appendChild(btn(ctl.label, 'play', function () { api.openWindow('worldpreview'); }));
          } else {
            card.appendChild(btn(ctl.label, 'play', function () {}));
          }
        } else if (ctl.type === 'readout' || ctl.type === 'about') {
          card.textContent = ctl.text;
        }
        body.appendChild(card);
      });
    }
    api.openWindow = function (id) {
      var content = windowContent(id);
      if (!content.ok) return content;
      var title = doc.getElementById('v6WindowTitle'); if (title) title.textContent = content.title;
      renderBody(content);
      world.activeWindow = id; renderHud();
      return { ok: true, id: id, singleActiveWindow: true, openWindowCount: 1, controlCount: content.controls.length };
    };
    api.closeWindow = function () {
      world.activeWindow = null; renderHud();
      return { ok: true, worldStillPlaying: world.running, openWindowCount: 0 };
    };
    renderHud();
    api.openWindow('worldpreview');
    return { ok: true, mounted: true, singleActiveWindow: true };
  };

  /* Real-time 3D world. Bright sky (not black), bright lights,
   * real lot geometry, interiors, lamp posts, walking figures
   * with legs and arms, a movable player figure, NPC schedules
   * (walk, then dwell at a lot, then walk on). */
  var labCtx = null, worldGroup = null, npcFigures = [], playerFigure = null, playerModel = null, appliedMode = null;
  function mat(THREE, color) { return new THREE.MeshStandardMaterial({ color: color, roughness: 0.9, metalness: 0 }); }
  function box(THREE, w, h, d, color, x, y, z) {
    var m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(THREE, color));
    m.position.set(x, y, z); return m;
  }
  function figure(THREE, color, x, z) {
    var fig = new THREE.Group();
    var body = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.34, 1.0, 10), mat(THREE, color));
    body.position.y = 0.9; fig.add(body);
    var head = new THREE.Mesh(new THREE.SphereGeometry(0.26, 12, 10), mat(THREE, 0xe8c8a0));
    head.position.y = 1.65; fig.add(head);
    var armL = box(THREE, 0.14, 0.8, 0.14, 0x333333, -0.42, 1.0, 0);
    var armR = box(THREE, 0.14, 0.8, 0.14, 0x333333, 0.42, 1.0, 0);
    var legL = box(THREE, 0.16, 0.6, 0.16, 0x222244, -0.15, 0.3, 0);
    var legR = box(THREE, 0.16, 0.6, 0.16, 0x222244, 0.15, 0.3, 0);
    fig.add(armL); fig.add(armR); fig.add(legL); fig.add(legR);
    fig.position.set(x, 0, z);
    fig.userData = { armL: armL, armR: armR, legL: legL, legR: legR, body: body, head: head };
    return fig;
  }
  function buildTown(THREE, usePlayerModel) {
    var group = new THREE.Group();
    var ground = new THREE.Mesh(new THREE.PlaneGeometry(44, 44), mat(THREE, 0x7fb069));
    ground.rotation.x = -Math.PI / 2; group.add(ground);
    group.add(box(THREE, 2, 0.1, 30, 0x555555, 0, 0.05, 0));
    group.add(box(THREE, 30, 0.1, 2, 0x555555, 0, 0.05, 0));
    for (var li = 0; li < 6; li++) {
      var lx = (li % 2 === 0) ? -2 : 2, lz = -12 + li * 5;
      var pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.4, 6), mat(THREE, 0x333333));
      pole.position.set(lx, 1.2, lz); group.add(pole);
      var lamp = new THREE.Mesh(new THREE.SphereGeometry(0.22, 8, 6), mat(THREE, 0xffe9a0));
      lamp.position.set(lx, 2.5, lz); group.add(lamp);
    }
    WORLD_LOTS.forEach(function (lot) {
      var pad = box(THREE, 5, 0.2, 5, 0xd8cfa8, lot.x, 0.1, lot.z); group.add(pad);
      if (lot.id === 'town-square') {
        var fountain = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.4, 0.8, 16), mat(THREE, 0xb8c8d8));
        fountain.position.set(lot.x, 0.5, lot.z); group.add(fountain);
      } else if (lot.id === 'house-1') {
        group.add(box(THREE, 3, 2.4, 3, 0xe8e0d0, lot.x, 1.3, lot.z));
        var roof = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.4, 4), mat(THREE, 0x8a4a3a));
        roof.position.set(lot.x, 3.2, lot.z); roof.rotation.y = Math.PI / 4; group.add(roof);
        group.add(box(THREE, 1.6, 0.3, 0.9, 0x4a6a8a, lot.x - 0.6, 0.35, lot.z + 1.9));
        group.add(box(THREE, 0.9, 0.7, 0.9, 0x8a6a4a, lot.x + 0.8, 0.45, lot.z + 1.9));
        group.add(box(THREE, 0.4, 0.7, 0.4, 0x8a6a4a, lot.x - 0.2, 0.45, lot.z + 1.2));
        group.add(box(THREE, 0.4, 0.7, 0.4, 0x8a6a4a, lot.x + 1.4, 0.45, lot.z + 1.2));
      } else if (lot.id === 'cafe') {
        group.add(box(THREE, 3, 2.4, 3, 0xf2d8a0, lot.x, 1.3, lot.z));
        var roof2 = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.4, 4), mat(THREE, 0x8a4a3a));
        roof2.position.set(lot.x, 3.2, lot.z); roof2.rotation.y = Math.PI / 4; group.add(roof2);
        group.add(box(THREE, 3.4, 0.15, 1.2, 0xd84a4a, lot.x, 2.1, lot.z + 1.8));
        group.add(box(THREE, 2.2, 0.9, 0.6, 0x6a4a2a, lot.x, 0.55, lot.z + 1.9));
        group.add(box(THREE, 0.8, 0.7, 0.8, 0xd8d0c0, lot.x - 1.2, 0.45, lot.z + 1.2));
        group.add(box(THREE, 0.8, 0.7, 0.8, 0xd8d0c0, lot.x + 1.2, 0.45, lot.z + 1.2));
      } else if (lot.id === 'park') {
        for (var t = 0; t < 5; t++) {
          var tx = lot.x - 1.5 + (t % 3) * 1.5, tz = lot.z - 1 + Math.floor(t / 3) * 2;
          var trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.2, 1.2, 8), mat(THREE, 0x6a4a2a));
          trunk.position.set(tx, 0.7, tz); group.add(trunk);
          var leaves = new THREE.Mesh(new THREE.SphereGeometry(0.9, 10, 8), mat(THREE, 0x2e7d32));
          leaves.position.set(tx, 1.8, tz); group.add(leaves);
        }
      } else if (lot.id === 'beach') {
        group.add(box(THREE, 5, 0.15, 5, 0xe8d8a0, lot.x, 0.12, lot.z));
        var water = new THREE.Mesh(new THREE.PlaneGeometry(5, 2), mat(THREE, 0x4aa8d8));
        water.rotation.x = -Math.PI / 2; water.position.set(lot.x + 4, 0.2, lot.z); group.add(water);
      } else if (lot.id === 'ring') {
        group.add(box(THREE, 4, 0.3, 4, 0xc8c8c8, lot.x, 0.25, lot.z));
        [[-1.8, -1.8], [1.8, -1.8], [-1.8, 1.8], [1.8, 1.8]].forEach(function (p) {
          group.add(box(THREE, 0.15, 1.2, 0.15, 0x333333, lot.x + p[0], 0.8, lot.z + p[1]));
        });
        group.add(box(THREE, 3.8, 0.08, 0.08, 0xd84a4a, lot.x, 1.1, lot.z - 1.8));
        group.add(box(THREE, 3.8, 0.08, 0.08, 0xd84a4a, lot.x, 1.1, lot.z + 1.8));
      } else if (lot.id === 'stage') {
        group.add(box(THREE, 5, 0.6, 3, 0x3a3a4a, lot.x, 0.4, lot.z));
        group.add(box(THREE, 1, 1.5, 1, 0x222233, lot.x - 2, 1.2, lot.z));
        group.add(box(THREE, 1, 1.5, 1, 0x222233, lot.x + 2, 1.2, lot.z));
      }
    });
    npcFigures = world.npcs.filter(function (npc) {
      return !world.selectedCharacter || npc.name !== world.selectedCharacter;
    }).map(function (npc, i) {
      var fig = figure(THREE, [0xc0392b, 0x2980b9, 0x8e44ad, 0xd35400, 0x16a085][i % 5], npc.x, npc.z);
      group.add(fig); return { npc: npc, figure: fig };
    });
    playerFigure = null;
    if (!usePlayerModel) {
      playerFigure = figure(THREE, 0xf2c14e, world.player.x, world.player.z);
      group.add(playerFigure);
    }
    return group;
  }
  function applyCameraMode(ctx) {
    if (!ctx || !ctx.camera) return;
    var mode = world.cameraMode;
    if (mode === appliedMode) return;
    appliedMode = mode;
    if (mode === 'invisibleGod' || mode === 'lifeSim') {
      if (ctx.controls) ctx.controls.enabled = true;
      ctx.camera.position.set(0, mode === 'lifeSim' ? 30 : 18, mode === 'lifeSim' ? 2 : 28);
      if (ctx.controls && ctx.controls.target) ctx.controls.target.set(0, 0, 0);
    } else if (mode === 'firstPerson') {
      if (ctx.controls) ctx.controls.enabled = false;
      ctx.camera.position.set(world.player.x, 1.6, world.player.z);
    }
  }
  (function register() {
    var PL = root.PhysicsLab;
    if (!PL) { PL = { labs: {}, titles: {}, order: [] }; root.PhysicsLab = PL; }
    if (!PL.labs) PL.labs = {};
    PL.labs.menusv6 = {
      title: 'Live World v6',
      hint: 'Live world that plays: walkable town, NPC schedules, movable player, icon menus with real controls. One window at a time, no black blank screen.',
      enter: function (ctx) {
        labCtx = ctx;
        try {
          if (ctx && ctx.scene) {
            var hemi = new ctx.THREE.HemisphereLight(0xbfd4ff, 0x8a9a6a, 1.0);
            ctx.scene.add(hemi); ctx.scene.userData.v6Hemi = hemi;
            var sun = new ctx.THREE.DirectionalLight(0xffffff, 1.2);
            sun.position.set(5, 10, 4); ctx.scene.add(sun); ctx.scene.userData.v6Sun = sun;
            if (ctx.THREE && ctx.THREE.Color) { try { ctx.scene.background = new ctx.THREE.Color(0xbfd4ff); } catch (e) {} }
          }
          playerModel = (ctx && ctx.model) ? ctx.model : null;
          if (playerModel) {
            playerModel.visible = true;
            playerModel.position.x = world.player.x;
            playerModel.position.z = world.player.z;
            playerModel.rotation.y = Math.atan2(world.player.direction.x, world.player.direction.z);
          }
          if (ctx && ctx.scene && ctx.THREE) { worldGroup = buildTown(ctx.THREE, !!playerModel); ctx.scene.add(worldGroup); }
          setRenderState('ready');
        } catch (e) {
          setRenderState('webgl-unavailable', String(e && e.message ? e.message : e));
        }
        if (ctx && ctx.model) ctx.model.visible = true;
        appliedMode = null; applyCameraMode(ctx);
        if (ctx && ctx.setHint) ctx.setHint('Live world is playing. Move the player with the arrows, poke a neighbour, pick a character and the camera bounces to them in this same world.');
      },
      exit: function (ctx) {
        if (ctx && ctx.scene && worldGroup) ctx.scene.remove(worldGroup);
        if (ctx && ctx.scene && ctx.scene.userData.v6Hemi) ctx.scene.remove(ctx.scene.userData.v6Hemi);
        if (ctx && ctx.scene && ctx.scene.userData.v6Sun) ctx.scene.remove(ctx.scene.userData.v6Sun);
        worldGroup = null; npcFigures = []; playerFigure = null; playerModel = null; labCtx = null;
        if (ctx && ctx.controls) ctx.controls.enabled = true;
      },
      update: function (dt) {
        world.tick(dt);
        if (world.camera.flying && world.flyPlan && labCtx && labCtx.camera) {
          world.flyElapsedMs += dt * 1000;
          var dur = world.flyPlan.camera.durationMs || 900;
          var t = dur ? Math.min(world.flyElapsedMs / dur, 1) : 1;
          var pos = flyStep(world.flyPlan, t);
          labCtx.camera.position.set(pos.x, pos.y, pos.z);
          if (labCtx.controls) labCtx.controls.enabled = false;
          if (t >= 1) {
            world.camera.flying = false; world.flyPlan = null;
            if (labCtx.controls) labCtx.controls.enabled = (world.cameraMode !== 'firstPerson');
          }
        } else {
          applyCameraMode(labCtx);
        }
        npcFigures.forEach(function (entry) {
          var npc = entry.npc, fig = entry.figure;
          if (!npc || !fig) return;
          fig.position.set(npc.x, 0, npc.z);
          var breath = 1 + Math.sin(npc.breathPhase * Math.PI * 2) * 0.02;
          var pulse = 1 + npc.pokePulse * 0.15;
          fig.scale.set(pulse, breath * pulse, pulse);
          if (fig.userData.armL) fig.userData.armL.rotation.x = Math.sin(npc.armSwing) * 0.5;
          if (fig.userData.armR) fig.userData.armR.rotation.x = -Math.sin(npc.armSwing) * 0.5;
          if (fig.userData.legL) fig.userData.legL.rotation.x = npc.state === 'walk' ? Math.sin(npc.armSwing) * 0.4 : 0;
          if (fig.userData.legR) fig.userData.legR.rotation.x = npc.state === 'walk' ? -Math.sin(npc.armSwing) * 0.4 : 0;
          if (fig.userData.head) fig.userData.head.rotation.y = npc.headYaw;
        });
        if (playerFigure) {
          playerFigure.position.set(world.player.x, 0, world.player.z);
          var pp = 1 + world.player.pokePulse * 0.2;
          playerFigure.scale.set(pp, pp, pp);
        }
        if (playerModel) {
          playerModel.position.x = world.player.x;
          playerModel.position.z = world.player.z;
          if (world.player.direction) playerModel.rotation.y = Math.atan2(world.player.direction.x, world.player.direction.z);
          playerModel.visible = true;
        }
      },
      onPointerDown: function () { return false; },
      buildControls: function (container, ctx) {
        if (!doc || !container) return;
        api.mount(container);
      },
      _state: function () {
        var meshes = 0, bones = 0, morphTargets = 0;
        if (playerModel && playerModel.traverse) playerModel.traverse(function (o) {
          if (o.isMesh) {
            meshes++;
            if (o.morphTargetDictionary) morphTargets += Object.keys(o.morphTargetDictionary).length;
          }
          if (o.isBone) bones++;
        });
        return { frameCount: world.frameCount, lastFrameAt: world.lastFrameAt,
          cameraMode: world.cameraMode, selectedCharacter: world.selectedCharacter, focusedCharacter: world.focusedCharacter,
          activeWindow: world.activeWindow || null, renderState: world.renderState.state,
          townObjectCount: worldGroup && worldGroup.children ? worldGroup.children.length : 0,
          npcFigureCount: npcFigures.length,
          figureCount: npcFigures.length + ((playerModel || playerFigure) ? 1 : 0),
          playerModelAttached: !!playerModel,
          playerModelName: playerModel && labCtx && labCtx.modelEntry ? labCtx.modelEntry.name : null,
          playerModelLocalOnly: !!(playerModel && labCtx && labCtx.modelEntry && labCtx.modelEntry.localOnly),
          playerModelMeshes: meshes, playerModelBones: bones, playerModelMorphTargets: morphTargets,
          playerFigurePresent: !!playerFigure,
          player: { x: world.player.x, z: world.player.z, name: world.player.name },
          npcs: world.npcs.map(function (n) { return { name: n.name, x: n.x, z: n.z, lot: n.lot, state: n.state }; }) };
      }
    };
    if (PL.titles) PL.titles.menusv6 = 'Live World v6';
  })();

  root.PhysicsLabMenusV6 = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
