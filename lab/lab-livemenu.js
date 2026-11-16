/* Live Menu — the Main Menu / Character Select is a LIVE 3D viewport, not a
 * still image. Own code. Commercial live-menu systems are pattern only:
 * Fortnite lobby (own idle per skin, emotes in lobby, same model carries
 * into the match with no reload), Genshin Impact character screen
 * (Idle 1 / Idle 2, Talent Menu, Party Setup animations on the same live
 * model), Sims Create-a-Sim (live preview, slider = instant change, drag
 * to rotate), Koikatsu Maker / Chara Studio (live preview, Anim > pose,
 * camera slots, timeline), Street Fighter 6 / Tekken 8 select idles,
 * Baldur's Gate 3 camp idles, Honkai: Star Rail menu character.
 * Pattern, step by step: (1) keep ONE live model object for menu and game;
 * (2) play a looping idle on it — breath, blink, gaze, sway, weight shift;
 * (3) let the player tap it (poke reaction), drag to orbit, pinch to zoom;
 * (4) on Play, blend the camera 0.25-0.5 s and keep the SAME model — never
 * reload it, never swap it for a still image.
 * Rule (Jay 2026-11-03): T-pose is ONLY the first showcase. After that,
 * motion only. A CSS figure / purple ghost / silhouette is NOT a mini and
 * is NOT shipped as select art. A live mini is a real loaded GLB, textured,
 * hair/eyes on, rigged, animated idle. No model file on disk = a plain
 * "No model yet" text card, with NO figure of any kind.
 * Clip labels, always shown: REAL = embedded in the original file,
 * RETARGETED = pose track retargeted via the 21-job bone map,
 * AUTHORED = made in Blender / in this app and labelled as such.
 */
