/* Physique Lab — shared jiggle / secondary-motion engine (2026-11-05).
 * Same Verlet rope contract as lab/lab-jiggle.js: named chains breast, butt,
 * thigh, belly, hair, tail, skirt; defaults stiffness 60, damping 1.4,
 * gravity −9.8, size 0.5–2.5. Extracted so Adult Studio and the Jiggle lab
 * can share one sim without stubbing. Own code. UMD: window.JiggleEngine. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.JiggleEngine = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var CATS = [
  { id: 'breast', label: 'Chest', re: /breast|bust|boob|pectoral|lBreast|rBreast/i, depth: 6 },
  { id: 'butt',   label: 'Butt',  re: /butt|glute|cheek|Balls/i, depth: 4 },
  { id: 'thigh',  label: 'Thighs',re: /thigh/i, depth: 1 },
  { id: 'belly',  label: 'Belly', re: /belly|stomach|tummy|abdom/i, depth: 3 },
  { id: 'hair',   label: 'Hair',  re: /hair|ponytail|pigtail|bun/i, depth: 6 },
  { id: 'tail',   label: 'Tail',  re: /tail/i, depth: 6 },
  { id: 'skirt',  label: 'Skirt', re: /skirt/i, depth: 4 }
];

var GRAV = -9.8;

function sizeFactors(sizes, id) {
  var s = sizes[id] == null ? 1 : sizes[id];
  return { iterMul: 1 / s, dampMul: 1 / Math.sqrt(s), gravMul: 0.6 + 0.4 * s };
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
function preferDef(list) {
  return list.slice().sort(function (a, b) {
    var ad = a.name.indexOf('DEF-') === 0 ? 0 : 1;
    var bd = b.name.indexOf('DEF-') === 0 ? 0 : 1;
    if (ad !== bd) return ad - bd;
    return a.name.length - b.name.length;
  });
}

function detectChains(root) {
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

function buildRope(THREE, chain) {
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
  /* Always extend a tip past the last bone so poseBones can align every bone. */
  var lastDir;
  if (restDirs.length) lastDir = restDirs[restDirs.length - 1].clone();
  else lastDir = new THREE.Vector3(0, 1, 0).applyQuaternion(restQuats[0]);
  var tipLen = lens.length ? lens[lens.length - 1] : 0.1;
  var tip = pts[pts.length - 1].p.clone().addScaledVector(lastDir, tipLen);
  pts.push({ p: tip.clone(), pp: tip.clone() });
  lens.push(tipLen);
  restDirs.push(lastDir.clone());
  chain.pts = pts; chain.lens = lens; chain.restDirs = restDirs; chain.restQuats = restQuats;
  chain.enabled = true;
}

function stepRope(chain, dt, iters, dampF, gravScale) {
  var pts = chain.pts, n = pts.length;
  var dt2 = dt * dt;
  var i, it;
  for (i = 1; i < n; i++) {
    var pt = pts[i];
    var vx = (pt.p.x - pt.pp.x) * dampF;
    var vy = (pt.p.y - pt.pp.y) * dampF;
    var vz = (pt.p.z - pt.pp.z) * dampF;
    pt.pp.copy(pt.p);
    pt.p.x += vx; pt.p.y += vy + GRAV * gravScale * dt2; pt.p.z += vz;
  }
  for (it = 0; it < iters; it++) {
    for (i = 0; i < n - 1; i++) {
      var a = pts[i], b = pts[i + 1], rest = chain.lens[i];
      var dx = b.p.x - a.p.x, dy = b.p.y - a.p.y, dz = b.p.z - a.p.z;
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6;
      var diff = (d - rest) / d;
      if (i === 0) {
        b.p.x -= dx * diff; b.p.y -= dy * diff; b.p.z -= dz * diff;
      } else {
        var hx = dx * diff * 0.5, hy = dy * diff * 0.5, hz = dz * diff * 0.5;
        a.p.x += hx; a.p.y += hy; a.p.z += hz;
        b.p.x -= hx; b.p.y -= hy; b.p.z -= hz;
      }
    }
  }
}

var _v0 = null, _q0 = null, _q1 = null;
function temps(THREE) {
  if (!_v0) {
    _v0 = new THREE.Vector3();
    _q0 = new THREE.Quaternion();
    _q1 = new THREE.Quaternion();
  }
}
function poseBones(THREE, chain) {
  temps(THREE);
  var bones = chain.bones, pts = chain.pts, n = bones.length;
  for (var i = 0; i < n; i++) {
    var bone = bones[i];
    if (!bone.parent || i >= pts.length - 1 || !chain.restDirs[i]) continue;
    _v0.subVectors(pts[i + 1].p, pts[i].p);
    var l = _v0.length();
    if (l < 1e-6) continue;
    _v0.multiplyScalar(1 / l);
    _q0.setFromUnitVectors(chain.restDirs[i], _v0);
    _q1.copy(_q0).multiply(chain.restQuats[i]);
    bone.parent.getWorldQuaternion(_q0);
    _q0.invert();
    bone.quaternion.copy(_q0).multiply(_q1);
  }
}

function create(THREE, root, opts) {
  opts = opts || {};
  var params = {
    stiffness: opts.stiffness != null ? opts.stiffness : 60,
    damping: opts.damping != null ? opts.damping : 1.4,
    gravity: opts.gravity != null ? opts.gravity : 1.0
  };
  var sizes = Object.assign({
    breast: 1, butt: 1, thigh: 1, belly: 1, hair: 1, tail: 1, skirt: 1
  }, opts.sizes || {});
  var chains = [];
  var found = detectChains(root);
  found.forEach(function (f, idx) {
    var chain = { id: f.cat.id + '_' + idx, catId: f.cat.id, label: f.cat.label, bones: f.bones };
    buildRope(THREE, chain);
    chains.push(chain);
  });
  return {
    params: params,
    sizes: sizes,
    chains: chains,
    applyProfile: function (p) {
      if (!p || !p.jiggle) return;
      var j = p.jiggle;
      if (typeof j.stiffness === 'number') params.stiffness = j.stiffness;
      if (typeof j.damping === 'number') params.damping = j.damping;
      if (typeof j.gravity === 'number') params.gravity = j.gravity;
      if (j.sizes) for (var k in j.sizes) if (typeof j.sizes[k] === 'number' && k in sizes) sizes[k] = j.sizes[k];
    },
    kickAt: function (point, dir, power, radius) {
      power = power || 0.055; radius = radius || 0.45;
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
    },
    impulse: function () {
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
    },
    step: function (dt) {
      if (!chains.length) return;
      var iters = Math.max(1, Math.round(params.stiffness / 10));
      var sub = dt > 0.025 ? 2 : 1;
      var sdt = dt / sub;
      for (var c = 0; c < chains.length; c++) {
        var ch = chains[c];
        if (!ch.enabled) continue;
        var sf = sizeFactors(sizes, ch.catId);
        var cIters = Math.max(1, Math.round(iters * sf.iterMul));
        var cDamp = Math.min(0.995, Math.max(0.5, 1 - params.damping * 0.09 * sf.dampMul));
        ch.bones[0].getWorldPosition(ch.pts[0].p);
        ch.pts[0].pp.copy(ch.pts[0].p);
        for (var s = 0; s < sub; s++) stepRope(ch, sdt, cIters, cDamp, params.gravity * sf.gravMul);
        poseBones(THREE, ch);
      }
    }
  };
}

return {
  CATS: CATS,
  detectChains: detectChains,
  create: create,
  DEFAULTS: { stiffness: 60, damping: 1.4, gravity: 1.0, sizeMin: 0.5, sizeMax: 2.5 }
};
}));
