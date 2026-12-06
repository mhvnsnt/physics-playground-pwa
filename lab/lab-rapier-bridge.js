/* Physique Lab — Rapier bridge.
 * Plain words: a small on/off switch that lets the jiggle and softbody
 * labs borrow the tested Rapier poke work — but only if you turn it on.
 * It starts OFF, so nothing changes for the labs you already use.
 *
 * window.PhysicsLab.rapierBridge = { poke, enabled: false }
 *   enabled: false by default. Call setEnabled(true) to opt in.
 *   poke(impulse): does nothing and returns false while OFF.
 *
 * BACKENDS (2026-12-05): the bridge is now the selectable rigid-body
 * front door the wiring order asked for.
 *   backend 'native' (default): poke hands off to the jiggle lab's own
 *     poke, exactly as before. Nothing about the native solvers changes.
 *   backend 'rapier': poke goes to a real Rapier world (vendored
 *     @dimforge/rapier3d-compat, Apache-2.0, loaded lazily through
 *     lab/core/rapier-loader.js — the same loader the Astra Rapier
 *     verification used). Labs register Rapier rigid bodies with
 *     registerBody(rigidBody); poke applies the impulse to every
 *     registered body and steps the world once. If Rapier has not
 *     loaded yet, poke returns false and the world loads in the
 *     background — it never silently falls back to native, status()
 *     says which world a poke actually went to.
 *   status(): { enabled, backend, rapierReady, worldReady, bodies }
 * PARTIAL — bridge + world wiring is unit-tested; not phone-tested.
 */
(function (root) {
  'use strict';

  var CLAIM_RADIUS = 42;

  var state = {
    backend: 'native',
    world: null,
    worldLoading: false,
    bodies: []
  };

  function rapierReady() {
    return typeof root !== 'undefined' && !!root.RAPIER;
  }

  function ensureWorld() {
    if (state.world || state.worldLoading) return;
    var Loader = root && root.RapierLoader;
    if (!Loader || typeof Loader.load !== 'function') return;
    state.worldLoading = true;
    Loader.load().then(function (RAPIER) {
      state.worldLoading = false;
      if (RAPIER && !state.world) {
        state.world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
      }
    }).catch(function () { state.worldLoading = false; });
  }

  var bridge = {
    enabled: false,
    CLAIM_RADIUS: CLAIM_RADIUS,
    setEnabled: function (on) {
      bridge.enabled = !!on;
      return bridge.enabled;
    },
    setBackend: function (name) {
      if (name === 'rapier' || name === 'native') {
        state.backend = name;
        if (name === 'rapier') ensureWorld();
      }
      return state.backend;
    },
    getBackend: function () { return state.backend; },
    registerBody: function (body) {
      if (body && state.bodies.indexOf(body) === -1) state.bodies.push(body);
      return state.bodies.length;
    },
    clearBodies: function () { state.bodies = []; },
    status: function () {
      return {
        enabled: bridge.enabled,
        backend: state.backend,
        rapierReady: rapierReady(),
        worldReady: !!state.world,
        bodies: state.bodies.length
      };
    },
    poke: function (impulse) {
      if (!bridge.enabled) return false; // OFF by default: change nothing
      if (state.backend === 'rapier') {
        if (!state.world) { ensureWorld(); return false; }
        if (!state.bodies.length) return false;
        var v = impulse && impulse.vector ? impulse.vector
          : { x: (impulse && impulse.x) || 0, y: (impulse && impulse.y) || 0.05, z: (impulse && impulse.z) || 0 };
        var applied = false;
        state.bodies.forEach(function (b) {
          try { b.applyImpulse({ x: v.x, y: v.y, z: v.z }, true); applied = true; } catch (err) { /* body gone */ }
        });
        if (applied) { try { state.world.step(); } catch (err) { return false; } }
        return applied;
      }
      var Lab = root.PhysicsLab;
      var jiggle = Lab && Lab.labs && Lab.labs.jiggle;
      if (jiggle && typeof jiggle.poke === 'function') {
        try { jiggle.poke(impulse); return true; } catch (err) { return false; }
      }
      return false; // no jiggle poke to hand to: change nothing
    }
  };

  if (typeof window !== 'undefined' && window.PhysicsLab) {
    window.PhysicsLab.rapierBridge = bridge;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { rapierBridge: bridge, CLAIM_RADIUS: CLAIM_RADIUS };
  } else {
    root.PhysicsLabRapierBridge = bridge;
  }
})(typeof window !== 'undefined' ? window : globalThis);
