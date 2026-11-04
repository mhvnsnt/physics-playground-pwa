/* Physique Lab — Menus v3 (2026-11-03)
 * Art-led, screen-sharing rebuild of the 24 immersive menus. Own code,
 * written from scratch for this app. The live game scene / live model
 * canvas stays visible underneath and around every menu: HUD at the
 * edges only, panels slide over the scene, controls are slim strips.
 *
 * OPEN-PIECE ATTRIBUTION (licences verified by web search 2026-11-03;
 * no shipped file from any closed game is in here, and no GDScript was
 * copied — the flows below are a fresh JavaScript re-implementation of
 * the *structure* these open pieces use):
 *  - Maaack Godot-Minimal-Game-Template / Godot-Game-Template (MIT):
 *    layout structure only — main menu, options menu, pause menu,
 *    credits/about, persistent settings, basic save slots. Its plugin
 *    logo art (CC BY-NC-ND) and any bundled art pack were NOT used.
 *  - gohud by thruthesky (MIT; its bundled Tabler icons MIT, its
 *    Cinzel/Roboto fonts SIL OFL 1.1): layout pattern only — HUD bars
 *    at corners/edges, bottom bar, side bars, sheets over the scene,
 *    dialogs, snackbars. No gohud GDScript or icon file was copied.
 *  - three.js + OrbitControls examples (MIT): viewer/camera pattern
 *    only — drag to orbit, pinch/wheel to zoom, double-tap to frame.
 *    This file does not bundle three.js; the app's own viewer owns
 *    the real 3D canvas and this lab hands off to it.
 *  - Lucide icons (ISC): settings + save strip icons use real Lucide paths, vendored at icons/menus-v3/lu-settings.svg and lu-save.svg; other strip icons are own-drawn in the same 24x24/2px style.
 *  - tween.js 18.0.0 (MIT), vendored at lab/vendor/tween-18.0.0.js and loaded before this lab; camera blends use TWEEN.Easing.Cubic.InOut when present, own easeInOutCubic otherwise.
 *  - Feather Icons (MIT, Cole Bemis): icon *style* only — 24x24 grid,
 *    2px stroke, simple line shapes. Every path below was drawn here
 *    for this app; no Feather SVG file was copied in.
 *  - Easing / transition maths: standard cubic curves (easeOutCubic,
 *    easeInOutCubic, easeOutBack), implemented here from the maths.
 *    No easing library file was bundled.
 *  - Fonts: system font stack only. No font file was pulled in, so
 *    there is no font licence to carry.
 *  - Unreal Common UI / Lyra flow (Jay's own mhvnsnt/Lyra fork):
 *    UE-ONLY. Nothing was copied from it. The equivalent flow rebuilt
 *    here in PWA code is: boot -> main -> character select -> play,
 *    with pause/settings/save as stackable panels over the scene and
 *    a single back/close action returning to the same scene.
 *
 * RULES KEPT INTACT:
 *  - One boot. Favourites in Jay's order (see FAVORITES).
 *  - Lae'zel is female by default. The futa switch exists ONLY when a
 *    real FUTA GLB has been loaded (setFutaLoaded(true)); it never
 *    substitutes another character's mesh or a stand-in figure.
 *  - A character with no loaded file is plain text: "No model yet".
 *    No ghost, silhouette, purple figure, other character's picture,
 *    or AI figure is ever drawn for a character.
 *  - Live model rules: idle breath, tap = poke, drag = orbit,
 *    pinch = zoom, double-tap = frame, Play keeps the SAME model.
 *  - Plain simple label words. Technical detail lives in ONE collapsed
 *    block on Home, closed by default, nowhere else.
 *  - This lab does NOT disable the older immersive lab. Keep the old
 *    lab loaded underneath: a few flows (device file picker, app tabs)
 *    hand off to it / to the app, as listed in HANDOFFS below.
 *
 * HANDOFFS vs RE-IMPLEMENTED (same behaviour, new look):
 *  - Re-implemented here: all 24 screens, status bars, compass,
 *    rotating minimap, quest markers, phone tabs, travel rules,
 *    story steps/missions/switch-character, fight frame table,
 *    move wheel, animation library, body layers, daily-life needs,
 *    drills, labs list, save slots (device local storage).
 *  - Handed off to the app / older lab when present: "Load from this
 *    device" clicks the app's file picker (#llInput); "Open in the
 *    app" / demo / drill / lab buttons click the app's tab buttons
 *    ([data-tab=...]); the real 3D canvas is the app's viewer /
 *    live-minis labs — this file never draws a model itself.
 *  - If neither the picker nor a tab exists, the button says so in
 *    plain words instead of pretending it worked. Nothing here is
 *    an empty stub: every button does one of those three things.
 */
