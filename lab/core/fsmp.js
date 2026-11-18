/* Physique Lab — FSMP bone-chain physics runtime hook (2026-11-17).
 *
 * THIN LOADER for the W10 FSMP port (docs/build-a-bitch/ceiling/w10/).
 * It wires the port's ESM modules into the PP web runtime and does NOT
 * re-implement any physics: the solver, the XML reader, the Naturalis
 * rules, the CBPC pass and the tongue SDF pass all live in the port
 * modules. This file only adapts the three.js skeleton to the port's
 * skeleton interface, loads the assets, and steps the system per frame.
 *
 * WHAT IT BUILDS ON (no second physics system):
 *  - docs/build-a-bitch/ceiling/w10/fsmp.mjs — the FSMP port (GPL-3.0,
 *    DaymareOn/hdtSMP64 @ e52ad96; see W10-REPORT.md for the study).
 *  - lab/core/xpbd.js + docs/build-a-bitch/ceiling/w8w9/xpbd-*.mjs —
 *    the XPBD skin/tongue layer. FSMP is the BONE-CHAIN layer, XPBD the
 *    skin/tongue layer; one system, don't duplicate. The cheek mesh
 *    follows the simulated lattice bones by skinning (the W7
 *    cheek-tent-verlet pattern); the hook exposes the simulated virtual
 *    bone poses for the skinning layer to read, it does not skin itself.
 *  - lab/core/squishyfx.js — the fat-jiggle surface layer. SquishyFX
 *    owns fat jiggle; FSMP owns the bone chains. Both read the same
 *    preset (docs/build-a-bitch/squishyfx/presets/adri.json, `fsmp` block).
 *
 * NATIVE TOPOLOGY IS THE FLOOR: the physics runs ON the GLB as served.
 * No decimation, no proxy mesh, no rig strip. The cheek lattice is
 * virtual bones + skin weights from the mesh's own Face-2 patch, the
 * breast/tongue chains are the model's real bones.
 *
 * LOADING: the vendored Ammo.js is a UMD Emscripten build (script tag,
 * global `Ammo` factory — it has no ESM default export, so dynamic
 * import() of it would fail in the browser). The port modules ARE ESM
 * and are loaded with dynamic import() relative to this script's URL.
 * Assets (XML + JSON) are fetched relative to the same base, with an
 * options.baseUrl override. Default base (this file lives at
 * lab/core/fsmp.js): ../../docs/build-a-bitch/ceiling/w10/.
 *
 * UMD: window.FSMP (browser) / module.exports (node harness).
 * Depends on THREE at attach time (only for the skeleton adapter's
 * quaternion math — the port itself is THREE-free).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(root);
  else root.FSMP = factory(root);
}(typeof self !== 'undefined' ? self : this, function (root) {
'use strict';

/* The script's own URL, captured at load time (document.currentScript is
 * only valid while this script is executing — by the time attach() runs
 * it is null, so the base must be cached here, not computed later). */
var SCRIPT_BASE = (function () {
  try {
    var src = (typeof document !== 'undefined' && document.currentScript && document.currentScript.src) || '';
    if (src) return new URL('../../docs/build-a-bitch/ceiling/w10/', src).href;
  } catch (e) { /* fall through */ }
  return '../../docs/build-a-bitch/ceiling/w10/';
})();

/* ---- name normalisation (measured 2026-11-16, Adri served GLB) ----
 * The names in the GLB JSON chunk are NOT the names three.js exposes at
 * runtime. Dots are stripped (DEF-thigh.L -> DEF-thighL), case shifts
 * (Hips -> hips), and driver suffixes appear. The port folds names to
 * lowercase only, so the adapter normalises BOTH sides (lowercase +
 * strip every non-alphanumeric) and matches on that. */
function normName(name) {
  return String(name).toLowerCase().replace(/[^a-z0-9]/g, '');
}

function scriptBase() {
  return SCRIPT_BASE;
}

function loadScript(url) {
  return new Promise(function (resolve, reject) {
    var s = document.createElement('script');
    s.src = url;
    s.onload = function () { resolve(); };
    s.onerror = function () { reject(new Error('FSMP: failed to load ' + url)); };
    document.head.appendChild(s);
  });
}

function fetchJson(url) {
  return fetch(url).then(function (r) {
    if (!r.ok) throw new Error('FSMP: fetch ' + url + ' -> ' + r.status);
    return r.json();
  });
}
function fetchText(url) {
  return fetch(url).then(function (r) {
    if (!r.ok) throw new Error('FSMP: fetch ' + url + ' -> ' + r.status);
    return r.text();
  });
}

