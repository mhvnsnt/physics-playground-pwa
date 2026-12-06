/* Physics Playground — LAB: Live Physics (2026-12-05).
 * The hands-on lab the tandem wiring order asked for, built ONLY from
 * the repo's own systems (no parallel physics):
 *   - Its sim is the shared JiggleEngine (lab/core/jiggle-engine.js),
 *     the same bone-chain engine SquishyFX/body-physics step.
 *   - When a character with a measured profile is loaded, her
 *     jiggle_measured chains apply AUTOMATICALLY through
 *     lab/core/measured-profile.js (summary + per-chain stiff/damp/
 *     swing cap). What applied is logged and shown on the chip in the
 *     controls — nothing applies silently (owner-confirm note).
 *   - Hands-on: tap = poke (kickAt), drag a body part = pull its chain
 *     points, release while moving = throw. All impulses land in the
 *     engine's rope points, so FSMP/SquishyFX/XPBD downstream see the
 *     same motion as any other step.
 *   - Live dials (lab/core/live-dials.js): gravity, stiffness, mass,
 *     squish, slow-motion, freeze, step-frame — written into the real
 *     engine params every change.
 *   - Test rigs: drop test, wind, trampoline, shake table — small
 *     drivers that push the model/engine, in the spirit of the
 *     content/drills labs (01 pose playground / 02 jiggle bone lab).
 *   - Rigid-body backend chips switch PhysicsLab.rapierBridge
 *     (native <-> rapier) and report its status honestly.
 * Same lab shape as lab-jiggle.js / lab-squishyfx.js. Own code. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var engine = null;
var model = null;
var _ctx = null, _THREE = null;
var dials = window.LiveDials ? window.LiveDials.create() : null;
var rig = { mode: null, t: 0, vy: 0 };
var basePos = null;
var drag = null; /* {chain, idx, plane, last, vel} */
var measuredReport = null;

function applyMeasured() {
  measuredReport = null;
  if (!engine || !window.MeasuredProfile) return;
  var p = Lab.currentProfile;
  if (!p) return;
  measuredReport = window.MeasuredProfile.applyToEngine(engine, p);
  if (window.LiveDials && dials) window.LiveDials.applyToEngine(engine, dials);
  if (measuredReport.chainsMeasured) {
    var msg = window.MeasuredProfile.summaryText(p) + ' — ' +
      measuredReport.chainsMeasured + '/' + measuredReport.chainsTotal + ' chains on this rig';
    if (typeof console !== 'undefined') console.log('[live-physics] ' + msg);
    if (_ctx) _ctx.toast(msg);
  }
  refreshChip();
}

function refreshChip() {
  var el = document.getElementById('liveMeasuredNote');
  if (!el) return;
  if (measuredReport && measuredReport.chainsMeasured) {
    el.textContent = window.MeasuredProfile.summaryText(Lab.currentProfile) +
      ' — ' + measuredReport.chainsMeasured + ' of ' + measuredReport.chainsTotal +
      ' detected chains carry her measured stiff/damp/cap.';
  } else if (Lab.currentProfile) {
    el.textContent = 'Profile loaded, no measured chains for this rig — shared defaults apply.';
  } else {
    el.textContent = 'No profile for this character — shared defaults apply.';
  }
}

function setRig(mode) {
  rig.mode = rig.mode === mode ? null : mode;
  rig.t = 0; rig.vy = 0;
  if (model && basePos) model.position.copy(basePos);
  if (model) model.updateMatrixWorld(true);
  return rig.mode;
}

