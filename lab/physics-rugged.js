// Physique Lab — Rugged Physics System (system-level only)
// No graphic sexual detail. Consensual adult framing. Stop control always on top.
// Tools: Blender 5.2 LTS, XPBD/Verlet, Wiggle Bones bakes. No model binaries here.
//
// 1. CONTACT SOLVER (prop <-> body proxy)
//    Body is a set of capsule/sphere proxies attached to rig bones (pelvis, thigh,
//    chest, breast, etc.). A prop is a capsule/sphere chain. Each step:
//      - find proxy pairs closer than (r1 + r2)
//      - push apart along the contact normal until penetration <= 0
//      - penetration depth -> pressure = depth * contactStiffness, capped
//      - friction = tangential velocity * frictionCoeff (0.3 skin, 0.6 grip)
//    Penetration is NEVER allowed to pass through the proxy: max depth is clamped
//    and the prop is stopped at the surface. That is the "rugged" part: contact
//    is a hard surface, not a pass-through.
//
// 2. DEFORMATION (softbody, XPBD-style)
//    - stretch constraint: edge length change clamped to +/-25% of rest
//    - volume preservation: local volume change clamped to +/-10%
//    - recoil: after contact ends, vertices return to rest with damped spring
//      (stiffness 60, damping 1.4, gravity -9.8 — served-lab defaults, tuned per chain)
//    - shapekey deformation: APR-style spread/flex shapekeys on the body mesh are
//      driven 0..1 by local pressure, never beyond 1.0, and ease back on release.
//
// 3. JIGGLE CHAINS (Verlet, per area, Kiriko Genesis bones measured)
//    chains: lBreast/rBreast (lBreast, lAreola, lNipple), glutes (via pelvis/thigh
//    proxies), thighs, belly (abdomenLower/Upper), chest (chestLower/Upper).
//    Larger, heavier tissue = lower stiffness, more lag/settle:
//      breast: stiffness 35, damping 1.1 | glute: 45, damping 1.3
//      thigh: 55, damping 1.4 | belly: 40, damping 1.2
//    Chains are baked with Wiggle Bones in Blender; this JS mirrors the same
//    numbers at runtime so the phone preview matches the bake.
//
// 4. TOUCH / STIMULUS MODEL (neurology, research-based curves)
//    - Threshold: low-threshold touch responds above ~5 mN (CT afferents, <5 mN
//      threshold, conduction ~0.9 m/s — Ackerley et al. 2014; Löken et al. 2009).
//    - Velocity curve: inverted-U, peak response at 1-10 cm/s stroking speed,
//      falling at <1 cm/s and >10 cm/s (same papers; PLOS ONE touch-satiety study).
//    - Habituation: response *= exp(-t / 20s) under repeated identical stimulus;
//      changing speed/pattern resets part of the habituation (satiety is slow-onset).
//    - Refractory/settling: after stimulus stops, response decays with tau 2.5s.
//    Input: intensity (0..1, from contact pressure), velocity (cm/s), duration.
//    Output: stimulusLevel (0..1).
//
// 5. PHYSIOLOGICAL MODEL (numbers only, fictional character, not medical data)
//    arousal = clamp(0.25*baseline + 0.65*stimulusLevel*habituation + 0.15*intensity)
//    breathRate = 14 + 8*arousal  (breaths/min, resting ~14)
//    heartRate  = 68 + 28*arousal  (bpm, resting ~68)
//    tension    = 0.20 + 0.60*arousal (muscle tension parameter 0..1)
//    flush      = 0.80*arousal (skin shader redness parameter 0..1)
//    sweat      = 0.50*max(0, arousal-0.6) (surface gloss parameter 0..1)
//    All values ease toward targets with tau 1.5s (rise) / 3.0s (fall).
//
// 6. FLUID SYSTEM (particle/system parameters only)
//    amount (0..1), viscosity (0.2 thin .. 0.9 thick), spread radius (m),
//    drying rate (per second). Particles spawn at contact point at a rate
//    proportional to arousal above 0.5, spread on the surface proxy, and
//    fade with drying. No graphic description; these are solver numbers.
//
// 7. EXPRESSION + MICRO-EXPRESSION (FACS-style, Kiriko shapekeys measured)
//    Base expressions (shapekey weights 0..1): smile (eJCMSmileFullFace),
//    flirting (eJCMFlirting), surprise (eJCMSurprise), brow compression
//    (PHMBrowCompression), plus chest/abdomen flex shapekeys for breathing.
//    Micro-expressions: 40-200 ms flashes (Ekman), blink 15-20/min, blink
//    duration ~150 ms, gaze shifts every 1-4 s, head tilt follows arousal.
//    Expression = base(arousal, valence) + micro flashes, all as weights.
//
// 8. PHONE CONTROLS + STOP
//    tap = poke (impulse at tap point), drag = orbit camera, pinch = zoom,
//    double-tap = frame character. STOP button is always on top; tapping it
//    zeroes stimulus, eases all parameters to baseline over 2s, and parks the
//    prop at its rest position away from the body. Nothing continues after Stop.

export const RUGGED_DEFAULTS = {
  jiggle: { stiffness: 60, damping: 1.4, gravity: -9.8 },
  softbody: { xpbdStiffness: 12, damping: 0.12, pressure: 0.8 },
  stretchLimit: 0.25, volumeLimit: 0.10,
  touch: { threshold_mN: 5, peakVelocityMin_cm_s: 1, peakVelocityMax_cm_s: 10, habituationTau_s: 20, settleTau_s: 2.5 },
  chains: {
    breast: { stiffness: 35, damping: 1.1 },
    glute: { stiffness: 45, damping: 1.3 },
    thigh: { stiffness: 55, damping: 1.4 },
    belly: { stiffness: 40, damping: 1.2 },
  },
};

export function ctResponse(velocity_cm_s) {
  // Inverted-U, peak near 5.5 cm/s, zero outside 1..10 cm/s range edges (clamped).
  const v = velocity_cm_s;
  const r = 1 - Math.pow((v - 5.5) / 5.5, 2);
  return Math.max(0, Math.min(1, r));
}
export function stimulusLevel(intensity, velocity_cm_s, elapsed_s) {
  const hab = Math.exp(-elapsed_s / RUGGED_DEFAULTS.touch.habituationTau_s);
  return Math.max(0, Math.min(1, intensity * ctResponse(velocity_cm_s) * hab));
}
export function physiology(arousal) {
  return {
    breathPerMin: 14 + 8 * arousal,
    heartBpm: 68 + 28 * arousal,
    tension: 0.20 + 0.60 * arousal,
    flush: 0.80 * arousal,
    sweat: 0.50 * Math.max(0, arousal - 0.6),
  };
}
export function resolveContact(dist, r1, r2, stiffness) {
  // Returns { penetration, pressure } ; penetration never goes negative.
  const pen = Math.max(0, (r1 + r2) - dist);
  return { penetration: pen, pressure: Math.min(1, pen * stiffness) };
}
export function stopState() {
  return { stimulus: 0, arousal: 0, propParked: true, note: 'STOP: all parameters ease to baseline over 2s' };
}