/* THREE quaternion helpers (the port's quat math is plain objects). */
function threeQuatToObj(q) { return { x: q.x, y: q.y, z: q.z, w: q.w }; }
function objToThreeQuat(o, THREE) { return new THREE.Quaternion(o.x, o.y, o.z, o.w); }

/* Compose two (q, p) poses: parent * child (rotations + translated offset). */
function composePose(parent, child) {
  // q = qp * qc; p = pp + R(qp) * pc
  var qp = parent.q, qc = child.q;
  var q = {
    x: qp.w * qc.x + qp.x * qc.w + qp.y * qc.z - qp.z * qc.y,
    y: qp.w * qc.y - qp.x * qc.z + qp.y * qc.w + qp.z * qc.x,
    z: qp.w * qc.z + qp.x * qc.y - qp.y * qc.x + qp.z * qc.w,
    w: qp.w * qc.w - qp.x * qc.x - qp.y * qc.y - qp.z * qc.z,
  };
  var u = { x: qp.x, y: qp.y, z: qp.z }, s = qp.w, v = child.p;
  var c1 = { x: u.y * v.z - u.z * v.y, y: u.z * v.x - u.x * v.z, z: u.x * v.y - u.y * v.x };
  var t = { x: c1.x + s * v.x, y: c1.y + s * v.y, z: c1.z + s * v.z };
  var c2 = { x: u.y * t.z - u.z * t.y, y: u.z * t.x - u.x * t.z, z: u.x * t.y - u.y * t.x };
  var rp = { x: v.x + 2 * c2.x, y: v.y + 2 * c2.y, z: v.z + 2 * c2.z };
  return { q: q, p: { x: parent.p.x + rp.x, y: parent.p.y + rp.y, z: parent.p.z + rp.z }, scale: (parent.scale || 1) * (child.scale || 1) };
}

/* Attach FSMP to a three.js skinned mesh.
 *   THREE: the three.js namespace.
 *   skinnedMesh: THREE.SkinnedMesh (its .skeleton.bones carry the pose).
 *   options: { baseUrl, preset, wind, friction, enableNaturalis=true,
 *              enableCbpc=true, enableTongue=true }
 * Returns a Promise<handle>. handle: { sys, step(dt), poke(bone, dir, forceN),
 *   getVirtualBonePose(name), dispose(), assets }.
 * The caller drives handle.step(dt) once per frame (dt in seconds) and
 * reads handle.getVirtualBonePose(name) for the cheek-lattice skinning. */