var lab = {
  title: 'Live Physics',
  hint: '<b>Tap</b> the model to poke · <b>drag a body part</b> to pull it, release to throw · dials and rigs are live.',

  enter: function (ctx) {
    _ctx = ctx; _THREE = ctx.THREE;
    model = ctx.model;
    if (!model) { ctx.toast('Load a model first'); return; }
    if (!window.JiggleEngine) { ctx.toast('JiggleEngine core not loaded'); return; }
    basePos = model.position.clone();
    engine = window.JiggleEngine.create(ctx.THREE, model, {});
    applyMeasured();
    ctx.toast(engine.chains.length ? engine.chains.length + ' chains live' : 'No chains detected on this model');
    ctx.frameObject(model);
    wireHands(ctx);
  },

  exit: function () {
    unwireHands();
    if (model && basePos) { model.position.copy(basePos); model.updateMatrixWorld(true); }
    engine = null; model = null; drag = null; rig.mode = null;
  },

  buildControls: function (el, ctx) {
    var noteRow = UI.row(el);
    var note = document.createElement('div');
    note.id = 'liveMeasuredNote';
    note.className = 'lab-note';
    noteRow.appendChild(note);

    if (dials) {
      UI.slider(el, 'Gravity', 0, 2, 0.05, dials.gravity, function (v) { dials.gravity = v; syncDials(); });
      UI.slider(el, 'Stiffness ×', 0.25, 3, 0.05, dials.stiffness, function (v) { dials.stiffness = v; syncDials(); });
      UI.slider(el, 'Mass ×', 0.25, 3, 0.05, dials.mass, function (v) { dials.mass = v; syncDials(); });
      UI.slider(el, 'Squish ×', 0.5, 2.5, 0.05, dials.squish, function (v) { dials.squish = v; syncDials(); });
      UI.slider(el, 'Slow-motion', 0.05, 1, 0.05, dials.timeScale, function (v) { dials.timeScale = v; });
      var r = UI.row(el);
      UI.button(r, 'Freeze', function (on, b) {
        dials.frozen = on; b.textContent = on ? 'Frozen' : 'Freeze';
      }, true);
      UI.button(r, 'Step frame', function () {
        dials.frozen = true; dials.stepOnce = true;
      });
      UI.button(r, 'Impulse!', function () { if (engine) engine.impulse(); });
    } else {
      UI.note(el, 'LiveDials core not loaded — dials unavailable.');
    }

    var rigRow = UI.row(el, 'chip-row');
    [['drop', 'Rig: drop test'], ['wind', 'Rig: wind'], ['trampoline', 'Rig: trampoline'], ['shake', 'Rig: shake table']].forEach(function (e) {
      UI.chip(rigRow, e[1], false, function (on) { setRig(on ? e[0] : null); });
    });

    var beRow = UI.row(el, 'chip-row');
    var bridge = window.PhysicsLab && window.PhysicsLab.rapierBridge;
    if (bridge) {
      UI.chip(beRow, 'Backend: Rapier', false, function (on) {
        bridge.setEnabled(on);
        bridge.setBackend(on ? 'rapier' : 'native');
        var st = bridge.status();
        ctx.toast('Rigid-body backend: ' + st.backend + (st.backend === 'rapier'
          ? (st.worldReady ? ' (world ready)' : ' (world loading…)') : ''));
      });
    }
    refreshChip();
  },

  update: function (dt) {
    if (!engine || !model) return;
    var sdt = dials ? window.LiveDials.stepDt(dials, dt) : dt;
    runRig(sdt, dt);
    if (sdt > 0) engine.step(sdt);
  },

  onPointerDown: function () { return false; }
};

function syncDials() {
  if (engine && dials && window.LiveDials) window.LiveDials.applyToEngine(engine, dials);
}

function runRig(sdt, rawDt) {
  if (!rig.mode || !model || !basePos) return;
  rig.t += rawDt;
  var t = rig.t;
  if (rig.mode === 'drop') {
    /* Raise 1 m, fall back under gravity, impulse on landing, repeat. */
    var cycle = t % 2.4;
    if (cycle < 0.5) {
      model.position.y = basePos.y + cycle * 2; /* lift */
    } else if (cycle < 1.1) {
      var f = (cycle - 0.5) / 0.6;
      model.position.y = basePos.y + 1 - f * f; /* fall */
      if (f >= 0.98 && !rig.landed) { rig.landed = true; if (engine) engine.impulse(); }
    } else {
      model.position.y = basePos.y; rig.landed = false;
    }
    model.updateMatrixWorld(true);
  } else if (rig.mode === 'wind') {
    if (engine && sdt > 0) {
      var c = basePos.clone(); c.y += 1.0;
      var sway = Math.sin(t * 1.7) * 0.5 + 0.5;
      engine.kickAt(c, { x: 1, y: 0, z: Math.sin(t * 0.9) * 0.3 }, 0.02 + 0.05 * sway, 1.2);
    }
  } else if (rig.mode === 'trampoline') {
    model.position.y = basePos.y + Math.abs(Math.sin(t * 2.4)) * 0.3;
    model.updateMatrixWorld(true);
    if (Math.sin(t * 2.4) < -0.98 && engine && sdt > 0) engine.impulse();
  } else if (rig.mode === 'shake') {
    model.position.x = basePos.x + Math.sin(t * 7) * 0.05;
    model.position.z = basePos.z + Math.sin(t * 5.3) * 0.03;
    model.updateMatrixWorld(true);
  }
}

