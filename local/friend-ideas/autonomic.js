/* Physique Lab — Exertion / intimacy meter (safe module).
 * Plain words: a single number, 0 to 1, that rises when a character is
 * working hard or in an intimate scene, and falls back when they rest.
 * This is for a consensual adult NSFW sandbox, adults only, private use
 * only. It is a number and a graph, not a description of any act.
 * Formula (from the friend's spec, reframed): dS/dt = -alpha*S + beta*I*(1-S)
 * Heat: H = 37 + 3.5 * S^2, clamped to 37..40.5 C. No random noise term:
 * a meter should be steady and readable, not jittery.
 */
(function (root) {
  'use strict';
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function createMeter(opts) {
    opts = opts || {};
    var alpha = (opts.alpha !== undefined) ? opts.alpha : 0.10; // decay / second
    var beta = (opts.beta !== undefined) ? opts.beta : 0.50;   // how fast input raises it
    var s = clamp(opts.initial !== undefined ? opts.initial : 0, 0, 1);
    return {
      alpha: alpha, beta: beta,
      get saturation() { return s; },
      get heat() { return 37 + 3.5 * s * s; }, // 37.0 .. 40.5
      step: function (input, dt) {
        input = clamp(input || 0, 0, 1);
        dt = (dt !== undefined && dt > 0) ? dt : 0.016;
        // Euler step of dS/dt = -alpha*S + beta*I*(1-S), clamped 0..1.
        s = clamp(s + (-alpha * s + beta * input * (1 - s)) * dt, 0, 1);
        return s;
      },
      reset: function () { s = 0; }
    };
  }
  var api = { createMeter: createMeter, clamp: clamp };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PhysiqueFriendIdeas = root.PhysiqueFriendIdeas || {};
  root.PhysiqueFriendIdeas.autonomic = api;
})(typeof window !== 'undefined' ? window : globalThis);