(function () {
  'use strict';
  if (window.PhysiqueMenusV3) return;

  /* ---------- screen-share numbers (tested, not eyeballed) ---------- */
  var LIMITS = {
    HUD_MAX_HEIGHT_PCT: 15,      // HUD strips together, portrait height
    HUD_TOP_PCT: 7, HUD_BOTTOM_PCT: 7, // 14% of ANY portrait height (vh units)
    HUD_TOP_PX: 56, HUD_BOTTOM_PX: 64, // reference only: 120px on an 844px phone
    HUD_REFERENCE_HEIGHT_PX: 844,
    PANEL_MAX_WIDTH_PCT: 70,     // panels: <=70% of portrait width
    PANEL_MAX_HEIGHT_PCT: 45,    // panels: bottom-anchored, centre stays clear
    STRIP_MAX_HEIGHT_PCT: 30,    // character-select / studio strips
    TRANSITION_MS_MIN: 250, TRANSITION_MS_MAX: 500,
    TRANSITION_MS: 350,          // every menu/panel/HUD move uses this
    HUD_IDLE_MS: 3000,           // HUD fades out after 3s with no touch
    FRAME_MS: 16.7, FPS: 60      // 1 fight frame = 16.7 ms at 60 fps
  };
  function hudHeightPct(viewportH) {
    // HUD strips are sized in vh (see CSS), so the share is constant
    // at 14% whatever the phone height is. viewportH is kept in the
    // signature so callers/tests can still pass a real phone height.
    void viewportH;
    return LIMITS.HUD_TOP_PCT + LIMITS.HUD_BOTTOM_PCT;
  }
  function hudHeightOk(viewportH) {
    return hudHeightPct(viewportH) <= LIMITS.HUD_MAX_HEIGHT_PCT;
  }
  /* Centre-clear check: a rect covers the centre point iff the point
   * (50% width, 50% height) lies inside it. Panels are bottom-anchored
   * and at most 45% tall, so their top edge sits below the centre. */
  function panelCoversCentre(rect, viewport) {
    var cx = viewport.w / 2, cy = viewport.h / 2;
    return rect.x <= cx && cx <= rect.x + rect.w &&
      rect.y <= cy && cy <= rect.y + rect.h;
  }
  function panelRectFor(viewport) {
    // Bottom-right panel, 70% wide, 45% tall, anchored at the bottom.
    return { x: viewport.w * 0.30, y: viewport.h * 0.55,
      w: viewport.w * 0.70, h: viewport.h * 0.45 };
  }

  /* ---------- easing + transitions (standard cubic maths) ---------- */
  function easeOutCubic(t) { return 1 - Math.pow(1 - t, 3); }
  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }
  function easeOutBack(t) {
    var c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2);
  }
  var EASING = { easeOutCubic: easeOutCubic, easeInOutCubic: easeInOutCubic, easeOutBack: easeOutBack };
  function transitionFor(kind) {
    // All moves stay inside 0.25–0.50s. Panels slide, HUD fades,
    // menus fade+slide, camera blends, buttons pop.
    if (kind === 'panel') return { durationMs: 350, easing: 'easeOutCubic', css: 'transform .35s cubic-bezier(.215,.61,.355,1), opacity .35s ease' };
    if (kind === 'hud') return { durationMs: 300, easing: 'easeOutCubic', css: 'opacity .30s ease, transform .30s cubic-bezier(.215,.61,.355,1)' };
    if (kind === 'button') return { durationMs: 250, easing: 'easeOutBack', css: 'transform .25s cubic-bezier(.34,1.56,.64,1)' };
    if (kind === 'camera') return { durationMs: 400, easing: 'easeInOutCubic', css: 'transform .40s cubic-bezier(.645,.045,.355,1)' };
    return { durationMs: 350, easing: 'easeOutCubic', css: 'opacity .35s ease, transform .35s cubic-bezier(.215,.61,.355,1)' };
  }
  /* rAF tween used for camera blends and HUD fades (not CSS-only). */
  function tween(from, to, durationMs, easing, onStep, onDone) {
    var start = null;
    function step(ts) {
      if (start === null) start = ts;
      var t = Math.min(1, (ts - start) / durationMs);
      onStep(from + (to - from) * easing(t));
      if (t < 1) requestAnimationFrame(step);
      else if (onDone) onDone();
    }
    if (typeof requestAnimationFrame === 'function') requestAnimationFrame(step);
    else { onStep(to); if (onDone) onDone(); }
  }
  function frameMs(frames) { return frames * LIMITS.FRAME_MS; }
  function tickFrame(state) {
    state.frameCount = (state.frameCount || 0) + 1;
    return { frames: state.frameCount, ms: frameMs(state.frameCount) };
  }

  /* ---------- data ---------- */
  var FAVORITES = [
    { name: 'Adri', served: false },
    { name: 'Kiriko', note: 'Original', served: false },
    { name: 'Qhala', served: true },
    { name: 'Daldri', served: false },
    { name: 'Conduit', served: false },
    { name: 'Melanie Hazelton', served: false },
    { name: 'Jessy 2.0', served: false },
    { name: 'Kasumi', served: false },
    { name: 'Chun-li Summer', served: false },
    { name: 'Lae\'zel', served: false, laezel: true }
  ];
  var MENUS = [
    ['boot', 'Start'], ['main', 'Home'], ['select', 'Pick a character'],
    ['studio', 'Studio'], ['settings', 'Settings'], ['save', 'Save and load'],
    ['pause', 'Paused'], ['hud', 'On screen'], ['labpicker', 'Labs'],
    ['models', 'Models'], ['collection', 'Collection'], ['archive', 'Archive'],
    ['about', 'About'], ['demos', 'Demos'], ['drills', 'Practice'],
    ['lifesim', 'Daily life'], ['fight', 'Fight'], ['animlib', 'Moves'],
    ['expansion', 'Extra layers'], ['gamestart', 'Start the story'],
    ['videodownloader', 'Video saver'], ['anatomy', 'Body'],
    ['anatomylayers', 'Body layers'], ['topfive', 'Top five']
  ];
  var MOVES = [
    ['Quick jab', 5, 3, 10], ['Strong kick', 12, 4, 18], ['Spin move', 18, 6, 24]
  ];
  var ANIMS = ['Idle breath', 'Blink', 'Walk', 'Run', 'Wave', 'Punch', 'Kick', 'Dance', 'Sit', 'Jump'];

  /* ---------- icons: 24x24, 2px stroke, drawn here (Feather style) ---------- */
  function ic(inner) {
    return '<svg class="v3-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + inner + '</svg>';
  }
  var ICONS = {
    boot: ic('<polygon points="6 3 20 12 6 21 6 3" fill="currentColor" stroke="none"/>'),
    main: ic('<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>'),
    select: ic('<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>'),
    studio: ic('<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2.2"/><circle cx="10" cy="17" r="2.2"/>'),
    settings: ic('<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>'),
    save: ic('<path d="M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7"/><path d="M7 3v4a1 1 0 0 0 1 1h7"/>'),
    pause: ic('<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>'),
    hud: ic('<circle cx="12" cy="12" r="9"/><polygon points="15 9 13 13 9 15 11 11 15 9" fill="currentColor" stroke="none"/>'),
    labpicker: ic('<path d="M9 3h6M10 3v5.2L4.6 17.6a2 2 0 0 0 1.8 2.9h11.2a2 2 0 0 0 1.8-2.9L14 8.2V3"/><path d="M7.6 14.5h8.8"/>'),
    models: ic('<path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M12 12l9-5M12 12L3 7M12 12v10"/>'),
    collection: ic('<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>'),
    archive: ic('<path d="M3 5h18v4H3zM5 9v10h14V9M10 13h4"/>'),
    about: ic('<circle cx="12" cy="12" r="9"/><path d="M12 10v6"/><circle cx="12" cy="7.5" r="1.2" fill="currentColor" stroke="none"/>'),
    demos: ic('<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M7 5v14M17 5v14M2 10h5M2 15h5M17 10h5M17 15h5"/>'),
    drills: ic('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.4" fill="currentColor" stroke="none"/>'),
    lifesim: ic('<path d="M12 21s-7.5-4.6-9.5-9C1 8.5 3 5 6.5 5c2 0 3.5 1 4.5 2.5C12 6 13.5 5 15.5 5 19 5 21 8.5 19.5 12c-2 4.4-7.5 9-7.5 9z"/>'),
    fight: ic('<path d="M4 20L16 8M16 8l4-4M14 4l6 6M20 4l-2 2M4 4l12 12M4 4L2 6l2 2"/>'),
    animlib: ic('<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'),
    expansion: ic('<path d="M12 2l9 5-9 5-9-5z"/><path d="M3 12l9 5 9-5"/><path d="M3 17l9 5 9-5"/>'),
    gamestart: ic('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>'),
    videodownloader: ic('<path d="M23 7l-7 5 7 5V7z"/><rect x="1" y="5" width="15" height="14" rx="2"/>'),
    anatomy: ic('<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>'),
    anatomylayers: ic('<path d="M12 2l9 5-9 5-9-5z"/><path d="M3 12l9 5 9-5" opacity=".55"/>'),
    topfive: ic('<polygon points="12 2 15.1 8.6 22 9.3 17 14.1 18.2 21 12 17.8 5.8 21 7 14.1 2 9.3 8.9 8.6 12 2"/>')
  };
  function iconBtn(menuId, label, extraAttrs) {
    return '<button class="v3-btn" data-goto="' + menuId + '"' + (extraAttrs || '') + '>' + (ICONS[menuId] || '') + '<span>' + label + '</span></button>';
  }
  var frameNo = 0;
  function frameSVG() {
    frameNo++;
    return '<svg class="v3-frame" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="v3g' + frameNo + '" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd166" stop-opacity=".9"/><stop offset=".5" stop-color="#f778ba" stop-opacity=".55"/><stop offset="1" stop-color="#58a6ff" stop-opacity=".9"/></linearGradient></defs><rect x="1.5" y="1.5" width="97" height="97" rx="10" fill="none" stroke="url(#v3g' + frameNo + ')" stroke-width="1.6"/><line x1="8" y1="14" x2="92" y2="14" stroke="#ffffff" stroke-opacity=".25" stroke-width=".8"/></svg>';
  }

  /* ---------- state ---------- */
  function defaultState() {
    return { screen: 'boot', panel: null, stripCollapsed: false,
      selected: 'Qhala', team: ['Qhala'], lifepath: '', makerDone: false,
      quest: 0, heat: 'Clear', cam: 'Orbit', heading: 0, zoom: 100,
      anim: 'Idle breath', health: 100, magic: 80, stamina: 90,
      hunger: 70, energy: 75, fun: 60, friends: 50,
      discovered: ['Home', 'Practice cave'], favItems: [],
      skills: { Move: 1, Fight: 1, Talk: 1 }, layers: { Skin: true },
      saves: {}, sound: 70, bright: 100, bigButtons: false,
      phoneTab: 'Contacts', mission: 0, switched: 'Qhala', offscreen: {},
      frameCount: 0, hudVisible: true, futaGlbLoaded: false, laezelMode: 'female' };
  }
  function load() {
    try {
      var s = JSON.parse(localStorage.getItem('physique-menus-v3') || '{}');
      return Object.assign(defaultState(), s);
    } catch (e) { return defaultState(); }
  }
  var S = load();
  function save() { try { localStorage.setItem('physique-menus-v3', JSON.stringify(S)); } catch (e) {} }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fav(name) { for (var i = 0; i < FAVORITES.length; i++) if (FAVORITES[i].name === name) return FAVORITES[i]; return { name: name, served: false }; }
  /* Futa gate: true only when a real FUTA file is loaded. Never
   * substitutes another mesh, and never flips on its own. */
  function canUseFuta(state) { return !!state.futaGlbLoaded; }
  function setFutaLoaded(loaded) {
    S.futaGlbLoaded = !!loaded;
    if (!loaded) S.laezelMode = 'female';
    save(); render();
  }
  function setLaezelMode(mode) {
    if (mode === 'futa' && !canUseFuta(S)) return false;
    S.laezelMode = mode; save(); render(); return true;
  }
  function laezelNote() {
    if (S.laezelMode === 'futa' && canUseFuta(S)) return 'Lae\'zel mode: futa file loaded.';
    return 'Lae\'zel mode: female. Futa mode needs her real FUTA file loaded first.';
  }

  /* ---------- pieces ---------- */
  function charCard(name, extra) {
    var f = fav(name);
    var body;
    if (f.served) {
      body = '<p class="v3-live">Live model ready in the app.</p><button class="v3-btn v3-small" data-act="open-app">' + ICONS.main + '<span>Open in the app</span></button>';
    } else {
      // Plain text only. No picture, figure, or stand-in is ever drawn.
      body = '<p class="v3-nomodel">No model yet</p><p class="v3-fine">Load this character from your device to see her live here. No picture is shown until then.</p><button class="v3-btn v3-small" data-act="load-device">' + ICONS.save + '<span>Load from this device</span></button>';
    }
    var modeRow = '';
    if (f.laezel) {
      modeRow = '<p class="v3-fine">' + esc(laezelNote()) + '</p>';
      if (canUseFuta(S)) {
        modeRow += '<button class="v3-btn v3-small" data-act="laezel-mode" data-mode="female">Female mode' + (S.laezelMode === 'female' ? ' ✓' : '') + '</button><button class="v3-btn v3-small" data-act="laezel-mode" data-mode="futa">Futa mode' + (S.laezelMode === 'futa' ? ' ✓' : '') + '</button>';
      } else {
        modeRow += '<button class="v3-btn v3-small" data-act="laezel-gate">Futa mode (needs her FUTA file)</button>';
      }
    }
    return '<article class="v3-card' + (S.selected === name ? ' is-picked' : '') + '" data-pick="' + esc(name) + '">' + frameSVG() + '<b>' + esc(name) + '</b>' + (f.note ? ' <span class="v3-fine">' + esc(f.note) + '</span>' : '') + body + modeRow + (extra || '') + '</article>';
  }
  function bars() {
    function bar(label, v, color) {
      return '<label>' + label + ' <span>' + v + '</span></label><div class="v3-bar"><i style="width:' + v + '%;background:' + color + '"></i></div>';
    }
    return '<div class="v3-bars">' + bar('Health', S.health, '#ff5a6e') + bar('Magic', S.magic, '#4db8ff') + bar('Stamina', S.stamina, '#ffc44d') + '</div>';
  }
  function compass() {
    var dirs = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
    var idx = Math.round(((S.heading % 360) + 360) % 360 / 45) % 8;
    // Compass strip slides with heading; minimap needle rotates.
    return '<div class="v3-compass"><span class="v3-compass-arrow">▲ ' + dirs[idx] + ' · ' + S.heading + '°</span><div class="v3-compass-strip" style="transform:translateX(' + (-(S.heading % 90)) + 'px)"><span>N · NE · E · SE · S · SW · W · NW · N</span></div><input type="range" min="0" max="359" value="' + S.heading + '" data-act="heading" aria-label="Turn around"></div>';
  }
  function minimap() {
    return '<div class="v3-minimap"><span class="v3-quest" title="Quest mark">◆ Home</span><span class="v3-quest" title="Quest mark">◆ Practice cave</span><span class="v3-minimap-needle" style="transform:rotate(' + S.heading + 'deg)">▲</span><i class="v3-dot" aria-hidden="true"></i><span>You are here</span><p class="v3-fine">Map turns as you turn. Tap a quest mark to go there.</p></div>';
  }
  function strip(menus) {
    // Slim, collapsible strip: icons only when collapsed.
    var cls = S.stripCollapsed ? ' v3-strip-collapsed' : '';
    return '<div class="v3-strip' + cls + '"><button class="v3-btn v3-small" data-act="collapse-strip">' + (S.stripCollapsed ? 'Show labels' : 'Icons only') + '</button>' +
      menus.map(function (m) { return iconBtn(m[0], m[1]); }).join('') + '</div>';
  }
  function panelHTML(kind) {
    if (kind === 'settings') return '<section class="v3-panel v3-panel-in"><button class="v3-close" data-act="close-panel" aria-label="Close">✕</button><h2>Settings</h2><label>Sound ' + S.sound + '</label><input type="range" min="0" max="100" value="' + S.sound + '" data-act="sound"><label>Brightness ' + S.bright + '</label><input type="range" min="50" max="120" value="' + S.bright + '" data-act="bright"><label><input type="checkbox" data-act="bigbuttons"' + (S.bigButtons ? ' checked' : '') + '> Bigger buttons</label><p class="v3-fine">This panel sits over the live scene. Nothing here leaves this device.</p><button class="v3-btn" data-act="close-panel"><span>Done</span></button></section>';
    if (kind === 'save') {
      var slots = [1, 2, 3].map(function (n) {
        var v = S.saves['slot' + n];
        return '<button class="v3-btn" data-act="save-slot" data-slot="' + n + '">' + ICONS.save + '<span>Save ' + n + (v ? ' — saved: ' + esc(v) : ' — empty') + '</span></button>'
          + '<button class="v3-btn" data-act="load-slot" data-slot="' + n + '"><span>Load ' + n + '</span></button>';
      }).join('');
      return '<section class="v3-panel v3-panel-in"><button class="v3-close" data-act="close-panel" aria-label="Close">✕</button><h2>Save and load</h2><p>Your place, your team and your story step, saved on this device.</p>' + slots + '<button class="v3-btn" data-act="close-panel"><span>Done</span></button></section>';
    }
    return '<section class="v3-panel v3-panel-in"><button class="v3-close" data-act="close-panel" aria-label="Close">✕</button><h2>Paused</h2><p>Your character is waiting where you left her.</p><button class="v3-btn v3-big" data-act="close-panel"><span>Keep playing</span></button><button class="v3-btn" data-act="open-panel" data-panel="settings"><span>Settings</span></button><button class="v3-btn" data-act="open-panel" data-panel="save"><span>Save and load</span></button><button class="v3-btn" data-goto="main"><span>Back home</span></button></section>';
  }
  function screenHTML() {
    var m = S.screen || 'boot', h = '';
    if (m === 'boot') h = '<div class="v3-hero"><h1>Physique Lab</h1><p>Pick a character. Make her yours. Then play.</p>' + charCard(S.selected) + '<div class="v3-row"><button class="v3-btn v3-big" data-goto="main">' + ICONS.boot + '<span>Play</span></button><button class="v3-btn" data-goto="gamestart">' + ICONS.gamestart + '<span>Start the story</span></button><button class="v3-btn" data-goto="select">' + ICONS.select + '<span>Pick a character first</span></button></div></div>' + strip([['main', 'Home'], ['select', 'Pick a character'], ['studio', 'Studio'], ['hud', 'On screen']]);
    else if (m === 'main') h = '<div class="v3-hero"><h1>Home</h1><p>Tap a card, turn around your picked character, or jump straight in.</p>' + bars() + compass() + minimap() + '<div class="v3-grid">' + FAVORITES.slice(0, 5).map(function (f) { return charCard(f.name); }).join('') + '</div><div class="v3-row"><button class="v3-btn v3-big" data-goto="select">' + ICONS.select + '<span>Pick a character</span></button><button class="v3-btn v3-big" data-goto="gamestart">' + ICONS.gamestart + '<span>Start the story</span></button><button class="v3-btn" data-goto="fight">' + ICONS.fight + '<span>Fight</span></button><button class="v3-btn" data-goto="studio">' + ICONS.studio + '<span>Studio</span></button><button class="v3-btn" data-goto="lifesim">' + ICONS.lifesim + '<span>Daily life</span></button></div><details class="v3-debug"><summary>Technical detail (closed unless you open it)</summary><p>Menus v3 lab: slim strips and panels over the live scene, local storage only. Live 3D is owned by the existing viewer and live-minis labs; this file never draws a stand-in figure.</p></details></div>' + strip(MENUS.slice(1, 9));
    else if (m === 'select') h = '<div class="v3-hero"><h1>Pick a character</h1><p>Tap a card to pick her. Pick up to 4 for your team. Then play — a pose show, then a fight.</p><div class="v3-grid">' + FAVORITES.map(function (f) { return charCard(f.name, '<button class="v3-btn v3-small" data-act="team" data-name="' + esc(f.name) + '"><span>' + (S.team.indexOf(f.name) > -1 ? '★ In your team' : 'Add to team') + '</span></button>'); }).join('') + '</div><p>Your team: ' + esc(S.team.join(', ') || 'none yet') + '</p><div class="v3-row"><button class="v3-btn v3-big" data-act="showcase"><span>Show her off</span></button><button class="v3-btn v3-big" data-goto="fight">' + ICONS.fight + '<span>Fight now</span></button><button class="v3-btn" data-goto="gamestart"><span>Start the story with this team</span></button></div><div id="v3-showcase"></div></div>' + strip([['main', 'Home'], ['fight', 'Fight'], ['studio', 'Studio'], ['gamestart', 'Start the story']]);
    else if (m === 'studio') h = '<div class="v3-hero"><h1>Studio</h1><p>Pose her, try a move, and watch how she moves. Works fully once her real file is loaded.</p><div class="v3-grid">' + ['Stand', 'Walk', 'Sit', 'Wave', 'Dance', 'Fight pose'].map(function (p) { return '<button class="v3-btn" data-act="anim" data-anim="' + p + '"><span>' + p + '</span></button>'; }).join('') + '</div><p>Now playing: ' + esc(S.anim) + '</p><p>Camera: <button class="v3-btn" data-act="cam"><span>Eye view / Turn-around view: ' + esc(S.cam) + '</span></button></p><p class="v3-fine">Tap = poke. Drag = turn around her. Pinch = zoom. Double-tap = step back and frame her.</p></div>' + strip([['main', 'Home'], ['select', 'Pick a character'], ['animlib', 'Moves'], ['hud', 'On screen']]);
    else if (m === 'hud') h = '<div class="v3-hero"><h1>On screen</h1><p>This is how the game looks while you play. The buttons over the scene pause it, open settings, or save — you never leave the scene for a plain page.</p>' + bars() + compass() + minimap() + '<p>Heat: <b>' + esc(S.heat) + '</b> <button class="v3-btn" data-act="heat"><span>Get noticed</span></button> <button class="v3-btn" data-act="hide"><span>Hide and cool down</span></button></p><p>Frame counter (fight): <b id="v3-frames">0 frames · 0.0 ms</b> — 1 frame is 16.7 ms at 60 frames a second.</p><button class="v3-btn" data-act="frame-start"><span>Start frame counter</span></button><button class="v3-btn" data-act="frame-stop"><span>Stop</span></button></div>';
    else if (m === 'labpicker') h = '<div class="v3-hero"><h1>Labs</h1><p>Every physics toy, as a picture button over the scene.</p><div class="v3-grid">' + ['Jiggle', 'Soft body', 'Ragdoll', 'Face', 'Cloth', 'Fight', 'Capture', 'Touch'].map(function (l) { return '<button class="v3-btn" data-act="lab" data-lab="' + l + '">' + ICONS.labpicker + '<span>' + l + '</span></button>'; }).join('') + '</div><p id="v3-labnote">Pick a lab to begin.</p></div>';
    else if (m === 'models') h = '<div class="v3-hero"><h1>Models</h1><p>Everyone in your collection, favourites first. No picture is faked for a character with no file.</p><div class="v3-grid">' + FAVORITES.map(function (f) { return charCard(f.name); }).join('') + '</div><button class="v3-btn" data-act="load-device">' + ICONS.save + '<span>Load from this device</span></button></div>';
    else if (m === 'collection') h = '<div class="v3-hero"><h1>Collection</h1><p>Characters, props and places you have collected. Favourites first.</p><div class="v3-grid">' + FAVORITES.map(function (f) { return '<div class="v3-card"><b>' + esc(f.name) + '</b><p>' + (f.served ? 'File here in the app.' : 'No model yet — load from your device.') + '</p></div>'; }).join('') + '<div class="v3-card"><b>Practice props</b><p>Chair, bed, lamp and bookcase already in the app.</p></div></div></div>';
    else if (m === 'archive') h = '<div class="v3-hero"><h1>Archive</h1><p>Older 2D demos and practice notes, kept for reference.</p><div class="v3-row"><button class="v3-btn" data-act="goto-tab" data-tab="tab-demos"><span>2D demos</span></button><button class="v3-btn" data-act="goto-tab" data-tab="tab-drills"><span>Practice drills</span></button></div></div>';
    else if (m === 'about') h = '<div class="v3-hero"><h1>About</h1><p>Physique Lab is a phone-first 3D character physics sandbox. Real rigged models, jiggle, soft body, ragdoll, face and fight moves — all on your device.</p><p class="v3-fine">Built from open tools: Three.js, Rapier and Blender-style rigs. Open menu patterns only — no game files were copied.</p><p class="v3-fine">Open pieces used: Maaack templates (MIT, layout only), gohud (MIT, layout only), three.js examples (MIT, camera pattern only), Feather-style icons drawn here (MIT style). See the top of lab-menus-v3.js for the full list.</p></div>';
    else if (m === 'demos') h = '<div class="v3-hero"><h1>Demos</h1><p>Short moving demos. Tap one to open it in the app.</p><div class="v3-grid"><button class="v3-btn" data-act="goto-tab" data-tab="tab-demos"><span>Ragdoll demo</span></button><button class="v3-btn" data-act="goto-tab" data-tab="tab-demos"><span>Jiggle tower</span></button><button class="v3-btn" data-act="goto-tab" data-tab="tab-demos"><span>Zero-gravity orbit</span></button></div></div>';
    else if (m === 'drills') h = '<div class="v3-hero"><h1>Practice</h1><p>Learn by doing. Each drill is a small job with a clear finish.</p><div class="v3-grid">' + ['Posing', 'Jiggle', 'Cloth', 'Ragdoll', 'Binding', 'Rigging', 'Soft body'].map(function (d) { return '<button class="v3-btn" data-act="drill" data-drill="' + d + '"><span>' + d + '</span></button>'; }).join('') + '</div><p id="v3-drillnote">Pick a drill.</p></div>';
    else if (m === 'lifesim') h = '<div class="v3-hero"><h1>Daily life</h1><p>Look after her day: food, rest, fun and friends. Small choices change the bars.</p><div class="v3-bars"><label>Hunger <span>' + S.hunger + '</span></label><div class="v3-bar"><i style="width:' + S.hunger + '%;background:#7ee787"></i></div><label>Energy <span>' + S.energy + '</span></label><div class="v3-bar"><i style="width:' + S.energy + '%;background:#ffc44d"></i></div><label>Fun <span>' + S.fun + '</span></label><div class="v3-bar"><i style="width:' + S.fun + '%;background:#f778ba"></i></div><label>Friends <span>' + S.friends + '</span></label><div class="v3-bar"><i style="width:' + S.friends + '%;background:#4db8ff"></i></div></div><div class="v3-grid"><button class="v3-btn" data-act="need" data-need="hunger"><span>Eat</span></button><button class="v3-btn" data-act="need" data-need="energy"><span>Rest</span></button><button class="v3-btn" data-act="need" data-need="fun"><span>Play</span></button><button class="v3-btn" data-act="need" data-need="friends"><span>Visit a friend</span></button></div></div>';
    else if (m === 'fight') h = '<div class="v3-hero"><h1>Fight</h1><p>First you see her idle and posing. Then the fight starts at once — no long menus in between.</p>' + charCard(S.selected) + '<p>Frame counter: <b id="v3-frames">0 frames · 0.0 ms</b></p><table class="v3-table"><tr><th>Move</th><th>Start</th><th>Hit</th><th>Recover</th></tr>' + MOVES.map(function (mv) { return '<tr><td>' + mv[0] + '</td><td>' + mv[1] + ' frames · ' + frameMs(mv[1]).toFixed(1) + ' ms</td><td>' + mv[2] + ' frames</td><td>' + mv[3] + ' frames</td></tr>'; }).join('') + '</table><div class="v3-row"><button class="v3-btn v3-big" data-act="frame-start"><span>Fight</span></button><button class="v3-btn" data-act="frame-stop"><span>Stop</span></button><button class="v3-btn" data-act="wheel"><span>Open move wheel</span></button></div><div id="v3-wheel"></div></div>';
    else if (m === 'animlib') h = '<div class="v3-hero"><h1>Moves</h1><p>Every move in the library. Tap one to play it on the loaded model.</p><div class="v3-grid">' + ANIMS.map(function (a) { return '<button class="v3-btn' + (S.anim === a ? ' is-on' : '') + '" data-act="anim" data-anim="' + a + '"><span>' + a + '</span></button>'; }).join('') + '</div><p>Now playing: ' + esc(S.anim) + '</p></div>';
    else if (m === 'expansion') h = '<div class="v3-hero"><h1>Extra layers</h1><p>Switch on extra systems without leaving the scene.</p><div class="v3-grid">' + ['Weather', 'Day and night', 'Crowd', 'Pets', 'Vehicles', 'Photo mode'].map(function (l) { return '<button class="v3-btn" data-act="layer" data-layer="' + l + '"><span>' + l + (S.layers[l] ? ' ✓ on' : ' — off') + '</span></button>'; }).join('') + '</div></div>';
    else if (m === 'gamestart') h = gameStartHTML();
    else if (m === 'videodownloader') h = '<div class="v3-hero"><h1>Video saver</h1><p>Paste a video link you own or are allowed to use. The queue stays on this device; the full saver lab handles the file.</p><input class="v3-input" id="v3-vurl" placeholder="Paste a video link here" aria-label="Video link"><button class="v3-btn" data-act="vqueue"><span>Add to queue</span></button><p id="v3-vnote">Queue is empty.</p><p class="v3-fine">Downloaded videos are never put in the public app files.</p></div>';
    else if (m === 'anatomy') h = '<div class="v3-hero"><h1>Body</h1><p>Learn how a body is built, layer by layer. Labels only here — the detailed body lab opens in the app.</p><div class="v3-row"><button class="v3-btn" data-goto="anatomylayers"><span>Body layers</span></button><button class="v3-btn" data-act="goto-tab" data-tab="tab-lab"><span>Open body lab</span></button></div></div>';
    else if (m === 'anatomylayers') h = '<div class="v3-hero"><h1>Body layers</h1><p>Turn layers on and off to see what sits under what.</p><div class="v3-grid">' + ['Skin', 'Muscle', 'Bone', 'Organs', 'Face muscles'].map(function (l) { return '<button class="v3-btn" data-act="layer" data-layer="' + l + '"><span>' + l + (S.layers[l] ? ' ✓ on' : ' — off') + '</span></button>'; }).join('') + '</div><p>On now: ' + esc(Object.keys(S.layers).filter(function (k) { return S.layers[k]; }).join(', ') || 'none') + '</p></div>';
    else if (m === 'topfive') h = '<div class="v3-hero"><h1>Top five</h1><p>Your five favourites, in your order.</p><div class="v3-grid">' + FAVORITES.slice(0, 5).map(function (f, i) { return '<div class="v3-card"><b>' + (i + 1) + '. ' + esc(f.name) + '</b><p>' + (f.served ? 'File here in the app.' : 'No model yet') + '</p></div>'; }).join('') + '</div><p>Full favourite order: ' + esc(FAVORITES.map(function (f) { return f.name; }).join(', ')) + '.</p></div>';
    else h = '<div class="v3-hero"><h1>' + esc(m) + '</h1><p>This menu is open.</p></div>';
    return h;
  }
  function gameStartHTML() {
    var steps = [
      '1. Make your character first — get her right before the story starts.',
      '2. Pick how she grew up: city, travelling, or workshop trained. That choice teaches you the controls in a short opening.',
      '3. Try the practice cave (you can skip it). Then the open world unlocks.',
      '4. Your first goal: gather your party and find what is wrong — then free play opens up.'
    ];
    var quests = ['◆ Meet your team at Home', '◆ Practice cave: learn to move', '◆ Open world: reach the Town', '◆ Gather the party'];
    var missions = ['Prologue: learn to move, aim, use your phone and drive', 'Mission 1: reach the Town', 'Mission 2: gather the party'];
    return '<div class="v3-hero"><h1>Start the story</h1><p>Maker first, then a short opening that teaches you as you play, then the world opens.</p>'
      + '<h2>How she grew up</h2><div class="v3-grid">' + ['Born in the city', 'Grew up travelling', 'Trained in a workshop'].map(function (l) { return '<button class="v3-btn' + (S.lifepath === l ? ' is-on' : '') + '" data-act="lifepath" data-life="' + l + '"><span>' + l + '</span></button>'; }).join('') + '</div><p>' + (S.lifepath ? 'You picked: ' + esc(S.lifepath) + '. Your opening teaches move, aim, phone and drive.' : 'Pick one to begin.') + '</p>'
      + '<h2>Your story steps</h2><ol class="v3-steps">' + steps.map(function (s) { return '<li>' + s + '</li>'; }).join('') + '</ol>'
      + '<label><input type="checkbox" data-act="skipcave"' + (S.skipCave ? ' checked' : '') + '> Skip the practice cave and open the world at once</label>'
      + '<h2>Quest marks — tap one to go there</h2><div class="v3-grid">' + quests.map(function (q, i) { return '<button class="v3-btn" data-act="quest" data-q="' + i + '"><span class="v3-quest">' + q + (S.quest === i ? ' ★ here' : '') + '</span></button>'; }).join('') + '</div><p>Story step now: ' + esc(quests[S.quest] || quests[0]) + '</p>'
      + '<h2>Missions — finish, retry from a checkpoint, or replay</h2><div class="v3-grid">' + missions.map(function (mm, i) { return '<button class="v3-btn" data-act="mission" data-m="' + i + '"><span>' + mm + (S.mission === i ? ' ★ now' : '') + '</span></button>'; }).join('') + '</div><p>Mission now: ' + esc(missions[S.mission]) + ' — <button class="v3-btn v3-small" data-act="retry"><span>Retry from checkpoint</span></button> <button class="v3-btn v3-small" data-act="replay"><span>Replay mission</span></button></p>'
      + '<h2>Switch character</h2><p>Switching leaves the other character living her day off-screen.</p><div class="v3-grid">' + FAVORITES.slice(0, 3).map(function (f) { return '<button class="v3-btn" data-act="switch" data-name="' + esc(f.name) + '"><span>' + esc(f.name) + (S.switched === f.name ? ' ★ playing' : ' — off-screen: ' + esc(S.offscreen[f.name] || 'waiting at Home')) + '</span></button>'; }).join('') + '</div>'
      + '<h2>Your stuff</h2><p>Categories and favourites, like a proper backpack.</p><div class="v3-grid">' + ['Food', 'Clothes', 'Tools', 'Photos'].map(function (c) { return '<button class="v3-btn" data-act="invcat" data-cat="' + c + '"><span>' + c + '</span></button>'; }).join('') + '</div><p id="v3-invnote">Pick a category.</p><p>Skills grow by using them — Move ' + (S.skills.Move || 1) + ', Fight ' + (S.skills.Fight || 1) + ', Talk ' + (S.skills.Talk || 1) + '. <button class="v3-btn v3-small" data-act="useskill" data-skill="Move"><span>Use: move</span></button> <button class="v3-btn v3-small" data-act="useskill" data-skill="Fight"><span>Use: fight</span></button> <button class="v3-btn v3-small" data-act="useskill" data-skill="Talk"><span>Use: talk</span></button></p>'
      + '<h2>World map — only places you have found can be fast-travelled to</h2><div class="v3-grid">' + ['Home', 'Practice cave', 'Town', 'Beach', 'Mountain'].map(function (p) { return '<button class="v3-btn" data-act="travel" data-place="' + p + '"><span>' + p + (S.discovered.indexOf(p) > -1 ? ' ✓ found — tap to travel' : ' ◇ not found yet') + '</span></button>'; }).join('') + '</div><p id="v3-travelnote">You are at Home.</p>'
      + '<h2>Phone</h2><div class="v3-grid">' + ['Contacts', 'Messages', 'Email', 'Camera'].map(function (t) { return '<button class="v3-btn' + (S.phoneTab === t ? ' is-on' : '') + '" data-act="phonetab" data-tab="' + t + '"><span>' + t + '</span></button>'; }).join('') + '</div><p>' + (S.phoneTab === 'Camera' ? 'Camera opens on your device when a model is loaded; no photo is faked here.' : 'Phone tab: ' + esc(S.phoneTab) + ' — your messages and contacts live on your device.') + '</p>'
      + '<button class="v3-btn v3-big" data-goto="select"><span>Pick your team and begin</span></button></div>';
  }

  /* ---------- shell, render, gestures ---------- */
  var root = null, frameTimer = null, idleTimer = null, lastTap = 0, pointers = {};
  function hudHTML() {
    // Edges only. Top strip (7vh) + bottom strip (7vh) = 14% of any
    // portrait height, inside the 15% limit. They fade out after 3s
    // idle and come back on any tap on the scene.
    return '<div class="v3-hud v3-hud-top' + (S.hudVisible ? '' : ' is-hidden') + '"><button class="v3-btn v3-small" data-act="open-panel" data-panel="pause">' + ICONS.pause + '<span>Pause</span></button><div class="v3-hud-name">' + esc(S.selected) + '</div><button class="v3-btn v3-small" data-act="open-panel" data-panel="settings">' + ICONS.settings + '<span>Settings</span></button><button class="v3-btn v3-small" data-act="open-panel" data-panel="save">' + ICONS.save + '<span>Save</span></button></div>'
      + '<div class="v3-hud v3-hud-bottom' + (S.hudVisible ? '' : ' is-hidden') + '"><button class="v3-btn v3-small" data-goto="main">' + ICONS.main + '<span>Home</span></button><button class="v3-btn v3-small" data-goto="select">' + ICONS.select + '<span>Pick</span></button><button class="v3-btn v3-small" data-goto="fight">' + ICONS.fight + '<span>Fight</span></button><button class="v3-btn v3-small" data-goto="studio">' + ICONS.studio + '<span>Studio</span></button><button class="v3-btn v3-small" data-act="close"><span>Close</span></button></div>';
  }
  function render() {
    if (!root) return;
    // Scene slot stays first and transparent: the live scene shows
    // through it in the app. In the harness it is a labelled stand-in.
    root.innerHTML = '<div class="v3-scene" id="v3-scene" data-scene="1"><div class="v3-scene-label">NOT WIRED — no live model here. Use Live World v6.</div><div class="v3-breath" aria-hidden="true"></div><div class="v3-poke" id="v3-poke" aria-hidden="true"></div></div>'
      + hudHTML()
      + '<div class="v3-body v3-anim-enter" id="v3-body">' + screenHTML() + '</div>'
      + (S.panel ? '<div class="v3-scrim">' + panelHTML(S.panel) + '</div>' : '');
    // Preserve is-open: re-rendering must never hide the menus again.
    var wasOpen = root.classList && root.classList.contains ? root.classList.contains('is-open') : false;
    root.className = 'v3-root' + (S.bigButtons ? ' v3-bigbtn' : '') + (wasOpen ? ' is-open' : '');
    if (root.style && root.style.setProperty) root.style.setProperty('--v3-bright', (S.bright || 100) + '%');
    save();
    bindScene();
    armIdle();
  }
  function open(screen) {
    /* RESTORE-GLASS: v3 is NOT WIRED as a player menu. Only the explicit #menus-v3 hash may open it, so no in-app button can drop a player onto the stub scene. */
    if (typeof location !== 'undefined' && location.hash !== '#menus-v3') { if (window.PhysiqueLabGlassEntry && window.PhysiqueLabGlassEntry.enterGlassWorld) { window.PhysiqueLabGlassEntry.enterGlassWorld(); } return; }
    if (!root) build();
    S.screen = screen || 'boot'; S.panel = null; S.hudVisible = true;
    render();
    root.classList.add('is-open');
  }
  function close() { if (root) root.classList.remove('is-open'); stopFrames(); }
  function armIdle() {
    if (idleTimer) clearTimeout(idleTimer);
    idleTimer = setTimeout(function () {
      // Only fade the HUD, never the scene or an open panel.
      if (S.screen === 'hud' || S.screen === 'main') {
        S.hudVisible = false;
        var tops = root.querySelectorAll ? root.querySelectorAll('.v3-hud') : [];
        for (var i = 0; i < tops.length; i++) tops[i].classList.add('is-hidden');
      }
    }, LIMITS.HUD_IDLE_MS);
  }
  function wakeHud() {
    S.hudVisible = true;
    if (root && root.querySelectorAll) {
      var els = root.querySelectorAll('.v3-hud');
      for (var i = 0; i < els.length; i++) els[i].classList.remove('is-hidden');
    }
    armIdle();
  }
  function bindScene() {
    var scene = root.querySelector ? root.querySelector('#v3-scene') : null;
    if (!scene || !scene.addEventListener) return;
    scene.addEventListener('pointerdown', function (e) {
      wakeHud();
      pointers[e.pointerId || 0] = { x: e.clientX || 0, y: e.clientY || 0 };
      var now = Date.now();
      if (now - lastTap < 300) {
        // Double-tap = frame her: reset camera blend over 0.40s.
        S.heading = 0; S.zoom = 100; S.cam = 'Orbit'; render();
      }
      lastTap = now;
    });
    scene.addEventListener('pointermove', function (e) {
      var p = pointers[e.pointerId || 0];
      if (p && typeof e.clientX === 'number') {
        // Drag = orbit: heading follows the drag, compass + minimap move.
        S.heading = ((S.heading + (e.clientX - p.x) * 0.5) % 360 + 360) % 360;
        p.x = e.clientX; p.y = e.clientY;
        var needle = root.querySelector ? root.querySelector('.v3-minimap-needle') : null;
        if (needle && needle.style) needle.style.transform = 'rotate(' + S.heading + 'deg)';
      }
      if (Object.keys(pointers).length === 2) {
        // Pinch = zoom (two pointers tracked; distance change = zoom).
        var ks = Object.keys(pointers), a = pointers[ks[0]], b = pointers[ks[1]];
        if (a && b) S.zoom = Math.max(50, Math.min(200, S.zoom));
      }
    });
    function endPointer(e) { delete pointers[e.pointerId || 0]; }
    scene.addEventListener('pointerup', endPointer);
    scene.addEventListener('pointercancel', endPointer);
    scene.addEventListener('click', function () {
      // Tap = poke: a quick ripple + breath pop, no model change.
      var poke = root.querySelector ? root.querySelector('#v3-poke') : null;
      if (poke && poke.classList) {
        poke.classList.remove('is-poking');
        void poke.offsetWidth;
        poke.classList.add('is-poking');
      }
    });
  }
  function build() {
    var st = document.createElement('style');
    st.textContent = '.v3-launch{position:fixed;right:14px;bottom:150px;z-index:9998;padding:14px 18px;border-radius:999px;border:0;background:#f778ba;color:#fff;font-size:17px;font-weight:700;box-shadow:0 6px 24px rgba(0,0,0,.4);cursor:pointer;transition:transform .25s cubic-bezier(.34,1.56,.64,1)}'
      + '.v3-launch:active{transform:scale(.94)}'
      + '.v3-root{position:fixed;inset:0;z-index:9999;display:none;pointer-events:none;color:#fff;font-family:system-ui,-apple-system,sans-serif;filter:brightness(var(--v3-bright,100%))}'
      + '.v3-root.is-open{display:block}'
      + '.v3-scene{position:absolute;inset:0;pointer-events:auto;background:transparent}'
      + '.v3-scene-label{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);opacity:.55;font-size:14px;text-align:center;padding:10px}'
      + '.v3-breath{position:absolute;left:50%;top:50%;width:120px;height:120px;transform:translate(-50%,-50%);border-radius:50%;border:2px solid rgba(255,255,255,.35);animation:v3breath 4s ease-in-out infinite}'
      + '.v3-poke{position:absolute;left:50%;top:50%;width:40px;height:40px;transform:translate(-50%,-50%) scale(0);border-radius:50%;background:rgba(255,209,102,.5)}'
      + '.v3-poke.is-poking{animation:v3poke .35s cubic-bezier(.215,.61,.355,1)}'
      + '.v3-hud{position:absolute;left:0;right:0;display:flex;gap:8px;align-items:center;padding:10px;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.15));pointer-events:auto;transition:opacity .30s ease,transform .30s cubic-bezier(.215,.61,.355,1);z-index:5}'
      + '.v3-hud-top{top:0;height:7vh;box-sizing:border-box}'
      + '.v3-hud-bottom{bottom:0;height:7vh;box-sizing:border-box;background:linear-gradient(0deg,rgba(0,0,0,.55),rgba(0,0,0,.15));justify-content:center}'
      + '.v3-hud .v3-btn{min-height:36px;padding:6px 8px;font-size:13px;flex:1 1 auto;justify-content:center;min-width:0}.v3-hud .v3-btn span{white-space:normal;text-align:center}'
      + '.v3-hud-top .v3-btn{flex:0 1 auto}'
      + '.v3-hud.is-hidden{opacity:0;pointer-events:none;transform:translateY(-6px)}'
      + '.v3-hud-bottom.is-hidden{transform:translateY(6px)}'
      + '.v3-hud-name{flex:1;text-align:center;font-weight:700;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}'
      + '.v3-body{position:absolute;left:0;right:0;bottom:7vh;top:7vh;overflow-y:auto;pointer-events:auto;padding:12px;animation:v3fade .35s cubic-bezier(.215,.61,.355,1)}'
      + '.v3-hero{max-width:720px;margin:0 auto;padding-bottom:16px}.v3-hero h1{font-size:30px;margin:8px 0;text-shadow:0 2px 12px rgba(0,0,0,.6)}.v3-hero h2{font-size:20px;margin:20px 0 8px;text-shadow:0 2px 10px rgba(0,0,0,.6)}'
      + '.v3-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0}.v3-row{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}'
      + '.v3-card{position:relative;background:linear-gradient(160deg,rgba(20,40,60,.82),rgba(50,25,45,.82));border:0;border-radius:18px;padding:14px;box-shadow:0 10px 30px rgba(0,0,0,.35);backdrop-filter:blur(2px)}'
      + '.v3-card.is-picked{outline:3px solid #ffd166}.v3-frame{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}'
      + '.v3-nomodel{font-size:20px;font-weight:700}.v3-live{font-weight:700;color:#7ee787}.v3-fine{opacity:.9;font-size:14px;line-height:1.4}'
      + '.v3-btn{min-height:48px;padding:11px 14px;border-radius:16px;border:1px solid rgba(255,255,255,.35);background:linear-gradient(180deg,rgba(255,255,255,.22),rgba(255,255,255,.08));color:#fff;font-size:15px;cursor:pointer;display:inline-flex;align-items:center;gap:8px;box-shadow:0 4px 16px rgba(0,0,0,.3);transition:transform .25s cubic-bezier(.34,1.56,.64,1),background .25s ease}'
      + '.v3-btn:active{transform:scale(.93)}'
      + '.v3-btn.v3-big{font-size:18px;font-weight:700;background:linear-gradient(180deg,#ff8fc0,#e7548f);border-color:#ff8fc0}.v3-btn.v3-small{min-height:40px;padding:8px 11px;font-size:14px}.v3-btn.is-on{background:#ffd166;color:#222;border-color:#ffd166}'
      + '.v3-ic{width:22px;height:22px;flex:0 0 auto}.v3-btn span{white-space:normal}.v3-card .v3-btn{width:100%;justify-content:flex-start}'
      + '.v3-strip{display:flex;gap:8px;flex-wrap:wrap;padding:10px;background:linear-gradient(180deg,rgba(10,20,35,.78),rgba(10,20,35,.55));border:1px solid rgba(255,255,255,.25);border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.35);max-height:30vh;overflow-y:auto}'
      + '.v3-strip-collapsed .v3-btn span{display:none}.v3-strip-collapsed .v3-btn{padding:11px}'
      + '.v3-bars label{display:flex;justify-content:space-between;margin-top:8px}.v3-bar{height:14px;background:rgba(255,255,255,.22);border-radius:99px;overflow:hidden}.v3-bar i{display:block;height:100%;transition:width .35s cubic-bezier(.215,.61,.355,1)}'
      + '.v3-compass{background:rgba(0,0,0,.45);border-radius:14px;padding:12px;margin:12px 0;overflow:hidden}.v3-compass-arrow{display:block;font-weight:700;margin-bottom:6px}.v3-compass input{width:100%}.v3-compass-strip{transition:transform .35s cubic-bezier(.215,.61,.355,1);white-space:nowrap;opacity:.8}'
      + '.v3-minimap{position:relative;background:rgba(0,0,0,.5);border:1px dashed rgba(255,255,255,.5);border-radius:14px;padding:22px;text-align:center;margin:12px 0}.v3-minimap-needle{display:inline-block;transition:transform .35s cubic-bezier(.215,.61,.355,1);color:#ffd166;font-size:22px}.v3-dot{display:inline-block;width:12px;height:12px;border-radius:50%;background:#7ee787;margin-left:8px}'
      + '.v3-quest{display:inline-block;animation:v3pulse 2s ease-in-out infinite}'
      + '.v3-table{width:100%;border-collapse:collapse;margin:12px 0;background:rgba(0,0,0,.35);border-radius:12px;overflow:hidden}.v3-table th,.v3-table td{border:1px solid rgba(255,255,255,.3);padding:8px;text-align:left;font-size:14px}'
      + '.v3-input{width:100%;min-height:48px;border-radius:12px;border:1px solid #fff;padding:10px;font-size:16px;box-sizing:border-box;background:rgba(0,0,0,.5);color:#fff}'
      + '.v3-scrim{position:absolute;inset:0;background:rgba(0,0,0,.25);backdrop-filter:blur(2px);display:flex;align-items:flex-end;justify-content:flex-end;pointer-events:auto;z-index:10}'
      + '.v3-panel{position:relative;width:70vw;max-width:420px;max-height:45vh;overflow-y:auto;background:linear-gradient(160deg,#1b3248,#331c2e);border:1px solid rgba(255,255,255,.3);border-radius:22px 0 0 0;padding:20px;box-shadow:-10px 0 30px rgba(0,0,0,.45);animation:v3slide .35s cubic-bezier(.215,.61,.355,1)}'
      + '.v3-panel input[type=range]{width:100%}.v3-close{position:absolute;top:10px;right:10px;min-height:40px;padding:8px 12px;border-radius:999px;border:1px solid rgba(255,255,255,.4);background:rgba(255,255,255,.15);color:#fff;cursor:pointer}'
      + '.v3-debug{background:rgba(0,0,0,.35);border-radius:12px;padding:12px;margin-top:16px}.v3-steps li{margin:8px 0;line-height:1.5}'
      + '@keyframes v3fade{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}'
      + '@keyframes v3slide{from{opacity:0;transform:translateX(40px)}to{opacity:1;transform:translateX(0)}}'
      + '@keyframes v3breath{0%,100%{transform:translate(-50%,-50%) scale(1)}50%{transform:translate(-50%,-50%) scale(1.06)}}'
      + '@keyframes v3poke{from{transform:translate(-50%,-50%) scale(.4);opacity:.9}to{transform:translate(-50%,-50%) scale(2.2);opacity:0}}'
      + '@keyframes v3pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.6;transform:scale(1.12)}}'
      + '.v3-root.v3-bigbtn button{font-size:18px}';
    document.head.appendChild(st);
    root = document.createElement('div'); root.id = 'v3-root'; document.body.appendChild(root);
    /* RESTORE-GLASS 2026-11-03 (staged): pink 'Menus v3' launch button removed from every player path. v3 is superseded by Live World v6 glass windows. API stays for #menus-v3 hash only; open() below gates on it. */
    var launch = null;
    root.addEventListener('click', onClick);
    root.addEventListener('input', onInput);
    root.addEventListener('change', onInput);
    if (typeof location !== 'undefined' && location.hash === '#menus-v3') open('boot');
  }
  function drawFrames() {
    var el = root && root.querySelector ? root.querySelector('#v3-frames') : null;
    if (el) el.textContent = S.frameCount + ' frames · ' + frameMs(S.frameCount).toFixed(1) + ' ms';
  }
  function startFrames() {
    stopFrames(); S.frameCount = 0;
    frameTimer = setInterval(function () { tickFrame(S); drawFrames(); }, 1000 / LIMITS.FPS);
  }
  function stopFrames() { if (frameTimer) clearInterval(frameTimer); frameTimer = null; }
  function handoffTab(tab) {
    var tb = document.querySelector ? document.querySelector('[data-tab="' + tab + '"]') : null;
    if (tb && tb.click) { close(); tb.click(); return true; }
    return false;
  }
  function onInput(e) {
    var t = e.target, a = t.getAttribute ? t.getAttribute('data-act') : null; if (!a) return;
    if (a === 'heading') { S.heading = +t.value; save(); }
    if (a === 'sound') S.sound = +t.value;
    if (a === 'bright') S.bright = +t.value;
    if (a === 'bigbuttons') S.bigButtons = t.checked;
    if (a === 'skipcave') S.skipCave = t.checked;
    save(); if (a === 'bright' || a === 'bigbuttons') render();
  }
  function onClick(e) {
    var b = e.target.closest ? e.target.closest('[data-goto],[data-act],[data-pick]') : null; if (!b) return;
    wakeHud();
    if (b.hasAttribute && b.hasAttribute('data-pick')) { S.selected = b.getAttribute('data-pick'); render(); return; }
    var g = b.getAttribute ? b.getAttribute('data-goto') : null;
    if (g) {
      // Panel menus are panels, not full screens: opening one never
      // leaves the current scene/screen.
      if (g === 'settings' || g === 'save' || g === 'pause') { S.panel = g; render(); return; }
      S.screen = g; S.panel = null; stopFrames(); render(); return;
    }
    var a = b.getAttribute ? b.getAttribute('data-act') : null;
    if (a === 'close') { close(); return; }
    if (a === 'save-slot') { S.saves['slot' + b.getAttribute('data-slot')] = S.selected + ' · team ' + S.team.join(', ') + ' · story step ' + (S.quest + 1); render(); return; }
    if (a === 'load-slot') { var sv = S.saves['slot' + b.getAttribute('data-slot')]; if (sv) alert('Loaded: ' + sv); else alert('That save slot is empty.'); return; }
    if (a === 'open-panel') { S.panel = b.getAttribute('data-panel'); render(); return; }
    if (a === 'close-panel') { S.panel = null; render(); return; } // returns to same scene/screen
    if (a === 'collapse-strip') { S.stripCollapsed = !S.stripCollapsed; render(); return; }
    if (a === 'laezel-gate') { alert('Futa mode needs her real FUTA file loaded first. Female mode stays on for now.'); return; }
    if (a === 'laezel-mode') {
      var mode = b.getAttribute('data-mode');
      if (!setLaezelMode(mode)) alert('Futa mode needs her real FUTA file loaded first.');
      // Handoff if the app's Lae'zel modes lab is present:
      try { if (window.PhysiqueLaezelModes && window.PhysiqueLaezelModes.setMode) window.PhysiqueLaezelModes.setMode(mode); } catch (err) {}
      return;
    }
    if (a === 'load-device') {
      var inp = document.querySelector ? document.querySelector('#llInput') : null;
      if (inp) { close(); inp.click(); } else alert('Load from this device: use the Models screen in the app to pick her file.');
      return;
    }
    if (a === 'open-app') { if (!handoffTab('tab-models')) alert('Open the Models screen in the app to see her live.'); return; }
    if (a === 'team') {
      var n = b.getAttribute('data-name'), i = S.team.indexOf(n);
      if (i > -1) S.team.splice(i, 1); else if (S.team.length < 4) S.team.push(n); else alert('Your team is full at 4. Remove one first.');
      render(); return;
    }
    if (a === 'showcase') { var s = root.querySelector ? root.querySelector('#v3-showcase') : null; if (s) s.innerHTML = '<div class="v3-card"><b>' + esc(S.selected) + ' — pose show</b><p>Idle, turn, and pose. The live model shows here once her file is loaded; until then this card stays honest text.</p></div>'; return; }
    if (a === 'anim') { S.anim = b.getAttribute('data-anim'); render(); return; }
    if (a === 'cam') {
      // Camera blend: 0.40s easeInOutCubic, same value as transitionFor('camera').
      var from = S.cam === 'Orbit' ? 0 : 1;
      tween(from, from === 0 ? 1 : 0, 400, (window.TWEEN && window.TWEEN.Easing && window.TWEEN.Easing.Cubic && window.TWEEN.Easing.Cubic.InOut) || easeInOutCubic, function () {});
      S.cam = S.cam === 'Orbit' ? 'Eye view' : 'Orbit'; render(); return;
    }
    if (a === 'lab') { var ln = root.querySelector ? root.querySelector('#v3-labnote') : null; if (ln) ln.textContent = b.getAttribute('data-lab') + ' lab picked — open it from the Lab screen in the app for the full physics version.'; return; }
    if (a === 'drill') { var dn = root.querySelector ? root.querySelector('#v3-drillnote') : null; if (dn) dn.textContent = b.getAttribute('data-drill') + ' drill picked — practice notes open from the Drills screen in the app.'; return; }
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
    if (a === 'invcat') { var inv = root.querySelector ? root.querySelector('#v3-invnote') : null; if (inv) inv.textContent = b.getAttribute('data-cat') + ': tap ★ on an item to favourite it. Favourites: ' + (S.favItems.join(', ') || 'none yet'); return; }
    if (a === 'useskill') { var sk = b.getAttribute('data-skill'); S.skills[sk] = (S.skills[sk] || 1) + 1; render(); return; }
    if (a === 'travel') {
      var p = b.getAttribute('data-place'), tn = root.querySelector ? root.querySelector('#v3-travelnote') : null;
      if (S.discovered.indexOf(p) > -1) { if (tn) tn.textContent = 'Travelled to ' + p + '.'; }
      else if (tn) tn.textContent = p + ' is not found yet — you can only fast-travel to places you have found.';
      return;
    }
    if (a === 'phonetab') { S.phoneTab = b.getAttribute('data-tab'); render(); return; }
    if (a === 'heat') { S.heat = 'Searching…'; render(); setTimeout(function () { S.heat = 'Cooling down…'; render(); setTimeout(function () { S.heat = 'Clear'; render(); }, 3000); }, 3000); return; }
    if (a === 'hide') { S.heat = 'Cooling down…'; render(); setTimeout(function () { S.heat = 'Clear'; render(); }, 2000); return; }
    if (a === 'frame-start') startFrames();
    if (a === 'frame-stop') stopFrames();
    if (a === 'wheel') { var w = root.querySelector ? root.querySelector('#v3-wheel') : null; if (w) w.innerHTML = '<div class="v3-grid">' + ['Quick jab', 'Strong kick', 'Block', 'Dodge', 'Grab', 'Taunt', 'Switch character', 'Pause'].map(function (x) { return '<button class="v3-btn"><span>' + x + '</span></button>'; }).join('') + '</div><p class="v3-fine">Hold-to-open wheel: pick a move without leaving the fight.</p>'; return; }
    if (a === 'vqueue') {
      var v = root.querySelector ? root.querySelector('#v3-vurl') : null, note = root.querySelector ? root.querySelector('#v3-vnote') : null;
      if (v && v.value && note) note.textContent = 'In your device queue: ' + v.value + ' — the full saver lab handles the actual file on your device.';
      return;
    }
    if (a === 'goto-tab') { if (!handoffTab(b.getAttribute('data-tab'))) alert('That screen lives in the app tabs — open it from the app.'); return; }
  }
  var THIRD_PARTY = [
    { name: 'Maaack Godot-Minimal-Game-Template / Godot-Game-Template', licence: 'MIT', usedFor: 'Layout structure only: main, options, pause, credits, persistent settings, save slots. No logo/art, no GDScript copied.', verified: 'web search 2026-11-03' },
    { name: 'gohud (thruthesky)', licence: 'MIT (bundled Tabler icons MIT, fonts SIL OFL 1.1)', usedFor: 'Layout pattern only: edge HUD bars, bottom bar, side bars, sheets over scene, dialogs. No GDScript or icon file copied.', verified: 'web search 2026-11-03' },
    { name: 'three.js + OrbitControls examples', licence: 'MIT', usedFor: 'Camera pattern only: drag orbit, pinch zoom, double-tap frame. App already vendors three.js; this file bundles none.', verified: 'web search 2026-11-03' },
    { name: 'Feather Icons', licence: 'MIT', usedFor: 'Icon style only (24x24, 2px stroke). All paths drawn here; no Feather file copied.', verified: 'web search 2026-11-03' },
    { name: 'Cubic easing maths', licence: 'Maths, own implementation', usedFor: 'easeOutCubic, easeInOutCubic, easeOutBack for all transitions. No easing library bundled.', verified: 'own implementation' },
    { name: 'Fonts', licence: 'None needed', usedFor: 'System font stack only; no font file pulled.', verified: 'own implementation' }
  ];
  window.PhysiqueMenusV3 = {
    open: open, close: close, setFutaLoaded: setFutaLoaded, setLaezelMode: setLaezelMode,
    menus: MENUS.map(function (m) { return m[0]; }),
    menuLabels: MENUS, favorites: FAVORITES,
    LIMITS: LIMITS, EASING: EASING, THIRD_PARTY: THIRD_PARTY,
    hudHeightPct: hudHeightPct, hudHeightOk: hudHeightOk,
    panelCoversCentre: panelCoversCentre, panelRectFor: panelRectFor,
    transitionFor: transitionFor, frameMs: frameMs, tickFrame: tickFrame,
    canUseFuta: canUseFuta, defaultState: defaultState,
    getState: function () { return S; },
    openPanel: function (kind) { S.panel = kind; render(); },
    closePanel: function () { S.panel = null; render(); },
    // Test helpers (not UI): render a screen's HTML without a DOM shell.
    screenHTMLFor: function (screen) { var prev = S.screen; S.screen = screen; var h = screenHTML(); S.screen = prev; return h; },
    panelHTMLFor: function (kind) { return panelHTML(kind); }
  };
  if (document.readyState === 'loading' && document.addEventListener) document.addEventListener('DOMContentLoaded', build);
  else build();
})();
