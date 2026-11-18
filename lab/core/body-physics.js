/* Physics Playground — BodyPhysics: ONE always-on body-physics layer.
 *
 * Owner order 2026-11-17: all the new physics must be baked into the models
 * as ONE ALWAYS-ON layer that runs live during EVERY mocap clip and EVERY
 * movement. Poke = deform, run = jiggle, step = ripple, contact = collision.
 * No clip ships with the physics off.
 *
 * COMPOSITION, not a rebuild. This file wires four systems that already live
 * in the repo; it contains no new solver of its own except the thin XPBD
 * skin adapter (§4), which exists because no live-runtime adapter for the
 * W8+W9 skin solver existed (W9 verified the solver in node tests only).
 *
 *  1. SquishyFX surface jiggle/ripple — lab/core/squishyfx.js
 *     attach(THREE, root, preset) -> { zones, boneEngine, step(dt), slap() }.
 *     Owns fat jiggle/ripple/slap on the mesh surface (Verlet lattice on
 *     native topology; zones from the mesh's OWN skin weights, region masks
 *     where no bone exists: glutes from pelvis/thigh weights, belly from
 *     abdomen region mask). It ALREADY creates the JiggleEngine bone chains
 *     internally from preset.bone (defaults when the preset has no bone
 *     block) — this layer NEVER creates a second JiggleEngine.
 *  2. JiggleEngine bone-spring chains — lab/core/jiggle-engine.js
 *     Reached as sqfx.boneEngine (create/step/kickAt/impulse). Chains are
 *     detected by bone-name regex (breast/butt/thigh/belly/hair/tail/skirt).
 *  3. FSMP bone-chain physics — lab/core/fsmp.js (thin loader for the W10
 *     port, docs/build-a-bitch/ceiling/w10/, GPL-3.0, LICENSE carried there).
 *     attach(THREE, skinnedMesh, {baseUrl}) -> { step(dt), poke(bone,dir,N),
 *     getVirtualBonePose, dispose }. Assets are HARDCODED Adri
 *     (adri-fsmp.xml, cheek-grid.json, adri-cbpc.json, tongue-anchors.json,
 *     adri-teeth-sdf-probes.json): FSMP attaches ONLY where preset.fsmp
 *     exists (Adri today). Other models report fsmp: 'not-configured' and
 *     their bone chains run on JiggleEngine alone. Never invent an XML.
 *  4. XPBD soft-body + self-collision — lab/core/xpbd.js (constraint
 *     vocabulary) + docs/build-a-bitch/ceiling/w8w9/xpbd-skin.mjs
 *     (buildSkinWorld, CapsuleCollider, attachCapsules) + xpbd-core.mjs
 *     (XPBDWorld). The layer's adapter (§4) builds ONE skin world from the
 *     SquishyFX zone-vertex union, seeds it every frame from CPU-skinned
 *     world positions, updates capsule colliders from bone world positions
 *     (preset.collision.capsules: {boneA, boneB, radius_m}), steps it, and
 *     writes the correction back through the SquishyFX displacement channel
 *     (ONE surface-write channel — see §4). Capsule radii / filter pairs /
 *     verification status are read from preset.collision as-is; Stream B
 *     owns measuring them. This layer never re-tunes a capsule.
 *
 * STEP ORDER per frame (fixed — the order is the composition):
 *   mocap pose (caller) -> FSMP.step -> SquishyFX.step (incl. JiggleEngine)
 *   -> XPBD skin step (self-collision -> capsules -> SDF, contacts last)
 *   -> containment clamp (§5).
 *
 * ALWAYS-ON ENFORCEMENT: step() counts framesStepped; the clip runner must
 * call markRendered() once per rendered frame. getReport() exposes
 * framesStepped vs framesRendered and physicsOffFrames = rendered - stepped
 * (clamped >= 0). A clip whose report shows physicsOffFrames > 0 shipped
 * frames with the physics off — that is a failed proof, not a pass.
 *
 * DEGRADATION: each subsystem attaches independently and reports its own
 * status. A subsystem that cannot attach (missing preset block, missing
 * Ammo, missing module) is recorded as unavailable and the rest of the
 * layer keeps running. The ONLY hard failure is SquishyFX itself: without
 * the surface layer there is no displacement channel, so attach() returns
 * { ok: false }.
 *
 * LICENCES (logged honestly, never a gate):
 *  - SquishyFX-native + JiggleEngine + XPBD core/skin: original in-repo code.
 *  - FSMP port: GPL-3.0 (DaymareOn/hdtSMP64); LICENSE in w10/. Ammo.js: zlib.
 *  - Per-model preset licences live in the presets themselves.
 *
 * UMD: window.BodyPhysics (browser) / module.exports (node harness).
 * Depends on THREE at attach time (passed in — same pattern as squishyfx.js).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.BodyPhysics = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var VERSION = 'body-physics/1 (2026-11-17)';

/* ------------------------------------------------------------------ */
/* helpers                                                             */
/* ------------------------------------------------------------------ */
function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }

function firstSkinnedMesh(THREE, root) {
  var found = null;
  root.traverse(function (o) {
    if (!found && o.isSkinnedMesh && o.geometry && o.geometry.attributes.position) found = o;
  });
  return found;
}

/* Peak displacement of one SquishyFX zone, in mm.
 * Zone particle positions are bind units; the module itself converts with
 * peakMm = bindDisp * 1000 / scaleF (see squishyfx.js slap(), line ~703:
 * "Bind units are divided back out by scaleF"). Same formula here.
 * With the motion drive live, the peak is the deviation from the CURRENT
 * seeded surface (zone.seed) — the jiggle — not the skeletal motion
 * (measuring from bind rest would report the pose as jiggle). */
function zonePeakMm(zone, scaleF) {
  if (!zone || !zone.pos || !zone.rest || !zone.n) return 0;
  var ref = (zone.motionDrive && zone.driveInit && zone.seed) ? zone.seed : zone.rest;
  var sf = scaleF || 1, maxD2 = 0;
  for (var i = 0; i < zone.n; i++) {
    var dx = zone.pos[i * 3] - ref[i * 3];
    var dy = zone.pos[i * 3 + 1] - ref[i * 3 + 1];
    var dz = zone.pos[i * 3 + 2] - ref[i * 3 + 2];
    var d2 = dx * dx + dy * dy + dz * dz;
    if (d2 > maxD2) maxD2 = d2;
  }
  return Math.sqrt(maxD2) * 1000 / sf;
}

/* ------------------------------------------------------------------ */
/* §4 XPBD skin adapter                                                */
/*                                                                     */
/* The W8+W9 skin solver (xpbd-skin.mjs / xpbd-core.mjs) was verified  */
/* in node tests on rest-pose patches. No live adapter existed that    */
/* (a) seeds it from a moving skinned mesh, (b) teleports its capsule */
/* colliders from bones every frame, and (c) writes the correction     */
/* back onto the rendered mesh. This adapter is that missing piece —   */
/* it contains NO solver: edges, anchors, self-collision, capsule     */
/* solve and friction all come from the imported modules unchanged.    */
/*                                                                     */
/* Particle set: the union of the SquishyFX zone vertices, rebuilt     */
/* with the exported SquishyFX.buildZoneMask (same rule as the surface */
/* layer — one zone definition, two solvers). Hair meshes are excluded  */
/* (preset.skipMeshRe + the collision rule: hair never collides).      */
/*                                                                     */
/* Coordinate space: MESH-LOCAL throughout. The seed is the CPU-skinned*/
/* position pulled back into mesh-local space through the inverse mesh */
/* matrix (bone.matrixWorld x boneInverse is world space); capsule     */
/* endpoints are bone world positions pulled back the same way. That   */
/* keeps the seed consistent with the edge rest lengths, which were    */
/* built in bind (mesh-local) space. Region-zone anchors resolve       */
/* through the body skeleton's inverse bind matrices exactly as        */
/* squishyfx.js resolves them — with anchorPos null the mask builder's */
/* radial falloff is 0 everywhere and a region zone contributes no     */
/* particles.                                                          */
/*                                                                     */
/* Shape memory: XPBDWorld anchors pull toward world.rest, its edges
 * toward their rest lengths, and its Verlet predict derives velocity
 * from (pos - prev). All three are re-based every frame from the
 * CURRENT seeded pose — rest := seeded skinned positions (anchors hold
 * the CURRENT posed shape, not the bind pose), edge rests := seeded
 * edge lengths (FIX X2, 2026-11-17: bind-length edges dragged the
 * posed skin back toward the T-pose, 39-121 mm violations), and
 * prev := seeded (FIX X3, 2026-11-17: prev was the PREVIOUS frame's
 * seed, so the solver advanced particles by the skeletal velocity and
 * the write-back baked 50-80% of each frame's skeletal displacement
 * into the skin — metre-scale corrections on fast motion. With
 * prev = seeded the solver starts from the exact seeded shape and the
 * write-back is CONTACT RESPONSE ONLY — capsule pushes and
 * self-collision, which is this layer's job; SquishyFX owns motion
 * jiggle). Without the re-base the anchors would drag the skin
 * toward the T-pose. */
