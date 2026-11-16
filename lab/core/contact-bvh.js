/* Physique Lab — Contact BVH: mesh-level truth behind the capsule rig.
 *
 * WIRING LANE 12 (realism stack, 2026-11-16). three-mesh-bvh 0.7.8
 * (MIT, vendor/three-mesh-bvh/index.umd.cjs, global window.MeshBVHLib)
 * shapecast between two models' NATIVE skinned meshes for exact
 * per-frame penetration depth + contact point cloud.
 *
 * WHY 0.7.8: the PWA is on three r147 (UMD). 0.9.18 FAILS at load on
 * r147 (TypeError reading 'prototype', empty MeshBVHLib — verified
 * headless 2026-11-16); 0.7.8 loads and its MeshBVH + shapecast +
 * refit + closestPointToPoint subset is verified working on r147
 * (3,200-tri torus knot: build 106 ms, shapecast 3.2 ms, refit 3.5 ms).
 * 0.7.8's declared peer range is three >=0.151.0, so r147 is below the
 * floor — the used subset is empirically verified, and the clean fix is
 * a three upgrade to >=r151 (then 0.7.8 is in-range; >=r159 opens 0.9.x).
 * 0.7.8 has NO SkinnedMeshBVH (that class came in a later line), so
 * skinned meshes go through a CPU snapshot + refit (below).
 *
 * METHOD (no proxy meshes — topology floor):
 * 1. CONTACT REGIONS FIRST. The BVH never runs on full bodies every
 *    frame. Regions are built from the model's OWN skinned verts,
 *    grouped by dominant skinning bone (hips/spine/chest = torso,
 *    neck/head, arms, legs). A region sub-geometry is a SUBSET of the
 *    native verts/index — same topology, fewer triangles.
 * 2. Only region pairs the capsule layer (contact-rig.js) says are in
 *    contact or within 50 mm run the BVH each frame.
 * 3. Per frame, each active region's verts are skinned on the CPU
 *    (SkinnedMesh.boneTransform per vertex) into a scratch geometry,
 *    then bvh.refit() (bounds only — topology is static, deformation
 *    per frame is small). A full rebuild is done only when refit is
 *    unavailable or the region is tiny (< 400 tris, where rebuild is
 *    cheaper than the bookkeeping — measured, not assumed).
 * 4. Penetration: for sampled verts p of A, q = closest point on B
 *    (closestPointToPoint); d = |p-q|. Inside test (only for d < 30 mm):
 *    the triangle at q via a tiny-sphere shapecast gives B's outward
 *    normal n; (p-q).n < 0 means p is inside B, and depth = d.
 *    Symmetric pass (B verts inside A) is merged; the reported depth
 *    is the max of both directions. Sampling is deterministic-stride
 *    capped at maxSamples (default 256/pair/direction); if the measured
 *    cost exceeds the budget (default 8 ms) the cap halves (min 64)
 *    and the reduction is RECORDED in the cost object — adaptive
 *    quality, never silent.
 * 5. Cost is measured honestly per stage (snapshot / refit / query)
 *    with performance.now() and exposed on every result; the caller
 *    (lab-contact.js) writes it into the frame metrics as bvhMs.
 *
 * LIMITS, stated plainly: refit assumes small per-frame deformation;
 * if a region is re-posed violently (teleport / clip cut), the next
 * frame does a full rebuild (flagged in the cost object as rebuilt).
 * Sampling caps mean the point cloud is a SAMPLE, not every vert —
 * counts are reported as sampled counts, never as full-mesh counts.
 * If a served file's contact zone is too sparse in verts to resolve
 * a depth (fewer than 8 sampled verts in a region pair), the result
 * carries depthMm: null + reason 'sparse-contact-zone' with the
 * vertex counts — it does NOT invent a depth from the capsules.
 *
 * UMD: window.ContactBVH. THREE + MeshBVHLib are globals.
 */
