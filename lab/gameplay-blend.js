/* Animation blending — staged state machine, patterns rebuilt.
 * Research (this job's pass): Unreal Anim Blueprint state machines
 * (flat, not nested) + blend spaces by speed; crossfade between
 * clips over a duration; additive layers on top of a base clip
 * (e.g. wave while walking). States here: idle, walk, dwell,
 * interact, plus an additive 'gesture' layer (wave/point) that
 * never replaces the base. Blend times: idle<->walk 0.25 s,
 * any->interact 0.2 s, interact->idle 0.3 s. A clip is named by
 * its library clip_id; nothing here invents a clip — the caller
 * supplies clips that exist (see characters.json + the
 * animation-library index). */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplayBlend = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const BLEND_TIMES = { 'idle-walk': 0.25, 'walk-idle': 0.25, 'idle-dwell': 0.3, 'dwell-idle': 0.3,
    'idle-interact': 0.2, 'walk-interact': 0.2, 'interact-idle': 0.3, 'interact-walk': 0.3, 'dwell-interact': 0.2 };
  const VALID = ['idle', 'walk', 'dwell', 'interact'];
  function blendTime(from, to) {
    return BLEND_TIMES[`${from}-${to}`] !== undefined ? BLEND_TIMES[`${from}-${to}`] : 0.25;
  }
  function createBlender(initialClip) {
    let state = 'idle', clip = initialClip || null, blend = 0, blendDur = 0, gesture = null;
    return {
      getState: () => state, getClip: () => clip, getBlend: () => blend,
      getGesture: () => gesture,
      transition: (to, nextClip) => {
        if (!VALID.includes(to)) return { ok: false, reason: 'bad-state' };
        blendDur = blendTime(state, to); blend = 0; state = to; if (nextClip) clip = nextClip;
        return { ok: true, state, blendDur };
      },
      step: (dt) => { if (blend < blendDur) blend = Math.min(blendDur, blend + dt); return blend / (blendDur || 1); },
      isBlending: () => blend < blendDur,
      // Additive gesture layer: plays over the base without replacing it.
      setGesture: (g) => { gesture = g; return { ok: true, gesture }; },
      clearGesture: () => { gesture = null; return { ok: true }; },
      // Speed blend space (1D): 0 = idle, 0.9 = walk speed in v6 tick.
      speedState: (speed) => (speed <= 0.05 ? 'idle' : 'walk'),
    };
  }
  return { BLEND_TIMES, VALID, blendTime, createBlender };
});
