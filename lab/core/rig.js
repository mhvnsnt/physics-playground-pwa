/* Physics Playground — rig core: semantic bone analysis + analytic two-bone IK.
 * Port of RigAnalyzer (Physics-sandbox-playground src/character/rig) and
 * LegIKController math. Model-agnostic: Rigify (DEF-), Mixamo (mixamorig:),
 * Quaternius, Blender default names. Pure math, no three.js needed. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.RigCore = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';
var ROLES = [
  ['hips', /^(hips?|pelvis|root)$/],
  ['chest', /^(chest|upper_?chest|spine_?0?[23]|spine_00[23])$/], ['spine', /^spine(_?0?[01])?$/],
  ['neck', /^neck/], ['head', /^head$/],
  ['upperArm', /^(upper_?arm|arm)$/], ['lowerArm', /^(lower_?arm|fore_?arm)$/], ['hand', /^hand$/],
  ['upperLeg', /^(upper_?leg|thigh|up_?leg)$/], ['lowerLeg', /^(lower_?leg|shin|calf|leg)$/], ['foot', /^(foot|ankle)$/],
  ['shoulder', /^(shoulder|clavicle)$/], ['tail', /^tail/]
];
function stripPrefix(name) {
  return String(name).replace(/^(mixamorig\d*:?|DEF-|ORG-|MCH-|CC_Base_|Bip0?1_?)/i, '').replace(/[._]?x$/, '');
}
function roleOf(base) {
  base = base.toLowerCase().replace(/[ .-]/g, '_');
  for (var i = 0; i < ROLES.length; i++) if (ROLES[i][1].test(base)) return ROLES[i][0];
  return null;
}
/* Handles both raw Blender names (thigh.L) and three.js-sanitized names
 * (GLTFLoader strips dots: thighL, thighl, spine001). */
function normalize(name) {
  var side = null, n = stripPrefix(name);
  var m = n.match(/[._ -](l|r|left|right)$/i) || n.match(/^(l|r)[._ -]/i);
  if (m) { side = m[1][0].toLowerCase() === 'l' ? 'left' : 'right'; n = n.replace(m[0], ''); }
  else if (/^left/i.test(n)) { side = 'left'; n = n.slice(4); }
  else if (/^right/i.test(n)) { side = 'right'; n = n.slice(5); }
  else {
    var g = n.match(/^(.*[a-z])([LlRr])$/);
    if (g && roleOf(g[1])) { side = g[2].toLowerCase() === 'l' ? 'left' : 'right'; n = g[1]; }
  }
  if (!m && !side) n = n.replace(/^spine(\d{3})$/i, 'spine_$1');
  return { side: side, base: n.toLowerCase().replace(/[ .-]/g, '_') };
}
function classify(name) {
  var nm = normalize(name), r = roleOf(nm.base);
  if (!r) return 'accessory';
  if (r === 'hips' && nm.side) return 'accessory'; /* pelvis.L etc. are not the hips */
  return nm.side ? nm.side + r[0].toUpperCase() + r.slice(1) : r;
}
function rank(n) {
  var p = /^DEF-/.test(n) ? 0 : /^(c_|MCH-|ORG-|VIS_)/.test(n) ? 20 : 10;
  if (/^root/i.test(stripPrefix(n))) p += 5;   /* prefer real hips/pelvis over root */
  return p;
}
function analyze(names) {
  var map = {}, sorted = names.slice().sort(function (a, b) { return rank(a) - rank(b) || a.length - b.length; });
  sorted.forEach(function (n) { var r = classify(n); if (r !== 'accessory' && !map[r]) map[r] = n; });
  return map;
}
function s(u, v) { return [u[0]-v[0], u[1]-v[1], u[2]-v[2]]; }
function L(u) { return Math.hypot(u[0], u[1], u[2]); }
function sc(u, k) { return [u[0]*k, u[1]*k, u[2]*k]; }
function ad(u, v) { return [u[0]+v[0], u[1]+v[1], u[2]+v[2]]; }
function dot(u, v) { return u[0]*v[0]+u[1]*v[1]+u[2]*v[2]; }
/* Analytic two-bone IK; returns new mid/end positions, lengths preserved. */
function twoBoneIK(a, b, c, t, pole) {
  var l1 = L(s(b, a)), l2 = L(s(c, b)), at = s(t, a), raw = L(at) || 1;
  var d = Math.min(Math.max(raw, Math.abs(l1 - l2) + 1e-6), l1 + l2 - 1e-6);
  var dir = sc(at, 1 / raw), ph = s(pole || b, a);
  ph = s(ph, sc(dir, dot(ph, dir)));
  var pl = L(ph); ph = pl > 1e-9 ? sc(ph, 1 / pl) : [0, 0, 1];
  var x = (l1*l1 - l2*l2 + d*d) / (2*d), h = Math.sqrt(Math.max(l1*l1 - x*x, 0));
  return { mid: ad(a, ad(sc(dir, x), sc(ph, h))), end: ad(a, sc(dir, d)) };
}
/* FABRIK (Forward And Backward Reaching IK, Aristidou et al.) on plain
 * [x,y,z] point arrays. pts = current joint positions (root first), lens =
 * segment lengths, target = desired end position, pole = optional bend
 * hint point for the middle joints. Root stays fixed. Returns new points.
 * For a 2-bone chain this converges to the analytic solution; the pole pass
 * keeps elbows/knees bending the way they already bend. */
