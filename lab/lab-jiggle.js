/* Physics Playground — LAB: Jiggle Bones.
 * Port of the jiggle-bone / secondary-motion systems from the React labs
 * (skeletal jiggle-bone dynamics in Scene.tsx of the funnel-and-rod sim +
 * the XPBD secondary-motion/jiggle layer of physics-sandbox-playground),
 * reimplemented natively: each auto-detected bone chain is simulated as a
 * verlet rope anchored at the chain root, and bones are re-posed every
 * frame by aligning their rest direction to the rope. Stable, no blowups. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var CATS = [
  { id: 'breast', label: 'Chest', re: /breast|bust|boob/i, depth: 6 },
  { id: 'butt',   label: 'Butt',  re: /butt|glute|cheek/i, depth: 4 },
  { id: 'thigh',  label: 'Thighs',re: /thigh/i, depth: 1 },
  { id: 'belly',  label: 'Belly', re: /belly|stomach|tummy|abdom/i, depth: 3 },
  { id: 'hair',   label: 'Hair',  re: /hair|ponytail|pigtail|bun/i, depth: 6 },
  { id: 'tail',   label: 'Tail',  re: /tail/i, depth: 6 },
  { id: 'skirt',  label: 'Skirt', re: /skirt/i, depth: 4 }
];

var params = { stiffness: 60, damping: 1.4, gravity: 1.0, procedural: false };
/* Size-adaptive jiggle: per-region size (0.5 = small/firm .. 2.5 = large/soft).
 * Larger regions carry more mass: fewer constraint iterations (softer),
 * less damping (longer settle) and more gravity sag. 1.0 = old behaviour. */
var sizes = { breast: 1, butt: 1, thigh: 1, belly: 1, hair: 1, tail: 1, skirt: 1 };
function sizeFactors(id) {
  var s = sizes[id] == null ? 1 : sizes[id];
  return { iterMul: 1 / s, dampMul: 1 / Math.sqrt(s), gravMul: 0.6 + 0.4 * s };
}
var chains = [];      // {id,label,bones[],pts[],lens[],restDirs[],restQuats[],enabled}
var model = null;
var elapsed = 0;
var downPos = null, downTime = 0;

/* preallocated temps — zero per-frame allocation in the sim loop */
var _v0 = null, _v1 = null, _v2 = null, _q0 = null, _q1 = null, _m0 = null;
function temps(THREE) {
  if (!_v0) {
    _v0 = new THREE.Vector3(); _v1 = new THREE.Vector3(); _v2 = new THREE.Vector3();
    _q0 = new THREE.Quaternion(); _q1 = new THREE.Quaternion();
    _m0 = new THREE.Matrix4();
  }
}

function collectBones(root) {
  var out = [];
  root.traverse(function (o) { if (o.isBone) out.push(o); });
  return out;
}
function childrenBones(b) {
  var out = [];
  for (var i = 0; i < b.children.length; i++) if (b.children[i].isBone) out.push(b.children[i]);
  return out;
}
/* prefer DEF- deform bones on Rigify rigs, then shortest name */
function preferDef(list) {
  list = list.slice().sort(function (a, b) {
    var ad = a.name.indexOf('DEF-') === 0 ? 0 : 1;
    var bd = b.name.indexOf('DEF-') === 0 ? 0 : 1;
    if (ad !== bd) return ad - bd;
    return a.name.length - b.name.length;
  });
  return list;
}

function detectChains(THREE, root) {
  var bones = collectBones(root);
  var used = {};
  var found = [];
  CATS.forEach(function (cat) {
    var cands = preferDef(bones.filter(function (b) {
      return cat.re.test(b.name) && !used[b.name] && !/pole|target|ik|_ik/i.test(b.name);
    }));
    cands.forEach(function (rootBone) {
      if (used[rootBone.name]) return;
      var chainBones = [rootBone];
      used[rootBone.name] = 1;
      var cur = rootBone, depth = 0, maxDepth = cat.depth || 6;
      while (depth < maxDepth) {
        var ch = childrenBones(cur).filter(function (c) { return !used[c.name]; });
        if (ch.length !== 1) break;
        chainBones.push(ch[0]);
        used[ch[0].name] = 1;
        cur = ch[0]; depth++;
      }
      if (chainBones.length >= 1) found.push({ cat: cat, bones: chainBones });
    });
  });
  return found;
}

