/* Physics Playground — LAB: FSMP Bones.
 * Live-attaches the W10 FSMP bone-chain port (docs/build-a-bitch/ceiling/
 * w10/) to the current model through the thin runtime hook
 * lab/core/fsmp.js (window.FSMP.attach). FSMP is the BONE-CHAIN layer
 * (breast chains, tongue chain, cheek lattice); XPBD is the skin/tongue
 * layer and SquishyFX the fat-jiggle surface layer — one system, the
 * cores are extended here, never forked.
 *
 * Per-model physics (L1b 2026-11-17):
 *   Adri   — adri-fsmp.xml + cheek-grid.json + adri-cbpc.json +
 *            tongue-anchors.json + adri-teeth-sdf-probes.json (all passes).
 *   Kiriko — kiriko-fsmp.xml + kiriko-cheek-grid.json (breast chains +
 *            cheek lattice). Tongue + CBPC OFF: those passes need Kiriko
 *            teeth-SDF / CBPC fits, which do not exist yet (Adri's are
 *            bind-pose Adri geometry — wrong for Kiriko). Recorded as an
 *            open follow-up in W10-REPORT.md, not silently reused.
 *   Other models — no FSMP XML yet; the lab says so plainly instead of
 *   attaching the wrong model's physics.
 *
 * Proof of life: the Sway toggle rocks the model so the chains swing
 * under their own springs; Poke cheek / Jiggle chest displace a chain
 * and watch it settle. _state() exposes the attach result for the
 * headless test hook (window.__labTest.state('fsmp')). */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;

var MODELS = {
  Adri: { assets: {}, enableCbpc: true, enableTongue: true,
          passes: 'breast + cheek + tongue + CBPC' },
  Kiriko: { assets: { xml: 'kiriko-fsmp.xml', grid: 'kiriko-cheek-grid.json' },
            enableCbpc: false, enableTongue: false,
            passes: 'breast + cheek (tongue + CBPC not fitted yet)' },
};

var handle = null;
var model = null;
var modelName = null;
var ctxRef = null;
var statusEl = null;
var statusText = 'Not attached.';
var lastError = null;
var elapsed = 0;
var sway = false;

function findSkinnedMesh(root) {
  var best = null, bestScore = -1;
  root.traverse(function (o) {
    if (!o.isSkinnedMesh || !o.skeleton || !o.skeleton.bones) return;
    var bones = o.skeleton.bones.length;
    var prims = (o.geometry && o.geometry.groups) ? o.geometry.groups.length : 1;
    var score = bones * 1000 + prims;
    if (/genesis|adri/i.test(o.name || '')) score += 10000;
    if (score > bestScore) { bestScore = score; best = o; }
  });
  return best;
}

function setStatus(text) {
  statusText = text;
  if (statusEl) statusEl.textContent = text;
}

