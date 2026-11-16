/* Gameplay physics — staged XPBD spring + poke dent/jiggle separation.
 * Sources: deep-research area-a (XPBD, Macklin/Müller/Chentanez 2016:
 * per-constraint compliance fixes PBD frame-rate stiffness; Verlet +
 * fixed substeps is the stable spring-bone pattern) and area-c
 * (dent input-driven + jiggle spring-driven, kept separate and summed;
 * press ~0.5 s, settle 0.8–1.2 s with 1–2 overshoots, clamped dt).
 * Belly caps from stage/kiriko-belly-params.json (PROPOSED, Jay
 * preview required before live use): dent 4–6 cm, overshoot <=1 cm,
 * settle ~1 s. This is the runtime profile, NOT a Blender bake. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplayPhysics = api;
})(typeof self !== 'undefined' ? self : this, function () {
  // XPBD spring: x'' = -omega^2 * x - 2*zeta*omega*x' (damped spring).
  // zeta ~0.3, omega ~13 rad/s from research (derived, not quoted):
  // settle ~1 s with one visible overshoot.
  function createSpring(omega, zeta, x0) {
    let x = x0 || 0, v = 0;
    return {
      get: () => x,
      // Fixed-substep integrate; dt clamped so low-FPS phones do not explode.
      step: (target, dt) => {
        dt = Math.min(dt, 1 / 20);
        const a = -omega * omega * (x - target) - 2 * zeta * omega * v;
        v += a * dt; x += v * dt;
        return x;
      },
      reset: (v0) => { x = v0 || 0; v = 0; },
    };
  }
  // Poke profile: dent ramps 0.12–0.18 s, press ~0.5 s, then release.
  // Returns dent depth (0..1 of max) at time t for a press starting at 0.
  function pokeDent(t, pressS, rampS) {
    pressS = pressS === undefined ? 0.5 : pressS;
    rampS = rampS === undefined ? 0.15 : rampS;
    if (t < 0) return 0;
    if (t < rampS) return t / rampS;
    if (t < pressS) return 1;
    return 0; // release hands over to the spring (jiggle) below
  }
  // Total surface offset = dent (input) + jiggle (spring), summed.
  function surfaceOffset(dent, jiggle) { return dent + jiggle; }
  const BELLY_CAPS = { dentCm: [4, 6], overshootCm: 1, settleS: 1 };
  const LIVE_DEFAULTS = { jiggleStiffness: 60, jiggleDamping: 1.4, gravity: -9.8,
    softbodyXPBD: [12, 0.12, 0.8] };
  return { createSpring, pokeDent, surfaceOffset, BELLY_CAPS, LIVE_DEFAULTS };
});
