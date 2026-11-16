// Rapier + XPBD solver contract — PWA lab integration (workspace, NOT served yet).
// Follows the real PWA lab claim rule, as documented in the repo:
//   a lab claims a gesture by returning true from onPointerDown;
//   OrbitControls owns the camera otherwise.
// This file does NOT overwrite lab/lab.js. Merging it into the served lab
// is a separate, Jay-confirmed step, because the served lab was not cloned
// locally in this job — only the workspace top-3 lab and the gesture demo
// were available here to check the rule against.
//
// Wiring: createRapierLab() -> { onPointerDown, onPointerUp, step, poke, chains }
//   - onPointerDown(x, y): if the pointer is within 42 px of a jiggle-chain
//     dot (same radius as the gesture demo), that chain is selected and the
//     gesture is CLAIMED (return true); OrbitControls must then ignore it.
//   - Otherwise return false: OrbitControls keeps rotate / pinch / pan.
//   - poke(): impulse on the selected chain, using rapier-xpbd.js defaults
//     (stiffness 60, damping 1.4, gravity -9.8).
//   - step(dt): advances all chains + the softbody cage one solver step.
// In Node this module loads rapier-xpbd.js via require(); in a browser
// page, include rapier-xpbd.js first (it must export the same functions
// on window.PhysiqueRapier — see the browser shim at the bottom).
(function (root) {
  var R = null;
  if (typeof require === 'function') {
    try { R = require('./rapier-xpbd.js'); } catch (e) { R = null; }
  }
  if (!R && root.PhysiqueRapier) R = root.PhysiqueRapier;
  if (!R) throw new Error('rapier-xpbd.js not loaded: require it (Node) or include it first (browser)');

  function createRapierLab() {
    var chains = {
      breast: R.makeChain(5, 0.2),
      butt: R.makeChain(5, 0.2),
      thigh: R.makeChain(5, 0.2),
    };
    // Screen dots for the three chains, in lab-canvas coordinates.
    var dots = { breast: { x: 100, y: 60 }, butt: { x: 200, y: 60 }, thigh: { x: 300, y: 60 } };
    var CLAIM_RADIUS = 42;
    var selected = 'breast';
    var claimed = false;
    var blob = R.makeBlob ? R.makeBlob(0.5) : null;

    function onPointerDown(x, y) {
      claimed = false;
      for (var name in dots) {
        var d = dots[name];
        if (Math.hypot(x - d.x, y - d.y) <= CLAIM_RADIUS) {
          selected = name;
          claimed = true;
          return true; // claimed: OrbitControls must ignore this pointer
        }
      }
      return false; // not claimed: OrbitControls owns it
    }
    function onPointerUp() { claimed = false; }
    function poke(impulse) {
      R.jiggleStep(chains[selected], 1 / 60, impulse || { x: 0.5, y: 0, z: 0 });
    }
    function step(dt) {
      for (var name in chains) R.jiggleStep(chains[name], dt, null);
      if (blob) R.softbodyStep(blob, dt);
    }
    return {
      chains: chains, dots: dots, CLAIM_RADIUS: CLAIM_RADIUS,
      get selected() { return selected; },
      get claimed() { return claimed; },
      onPointerDown: onPointerDown, onPointerUp: onPointerUp, poke: poke, step: step,
    };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { createRapierLab: createRapierLab };
  } else {
    root.PhysiqueRapierLab = { createRapierLab: createRapierLab };
  }
})(typeof window !== 'undefined' ? window : globalThis);
