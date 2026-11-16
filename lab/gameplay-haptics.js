/* Gameplay haptics — Vibration API wrapper, staged.
 * Patterns (research: short, distinct, never continuous):
 *  poke/contact: single 15 ms buzz; grab/press: 30 ms, pause, 30 ms;
 *  switch: 20 ms. A user-off switch silences everything. Where the
 *  device/browser has no navigator.vibrate, every call is a silent
 *  no-op and reports supported:false — never an error, never a fake
 *  buzz. The vibrate function is injectable so tests can prove which
 *  pattern fires on which event without a real phone. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplayHaptics = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const PATTERNS = { poke: [15], press: [30, 60, 30], grab: [30, 60, 30], switch: [20] };
  function createHaptics(opts) {
    opts = opts || {};
    const vibrateFn = opts.vibrate || (typeof navigator !== 'undefined' && navigator.vibrate
      ? navigator.vibrate.bind(navigator) : null);
    let enabled = opts.enabled !== false;
    const log = [];
    function fire(event) {
      const pattern = PATTERNS[event];
      if (!pattern) return { fired: false, reason: 'unknown-event' };
      if (!enabled) { log.push({ event, fired: false, reason: 'off' }); return { fired: false, reason: 'off' }; }
      if (!vibrateFn) { log.push({ event, fired: false, reason: 'unsupported' }); return { fired: false, reason: 'unsupported' }; }
      vibrateFn(pattern.slice());
      log.push({ event, fired: true, pattern: pattern.slice() });
      return { fired: true, pattern: pattern.slice() };
    }
    return {
      PATTERNS, fire,
      setEnabled: (v) => { enabled = !!v; },
      isEnabled: () => enabled,
      isSupported: () => !!vibrateFn,
      getLog: () => log.slice(),
    };
  }
  return { PATTERNS, createHaptics };
});