function buildRope(THREE, chain, model) {
  model.updateMatrixWorld(true);
  var n = chain.bones.length;
  var pts = [], lens = [], restDirs = [], restQuats = [];
  var i, p;
  for (i = 0; i < n; i++) {
    p = new THREE.Vector3();
    chain.bones[i].getWorldPosition(p);
    pts.push({ p: p.clone(), pp: p.clone() });
    restQuats.push(new THREE.Quaternion());
    chain.bones[i].getWorldQuaternion(restQuats[i]);
  }
  for (i = 0; i < n - 1; i++) {
    var d = new THREE.Vector3().subVectors(pts[i + 1].p, pts[i].p);
    var len = Math.max(d.length(), 1e-4);
    lens.push(len);
    restDirs.push(d.multiplyScalar(1 / len));
  }
  /* last bone: extend along its rest world-Y-ish direction (use parent->bone dir of previous, or bone quat Y) */
  var lastDir;
  if (n > 1) lastDir = restDirs[n - 2].clone();
  else {
    lastDir = new THREE.Vector3(0, 1, 0).applyQuaternion(restQuats[0]);
    var pl = lens.length ? lens[0] : 0.1;
    var tip = pts[0].p.clone().addScaledVector(lastDir, pl);
    pts.push({ p: tip.clone(), pp: tip.clone() });
    lens.push(pl);
    restDirs.push(lastDir.clone());
  }
  chain.pts = pts; chain.lens = lens; chain.restDirs = restDirs; chain.restQuats = restQuats;
  chain.enabled = true;
}

var GRAV = -9.8;
function stepRope(chain, dt, iters, dampF, gravScale) {
  var pts = chain.pts, n = pts.length;
  var dt2 = dt * dt;
  var i, it, s;
  for (i = 1; i < n; i++) {
    var pt = pts[i];
    var vx = (pt.p.x - pt.pp.x) * dampF;
    var vy = (pt.p.y - pt.pp.y) * dampF;
    var vz = (pt.p.z - pt.pp.z) * dampF;
    pt.pp.copy(pt.p);
    pt.p.x += vx; pt.p.y += vy + GRAV * gravScale * dt2; pt.p.z += vz;
  }
  for (it = 0; it < iters; it++) {
    /* anchor follows the live bone */
    for (i = 0; i < n - 1; i++) {
      var a = pts[i], b = pts[i + 1], rest = chain.lens[i];
      var dx = b.p.x - a.p.x, dy = b.p.y - a.p.y, dz = b.p.z - a.p.z;
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6;
      var diff = (d - rest) / d;
      if (i === 0) {
        b.p.x -= dx * diff; b.p.y -= dy * diff; b.p.z -= dz * diff;
      } else {
        var f = diff * 0.5;
        a.p.x += dx * f; a.p.y += dy * f; a.p.z += dz * f;
        b.p.x -= dx * f; b.p.y -= dy * f; b.p.z -= dz * f;
      }
    }
  }
}

function poseBones(THREE, chain) {
  temps(THREE);
  var bones = chain.bones, pts = chain.pts, n = bones.length;
  for (var i = 0; i < n; i++) {
    var bone = bones[i];
    _v0.subVectors(pts[i + 1].p, pts[i].p);
    var l = _v0.length();
    if (l < 1e-6) continue;
    _v0.multiplyScalar(1 / l);
    /* align rest dir -> current rope dir, in world space */
    _q0.setFromUnitVectors(chain.restDirs[i], _v0);
    _q1.copy(_q0).multiply(chain.restQuats[i]);       // desired world quat
    bone.parent.getWorldQuaternion(_q0);              // parent world quat
    _q0.invert();
    bone.quaternion.copy(_q0).multiply(_q1);          // -> local
  }
}

