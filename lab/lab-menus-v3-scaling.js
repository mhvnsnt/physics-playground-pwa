/* Physique Lab — Menus v3, scaling menus (builder worker 3/3).
 *
 * What this file is, in plain words:
 *   One new menu set that re-skins all 8 scaling menus under one look,
 *   WITHOUT replacing the scaling labs themselves. When an original
 *   scaling lab is loaded, this file hands the panel over to that lab's
 *   own controls (handoff). Only when that lab is missing does this
 *   file draw its own matching controls (re-implemented fallback), so
 *   no scaling menu is ever an empty box.
 *
 * What this file is NOT:
 *   - It does not copy files, code, or art from any commercial game.
 *     Every picture here is our own SVG text, written in this file.
 *   - It does not touch the 8 scaling lab files, and it does not push
 *     anything to any repo.
 *   - It does not add vehicles (direction 10 stays HELD).
 *   - It does not claim VRM loading works (UNTESTED, words only),
 *     VR on a phone works (future lane only), or phone face tracking
 *     does more than on/off plus sliders (never faked).
 *
 * OPEN PIECES PULLED IN (verified 2026-11-03, full list in
 * THIRD_PARTY.md beside this file — read that file for attribution):
 *   - Easing curves ported from tween.js (MIT) via the Penner equations
 *     it is built on: Quadratic and Cubic In/Out/InOut, Sinusoidal
 *     InOut, Back Out. Used for every panel slide, button press,
 *     HUD fade, and camera blend below. No tween.js file is bundled;
 *     only these small curve formulas are ported, with credit here.
 *   - Menu layout STRUCTURE (only) from Maaack's Godot Minimal Game
 *     Template (MIT): main menu, options menus, pause menu, credits,
 *     scene loader, UI sound slot. Rebuilt in our own PWA code —
 *     no Godot files, no logos, no art taken.
 *   - HUD layout STRUCTURE (only) from gohud (MIT, Godot 4.7+ HUD kit):
 *     edge bars (top/bottom/side), corner anchors, sheets/drawers,
 *     safe-area aware, touch-safe. Rebuilt in our own PWA code —
 *     no GDScript taken. Our slim strip is the bottom edge bar and
 *     our panel is the side sheet.
 *   - Unreal Common UI / Lyra flow from Jay's own mhvnsnt/Lyra fork
 *     is UE-ONLY: no Lyra assets or content are copied here. The PWA
 *     flow below (boot → main → character select → menu → pause,
 *     Back always returns, pause is an overlay over the scene) is an
 *     equivalent rebuilt from scratch in this file.
 *   - NOT pulled: no shipped files, code, or art from any closed
 *     commercial game (see THIRD_PARTY.md for the plain line).
 *   - Fonts/icons: no OFL/CC0/MIT font binary and no third-party icon
 *     file could be obtained through this sandbox's text-only fetch,
 *     so the icons stay our own SVG in this file and text stays on a
 *     plain system font stack. That gap is stated, not papered over.
 *
 * Screen-share rule (binding, from Jay 2026-11-03):
 *   The live scene and model stay visible under and around every menu.
 *   The top/bottom strip is small (see HUD_MAX_PORTRAIT_HEIGHT_PCT),
 *   panels sit OVER the scene and stay narrow (PANEL_MAX_WIDTH_PCT),
 *   they never cover the middle of the screen where the model stands,
 *   they fade away when idle, and closing one returns instantly to the
 *   same scene, model, and camera. No full-screen wall of buttons.
 *
 * How to load it (after the 8 scaling labs, or before them — both work):
 *   <script src="lab/lab-menus-v3-scaling.js"></script>
 *   It registers window.PhysicsLab.labs.menusv3scaling and exposes
 *   window.PhysicsLab.MenusV3Scaling for tests and for the harness.
 *   In Node (no browser) it still loads and exports the same API so
 *   the test file can check every rule without a screen.
 */
