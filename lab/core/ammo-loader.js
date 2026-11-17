/* Physique Lab — standalone Ammo.js loader + capability probe (2026-11-17).
 *
 * The vendored Ammo.js (kripken build, docs/build-a-bitch/ceiling/w10/
 * vendor/ammo/, zlib) is the physics engine the FSMP port runs on — but
 * until this file it had no standalone loader: the only way to reach it
 * was through FSMP.attach(). This loader gives any lab (and the Ammo
 * probe lab) a direct handle, and `probe()` reports empirically which
 * Bullet classes the build actually exports.
 *
 * MEASURED 2026-11-17 (node probe, 1,723 exports): ZERO exports match
 * /deform/i — no btDeformableBody / btDeformableMultiBody /
 * btDeformableRigidBody / btDeformableContactProjection. A custom Bullet
 * deformable build is DROPPED (C-18 decision, see W10-REPORT.md).
 * Soft-body IS present: btSoftBody, btSoftBodyHelpers (CreateEllipsoid /
 * CreatePatch / CreateRope / CreateFromTriMesh), btSoftBodyWorldInfo,
 * btSoftBodyRigidBodyCollisionConfiguration, btGeneric6DofSpringConstraint.
 *
 * UMD: window.AmmoLoader (browser) / module.exports (node harness).
 * The vendored Ammo is a UMD Emscripten build (script tag, global `Ammo`
 * factory); dynamic import() of it would fail in the browser.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(root);
  else root.AmmoLoader = factory(root);
}(typeof self !== 'undefined' ? self : this, function (root) {
'use strict';

var SCRIPT_BASE = (function () {
  try {
    var src = (typeof document !== 'undefined' && document.currentScript && document.currentScript.src) || '';
    if (src) return new URL('../../docs/build-a-bitch/ceiling/w10/vendor/ammo/', src).href;
  } catch (e) { /* fall through */ }
  return '../../docs/build-a-bitch/ceiling/w10/vendor/ammo/';
})();

var cached = null; // Promise<Ammo>

function loadScript(url) {
  return new Promise(function (resolve, reject) {
    var s = document.createElement('script');
    s.src = url;
    s.onload = function () { resolve(); };
    s.onerror = function () { reject(new Error('AmmoLoader: failed to load ' + url)); };
    document.head.appendChild(s);
  });
}

/* Load the vendored Ammo.js and return the initialised Ammo namespace.
 * Cached: the second call returns the same instance, never a second
 * Emscripten boot. baseUrl overrides the vendor dir (tests). */
function load(baseUrl) {
  if (cached) return cached;
  cached = (async function () {
    var base = baseUrl || SCRIPT_BASE;
    if (typeof root.Ammo !== 'function') {
      await loadScript(new URL('ammo.wasm.js', base).href);
    }
    var AmmoFactory = root.Ammo;
    if (typeof AmmoFactory !== 'function') throw new Error('AmmoLoader: Ammo factory not found after loading ammo.wasm.js');
    return AmmoFactory();
  })();
  cached.catch(function () { cached = null; });
  return cached;
}

/* Empirically probe a loaded Ammo namespace: which deformable / soft-body
 * classes the build actually exports, plus a functional smoke test
 * (soft-rigid world + soft-body ellipsoid constructs). No guessing from
 * version strings — the exports are the verdict. */
function probe(Ammo) {
  var keys = Object.keys(Ammo);
  function match(re) { return keys.filter(function (k) { return re.test(k); }).sort(); }
  var out = {
    totalExports: keys.length,
    deformable: match(/deform/i),
    hasBtSoftBody: typeof Ammo.btSoftBody === 'function',
    hasBtSoftBodyHelpers: typeof Ammo.btSoftBodyHelpers === 'function',
    hasBtSoftBodyWorldInfo: typeof Ammo.btSoftBodyWorldInfo === 'function',
    hasBtSoftRigidDynamicsWorld: typeof Ammo.btSoftRigidDynamicsWorld === 'function',
    hasBtGeneric6DofSpringConstraint: typeof Ammo.btGeneric6DofSpringConstraint === 'function',
    hasBtDeformableBody: typeof Ammo.btDeformableBody === 'function',
    hasBtDeformableMultiBody: typeof Ammo.btDeformableMultiBody === 'function',
    hasBtDeformableRigidBody: typeof Ammo.btDeformableRigidBody === 'function',
    hasBtDeformableContactProjection: typeof Ammo.btDeformableContactProjection === 'function',
    smoke: {},
  };
  try {
    var config = new Ammo.btSoftBodyRigidBodyCollisionConfiguration();
    var world = new Ammo.btSoftRigidDynamicsWorld(
      new Ammo.btCollisionDispatcher(config),
      new Ammo.btDbvtBroadphase(),
      new Ammo.btSequentialImpulseConstraintSolver(), config);
    world.setGravity(new Ammo.btVector3(0, -9.8, 0));
    var info = new Ammo.btSoftBodyWorldInfo();
    out.smoke.rigidWorld = 'ok';
    out.smoke.softBodyWorldInfo = 'ok';
    var body = new Ammo.btSoftBodyHelpers().CreateEllipsoid(
      info, new Ammo.btVector3(0, 0, 0), new Ammo.btVector3(0.1, 0.1, 0.1), 10);
    out.smoke.createEllipsoid = body ? 'ok' : 'null';
    world.addSoftBody(body, 1, -1);
    world.stepSimulation(1 / 60, 1);
    out.smoke.stepSimulation = 'ok';
  } catch (e) {
    out.smoke.error = String((e && e.message) || e);
  }
  return out;
}

return { load: load, probe: probe };
}));