function kickAt(point, dir, power, radius) {
  for (var c = 0; c < chains.length; c++) {
    var ch = chains[c];
    if (!ch.enabled) continue;
    for (var i = 1; i < ch.pts.length; i++) {
      var pt = ch.pts[i];
      var dx = pt.p.x - point.x, dy = pt.p.y - point.y, dz = pt.p.z - point.z;
      var d2 = dx * dx + dy * dy + dz * dz;
      if (d2 < radius * radius) {
        var f = power * (1 - Math.sqrt(d2) / radius);
        pt.pp.x -= dir.x * f; pt.pp.y -= dir.y * f; pt.pp.z -= dir.z * f;
      }
    }
  }
}

var lab = {
  title: 'Jiggle Bones',
  hint: '<b>Tap the model</b> for an impulse · <b>drag</b> empty space to orbit · toggles pick which chains jiggle.',

  enter: function (ctx) {
    if (window.Lab && Lab.currentProfile) lab.applyProfile(Lab.currentProfile);
    temps(ctx.THREE);
    model = ctx.model;
    chains = [];
    elapsed = 0;
    if (!model) { ctx.toast('Load a model first'); return; }
    model.updateMatrixWorld(true);
    var found = detectChains(ctx.THREE, model);
    found.forEach(function (f, idx) {
      var chain = { id: f.cat.id + '_' + idx, label: f.cat.label, bones: f.bones };
      buildRope(ctx.THREE, chain, model);
      chains.push(chain);
    });
    /* Measured per-chain values (2026-12-05): if her profile carries
     * jiggle_measured, her chains step with HER stiff/damp here too —
     * the shared JiggleEngine enforces the swing cap as well. */
    if (window.MeasuredProfile && Lab.currentProfile && window.MeasuredProfile.isMeasured(Lab.currentProfile)) {
      var ov = window.MeasuredProfile.overridesFor(Lab.currentProfile);
      var nMeas = 0;
      chains.forEach(function (ch) {
        var o = ov[ch.bones[0].name];
        if (o && (typeof o.stiff === 'number' || typeof o.damp === 'number')) { ch.measured = o; nMeas++; }
      });
      if (nMeas && typeof console !== 'undefined') {
        console.log('[jiggle] ' + window.MeasuredProfile.summaryText(Lab.currentProfile) + ' — ' + nMeas + ' chains');
      }
    }
    ctx.toast(chains.length ? chains.length + ' jiggle chains' : 'No chains detected');
    ctx.frameObject(model);
    refreshChips();
  },

  exit: function () { chains = []; model = null; },

  buildControls: function (el, ctx) {
    var ui = Lab.ui;
    var chipRow = ui.row(el, 'chip-row');
    chipRow.id = 'jiggleChips';
    ui.slider(el, 'Stiffness', 1, 200, 1, params.stiffness, function (v) { params.stiffness = v; });
    ui.slider(el, 'Damping', 0.1, 5, 0.1, params.damping, function (v) { params.damping = v; });
    ui.slider(el, 'Gravity', 0, 2, 0.05, params.gravity, function (v) { params.gravity = v; });
    ['breast', 'butt', 'thigh', 'belly'].forEach(function (id) {
      var lbl = { breast: 'Chest', butt: 'Glutes', thigh: 'Thighs', belly: 'Belly' }[id];
      ui.slider(el, lbl + ' size', 0.5, 2.5, 0.05, sizes[id], function (v) { sizes[id] = v; });
    });
    var r = ui.row(el);
    ui.button(r, 'Impulse!', function () {
      for (var c = 0; c < chains.length; c++) {
        var ch = chains[c];
        if (!ch.enabled) continue;
        for (var i = 1; i < ch.pts.length; i++) {
          var pt = ch.pts[i];
          pt.pp.x -= (Math.random() - 0.5) * 0.06;
          pt.pp.y -= Math.random() * 0.05;
          pt.pp.z -= (Math.random() - 0.5) * 0.06;
        }
      }
    });
    ui.button(r, 'Sway: off', function (on, b) {
      params.procedural = on;
      b.textContent = on ? 'Sway: on' : 'Sway: off';
    }, true);
    refreshChips();
  },

  update: function (dt) {
    if (!model || !chains.length) return;
    elapsed += dt;
    if (params.procedural) {
      model.rotation.z = Math.sin(elapsed * 1.3) * 0.14;
      model.rotation.x = Math.sin(elapsed * 0.7) * 0.05;
      model.position.y = model.userData.basePos.y + Math.abs(Math.sin(elapsed * 1.3)) * 0.04;
      model.updateMatrixWorld(true);
    }
    var sub = dt > 0.025 ? 2 : 1;
    var sdt = dt / sub;
    for (var c = 0; c < chains.length; c++) {
      var ch = chains[c];
      if (!ch.enabled) continue;
      var baseStiff = ch.measured && typeof ch.measured.stiff === 'number' ? ch.measured.stiff : params.stiffness;
      var baseDamp = ch.measured && typeof ch.measured.damp === 'number' ? ch.measured.damp : params.damping;
      var iters = Math.max(1, Math.round(baseStiff / 10));
      var sf = sizeFactors(ch.id.split('_')[0]);
      var cIters = Math.max(1, Math.round(iters * sf.iterMul));
      var cDamp = Math.min(0.995, Math.max(0.5, 1 - baseDamp * 0.09 * sf.dampMul));
      /* anchor follows the live chain-root bone */
      ch.bones[0].getWorldPosition(ch.pts[0].p);
      ch.pts[0].pp.copy(ch.pts[0].p);
      for (var s = 0; s < sub; s++) stepRope(ch, sdt, cIters, cDamp, params.gravity * sf.gravMul);
      poseBones(lab._THREE || window.THREE, ch);
    }
  },

  /* Tap (no drag) on the model = impulse at the tap point.
   * Implemented with our own listeners (not the claim system): a quick tap
   * barely rotates the camera, so orbit stays fully live. */
  _pd: null, _pu: null,

  onPointerDown: function () { return false; }
};

