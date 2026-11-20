// Life systems, reusable, system level only. Adults only, consensual adult
// framing only, private only. No graphic detail. Parameters only.
// Breath: chest scale/rotation sine. Blink: eyelid morph/rotation pulse.
// Gaze: eye bone target jumps. Jiggle: Verlet rope with lag/settle.
// Saturation/heat/heart/breath: Lae'zel biomechanics numbers, measured.
// CLASSIC SCRIPT (2026-11-19): PerfLoad loads this file as a plain
// <script>, so it must not use module syntax — `export const LIFE`
// threw "Unexpected token 'export'" and popped the load-error panel
// over the Lab tab. Consumers (lab-body-loop.js) read the bare
// global LIFE, so a top-level var is the whole wiring.
var LIFE = {
  breathRest: 14, breathExerted: 18, // breaths per minute
  heartRest: 72, heartMax: 100, // bpm at S=0 / S=1
  heatBase: 37, heatMax: 40.5, // C, heat = 37 + 3.5*S^2
  jiggle: { stiffness: 60, damping: 1.4, gravity: -9.8 },
  softbody: { stiffness: 12, damping: 0.12, pressure: 0.8 },
  // S: saturation, I: input 0-1. dS/dt = -0.10*S + 0.50*I*(1-S), clamped 0-1
  saturationStep(S, I, dt) {
    return Math.max(0, Math.min(1, S + (-0.10 * S + 0.50 * I * (1 - S)) * dt));
  },
  heat(S) { return 37 + 3.5 * S * S; },
  heart(S) { return 72 + 28 * S; },
  breath(S) { return 14 + 4 * S; },
  pelvicPulse(S) { return 0.02 + 0.06 * S; },
  wetnessRoughness(S) { return 0.6 - 0.58 * S; }, // 0.6 -> 0.02
  // intensity slider 0-1 with decay back to neutral when input stops
  intensityDecay(v, dt, rate = 0.25) { return Math.max(0, v - rate * dt); },
};
