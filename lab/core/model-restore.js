/* Western Heart Dev Sandbox — automatic model-restore pipeline (window.ModelRestore).
 * Runs on every loaded/imported model and returns a report:
 *  1. materials   : sRGB colour/emissive maps, default-metal fix (via ModelPrep)
 *  2. skin weights: renormalize each vertex's 4 influences to sum 1, zero NaN /
 *                   negative weights, give unweighted verts to their dominant
 *                   bone or the mesh's root bone (three.js uses max 4 influences;
 *                   extra glTF JOINTS_1/WEIGHTS_1 sets are dropped by the loader,
 *                   so we count/flag those meshes)
 *  3. bind pose   : rebuild missing / non-finite / singular bone inverses
 *  4. culling     : frustumCulled=false on skinned meshes (bind-pose bounds lie)
 *  5. morphs      : keep morphTargetInfluences / dictionary intact (counted)
 *  6. bone map    : RigCore role analysis as auto-rig fallback (counted)
 *  7. deformation : skin every vertex at the rest pose and compare against the
 *                   bind-pose mesh. Any displacement is UNINTENDED deformation
 *                   (no physics is running). If found, re-bind the skeleton to
 *                   the rest pose (calculateInverses) and re-measure.
 * checkDeformation(obj) can be called any time (e.g. Inspector) to measure edge
 * stretch of the current pose vs bind pose. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory;
  else root.ModelRestore = factory(root.THREE);
}(typeof self !== 'undefined' ? self : this, function (THREE) {
'use strict';
var MAX_SAMPLES = 20000;

function heightOf(obj) {
  var b = new THREE.Box3(), v = new THREE.Vector3(), any = false;
  obj.traverse(function (o) { if (o.isBone) { b.expandByPoint(o.getWorldPosition(v)); any = true; } });
  if (!any || b.max.y - b.min.y < 1e-6) b.setFromObject(obj);
  return Math.max(1e-6, b.max.y - b.min.y);
}
function fixWeights(mesh) {
  var g = mesh.geometry, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, r = { renormalized: 0, unweighted: 0, bad: 0 };
  if (!si || !sw) return r;
  var n = sw.count, bones = mesh.skeleton ? mesh.skeleton.bones.length : 0;
  for (var i = 0; i < n; i++) {
    var w = [sw.getX(i), sw.getY(i), sw.getZ(i), sw.getW(i)], ix = [si.getX(i), si.getY(i), si.getZ(i), si.getW(i)], s = 0, changed = false;
    for (var k = 0; k < 4; k++) {
      if (!isFinite(w[k]) || w[k] < 0 || ix[k] >= bones) { w[k] = 0; changed = true; r.bad++; }
      s += w[k];
    }
    if (s < 1e-6) { w = [1, 0, 0, 0]; ix[0] = ix[0] < bones ? ix[0] : 0; r.unweighted++; changed = true; si.setX(i, ix[0]); }
    else if (Math.abs(s - 1) > 1e-3) { for (k = 0; k < 4; k++) w[k] /= s; r.renormalized++; changed = true; }
    if (changed) sw.setXYZW(i, w[0], w[1], w[2], w[3]);
  }
  if (r.renormalized || r.unweighted || r.bad) { sw.needsUpdate = true; si.needsUpdate = true; }
  return r;
}
function fixBind(mesh) {
  var sk = mesh.skeleton; if (!sk) return 0;
  var bad = !sk.boneInverses || sk.boneInverses.length !== sk.bones.length || sk.boneInverses.some(function (m) {
    return !m.elements.every(isFinite) || Math.abs(m.determinant()) < 1e-12;
  });
  if (!mesh.bindMatrix.elements.every(isFinite)) { mesh.bindMatrix.identity(); mesh.bindMatrixInverse.identity(); bad = true; }
  if (bad) { sk.calculateInverses(); return 1; }
  return 0;
}
function sampleStep(n) { return Math.max(1, Math.ceil(n / MAX_SAMPLES)); }
/* displacement of skinned rest-pose verts vs bind verts, in multiples of model height */
function measureMesh(mesh, H) {
  var g = mesh.geometry, pos = g.attributes.position, step = sampleStep(pos.count), v = new THREE.Vector3(), b = new THREE.Vector3();
  var max = 0, flagged = 0, n = 0, mw = mesh.matrixWorld;
  for (var i = 0; i < pos.count; i += step) {
    b.fromBufferAttribute(pos, i).applyMatrix4(mw);            /* bind-pose position (world) */
    v.fromBufferAttribute(pos, i); mesh.boneTransform(i, v); v.applyMatrix4(mw);  /* skinned */
    var d = v.distanceTo(b) / H; n++;
    if (!(d === d)) d = 1;
    if (d > max) max = d;
    if (d > 0.01) flagged++;
  }
  return { max: max, flagged: flagged, sampled: n };
}
/* edge-stretch of the CURRENT pose vs bind (for runtime checks) */
function edgeStretch(mesh) {
  var g = mesh.geometry, pos = g.attributes.position, idx = g.index; if (!idx || !mesh.isSkinnedMesh) return null;
  var a = new THREE.Vector3(), b = new THREE.Vector3(), a0 = new THREE.Vector3(), b0 = new THREE.Vector3();
  var tri = idx.count / 3, step = sampleStep(tri), worst = 1, over = 0, n = 0, rs = [];
  for (var t = 0; t < tri; t += step) {
    var i0 = idx.getX(t * 3), i1 = idx.getX(t * 3 + 1);
    a0.fromBufferAttribute(pos, i0); b0.fromBufferAttribute(pos, i1);
    var L0 = a0.distanceTo(b0); if (L0 < 1e-9) continue;
    a.copy(a0); mesh.boneTransform(i0, a); b.copy(b0); mesh.boneTransform(i1, b);
    var s = a.distanceTo(b) / L0; rs.push(s === s ? s : 1e9);
  }
  /* a uniform scale between bind and rest (unit mismatch) is not deformation:
     measure every edge relative to the mesh's median edge scale */
  var sorted = rs.slice().sort(function (x, y) { return x - y; }), med = sorted.length ? sorted[sorted.length >> 1] : 1;
  if (!(med > 1e-9)) med = 1;
  rs.forEach(function (s) { var q = s / med, dev = Math.max(q, 1 / Math.max(q, 1e-9)); n++; if (dev > worst) worst = dev; if (dev > 1.5) over++; });
  return { worstRatio: worst, overStretched: over, sampled: n, scale: med };
}
function restBones(obj) {
  obj.traverse(function (o) { if (o.isBone && o.userData.restPos) { o.position.copy(o.userData.restPos); o.quaternion.copy(o.userData.restQuat); } });
}
function restore(obj, opts) {
  opts = opts || {};
  var rep = { meshes: 0, skinned: 0, renormalized: 0, unweighted: 0, badInfluences: 0, rebound: 0, morphMeshes: 0, morphTargets: 0,
    extraInfluenceSets: 0, roles: 0, deformBefore: 0, stretchBefore: 1, stretchAfter: 1, overStretchedAfter: 0, flaggedVerts: 0, rebindToRest: 0, issues: [] };
  if (opts.ModelPrep) opts.ModelPrep.fixMaterials(obj);
  obj.updateMatrixWorld(true);
  var H = heightOf(obj), names = {};
  obj.traverse(function (o) {
    if (o.isBone) names[o.name] = 1;
    if (!o.isMesh) return;
    rep.meshes++;
    if (o.morphTargetInfluences && o.morphTargetInfluences.length) { rep.morphMeshes++; rep.morphTargets += o.morphTargetInfluences.length; }
    if (!o.isSkinnedMesh) return;
    rep.skinned++; o.frustumCulled = false;
    var ga = o.geometry.attributes;
    if (ga.skinIndex1 || ga.joints_1 || ga._joints_1) rep.extraInfluenceSets++;
    var w = fixWeights(o); rep.renormalized += w.renormalized; rep.unweighted += w.unweighted; rep.badInfluences += w.bad;
    rep.rebound += fixBind(o);
  });
  if (root_RC() && Object.keys(names).length) { var m = root_RC().analyze(Object.keys(names)); rep.roles = Object.keys(m).length; }
  /* deformation at rest */
  var meshes = []; obj.traverse(function (o) { if (o.isSkinnedMesh) meshes.push(o); });
  obj.updateMatrixWorld(true);
  meshes.forEach(function (ms) {
    ms.skeleton.update();
    var d = measureMesh(ms, H);                 /* rigid posing moves verts: informational */
    rep.deformBefore = Math.max(rep.deformBefore, d.max);
    var st = edgeStretch(ms);                   /* stretching edges: the actual bug signal */
    if (!st) return;
    rep.stretchBefore = Math.max(rep.stretchBefore || 1, st.worstRatio);
    if (Math.abs(st.scale - 1) > 0.05) rep.skinScale = st.scale;
    if (st.overStretched > Math.max(0, st.sampled * 0.001)) {
      rep.flaggedVerts += st.overStretched;
      rep.issues.push((ms.name || 'mesh') + ': ' + st.overStretched + ' edges stretched up to ' + st.worstRatio.toFixed(2) + 'x at rest');
      if (opts.fix !== false) {
        /* try re-binding the skeleton to the rest pose; keep only if it reduces stretch */
        var inv = ms.skeleton.boneInverses.map(function (m) { return m.clone(); }), bm = ms.bindMatrix.clone();
        ms.bind(ms.skeleton, ms.matrixWorld); ms.skeleton.calculateInverses(); ms.skeleton.update();
        var st2 = edgeStretch(ms);
        if (st2.overStretched < st.overStretched) { rep.rebindToRest++; st = st2; }
        else { ms.skeleton.boneInverses = inv; ms.bind(ms.skeleton, bm); ms.skeleton.update(); }
      }
    }
    rep.stretchAfter = Math.max(rep.stretchAfter || 1, st.worstRatio);
    rep.overStretchedAfter = (rep.overStretchedAfter || 0) + (st.overStretched > Math.max(0, st.sampled * 0.001) ? st.overStretched : 0);
  });
  if (rep.extraInfluenceSets) rep.issues.push(rep.extraInfluenceSets + ' mesh(es) had >4 influences; extra sets dropped, weights renormalized');
  if (rep.unweighted) rep.issues.push(rep.unweighted + ' unweighted verts assigned to a bone');
  obj.userData.restoreReport = rep;
  return rep;
}
function checkDeformation(obj) {
  var worst = 1, over = 0, n = 0;
  obj.updateMatrixWorld(true);
  obj.traverse(function (o) { if (o.isSkinnedMesh) { o.skeleton.update(); var r = edgeStretch(o); if (r) { worst = Math.max(worst, r.worstRatio); over += r.overStretched; n += r.sampled; } } });
  return { worstRatio: worst, overStretched: over, sampled: n };
}
var _RC = null; function root_RC() { return _RC || (typeof self !== 'undefined' && self.RigCore) || null; }
return { restore: restore, checkDeformation: checkDeformation, fixWeights: fixWeights, fixBind: fixBind, restBones: restBones, useRigCore: function (rc) { _RC = rc; } };
}));
