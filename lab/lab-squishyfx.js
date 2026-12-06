/* Physics Playground — LAB: SquishyFX-native jiggle (2026-11-16).
 * Lab UI over lab/core/squishyfx.js: per-model presets, slap controls
 * (soft touch vs full slap), Slap Wave trigger select (expanding sphere /
 * plane sweep), per-zone enable chips. The sim itself lives in the core
 * module; this file is only UI + wiring, in the same shape as
 * lab-jiggle.js (same ctx: model, THREE, toast, frameObject, canvas,
 * camera, controls, scene; same Lab.ui helpers).
 * Presets live at docs/build-a-bitch/squishyfx/presets/<model>.json.
 * Licence: our own original code, written for Physique Lab. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var sqfx = null;      /* SquishyFX attach() handle */
var model = null;
var preset = null;
var presetName = null;
var _THREE = null, _ctx = null;
var triggerMode = 'sphere';
var lastPeak = null;

function presetPathFor(modelId) {
  return 'docs/build-a-bitch/squishyfx/presets/' + modelId + '.json';
}

function modelIdFor(ctx) {
  /* The viewer sets Lab.currentModelId / Lab.currentEntry; fall back to
   * the loaded entry id, then to the model name. The preset file is
   * looked up by this id; a missing file falls back to defaults. */
  if (window.Lab && Lab.currentModelId) return String(Lab.currentModelId).toLowerCase();
  if (ctx && ctx.entry && ctx.entry.id) return String(ctx.entry.id).toLowerCase();
  if (ctx && ctx.model && ctx.model.name) return String(ctx.model.name).toLowerCase().replace(/[^a-z0-9]+/g, '-');
  return null;
}

function loadPreset(modelId, done) {
  if (!modelId) { done(null); return; }
  fetch(presetPathFor(modelId)).then(function (r) {
    if (!r.ok) throw new Error('no preset for ' + modelId);
    return r.json();
  }).then(function (p) { done(p); }).catch(function () { done(null); });
}

function defaultPreset(modelId) {
  return {
    schema: 'squishyfx.preset/1', model: modelId || 'unknown',
    note: 'Fallback defaults (no per-model preset file found) — Soft Flesh everywhere, bone defaults.',
    zones: [
      { zone: 'breasts', source: ['lBreast', 'rBreast'], preset: 'Soft Flesh' },
      { zone: 'glutes', region: { anchors: ['pelvis', 'Hips'], radius: 0.18 }, preset: 'Glute Jiggle' },
      { zone: 'thighs', source: ['thigh', 'Thigh'], preset: 'Memory Foam' },
      { zone: 'belly', region: { anchors: ['abdomenLower', 'abdomenUpper', 'Spine1'], radius: 0.2 }, preset: 'Heavy Fat' }
    ],
    trigger: { default: 'sphere', modes: ['sphere', 'plane'], duration: 1.2 },
    bone: { stiffness: 60, damping: 1.4, gravity: 1.0, sizes: {} }
  };
}

function refreshChips() {
  var row = document.getElementById('sqfxChips');
  if (!row) return;
  row.innerHTML = '';
  if (!sqfx || !sqfx.zones.length) {
    Lab.ui.note(row, 'No SquishyFX zones on this model (no matching joints/regions).');
    return;
  }
  sqfx.zones.forEach(function (z) {
    Lab.ui.chip(row, z.zone + ' · ' + z.preset + ' ×' + z.n, z.enabled !== false, function (on) {
      z.enabled = on;
    });
  });
  var note = document.getElementById('sqfxNote');
  if (note) {
    note.textContent = (presetName || 'defaults') + ' — ' + sqfx.zones.length + ' zones, ' +
      sqfx.zones.reduce(function (a, z) { return a + z.n; }, 0) + ' particles, ' +
      (sqfx.boneEngine ? sqfx.boneEngine.chains.length + ' bone chains' : 'no bone engine');
  }
}

function slapAt(point, dir, force) {
  if (!sqfx) return null;
  var r = sqfx.slap(point, dir, force, { trigger: triggerMode });
  if (r && r.ok) lastPeak = r.peakMm;
  return r;
}