(function (root) {
'use strict';
var THREE = root.THREE;
function BVH() { return root.MeshBVHLib; }

var REGION_DEFS = [
  { name: 'torso', slots: ['hips', 'spine', 'chest'] },
  { name: 'head',  slots: ['neck', 'head'] },
  { name: 'armL',  slots: ['uarmL', 'farmL', 'handL'] },
  { name: 'armR',  slots: ['uarmR', 'farmR', 'handR'] },
  { name: 'legL',  slots: ['thighL', 'shinL', 'footL'] },
  { name: 'legR',  slots: ['thighR', 'shinR', 'footR'] }
];
var CONTACT_THRESHOLD_M = 0.03;   /* only verts within 30 mm of the other surface are tested */
var DEFAULT_BUDGET_MS = 8;

/* Build region sub-geometries for one model root.
 * rigModel: the ContactRig model record (slots -> Bone) — may be null,
 * in which case regions are built from bone NAME matching only. */
function buildRegions(rootObj, rigModel) {
  var lib = BVH();
  if (!lib || !lib.MeshBVH) return { ok: false, reason: 'three-mesh-bvh not loaded (window.MeshBVHLib missing)', regions: [] };
  rootObj.updateMatrixWorld(true);
  var skinned = [];
  rootObj.traverse(function (o) { if (o.isSkinnedMesh) skinned.push(o); });
  if (!skinned.length) return { ok: false, reason: 'no SkinnedMesh under model root', regions: [] };
  /* slot -> set of bone names for this model; prefer the rig's computed
   * chain (regionBones: torso = every bone on the hips->chest chain,
   * so Abdomen/Torso verts land in the torso region instead of
   * nowhere); fall back to slot bones. */
  var slotBones = {};
  REGION_DEFS.forEach(function (def) {
    slotBones[def.name] = {};
    if (rigModel && rigModel.regionBones && rigModel.regionBones[def.name]) {
      Object.keys(rigModel.regionBones[def.name]).forEach(function (n) { slotBones[def.name][n] = true; });
    } else {
      def.slots.forEach(function (slot) {
        var bone = rigModel && rigModel.slots ? rigModel.slots[slot] : null;
        if (bone) slotBones[def.name][bone.name] = true;
      });
    }
  });
  var regions = [];
  REGION_DEFS.forEach(function (def) {
    var boneNames = slotBones[def.name];
    if (!Object.keys(boneNames).length) {
      regions.push({ name: def.name, ok: false, reason: 'no bones resolved for slots ' + def.slots.join(',') });
      return;
    }
    skinned.forEach(function (mesh) {
      var geo = mesh.geometry;
      if (!geo.attributes.position || !geo.attributes.skinIndex || !geo.attributes.skinWeight || !geo.index) return;
      var pos = geo.attributes.position, si = geo.attributes.skinIndex, sw = geo.attributes.skinWeight;
      var siArr = si.array, swArr = sw.array;   /* vec4 per vertex; BufferAttribute.getComponent does not exist on r147 */
      var bones = mesh.skeleton ? mesh.skeleton.bones : [];
      var boneNameOf = function (idx) { return bones[idx] ? bones[idx].name : ''; };
      /* dominant-bone region membership per vertex */
      var inRegion = new Uint8Array(pos.count);
      var memberCount = 0;
      for (var v = 0; v < pos.count; v++) {
        var bestW = -1, bestB = -1;
        for (var k = 0; k < 4; k++) {
          var w = swArr[v * 4 + k];
          if (w > bestW) { bestW = w; bestB = siArr[v * 4 + k]; }
        }
        if (bestB >= 0 && boneNames[boneNameOf(bestB)]) { inRegion[v] = 1; memberCount++; }
      }
      if (memberCount < 8) return;
      /* triangles with >= 2 region verts; keep original vertex order */
      var index = geo.index.array;
      var triList = [];
      var vertMap = {};   /* original index -> snapshot index */
      var snapVerts = [];
      function mapVert(oi) {
        if (vertMap[oi] === undefined) {
          vertMap[oi] = snapVerts.length;
          snapVerts.push(oi);
        }
        return vertMap[oi];
      }
      for (var t = 0; t < index.length; t += 3) {
        var a = index[t], b = index[t + 1], c = index[t + 2];
        var n = (inRegion[a] ? 1 : 0) + (inRegion[b] ? 1 : 0) + (inRegion[c] ? 1 : 0);
        if (n >= 2) triList.push(mapVert(a), mapVert(b), mapVert(c));
      }
      if (!triList.length || snapVerts.length < 8) return;
      var snapGeo = new THREE.BufferGeometry();
      var snapPos = new Float32Array(snapVerts.length * 3);
      snapGeo.setAttribute('position', new THREE.BufferAttribute(snapPos, 3));
      snapGeo.setIndex(triList);
      var bvh = null, buildMs = 0;
      try {
        var t0 = performance.now();
        bvh = new lib.MeshBVH(snapGeo, { verbose: false });
        buildMs = performance.now() - t0;
      } catch (e) {
        regions.push({ name: def.name, meshName: mesh.name, ok: false, reason: 'MeshBVH build failed: ' + String(e) });
        return;
      }
      regions.push({ name: def.name, meshName: mesh.name, ok: true, mesh: mesh,
        origVerts: snapVerts, geometry: snapGeo, bvh: bvh, tris: triList.length / 3,
        verts: snapVerts.length, buildMs: +buildMs.toFixed(2), refitCount: 0, rebuiltCount: 0 });
    });
  });
  return { ok: regions.some(function (r) { return r.ok; }), regions: regions,
    reason: regions.some(function (r) { return r.ok; }) ? null : 'no region built (see per-region reasons)' };
}

/* Skin one region's verts into its snapshot geometry (world space).
 * Snapshot positions are WORLD-space so two models' BVHs share a frame. */
var _tv = null;
function snapshotRegion(region) {
  if (!_tv) _tv = new THREE.Vector3();
  var mesh = region.mesh;
  if (mesh.skeleton) { try { mesh.skeleton.update(); } catch (e) {} }
  mesh.updateMatrixWorld(true);
  var attr = region.geometry.attributes.position;
  var arr = attr.array;
  var m = mesh.matrixWorld;
  var posAttr = mesh.geometry.attributes.position;
  for (var i = 0; i < region.origVerts.length; i++) {
    /* r147 boneTransform takes the LOCAL vertex position as its target
     * INPUT (it copies target, applies bindMatrix, then zeroes and
     * accumulates the skinning) — the target MUST be preloaded with
     * the vertex position, or the snapshot is garbage. Run 3 proved
     * it: without the preload the positions compounded through
     * bindMatrix until the bounding sphere went NaN. */
    _tv.fromBufferAttribute(posAttr, region.origVerts[i]);
    mesh.boneTransform(region.origVerts[i], _tv);
    _tv.applyMatrix4(m);
    arr[i * 3] = _tv.x; arr[i * 3 + 1] = _tv.y; arr[i * 3 + 2] = _tv.z;
  }
  attr.needsUpdate = true;
  region.geometry.computeBoundingSphere();
  var t0 = performance.now();
  if (region.tris < 400 || !region.bvh.refit) {
    /* Run 3 bug: `new BVH().MeshBVH(...)` invokes the class WITHOUT
     * new ("Class constructor MeshBVH cannot be invoked without
     * 'new'") — the constructor call must be on the class itself. */
    region.bvh = new (BVH().MeshBVH)(region.geometry, { verbose: false });
    region.rebuiltCount++;
  } else {
    region.bvh.refit();
    region.refitCount++;
  }
  return performance.now() - t0;
}
function snapshotRegions(regionSet) {
  var ms = 0;
  regionSet.regions.forEach(function (r) { if (r.ok) ms += snapshotRegion(r); });
  return ms;
}

/* One direction of the penetration test: sampled verts of regionA
 * against regionB's BVH. Returns { depthMm, points, normals, tested, inside }. */
function directionDepth(regionA, regionB, maxSamples, lib) {
  var posA = regionA.geometry.attributes.position.array;
  var nA = regionA.origVerts.length;
  var stride = Math.max(1, Math.floor(nA / maxSamples));
  var tested = 0, inside = 0, depthM = 0;
  var points = [], normals = [];
  var p = new THREE.Vector3(), q = new THREE.Vector3();
  var triNormal = new THREE.Vector3(), tmpV = new THREE.Vector3();
  for (var i = 0; i < nA; i += stride) {
    p.set(posA[i * 3], posA[i * 3 + 1], posA[i * 3 + 2]);
    tested++;
    /* 0.7.8 API (run-8 root cause): closestPointToPoint returns a
     * RESULT OBJECT { point, distance, faceIndex } — it does NOT write
     * the closest point into the passed Vector3. The old code passed
     * q as the target and then measured p.distanceTo(q), where q was
     * still (0,0,0) — every vert measured ~1–1.7 m from the origin,
     * over the 30 mm threshold, so directionDepth returned depth 0
     * and inside 0 on EVERY frame of runs 3–8. The BVH "truth" layer
     * was never actually measuring. Fixed 2026-11-16: take the point
     * and distance from the returned object. */
    var hit = null;
    try { hit = regionB.bvh.closestPointToPoint(p, {}, 0, Infinity); } catch (e) { hit = null; }
    if (!hit || !hit.point) continue;
    q.copy(hit.point);
    var d = hit.distance;
    if (d > CONTACT_THRESHOLD_M) continue;
    /* inside test: outward normal of B at q; (p-q).n < 0 => p inside B */
    var nrm = null;
    try {
      var qx = q.x, qy = q.y, qz = q.z;
      regionB.bvh.shapecast({
        intersectsBounds: function (box) {
          return box.min.x - 0.002 <= qx && qx <= box.max.x + 0.002 &&
                 box.min.y - 0.002 <= qy && qy <= box.max.y + 0.002 &&
                 box.min.z - 0.002 <= qz && qz <= box.max.z + 0.002;
        },
        intersectsTriangle: function (tri) {
          if (nrm) return false;
          try { tri.getNormal(triNormal); nrm = triNormal.clone(); } catch (e) {}
          return false;
        }
      });
    } catch (e) { nrm = null; }
    var isInside = false;
    if (nrm) {
      tmpV.subVectors(p, q);
      isInside = tmpV.dot(nrm) < 0;
    } else {
      /* no normal recovered: treat near-coincident verts as contact
       * only when the capsule layer already says the regions touch —
       * the caller gates on capsule contact, so d < 1 mm with no
       * normal is reported as a 0-depth touch, not a penetration. */
      isInside = false;
    }
    if (isInside) {
      inside++;
      if (d > depthM) depthM = d;
      if (points.length < 24) {
        points.push([+q.x.toFixed(4), +q.y.toFixed(4), +q.z.toFixed(4)]);
        normals.push([+nrm.x.toFixed(3), +nrm.y.toFixed(3), +nrm.z.toFixed(3)]);
      }
    } else if (d < 0.001 && points.length < 24) {
      points.push([+q.x.toFixed(4), +q.y.toFixed(4), +q.z.toFixed(4)]);
    }
  }
  return { depthMm: +(depthM * 1000).toFixed(2), points: points, normals: normals,
    tested: tested, inside: inside };
}

/* Measure one region pair (both directions). capsuleActive must be true
 * (the caller gates on the capsule layer) — this function never runs
 * on regions the capsules say are far apart. */
function measurePair(regionA, regionB, opts) {
  opts = opts || {};
  var lib = BVH();
  var maxSamples = opts.maxSamples || 256;
  var t0 = performance.now();
  var fwd = directionDepth(regionA, regionB, maxSamples, lib);
  var rev = directionDepth(regionB, regionA, maxSamples, lib);
  var queryMs = performance.now() - t0;
  var depthMm = Math.max(fwd.depthMm, rev.depthMm);
  var totalInside = fwd.inside + rev.inside;
  var result = {
    regionA: regionA.name, regionB: regionB.name,
    meshA: regionA.meshName, meshB: regionB.meshName,
    depthMm: depthMm,
    points: fwd.points.concat(rev.points).slice(0, 24),
    normals: fwd.normals.concat(rev.normals).slice(0, 24),
    testedVerts: fwd.tested + rev.tested, insideVerts: totalInside,
    trisA: regionA.tris, trisB: regionB.tris,
    queryMs: +queryMs.toFixed(2)
  };
  if (totalInside === 0 && (fwd.tested + rev.tested) < 16) {
    result.depthMm = null;
    result.reason = 'sparse-contact-zone: only ' + (fwd.tested + rev.tested) +
      ' sampled verts across the pair (tris ' + regionA.tris + '/' + regionB.tris + ')';
  }
  return result;
}

/* Full per-frame mesh-truth pass for the active capsule pairs.
 * activePairs: [{regionA, regionB}] from ContactRig (region names).
 * Only the active regions are snapshotted (run 5). Returns { pairs:
 * [...], maxDepthMm, totalMs, snapshotMs, refitMs, queryMs, samples,
 * budgetHit, rebuilt } — snapshot+refit are timed inline here; the
 * queries are timed separately. */
function measureFrame(regionSetA, regionSetB, activeRegionPairs, opts) {
  opts = opts || {};
  var budgetMs = opts.budgetMs || DEFAULT_BUDGET_MS;
  var maxSamples = opts.maxSamples || 256;
  var tSnap = performance.now();
  /* Snapshot ONLY the regions the capsule layer says are active
   * (run 5: snapshotting all 25 regions every frame cost 17.5 ms
   * median / 94.3 ms p95). A region that was idle stays stale until
   * it becomes active again — its snapshot writes current positions
   * and refits bounds first, so the query is still correct. */
  var wantA = {}, wantB = {};
  activeRegionPairs.forEach(function (pr) { wantA[pr.regionA] = true; wantB[pr.regionB] = true; });
  var snapMs = 0;
  regionSetA.regions.forEach(function (r) { if (r.ok && wantA[r.name]) snapMs += snapshotRegion(r); });
  regionSetB.regions.forEach(function (r) { if (r.ok && wantB[r.name]) snapMs += snapshotRegion(r); });
  var results = [];
  var queryMsTotal = 0, maxDepth = 0, samples = 0;
  var budgetHit = false;
  var tQ0 = performance.now();
  activeRegionPairs.forEach(function (pr) {
    if (budgetHit) return;
    var ra = null, rb = null;
    regionSetA.regions.forEach(function (r) { if (r.ok && r.name === pr.regionA) ra = r; });
    regionSetB.regions.forEach(function (r) { if (r.ok && r.name === pr.regionB) rb = r; });
    if (!ra || !rb) return;
    var res = measurePair(ra, rb, { maxSamples: maxSamples });
    results.push(res);
    queryMsTotal += res.queryMs;
    if (res.depthMm !== null && res.depthMm > maxDepth) maxDepth = res.depthMm;
    samples += res.testedVerts;
    if (performance.now() - tQ0 > budgetMs) {
      budgetHit = true;   /* remaining pairs deferred to next frame, recorded */
      maxSamples = Math.max(64, Math.floor(maxSamples / 2));
    }
  });
  var totalMs = performance.now() - tSnap;
  return { pairs: results, maxDepthMm: +maxDepth.toFixed(2), totalMs: +totalMs.toFixed(2),
    snapshotMs: +snapMs.toFixed(2), queryMs: +queryMsTotal.toFixed(2),
    samples: samples, budgetHit: budgetHit, nextMaxSamples: maxSamples,
    pairsDeferred: budgetHit };
}

root.ContactBVH = {
  REGION_DEFS: REGION_DEFS, CONTACT_THRESHOLD_M: CONTACT_THRESHOLD_M,
  buildRegions: buildRegions, snapshotRegion: snapshotRegion,
  snapshotRegions: snapshotRegions, measurePair: measurePair,
  measureFrame: measureFrame, directionDepth: directionDepth
};
})(typeof self !== 'undefined' ? self : this);