function fabrik(pts, lens, target, pole, iters) {
  var n = pts.length, total = 0, i, j;
  for (i = 0; i < lens.length; i++) total += lens[i];
  var p = pts.map(function (q) { return q.slice(); });
  var root = p[0].slice();
  var dRoot = L(s(target, root));
  if (dRoot >= total) { /* unreachable: straight line toward target */
    var dir = sc(s(target, root), 1 / (dRoot || 1));
    for (i = 1; i < n; i++) p[i] = ad(p[i - 1], sc(dir, lens[i - 1]));
  } else {
    iters = iters || 10;
    for (var k = 0; k < iters; k++) {
      p[n - 1] = target.slice();                       /* backward */
      for (i = n - 2; i >= 0; i--) {
        var db = L(s(p[i], p[i + 1])) || 1e-9;
        p[i] = ad(p[i + 1], sc(s(p[i], p[i + 1]), lens[i] / db));
      }
      p[0] = root.slice();                             /* forward */
      for (i = 0; i < n - 1; i++) {
        var df = L(s(p[i + 1], p[i])) || 1e-9;
        p[i + 1] = ad(p[i], sc(s(p[i + 1], p[i]), lens[i] / df));
      }
      if (L(s(p[n - 1], target)) < 1e-6) break;
    }
  }
  if (pole && n === 3) { /* swing the mid joint toward the pole, lengths kept */
    var axis = s(p[2], p[0]), al = L(axis) || 1e-9; axis = sc(axis, 1 / al);
    var mid = s(p[1], p[0]);
    var along = dot(mid, axis);
    var perp = s(mid, sc(axis, along));
    var want = s(s(pole, p[0]), sc(axis, dot(s(pole, p[0]), axis)));
    var wl = L(want), pl = L(perp);
    if (wl > 1e-9 && pl > 1e-9) {
      want = sc(want, 1 / wl);
      /* blend current bend direction toward the pole direction */
      var bend = ad(sc(perp, 0.35 / pl), sc(want, 0.65));
      var bl = L(bend) || 1e-9;
      p[1] = ad(p[0], ad(sc(axis, along), sc(bend, pl / bl)));
    }
  }
  return p;
}
return { classify: classify, analyze: analyze, normalize: normalize, twoBoneIK: twoBoneIK, fabrik: fabrik };
}));