var lab = {
  title: 'SquishyFX Jiggle',
  hint: '<b>Tap the model</b> for a slap (force follows tap speed) · <b>Soft touch / Slap</b> buttons below · waves radiate from the exact hit point.',

  enter: function (ctx) {
    _ctx = ctx; _THREE = ctx.THREE;
    model = ctx.model;
    if (!window.SquishyFX) { ctx.toast('SquishyFX core not loaded'); return; }
    if (!model) { ctx.toast('Load a model first'); return; }
    var id = modelIdFor(ctx);
    loadPreset(id, function (p) {
      preset = p || defaultPreset(id);
      presetName = p ? p.model : null;
      try {
        sqfx = window.SquishyFX.attach(ctx.THREE, model, preset, {});
      } catch (e) {
        ctx.toast('SquishyFX attach failed: ' + (e && e.message));
        sqfx = null;
        return;
      }
      if (!sqfx || !sqfx.ok) {
        ctx.toast('SquishyFX: ' + ((sqfx && sqfx.error) || 'no zones'));
        sqfx = null;
        return;
      }
      /* Measured jiggle auto-apply (2026-12-05): her measured chains
       * land on the always-on bone engine the moment it attaches —
       * logged, never silent. */
      if (sqfx.boneEngine && window.MeasuredProfile && Lab.currentProfile &&
          window.MeasuredProfile.isMeasured(Lab.currentProfile)) {
        var mrep = window.MeasuredProfile.applyToEngine(sqfx.boneEngine, Lab.currentProfile);
        if (mrep.chainsMeasured && typeof console !== 'undefined') {
          console.log('[squishyfx] ' + window.MeasuredProfile.summaryText(Lab.currentProfile) +
            ' — ' + mrep.chainsMeasured + '/' + mrep.chainsTotal + ' bone chains');
        }
      }
      /* expose for the Models-tab poke path (model-viewer.js). */
      if (model) model.userData.squishyfx = sqfx;
      window.__squishyfx = sqfx;
      ctx.toast(sqfx.zones.length + ' SquishyFX zones (' + (presetName || 'defaults') + ')');
      ctx.frameObject(model);
      refreshChips();
    });
  },

  exit: function () {
    if (sqfx) { try { sqfx.detach(); } catch (e) {} }
    if (model && model.userData) delete model.userData.squishyfx;
    if (window.__squishyfx === sqfx) window.__squishyfx = null;
    sqfx = null; model = null; _ctx = null; _THREE = null;
  },

  buildControls: function (el, ctx) {
    var chipRow = UI.row(el, 'chip-row');
    chipRow.id = 'sqfxChips';
    var noteRow = UI.row(el);
    var note = document.createElement('div');
    note.id = 'sqfxNote';
    note.className = 'lab-note';
    noteRow.appendChild(note);
    var r = UI.row(el);
    UI.button(r, 'Soft touch', function () {
      if (!sqfx || !_ctx) return;
      var c = sqfx.zones[0];
      if (!c) return;
      /* soft touch on the first zone's centroid, straight in */
      var ctr = centroidOf(c);
      slapAt(ctr.point, ctr.dir, 0.15);
    });
    UI.button(r, 'Slap!', function () {
      if (!sqfx || !_ctx) return;
      var c = sqfx.zones[0];
      if (!c) return;
      var ctr = centroidOf(c);
      slapAt(ctr.point, ctr.dir, 1.0);
    });
    var r2 = UI.row(el, 'chip-row');
    [['sphere', 'Wave: sphere'], ['plane', 'Wave: plane'], ['none', 'Wave: off']].forEach(function (e) {
      UI.chip(r2, e[1], triggerMode === e[0], function () {
        triggerMode = e[0] === 'none' ? null : e[0];
        refreshChips();
      });
    });
    refreshChips();
  },

  update: function (dt) {
    if (!sqfx) return;
    sqfx.step(dt);
  },

  /* Tap (no drag) on the model = slap at the tap point. Force follows
   * tap speed: a quick flick slaps, a slow tap touches. Same own-listener
   * pattern as lab-jiggle.js so we never fight OrbitControls. */
  _pd: null, _pu: null,
  onPointerDown: function () { return false; }
};

function centroidOf(zone) {
  var THREE = _THREE;
  var cx = 0, cy = 0, cz = 0;
  for (var i = 0; i < zone.n; i++) {
    cx += zone.rest[i * 3]; cy += zone.rest[i * 3 + 1]; cz += zone.rest[i * 3 + 2];
  }
  cx /= zone.n; cy /= zone.n; cz /= zone.n;
  var local = new THREE.Vector3(cx, cy, cz);
  var point = local.clone().applyMatrix4(zone.mesh.matrixWorld);
  /* hit direction: from the camera toward the point (a slap from the front) */
  var dir = point.clone().sub(_ctx.camera.position).normalize();
  return { point: point, dir: dir };
}

var downPos = null, downTime = 0;
function wireTap(ctx) {
  var THREE = ctx.THREE;
  function pd(e) {
    if (e.target !== ctx.canvas) return;
    downPos = { x: e.clientX, y: e.clientY };
    downTime = performance.now();
  }
  function pu(e) {
    if (!downPos || !model || !sqfx) { downPos = null; return; }
    var moved = Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y);
    var dtms = performance.now() - downTime;
    downPos = null;
    if (moved > 14 || dtms > 450) return;
    var r = ctx.canvas.getBoundingClientRect();
    var rc = new THREE.Raycaster();
    rc.setFromCamera(new THREE.Vector2(
      ((e.clientX - r.left) / r.width) * 2 - 1,
      -((e.clientY - r.top) / r.height) * 2 + 1
    ), ctx.camera);
    var hits = rc.intersectObject(model, true);
    if (!hits.length) return;
    /* quick flick = hard slap, slow tap = soft touch (spec 1.1) */
    var force = dtms < 120 ? 1.0 : (dtms < 250 ? 0.6 : 0.15);
    slapAt(hits[0].point, rc.ray.direction.clone(), force);
  }
  lab._pd = pd; lab._pu = pu;
  ctx.canvas.addEventListener('pointerdown', pd);
  window.addEventListener('pointerup', pu);
}
function unwireTap(ctx) {
  if (lab._pd) ctx.canvas.removeEventListener('pointerdown', lab._pd);
  if (lab._pu) window.removeEventListener('pointerup', lab._pu);
  lab._pd = lab._pu = null;
  downPos = null;
}

var _baseEnter = lab.enter;
lab.enter = function (ctx) {
  this._ctx = ctx;
  _baseEnter.call(this, ctx);
  wireTap(ctx, this);
};
var _baseExit = lab.exit;
lab.exit = function () {
  if (this._ctx) unwireTap(this._ctx, this);
  this._ctx = null;
  _baseExit.call(this);
};
lab.slapAt = slapAt;
lab.getSqfx = function () { return sqfx; };
Lab.labs.squishyfx = lab;
})();