var lab = {
  title: 'FSMP Bones',
  hint: '<b>Sway</b> rocks the model so the chains swing · <b>Poke cheek</b> / <b>Jiggle chest</b> displace a chain and watch it settle.',

  enter: function (ctx) {
    ctxRef = ctx;
    model = ctx.model;
    modelName = ctx.modelEntry && ctx.modelEntry.name;
    elapsed = 0;
    sway = false;
    if (handle) { try { handle.dispose(); } catch (e) {} handle = null; }
    if (!model) { setStatus('Load a model first.'); ctx.toast('Load a model first'); return; }
    if (!window.FSMP || typeof window.FSMP.attach !== 'function') {
      lastError = 'window.FSMP.attach missing — PerfLoad physics group did not include lab/core/fsmp.js';
      setStatus('FSMP NOT LOADED: ' + lastError);
      ctx.toast('FSMP not loaded');
      return;
    }
    var cfg = MODELS[modelName];
    if (!cfg) {
      lastError = 'no FSMP physics XML for model "' + modelName + '" yet (Adri + Kiriko only)';
      setStatus(lastError);
      ctx.toast(lastError);
      return;
    }
    var mesh = findSkinnedMesh(model);
    if (!mesh) {
      lastError = 'no skinned mesh found on ' + modelName;
      setStatus(lastError);
      ctx.toast(lastError);
      return;
    }
    /* RACE FIX 2026-11-17 (L1c): capture the entered name — a later
     * exit() nulls modelName/model, and the attach promise settling
     * after that must still report the name it attached to. */
    var enteredName = modelName;
    setStatus('Attaching FSMP to ' + enteredName + '… (Ammo + port modules + XML)');
    ctx.toast('Attaching FSMP to ' + enteredName + '…');
    var opts = { assets: cfg.assets, enableCbpc: cfg.enableCbpc, enableTongue: cfg.enableTongue };
    window.FSMP.attach(ctx.THREE, mesh, opts).then(function (h) {
      handle = h;
      lastError = null;
      var bones = h.sys && h.sys.boneList ? h.sys.boneList.length : 0;
      setStatus('FSMP LIVE on ' + enteredName + ' — ' + bones + ' simulated bones (' + cfg.passes + ').');
      ctx.toast('FSMP live on ' + enteredName);
      /* Framing must never fail the attach: if the lab was exited
       * mid-attach, model is null and frameObject would throw, which
       * the chained .catch would misreport as an attach failure. */
      if (model) { try { ctx.frameObject(model); } catch (e) {} }
    }).catch(function (e) {
      lastError = String((e && e.message) || e);
      setStatus('FSMP attach FAILED on ' + enteredName + ': ' + lastError);
      ctx.toast('FSMP attach failed');
    });
    ctx.frameObject(model);
  },

  exit: function () {
    if (handle) { try { handle.dispose(); } catch (e) {} handle = null; }
    model = null; modelName = null; ctxRef = null; statusEl = null; sway = false;
  },

  buildControls: function (el, ctx) {
    var ui = Lab.ui;
    var note = ui.note(el, statusText);
    statusEl = note;
    var r = ui.row(el);
    ui.button(r, 'Poke cheek', function () {
      if (!handle) { ctx.toast('FSMP not attached yet'); return; }
      try { handle.poke('fsmp_cheek_L_r1_c2', [0, 0, 1], 0.6); } catch (e) { ctx.toast(String(e.message || e)); }
    });
    ui.button(r, 'Jiggle chest', function () {
      if (!handle) { ctx.toast('FSMP not attached yet'); return; }
      // drive() displaces a translation-locked chain bone for this frame;
      // the 6DoF spring pulls it back over the next frames (a force would
      // be eaten by the zero linear limits — see lab/core/fsmp.js).
      try {
        var THREE = ctx.THREE;
        ['lBreast', 'rBreast'].forEach(function (name, i) {
          var bone = handle.sys.bones.get(name.toLowerCase());
          if (!bone) return;
          var t = bone.rig.getWorldTransform();
          var o = t.getOrigin();
          var dir = (i === 0 ? 1 : -1);
          handle.drive(name, [o.x() + dir * 0.02, o.y(), o.z() + 0.02]);
        });
      } catch (e) { ctx.toast(String(e.message || e)); }
    });
    ui.button(r, 'Sway: off', function (on, b) {
      sway = on;
      b.textContent = on ? 'Sway: on' : 'Sway: off';
    }, true);
    ui.note(el, 'Adri: breast + cheek + tongue + CBPC. Kiriko: breast + cheek (tongue + CBPC not fitted yet — see W10-REPORT.md).');
  },

  update: function (dt) {
    if (!model) return;
    elapsed += dt;
    if (sway) {
      model.rotation.z = Math.sin(elapsed * 1.3) * 0.14;
      model.rotation.x = Math.sin(elapsed * 0.7) * 0.05;
      model.position.y = (model.userData.basePos ? model.userData.basePos.y : 0) + Math.abs(Math.sin(elapsed * 1.3)) * 0.04;
      model.updateMatrixWorld(true);
    }
    if (handle) {
      try { handle.step(dt); } catch (e) { lastError = String((e && e.message) || e); }
    }
  },

  _state: function () {
    return {
      model: modelName,
      attached: !!handle,
      bones: handle && handle.sys && handle.sys.boneList ? handle.sys.boneList.length : 0,
      passes: modelName && MODELS[modelName] ? MODELS[modelName].passes : null,
      status: statusText,
      error: lastError,
    };
  },
};

Lab.labs.fsmp = lab;
})();
