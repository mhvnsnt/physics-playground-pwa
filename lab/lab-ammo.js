/* Physics Playground — LAB: Ammo Probe.
 * Runs the vendored Ammo.js (kripken build) through its paces in the live
 * app and shows, empirically, which Bullet classes the build exports.
 * No model needed: this lab probes the engine, not a body.
 * Verdict (measured 2026-11-17, node probe + this lab): btDeformable*
 * classes are ABSENT — the custom Bullet deformable build is DROPPED
 * (C-18, see W10-REPORT.md). Soft-body (btSoftBody + helpers) IS present
 * and constructs + steps cleanly. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;

var lastProbe = null;
var lastError = null;
var preEl = null;

function verdictLines(p) {
  var lines = [];
  lines.push('Ammo exports: ' + p.totalExports);
  lines.push('btDeformable* classes: ' + (p.deformable.length ? p.deformable.join(', ') : 'NONE — absent from this build'));
  lines.push('btSoftBody: ' + (p.hasBtSoftBody ? 'yes' : 'NO'));
  lines.push('btSoftBodyHelpers: ' + (p.hasBtSoftBodyHelpers ? 'yes' : 'NO'));
  lines.push('btSoftBodyWorldInfo: ' + (p.hasBtSoftBodyWorldInfo ? 'yes' : 'NO'));
  lines.push('btSoftRigidDynamicsWorld: ' + (p.hasBtSoftRigidDynamicsWorld ? 'yes' : 'NO'));
  lines.push('btGeneric6DofSpringConstraint: ' + (p.hasBtGeneric6DofSpringConstraint ? 'yes' : 'NO'));
  lines.push('smoke: ' + JSON.stringify(p.smoke));
  lines.push('');
  lines.push('VERDICT: ' + (p.deformable.length
    ? 'deformable classes present — C-18 decision must be revisited.'
    : 'no btDeformable in this build — custom Bullet deformable build DROPPED (C-18). Soft-body covers the deformable need alongside FSMP + XPBD.'));
  return lines.join('\n');
}

var lab = {
  title: 'Ammo Probe',
  hint: 'Probe the vendored Ammo.js build: which Bullet classes it really exports.',

  enter: function (ctx) {
    if (lastProbe) { render(); return; }
    ctx.toast('Tap Run probe to load Ammo and test it');
  },

  exit: function () { preEl = null; },

  buildControls: function (el, ctx) {
    var ui = Lab.ui;
    ui.note(el, 'Loads the vendored Ammo.js (kripken build) and reports, from its actual exports, whether btDeformable* exists — plus a soft-body smoke test. No model needed.');
    var r = ui.row(el);
    ui.button(r, 'Run probe', function () {
      lastError = null;
      render('Probing… (loading Ammo.js)');
      if (!window.AmmoLoader) { lastError = 'AmmoLoader not loaded — PerfLoad physics group did not include lab/core/ammo-loader.js'; render(); return; }
      window.AmmoLoader.load().then(function (Ammo) {
        lastProbe = window.AmmoLoader.probe(Ammo);
        render();
      }).catch(function (e) {
        lastError = String((e && e.message) || e);
        render();
      });
    });
    var pre = document.createElement('pre');
    pre.id = 'ammoProbeOut';
    pre.style.whiteSpace = 'pre-wrap';
    pre.style.wordBreak = 'break-word';
    el.appendChild(pre);
    preEl = pre;
    render();
  },

  _state: function () {
    return lastProbe ? { probe: lastProbe, error: lastError } : { probe: null, error: lastError };
  },
};

function render(msg) {
  if (!preEl) return;
  if (msg) { preEl.textContent = msg; return; }
  if (lastError) { preEl.textContent = 'PROBE FAILED: ' + lastError; return; }
  if (!lastProbe) { preEl.textContent = 'No probe run yet.'; return; }
  preEl.textContent = verdictLines(lastProbe);
}

Lab.labs.ammo = lab;
})();