function refreshChips() {
  var row = document.getElementById('jiggleChips');
  if (!row) return;
  row.innerHTML = '';
  if (!chains.length) {
    Lab.ui.note(row, 'No jiggle chains auto-detected on this model.');
    return;
  }
  chains.forEach(function (ch) {
    Lab.ui.chip(row, ch.label + ' ×' + ch.bones.length, ch.enabled, function (on) {
      ch.enabled = on;
    });
  });
}

/* tap wiring: own listeners so we never fight OrbitControls. Set up in
 * enter(), torn down in exit(). */
function wireTap(ctx, lab) {
  var THREE = ctx.THREE;
  function pd(e) {
    if (e.target !== ctx.canvas) return;
    downPos = { x: e.clientX, y: e.clientY };
    downTime = performance.now();
  }
  function pu(e) {
    if (!downPos || !model || !chains.length) { downPos = null; return; }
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
    if (hits.length) kickAt(hits[0].point, rc.ray.direction, 0.055, 0.45);
  }
  lab._pd = pd; lab._pu = pu;
  ctx.canvas.addEventListener('pointerdown', pd);
  window.addEventListener('pointerup', pu);
}
function unwireTap(ctx, lab) {
  if (lab._pd) ctx.canvas.removeEventListener('pointerdown', lab._pd);
  if (lab._pu) window.removeEventListener('pointerup', lab._pu);
  lab._pd = lab._pu = null;
  downPos = null;
}

var _baseEnter = lab.enter;
lab.enter = function (ctx) {
  this._ctx = ctx;
  this._THREE = ctx.THREE;
  _baseEnter.call(this, ctx);
  wireTap(ctx, this);
};
var _baseExit = lab.exit;
lab.exit = function () {
  if (this._ctx) unwireTap(this._ctx, this);
  this._ctx = null; this._THREE = null;
  _baseExit.call(this);
};
lab.sizes = sizes; /* exposed for presets / Western-heart bridge */
lab.applyProfile = function (p) {
  if (!p || !p.jiggle) return;
  var j = p.jiggle;
  if (typeof j.stiffness === 'number') params.stiffness = j.stiffness;
  if (typeof j.damping === 'number') params.damping = j.damping;
  if (typeof j.gravity === 'number') params.gravity = j.gravity;
  if (j.sizes) for (var k in j.sizes) if (typeof j.sizes[k] === 'number' && k in sizes) sizes[k] = j.sizes[k];
};
Lab.labs.jiggle = lab;
})();
