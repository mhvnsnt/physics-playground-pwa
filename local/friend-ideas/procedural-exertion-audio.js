/* Physique Lab — Exertion audio (safe module).
 * Plain words: a soft breathing / exertion sound made by the browser
 * itself, no recorded audio files. Pitch rises with strain, volume
 * follows chest movement and the meter. It is OFF by default: the user
 * must turn it on, and can mute it at any time. No voice lines, no
 * act-specific sounds — just exertion, for a consensual adult sandbox.
 * F0 = base + deltaF * strain. gain = clamp((chest - 0.85) / 0.3, 0, 1)
 *   * saturation * 0.3, and 0 when muted or off.
 */
(function (root) {
  'use strict';
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function pitch(base, deltaF, strain) {
    return base + deltaF * clamp(strain || 0, 0, 1);
  }
  function gain(chest, saturation, opts) {
    opts = opts || {};
    if (!opts.enabled) return 0; // off by default
    var g = clamp((chest - 0.85) / 0.3, 0, 1) * clamp(saturation || 0, 0, 1) * 0.3;
    return opts.muted ? 0 : g;
  }
  // Browser-only helper: creates an oscillator + gain node. Returns null
  // (not an error) when Web Audio is unavailable, e.g. in Node tests.
  function createNodes(audioCtx, opts) {
    if (!audioCtx || typeof audioCtx.createOscillator !== 'function') return null;
    opts = opts || {};
    var osc = audioCtx.createOscillator();
    osc.type = 'sawtooth';
    osc.frequency.value = opts.base || 90;
    var g = audioCtx.createGain();
    g.gain.value = 0;
    osc.connect(g);
    return { osc: osc, gainNode: g };
  }
  var api = { pitch: pitch, gain: gain, createNodes: createNodes, clamp: clamp };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PhysiqueFriendIdeas = root.PhysiqueFriendIdeas || {};
  root.PhysiqueFriendIdeas.audio = api;
})(typeof window !== 'undefined' ? window : globalThis);
