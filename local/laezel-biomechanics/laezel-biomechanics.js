/* Physique Lab — Lae'zel biomechanics, own-build system module.
 * Plain words: numbers and low-poly proxies that sit INSIDE the body
 * mesh, so a private adult sandbox can show pulse, breath, fluid
 * wetness and soft-tissue deformation reacting over time.
 * This is a simulation system, not a medical model and not a copy of
 * any game file, texture, or scan dataset. Organs here are simple
 * ellipsoid proxies, positioned by skeleton bone anchors, with a
 * volume and a deformation response. No graphic description of acts
 * is in this code; it is parameters, anchors, and formulas only.
 *
 * Reused, unchanged in meaning, from local/friend-ideas:
 *   saturation S: dS/dt = -alpha*S + beta*I*(1-S), alpha 0.10, beta 0.50
 *   heat H = 37 + 3.5*S^2, clamped 37..40.5 C
 *   wetness: roughness 0.6 -> 0.02 as amount rises (friend-ideas wetness)
 *   jiggle poke: impulse 1.0, exponential decay at damping 1.4
 */
(function (root) {
  'use strict';
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function pulseWave(phase) {
    // Systolic-style peak: phase 0..1, peak near 0.15, narrow width.
    var d = phase - 0.15; var w = 0.09;
    return Math.exp(-(d * d) / (w * w));
  }
  // General adult resting heart-rate range, public textbook range:
  // 60-100 beats per minute at rest. Default in this system is 72.
  // Breath: general adult resting range 12-20 breaths/min, default 14.
  function createSystem(opts) {
    opts = opts || {};
    var alpha = 0.10, beta = 0.50, S = 0, t = 0;
    var poke = 0, pokeTime = 0;
    var fluidViscosity = opts.fluidViscosity !== undefined ? opts.fluidViscosity : 0.6;
    return {
      get time() { return t; },
      get saturation() { return S; },
      get heat() { return 37 + 3.5 * S * S; },
      get heartBpm() { return 72 + 28 * S; }, // 72 at rest, 100 at S=1
      get breathPerMin() { return 14 + 4 * S; },
      get engorgement() { return S; }, // 0..1, blood-flow proxy for pelvic tissue
      get fluidVolume() { return S; }, // 0..1 proxy volume, unitless
      get fluidViscosity() { return fluidViscosity; },
      get fluidFlow() { return S * (0.5 + 0.5 * pulseWave(((t * (72 + 28 * S) / 60) % 1 + 1) % 1)); },
      get wetness() {
        var heatFactor = clamp((this.heat - 37) / 3, 0, 1);
        var amount = S * heatFactor;
        return { amount: amount, roughness: 0.6 + (0.02 - 0.6) * amount, clearcoat: amount };
      },
      get pokeImpulse() { return poke; },
      heartPulse: function (delaySec) {
        var bpm = 72 + 28 * S;
        var phase = (((t - (delaySec || 0)) * bpm / 60) % 1 + 1) % 1;
        return pulseWave(phase);
      },
      breath: function () {
        var br = 14 + 4 * S;
        return Math.sin(2 * Math.PI * br / 60 * t) * (0.01 + 0.01 * S);
      },
      pelvicPulse: function () {
        // Pelvic response = blood pulse (delayed 0.18 s, travelling wave)
        // + a slow pelvic-floor contraction rhythm at 0.8 Hz, both scaled
        // by engorgement S. Amplitudes are simulation tunables, not
        // clinical measurements.
        var amp = 0.02 + 0.06 * S;
        var contraction = (S > 0.3 ? 1 : S / 0.3) * Math.sin(2 * Math.PI * 0.8 * t);
        return amp * this.heartPulse(0.18) + 0.01 * S * contraction;
      },
      chestScale: function () { return 1 + this.breath() * 2 + this.heartPulse(0) * 0.015; },
      bellyScale: function () { return 1 + this.breath() * 1.5 + S * 0.01; },
      pelvicScale: function () { return 1 + this.pelvicPulse(); },
      organScales: function () {
        var hp = this.heartPulse(0), hpPelvic = this.heartPulse(0.18), br = this.breath();
        return {
          heart: 1 + hp * 0.08,
          lung_L: 1 + br * 6, lung_R: 1 + br * 6,
          liver: 1 + hp * 0.01 + br * 2,
          stomach: 1 + br * 2,
          intestines: 1 + hp * 0.01 + S * 0.01,
          bladder: 1 + S * 0.02,
          uterus_ovaries: 1 + this.pelvicPulse(),
          pelvic_floor: 1 + this.pelvicPulse() * 1.2
        };
      },
      poke: function () { poke = 1; pokeTime = 0; },
      step: function (input, dt) {
        dt = (dt !== undefined && dt > 0) ? dt : 0.016;
        input = clamp(input || 0, 0, 1);
        S = clamp(S + (-alpha * S + beta * input * (1 - S)) * dt, 0, 1);
        t += dt;
        if (poke > 0.001) { pokeTime += dt; poke *= Math.exp(-1.4 * dt); } else { poke = 0; }
        return S;
      }
    };
  }
  // Own-build organ proxies. Radii are model-space ellipsoid radii
  // (relative, not a scan), volumes are 4/3*pi*a*b*c from those radii.
  // Anchors are verified Lae'zel GLB bone names (see laezel-bone-map.json).
  var ORGANS = [
    { id: 'heart', anchor: 'chestUpper', shape: 'ellipsoid', radii: [0.09, 0.11, 0.08], function: 'pulse source (heartbeat)', deformation: 'scale with heartPulse, coeff 0.08' },
    { id: 'lung_L', anchor: 'chestLower', side: 'L', shape: 'ellipsoid', radii: [0.10, 0.16, 0.08], function: 'breath volume', deformation: 'scale with breath' },
    { id: 'lung_R', anchor: 'chestLower', side: 'R', shape: 'ellipsoid', radii: [0.10, 0.16, 0.08], function: 'breath volume', deformation: 'scale with breath' },
    { id: 'liver', anchor: 'abdomenUpper', shape: 'ellipsoid', radii: [0.13, 0.07, 0.09], function: 'metabolic volume proxy', deformation: 'small pulse + breath' },
    { id: 'stomach', anchor: 'abdomenUpper', shape: 'ellipsoid', radii: [0.09, 0.07, 0.07], function: 'digestive volume proxy', deformation: 'breath' },
    { id: 'intestines', anchor: 'abdomenLower', shape: 'ellipsoid', radii: [0.14, 0.10, 0.09], function: 'digestive volume proxy', deformation: 'small pulse + engorgement' },
    { id: 'bladder', anchor: 'pelvis', shape: 'ellipsoid', radii: [0.07, 0.06, 0.06], function: 'fluid volume proxy', deformation: 'fluid volume S' },
    { id: 'uterus_ovaries', anchor: 'pelvis', shape: 'ellipsoid', radii: [0.06, 0.05, 0.05], function: 'pelvic organ proxy', deformation: 'pelvicPulse (engorgement + contraction)' },
    { id: 'pelvic_floor', anchor: 'pelvis', shape: 'disc', radii: [0.12, 0.03, 0.10], function: 'pelvic floor muscle group', deformation: 'pelvicPulse x 1.2 (contraction rhythm)' }
  ];
  ORGANS.forEach(function (o) {
    o.volume_proxy = 4 / 3 * Math.PI * o.radii[0] * o.radii[1] * o.radii[2];
  });
  var api = { createSystem: createSystem, organs: ORGANS, pulseWave: pulseWave, clamp: clamp };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PhysiqueLaezelBiomech = api;
})(typeof window !== 'undefined' ? window : globalThis);
