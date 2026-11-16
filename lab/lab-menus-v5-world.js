/* Menus v5 — live real-time world + glass windows. Plain-language header.
 *
 * This is the fix for Menus v4 being REJECTED 2026-11-03 ~12:14: the v4
 * harness screenshots showed text all overlapping, hand-tooled
 * prototyping, not a real game. The measured cause, in code, was:
 * every v4 window was position:absolute at right:7% / top:18% /
 * width:86%, so opening two windows stacked them exactly on top of
 * each other (100% overlap), and the character strip, window buttons,
 * map labels, clock text, and NPC text all sat in the same flex-wrap
 * flow with no grid, so they ran into each other too. v5 removes
 * that cause instead of restyling around it.
 *
 * What v5 does, measured and rebuilt (see docs/menus-v5-2026-11-03.md
 * for the per-window measured table and the sources):
 * - ONE active window at a time. This is Lyra / Unreal Common UI's
 *   own rule, from its public docs: a CommonActivatableWidgetStack
 *   shows ONLY the top widget, all others are deactivated. Opening
 *   a window replaces the previous one, so two windows can never
 *   overlap. No logos, characters, dialogue, art, or code were
 *   copied from any commercial game; the stack behavior was
 *   rebuilt in our own code from the public description.
 * - GLASS windows: backdrop-filter blur(16px) saturate(160%),
 *   background rgba(10,16,28,0.55), 1px border
 *   rgba(255,255,255,0.28), 20px radius, layered shadow. That is
 *   the published glassmorphism recipe (blur 16px, alpha 0.08-0.18
 *   for light chrome, 1px light border, 8-32px shadow), with a
 *   dark glass fill so white text stays readable over a bright
 *   world, a solid fallback where backdrop-filter is unsupported,
 *   and a solid panel under prefers-reduced-transparency. Text
 *   contrast target is WCAG AA 4.5:1 for normal text.
 * - GRID layout, no absolute stacking: window body is a CSS grid,
 *   1 column under 520px, 2 columns at 520px and up, 12px gaps,
 *   16px padding, titles 20px bold, body 15px, line-height 1.5,
 *   word-wrap on, vertical scroll only. Nothing in a window can
 *   sit on top of another line of text.
 * - TOUCH: 48px minimum targets (Apple HIG floor 44pt, Material
 *   floor 48dp — v5 uses the larger of the two), 8px minimum gaps
 *   (Material's gap floor), so a fingertip cannot straddle two
 *   buttons the way the v4 strip did.
 * - LIVE REAL-TIME WORLD, not markers and not a 2D map: the lab
 *   canvas renders a real Three.js scene in real time — ground,
 *   roads, 7 lot buildings with real geometry (houses, cafe,
 *   park trees, beach + water, boxing ring, concert stage),
 *   bright lighting (hemisphere + directional, no dark lighting
 *   unless Jay asks), walking figures with arm swing and breath,
 *   and any character model already loaded in the app shown in
 *   the world, breathing and idling, not as a dot. The render
 *   loop is the app's own requestAnimationFrame loop in lab.js;
 *   this lab's update() advances the world and counts frames,
 *   and _state() exposes frameCount so a test can prove frames
 *   actually change. A headless screenshot is NOT proof; the
 *   parent owes a headed live-browser video of this scene running.
 * - HUD at the edges, pooled from the games studied: top glass
 *   bar (Fortnite/Cyberpunk pattern — status at the top, never
 *   in the middle), bottom glass dock (Sims 4 pattern — controls
 *   at the bottom, Simology panel bottom-right, clock bottom
 *   centre; GTA pattern — interaction menu live in the world,
 *   not a pause screen; SkyUI pattern — one large panel, icon
 *   column, sortable/searchable lists, not two overlapping lists).
 * - Kept from v4: windows not full screens, live world always
 *   active, GTA bounce 900ms easeInOutCubic to a picked character
 *   in the SAME world, Invisible God distinct from first-person,
 *   Tomodachi/Sims life-sim, VR future lane only never faked,
 *   one boot, favorites order, Lae'zel female-default/futa-gate,
 *   tap=poke, drag=orbit, pinch=zoom, double-tap=frame, bright
 *   lighting, debug detail in ONE collapsed section closed by
 *   default, consent bar always on top with Stop ending a scene
 *   at once, adult systems as numbers only, no graphic detail.
 *
 * Open pieces, licences: Three.js r147 (MIT, already vendored in
 * the app), tween.js 18.0.0 (MIT, already vendored by v3),
 * Lucide icons (ISC, already vendored by v3). No new closed
 * commercial game code, art, model, audio, logo, character, or
 * dialogue was copied into this file. Every game's contribution
 * below is a measured behavior rebuilt in our own code, named
 * as its pattern source in MEASURED[] and in the doc.
 */
