/* Physics Playground — LAB: Rig & IK (Studio upgrade).
 * Bone-role table (RigCore), skeleton overlay, and parametric foot IK
 * (lift / step sliders, analytic two-bone) — plus the studio layer:
 *  - FABRIK drag posing: grab a hand / foot handle and the arm / leg chain
 *    follows (core/rig.js fabrik, Aristidou et al.), pole = rest elbow /
 *    knee position so chains keep their natural bend.
 *  - Per-chain IK / FK toggle (FK = per-bone rotation sliders from rest).
 *  - Pin elbow / knee: the pinned joint stays put; only the segment beyond
 *    it moves when the end is dragged.
 *  - Mirror Pose (via lab/core/humanoid.js canonical pairs), Pose Library
 *    (localStorage + JSON export / import), and Timeline-lite: pose keys on
 *    a looping timeline, slerp playback, onion-skin ghost of the last key. */
(function () {
'use strict';
if (!window.PhysicsLab || !window.RigCore) return;
var Lab = window.PhysicsLab;
var THREE = window.THREE;
var HC = window.HumanoidCore || null;

var model = null, map = {}, bonesByName = {}, helper = null, handles = [];
var chains = [];  // {key,kind,side,up,lo,end,len1,len2,target,dragged,mode,pinned,fk}
var humanoid = {}; // canonical -> bone (HumanoidCore)
var params = { skeleton: false, lift: { left: 0, right: 0 }, fwd: { left: 0, right: 0 } };
var height = 1, noChain = [];
var drag = null;  // {chain, plane}
var poses = {};   // name -> pose {boneName:[x,y,z,w]}
var POSE_KEY = 'pplab.poseLibrary.v1';
var timeline = { keys: [], duration: 4, playhead: 0, playing: false, t: 0, ghost: false };
var ghostObj = null;

var _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
var _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _d1 = new THREE.Vector3(), _d2 = new THREE.Vector3();
var _v = new THREE.Vector3();

function arr(v) { return [v.x, v.y, v.z]; }
function rotateBoneToward(bone, from, to) {
  _d1.copy(from).normalize(); _d2.copy(to).normalize();
  if (_d1.lengthSq() < 1e-12 || _d2.lengthSq() < 1e-12) return;
  _q.setFromUnitVectors(_d1, _d2);
  bone.getWorldQuaternion(_q2);
  _q2.premultiply(_q);
  bone.parent.getWorldQuaternion(_q);
  bone.quaternion.copy(_q.invert().multiply(_q2));
  bone.updateMatrixWorld(true);
}
function restChain(C) {
  [C.up, C.lo, C.end].forEach(function (b) { if (b.userData.restQuat) b.quaternion.copy(b.userData.restQuat); });
}
function chainByKey(k) { for (var i = 0; i < chains.length; i++) if (chains[i].key === k) return chains[i]; return null; }
function syncTarget(C) {
  model.updateMatrixWorld(true);
  C.end.getWorldPosition(C.target);
  C.dragged = true;
}
function syncAllTargets() { chains.forEach(syncTarget); chains.forEach(function (C) { C.dragged = false; }); }

/* ---------- FABRIK drag solve (also used by the slider-free test hook) --- */
function solveDrag(C) {
  restChain(C);
  model.updateMatrixWorld(true);
  C.up.getWorldPosition(_a); C.lo.getWorldPosition(_b); C.end.getWorldPosition(_c);
  if (C.pinned) {
    /* mid joint pinned at its rest spot: only the far segment rotates,
     * target clamped onto the sphere of radius len2 around the joint. */
    _v.copy(C.target).sub(_b);
    var d = _v.length();
    if (d > C.len2) _v.multiplyScalar(C.len2 / d);
    if (d > 1e-9) rotateBoneToward(C.lo, _c.clone().sub(_b), _v);
    return;
  }
  var pts = RigCore.fabrik([arr(_a), arr(_b), arr(_c)], [C.len1, C.len2], arr(C.target), arr(_b), 10);
  var mid = new THREE.Vector3().fromArray(pts[1]), end = new THREE.Vector3().fromArray(pts[2]);
  rotateBoneToward(C.up, _b.clone().sub(_a), mid.clone().sub(_a));
  C.lo.getWorldPosition(_b); C.end.getWorldPosition(_c);
  rotateBoneToward(C.lo, _c.clone().sub(_b), end.clone().sub(_b));
}
/* legacy parametric foot IK (lift / step sliders) */
function solveLegSlider(C) {
  restChain(C);
  model.updateMatrixWorld(true);
  C.up.getWorldPosition(_a); C.lo.getWorldPosition(_b); C.end.getWorldPosition(_c);
  var lift = params.lift[C.side] * C.len * 0.6, fwd = params.fwd[C.side] * C.len * 0.5;
  if (!lift && !fwd) return;
  var up = new THREE.Vector3(0, 1, 0).transformDirection(model.matrixWorld);
  var fw = new THREE.Vector3(0, 0, 1).transformDirection(model.matrixWorld);
  var t = _c.clone().addScaledVector(up, lift).addScaledVector(fw, fwd);
  var pole = _b.clone().addScaledVector(fw, C.len);
  var r = RigCore.twoBoneIK(arr(_a), arr(_b), arr(_c), arr(t), arr(pole));
  var mid = new THREE.Vector3().fromArray(r.mid), end = new THREE.Vector3().fromArray(r.end);
  rotateBoneToward(C.up, _b.clone().sub(_a), mid.clone().sub(_a));
  C.lo.getWorldPosition(_b); C.end.getWorldPosition(_c);
  rotateBoneToward(C.lo, _c.clone().sub(_b), end.clone().sub(_b));
}
function applyFK(C) {
  var e = new THREE.Euler(), q = new THREE.Quaternion();
  [['up', C.fkUp], ['lo', C.fkLo]].forEach(function (pair) {
    var b = C[pair[0]], deg = pair[1];
    if (!b.userData.restQuat) return;
    e.set(THREE.MathUtils.degToRad(deg[0]), THREE.MathUtils.degToRad(deg[1]), THREE.MathUtils.degToRad(deg[2]));
    q.setFromEuler(e);
    b.quaternion.copy(b.userData.restQuat).multiply(q);
  });
  model.updateMatrixWorld(true);
}

/* ---------- poses: capture / apply / mirror ---------- */
function capturePose() {
  var p = {};
  Object.keys(bonesByName).forEach(function (n) {
    var q = bonesByName[n].quaternion;
    p[n] = [q.x, q.y, q.z, q.w];
  });
  return p;
}
function applyPose(p) {
  if (!p) return;
  Object.keys(p).forEach(function (n) {
    var b = bonesByName[n];
    if (b && p[n].length === 4) b.quaternion.set(p[n][0], p[n][1], p[n][2], p[n][3]);
  });
  model.updateMatrixWorld(true);
  syncAllTargets();
}
function mirrorQuat(q) { return new THREE.Quaternion(q.x, -q.y, -q.z, q.w); }
function mirrorPose() {
  if (!HC || !Object.keys(humanoid).length) { ctxRef && ctxRef.toast('No humanoid map for mirror'); return; }
  var snap = {};
  Object.keys(humanoid).forEach(function (c) { snap[c] = humanoid[c].quaternion.clone(); });
  Object.keys(snap).forEach(function (c) {
    var twin = HC.mirrorName(c), target = humanoid[twin];
    if (target) target.quaternion.copy(mirrorQuat(snap[c]));
    else if (twin === c) humanoid[c].quaternion.copy(mirrorQuat(snap[c]));
  });
  model.updateMatrixWorld(true);
  syncAllTargets();
  ctxRef && ctxRef.toast('Pose mirrored (approx — depends on rig local axes)');
}

/* ---------- timeline ---------- */
function snapshotLines(pose) {
  var saved = capturePose();
  applyPose(pose);
  var pts = [];
  Object.keys(bonesByName).forEach(function (n) {
    var b = bonesByName[n];
    if (b.parent && b.parent.isBone) {
      b.parent.getWorldPosition(_a); b.getWorldPosition(_b);
      pts.push(_a.x, _a.y, _a.z, _b.x, _b.y, _b.z);
    }
  });
  applyPose(saved);
  return new Float32Array(pts);
}
function refreshGhost() {
  if (!ghostObj) return;
  var key = timeline.keys.length > 1 ? timeline.keys[timeline.keys.length - 2] : timeline.keys[0];
  ghostObj.visible = !!(timeline.ghost && key);
  if (!key) return;
  ghostObj.geometry.dispose();
  ghostObj.geometry = new THREE.BufferGeometry();
  ghostObj.geometry.setAttribute('position', new THREE.BufferAttribute(snapshotLines(key.pose), 3));
}
function timelineApply() {
  var ks = timeline.keys;
  if (ks.length < 2) { if (ks.length === 1) applyPose(ks[0].pose); return; }
  var t = timeline.t % timeline.duration;
  var a = ks[ks.length - 1], b = ks[0], span = timeline.duration - a.t + b.t;
  for (var i = 0; i < ks.length; i++) {
    var n = ks[(i + 1) % ks.length];
    var segLen = (n.t - ks[i].t + timeline.duration) % timeline.duration;
    var local = (t - ks[i].t + timeline.duration) % timeline.duration;
    if (local <= segLen || segLen === 0) { a = ks[i]; b = n; span = segLen || 1; t = local; break; }
  }
  var alpha = Math.min(Math.max(t / span, 0), 1);
  var qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
  Object.keys(a.pose).forEach(function (n) {
    var bone = bonesByName[n], pb = b.pose[n];
    if (!bone || !pb) return;
    qa.set(a.pose[n][0], a.pose[n][1], a.pose[n][2], a.pose[n][3]);
    qb.set(pb[0], pb[1], pb[2], pb[3]);
    qa.slerp(qb, alpha);
    bone.quaternion.copy(qa);
  });
  model.updateMatrixWorld(true);
}

/* ---------- role table (original feature) ---------- */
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
function loadPoses() {
  poses = {};
  try { var raw = localStorage.getItem(POSE_KEY); if (raw) poses = JSON.parse(raw) || {}; } catch (e) {}
}
function savePoses() { try { localStorage.setItem(POSE_KEY, JSON.stringify(poses)); } catch (e) {} }

var lab = {
  title: 'Rig & IK',
  hint: '<b>Drag a hand / foot handle</b> to pose with FABRIK IK · per-chain <b>IK/FK</b> + <b>pin</b> · Mirror, Pose Library and Timeline below.',
  enter: function (ctx) {
    ctxRef = ctx; model = ctx.model; map = {}; bonesByName = {}; chains = []; handles = [];
    humanoid = {}; timeline.keys = []; timeline.playing = false;
    loadPoses();
    if (!model) { ctx.toast('Load a model first'); return; }
    model.traverse(function (o) { if (o.isBone && !bonesByName[o.name]) bonesByName[o.name] = o; });
    map = RigCore.analyze(Object.keys(bonesByName));
    if (HC) humanoid = HC.resolve(model);
    var box = Lab.boxOf ? Lab.boxOf(model) : new THREE.Box3().setFromObject(model);
    height = Math.max(box.max.y - box.min.y, 0.1);
    var byRole = {};
    Object.keys(bonesByName).forEach(function (n) { var r = RigCore.classify(n); (byRole[r] = byRole[r] || []).push(bonesByName[n]); });
    /* prefer deform bones (DEF-) over control bones (ORG-/MCH-/tweak/_ik)
     * when picking chain members — posing must drive the deform rig, and
     * HumanoidCore.resolve makes the same choice, so both see one bone. */
    function prefScore(name) {
      if (/^DEF-/i.test(name)) return 0;
      if (/^(MCH-|ORG-|VIS_|c_)|(_ik|_fk|_tweak|_parent)/i.test(name)) return 3;
      if (/^ORG-/i.test(name)) return 2;
      return 1;
    }
    Object.keys(byRole).forEach(function (r) {
      byRole[r].sort(function (a, b) { return prefScore(a.name) - prefScore(b.name) || a.name.length - b.name.length; });
    });
    function isAnc(a, b) { for (var p = b.parent; p; p = p.parent) if (p === a) return true; return false; }
    noChain = [];
    function addChain(kind, side, upRole, loRole, endRole) {
      var ups = byRole[side + upRole] || [], los = byRole[side + loRole] || [], ends = byRole[side + endRole] || [];
      var up = null, lo = null, en = null;
      ups.forEach(function (u) { los.forEach(function (l) { ends.forEach(function (f) {
        if (!up && isAnc(u, l) && isAnc(l, f)) { up = u; lo = l; en = f; }
      }); }); });
      if (!up) { if (ups.length && los.length && ends.length) noChain.push(side + kind); return; }
      model.updateMatrixWorld(true);
      var pa = up.getWorldPosition(new THREE.Vector3()), pb = lo.getWorldPosition(new THREE.Vector3()), pc = en.getWorldPosition(new THREE.Vector3());
      var handle = new THREE.Mesh(new THREE.SphereGeometry(height * 0.022, 14, 10),
        new THREE.MeshBasicMaterial({ color: kind === 'arm' ? 0xffb454 : (side === 'left' ? 0x58a6ff : 0xf778ba), depthTest: false }));
      handle.renderOrder = 11;
      handle.position.copy(pc);
      ctx.scene.add(handle); handles.push(handle);
      var C = { key: side + (kind === 'arm' ? 'Arm' : 'Leg'), kind: kind, side: side, up: up, lo: lo, end: en,
        len1: pa.distanceTo(pb), len2: pb.distanceTo(pc), len: pa.distanceTo(pb) + pb.distanceTo(pc),
        target: pc.clone(), dragged: false, mode: 'ik', pinned: false,
        fkUp: [0, 0, 0], fkLo: [0, 0, 0], handle: handle };
      handle.userData.chain = C;
      chains.push(C);
    }
    ['left', 'right'].forEach(function (side) {
      addChain('leg', side, 'UpperLeg', 'LowerLeg', 'Foot');
      addChain('arm', side, 'UpperArm', 'LowerArm', 'Hand');
    });
    helper = new THREE.SkeletonHelper(model);
    helper.visible = params.skeleton;
    ctx.scene.add(helper);
    ghostObj = new THREE.LineSegments(new THREE.BufferGeometry(),
      new THREE.LineBasicMaterial({ color: 0x58a6ff, transparent: true, opacity: 0.4, depthTest: false }));
    ghostObj.renderOrder = 9;
    ghostObj.visible = false;
    ghostObj.frustumCulled = false;
    ctx.scene.add(ghostObj);
    if (controlsEl) { controlsEl.innerHTML = ''; buildControlsUI(controlsEl); }
    ctx.toast(Object.keys(map).length + ' roles · ' + chains.length + ' IK chains');
  },
  exit: function () {
    chains.forEach(restChain);
    handles.forEach(function (m) { m.parent && m.parent.remove(m); m.geometry.dispose(); m.material.dispose(); });
    handles = []; chains = []; drag = null;
    if (helper) { helper.parent && helper.parent.remove(helper); helper = null; }
    if (ghostObj) { ghostObj.parent && ghostObj.parent.remove(ghostObj); ghostObj.geometry.dispose(); ghostObj.material.dispose(); ghostObj = null; }
    timeline.playing = false;
    model = null; ctxRef = null; controlsEl = null;
  },
  onPointerDown: function (e, ndc, raycaster) {
    if (!chains.length) return false;
    var hits = raycaster.intersectObjects(handles, false);
    if (!hits.length) return false;
    var C = hits[0].object.userData.chain;
    if (!C || C.mode !== 'ik') return false;
    var n = new THREE.Vector3();
    ctxRef.camera.getWorldDirection(n);
    drag = { chain: C, plane: new THREE.Plane().setFromNormalAndCoplanarPoint(n, hits[0].object.position) };
    return true;
  },
  onPointerMove: function (e, ndc, raycaster) {
    if (!drag) return;
    var p = new THREE.Vector3();
    if (raycaster.ray.intersectPlane(drag.plane, p)) {
      drag.chain.target.copy(p);
      drag.chain.dragged = true;
    }
  },
  onPointerUp: function () { drag = null; },
  buildControls: function (el) { controlsEl = el; buildControlsUI(el); },
  update: function (dt) {
    if (!model) return;
    if (timeline.playing && timeline.keys.length) {
      timeline.t = (timeline.t + dt) % timeline.duration;
      timelineApply();
    } else {
      chains.forEach(function (C) {
        if (C.mode === 'fk') { applyFK(C); return; }
        if (C.kind === 'leg' && !C.dragged && !C.pinned) solveLegSlider(C);
        else if (C.dragged || C.pinned) solveDrag(C);
        else restChain(C);
      });
    }
    model.updateMatrixWorld(true);
    chains.forEach(function (C) {
      C.end.getWorldPosition(C.handle.position);
      C.handle.visible = C.mode === 'ik';
    });
  }
};

function rebuild() { if (controlsEl) { controlsEl.innerHTML = ''; buildControlsUI(controlsEl); } }

function buildControlsUI(el) {
  var ui = Lab.ui;
  if (!model) { ui.note(el, 'Loading model…'); return; }
  if (!chains.length) {
    if (noChain.length) ui.note(el, 'IK unavailable: this export has limb bones, but they are not parented upper → lower → end (e.g. Auto-Rig Pro export without hierarchy). Re-export with a connected deform hierarchy to enable IK.');
    else ui.note(el, 'No arm / leg bone chains found in this rig.');
  }
  /* per-chain mode + pin */
  chains.forEach(function (C) {
    var nm = (C.side === 'left' ? 'Left ' : 'Right ') + (C.kind === 'arm' ? 'arm' : 'leg');
    var r = ui.row(el);
    var modeB = ui.button(r, nm + ': IK', function (on, b) {
      C.mode = on ? 'fk' : 'ik';
      if (C.mode === 'ik') syncTarget(C);
      b.textContent = nm + (on ? ': FK' : ': IK');
      rebuild();
    }, true);
    modeB.setAttribute('aria-pressed', String(C.mode === 'fk'));
    if (C.mode === 'fk') modeB.textContent = nm + ': FK';
    var pinB = ui.button(r, 'Pin ' + (C.kind === 'arm' ? 'elbow' : 'knee'), function (on, b) {
      C.pinned = on;
      b.textContent = (on ? 'Pinned ' : 'Pin ') + (C.kind === 'arm' ? 'elbow' : 'knee');
    }, true);
    pinB.setAttribute('aria-pressed', String(C.pinned));
    if (C.pinned) pinB.textContent = 'Pinned ' + (C.kind === 'arm' ? 'elbow' : 'knee');
    if (C.mode === 'fk') {
      [['up', 'Upper'], ['lo', 'Lower']].forEach(function (pair) {
        var deg = pair[0] === 'up' ? C.fkUp : C.fkLo;
        ['X', 'Y', 'Z'].forEach(function (ax, i) {
          ui.slider(el, nm + ' ' + pair[1] + ' ' + ax, -180, 180, 1, deg[i], function (v) { deg[i] = v; });
        });
      });
    }
  });
  /* legacy leg sliders (IK-mode legs only) */
  var legIk = chains.filter(function (C) { return C.kind === 'leg' && C.mode === 'ik'; });
  legIk.forEach(function (C) {
    var nm = C.side === 'left' ? 'Left' : 'Right';
    ui.slider(el, nm + ' foot lift', 0, 1, 0.01, params.lift[C.side], function (v) { params.lift[C.side] = v; C.dragged = false; });
    ui.slider(el, nm + ' foot step', -1, 1, 0.01, params.fwd[C.side], function (v) { params.fwd[C.side] = v; C.dragged = false; });
  });
  var r = ui.row(el);
  if (legIk.length) ui.button(r, 'Reset feet', function () {
    params.lift.left = params.lift.right = params.fwd.left = params.fwd.right = 0;
    chains.forEach(function (C) { C.dragged = false; });
    rebuild();
  });
  var sk = ui.button(r, 'Skeleton: off', function (on, b) {
    params.skeleton = on; if (helper) helper.visible = on;
    b.textContent = on ? 'Skeleton: on' : 'Skeleton: off';
  }, true);
  sk.setAttribute('aria-pressed', String(params.skeleton));
  if (params.skeleton) sk.textContent = 'Skeleton: on';
  ui.button(r, 'Mirror pose', function () { mirrorPose(); });

  /* ---- Pose Library ---- */
  ui.note(el, 'Pose Library (saved in this browser)');
  var pr = ui.row(el);
  ui.button(pr, 'Save pose', function () {
    var name = window.prompt('Pose name:', 'Pose ' + (Object.keys(poses).length + 1));
    if (!name) return;
    poses[name] = capturePose();
    savePoses(); rebuild();
    ctxRef && ctxRef.toast('Pose saved: ' + name);
  });
  ui.button(pr, 'Export JSON', function () {
    var blob = new Blob([JSON.stringify(poses, null, 1)], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'pose-library.json'; a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
  });
  var impBtn = ui.button(pr, 'Import JSON', function () { impFile.click(); });
  var impFile = document.createElement('input');
  impFile.type = 'file'; impFile.accept = '.json,application/json'; impFile.hidden = true;
  impFile.addEventListener('change', function () {
    var f = impFile.files[0]; if (!f) return;
    f.text().then(function (txt) {
      try { var j = JSON.parse(txt); Object.keys(j).forEach(function (k) { poses[k] = j[k]; }); savePoses(); rebuild(); ctxRef && ctxRef.toast('Poses imported'); }
      catch (e) { ctxRef && ctxRef.toast('Import failed: not a pose JSON'); }
    });
    impFile.value = '';
  });
  el.appendChild(impFile);
  Object.keys(poses).sort().forEach(function (name) {
    var rowEl = ui.row(el);
    var applyB = ui.button(rowEl, name, function () { applyPose(poses[name]); ctxRef && ctxRef.toast('Pose applied: ' + name); });
    applyB.style.flex = '1';
    ui.button(rowEl, 'Delete', function () { delete poses[name]; savePoses(); rebuild(); });
  });

  /* ---- Timeline-lite ---- */
  ui.note(el, 'Timeline — capture pose keys, play loops with slerp; ghost = previous key');
  ui.slider(el, 'Loop seconds', 2, 8, 0.5, timeline.duration, function (v) { timeline.duration = v; });
  ui.slider(el, 'Playhead (s)', 0, timeline.duration, 0.05, timeline.playhead, function (v) { timeline.playhead = v; });
  var tr = ui.row(el);
  ui.button(tr, 'Capture key', function () {
    var t = Math.round(timeline.playhead * 20) / 20;
    var prev = timeline.keys.filter(function (k) { return Math.abs(k.t - t) < 0.03; })[0];
    if (prev) prev.pose = capturePose();
    else { timeline.keys.push({ t: t, pose: capturePose() }); timeline.keys.sort(function (a, b) { return a.t - b.t; }); }
    refreshGhost(); rebuild();
    ctxRef && ctxRef.toast('Key at ' + t.toFixed(2) + 's · ' + timeline.keys.length + ' keys');
  });
  var playB = ui.button(tr, 'Play', function (on, b) {
    timeline.playing = on; timeline.t = 0;
    b.textContent = on ? 'Stop' : 'Play';
  }, true);
  playB.setAttribute('aria-pressed', String(timeline.playing));
  ui.button(tr, 'Delete last key', function () { timeline.keys.pop(); refreshGhost(); rebuild(); });
  var ghB = ui.button(tr, 'Ghost: off', function (on, b) {
    timeline.ghost = on; refreshGhost();
    b.textContent = on ? 'Ghost: on' : 'Ghost: off';
  }, true);
  ghB.setAttribute('aria-pressed', String(timeline.ghost));
  ui.note(el, timeline.keys.length + ' key(s). Pin note: a pinned elbow/knee stays at its rest spot — only the segment past it follows the handle (full pin-anywhere needs a longer solver chain).');

  buildTable(el);
}
lab._state = function () {
  var out = { roles: Object.keys(map).length, legs: chains.filter(function (c) { return c.kind === 'leg'; }).length,
    arms: chains.filter(function (c) { return c.kind === 'arm'; }).length,
    noChain: noChain.length, keys: timeline.keys.length, poses: Object.keys(poses).length, feet: {}, chains: {} };
  chains.forEach(function (C) {
    C.end.getWorldPosition(_c);
    out.chains[C.key] = { mode: C.mode, pinned: C.pinned, end: [_c.x, _c.y, _c.z] };
    if (C.kind === 'leg') out.feet[C.side] = _c.y;
  });
  return out;
};
lab._test = {
  dragTo: function (key, x, y, z) {
    var C = chainByKey(key); if (!C) return false;
    C.target.set(x, y, z); C.dragged = true; solveDrag(C);
    model.updateMatrixWorld(true);
    return true;
  },
  quat: function (canon) {
    var b = humanoid[canon]; if (!b) return null;
    return [b.quaternion.x, b.quaternion.y, b.quaternion.z, b.quaternion.w];
  },
  captureKeyAt: function (t) { timeline.playhead = t; timeline.keys.push({ t: t, pose: capturePose() }); timeline.keys.sort(function (a, b) { return a.t - b.t; }); refreshGhost(); },
  play: function (on) { timeline.playing = !!on; timeline.t = 0; },
  applyPoseName: function (n) { applyPose(poses[n]); },
  savePoseAs: function (n) { poses[n] = capturePose(); savePoses(); },
  mirror: function () { mirrorPose(); }
};
Lab.labs.rig = lab;
})();