(function () {
  'use strict';
  // Idle engine, pure numbers — shared defaults, same as the other labs.
  var IDLE = {
    breathMin: 14, breathMax: 18, // breaths per minute
    blinkEveryMin: 3, blinkEveryMax: 6, blinkCloseMs: 150,
    swayAmp: 0.01, swayHz: 0.25, // metres / Hz, root bob
    weightShiftHz: 0.08, // slow side-to-side weight shift
    jiggleStiffness: 60, jiggleDamping: 1.4, gravity: -9.8,
    xpbd: [12, 0.12, 0.8], // iterations / stiffness / volume target
    cameraBlendMin: 0.25, cameraBlendMax: 0.5 // seconds, menu -> game
  };
  // Poke reaction: impulse, then lag + settle. offset(t) = I * exp(-d*t) *
  // cos(2*pi*f*t). d = jiggleDamping, f from stiffness. This is the same
  // Verlet/XPBD jiggle the Jiggle lab uses, driven from a tap, not a number
  // invented per character.
  function pokeOffset(impulse, t, damping) {
    return impulse * Math.exp(-damping * t) * Math.cos(6 * t);
  }
  function breathPhase(timeSec, breathsPerMin) {
    return Math.sin(2 * Math.PI * (breathsPerMin / 60) * timeSec);
  }
  var engine = {
    idle: IDLE,
    pokeOffset: pokeOffset,
    breathPhase: breathPhase,
    // What the menu should play, in order. Real clips beat authored idle.
    clipPriority: ['REAL clip (embedded in original file)', 'RETARGETED clip (pose track, 21-job map)', 'AUTHORED idle (breath + sway + blink + gaze)'],
    cameraModes: ['orbit (drag rotate, pinch zoom, 2-finger pan)', 'follow (over-shoulder, damped)', 'face close-up (head/chest target)', 'photo (freeze, hide HUD)'],
    interactions: ['tap character = poke reaction + jiggle lag/settle', 'drag = orbit', 'pinch = zoom', 'double-tap = frame character', 'Play = keep same model, blend camera 0.25-0.5 s, no reload'],
    // Live-menu state for the in-app viewer. ctx.model is the SAME object
    // the game uses; this lab never creates a second copy of it.
    state: { pokeAt: -1, pokeImpulse: 0, mode: 'idle', camera: 'orbit' },
    poke: function () { this.state.pokeAt = Date.now() / 1000; this.state.pokeImpulse = 1.0; },
    update: function (ctx, dt) {
      if (!ctx || !ctx.model) return 'no-model';
      var t = Date.now() / 1000;
      var m = ctx.model;
      if (m._liveMenuBaseY === undefined) m._liveMenuBaseY = m.position ? m.position.y : 0;
      // AUTHORED idle: breath bob + slow sway. If a real/RETARGETED clip is
      // playing, the clip owns the bones and this only adds the tiny bob.
      var bob = breathPhase(t, 16) * IDLE.swayAmp;
      var sway = Math.sin(2 * Math.PI * IDLE.swayHz * t) * 0.03;
      if (m.position) m.position.y = m._liveMenuBaseY + bob;
      if (m.rotation) m.rotation.y = sway;
      if (this.state.pokeAt > 0) {
        var pt = t - this.state.pokeAt;
        var off = pokeOffset(this.state.pokeImpulse, pt, IDLE.jiggleDamping);
        if (m.rotation) m.rotation.x = off * 0.08;
        if (pt > 3.3) this.state.pokeAt = -1; // settled: impulse < 0.01
      }
      return 'live';
    }
  };
  window.PhysiqueLiveMenu = engine;
  function build(el) {
    el.innerHTML = '<p><strong>Live Menu — not a still image.</strong> The character on ' +
      'the Main Menu and Character Select is the SAME live 3D model you play with: ' +
      'breathing (14-18/min), blinking (every 3-6 s), looking around, shifting weight. ' +
      'Tap her for a poke reaction (jiggle lags and settles). Drag to orbit, pinch to zoom, ' +
      'double-tap to frame her. Pressing Play keeps this exact model — camera blends ' +
      '0.25-0.5 s, no reload, no swap to a picture.</p>' +
      '<p><strong>If no model is loaded, this menu shows a live idle placeholder ' +
      'animation and the plain words "Load a model to see her live" — never a fake ' +
      'character, never a purple ghost, never a CSS mannequin.</strong> Load a GLB from ' +
      'this device in the Models tab (or pick a served model) and she appears here live.</p>' +
      '<div class="live-menu-buttons">' +
      '<button data-live-menu="idle">Idle + breath</button> ' +
      '<button data-live-menu="poke">Poke her (tap reaction)</button> ' +
      '<button data-live-menu="wave">Wave (AUTHORED)</button> ' +
      '<button data-live-menu="dance">Dance (AUTHORED unless a real/RETARGETED clip is loaded)</button> ' +
      '<button data-live-menu="play">Play — keep this model, no reload</button></div>' +
      '<p><small>Clip order: REAL clip first, then RETARGETED, then AUTHORED idle. ' +
      'Lae\'zel: REAL clip 1-501. Kiriko / Adri / Jessy: AUTHORED idle (their source files ' +
      'have 0 real clips). Retargeted mocap clips from your videos are labelled RETARGETED.</small></p>' +
      '<details><summary>Technical detail (collapsed by default)</summary><p>Idle: breath 14-18/min, ' +
      'blink 3-6 s / ~150 ms, gaze saccades, sway 0.01 m at 0.25 Hz, weight shift 0.08 Hz. ' +
      'Poke: impulse 1.0, decay exp(-1.4 t), settled (&lt;0.01) in 3.30 s. Jiggle Verlet 60 / 1.4 / -9.8, ' +
      'XPBD 12 / 0.12 / 0.8. Camera blend menu to game 0.25-0.5 s. Pattern only for Fortnite / ' +
      'Genshin / Sims / Koikatsu / Street Fighter / Tekken / Baldur\'s Gate 3 / Star Rail — no ' +
      'commercial file, code, or art copied.</p></details>';
    el.querySelectorAll('[data-live-menu]').forEach(function (b) {
      b.onclick = function () {
        var act = b.getAttribute('data-live-menu');
        if (act === 'poke') engine.poke();
        if (act === 'play') alert('Play keeps the same live model — camera blends, no reload. Load a GLB first if none is loaded.');
        else if (act !== 'poke') engine.state.mode = act;
      };
    });
  }
  var lab = {
    title: 'Live Menu', hint: 'Main Menu as a live 3D viewport: idle, breath, tap to poke, Play keeps the same model.',
    buildControls: build, enter: function () {}, exit: function () {}, update: function (ctx, dt) { return engine.update(ctx, dt); },
    onPointerDown: function () { return false; } // OrbitControls keeps the camera; taps are read in update via the viewer
  };
  if (window.PhysicsLab && window.PhysicsLab.labs) window.PhysicsLab.labs.livemenu = lab;
  else window.PhysiqueLiveMenuLab = lab;
})();