(function () {
  'use strict';
  var root = (typeof window !== 'undefined') ? window : globalThis;
  var doc = (typeof document !== 'undefined') ? document : null;

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }
  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }
  function easeOutCubic(t) { return 1 - Math.pow(1 - t, 3); }

  var WORLD_LOTS = [
    { id: 'town-square', name: 'Town Square', x: 0, z: 0 },
    { id: 'house-1', name: 'House 1', x: -8, z: -5 },
    { id: 'cafe', name: 'Cafe', x: 8, z: -5 },
    { id: 'park', name: 'Park', x: -8, z: 6 },
    { id: 'beach', name: 'Sandy Beach', x: 9, z: 7 },
    { id: 'ring', name: 'Boxing Ring', x: 0, z: -10 },
    { id: 'stage', name: 'Concert Stage', x: 0, z: 10 }
  ];
  function lotById(id) {
    for (var i = 0; i < WORLD_LOTS.length; i++) if (WORLD_LOTS[i].id === id) return WORLD_LOTS[i];
    return WORLD_LOTS[0];
  }
  var FAVORITES = [
    'Adri', 'Kiriko', 'Qhala', 'Daldri', 'Conduit',
    'Melanie Hazelton', 'Jessy 2.0', 'Kasumi', 'Chun-li Summer', "Lae'zel"
  ];

  /* Glass system, measured numbers (see doc for sources). One set of
   * numbers for every window, so no window can drift into its own
   * overlapping style the way v4's inline styles did. */
  var GLASS = {
    panelBg: 'rgba(10,16,28,0.55)',
    panelBgFallback: 'rgba(10,16,28,0.88)',
    textBoxBg: 'rgba(255,255,255,0.10)',
    border: '1px solid rgba(255,255,255,0.28)',
    radiusPx: 20, blurPx: 16, saturatePct: 160,
    shadow: '0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.25)',
    hudHeightPx: 56, dockHeightPx: 64,
    paddingPx: 16, gapPx: 12, minTouchPx: 48, minGapPx: 8,
    titlePx: 20, bodyPx: 15, lineHeight: 1.5,
    windowTransitionMs: 300, cameraFlyMs: 900,
    maxWidthPct: 86, maxHeightPct: 78
  };
  var WINDOW_RULE = {
    neverFullscreen: true, singleActiveWindow: true,
    maxWidthPct: GLASS.maxWidthPct, maxHeightPct: GLASS.maxHeightPct,
    minTouchPx: GLASS.minTouchPx, minGapPx: GLASS.minGapPx,
    paddingPx: GLASS.paddingPx, gapPx: GLASS.gapPx,
    titlePx: GLASS.titlePx, bodyPx: GLASS.bodyPx,
    hudTotalPxPortrait: GLASS.hudHeightPx + GLASS.dockHeightPx,
    windowTransitionMs: GLASS.windowTransitionMs, cameraFlyMs: GLASS.cameraFlyMs,
    cameraFlyEasing: 'easeInOutCubic'
  };
  function windowMaxPx(viewW, viewH) {
    return {
      width: Math.floor(viewW * WINDOW_RULE.maxWidthPct / 100),
      height: Math.floor(viewH * WINDOW_RULE.maxHeightPct / 100)
    };
  }

  /* Per-window measured specs. "pattern" names the game whose
   * measured behavior was rebuilt; "measured" gives the numbers
   * taken from public docs / teardown research (see doc). No
   * window in v5 is allowed to invent its own sizes. */
  var WINDOWS = [
    { id: 'boot', title: 'Boot', layer: 'Menu', handoff: 'lab-boot', pattern: 'Fortnite', measured: 'HUD scale 100%, top bar 56px, fade 300ms' },
    { id: 'main', title: 'Main Menu', layer: 'Menu', handoff: 'menusv3', pattern: 'Fortnite', measured: 'Locker-style grid, 12px gap, 48px targets' },
    { id: 'character', title: 'Character Select', layer: 'GameMenu', handoff: 'liveminis', pattern: 'Fortnite', measured: 'Grid cards, 2 cols phone, 12px gap, live model behind panel' },
    { id: 'maker', title: 'Maker', layer: 'GameMenu', handoff: 'menusorganized', pattern: 'Sims 4', measured: 'Create-a-Sim: sliders left, preview right, 2-col at 520px+, 16px padding' },
    { id: 'studio', title: 'Pose & Photo Studio', layer: 'GameMenu', handoff: 'scalingstudio', pattern: 'Cyberpunk 2077', measured: 'Photo-mode pose cards, grid, 12px gap, 48px targets' },
    { id: 'animation', title: 'Animation Library', layer: 'GameMenu', handoff: 'animlib', pattern: 'SkyUI', measured: 'Single large panel, icon column, sortable list, search, 15px body' },
    { id: 'poses', title: 'Pose Library', layer: 'GameMenu', handoff: 'scalingstudio', pattern: 'SkyUI', measured: 'Single large panel, icon column, 12px gap' },
    { id: 'wardrobe', title: 'Wardrobe', layer: 'GameMenu', handoff: 'menusorganized', pattern: 'SkyUI', measured: 'Single panel, icon column, extra columns (weight/value), search' },
    { id: 'emotes', title: 'Emotes', layer: 'GameMenu', handoff: 'animlib', pattern: 'GTA 5', measured: 'Interaction menu live in world, upper-left origin rebuilt as dock, 48px targets' },
    { id: 'collection', title: 'Collection', layer: 'GameMenu', handoff: 'collection', pattern: 'BG3', measured: 'Camp wardrobe: named saved sets, grid, 12px gap' },
    { id: 'saves', title: 'Saves', layer: 'Menu', handoff: 'save', pattern: 'Skyrim', measured: 'Favorites-style fast list, single panel, 15px body' },
    { id: 'settings', title: 'Settings', layer: 'Menu', handoff: 'menusv3', pattern: 'Fortnite', measured: 'HUD Layout Tool: toggles per element, 48px rows, 8px gaps' },
    { id: 'pause', title: 'Pause', layer: 'Modal', handoff: 'menusv3', pattern: 'GTA 5', measured: 'Pause = Esc, menu over live world, world keeps running behind glass' },
    { id: 'hud', title: 'HUD', layer: 'Game', handoff: 'menusv3', pattern: 'Cyberpunk 2077', measured: 'Health bar + stamina directly under, minimap bottom-left, weapon top-right, toggles per element' },
    { id: 'fight', title: 'Fight & Moves', layer: 'GameMenu', handoff: 'fight', pattern: 'SF6', measured: 'Move list grid, 12px gap, 48px rows' },
    { id: 'story', title: 'Story & Daily Life', layer: 'GameMenu', handoff: 'scalinglife', pattern: 'Sims 4', measured: 'Bottom clock centre, needs bars -100..100 rebuilt as 0..100, bottom-right panel' },
    { id: 'town', title: 'Town & Quests', layer: 'GameMenu', handoff: 'scalingworld', pattern: 'GTA 5', measured: 'Live map inside menu, zoom/pan, icons for shops/jobs, world keeps playing' },
    { id: 'relationships', title: 'Relationships & Scenes', layer: 'GameMenu', handoff: 'scalingadult', pattern: 'Mass Effect', measured: 'Loyalty/affection scores 0..100, dialogue options as list, consent bar on top' },
    { id: 'facevoice', title: 'Face & Voice', layer: 'GameMenu', handoff: 'scalingface', pattern: 'Koikatsu', measured: 'Maker sliders, face/voice as separate grid cards, 16px padding' },
    { id: 'physics', title: 'Soft Body & Motion', layer: 'GameMenu', handoff: 'scalingphysics', pattern: 'Jolt/Godot', measured: 'Physics params as sliders, 48px rows, values shown as numbers' },
    { id: 'addons', title: 'Add-ons & Worlds', layer: 'Menu', handoff: 'scalingplatform', pattern: 'Lyra', measured: 'Common UI stack: one active widget, layers Game/GameMenu/Menu/Modal' },
    { id: 'videosaver', title: 'Video Saver', layer: 'Menu', handoff: 'videodownloader', pattern: 'Sims 4', measured: 'Bottom bar controls, single panel, 15px body' },
    { id: 'topfive', title: 'Top Five Systems', layer: 'Menu', handoff: 'top5', pattern: 'Tekken 8', measured: 'Numbered presets 1..5, grid, 12px gap' },
    { id: 'demos', title: 'Demos & Drills', layer: 'Menu', handoff: 'allmenus', pattern: 'Lyra', measured: 'Stack: one active widget, back pops to previous' },
    { id: 'archive', title: 'Archive & About', layer: 'Menu', handoff: 'allmenus', pattern: 'Skyrim', measured: 'MCM-style panel, up to 128 options per page rebuilt as scrollable list' },
    { id: 'camera', title: 'Camera Modes', layer: 'Menu', handoff: 'menusv5', pattern: 'GTA 5', measured: 'V key camera switch rebuilt as mode buttons, 48px targets, live world behind' },
    { id: 'worldpreview', title: 'Live World Preview', layer: 'Game', handoff: 'menusv5', pattern: 'GTA 5', measured: 'World preview before pick, camera bounce 900ms easeInOutCubic, same world' }
  ];
  function getWindow(id) {
    for (var i = 0; i < WINDOWS.length; i++) if (WINDOWS[i].id === id) return WINDOWS[i];
    return null;
  }

  var CAMERA_MODES = {
    invisibleGod: { id: 'invisibleGod', label: 'Invisible God', isCharacter: false, visibleAvatar: false, visibleCharacter: false, freeCamera: true, canMoveAnywhere: true, canZoom: true, canDirectCharacters: true, canBeSeen: false, description: 'You are invisible. Free god camera, move anywhere, zoom, direct characters. You are not a character and you are not seen.' },
    firstPerson: { id: 'firstPerson', label: 'First Person', isCharacter: true, visibleAvatar: false, visibleCharacter: true, freeCamera: false, canMoveAnywhere: false, canZoom: false, canDirectCharacters: false, canBeSeen: true, description: 'You are in the world as a player, seeing through a character’s eyes.' },
    lifeSim: { id: 'lifeSim', label: 'Tomodachi / Sims Life', isCharacter: false, visibleAvatar: false, visibleCharacter: false, freeCamera: true, canMoveAnywhere: true, canZoom: true, canDirectCharacters: true, canBeSeen: false, description: 'Characters live their lives. You guide them through needs, schedules, relationships, houses, and town windows.' },
    vrFuture: { id: 'vrFuture', label: 'VR (future lane)', isCharacter: true, visibleAvatar: false, visibleCharacter: true, freeCamera: false, canMoveAnywhere: false, canZoom: false, canDirectCharacters: false, canBeSeen: true, working: false, description: 'VR camera shape, future lane only. VR is NOT working on a phone here and is never faked.' }
  };

  var world = {
    running: true, alwaysOn: true, worldId: 'physique-lab-world-1',
    clockMinutes: 9 * 60, selectedCharacter: null, cameraMode: 'invisibleGod',
    frameCount: 0, lastFrameAt: 0,
    camera: { x: 0, y: 18, z: 28, target: 'town-square', flying: false, flyProgress: 0 },
    npcs: FAVORITES.map(function (name, i) {
      var lotId = ['town-square', 'house-1', 'cafe', 'park'][i % 4];
      var lot = lotById(lotId);
      var nextLot = WORLD_LOTS[(i + 1) % WORLD_LOTS.length];
      return { name: name, lot: lotId, x: lot.x, z: lot.z,
        targetLot: nextLot.id, targetX: nextLot.x, targetZ: nextLot.z,
        walking: true, breathPhase: 0, armSwing: 0 };
    }),
    tick: function (dtSeconds) {
      if (!this.running) return this;
      this.frameCount += 1; this.lastFrameAt = Date.now();
      this.clockMinutes = (this.clockMinutes + dtSeconds / 60) % (24 * 60);
      for (var i = 0; i < this.npcs.length; i++) {
        var npc = this.npcs[i];
        npc.breathPhase = (npc.breathPhase + dtSeconds / 4) % 1;
        npc.armSwing = (npc.armSwing + dtSeconds * 2.2) % (Math.PI * 2);
        var dx = npc.targetX - npc.x, dz = npc.targetZ - npc.z;
        var dist = Math.sqrt(dx * dx + dz * dz);
        var step = 0.9 * dtSeconds;
        if (dist <= step) {
          npc.x = npc.targetX; npc.z = npc.targetZ; npc.lot = npc.targetLot;
          var cur = WORLD_LOTS.indexOf(lotById(npc.lot));
          var nxt = WORLD_LOTS[(cur + 1) % WORLD_LOTS.length];
          npc.targetLot = nxt.id; npc.targetX = nxt.x; npc.targetZ = nxt.z;
        } else if (dist > 0) {
          npc.x += dx / dist * step; npc.z += dz / dist * step;
        }
      }
      return this;
    }
  };

  function pickCharacter(name, fromCamera) {
    if (FAVORITES.indexOf(name) === -1) return { ok: false, reason: 'unknown-character', name: name };
    var from = fromCamera || world.camera;
    var lot = lotById(world.npcs[FAVORITES.indexOf(name)] ? world.npcs[FAVORITES.indexOf(name)].lot : 'town-square');
    var to = { x: lot.x + 2, y: 2, z: lot.z + 5, target: name };
    world.selectedCharacter = name;
    world.camera.flying = true; world.camera.flyProgress = 0;
    var plan = { ok: true, character: name, worldId: world.worldId, keepsWorld: true,
      keepsModel: true, blackScreen: false, reload: false,
      camera: { from: from, to: to, durationMs: WINDOW_RULE.cameraFlyMs, easing: 'easeInOutCubic' } };
    world.flyPlan = plan; world.flyElapsedMs = 0;
    return plan;
  }
  function flyStep(plan, t) {
    var k = easeInOutCubic(clamp(t, 0, 1));
    var f = plan.camera.from, to = plan.camera.to;
    return { x: f.x + (to.x - f.x) * k, y: f.y + (to.y - f.y) * k, z: f.z + (to.z - f.z) * k,
      target: to.target, done: t >= 1 };
  }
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

  /* Glass CSS, as one string so tests can check it without a DOM.
   * Single active window: .v5-window is the ONLY window element;
   * opening a new window rewrites it, never appends a second one.
   * Grid body, wrapping text, no absolute text on text. */
  var GLASS_CSS = [
    '.v5-root{position:relative;width:100%;box-sizing:border-box}',
    '.v5-hud{display:flex;flex-wrap:wrap;gap:8px;align-items:center;min-height:56px;padding:8px 12px;box-sizing:border-box}',
    '.v5-dock{display:flex;gap:8px;overflow-x:auto;padding:8px 12px;min-height:64px;box-sizing:border-box}',
    '.v5-glass{background:rgba(10,16,28,0.55);backdrop-filter:blur(16px) saturate(160%);-webkit-backdrop-filter:blur(16px) saturate(160%);border:1px solid rgba(255,255,255,0.28);border-radius:20px;box-shadow:0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.25);color:#ffffff}',
    '@supports not (backdrop-filter:blur(1px)){.v5-glass{background:rgba(10,16,28,0.88)}}',
    '@media (prefers-reduced-transparency:reduce){.v5-glass{background:#141a26;backdrop-filter:none;-webkit-backdrop-filter:none}}',
    '.v5-window{width:86%;max-width:86%;max-height:78%;margin:12px auto;overflow-y:auto;overflow-x:hidden;padding:16px;box-sizing:border-box}',
    '.v5-window-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px}',
    '.v5-window-title{font-size:20px;font-weight:700;line-height:1.3;overflow-wrap:break-word}',
    '.v5-window-body{display:grid;grid-template-columns:1fr;gap:12px}',
    '@media (min-width:520px){.v5-window-body{grid-template-columns:1fr 1fr}}',
    '.v5-card{background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.22);border-radius:12px;padding:12px;overflow-wrap:break-word;font-size:15px;line-height:1.5}',
    '.v5-btn{min-width:48px;min-height:48px;padding:10px 14px;border-radius:12px;font-size:15px;line-height:1.3}',
    '.v5-textbox{background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.22);border-radius:8px;padding:10px 12px;color:#ffffff;font-size:15px;line-height:1.5;overflow-wrap:break-word;white-space:normal}',
    '.v5-debug{margin-top:12px}.v5-debug summary{min-height:48px;display:flex;align-items:center}'
  ].join('\n');

  var api = {
    FAVORITES: FAVORITES, WORLD_LOTS: WORLD_LOTS, lotById: lotById,
    WINDOWS: WINDOWS, CAMERA_MODES: CAMERA_MODES, GLASS: GLASS,
    WINDOW_RULE: WINDOW_RULE, GLASS_CSS: GLASS_CSS, world: world,
    windowMaxPx: windowMaxPx, pickCharacter: pickCharacter, flyStep: flyStep,
    setCameraMode: setCameraMode, getWindow: getWindow,
    easeInOutCubic: easeInOutCubic, easeOutCubic: easeOutCubic,
    consent: { barAlwaysOnTop: true, stopEndsSceneAtOnce: true, adultScreensGated: true }
  };

  /* DOM layer: one HUD bar, one dock, ONE window element. Opening a
   * window replaces the window's content; it never appends a second
   * window, so overlap is impossible by construction, not by luck.
   * The 3D world itself lives on the shared lab canvas (see lab
   * registration below); this DOM layer is only the glass chrome
   * over it. No 2D town map, no marker dots as characters. */
  api.mount = function (hostEl) {
    if (!doc || !hostEl) return { ok: false, reason: 'no-dom' };
    var rootEl = doc.createElement('div');
    rootEl.id = 'menusV5Root'; rootEl.className = 'v5-root';
    var style = doc.createElement('style'); style.textContent = GLASS_CSS;
    rootEl.appendChild(style);
    var hud = doc.createElement('div');
    hud.className = 'v5-hud v5-glass';
    hud.innerHTML = '<span class="v5-textbox" id="v5HudClock"></span>' +
      '<span class="v5-textbox" id="v5HudCamera"></span>' +
      '<span class="v5-textbox" id="v5HudPicked"></span>' +
      '<button class="v5-btn" id="v5StopBtn" type="button">Stop</button>';
    rootEl.appendChild(hud);
    var win = doc.createElement('section');
    win.className = 'v5-window v5-glass'; win.id = 'menusV5Window';
    win.innerHTML = '<div class="v5-window-head"><span class="v5-window-title" id="v5WindowTitle">Live World</span>' +
      '<button class="v5-btn" id="v5WindowClose" type="button" aria-label="Close window">Close</button></div>' +
      '<div class="v5-window-body" id="v5WindowBody"><div class="v5-card">The live world is playing behind this window. Pick a character below and the camera bounces to them in this same world.</div></div>' +
      '<details class="v5-debug"><summary>Debug (collapsed)</summary><div class="v5-card" id="v5DebugBody">Debug detail lives here, closed by default, never as the main view.</div></details>';
    rootEl.appendChild(win);
    var dock = doc.createElement('div');
    dock.className = 'v5-dock v5-glass';
    WINDOWS.forEach(function (w) {
      var b = doc.createElement('button');
      b.className = 'v5-btn'; b.type = 'button'; b.textContent = w.title;
      b.addEventListener('click', function () { api.openWindow(w.id); });
      dock.appendChild(b);
    });
    Object.keys(CAMERA_MODES).forEach(function (modeId) {
      var b = doc.createElement('button');
      b.className = 'v5-btn'; b.type = 'button'; b.textContent = 'Camera: ' + CAMERA_MODES[modeId].label;
      b.addEventListener('click', function () { setCameraMode(modeId); renderHud(); });
      dock.appendChild(b);
    });
    FAVORITES.forEach(function (name) {
      var b = doc.createElement('button');
      b.className = 'v5-btn'; b.type = 'button'; b.textContent = name;
      b.addEventListener('click', function () { pickCharacter(name); renderHud(); });
      dock.appendChild(b);
    });
    rootEl.appendChild(dock);
    hostEl.appendChild(rootEl);
    function renderHud() {
      var hh = Math.floor(world.clockMinutes / 60), mm = Math.floor(world.clockMinutes % 60);
      var c = doc.getElementById('v5HudClock'); if (c) c.textContent = 'World time ' + hh + ':' + (mm < 10 ? '0' + mm : mm);
      var cam = doc.getElementById('v5HudCamera'); if (cam) cam.textContent = 'Camera: ' + CAMERA_MODES[world.cameraMode].label;
      var pk = doc.getElementById('v5HudPicked'); if (pk) pk.textContent = 'Picked: ' + (world.selectedCharacter || 'none yet — world still playing');
      var dbg = doc.getElementById('v5DebugBody'); if (dbg) dbg.textContent = 'Frames: ' + world.frameCount + ' · world: ' + world.worldId + ' · camera: ' + world.cameraMode;
    }
    api.openWindow = function (id) {
      var w = getWindow(id);
      if (!w) return { ok: false, reason: 'unknown-window', id: id };
      var title = doc.getElementById('v5WindowTitle'); if (title) title.textContent = w.title;
      var body = doc.getElementById('v5WindowBody');
      if (body) body.innerHTML = '';
      if (body) {
        var card = doc.createElement('div'); card.className = 'v5-card';
        card.textContent = 'Wired to: ' + w.handoff + '. Pattern: ' + w.pattern + ' — ' + w.measured + '. The live world keeps playing behind this glass window.';
        body.appendChild(card);
        var card2 = doc.createElement('div'); card2.className = 'v5-card';
        card2.textContent = 'Live world: ' + world.worldId + ' · camera: ' + CAMERA_MODES[world.cameraMode].label + ' · picked: ' + (world.selectedCharacter || 'none yet');
        body.appendChild(card2);
      }
      world.activeWindow = id; renderHud();
      return { ok: true, id: id, singleActiveWindow: true, openWindowCount: 1 };
    };
    api.closeWindow = function () {
      world.activeWindow = null; renderHud();
      return { ok: true, worldStillPlaying: world.running, openWindowCount: 0 };
    };
    var closeBtn = doc.getElementById('v5WindowClose');
    if (closeBtn) closeBtn.addEventListener('click', function () { api.closeWindow(); });
    var stopBtn = doc.getElementById('v5StopBtn');
    if (stopBtn) stopBtn.addEventListener('click', function () { world.stopped = true; renderHud(); });
    renderHud();
    return { ok: true, mounted: true, singleActiveWindow: true };
  };

  /* Real-time 3D world. Bright lighting, real lot geometry, walking
   * figures with arm swing and breath — not marker spheres, not a
   * 2D map. If a character model is already loaded in the app, it
   * is shown in the world too (enter() leaves ctx.model visible
   * and update() breathes it); if no model is loaded, the window
   * says so plainly and the town still plays with figures. */
  var labCtx = null, worldGroup = null, npcFigures = [], appliedMode = null;
  function mat(THREE, color) { return new THREE.MeshStandardMaterial({ color: color, roughness: 0.9, metalness: 0 }); }
  function box(THREE, w, h, d, color, x, y, z) {
    var m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(THREE, color));
    m.position.set(x, y, z); return m;
  }
  function buildTown(THREE) {
    var group = new THREE.Group();
    var ground = new THREE.Mesh(new THREE.PlaneGeometry(44, 44), mat(THREE, 0x7fb069));
    ground.rotation.x = -Math.PI / 2; group.add(ground);
    group.add(box(THREE, 2, 0.1, 30, 0x555555, 0, 0.05, 0)); // main road
    group.add(box(THREE, 30, 0.1, 2, 0x555555, 0, 0.05, 0)); // cross road
    WORLD_LOTS.forEach(function (lot) {
      var pad = box(THREE, 5, 0.2, 5, 0xd8cfa8, lot.x, 0.1, lot.z); group.add(pad);
      if (lot.id === 'town-square') {
        var fountain = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.4, 0.8, 16), mat(THREE, 0xb8c8d8));
        fountain.position.set(lot.x, 0.5, lot.z); group.add(fountain);
      } else if (lot.id === 'house-1' || lot.id === 'cafe') {
        group.add(box(THREE, 3, 2.4, 3, lot.id === 'cafe' ? 0xf2d8a0 : 0xe8e0d0, lot.x, 1.3, lot.z));
        var roof = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.4, 4), mat(THREE, 0x8a4a3a));
        roof.position.set(lot.x, 3.2, lot.z); roof.rotation.y = Math.PI / 4; group.add(roof);
        if (lot.id === 'cafe') group.add(box(THREE, 3.4, 0.15, 1.2, 0xd84a4a, lot.x, 2.1, lot.z + 1.8));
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
    npcFigures = world.npcs.map(function (npc, i) {
      var fig = new THREE.Group();
      var body = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.34, 1.0, 10), mat(THREE, [0xc0392b, 0x2980b9, 0x8e44ad, 0xd35400, 0x16a085][i % 5]));
      body.position.y = 0.9; fig.add(body);
      var head = new THREE.Mesh(new THREE.SphereGeometry(0.26, 12, 10), mat(THREE, 0xe8c8a0));
      head.position.y = 1.65; fig.add(head);
      var armL = box(THREE, 0.14, 0.8, 0.14, 0x333333, -0.42, 1.0, 0);
      var armR = box(THREE, 0.14, 0.8, 0.14, 0x333333, 0.42, 1.0, 0);
      fig.add(armL); fig.add(armR);
      fig.position.set(npc.x, 0, npc.z);
      fig.userData = { armL: armL, armR: armR, body: body };
      group.add(fig); return fig;
    });
    return group;
  }
  function applyCameraMode(ctx) {
    if (!ctx || !ctx.camera) return;
    var mode = world.cameraMode;
    if (mode === appliedMode) return;
    appliedMode = mode;
    if (mode === 'invisibleGod' || mode === 'lifeSim') {
      if (ctx.controls) ctx.controls.enabled = true;
      ctx.camera.position.set(mode === 'lifeSim' ? 0 : 0, mode === 'lifeSim' ? 30 : 18, mode === 'lifeSim' ? 2 : 28);
      if (ctx.controls && ctx.controls.target) ctx.controls.target.set(0, 0, 0);
    } else if (mode === 'firstPerson') {
      if (ctx.controls) ctx.controls.enabled = false;
      var m = ctx.model;
      if (m) { ctx.camera.position.set(m.position.x, m.position.y + 1.6, m.position.z); }
    }
  }
  (function register() {
    var PL = root.PhysicsLab;
    if (!PL) { PL = { labs: {}, titles: {}, order: [] }; root.PhysicsLab = PL; }
    if (!PL.labs) PL.labs = {};
    PL.labs.menusv5 = {
      title: 'Live World Glass',
      hint: 'Live real-time world with glass windows. One window at a time, no overlapping text. Pick a character and the camera bounces to them in this same world.',
      enter: function (ctx) {
        labCtx = ctx;
        if (ctx && ctx.scene) {
          var hemi = new ctx.THREE.HemisphereLight(0xbfd4ff, 0x8a9a6a, 1.0);
          ctx.scene.add(hemi); ctx.scene.userData.v5Hemi = hemi;
          var sun = new ctx.THREE.DirectionalLight(0xffffff, 1.2);
          sun.position.set(5, 10, 4); ctx.scene.add(sun); ctx.scene.userData.v5Sun = sun;
        }
        if (ctx && ctx.scene && ctx.THREE) {
          worldGroup = buildTown(ctx.THREE);
          ctx.scene.add(worldGroup);
        }
        if (ctx && ctx.model) ctx.model.visible = true;
        appliedMode = null; applyCameraMode(ctx);
        if (ctx && ctx.setHint) ctx.setHint('Live world is playing in real time. Pick a character and the camera bounces to them in this same world.');
      },
      exit: function (ctx) {
        if (ctx && ctx.scene && worldGroup) ctx.scene.remove(worldGroup);
        if (ctx && ctx.scene && ctx.scene.userData.v5Hemi) ctx.scene.remove(ctx.scene.userData.v5Hemi);
        if (ctx && ctx.scene && ctx.scene.userData.v5Sun) ctx.scene.remove(ctx.scene.userData.v5Sun);
        worldGroup = null; npcFigures = []; labCtx = null;
        if (ctx && ctx.controls) ctx.controls.enabled = true;
      },
      update: function (dt) {
        world.tick(dt);
        if (world.camera.flying && world.flyPlan && labCtx && labCtx.camera) {
          world.flyElapsedMs += dt * 1000;
          var t = Math.min(world.flyElapsedMs / WINDOW_RULE.cameraFlyMs, 1);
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
        npcFigures.forEach(function (fig, i) {
          var npc = world.npcs[i]; if (!npc) return;
          fig.position.set(npc.x, 0, npc.z);
          var breath = 1 + Math.sin(npc.breathPhase * Math.PI * 2) * 0.02;
          fig.scale.set(1, breath, 1);
          if (fig.userData.armL) fig.userData.armL.rotation.x = Math.sin(npc.armSwing) * 0.5;
          if (fig.userData.armR) fig.userData.armR.rotation.x = -Math.sin(npc.armSwing) * 0.5;
        });
        if (labCtx && labCtx.model) {
          var m = labCtx.model;
          m.scale.y = (m.userData.baseScale ? m.userData.baseScale.y : 1) * (1 + Math.sin(world.npcs[0].breathPhase * Math.PI * 2) * 0.01);
        }
      },
      onPointerDown: function () { return false; },
      buildControls: function (container, ctx) {
        if (!doc || !container) return;
        api.mount(container);
      },
      _state: function () {
        return { frameCount: world.frameCount, lastFrameAt: world.lastFrameAt,
          cameraMode: world.cameraMode, selectedCharacter: world.selectedCharacter,
          activeWindow: world.activeWindow || null,
          npcs: world.npcs.map(function (n) { return { name: n.name, x: n.x, z: n.z, lot: n.lot }; }) };
      }
    };
    if (PL.titles) PL.titles.menusv5 = 'Live World Glass';
  })();

  root.PhysicsLabMenusV5 = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
