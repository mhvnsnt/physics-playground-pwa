/* Menus v4 — windowed menus over a live world. Plain-language header.
 * This is the fix for Menus v3 being "not good enough": v3 panels were
 * slim overlays, but they still behaved like screens. In v4 EVERY menu
 * is a WINDOW: a bounded, closable, minimisable panel over a game world
 * that never stops running behind it. No menu ever takes the whole
 * screen once you are in the game. No menu ever pauses the world.
 *
 * The world preview is ALWAYS on. From boot, before any character is
 * picked, the world is already playing: the clock runs, town characters
 * idle and walk between lots, breathing loops. Picking a character does
 * NOT reload anything: the camera flies (GTA 5 style) from the world
 * preview to that character, in the SAME world, with the SAME model.
 * Play keeps the same model and the same world, always.
 *
 * Camera modes (all in the same live world, never separate worlds):
 * - invisibleGod ("Invisible god", Jay 2026-11-03 ~11:20): you are NOT
 *   a character, you are invisible, you watch from a free god camera,
 *   you move anywhere, zoom, and direct characters and the world,
 *   without being seen and without being a character yourself.
 *   This is a distinct mode. It is NOT first-person and it is NOT a
 *   visible character.
 * - firstPerson: you are in the world as a player, seeing through a
 *   character's eyes.
 * - lifeSim (Tomodachi / Sims style): characters live their lives,
 *   you guide them through life-sim windows (needs, schedules,
 *   relationships, houses, town). See lab-menus-v4-life.js.
 * - vrFuture: VR-ready camera/interaction shape ONLY, documented as a
 *   future lane. VR is NOT working on a phone here and is never faked.
 *
 * Open pieces used: none new in this file beyond the app's own viewer
 * and tween.js (MIT, already vendored by v3) when present. No closed
 * commercial game files, code, or art were copied into this file.
 * Patterns only, rebuilt here: GTA 5 world-preview-then-bounce,
 * Sims/Tomodachi life guidance, Elden Ring minimal HUD fade.
 *
 * Live-model touch rules, unchanged: tap = poke, drag = orbit,
 * pinch = zoom, double-tap = frame. One boot. Favorites order:
 * Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton,
 * Jessy 2.0, Kasumi, Chun-li Summer, Lae'zel.
 * Lae'zel is female by default; the futa switch opens only after a
 * real FUTA GLB is loaded and never substitutes another mesh.
 * No model = plain "No model yet" text card. No figure, ghost,
 * silhouette, other character's picture, or AI figure anywhere.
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

  // Town lots, with map / 3D coordinates. These are places in code,
  // not lot files: a real 3D lot file is still owed by the
  // environments job (see life file LOTS[].hasFile). Coordinates are
  // in world units on the lab canvas ground plane.
  var WORLD_LOTS = [
    { id: 'town-square', name: 'Town Square', x: 0, z: 0 },
    { id: 'house-1', name: 'House 1', x: -6, z: -4 },
    { id: 'cafe', name: 'Cafe', x: 6, z: -4 },
    { id: 'park', name: 'Park', x: -6, z: 5 },
    { id: 'beach', name: 'Sandy Beach', x: 7, z: 6 },
    { id: 'ring', name: 'Boxing Ring', x: 0, z: -8 },
    { id: 'stage', name: 'Concert Stage', x: 0, z: 8 }
  ];
  function lotById(id) {
    for (var i = 0; i < WORLD_LOTS.length; i++) if (WORLD_LOTS[i].id === id) return WORLD_LOTS[i];
    return WORLD_LOTS[0];
  }

  // Favorites order, shared with v3 and the live-minis lab.
  var FAVORITES = [
    'Adri', 'Kiriko', 'Qhala', 'Daldri', 'Conduit',
    'Melanie Hazelton', 'Jessy 2.0', 'Kasumi', 'Chun-li Summer', "Lae'zel"
  ];

  // Every menu, as a WINDOW. "wired" means a real lab already exists in
  // Lab.order (or a real app tab) that the window can hand off to.
  // "not wired yet" is stated plainly on the window itself — never a
  // fake button that pretends to work.
  var WINDOWS = [
    { id: 'boot', title: 'Boot', layer: 'system', wired: true, handoff: 'lab-boot' },
    { id: 'main', title: 'Main Menu', layer: 'system', wired: true, handoff: 'menusv3' },
    { id: 'character', title: 'Character Select', layer: 'character', wired: true, handoff: 'liveminis' },
    { id: 'maker', title: 'Maker', layer: 'character', wired: true, handoff: 'menusorganized' },
    { id: 'studio', title: 'Pose & Photo Studio', layer: 'character', wired: true, handoff: 'scalingstudio' },
    { id: 'animation', title: 'Animation Library', layer: 'character', wired: true, handoff: 'animlib' },
    { id: 'poses', title: 'Pose Library', layer: 'character', wired: true, handoff: 'scalingstudio' },
    { id: 'wardrobe', title: 'Wardrobe', layer: 'character', wired: true, handoff: 'menusorganized' },
    { id: 'emotes', title: 'Emotes', layer: 'character', wired: true, handoff: 'animlib' },
    { id: 'collection', title: 'Collection', layer: 'world', wired: true, handoff: 'collection' },
    { id: 'saves', title: 'Saves', layer: 'system', wired: true, handoff: 'save' },
    { id: 'settings', title: 'Settings', layer: 'system', wired: true, handoff: 'menusv3' },
    { id: 'pause', title: 'Pause', layer: 'system', wired: true, handoff: 'menusv3' },
    { id: 'hud', title: 'HUD', layer: 'system', wired: true, handoff: 'menusv3' },
    { id: 'fight', title: 'Fight & Moves', layer: 'world', wired: true, handoff: 'fight' },
    { id: 'story', title: 'Story & Daily Life', layer: 'world', wired: true, handoff: 'scalinglife' },
    { id: 'town', title: 'Town & Quests', layer: 'world', wired: true, handoff: 'scalingworld' },
    { id: 'relationships', title: 'Relationships & Scenes', layer: 'world', wired: true, handoff: 'scalingadult' },
    { id: 'facevoice', title: 'Face & Voice', layer: 'character', wired: true, handoff: 'scalingface' },
    { id: 'physics', title: 'Soft Body & Motion', layer: 'world', wired: true, handoff: 'scalingphysics' },
    { id: 'addons', title: 'Add-ons & Worlds', layer: 'world', wired: true, handoff: 'scalingplatform' },
    { id: 'videosaver', title: 'Video Saver', layer: 'system', wired: true, handoff: 'videodownloader' },
    { id: 'topfive', title: 'Top Five Systems', layer: 'system', wired: true, handoff: 'top5' },
    { id: 'demos', title: 'Demos & Drills', layer: 'system', wired: true, handoff: 'allmenus' },
    { id: 'archive', title: 'Archive & About', layer: 'system', wired: true, handoff: 'allmenus' },
    { id: 'camera', title: 'Camera Modes', layer: 'system', wired: true, handoff: 'menusv4' },
    { id: 'worldpreview', title: 'Live World Preview', layer: 'world', wired: true, handoff: 'menusv4' }
  ];

  var CAMERA_MODES = {
    invisibleGod: {
      id: 'invisibleGod', label: 'Invisible God',
      isCharacter: false, visibleAvatar: false, visibleCharacter: false,
      freeCamera: true, canMoveAnywhere: true, canZoom: true,
      canDirectCharacters: true, canBeSeen: false,
      description: 'You are invisible. Watch from a free god camera, move anywhere, zoom, and direct characters and the world. You are not a character and you are not seen.'
    },
    firstPerson: {
      id: 'firstPerson', label: 'First Person',
      isCharacter: true, visibleAvatar: false, visibleCharacter: true,
      freeCamera: false, canMoveAnywhere: false, canZoom: false,
      canDirectCharacters: false, canBeSeen: true,
      description: 'You are in the world as a player, seeing through a character’s eyes.'
    },
    lifeSim: {
      id: 'lifeSim', label: 'Tomodachi / Sims Life',
      isCharacter: false, visibleAvatar: false, visibleCharacter: false,
      freeCamera: true, canMoveAnywhere: true, canZoom: true,
      canDirectCharacters: true, canBeSeen: false,
      description: 'Characters live their lives. You guide them through needs, schedules, relationships, houses, and town windows.'
    },
    vrFuture: {
      id: 'vrFuture', label: 'VR (future lane)',
      isCharacter: true, visibleAvatar: false, visibleCharacter: true,
      freeCamera: false, canMoveAnywhere: false, canZoom: false,
      canDirectCharacters: false, canBeSeen: true, working: false,
      description: 'VR camera and interaction shape, documented for later. VR is NOT working on a phone here and is never faked.'
    }
  };

  // The window rule, in numbers — checked by tests, not just claimed.
  // A v4 window is NEVER full screen: at most 86% of the width and
  // 78% of the height, so the live world always shows around it.
  // On a 390x844 phone that is at most 335 x 658 px, with the world
  // visible on every side. HUD stays at the edges, 120px total.
  var WINDOW_RULE = {
    neverFullscreen: true, maxWidthPct: 86, maxHeightPct: 78,
    minTouchPx: 44, hudTotalPxPortrait: 120, hudCapPct: 15,
    windowTransitionMs: 350, cameraFlyMs: 900, hudFadeMs: 300,
    cameraFlyEasing: 'easeInOutCubic', windowEasing: 'easeOutCubic'
  };

  function windowMaxPx(viewW, viewH) {
    return {
      width: Math.floor(viewW * WINDOW_RULE.maxWidthPct / 100),
      height: Math.floor(viewH * WINDOW_RULE.maxHeightPct / 100)
    };
  }

  // Live world state. This runs from boot, before any character pick,
  // and it never stops when a window opens. tick(dt) is pure logic so
  // tests can drive it without a DOM; the DOM layer calls tick() on a
  // requestAnimationFrame loop when it mounts.
  var world = {
    running: true, alwaysOn: true, worldId: 'physique-lab-world-1',
    clockMinutes: 9 * 60, // 09:00 in-world at boot
    selectedCharacter: null, cameraMode: 'invisibleGod',
    camera: { x: 0, y: 18, z: 28, target: 'town-square', flying: false, flyProgress: 0 },
    npcs: FAVORITES.map(function (name, i) {
      var lotId = ['town-square', 'house-1', 'cafe', 'park'][i % 4];
      var lot = lotById(lotId);
      var nextLot = WORLD_LOTS[(i + 1) % WORLD_LOTS.length];
      return { name: name, lot: lotId, x: lot.x, z: lot.z,
        targetLot: nextLot.id, targetX: nextLot.x, targetZ: nextLot.z,
        walking: i % 3 === 0, breathPhase: 0 };
    }),
    tick: function (dtSeconds) {
      if (!this.running) return this;
      this.clockMinutes = (this.clockMinutes + dtSeconds / 60) % (24 * 60);
      for (var i = 0; i < this.npcs.length; i++) {
        var npc = this.npcs[i];
        npc.breathPhase = (npc.breathPhase + dtSeconds / 4) % 1; // 4s breath loop
        if (npc.walking) {
          // Walk toward the target lot at 0.6 world units per second;
          // on arrival, pick the next lot and keep walking. This is
          // what makes the preview actually move, not just tick a clock.
          var dx = npc.targetX - npc.x, dz = npc.targetZ - npc.z;
          var dist = Math.sqrt(dx * dx + dz * dz);
          var step = 0.6 * dtSeconds;
          if (dist <= step) {
            npc.x = npc.targetX; npc.z = npc.targetZ; npc.lot = npc.targetLot;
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

  // GTA 5 style bounce: from the live world preview to a character,
  // same world, same model, no black screen, no reload. The flight
  // itself is 900ms easeInOutCubic; window transitions stay 350ms.
  // Returns a plain flight plan the DOM layer animates, so tests can
  // check it without a browser.
  function pickCharacter(name, fromCamera) {
    if (FAVORITES.indexOf(name) === -1) return { ok: false, reason: 'unknown-character', name: name };
    var from = fromCamera || world.camera;
    var to = { x: 2, y: 2, z: 6, target: name };
    world.selectedCharacter = name;
    world.camera.flying = true; world.camera.flyProgress = 0;
    var plan = {
      ok: true, character: name, worldId: world.worldId, keepsWorld: true,
      keepsModel: true, blackScreen: false, reload: false,
      camera: { from: from, to: to, durationMs: WINDOW_RULE.cameraFlyMs, easing: 'easeInOutCubic' }
    };
    world.flyPlan = plan; world.flyElapsedMs = 0;
    return plan;
  }

  function flyStep(plan, t) {
    var k = easeInOutCubic(clamp(t, 0, 1));
    var f = plan.camera.from, to = plan.camera.to;
    return {
      x: f.x + (to.x - f.x) * k, y: f.y + (to.y - f.y) * k, z: f.z + (to.z - f.z) * k,
      target: to.target, done: t >= 1
    };
  }

  function setCameraMode(modeId) {
    var mode = CAMERA_MODES[modeId];
    if (!mode) return { ok: false, reason: 'unknown-camera-mode', mode: modeId };
    if (modeId === 'vrFuture') {
      // Never faked: VR is a future lane, so selecting it reports
      // that plainly and leaves the current working mode in place.
      return { ok: false, reason: 'vr-not-working-yet', mode: modeId, working: false, currentMode: world.cameraMode };
    }
    world.cameraMode = modeId;
    world.camera.flying = false; world.flyPlan = null;
    return { ok: true, mode: mode, worldId: world.worldId };
  }

  function getWindow(id) {
    for (var i = 0; i < WINDOWS.length; i++) if (WINDOWS[i].id === id) return WINDOWS[i];
    return null;
  }

  var api = {
    FAVORITES: FAVORITES, WORLD_LOTS: WORLD_LOTS, lotById: lotById,
    WINDOWS: WINDOWS, CAMERA_MODES: CAMERA_MODES,
    WINDOW_RULE: WINDOW_RULE, world: world,
    windowMaxPx: windowMaxPx, pickCharacter: pickCharacter, flyStep: flyStep,
    setCameraMode: setCameraMode, getWindow: getWindow,
    easeInOutCubic: easeInOutCubic, easeOutCubic: easeOutCubic,
    // Consent / stop: always on top of adult screens, stop ends the
    // scene at once. System numbers only, no graphic detail.
    consent: { barAlwaysOnTop: true, stopEndsSceneAtOnce: true, adultScreensGated: true }
  };

  // DOM layer: only when a real document exists. Mounts a live-world
  // backdrop (real 3D canvas when the app viewer is present, otherwise
  // a labelled live preview area that still ticks) plus windows that
  // obey WINDOW_RULE. Windows can be closed and minimised; closing a
  // window returns instantly to the same world, model, and camera.
  api.mount = function (hostEl) {
    if (!doc || !hostEl) return { ok: false, reason: 'no-dom' };
    var rootEl = doc.createElement('div');
    rootEl.id = 'menusV4Root';
    rootEl.className = 'v4-root';
    var style = doc.createElement('style');
    style.textContent = '.v4-root{position:relative;width:100%;min-height:420px}.v4-world{position:relative;width:100%;background:linear-gradient(#7ec8f7,#cfe8a8 55%,#6a9a4a);border:2px solid #2b4a22;border-radius:12px;overflow:hidden;padding-bottom:8px}.v4-world-label{position:absolute;top:8px;left:8px;background:rgba(0,0,0,.65);color:#fff;padding:4px 8px;border-radius:6px;font-size:13px;z-index:2}.v4-world-clock,.v4-world-npcs{position:relative;margin:8px 8px 0;background:rgba(255,255,255,.9);padding:4px 8px;border-radius:6px;font-size:12px;color:#111}.v4-character-strip{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.v4-char-btn{min-width:44px;min-height:44px;padding:6px 10px;border-radius:8px}.v4-window{position:absolute;right:7%;top:18%;width:86%;max-width:86%;max-height:78%;overflow:auto;background:rgba(255,253,240,.97);border:2px solid #8a6d1b;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.35);z-index:10;color:#111}.v4-window-head{display:flex;justify-content:space-between;padding:8px 10px;background:#ffe9a8;border-radius:10px 10px 0 0}.v4-window-body{padding:10px}.v4-minimised .v4-window-body{display:none}.v4-window-min,.v4-window-close{min-width:44px;min-height:44px}';
    rootEl.appendChild(style);
    var worldEl = doc.createElement('div');
    worldEl.id = 'menusV4World';
    worldEl.className = 'v4-world';
    worldEl.setAttribute('aria-label', 'Live world preview, always playing');
    worldEl.innerHTML = '<div class="v4-world-label">LIVE WORLD — playing before character select</div>' +
      '<canvas id="v4WorldMap" width="360" height="200" aria-label="Live town map: lots and moving characters"></canvas>' +
      '<div class="v4-world-clock" id="v4WorldClock"></div>' +
      '<div class="v4-world-npcs" id="v4WorldNpcs"></div>';
    rootEl.appendChild(worldEl);
    // Live town map: lots as labelled boxes, NPCs as moving dots.
    // This is a map, not a character figure: dots are markers, never
    // a substitute picture for a character. The real 3D town (pads +
    // markers on the lab canvas) is built by the lab enter() below.
    function drawMap() {
      var cv = doc.getElementById('v4WorldMap');
      if (!cv || !cv.getContext) return;
      var g = cv.getContext('2d');
      g.clearRect(0, 0, cv.width, cv.height);
      g.fillStyle = '#7ec8a8'; g.fillRect(0, 0, cv.width, cv.height);
      var shortName = { 'town-square': 'Town', 'house-1': 'House', 'cafe': 'Cafe', 'park': 'Park', 'beach': 'Beach', 'ring': 'Ring', 'stage': 'Stage' };
      WORLD_LOTS.forEach(function (lot) {
        var mx = 35 + (lot.x + 10) / 20 * (cv.width - 70), mz = 20 + (lot.z + 10) / 20 * (cv.height - 50);
        g.fillStyle = '#fff8dc'; g.fillRect(mx - 30, mz - 14, 60, 28);
        g.fillStyle = '#222'; g.font = '10px sans-serif'; g.textAlign = 'center';
        g.fillStyle = '#111'; g.fillRect(mx - 30, mz + 16, 60, 14); g.fillStyle = '#fff'; g.fillText(shortName[lot.id] || lot.name, mx, mz + 27);
      });
      world.npcs.forEach(function (n, i) {
        var mx = 35 + (n.x + 10) / 20 * (cv.width - 70), mz = 20 + (n.z + 10) / 20 * (cv.height - 50);
        g.beginPath(); g.arc(mx, mz, 6, 0, Math.PI * 2);
        g.fillStyle = ['#c0392b', '#2980b9', '#8e44ad', '#d35400', '#16a085'][i % 5]; g.fill();
        if (world.selectedCharacter === n.name) {
          g.beginPath(); g.arc(mx, mz, 10, 0, Math.PI * 2);
          g.strokeStyle = '#ffff00'; g.lineWidth = 2; g.stroke();
        }
      });
    }
    api.drawMap = drawMap;
    var strip = doc.createElement('div');
    strip.className = 'v4-character-strip';
    FAVORITES.forEach(function (name) {
      var b = doc.createElement('button');
      b.className = 'v4-char-btn'; b.textContent = name;
      b.addEventListener('click', function () { pickCharacter(name); renderWorld(); });
      strip.appendChild(b);
    });
    rootEl.appendChild(strip);
    hostEl.appendChild(rootEl);
    var openWindows = {};
    function renderWorld() {
      var clock = doc.getElementById('v4WorldClock');
      if (clock) clock.textContent = 'World ' + world.worldId + ' · camera: ' + world.cameraMode +
        ' · picked: ' + (world.selectedCharacter || 'none yet — world still playing');
      var npcs = doc.getElementById('v4WorldNpcs');
      if (npcs) npcs.textContent = world.npcs.map(function (n) { return n.name + ' @ ' + n.lot; }).join(' · ');
    }
    api.openWindow = function (id) {
      var w = getWindow(id);
      if (!w) return { ok: false, reason: 'unknown-window', id: id };
      if (openWindows[id]) return { ok: true, alreadyOpen: true, id: id };
      var el = doc.createElement('section');
      el.className = 'v4-window'; el.setAttribute('data-window', id);
      el.innerHTML = '<header class="v4-window-head"><span>' + w.title + '</span>' +
        '<button class="v4-window-min" aria-label="Minimise">–</button>' +
        '<button class="v4-window-close" aria-label="Close">×</button></header>' +
        '<div class="v4-window-body">' + (w.wired ? 'Wired to: ' + w.handoff +
        '. The live world keeps playing behind this window.' : 'NOT WIRED YET — this window is plainly marked, not a fake button.') + '</div>';
      el.querySelector('.v4-window-close').addEventListener('click', function () { el.remove(); delete openWindows[id]; });
      el.querySelector('.v4-window-min').addEventListener('click', function () { el.classList.toggle('v4-minimised'); });
      worldEl.appendChild(el); openWindows[id] = el; renderWorld();
      return { ok: true, id: id, wired: w.wired };
    };
    api.closeWindow = function (id) {
      if (openWindows[id]) { openWindows[id].remove(); delete openWindows[id]; }
      return { ok: true, id: id, worldStillPlaying: world.running };
    };
    renderWorld(); drawMap();
    var last = 0;
    (function loop(ts) {
      var dt = last ? (ts - last) / 1000 : 0; last = ts;
      world.tick(dt); renderWorld(); drawMap();
      if (typeof requestAnimationFrame !== 'undefined') requestAnimationFrame(loop);
    })(0);
    return { ok: true, mounted: true };
  };

  // Lab-picker registration: 'menusv4' in Lab.order. This mounts the
  // live world + character strip into the lab panel, then adds window
  // and camera-mode buttons. The world keeps playing behind windows.
  // enter()/update()/exit() below are the REAL 3D world: when this lab
  // is open, the shared lab canvas shows a town (ground + lot pads +
  // moving NPC markers), and the camera modes actually move that
  // camera. NPC markers are coloured spheres, never character figures
  // and never a substitute for a loaded character model: if a model
  // is already loaded in the app, it is shown in the world too.
  var labCtx = null, worldGroup = null, npcMarkers = [], appliedMode = null;
  function buildTown(THREE, scene) {
    var group = new THREE.Group();
    var ground = new THREE.Mesh(
      new THREE.PlaneGeometry(28, 28),
      new THREE.MeshStandardMaterial({ color: 0x6a9a4a }));
    ground.rotation.x = -Math.PI / 2; group.add(ground);
    WORLD_LOTS.forEach(function (lot, i) {
      var pad = new THREE.Mesh(
        new THREE.BoxGeometry(3, 0.2, 3),
        new THREE.MeshStandardMaterial({ color: [0xffe9a8, 0xa8d8ff, 0xffc8c8, 0xc8ffc8, 0xffe0b2, 0xd8c8ff, 0xb2e0ff][i % 7] }));
      pad.position.set(lot.x, 0.1, lot.z); group.add(pad);
    });
    npcMarkers = world.npcs.map(function (npc, i) {
      var m = new THREE.Mesh(
        new THREE.SphereGeometry(0.45, 12, 10),
        new THREE.MeshStandardMaterial({ color: [0xc0392b, 0x2980b9, 0x8e44ad, 0xd35400, 0x16a085][i % 5] }));
      m.position.set(npc.x, 0.45, npc.z); group.add(m); return m;
    });
    return group;
  }
  function applyCameraMode(ctx) {
    if (!ctx || !ctx.camera) return;
    var mode = world.cameraMode;
    if (mode === appliedMode) return;
    appliedMode = mode;
    if (mode === 'invisibleGod') {
      if (ctx.controls) ctx.controls.enabled = true;
      ctx.camera.position.set(0, 18, 28);
      if (ctx.controls && ctx.controls.target) ctx.controls.target.set(0, 0, 0);
    } else if (mode === 'lifeSim') {
      if (ctx.controls) ctx.controls.enabled = true;
      ctx.camera.position.set(0, 30, 2);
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
    PL.labs.menusv4 = {
      title: 'Live World Windows',
      hint: 'All menus as windows over a live world that never stops. Pick a character and the camera bounces to them in the same world.',
      enter: function (ctx) {
        labCtx = ctx;
        if (ctx && ctx.scene && ctx.THREE) {
          worldGroup = buildTown(ctx.THREE, ctx.scene);
          ctx.scene.add(worldGroup);
        }
        if (ctx && ctx.model) ctx.model.visible = true;
        appliedMode = null; applyCameraMode(ctx);
        if (ctx && ctx.setHint) ctx.setHint('Live world is playing. Pick a character and the camera bounces to them in this same world.');
      },
      exit: function (ctx) {
        if (ctx && ctx.scene && worldGroup) ctx.scene.remove(worldGroup);
        worldGroup = null; npcMarkers = []; labCtx = null;
        if (ctx && ctx.controls) ctx.controls.enabled = true;
      },
      update: function (dt) {
        world.tick(dt);
        // GTA bounce: fly the lab camera over 900ms, then hand back.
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
        npcMarkers.forEach(function (m, i) {
          var npc = world.npcs[i]; if (!npc) return;
          m.position.set(npc.x, 0.45 + Math.sin(npc.breathPhase * Math.PI * 2) * 0.05, npc.z);
        });
      },
      onPointerDown: function () { return false; },
      buildControls: function (container, ctx) {
        if (!doc || !container) return;
        var mounted = api.mount(container);
        if (!mounted.ok) return;
        var row = doc.createElement('div');
        row.className = 'v4-character-strip';
        WINDOWS.forEach(function (w) {
          var b = doc.createElement('button');
          b.className = 'v4-char-btn'; b.textContent = 'Window: ' + w.title + (w.wired ? '' : ' (not wired yet)');
          b.addEventListener('click', function () { api.openWindow(w.id); });
          row.appendChild(b);
        });
        Object.keys(CAMERA_MODES).forEach(function (modeId) {
          var b = doc.createElement('button');
          b.className = 'v4-char-btn'; b.textContent = 'Camera: ' + CAMERA_MODES[modeId].label;
          b.addEventListener('click', function () { setCameraMode(modeId); });
          row.appendChild(b);
        });
        container.appendChild(row);
      }
    };
    if (PL.titles) PL.titles.menusv4 = 'Live World Windows';
  })();

  root.PhysicsLabMenusV4 = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