/*                                                                     */
/* Write-back: the correction is added into the SquishyFX displacement */
/* attribute AFTER sqfx.step() rewrites it each frame — ONE surface-   */
/* write channel. The displacement attribute is applied PRE-skinning,  */
/* so the correction is mapped through the inverse RELATIVE quaternion */
/* of each vertex's DOMINANT skin bone (mesh-local bone rotation).     */
/* That mapping is exact for pure translation and a bounded            */
/* approximation under per-frame bone rotation; the harness reports    */
/* the residual (max penetration after the write-back) so the          */
/* approximation is measured, not assumed.                             */
/* ------------------------------------------------------------------ */
function buildXpbdAdapter(THREE, root, mesh, preset, sqfx, xpbdSkin, opts, sqfxModule) {
  var geo = mesh.geometry;
  var posAttr = geo.attributes.position;
  var index = geo.index;
  if (!index) return { ok: false, error: 'mesh has no index (skin adapter needs indexed geometry)' };
  var nVerts = posAttr.count;

  /* Name normalization — MUST match squishyfx.js normName() exactly:
   * buildZoneMask looks its boneIndexByName up through normName() first
   * (lowercase, drop parentheticals, drop non-alphanumerics), because the
   * presets are written in raw glTF spellings and the runtime rig carries
   * DEF- prefixes and (drv) suffixes. A raw-name-keyed map breaks the
   * primary lookup for every such bone. */
  function normName(nm) {
    return String(nm).toLowerCase().replace(/\(.*?\)/g, '').replace(/[^a-z0-9]/g, '');
  }

  /* Bone index by normalised name, for buildZoneMask (same rule as
   * squishyfx.attach). */
  var bones = mesh.skeleton ? mesh.skeleton.bones : [];
  var boneIndexByName = {};
  bones.forEach(function (b, i) { boneIndexByName[normName(b.name)] = i; });

  /* Reference skeleton for IBM anchors (region zones) — same rule as
   * squishyfx.attach: multi-skin GLBs carry one Skeleton per skin over a
   * shared hierarchy, and each skin's inverseBindMatrices live in a
   * DIFFERENT frame. The body skeleton (used by the most skinned meshes)
   * is the one whose inverses agree with the mesh frame. */
  var bodySkel = null, bodyBoneIndexByName = {};
  (function () {
    var meshes = [];
    if (root) root.traverse(function (o) { if (o.isSkinnedMesh) meshes.push(o); });
    var votes = {};
    meshes.forEach(function (m) {
      var sk = m.skeleton;
      if (!sk) return;
      var key = sk.uuid;
      if (!votes[key]) votes[key] = { sk: sk, n: 0, verts: 0 };
      votes[key].n++;
      votes[key].verts += (m.geometry.attributes.position ? m.geometry.attributes.position.count : 0);
    });
    var best = null;
    Object.keys(votes).forEach(function (k) {
      var e = votes[k];
      if (!best || e.n > best.n || (e.n === best.n && e.verts > best.verts)) best = e;
    });
    if (best) {
      bodySkel = best.sk;
      bodySkel.bones.forEach(function (b, i) { bodyBoneIndexByName[normName(b.name)] = i; });
    }
  })();

  /* Anchor-joint positions in mesh-local (bind) space — same rule as
   * squishyfx.attach boneLocalPos(): prefer the BODY skeleton's IBM
   * (inverse(IBM) x origin IS the joint in mesh-local bind space),
   * fall back to the mesh's own skeleton IBM, then to bone world
   * position pulled back through the inverse mesh matrix. */
  var _invMesh0 = new THREE.Matrix4();
  function boneLocalPos(name) {
    var nn = normName(name);
    if (bodySkel) {
      var bIdx = bodyBoneIndexByName[nn];
      if (bIdx == null) bIdx = bodyBoneIndexByName[name];
      if (bIdx != null) {
        var bIbm = bodySkel.boneInverses && bodySkel.boneInverses[bIdx];
        if (bIbm) {
          var bm = bIbm.clone().invert();
          return [bm.elements[12], bm.elements[13], bm.elements[14]];
        }
      }
    }
    var idx = boneIndexByName[nn];
    if (idx == null) idx = boneIndexByName[name];
    if (idx != null) {
      var ibm = mesh.skeleton.boneInverses && mesh.skeleton.boneInverses[idx];
      if (ibm) {
        var m = ibm.clone().invert();
        return [m.elements[12], m.elements[13], m.elements[14]];
      }
    }
    var b = null;
    bones.forEach(function (bb) { if (!b && normName(bb.name) === nn) b = bb; });
    if (!b) return null;
    mesh.updateMatrixWorld(true);
    var wp = new THREE.Vector3();
    b.getWorldPosition(wp);
    _invMesh0.copy(mesh.matrixWorld).invert();
    wp.applyMatrix4(_invMesh0);
    return [wp.x, wp.y, wp.z];
  }

  /* Zone-vertex union via the exported SquishyFX mask builder.
   * Region zones NEED their anchor positions: with anchorPos null the
   * mask builder's radial falloff is 0 for every vertex, so a region
   * zone (Adri belly/glutes — the waddle's whole subject) would
   * contribute ZERO particles to the skin world. Anchors are resolved
   * here exactly as squishyfx.attach resolves them. */
  var zoneVerts = new Uint8Array(nVerts);
  var zoneOfVert = new Array(nVerts).fill(null);
  var zoneParticles = {};
  var zones = preset.zones || [];
  zones.forEach(function (zd) {
    var anchorPos = null;
    if (zd.region && zd.region.anchors) {
      anchorPos = [];
      (zd.region.anchors || []).forEach(function (nm) {
        var p = boneLocalPos(nm);
        if (p) anchorPos.push(p);
      });
      if (!anchorPos.length) anchorPos = null;
    }
    var mask;
    try {
      mask = sqfxModule.buildZoneMask(geo, boneIndexByName, zd, anchorPos);
    } catch (e) { mask = null; }
    if (!mask || !mask.weights) { zoneParticles[zd.zone] = 0; return; }
    var w = mask.weights, count = 0;
    for (var v = 0; v < nVerts; v++) {
      if (w[v] > 0) { zoneVerts[v] = 1; zoneOfVert[v] = zd.zone; count++; }
    }
    zoneParticles[zd.zone] = count;
  });
  var pIndex = []; /* mesh vert -> particle id, or -1 */
  var pVert = [];  /* particle id -> mesh vert */
  for (var v = 0; v < nVerts; v++) {
    if (zoneVerts[v]) { pIndex[v] = pVert.length; pVert.push(v); }
    else pIndex[v] = -1;
  }
  if (!pVert.length) return { ok: false, error: 'no zone vertices for XPBD skin world' };

  /* Rest positions (bind space) + tris restricted to particle verts. */
  var rest = new Float32Array(pVert.length * 3);
  for (var p = 0; p < pVert.length; p++) {
    rest[p * 3] = posAttr.getX(pVert[p]);
    rest[p * 3 + 1] = posAttr.getY(pVert[p]);
    rest[p * 3 + 2] = posAttr.getZ(pVert[p]);
  }
  var tris = [];
  var idx = index.array;
  for (var t = 0; t < idx.length; t += 3) {
    var a = pIndex[idx[t]], b = pIndex[idx[t + 1]], c = pIndex[idx[t + 2]];
    if (a >= 0 && b >= 0 && c >= 0) tris.push([a, b, c]);
  }
  if (!tris.length) return { ok: false, error: 'no zone tris for XPBD skin world' };

  var xp = (preset.collision && preset.collision.xpbd) || {};
  var skin = xpbdSkin.buildSkinWorld(rest, tris, {
    edgeStiffness: xp.edge_stiffness != null ? xp.edge_stiffness : 0.6,
    anchorStiffness: xp.anchor_stiffness != null ? xp.anchor_stiffness : 0.02,
    ballFraction: 0.5,
    selfCollide: xp.self_collision !== false
  });

  /* Capsule colliders from preset.collision.capsules {id: {boneA, boneB, radius_m}}.
   * FIX 2026-11-17 (waddle re-shoot v2): boneByName was keyed by RAW
   * runtime names only, while the preset writes raw glTF spellings —
   * the runtime rig strips dots (DEF-thigh.L -> DEF-thighL) and adds
   * (drv) suffixes, so ALL 14 capsules missed (0 attach, D residual
   * 10, measured on the web AND the workhorse GLB). Key by normName
   * too and look up through it, exactly as buildZoneMask does. */
  var colliders = [];
  var boneByName = {};
  bones.forEach(function (b) { boneByName[b.name] = b; boneByName[normName(b.name)] = b; });
  var caps = (preset.collision && preset.collision.capsules) || {};
  var mu = xp.capsule_friction_mu != null ? xp.capsule_friction_mu : 0.8;
  Object.keys(caps).forEach(function (id) {
    var c = caps[id];
    var bA = boneByName[c.boneA] || boneByName[normName(c.boneA)];
    var bB = boneByName[c.boneB] || boneByName[normName(c.boneB)];
    if (!bA || !bB) return; /* missing bone: capsule skipped, recorded below */
    colliders.push({
      id: id, boneA: bA, boneB: bB, radius: c.radius_m,
      col: new xpbdSkin.CapsuleCollider([0, 0, 0], [0, 0, 0], c.radius_m, mu, id)
    });
  });
  var filterPairs = new Set((preset.collision && preset.collision.filter_pairs) || []);
  var particleZones = pVert.map(function (v) { return zoneOfVert[v]; });
  xpbdSkin.attachCapsules(skin, colliders.map(function (c) { return c.col; }),
    particleZones, filterPairs.size ? filterPairs : xpbdSkin.ADRI_FILTER_PAIRS);

  /* Containment (§5): particles pinned by a caller-supplied predicate over
   * (bind position, zone). Stream B supplies the region (Adri cleft pip-out
   * defect #1); until it does, no particle is pinned. */
  var containment = { regions: [], pinned: 0 };
  (opts.containment || []).forEach(function (region) {
    var pinned = 0;
    for (var p2 = 0; p2 < pVert.length; p2++) {
      var vv = pVert[p2];
      var bp = [posAttr.getX(vv), posAttr.getY(vv), posAttr.getZ(vv)];
      if (region.test(bp, zoneOfVert[vv])) { skin.world.invMass[p2] = 0; pinned++; }
    }
    containment.regions.push({ name: region.name, pinned: pinned });
    containment.pinned += pinned;
  });

  /* CPU skinning scratch: skin matrices per bone, dominant-bone quats. */
  var skinIndex = geo.attributes.skinIndex, skinWeight = geo.attributes.skinWeight;
  var boneInverses = mesh.skeleton ? mesh.skeleton.boneInverses : null;

  /* Component read for a (possibly interleaved) BufferAttribute. Staged
   * three is r147: no generic getComponent() — and Adri's skin attributes
   * ARE interleaved (glTF-Transform export), so `.array[v*4+k]` reads
   * GARBAGE (squishyfx.js §buildZoneMask note, measured 2026-11-16).
   * getX/getY/getZ/getW honor stride/offset. FIX 2026-11-17 (successor
   * #4): seedLocalPositions/writeBack called .getComponent() here, so
   * EVERY XPBD step threw 'skinWeight.getComponent is not a function'
   * and XPBD contributed nothing (30/30 warmup steps errored). */
  function attrComp(attr, v, k) {
    if (k === 0) return attr.getX(v);
    if (k === 1) return attr.getY(v);
    if (k === 2) return attr.getZ(v);
    return attr.getW(v);
  }

  var _m = new THREE.Matrix4(), _v = new THREE.Vector3(), _q = new THREE.Quaternion();
  var _q2 = new THREE.Quaternion();
  var seeded = new Float32Array(pVert.length * 3); /* mesh-local seed per frame */
  var prevSeed = new Float32Array(pVert.length * 3);
  var hasPrevSeed = false;

  function seedLocalPositions() {
    mesh.updateMatrixWorld(true);
    /* bone.matrixWorld x boneInverse maps bind -> WORLD space; the skin
     * world lives in mesh-local space (its edges were built in bind
     * space), so pull the seed back through the inverse mesh matrix.
     * With an identity mesh transform this is a no-op; without the
     * pull-back the anchors would drag the skin toward world-space
     * positions while the edges hold bind-space rest lengths. */
    var invMesh = new THREE.Matrix4().copy(mesh.matrixWorld).invert();
    for (var p3 = 0; p3 < pVert.length; p3++) {
      var vi = pVert[p3];
      var x = posAttr.getX(vi), y = posAttr.getY(vi), z = posAttr.getZ(vi);
      var sx = 0, sy = 0, sz = 0;
      if (skinIndex && skinWeight && boneInverses) {
        for (var k = 0; k < 4; k++) {
          var w = attrComp(skinWeight, vi, k);
          if (!w) continue;
          var bi = attrComp(skinIndex, vi, k);
          var bone = bones[bi];
          if (!bone) continue;
          _m.multiplyMatrices(bone.matrixWorld, boneInverses[bi]);
          sx += w * (_m.elements[0] * x + _m.elements[4] * y + _m.elements[8] * z + _m.elements[12]);
          sy += w * (_m.elements[1] * x + _m.elements[5] * y + _m.elements[9] * z + _m.elements[13]);
          sz += w * (_m.elements[2] * x + _m.elements[6] * y + _m.elements[10] * z + _m.elements[14]);
        }
      } else { sx = x; sy = y; sz = z; }
      /* World-space skinned position -> mesh-local (see note above). */
      _v.set(sx, sy, sz).applyMatrix4(invMesh);
      seeded[p3 * 3] = _v.x; seeded[p3 * 3 + 1] = _v.y; seeded[p3 * 3 + 2] = _v.z;
    }
    /* Re-base the solver on the current pose: anchors hold the CURRENT
     * shape (see §4 header for the X2/X3 fixes and why). */
    skin.world.pos.set(seeded);
    skin.world.rest.set(seeded);
    /* FIX X2 (2026-11-17): re-base edge rest lengths to the SEEDED
     * (posed) lengths every frame. The edges were built with BIND rest
     * lengths and _solveEdges enforces them forever (stiffness 0.6,
     * 8 substeps + final passes), so the solver dragged the posed skin
     * back toward the bind shape. With rests re-based, edges preserve
     * the CURRENT posed shape and only resist solver-introduced
     * distortion within the step (capsule pushes, self-collision) —
     * pure contact-response semantics: the skeleton defines the shape,
     * XPBD resolves contacts on top. */
    var _edges = skin.world.edges;
    for (var _ei = 0; _ei < _edges.length; _ei++) {
      var _e = _edges[_ei];
      var _ex = seeded[_e.j * 3] - seeded[_e.i * 3];
      var _ey = seeded[_e.j * 3 + 1] - seeded[_e.i * 3 + 1];
      var _ez = seeded[_e.j * 3 + 2] - seeded[_e.i * 3 + 2];
      _e.rest = Math.sqrt(_ex * _ex + _ey * _ey + _ez * _ez);
    }
    /* FIX X3 (2026-11-17, supersedes the X1 per-substep re-base tried
     * in isolation): zero the solver velocity every frame — prev =
     * seeded. Measured (iso12): with prev = previous frame's seed the
     * write-back baked 50-80% of the per-frame skeletal displacement
     * into the skin (worst-vert frameDelta 256-525 mm -> corrections
     * 189-389 mm). prevSeed is still tracked (kept for diagnostics). */
    skin.world.prev.set(seeded);
    prevSeed.set(seeded);
    hasPrevSeed = true;
  }

  function writeBack() {
    var rec = mesh.userData.__sqfx;
    if (!rec || !rec.disp) return 0;
    var disp = rec.disp;
    var maxCorrMm = 0;
    mesh.getWorldQuaternion(_q2).invert(); /* mesh world quat inverse */
    for (var p4 = 0; p4 < pVert.length; p4++) {
      var cx = skin.world.pos[p4 * 3] - seeded[p4 * 3];
      var cy = skin.world.pos[p4 * 3 + 1] - seeded[p4 * 3 + 1];
      var cz = skin.world.pos[p4 * 3 + 2] - seeded[p4 * 3 + 2];
      var cl2 = cx * cx + cy * cy + cz * cz;
      if (cl2 < 1e-12) continue;
      var vi = pVert[p4];
      /* Mesh-local correction -> pre-skinning displacement via the inverse
       * RELATIVE quaternion of the dominant bone (mesh-local bone rotation).
       * A displacement is a direction: rotation only, no translation. */
      var domBone = -1, domW = 0;
      if (skinWeight && skinIndex) {
        for (var k2 = 0; k2 < 4; k2++) {
          var w2 = attrComp(skinWeight, vi, k2);
          if (w2 > domW) { domW = w2; domBone = attrComp(skinIndex, vi, k2); }
        }
      }
      var lx = cx, ly = cy, lz = cz;
      if (domBone >= 0 && bones[domBone]) {
        bones[domBone].getWorldQuaternion(_q);
        _q.premultiply(_q2); /* qRel = qMesh^-1 * qBone */
        _q.invert();
        _v.set(cx, cy, cz).applyQuaternion(_q);
        lx = _v.x; ly = _v.y; lz = _v.z;
      }
      disp[vi * 3] += lx; disp[vi * 3 + 1] += ly; disp[vi * 3 + 2] += lz;
      var cl = Math.sqrt(cl2);
      if (cl > maxCorrMm) maxCorrMm = cl;
    }
    rec.dispAttr.needsUpdate = true;
    return maxCorrMm * 1000; /* mm */
  }

  return {
    ok: true, particles: pVert.length, tris: tris.length,
    colliders: colliders.length, skippedCapsules: Object.keys(caps).length - colliders.length,
    zoneParticles: zoneParticles,
    containment: containment,
    step: function (dt) {
      seedLocalPositions();
      /* Teleport capsule endpoints from bones, pulled back into mesh-local
       * space through the inverse mesh matrix. */
      var invMesh = _m.copy(mesh.matrixWorld).invert();
      colliders.forEach(function (c) {
        c.boneA.getWorldPosition(_v).applyMatrix4(invMesh);
        var ax = _v.x, ay = _v.y, az = _v.z;
        c.boneB.getWorldPosition(_v).applyMatrix4(invMesh);
        c.col.update([ax, ay, az], [_v.x, _v.y, _v.z], c.radius);
      });
      var sub = (xp.substeps != null ? xp.substeps : 8);
      var iter = (xp.iterations != null ? xp.iterations : 1);
      skin.world.step(dt, sub, iter);
      var maxPenMm = 0;
      colliders.forEach(function (c) {
        if (c.col.maxPen > maxPenMm) maxPenMm = c.col.maxPen;
      });
      /* xpbdWriteBack gate (2026-11-17, waddle re-shoot v2): the
       * adapter's writeBack bakes the XPBD particle-to-seed correction
       * into the SquishyFX displacement attribute. Measured on the
       * waddle clip: maxCorrMm 360-449 mm EVERY frame (36-45 cm) with
       * maxPenMm 63-73 mm and 38-55 contacts — the particles sit
       * 36-45 cm from their seeds, so the correction shreds the mesh
       * into angular plates (visible in every capture frame until this
       * gate; the figure is destroyed, upper body worst). The capsule
       * seeding is not valid for full-body mocap; until it is fixed,
       * a preset can opt out of the mesh write-back (the adapter still
       * simulates + reports contacts, the SquishyFX jiggle still drives
       * the visible soft body). Set preset.collision.xpbd.writeBack =
       * false to opt out. Default (absent/true) is the original
       * behaviour. */
      var maxCorrMm = (xp.writeBack === false) ? 0 : writeBack();
      var contacts = 0;
      colliders.forEach(function (c) { contacts += c.col.contacts; });
      return { contacts: contacts, maxPenMm: maxPenMm * 1000, maxCorrMm: maxCorrMm };
    }
  };
}

