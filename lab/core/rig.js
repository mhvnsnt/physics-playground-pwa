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
  ['hips', /^(hips?|pelvis)$/],
  ['chest', /^(chest|upper_?chest|spine_?0?[23]|spine_00[23])$/], ['spine', /^spine(_?0?[01])?$/],
  ['neck', /^neck/], ['head', /^head$/],
  ['upperArm', /^(upper_?arm|arm)$/], ['lowerArm', /^(lower_?arm|fore_?arm)$/], ['hand', /^hand$/],
  ['upperLeg', /^(upper_?leg|thigh|up_?leg)$/], ['lowerLeg', /^(lower_?leg|shin|calf|leg)$/], ['foot', /^(foot|ankle)$/],
  ['shoulder', /^(shoulder|clavicle)$/], ['tail', /^tail/]
];
function normalize(name) {
  var side = null, n = String(name).replace(/^(mixamorig\d*:|DEF-|ORG-|MCH-|CC_Base_|Bip0?1_?)/i, '');
  var m = n.match(/[._ -](l|r|left|right)$/i) || n.match(/^(l|r)[._ -]/i);
  if (m) { side = m[1][0].toLowerCase() === 'l' ? 'left' : 'right'; n = n.replace(m[0], ''); }
  else if (/^left/i.test(n)) { side = 'left'; n = n.slice(4); }
  else if (/^right/i.test(n)) { side = 'right'; n = n.slice(5); }
  return { side: side, base: n.toLowerCase().replace(/[ .-]/g, '_') };
}
function classify(name) {
  var nm = normalize(name);
  for (var i = 0; i < ROLES.length; i++) if (ROLES[i][1].test(nm.base)) {
    var r = ROLES[i][0];
    return nm.side ? nm.side + r[0].toUpperCase() + r.slice(1) : r;
  }
  return 'accessory';
}
function analyze(names) {
  var map = {}, sorted = names.slice().sort(function (a, b) {
    var ad = /^DEF-/.test(a) ? 0 : 1, bd = /^DEF-/.test(b) ? 0 : 1;
    return ad - bd || a.length - b.length;
  });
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
return { classify: classify, analyze: analyze, normalize: normalize, twoBoneIK: twoBoneIK };
}));
