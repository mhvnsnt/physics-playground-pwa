/* Senses — staged: deviceorientation parallax + permission handling.
 * FREE sensory route for a PWA: where the device supports
 * DeviceOrientationEvent and (on iOS) grants permission, a small
 * clamped parallax tilt is applied to the camera; otherwise it is
 * a silent no-op. A user-off switch silences it, exactly like
 * haptics. Angles are clamped to +/-8 degrees so the world never
 * swings wildly. No sensor data is stored or sent anywhere. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplaySenses = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const MAX_TILT_DEG = 8;
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function createParallax(opts) {
    opts = opts || {};
    let enabled = opts.enabled !== false;
    let granted = opts.granted === true; // false until permission granted (or N/A)
    return {
      MAX_TILT_DEG,
      setEnabled: (v) => { enabled = !!v; },
      setGranted: (v) => { granted = !!v; },
      isActive: () => enabled && granted,
      // beta = front/back tilt, gamma = left/right tilt (degrees).
      // Returns camera offsets in degrees, or {0,0} when inactive.
      tilt: (beta, gamma) => {
        if (!enabled || !granted) return { x: 0, y: 0 };
        return { x: clamp(gamma || 0, -MAX_TILT_DEG, MAX_TILT_DEG),
                 y: clamp(beta || 0, -MAX_TILT_DEG, MAX_TILT_DEG) };
      },
      // iOS-style permission flow: requestPermission is injectable;
      // without it, permission is treated as not granted (no-op).
      requestPermission: async (fn) => {
        if (typeof fn !== 'function') return false;
        try { const r = await fn(); granted = (r === 'granted'); return granted; }
        catch (e) { granted = false; return false; }
      },
    };
  }
  return { MAX_TILT_DEG, createParallax };
});
