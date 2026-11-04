/* Physique Lab — Rapier bridge (STAGED, wiring only).
 * Plain words: a small on/off switch that lets the jiggle and softbody
 * labs borrow the tested Rapier poke work — but only if you turn it on.
 * It starts OFF, so nothing changes for the labs you already use.
 * Turning it on does NOT swap out their own solvers; it only offers
 * an extra poke helper they can call if they want it.
 *
 * window.PhysicsLab.rapierBridge = { poke, enabled: false }
 *   enabled: false by default. Call setEnabled(true) to opt in.
 *   poke(impulse): does nothing and returns false while OFF. While ON
 *     it hands the poke to the jiggle lab's own poke, if that lab
 *     offers one; otherwise it still returns false and changes nothing.
 *   CLAIM_RADIUS: 42 px, the same claim rule as the touch lab.
 * PARTIAL — wiring only, not phone-tested, not real-model-tested.
 * No Rapier engine file is loaded by this bridge itself.
 */
(function (root) {
  'use strict';

  var CLAIM_RADIUS = 42;

  var bridge = {
    enabled: false,
    CLAIM_RADIUS: CLAIM_RADIUS,
    setEnabled: function (on) {
      bridge.enabled = !!on;
      return bridge.enabled;
    },
    poke: function (impulse) {
      if (!bridge.enabled) return false; // OFF by default: change nothing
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