async function attach(THREE, skinnedMesh, options) {
  options = options || {};
  var base = options.baseUrl || scriptBase();
  var join = function (name) { return new URL(name, base).href; };

  // 1. Ammo (UMD script tag — see the header note).
  if (typeof root.Ammo !== 'function') {
    await loadScript(join('vendor/ammo/ammo.wasm.js'));
  }
  var AmmoFactory = root.Ammo;
  if (typeof AmmoFactory !== 'function') throw new Error('FSMP: Ammo factory not found after loading vendor/ammo/ammo.wasm.js');
  var Ammo = await AmmoFactory();

  // 2. Port ESM modules (dynamic import, relative to this script).
  var fsmpMod = await import(join('fsmp.mjs'));
  var xmlMod = await import(join('fsmp-xml.mjs'));
  var naturalisMod = await import(join('fsmp-naturalis.mjs'));
  var cbpcMod = await import(join('fsmp-cbpc.mjs'));
  var tongueMod = await import(join('fsmp-tongue.mjs'));

  // 3. Assets.
  var xmlText = await fetchText(join('adri-fsmp.xml'));
  var grid = await fetchJson(join('cheek-grid.json'));
  var cbpcJson = await fetchJson(join('adri-cbpc.json'));
  var tongueJson = await fetchJson(join('tongue-anchors.json'));
  var sdfJson = await fetchJson(join('adri-teeth-sdf-probes.json'));
  var anusGrid = await fetchJson(join('anus-grid.json'));

  // 4. Skeleton adapter.
  var bones = skinnedMesh.skeleton.bones;
  var byNorm = {};
  bones.forEach(function (b) { byNorm[normName(b.name)] = b; });
  // Virtual cheek bones: rest poses are head-local in cheek-grid.json.
  // Their CURRENT world pose = head's current world pose * head-local rest.
  var virtualRest = {}; // normName -> { q, p } head-local rest pose
  var headBone = byNorm[normName('head')];
  if (!headBone) throw new Error('FSMP: no head bone in the skeleton');
  (grid.virtualBones || []).forEach(function (vb) {
    virtualRest[normName(vb.name)] = {
      q: { x: 0, y: 0, z: 0, w: 1 },
      p: { x: vb.headLocal[0], y: vb.headLocal[1], z: vb.headLocal[2] },
      scale: 1,
    };
  });
  // Virtual sphincter-ring bones: rest poses are DEF-spine-local in anus-grid.json.
  // Their CURRENT world pose = DEF-spine's current world pose * spine-local rest.
  // Tolerant: if the skeleton has no DEF-spine (a model without the orifice
  // build), the ring bones are simply not seated — loadSystem creates unseated
  // bones at identity and skips them, and the cheek/tongue sim is unaffected.
  var spineBone = byNorm[normName('DEF-spine')];
  if (spineBone) {
    (anusGrid.virtualBones || []).forEach(function (vb) {
      virtualRest[normName(vb.name)] = {
        q: { x: 0, y: 0, z: 0, w: 1 },
        p: { x: vb.headLocal[0], y: vb.headLocal[1], z: vb.headLocal[2] },
        scale: 1,
        anchor: 'spine',
      };
    });
  }
  function boneWorldPose(bone) {
    // three.js bone world position/quaternion (updates the world matrix).
    bone.updateWorldMatrix(true, false);
    var p = new THREE.Vector3();
    var q = new THREE.Quaternion();
    bone.getWorldPosition(p);
    bone.getWorldQuaternion(q);
    return { q: threeQuatToObj(q), p: { x: p.x, y: p.y, z: p.z }, scale: 1 };
  }
  function headWorldPose() { return boneWorldPose(headBone); }
  function spineWorldPose() { return boneWorldPose(spineBone); }
  var skeleton = {
    getBonePose: function (name) {
      var n = normName(name);
      if (virtualRest[n]) return composePose(virtualRest[n].anchor === 'spine' ? spineWorldPose() : headWorldPose(), virtualRest[n]);
      var b = byNorm[n];
      if (!b) return null;
      return boneWorldPose(b);
    },
    setBonePose: function (name, pose) {
      var n = normName(name);
      if (virtualRest[n]) return; // virtual bones have no three.js bone; the skinning layer reads getVirtualBonePose()
      var b = byNorm[n];
      if (!b) return;
      // Write the simulated WORLD pose back into the bone's LOCAL pose
      // (parent world * local = world, so local = parentWorld^-1 * world).
      var parent = b.parent;
      var pw = { q: { x: 0, y: 0, z: 0, w: 1 }, p: { x: 0, y: 0, z: 0 }, scale: 1 };
      if (parent && parent.isBone) pw = boneWorldPose(parent);
      // q_local = q_parent^-1 * q_world
      var qi = (function (q) {
        var n2 = q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w || 1;
        return { x: -q.x / n2, y: -q.y / n2, z: -q.z / n2, w: q.w / n2 };
      })(pw.q);
      var ql = {
        x: qi.w * pose.q.x + qi.x * pose.q.w + qi.y * pose.q.z - qi.z * pose.q.y,
        y: qi.w * pose.q.y - qi.x * pose.q.z + qi.y * pose.q.w + qi.z * pose.q.x,
        z: qi.w * pose.q.z + qi.x * pose.q.y - qi.y * pose.q.x + qi.z * pose.q.w,
        w: qi.w * pose.q.w - qi.x * pose.q.x - qi.y * pose.q.y - qi.z * pose.q.z,
      };
      // p_local = R(q_parent^-1) * (p_world - p_parent)
      var d = { x: pose.p.x - pw.p.x, y: pose.p.y - pw.p.y, z: pose.p.z - pw.p.z };
      var u = { x: qi.x, y: qi.y, z: qi.z }, s = qi.w;
      var c1 = { x: u.y * d.z - u.z * d.y, y: u.z * d.x - u.x * d.z, z: u.x * d.y - u.y * d.x };
      var t = { x: c1.x + s * d.x, y: c1.y + s * d.y, z: c1.z + s * d.z };
      var c2 = { x: u.y * t.z - u.z * t.y, y: u.z * t.x - u.x * t.z, z: u.x * t.y - u.y * t.x };
      var pl = { x: d.x + 2 * c2.x, y: d.y + 2 * c2.y, z: d.z + 2 * c2.z };
      b.quaternion.copy(objToThreeQuat(ql, THREE));
      b.position.set(pl.x, pl.y, pl.z);
      b.updateMatrix();
    },
  };

  // 5. System + passes.
  var parsed = xmlMod.parsePhysicsXml(xmlText);
  if (parsed.warnings.length) console.warn('FSMP: XML warnings', parsed.warnings);
  var sys = fsmpMod.createFsmpSystem(Ammo);
  fsmpMod.loadSystem(sys, parsed, skeleton);
  var handles = {};
  if (options.enableNaturalis !== false) handles.naturalis = naturalisMod.attachNaturalis(sys, grid);
  if (options.enableCbpc !== false) {
    handles.cbpc = cbpcMod.attachCbpc(sys, cbpcJson, {
      getWorld: function (boneName) {
        var b = byNorm[normName(boneName)];
        if (!b) return null;
        var pose = boneWorldPose(b);
        return { pos: [pose.p.x, pose.p.y, pose.p.z], quat: pose.q };
      },
    });
  }
  if (options.enableTongue !== false) {
    var sdf = tongueMod.loadTeethSdf(sdfJson);
    handles.tongue = tongueMod.attachTongue(sys, sdf, tongueJson, { friction: options.friction !== undefined ? options.friction : 0.3 });
  }
  if (options.wind) fsmpMod.setWind(sys, options.wind);
  fsmpMod.resetSystem(sys);

  // 6. Per-frame step. writeTransform (inside stepFrame) ALREADY calls
  // skeleton.setBonePose for every dynamic bone — the writeback into the
  // three.js skeleton happens there, through the adapter above. This
  // step only stashes the VIRTUAL bone poses (writeTransform calls
  // setBonePose for them too, but the adapter no-ops virtual bones —
  // they have no three.js bone; the cheek skinning layer reads them
  // from getVirtualBonePose and compares against their rest world pose).
  var virtualPoses = {}; // normName -> { q, p } simulated world pose (for the skinning layer)
  function step(dt) {
    fsmpMod.stepFrame(sys, dt);
    sys.boneList.forEach(function (bone) {
      if (virtualRest[normName(bone.name)]) {
        virtualPoses[normName(bone.name)] = { q: bone.currentTransform.q, p: bone.currentTransform.p };
      }
    });
    skinnedMesh.skeleton.update();
  }
  function poke(boneName, dir, forceN) {
    var bone = sys.bones.get(String(boneName).toLowerCase());
    if (!bone) throw new Error('FSMP.poke: no bone ' + boneName);
    var l = Math.hypot(dir[0], dir[1], dir[2]) || 1;
    bone.rig.applyCentralForce(new Ammo.btVector3(
      (dir[0] / l) * forceN, (dir[1] / l) * forceN, (dir[2] / l) * forceN));
  }
  /* Positional drive: move a DYNAMIC bone's world position to `pos`
   * ([x,y,z] metres) for this frame — a hand (or finger) pushing the
   * flesh by contact. The bone springs back via its constraints once the
   * drive stops. Use this (not poke) for translation-locked chains: a
   * 6DoF with linear limits 0 eats a central force (the solver cancels
   * the translation), so a force cannot move the breast/tongue chains —
   * the bench proved the same (its jiggle displaces the bone, it does
   * not force it). The drive sets all three transform stores (see
   * setRigTransform) so the position holds through the step. */
  function drive(boneName, pos) {
    var bone = sys.bones.get(String(boneName).toLowerCase());
    if (!bone) throw new Error('FSMP.drive: no bone ' + boneName);
    var t = bone.rig.getWorldTransform();
    var nt = new Ammo.btTransform();
    nt.setIdentity();
    nt.setOrigin(new Ammo.btVector3(pos[0], pos[1], pos[2]));
    nt.setRotation(t.getRotation());
    fsmpMod.setRigTransform(bone, nt);
    // A driven bone has no velocity of its own — zero it so the solver
    // does not carry a stale velocity into the release.
    bone.rig.setLinearVelocity(new Ammo.btVector3(0, 0, 0));
    bone.rig.setAngularVelocity(new Ammo.btVector3(0, 0, 0));
  }

  return {
    sys: sys,
    handles: handles,
    assets: { grid: grid, cbpc: cbpcJson, tongue: tongueJson },
    step: step,
    poke: poke,
    drive: drive,
    getVirtualBonePose: function (name) { return virtualPoses[normName(name)] || null; },
    dispose: function () {
      if (handles.naturalis) handles.naturalis.detach();
      if (handles.cbpc) handles.cbpc.detach();
      if (handles.tongue) handles.tongue.detach();
    },
  };
}

return { attach: attach, normName: normName };
}));