/* ------------------------------------------------------------------ */
/* attach                                                              */
/* ------------------------------------------------------------------ */
function attach(THREE, root, preset, opts) {
  opts = opts || {};
  preset = preset || {};
  var status = {
    squishyfx: 'missing', jiggle: 'missing', fsmp: 'not-configured',
    xpbd: 'not-configured', containment: 'pending-stream-b', errors: []
  };

  if (!root) return { ok: false, error: 'BodyPhysics.attach: no root' };
  /* Browser: window.SquishyFX (script tag). Node harness: opts.squishyfxModule. */
  var SQFX = (typeof window !== 'undefined' && window.SquishyFX) || opts.squishyfxModule || null;
  if (!SQFX) return { ok: false, error: 'BodyPhysics.attach: SquishyFX core unavailable (load lab/core/squishyfx.js, or pass opts.squishyfxModule)' };

  var mesh = firstSkinnedMesh(THREE, root);
  if (!mesh) return { ok: false, error: 'BodyPhysics.attach: no SkinnedMesh under root' };

  var sqfx;
  try {
    sqfx = SQFX.attach(THREE, root, preset, {});
  } catch (e) {
    return { ok: false, error: 'BodyPhysics.attach: SquishyFX.attach threw: ' + (e && e.message) };
  }
  if (!sqfx || !sqfx.ok) {
    return { ok: false, error: 'BodyPhysics.attach: SquishyFX.attach failed: ' + ((sqfx && sqfx.error) || 'unknown') };
  }
  status.squishyfx = 'attached';
  status.jiggle = sqfx.boneEngine
    ? ('attached (' + (preset.bone ? 'preset-tuned' : 'defaults') +
       ', ' + sqfx.boneEngine.chains.length + ' chains)')
    : 'unavailable (SquishyFX built no bone engine)';
  status.zones = sqfx.zones.map(function (z) { return z.zone; });
  status.scaleF = sqfx.scaleF;
  status.bindHeightM = sqfx.bindHeightM;

  var handle = {
    ok: true, version: VERSION, preset: preset, mesh: mesh,
    squishyfx: sqfx, jiggle: sqfx.boneEngine || null,
    fsmp: null, xpbd: null,
    status: status, time: 0, framesStepped: 0, framesRendered: 0,
    lastReport: null, ready: null,
    step: step, warmup: warmup, poke: poke, markRendered: markRendered,
    getReport: getReport, detach: detach
  };

  /* ---- async subsystems: FSMP + XPBD. They join when ready; the layer
   * never blocks attach on them, and never fails the whole attach if one
   * of them cannot load. ---- */
  var asyncJobs = [];

  var FSMP = (typeof window !== 'undefined' && window.FSMP) || opts.fsmpModule || null;
  if (preset.fsmp && preset.fsmp.xml && FSMP) {
    status.fsmp = 'loading';
    asyncJobs.push((async function () {
      try {
        var baseUrl = opts.fsmpBaseUrl;
        if (!baseUrl && preset.fsmp.modules && preset.fsmp.modules.core) {
          baseUrl = preset.fsmp.modules.core.replace(/[^/]+$/, '');
        }
        var f = await FSMP.attach(THREE, mesh, baseUrl ? { baseUrl: baseUrl } : {});
        handle.fsmp = f;
        status.fsmp = 'attached';
      } catch (e) {
        status.fsmp = 'unavailable: ' + (e && e.message);
        status.errors.push('fsmp: ' + (e && e.message));
      }
    })());
  } else if (preset.fsmp) {
    status.fsmp = 'not-configured (FSMP core not loaded — pass opts.fsmpModule or load lab/core/fsmp.js)';
  }

  if (preset.collision && preset.collision.xpbd) {
    var skinUrl = opts.xpbdSkinUrl ||
      (preset.collision.module || 'docs/build-a-bitch/ceiling/w8w9/xpbd-skin.mjs');
    status.xpbd = 'loading';
    asyncJobs.push((async function () {
      try {
        var mod = await import(skinUrl);
        var ad = buildXpbdAdapter(THREE, root, mesh, preset, sqfx, mod, opts, SQFX);
        if (!ad.ok) { status.xpbd = 'unavailable: ' + ad.error; status.errors.push('xpbd: ' + ad.error); return; }
        handle.xpbd = ad;
        status.xpbd = 'attached (' + ad.particles + ' particles, ' +
          ad.colliders + ' capsules, ' + ad.skippedCapsules + ' skipped; zone particles ' +
          JSON.stringify(ad.zoneParticles) + ')';
        if (ad.containment.pinned) status.containment = 'active (' + ad.containment.pinned + ' pinned)';
      } catch (e) {
        status.xpbd = 'unavailable: ' + (e && e.message);
        status.errors.push('xpbd: ' + (e && e.message));
      }
    })());
  }

  handle.ready = Promise.all(asyncJobs).then(function () { return handle; });

  function step(dt) {
    dt = dt || 1 / 60;
    handle.time += dt;
    handle.framesStepped++;
    if (handle.fsmp) { try { handle.fsmp.step(dt); } catch (e) { status.errors.push('fsmp.step: ' + e.message); } }
    try { sqfx.step(dt); } catch (e) { status.errors.push('squishyfx.step: ' + e.message); }
    var xpbdReport = null;
    if (handle.xpbd) {
      try { xpbdReport = handle.xpbd.step(dt); } catch (e) { status.errors.push('xpbd.step: ' + e.message); }
    }
    var zones = [];
    try {
      sqfx.zones.forEach(function (z) {
        zones.push({ zone: z.zone, peakMm: Math.round(zonePeakMm(z, sqfx.scaleF) * 10) / 10 });
      });
    } catch (e) { /* peaks unavailable; report carries zones without peaks */ }
    handle.lastReport = {
      frame: handle.framesStepped, time: handle.time,
      zones: zones,
      boneChains: handle.jiggle ? handle.jiggle.chains.map(function (c) {
        return { id: c.id, catId: c.catId, bones: c.bones.length, enabled: c.enabled !== false };
      }) : [],
      fsmp: status.fsmp,
      xpbd: xpbdReport || { status: status.xpbd },
      framesStepped: handle.framesStepped, framesRendered: handle.framesRendered,
      physicsOffFrames: Math.max(0, handle.framesRendered - handle.framesStepped)
    };
    return handle.lastReport;
  }

  /* warmup(n, dt) — settle the dynamic subsystems at the CURRENT pose
   * before the first rendered frame. Attach happens at the bind pose;
   * the clip then teleports the bones to frame 0 in one setTime jump,
   * and the FSMP dynamic bodies need steps at the new pose to converge
   * (measured: breast bone-rig gap 1.31 m on frame 0 without warmup —
   * a visible needle spike; 30 steps at the fixed frame-0 pose closes
   * it and frame 0 renders clean, iso11). Steps the subsystems directly
   * (FSMP -> SquishyFX -> XPBD), NOT through step(): warmup steps are
   * not counted in framesStepped and produce no report. Call AFTER
   * posing the first frame, BEFORE the first render (the proof harness
   * does this on frame 0). */
  function warmup(n, dt) {
    n = (n == null ? 30 : n); dt = dt || 1 / 29.97;
    var xpbdReport = null;
    for (var k = 0; k < n; k++) {
      if (handle.fsmp) { try { handle.fsmp.step(dt); } catch (e) {} }
      try { sqfx.step(dt); } catch (e) {}
      if (handle.xpbd) { try { xpbdReport = handle.xpbd.step(dt); } catch (e) {} }
    }
    return xpbdReport;
  }

  /* One poke fans out to every layer that can take it:
   *  - SquishyFX.slap (surface lattice + slap wave; internally also kicks
   *    the JiggleEngine bone chains via kickAt),
   *  - FSMP.poke (bone-name addressed; only when opts.fsmpBone names a
   *    chain bone for this poke — otherwise the FSMP step already carries
   *    the motion, and a blind poke would throw). */
  function poke(pointWorld, dirWorld, force01, pokeOpts) {
    pokeOpts = pokeOpts || {};
    var out = { squishyfx: null, jiggle: null, fsmp: null };
    try { out.squishyfx = sqfx.slap(pointWorld, dirWorld, force01, pokeOpts); } catch (e) { out.squishyfx = { ok: false, error: e.message }; }
    if (handle.jiggle && (!out.squishyfx || !out.squishyfx.ok)) {
      try { handle.jiggle.kickAt(pointWorld, dirWorld, 0.02 + 0.09 * (force01 || 0.6), 0.45); out.jiggle = { ok: true }; } catch (e) { out.jiggle = { ok: false, error: e.message }; }
    }
    if (handle.fsmp && pokeOpts.fsmpBone) {
      try { handle.fsmp.poke(pokeOpts.fsmpBone, [dirWorld.x, dirWorld.y, dirWorld.z], (force01 || 0.6) * 5); out.fsmp = { ok: true, bone: pokeOpts.fsmpBone }; } catch (e) { out.fsmp = { ok: false, error: e.message }; }
    }
    return out;
  }

  function markRendered() { handle.framesRendered++; }

  function getReport() {
    var r = handle.lastReport || { frame: 0, time: 0, zones: [], boneChains: [], fsmp: status.fsmp, xpbd: { status: status.xpbd }, framesStepped: 0, framesRendered: 0, physicsOffFrames: 0 };
    r.status = status;
    return r;
  }

  function detach() {
    try { if (sqfx.detach) sqfx.detach(); } catch (e) {}
    try { if (handle.fsmp && handle.fsmp.dispose) handle.fsmp.dispose(); } catch (e) {}
    handle.fsmp = null; handle.xpbd = null;
  }

  return handle;
}

return { attach: attach, VERSION: VERSION };
}));