/* ---- hands-on: tap poke, drag pull, release throw ---- */
function raycastModel(e) {
  var THREE = _THREE;
  var r = _ctx.canvas.getBoundingClientRect();
  var rc = new THREE.Raycaster();
  rc.setFromCamera(new THREE.Vector2(
    ((e.clientX - r.left) / r.width) * 2 - 1,
    -((e.clientY - r.top) / r.height) * 2 + 1
  ), _ctx.camera);
  var hits = rc.intersectObject(model, true);
  return hits.length ? { point: hits[0].point, dir: rc.ray.direction, ray: rc.ray } : null;
}

function nearestPoint(hitPoint) {
  var best = null;
  engine.chains.forEach(function (ch) {
    if (!ch.enabled) return;
    for (var i = 1; i < ch.pts.length; i++) {
      var d = ch.pts[i].p.distanceTo(hitPoint);
      if (!best || d < best.d) best = { chain: ch, idx: i, d: d };
    }
  });
  return best;
}

var _pd = null, _pm = null, _pu = null, downInfo = null;
function wireHands(ctx) {
  var THREE = ctx.THREE;
  _pd = function (e) {
    if (e.target !== ctx.canvas || !engine || !model) return;
    downInfo = { x: e.clientX, y: e.clientY, t: performance.now(), hit: raycastModel(e) };
  };
  _pm = function (e) {
    if (!downInfo) return;
    if (!drag && downInfo.hit && Math.hypot(e.clientX - downInfo.x, e.clientY - downInfo.y) > 10) {
      var near = nearestPoint(downInfo.hit.point);
      if (near && near.d < 0.6) {
        var plane = new THREE.Plane();
        plane.setFromNormalAndCoplanarPoint(
          ctx.camera.getWorldDirection(new THREE.Vector3()).negate(),
          downInfo.hit.point);
        drag = { chain: near.chain, idx: near.idx, plane: plane, vel: new THREE.Vector3(), last: null };
      }
    }
    if (drag) {
      var r = ctx.canvas.getBoundingClientRect();
      var rc = new THREE.Raycaster();
      rc.setFromCamera(new THREE.Vector2(
        ((e.clientX - r.left) / r.width) * 2 - 1,
        -((e.clientY - r.top) / r.height) * 2 + 1
      ), ctx.camera);
      var target = new THREE.Vector3();
      if (rc.ray.intersectPlane(drag.plane, target)) {
        var pt = drag.chain.pts[drag.idx];
        if (drag.last) drag.vel.copy(target).sub(drag.last);
        drag.last = target.clone();
        pt.p.copy(target);
        pt.pp.copy(target).addScaledVector(drag.vel, -0.4);
      }
    }
  };
  _pu = function (e) {
    if (drag) {
      /* Throw: the release velocity stays in the rope point. */
      var pt = drag.chain.pts[drag.idx];
      pt.pp.copy(pt.p).addScaledVector(drag.vel, -2.5);
      drag = null;
    } else if (downInfo && downInfo.hit && engine) {
      var moved = Math.hypot(e.clientX - downInfo.x, e.clientY - downInfo.y);
      if (moved <= 10 && performance.now() - downInfo.t < 450) {
        engine.kickAt(downInfo.hit.point, downInfo.hit.dir, 0.055, 0.45);
        var sq = model.userData && model.userData.squishyfx;
        if (sq && sq.slap) { try { sq.slap(downInfo.hit.point, downInfo.hit.dir, 0.6, {}); } catch (err) {} }
      }
    }
    downInfo = null;
  };
  ctx.canvas.addEventListener('pointerdown', _pd);
  window.addEventListener('pointermove', _pm);
  window.addEventListener('pointerup', _pu);
}
function unwireHands() {
  if (!_ctx) return;
  if (_pd) _ctx.canvas.removeEventListener('pointerdown', _pd);
  if (_pm) window.removeEventListener('pointermove', _pm);
  if (_pu) window.removeEventListener('pointerup', _pu);
  _pd = _pm = _pu = null;
}

lab.applyMeasured = applyMeasured;
Lab.labs.livePhysics = lab;
})();