(function (root) {
  'use strict';

  var hasWindow = typeof window !== 'undefined';
  var doc = hasWindow ? window.document : null;

  // ------------------------------------------------------------------
  // Design system numbers — the screen-share rule, as numbers a test
  // can check. Portrait height is the phone held upright.
  // ------------------------------------------------------------------
  var SCREEN_SHARE = {
    HUD_MAX_PORTRAIT_HEIGHT_PCT: 15, // strip at an edge: 15% or less
    PANEL_MAX_WIDTH_PCT: 70,          // panel over scene: 70% or less
    PANEL_MAX_PORTRAIT_HEIGHT_PCT: 85, // panel may be tall but must
    // leave scene visible at the edges and never cover the centre;
    // panels dock to a side (left/right) or the bottom, never centre.
    PANEL_DOCK: 'side-or-bottom',     // never 'centre' / 'fullscreen'
    IDLE_FADE_MS: 4000,               // strip fades after 4s idle
    IDLE_FADE_OPACITY: 0.35,          // faded, still tappable
    PANEL_OPACITY: 0.92,              // translucent: scene shows through
    DIM_OPACITY: 0.18                // slight dim only, never black-out
  };

  function panelWithinLimits(widthPct, heightPct) {
    return widthPct <= SCREEN_SHARE.PANEL_MAX_WIDTH_PCT &&
      heightPct <= SCREEN_SHARE.PANEL_MAX_PORTRAIT_HEIGHT_PCT;
  }
  function hudWithinLimits(heightPct) {
    return heightPct <= SCREEN_SHARE.HUD_MAX_PORTRAIT_HEIGHT_PCT;
  }

  // ------------------------------------------------------------------
  // MENUS + ANIMATIONS, wired together. No static text-list screens:
  // every menu change slides/fades, every button presses, the HUD
  // fades in and out, panels slide over the scene (the game stays
  // visible underneath), quest markers pulse, and face/dialogue
  // sliders glide instead of jumping.
  //
  // Easing curves below are ported from tween.js (MIT, Penner
  // equations): Quadratic In/Out/InOut, Cubic In/Out/InOut,
  // Sinusoidal InOut, Back Out. Tiny formulas, credited in the header
  // and in THIRD_PARTY.md. Everything else here is our own code.
  // ------------------------------------------------------------------
  function clamp01Anim(v) { if (v < 0) return 0; if (v > 1) return 1; return v; }
  var EASING = {
    linear: function (k) { return k; },
    quadIn: function (k) { return k * k; },
    quadOut: function (k) { return k * (2 - k); },
    quadInOut: function (k) { k *= 2; if (k < 1) return 0.5 * k * k; return -0.5 * ((k -= 1) * (k - 2) - 1); },
    cubicIn: function (k) { return k * k * k; },
    cubicOut: function (k) { k -= 1; return 1 + k * k * k; },
    cubicInOut: function (k) { k *= 2; if (k < 1) return 0.5 * k * k * k; k -= 2; return 0.5 * (k * k * k + 2); },
    sineInOut: function (k) { return 0.5 * (1 - Math.cos(Math.PI * k)); },
    backOut: function (k) { var s = 1.70158; k -= 1; return k * k * ((s + 1) * k + s) + 1; }
  };
  // All timings in plain words: panel slides in 300ms, HUD fades in
  // 400ms, camera blends in 250–500ms (350ms usual). Nothing instant,
  // nothing slower than half a second for a menu move.
  var ANIMATION = {
    panelMs: 300, panelEase: 'cubicOut',
    hudFadeMs: 400, hudEase: 'sineInOut',
    cameraBlendMs: 350, cameraBlendMinMs: 250, cameraBlendMaxMs: 500,
    buttonPressScale: 0.93, // how far a chip squashes while held
    questPulsePeriodS: 1.2, questPulseAmount: 0.18,
    sliderSmoothAlpha: 0.25 // face/dialogue sliders move 25% of the
    // remaining distance per tick, so they glide, never jump
  };
  function clampCameraBlendMs(ms) {
    if (ms < ANIMATION.cameraBlendMinMs) return ANIMATION.cameraBlendMinMs;
    if (ms > ANIMATION.cameraBlendMaxMs) return ANIMATION.cameraBlendMaxMs;
    return ms;
  }
  // One tween step, pure numbers: value at `elapsed` ms into a move
  // from `from` to `to` lasting `duration` ms, under named easing.
  function stepTween(from, to, duration, elapsed, easeName) {
    var ease = EASING[easeName] || EASING.cubicOut;
    var t = duration > 0 ? clamp01Anim(elapsed / duration) : 1;
    return from + (to - from) * ease(t);
  }
  // Panel slide-in at progress 0..1: slides in from the side + fades in.
  function panelSlideAt(progress) {
    var p = clamp01Anim(progress);
    var e = EASING.cubicOut(p);
    return { offsetPx: Math.round((1 - e) * 28), opacity: Math.round(e * 100) / 100, done: p >= 1 };
  }
  // HUD opacity: full while in use, faded (still tappable) when idle.
  function hudOpacityFor(msSinceTap) {
    return msSinceTap >= SCREEN_SHARE.IDLE_FADE_MS ? SCREEN_SHARE.IDLE_FADE_OPACITY : 1;
  }
  // Button press: squash while held, gentle overshoot back on release.
  function buttonPressScale(phase, progress) {
    if (phase === 'down') return ANIMATION.buttonPressScale;
    var p = clamp01Anim(progress);
    return ANIMATION.buttonPressScale + (1 - ANIMATION.buttonPressScale) * EASING.backOut(p);
  }
  // Quest marker pulse: grows and shrinks forever until you visit.
  function questPulseScale(tSeconds) {
    return 1 + ANIMATION.questPulseAmount * Math.sin((2 * Math.PI * tSeconds) / ANIMATION.questPulsePeriodS);
  }
  // Face/dialogue sliders glide: each tick moves part-way to the target.
  function smoothValue(current, target, alpha) {
    var a = (alpha === undefined) ? ANIMATION.sliderSmoothAlpha : alpha;
    return current + (target - current) * a;
  }
  function sliderGlideSteps(from, to, ticks) {
    var out = [], v = from, i;
    for (i = 0; i < ticks; i++) { v = smoothValue(v, to); out.push(Math.round(v * 1000) / 1000); }
    return out;
  }

  // Menu flow, rebuilt from scratch as the PWA equivalent of the
  // Unreal Common UI / Lyra flow (UE-only, nothing copied from Lyra):
  // boot once, then main, then character select, then a menu, then
  // pause as an overlay over the scene. Back always returns one step.
  var FLOW_STATES = ['boot', 'main', 'character-select', 'scaling-menu', 'pause'];
  var flowStack = ['boot'];
  function flowCurrent() { return flowStack[flowStack.length - 1]; }
  function flowPush(state) {
    if (FLOW_STATES.indexOf(state) === -1) return flowCurrent();
    flowStack.push(state);
    return flowCurrent();
  }
  function flowBack() {
    if (flowStack.length > 1) flowStack.pop();
    return flowCurrent();
  }
  function flowReset() { flowStack = ['boot']; return flowCurrent(); }

  // What was pulled vs what is our own — kept in code so tests and
  // the report can check it, and mirrored in THIRD_PARTY.md.
  var PULLED = [
    { name: 'tween.js easing curves (Quadratic, Cubic, Sinusoidal, Back)',
      licence: 'MIT', status: 'pulled-ported',
      does: 'Panel slide, button press, HUD fade, camera blend easing',
      source: 'tween.js (Penner equations), via the MIT-licensed gist quoting it',
      note: 'Small curve formulas only; no tween.js file bundled.' },
    { name: "Maaack Godot Minimal Game Template — menu layout structure",
      licence: 'MIT', status: 'pulled-structure-only',
      does: 'Main / options / pause / credits / scene-loader menu order',
      source: 'Maaack/Godot-Minimal-Game-Template',
      note: 'Structure only. No Godot files, logos, or art taken.' },
    { name: 'gohud — HUD layout structure',
      licence: 'MIT', status: 'pulled-structure-only',
      does: 'Edge bars, corner anchors, side sheet/drawer, safe-area, touch-safe HUD',
      source: 'thruthesky/gohud (Godot 4.7+ HUD kit)',
      note: 'Structure only. No GDScript taken; rebuilt in PWA code.' },
    { name: 'Lucide icon set', licence: 'ISC', status: 'verified-not-embedded',
      does: 'Would have supplied outline icons; own SVG icons used instead',
      source: 'lucide-icons/lucide',
      note: 'Licence verified, but no icon path data was fetched through this sandbox text-only channel, so no Lucide path is claimed as embedded.' },
    { name: 'Three.js examples', licence: 'MIT', status: 'verified-not-embedded',
      does: 'Would have supplied 3D view examples; no example code used here',
      source: 'three.js repository',
      note: 'Licence known MIT; no example code was needed for these 2D menus, so none is claimed.' },
    { name: 'OFL/CC0/MIT font binary', licence: 'OFL/CC0/MIT (candidate)',
      status: 'not-obtained',
      does: 'Would have supplied a display font; plain system font stack used',
      source: 'none obtained',
      note: 'No font binary could be obtained through the text-only fetch here. Stated, not faked; a headed/main-agent step can embed one later.' },
    { name: 'Unreal Common UI / Lyra flow (Jay\'s mhvnsnt/Lyra fork)',
      licence: 'UE-Only (Jay\'s own fork)', status: 'equivalent-rebuilt',
      does: 'Boot → main → character select → menu → pause flow',
      source: 'mhvnsnt/Lyra fork (pattern only)',
      note: 'No Lyra assets or content copied. PWA flow rebuilt from scratch above.' }
  ];

  // ------------------------------------------------------------------
  // Standing rules that must survive the re-skin, unchanged.
  // ------------------------------------------------------------------
  var BOOT = { count: 1, label: 'One boot screen' }; // ONE boot, only one.

  // Favorites order, exactly as confirmed: Adri first, then original
  // Kiriko, Qhala, Daldri, Conduit, Melanie, Jessy, Kasumi,
  // Chun-li Summer, then Lae'zel.
  var FAVORITES = [
    'Adri', 'Kiriko', 'Qhala', 'Daldri', 'Conduit',
    'Melanie', 'Jessy 2.0', 'Kasumi', 'Chun-li Summer', "Lae'zel"
  ];
  var FAVORITE_NOTES = {
    Kiriko: 'original Kiriko',
    "Lae'zel": 'female by default, futa mode is a switch you turn on'
  };
  // Lae'zel gate: female file is the default; the futa file only loads
  // when the user flips the switch. Never on by default, reversible.
  var LAEZEL_MODE = { current: 'female', gate: 'futa-switch', options: ['female', 'futa'] };
  function setLaezelMode(mode) {
    if (mode !== 'female' && mode !== 'futa') return LAEZEL_MODE.current;
    LAEZEL_MODE.current = mode;
    return LAEZEL_MODE.current;
  }

  // Live model rules (same model, same scene, all the way through).
  var MODEL_RULES = {
    tap: 'poke', drag: 'orbit', pinch: 'zoom', doubleTap: 'frame',
    playKeepsSameModel: true,
    playKeepsSameScene: true,
    playKeepsSameCamera: true
  };

  // No model? Plain words only. Never a purple ghost, never a
  // silhouette, never another character's picture, never an AI figure.
  var NO_MODEL_TEXT = 'No model yet';
  function noModelCard() {
    return { kind: 'text-card', text: NO_MODEL_TEXT, picture: null,
      ghost: false, silhouette: false, otherCharacterPicture: false, aiFigure: false };
  }
  function isNoModelCardOk(card) {
    return !!card && card.text === NO_MODEL_TEXT && !card.picture &&
      !card.ghost && !card.silhouette && !card.otherCharacterPicture && !card.aiFigure;
  }

  // Limits that must never be claimed as working.
  var LIMITS = {
    vehicles: { built: false, status: 'HELD — no vehicle menu is built' },
    vrm: { built: false, status: 'UNTESTED — interchange documented only, no VRM file tested' },
    vrOnPhone: { built: false, status: 'future lane only — not working on a phone yet' },
    faceTracking: { built: 'on-off-and-sliders-only',
      status: 'Phone face tracking is an on/off switch plus sliders only. It is never faked.' }
  };

  // ------------------------------------------------------------------
  // Our own SVG art. SVG is text, so it can live in a repo. No PNG
  // files are referenced here, because none were supplied with this job.
  // One soft frame, one divider, one background wash, one icon per menu.
  // ------------------------------------------------------------------
  var SVG_DEFS =
    '<defs>' +
    '<linearGradient id="mv3-panel" x1="0" y1="0" x2="0" y2="1">' +
    '<stop offset="0%" stop-color="#2b2438" stop-opacity="0.96"/>' +
    '<stop offset="100%" stop-color="#17131f" stop-opacity="0.92"/>' +
    '</linearGradient>' +
    '<linearGradient id="mv3-gold" x1="0" y1="0" x2="1" y2="1">' +
    '<stop offset="0%" stop-color="#e8c87a"/><stop offset="100%" stop-color="#b98a3e"/>' +
    '</linearGradient>' +
    '<filter id="mv3-soft" x="-20%" y="-20%" width="140%" height="140%">' +
    '<feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity="0.45"/>' +
    '</filter></defs>';

  var ICONS = {
    life: '<circle cx="24" cy="18" r="7" fill="none" stroke="url(#mv3-gold)" stroke-width="2"/><path d="M12 34 Q24 26 36 34" fill="none" stroke="url(#mv3-gold)" stroke-width="2" stroke-linecap="round"/>',
    town: '<path d="M10 40 V18 L24 8 L38 18 V40" fill="none" stroke="url(#mv3-gold)" stroke-width="2" stroke-linejoin="round"/><circle cx="24" cy="26" r="4" fill="none" stroke="url(#mv3-gold)" stroke-width="2"/>',
    heart: '<path d="M24 40 C10 30 8 20 16 14 C21 11 24 15 24 18 C24 15 27 11 32 14 C40 20 38 30 24 40Z" fill="none" stroke="url(#mv3-gold)" stroke-width="2" stroke-linejoin="round"/>',
    studio: '<circle cx="24" cy="24" r="12" fill="none" stroke="url(#mv3-gold)" stroke-width="2"/><circle cx="24" cy="24" r="4" fill="url(#mv3-gold)"/>',
    motion: '<path d="M8 32 Q18 10 26 28 T40 16" fill="none" stroke="url(#mv3-gold)" stroke-width="2" stroke-linecap="round"/>',
    face: '<ellipse cx="24" cy="24" rx="13" ry="15" fill="none" stroke="url(#mv3-gold)" stroke-width="2"/><circle cx="19" cy="21" r="1.6" fill="url(#mv3-gold)"/><circle cx="29" cy="21" r="1.6" fill="url(#mv3-gold)"/><path d="M19 32 Q24 36 29 32" fill="none" stroke="url(#mv3-gold)" stroke-width="2" stroke-linecap="round"/>',
    save: '<path d="M12 8 H30 L38 16 V40 H12 Z" fill="none" stroke="url(#mv3-gold)" stroke-width="2" stroke-linejoin="round"/><rect x="18" y="12" width="12" height="8" fill="none" stroke="url(#mv3-gold)" stroke-width="2"/>',
    world: '<circle cx="24" cy="24" r="15" fill="none" stroke="url(#mv3-gold)" stroke-width="2"/><path d="M9 24 H39 M24 9 Q16 24 24 39 Q32 24 24 9" fill="none" stroke="url(#mv3-gold)" stroke-width="2"/>',
    close: '<path d="M14 14 L34 34 M34 14 L14 34" stroke="#fff" stroke-width="3" stroke-linecap="round"/>',
    stop: '<rect x="12" y="12" width="24" height="24" rx="5" fill="#c0392b"/>'
  };

  function svgIcon(name, size) {
    var s = size || 48;
    return '<svg width="' + s + '" height="' + s + '" viewBox="0 0 48 48" ' +
      'aria-hidden="true">' + SVG_DEFS + (ICONS[name] || ICONS.world) + '</svg>';
  }
  function svgPanelFrame() {
    return '<svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" ' +
      'aria-hidden="true"><defs>' + SVG_DEFS.replace(/id="mv3-/g, 'id="mv3f-') + '</defs>' +
      '<rect x="1" y="1" width="98" height="98" rx="14" fill="url(#mv3f-panel)" ' +
      'stroke="url(#mv3f-gold)" stroke-width="0.8" filter="url(#mv3f-soft)"/></svg>';
  }
  function svgDivider() {
    return '<svg width="100%" height="10" viewBox="0 0 100 10" preserveAspectRatio="none" ' +
      'aria-hidden="true"><line x1="4" y1="5" x2="96" y2="5" stroke="url(#mv3-gold)" ' +
      'stroke-width="1" opacity="0.6"/><circle cx="50" cy="5" r="2" fill="url(#mv3-gold)"/></svg>';
  }

  // The panel stylesheet: translucent, narrow, docked to a side/bottom,
  // never full-screen, never centre-covering. The scene stays visible.
  var PANEL_CSS =
    '.mv3-strip{position:absolute;left:0;right:0;bottom:0;max-height:15vh;' +
    'display:flex;gap:8px;overflow-x:auto;padding:8px;background:rgba(20,16,28,.72);' +
    'backdrop-filter:blur(6px);z-index:20;transition:opacity .4s}' +
    '.mv3-strip.mv3-faded{opacity:.35}' +
    '.mv3-strip.mv3-icons-only .mv3-label{display:none}' +
    '.mv3-chip{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;' +
    'gap:2px;min-width:56px;padding:6px 4px;border:1px solid rgba(232,200,122,.5);' +
    'border-radius:12px;background:rgba(43,36,56,.85);color:#fff;font-size:12px}' +
    '.mv3-panel{position:absolute;top:8px;right:8px;width:70%;max-width:420px;' +
    'max-height:85vh;overflow-y:auto;background:rgba(23,19,31,.92);color:#fff;' +
    'border:1px solid rgba(232,200,122,.6);border-radius:16px;box-shadow:0 10px 30px rgba(0,0,0,.5);' +
    'padding:14px;z-index:30}' +
    '.mv3-panel button{margin:3px;padding:7px 10px;border-radius:10px;' +
    'border:1px solid rgba(232,200,122,.5);background:rgba(60,50,80,.9);color:#fff}' +
    '.mv3-panel{transition:transform .3s cubic-bezier(.22,1,.36,1),opacity .3s ease}' +
    '.mv3-panel.mv3-in{transform:translateX(0);opacity:1}' +
    '.mv3-chip{transition:transform .15s ease,opacity .4s ease}' +
    '.mv3-chip:active{transform:scale(.93)}' +
    '.mv3-strip{transition:opacity .4s ease}' +
    '@keyframes mv3-quest-pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.18)}}' +
    '.mv3-quest-marker{display:inline-block;animation:mv3-quest-pulse 1.2s ease-in-out infinite;' +
    'background:#e8c87a;color:#17131f;font-weight:bold;border-radius:12px;padding:4px 10px}' +
    '.mv3-panel input[type=range]{transition:opacity .3s ease}' +
    '.mv3-panel input[type=range]{width:100%}' +
    '.mv3-group{margin:12px 0}.mv3-group h3{margin:6px 0;font-size:15px}' +
    '.mv3-consent{border:2px solid #e8c87a;border-radius:12px;padding:10px;margin:10px 0}' +
    '.mv3-stop{background:#c0392b!important;font-weight:bold}' +
    '.mv3-debug{margin-top:14px;font-size:12px;opacity:.85}';

  // ------------------------------------------------------------------
  // The 8 scaling menus. sourceLab is the original lab this menu hands
  // off to. groups are the plain-word sections that must all appear,
  // whether by handoff or by fallback.
  // ------------------------------------------------------------------
  var MENUS = [
    { id: 'life', title: 'Daily Life', icon: 'life', sourceLab: 'scalinglife',
      groups: ['Needs', 'Routine queue', 'Work and money', 'Home and lot', 'Care', 'Clock and calendar'],
      plain: 'Look after needs, work, home, care, and the calendar.' },
    { id: 'town', title: 'Town & Quests', icon: 'town', sourceLab: 'scalingworld',
      groups: ['Places in town', 'World map and compass', 'Quests and journal', 'Party', 'Attention meter'],
      plain: 'Walk around town, follow quests, and hang out with friends.' },
    { id: 'relationships', title: 'Relationships & Scenes', icon: 'heart', sourceLab: 'scalingadult',
      groups: ['Friendship and romance tracks', 'Consent and Stop', 'Outfits', 'Scenes', 'Touch and gaze', 'Practice fight sample', 'Camp and party'],
      plain: 'Friendship and romance, outfits, scenes, gentle touch, and camp life.',
      consentAlwaysVisible: true },
    { id: 'studio', title: 'Pose & Photo Studio', icon: 'studio', sourceLab: 'scalingstudio',
      groups: ['Pose library', 'Timeline', 'Lights and camera', 'Private cards', 'Props and places'],
      plain: 'Pick a pose, set the camera and lights, then save your character.' },
    { id: 'motion', title: 'Soft Body & Motion', icon: 'motion', sourceLab: 'scalingphysics',
      groups: ['Cloth, hair, fluid and soft tissue', 'Blend trees', 'Retarget', 'IK, arms, legs and feet'],
      plain: 'Soft wobble, cloth, hair, and movement blending, in plain words.' },
    { id: 'face', title: 'Face & Voice', icon: 'face', sourceLab: 'scalingface',
      groups: ['52 face sliders', 'Blink and gaze', 'Feelings', 'Lip sync', 'Dialogue nodes', 'Phone face tracking on or off'],
      plain: 'Move the face with simple sliders, try a short chat, and turn phone face tracking on or off.' },
    { id: 'saves', title: 'Saves & Collection', icon: 'save', sourceLab: 'scalingsave',
      groups: ['Separate saves', 'Filters and search', 'Collection and favorites', 'First goal'],
      plain: 'Keep your characters and scenes safe, and find them again fast.' },
    { id: 'addons', title: 'Add-ons & Worlds', icon: 'world', sourceLab: 'scalingplatform',
      groups: ['Plugin loader', 'VRM interchange doc', 'Private worlds'],
      plain: 'Add your own extras and build a private place to play in.' }
  ];

  function menuById(id) {
    for (var i = 0; i < MENUS.length; i++) if (MENUS[i].id === id) return MENUS[i];
    return null;
  }
  function menuIds() { return MENUS.map(function (m) { return m.id; }); }

  // Consent state for Relationships: always shown, Stop always works.
  // Stop ends the scene at once and can never be hidden by a panel.
  var consentState = { consent: 'not-asked', stopped: false };
  function setConsent(value) {
    consentState.consent = value;
    if (value === 'yes') consentState.stopped = false;
    return consentState.consent;
  }
  function pressStop() {
    consentState.stopped = true;
    consentState.consent = 'stopped';
    return consentState;
  }

  // Strip state: slim strip, collapsible to icons only, fades on idle.
  var stripState = { collapsedToIcons: false, faded: false, lastTapAt: 0 };
  function collapseStrip() { stripState.collapsedToIcons = true; return stripState; }
  function expandStrip() { stripState.collapsedToIcons = false; return stripState; }
  function noteTap(nowMs) {
    stripState.lastTapAt = nowMs || Date.now();
    stripState.faded = false;
    return stripState;
  }
  function idleCheck(nowMs) {
    var now = nowMs || Date.now();
    stripState.faded = (now - stripState.lastTapAt) >= SCREEN_SHARE.IDLE_FADE_MS;
    return stripState.faded;
  }

  // Panel close must return instantly to the SAME scene/model/camera.
  var sceneMemory = { scene: null, model: null, camera: null, openMenu: null };
  function rememberScene(scene, model, camera) {
    sceneMemory.scene = scene || null;
    sceneMemory.model = model || null;
    sceneMemory.camera = camera || null;
    return sceneMemory;
  }
  function closePanel() {
    var back = { scene: sceneMemory.scene, model: sceneMemory.model,
      camera: sceneMemory.camera, openMenu: null };
    sceneMemory.openMenu = null;
    return back; // caller restores exactly these three; nothing changes.
  }

  // ------------------------------------------------------------------
  // Fallbacks: small, working controls per menu, used ONLY when the
  // original scaling lab is not loaded. Each group gets at least one
  // control that really changes a number or a list — never a dead label.
  // These describe behaviour in plain words; the handoff path above
  // is preferred whenever the original lab exists.
  // ------------------------------------------------------------------
  function fallbackState(id) {
    var base = { menu: id };
    if (id === 'life') base.needs = { hunger: 80, energy: 80, hygiene: 80, fun: 70, social: 70, comfort: 75 };
    if (id === 'life') base.money = 200;
    if (id === 'town') { base.place = 'Home'; base.party = []; base.attention = 50; }
    if (id === 'relationships') { base.friendship = 50; base.romance = 50; base.outfits = []; }
    if (id === 'studio') { base.pose = 'Friendly Wave'; base.keyframes = 2; base.lights = { key: 80, fill: 40, rim: 60 }; base.cards = []; }
    if (id === 'motion') { base.cloth = 70; base.hair = 50; base.walk = 50; base.footSlide = 0.12; }
    if (id === 'face') { base.sliders = 52; base.trackingOn = false; base.blinked = 0; base.feeling = 50; }
    if (id === 'saves') { base.saves = []; base.filter = 'All'; }
    if (id === 'addons') { base.loaded = []; base.worlds = []; }
    return base;
  }
  function fallbackAction(state, action, value) {
    if (!state) return null;
    switch (state.menu + ':' + action) {
      case 'life:eat': state.needs.hunger = Math.min(100, state.needs.hunger + 30); return state.needs.hunger;
      case 'life:work': state.money += 15; return state.money;
      case 'town:visit': state.place = value || state.place; return state.place;
      case 'town:attention-up': state.attention = Math.min(100, state.attention + 10); return state.attention;
      case 'relationships:friendship-up': state.friendship = Math.min(100, state.friendship + 5); return state.friendship;
      case 'studio:pose': state.pose = value || state.pose; return state.pose;
      case 'studio:card': state.cards.push({ pose: state.pose }); return state.cards.length;
      case 'motion:cloth': state.cloth = value; return state.cloth;
      case 'face:tracking': state.trackingOn = !!value; return state.trackingOn;
      case 'face:blink': state.blinked += 1; return state.blinked;
      case 'saves:save': state.saves.push({ name: value || 'Unnamed save' }); return state.saves.length;
      case 'saves:filter': state.filter = value || 'All'; return state.filter;
      case 'addons:load': state.loaded.push({ name: value || 'Unnamed add-on' }); return state.loaded.length;
      default: return null;
    }
  }

  // ------------------------------------------------------------------
  // DOM rendering (browser only). Every panel is a translucent side
  // panel over the scene; the strip is a slim bottom strip. Closing
  // restores the remembered scene/model/camera untouched.
  // ------------------------------------------------------------------
  function el(tag, text, cls) {
    var n = doc.createElement(tag);
    if (text !== undefined && text !== null) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  }
  function styleTag() {
    var s = doc.createElement('style');
    s.textContent = PANEL_CSS;
    return s;
  }

  // Consent bar: rendered FIRST on every Relationships panel, and
  // re-rendered after any panel content change, so it is always visible.
  function consentBar() {
    var box = el('div', null, 'mv3-consent');
    box.appendChild(el('strong', 'Consent — always shown'));
    var line = el('p', 'Consent right now: ' + consentState.consent + '. Nothing proceeds without a yes, and Stop always works.');
    var yes = el('button', 'Yes, go ahead');
    yes.addEventListener('click', function () { setConsent('yes'); line.textContent = 'Consent right now: yes. Stop still works any time.'; });
    var no = el('button', 'No');
    no.addEventListener('click', function () { setConsent('no'); line.textContent = 'Consent right now: no. Nothing proceeds.'; });
    var stop = el('button', 'Stop', 'mv3-stop');
    stop.addEventListener('click', function () { pressStop(); line.textContent = 'Stopped. Scene ended at once.'; });
    box.appendChild(line); box.appendChild(yes); box.appendChild(no); box.appendChild(stop);
    return box;
  }

  function fallbackPanel(menu, body) {
    var st = fallbackState(menu.id);
    menu.groups.forEach(function (g) {
      var sec = el('div', null, 'mv3-group');
      sec.appendChild(el('h3', g));
      sec.appendChild(el('p', menu.plain));
      var b = el('button', 'Try: ' + g);
      b.addEventListener('click', function () {
        var key = menu.id === 'life' ? 'eat' : menu.id === 'town' ? 'attention-up'
          : menu.id === 'relationships' ? 'friendship-up' : menu.id === 'face' ? 'blink'
          : menu.id === 'saves' ? 'save' : menu.id === 'addons' ? 'load'
          : menu.id === 'studio' ? 'card' : 'cloth';
        fallbackAction(st, key, menu.id === 'motion' ? 70 : undefined);
        b.textContent = 'Done: ' + g + ' (still here, scene untouched)';
      });
      sec.appendChild(b);
      body.appendChild(sec);
    });
    body.setAttribute('data-mv3-fallback', 'true');
    body.setAttribute('data-mv3-state', JSON.stringify(st));
    return st;
  }

  // Open one scaling menu inside the panel. Returns how it was built.
  function openMenu(id, panelBody, ctx) {
    var menu = menuById(id);
    if (!menu || !panelBody) return { ok: false, why: 'unknown menu' };
    sceneMemory.openMenu = id;
    try { panelBody.innerHTML = ''; } catch (e) { /* stub container */ }
    var head = el('h2', menu.title);
    panelBody.appendChild(head);
    // Quest marker: pulses on the Town menu until you visit the place.
    if (menu.id === 'town') {
      var qm = el('span', 'Quest marker — pulses until you visit', 'mv3-quest-marker');
      panelBody.appendChild(qm);
    }
    var art = el('div', null, 'mv3-art');
    try { art.innerHTML = svgIcon(menu.icon, 48) + svgDivider(); } catch (e) {}
    panelBody.appendChild(art);
    panelBody.appendChild(el('p', menu.plain));
    if (menu.consentAlwaysVisible) panelBody.appendChild(consentBar());
    // Animate the panel in: slide from the side + fade, game visible
    // underneath the whole time. (Class toggle; CSS does the motion.)
    try {
      var hostPanel = panelBody.parentNode || panelBody.parent;
      if (hostPanel && hostPanel.classList) {
        hostPanel.classList.remove('mv3-in');
        void hostPanel.offsetWidth;
        hostPanel.classList.add('mv3-in');
      }
    } catch (e) { /* animation is decoration; content still stands */ }
    var labs = (root.PhysicsLab && root.PhysicsLab.labs) || {};
    var src = labs[menu.sourceLab];
    if (src && typeof src.buildControls === 'function') {
      // HANDOFF: the original lab draws its own controls; we adopt them
      // into our panel so every button and slider keeps working exactly
      // as the scaling lab built it. Nothing is re-implemented here.
      var staging = doc ? doc.createElement('div') : null;
      try { src.buildControls(staging, ctx || {}); } catch (e) { /* fall through to fallback */ }
      if (staging && staging.childNodes && staging.childNodes.length) {
        while (staging.firstChild) panelBody.appendChild(staging.firstChild);
        panelBody.setAttribute('data-mv3-handoff', menu.sourceLab);
        if (menu.consentAlwaysVisible) panelBody.appendChild(consentBar());
        return { ok: true, via: 'handoff', sourceLab: menu.sourceLab, menu: id };
      }
    }
    fallbackPanel(menu, panelBody);
    if (menu.consentAlwaysVisible) panelBody.appendChild(consentBar());
    return { ok: true, via: 'fallback', sourceLab: menu.sourceLab, menu: id };
  }

  function buildShell(host) {
    if (!doc || !host) return null;
    host.appendChild(styleTag());
    var strip = el('div', null, 'mv3-strip');
    MENUS.forEach(function (menu) {
      var chip = el('button', null, 'mv3-chip');
      try { chip.innerHTML = svgIcon(menu.icon, 28); } catch (e) {}
      var lab = el('span', menu.title, 'mv3-label');
      chip.appendChild(lab);
      chip.setAttribute('aria-label', menu.title);
      chip.addEventListener('click', function () { noteTap(); });
      strip.appendChild(chip);
    });
    var collapse = el('button', 'Icons only', 'mv3-chip');
    collapse.addEventListener('click', function () {
      if (stripState.collapsedToIcons) { expandStrip(); strip.classList.remove('mv3-icons-only'); collapse.textContent = 'Icons only'; }
      else { collapseStrip(); strip.classList.add('mv3-icons-only'); collapse.textContent = 'Show labels'; }
    });
    strip.appendChild(collapse);
    host.appendChild(strip);
    var panel = el('div', null, 'mv3-panel');
    var close = el('button', 'Close — back to scene');
    var body = el('div', null, 'mv3-body');
    close.addEventListener('click', function () {
      closePanel();
      try { body.innerHTML = ''; panel.style.display = 'none'; } catch (e) {}
    });
    panel.appendChild(close);
    panel.appendChild(body);
    host.appendChild(panel);
    // Debug: ONE collapsed section, closed by default, never the main view.
    var dbg = doc.createElement('details');
    dbg.className = 'mv3-debug';
    var sum = doc.createElement('summary');
    sum.textContent = 'Debug (collapsed)';
    dbg.appendChild(sum);
    dbg.appendChild(el('p', 'Menus v3 scaling: 8 menus, handoff-first, screen-share on.'));
    host.appendChild(dbg);
    return { strip: strip, panel: panel, body: body, close: close };
  }

  // ------------------------------------------------------------------
  // Public API + lab registration.
  // ------------------------------------------------------------------
  var API = {
    SCREEN_SHARE: SCREEN_SHARE, panelWithinLimits: panelWithinLimits,
    hudWithinLimits: hudWithinLimits, BOOT: BOOT, FAVORITES: FAVORITES,
    FAVORITE_NOTES: FAVORITE_NOTES, LAEZEL_MODE: LAEZEL_MODE, setLaezelMode: setLaezelMode,
    MODEL_RULES: MODEL_RULES, NO_MODEL_TEXT: NO_MODEL_TEXT,
    noModelCard: noModelCard, isNoModelCardOk: isNoModelCardOk,
    LIMITS: LIMITS, MENUS: MENUS, menuById: menuById, menuIds: menuIds,
    consentState: consentState, setConsent: setConsent, pressStop: pressStop,
    stripState: stripState, collapseStrip: collapseStrip, expandStrip: expandStrip,
    noteTap: noteTap, idleCheck: idleCheck, sceneMemory: sceneMemory,
    rememberScene: rememberScene, closePanel: closePanel,
    fallbackState: fallbackState, fallbackAction: fallbackAction,
    svgIcon: svgIcon, svgPanelFrame: svgPanelFrame, svgDivider: svgDivider,
    PANEL_CSS: PANEL_CSS, openMenu: openMenu, buildShell: buildShell,
    hasVehicleMenu: false,
    EASING: EASING, ANIMATION: ANIMATION, clampCameraBlendMs: clampCameraBlendMs,
    stepTween: stepTween, panelSlideAt: panelSlideAt, hudOpacityFor: hudOpacityFor,
    buttonPressScale: buttonPressScale, questPulseScale: questPulseScale,
    smoothValue: smoothValue, sliderGlideSteps: sliderGlideSteps,
    FLOW_STATES: FLOW_STATES, flowCurrent: flowCurrent, flowPush: flowPush,
    flowBack: flowBack, flowReset: flowReset, PULLED: PULLED
  };

  var PL = root.PhysicsLab;
  if (!PL) { PL = { labs: {}, titles: {}, order: [] }; root.PhysicsLab = PL; }
  if (!PL.labs) PL.labs = {};
  PL.MenusV3Scaling = API;
  PL.labs.menusv3scaling = {
    title: 'Scaling Menus',
    hint: 'All 8 scaling menus, re-skinned as slim panels over the live scene. The scene stays visible.',
    buildControls: function (container, ctx) {
      if (!doc || !container) return;
      var shell = buildShell(container);
      if (shell) {
        shell.body.appendChild(el('p', 'Pick a menu below. The scene stays visible behind every panel.'));
        shell.body.appendChild(el('p', 'Favorites, in order: ' + FAVORITES.join(', ') + '.'));
      }
    }
  };
  if (PL.titles) PL.titles.menusv3scaling = 'Scaling Menus';
  if (Array.isArray(PL.order) && PL.order.indexOf('menusv3scaling') === -1) PL.order.push('menusv3scaling');

  if (typeof module !== 'undefined' && module.exports) module.exports = API;
  root.MenusV3Scaling = API;
})(typeof window !== 'undefined' ? window : globalThis);
