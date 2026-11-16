// senses_actuators.js — standard-API senses and actuators for the game.
// Every sense/actuator has an off switch and a silent no-op where the
// device does not support it. Nothing here is a hand-tooled substitute:
// Vibration API, DeviceOrientation events, and Pointer/Touch events are
// the web standards; MediaPipe and Three.js are the wired libraries.
// Node syntax check: node --check senses_actuators.js
(function () {
  'use strict';
  var state = { enabled: true, haptics: true, orientation: true };

  function supported() {
    return {
      vibration: typeof navigator !== 'undefined' && 'vibrate' in navigator,
      orientation: typeof window !== 'undefined' && 'DeviceOrientationEvent' in window,
      touch: typeof window !== 'undefined' && ('ontouchstart' in window || navigator.maxTouchPoints > 0),
    };
  }

  // Actuator: haptics. poke 15 ms, press/grab 30-60-30, switch 20 ms.
  // Unsupported or switched off = silent no-op, never an error.
  function buzz(pattern) {
    if (!state.enabled || !state.haptics) return false;
    if (typeof navigator === 'undefined' || !('vibrate' in navigator)) return false;
    try { return navigator.vibrate(pattern); } catch (e) { return false; }
  }
  function pokeBuzz() { return buzz(15); }
  function grabBuzz() { return buzz([30, 60, 30]); }
  function switchBuzz() { return buzz(20); }

  // Sense: DeviceOrientation parallax, clamped to +/-8 degrees.
  // Permission flow (iOS) is requested by the caller; without permission
  // this simply never fires — no fake orientation is synthesized.
  var lastTilt = { beta: 0, gamma: 0 };
  function onOrientation(event) {
    if (!state.enabled || !state.orientation) return;
    var clamp = function (v) { return Math.max(-8, Math.min(8, v || 0)); };
    lastTilt.beta = clamp(event.beta);
    lastTilt.gamma = clamp(event.gamma);
  }
  function tilt() { return { beta: lastTilt.beta, gamma: lastTilt.gamma }; }

  // Sense: touch gestures, the game's own rules (already staged elsewhere,
  // re-stated here so this module is self-describing):
  //   tap <300 ms + <10 px movement + raycast hit = poke
  //   drag = orbit, pinch = zoom, double-tap = frame
  function classifyTouch(start, end) {
    var dt = end.time - start.time;
    var dx = end.x - start.x, dy = end.y - start.y;
    var dist = Math.sqrt(dx * dx + dy * dy);
    if (dt < 300 && dist < 10) return 'tap';
    if (dt < 300 && dist >= 10) return 'drag';
    return 'drag';
  }

  function setEnabled(v) { state.enabled = !!v; }
  function setHaptics(v) { state.haptics = !!v; }
  function setOrientation(v) { state.orientation = !!v; }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { supported: supported, buzz: buzz, pokeBuzz: pokeBuzz,
      grabBuzz: grabBuzz, switchBuzz: switchBuzz, onOrientation: onOrientation,
      tilt: tilt, classifyTouch: classifyTouch, setEnabled: setEnabled,
      setHaptics: setHaptics, setOrientation: setOrientation };
  } else if (typeof window !== 'undefined') {
    window.SensesActuators = { supported: supported, buzz: buzz,
      pokeBuzz: pokeBuzz, grabBuzz: grabBuzz, switchBuzz: switchBuzz,
      onOrientation: onOrientation, tilt: tilt, classifyTouch: classifyTouch,
      setEnabled: setEnabled, setHaptics: setHaptics,
      setOrientation: setOrientation };
  }
})();
