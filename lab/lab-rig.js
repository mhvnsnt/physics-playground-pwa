/* Physics Playground — LAB: Rig & IK.
 * Uses lab/core/rig.js: semantic bone-role mapping (Rigify / Mixamo /
 * Auto-Rig Pro / Quaternius names) shown as a table, a skeleton overlay,
 * and analytic two-bone foot IK driven by sliders (lift / step / spread). */
(function () {
'use strict';
if (!window.PhysicsLab || !window.RigCore) return;
var Lab = window.PhysicsLab;
var THREE = window.THREE;

var model = null, map = {}, bonesByName = {}, helper = null, markers = [];
var legs = [];   // {side, up, lo, ft, lift, fwd, out}
var params = { ik: true, skeleton: false, lift: { left: 0, right: 0 }, fwd: { left: 0, right: 0 } };
var _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
var _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _d1 = new THREE.Vector3(), _d2 = new THREE.Vector3();
var height = 1, noChain = [];

function arr(v) { return [v.x, v.y, v.z]; }
function rotateBoneToward(bone, from, to) {
  /* rotate bone (world) so direction `from` becomes `to` */
  _d1.copy(from).normalize(); _d2.copy(to).normalize();
  if (_d1.lengthSq() < 1e-12 || _d2.lengthSq() < 1e-12) return;
  _q.setFromUnitVectors(_d1, _d2);
  bone.getWorldQuaternion(_q2);
  _q2.premultiply(_q);
  bone.parent.getWorldQuaternion(_q);
  bone.quaternion.copy(_q.invert().multiply(_q2));
  bone.updateMatrixWorld(true);
}
function restLeg(L) {
  [L.up, L.lo, L.ft].forEach(function (b) {
    if (b.userData.restQuat) b.quaternion.copy(b.userData.restQuat);
  });
}
function solveLeg(L) {
  restLeg(L);
  model.updateMatrixWorld(true);
  L.up.getWorldPosition(_a); L.lo.getWorldPosition(_b); L.ft.getWorldPosition(_c);
  var lift = params.lift[L.side] * L.len * 0.6, fwd = params.fwd[L.side] * L.len * 0.5;
  if (!lift && !fwd) { L.marker.position.copy(_c); return; }
  /* model-space forward/up mapped to world */
  var up = new THREE.Vector3(0, 1, 0).transformDirection(model.matrixWorld);
  var fw = new THREE.Vector3(0, 0, 1).transformDirection(model.matrixWorld);
  var t = _c.clone().addScaledVector(up, lift).addScaledVector(fw, fwd);
  var pole = _b.clone().addScaledVector(fw, L.len);
  var r = RigCore.twoBoneIK(arr(_a), arr(_b), arr(_c), arr(t), arr(pole));
  var mid = new THREE.Vector3().fromArray(r.mid), end = new THREE.Vector3().fromArray(r.end);
  rotateBoneToward(L.up, _b.clone().sub(_a), mid.clone().sub(_a));
  L.lo.getWorldPosition(_b); L.ft.getWorldPosition(_c);
  rotateBoneToward(L.lo, _c.clone().sub(_b), end.clone().sub(_b));
  L.marker.position.copy(t);
}

function buildTable(el) {
  var wrap = document.createElement('div');
  wrap.className = 'rig-table';
  var roles = Object.keys(map).sort();
  var head = document.createElement('p');
  head.className = 'lab-note';
  head.textContent = roles.length + ' body roles mapped from ' + Object.keys(bonesByName).length + ' bones';
  wrap.appendChild(head);
  var dl = document.createElement('dl');
  roles.forEach(function (r) {
    var dt = document.createElement('dt'); dt.textContent = r;
    var dd = document.createElement('dd'); dd.textContent = map[r];
    dl.appendChild(dt); dl.appendChild(dd);
  });
  wrap.appendChild(dl);
  el.appendChild(wrap);
}

var ctxRef = null, controlsEl = null;
var lab = {
  title: 'Rig & IK',
  hint: '<b>Bone roles</b> are auto-mapped from the rig · use the sliders to <b>lift / step</b> each foot with two-bone IK.',
  enter: function (ctx) {
    ctxRef = ctx; model = ctx.model; map = {}; bonesByName = {}; legs = [];
    if (!model) { ctx.toast('Load a model first'); return; }
    model.traverse(function (o) { if (o.isBone && !bonesByName[o.name]) bonesByName[o.name] = o; });
    map = RigCore.analyze(Object.keys(bonesByName));
    var box = Lab.boxOf ? Lab.boxOf(model) : new THREE.Box3().setFromObject(model);
    height = Math.max(box.max.y - box.min.y, 0.1);
    var byRole = {};
    Object.keys(bonesByName).forEach(function (n) { var r = RigCore.classify(n); (byRole[r] = byRole[r] || []).push(bonesByName[n]); });
    function isAnc(a, b) { for (var p = b.parent; p; p = p.parent) if (p === a) return true; return false; }
    noChain = [];
    ['left', 'right'].forEach(function (side) {
      /* need a real parent chain: upper -> lower -> foot (some exports flatten it) */
      var ups = byRole[side + 'UpperLeg'] || [], los = byRole[side + 'LowerLeg'] || [], fts = byRole[side + 'Foot'] || [];
      var up = null, lo = null, ft = null;
      ups.forEach(function (u) { los.forEach(function (l) { fts.forEach(function (f) {
        if (!up && isAnc(u, l) && isAnc(l, f)) { up = u; lo = l; ft = f; }
      }); }); });
      if (!up) { if (ups.length && los.length && fts.length) noChain.push(side); return; }
      model.updateMatrixWorld(true);
      var pa = up.getWorldPosition(new THREE.Vector3()), pb = lo.getWorldPosition(new THREE.Vector3()), pc = ft.getWorldPosition(new THREE.Vector3());
      var mk = new THREE.Mesh(new THREE.SphereGeometry(height * 0.018, 12, 8),
        new THREE.MeshBasicMaterial({ color: side === 'left' ? 0x58a6ff : 0xf778ba, depthTest: false }));
      mk.renderOrder = 10;
      ctx.scene.add(mk); markers.push(mk);
      legs.push({ side: side, up: up, lo: lo, ft: ft, marker: mk, len: pa.distanceTo(pb) + pb.distanceTo(pc) });
    });
    helper = new THREE.SkeletonHelper(model);
    helper.visible = params.skeleton;
    ctx.scene.add(helper);
    if (controlsEl) { controlsEl.innerHTML = ''; buildControls(controlsEl); }
    ctx.toast(Object.keys(map).length + ' roles · ' + legs.length + ' IK legs');
  },
  exit: function () {
    legs.forEach(restLeg);
    markers.forEach(function (m) { m.parent && m.parent.remove(m); m.geometry.dispose(); m.material.dispose(); });
    markers = []; legs = [];
    if (helper) { helper.parent && helper.parent.remove(helper); helper = null; }
    model = null; ctxRef = null; controlsEl = null;
  },
  buildControls: function (el) { controlsEl = el; buildControls(el); },
  update: function () {
    if (!model) return;
    for (var i = 0; i < legs.length; i++) {
      if (params.ik) solveLeg(legs[i]);
      else { restLeg(legs[i]); }
      legs[i].marker.visible = params.ik;
    }
  }
};
function buildControls(el) {
  var ui = Lab.ui;
  if (!model) { ui.note(el, 'Loading model…'); return; }
  if (legs.length) {
    legs.forEach(function (L) {
      var nm = L.side === 'left' ? 'Left' : 'Right';
      ui.slider(el, nm + ' foot lift', 0, 1, 0.01, params.lift[L.side], function (v) { params.lift[L.side] = v; });
      ui.slider(el, nm + ' foot step', -1, 1, 0.01, params.fwd[L.side], function (v) { params.fwd[L.side] = v; });
    });
  } else if (noChain.length) {
    ui.note(el, 'Foot IK unavailable: this export has leg bones, but they are not parented thigh → shin → foot (e.g. Auto-Rig Pro export without hierarchy). Re-export with a connected deform hierarchy (ARP "Game Engine" / "Humanoid") to enable IK.');
  } else ui.note(el, 'No upper-leg / lower-leg / foot bones found in this rig.');
  var r = ui.row(el);
  if (legs.length) {
    var ikb = ui.button(r, 'IK: on', function (on, b) { params.ik = on; b.textContent = on ? 'IK: on' : 'IK: off'; }, true);
    ikb.setAttribute('aria-pressed', String(params.ik));
    ui.button(r, 'Reset feet', function () {
      params.lift.left = params.lift.right = params.fwd.left = params.fwd.right = 0;
      el.querySelectorAll('input[type=range]').forEach(function (i) { i.value = 0; i.dispatchEvent(new Event('input')); });
    });
  }
  var sk = ui.button(r, 'Skeleton: off', function (on, b) {
    params.skeleton = on; if (helper) helper.visible = on;
    b.textContent = on ? 'Skeleton: on' : 'Skeleton: off';
  }, true);
  sk.setAttribute('aria-pressed', String(params.skeleton));
  if (params.skeleton) sk.textContent = 'Skeleton: on';
  buildTable(el);
}
lab._state = function () {
  var out = { roles: Object.keys(map).length, legs: legs.length, noChain: noChain.length, feet: {} };
  legs.forEach(function (L) { L.ft.getWorldPosition(_c); out.feet[L.side] = _c.y; });
  return out;
};
Lab.labs.rig = lab;
})();
