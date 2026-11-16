/* Physique Lab — Exertion sheen (safe module).
 * Plain words: as the meter and heat rise, a surface gets shinier and
 * less rough, like sweat after hard work. This is just numbers for a
 * material: roughness goes down, clearcoat goes up. Nothing graphic.
 * heatFactor = clamp((heat - 37) / 3, 0, 1)
 * amount = saturation * heatFactor
 * roughness = mix(baseRoughness, wetRoughness, amount)
 * clearcoat = mix(baseClearcoat, wetClearcoat, amount)
 * Defaults: base roughness 0.6, wet roughness 0.02, base clearcoat 0,
 * wet clearcoat 1. Tearing / damage effects are NOT included.
 */
(function (root) {
  'use strict';
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function mix(a, b, t) { return a + (b - a) * t; }
  function sheen(saturation, heat, opts) {
    opts = opts || {};
    var heatFactor = clamp((heat - 37) / 3, 0, 1);
    var amount = clamp(saturation || 0, 0, 1) * heatFactor;
    return {
      amount: amount,
      roughness: mix(opts.baseRoughness !== undefined ? opts.baseRoughness : 0.6,
                     opts.wetRoughness !== undefined ? opts.wetRoughness : 0.02, amount),
      clearcoat: mix(opts.baseClearcoat !== undefined ? opts.baseClearcoat : 0,
                     opts.wetClearcoat !== undefined ? opts.wetClearcoat : 1, amount)
    };
  }
  var api = { sheen: sheen, clamp: clamp, mix: mix };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PhysiqueFriendIdeas = root.PhysiqueFriendIdeas || {};
  root.PhysiqueFriendIdeas.wetness = api;
})(typeof window !== 'undefined' ? window : globalThis);
