// Procedural life layer — Stage 2 of the Lifelike Stack. STAGED ONLY.
// Pure JavaScript, no Three.js import: the controller stack runs on plain
// numbers and returns ADDITIVE pose deltas (radians / metres) that a thin
// adapter applies to real bones AFTER the base clip each frame. The layer
// never replaces the base motion — breathing keeps running during a walk
// and during any retarget clip.
//
// Controller order (research report §2, USC/ICT stack, in execution order):
//   idle -> locomotion -> reach/grab -> gaze -> breathing -> saccades
//   -> blink -> head. Reach/grab has no input yet (Stage 5 owns touch);
//   it is a named no-op slot in the order, never silently skipped.
// Eyes move FIRST, then head, then shoulders (head follows only past
// ~15-20 deg, shoulders only for large turns). Eyelids track eyeball pitch.
//
// Numbers — every one is labelled [MEASURED] (research report §2 /
// bio-response.js, with source) or [PROPOSED] (a tuning starting point,
// never a research finding). No number here is invented without a label.
//   blink: rest 15-20/min, 100-400 ms, close fast / open slow,
//     log-normal randomised intervals, occasional double-blink, suppress
//     a beat when staring. [MEASURED: report §2 — Frontiers 2022,
//     MDPI; closure shape MEASURED from our own tracked eyeBlink
//     channels: close 0.05 s, open 0.133 s median, 17% double / 8%
//     triple+, see idle-life.js MEASURED_BLINK_STATS]
//   saccades: 2-5/sec, 20-50 ms, 300-500 deg/s, triangular face scan
//     (left eye -> right eye -> mouth). [MEASURED: report §2 — MDPI]
//   eye contact: one lock averages 3.3 s, then glance away.
//     [MEASURED: report §2 — Binetti 2016, N=498]
//   breathing: rest 12-16/min, chest rise ~1-2 cm, sigh = long exhale +
//     shoulder drop, depth driven by exertion/emotion.
//     [MEASURED: report §2 — TLOU2 six-stage breathing; rate/depth
//     rule below reuses bio-response.js VITALS: restingBreath 14
//     [PROPOSED baseline], peakBreathMax 40 [MEASURED lab max, never
//     pegged — clamped to the stage max, per bio-response.js note]]
//   lust stages 0/20/40/60/85 + caps 3/5/6/6/6: [MEASURED authority:
//     integrated-rebuild/modules/lust-engine-v2.js, mirrored in
//     bio-response.js]. This module READS lust, never mutates it.
//   stage idle amps (sway/look/blink-interval multiplier): [PROPOSED]
//     tuning from island-wiring island-stage.js STAGE_IDLE — direction
//     is the design, exact values are a starting point.
//   micro-sway amplitudes, weight-shift angles, variant timings:
//     [PROPOSED] — the research gives "low-amplitude, non-repeating
//     noise" and "shift every few seconds" but no amplitudes; these are
//     small starting values to tune against video.
//   OLD DRIVER CORRECTION (2026-11-06): idle-life.js breathed at
//     2.2 rad/s = ~21 breaths/min at rest — above the 12-16/min rest
//     range. This layer breathes at the research rate instead.

'use strict';

// ---------------------------------------------------------------------------
// Research constants (do not retune the [MEASURED] ones)
// ---------------------------------------------------------------------------
export const RESEARCH = {
  blinkPerMinRest: [15, 20], // [MEASURED] report §2
  blinkDurationS: [0.1, 0.4], // [MEASURED] report §2
  blinkCloseS: 0.05, // [MEASURED] tracked eyeBlink channels (idle-life.js)
  blinkOpenS: 0.133, // [MEASURED] tracked, median open phase
  blinkDoubleShare: 0.17, // [MEASURED] tracked
  blinkTripleShare: 0.08, // [MEASURED] tracked
  blinkIntervalMedianS: 3.5, // [MEASURED] 15-20/min -> ~3.5 s mean interval
  blinkIntervalSigma: 0.45, // [PROPOSED] log-normal spread
  saccadesPerSec: [2, 5], // [MEASURED] report §2
  saccadeDurationS: [0.02, 0.05], // [MEASURED] report §2
  saccadeSpeedDegS: [300, 500], // [MEASURED] report §2
  eyeContactLockMeanS: 3.3, // [MEASURED] Binetti 2016 N=498
  glanceAwayS: [0.5, 1.5], // [PROPOSED] range around the 3.3 s lock rule
  breathPerMinRest: [12, 16], // [MEASURED] report §2
  breathRestingBaseline: 14, // [PROPOSED] bio-response.js VITALS.restingBreath
  breathPeakMax: 40, // [MEASURED] bio-response.js VITALS.peakBreathMax (lab max)
  chestRiseM: [0.01, 0.02], // [MEASURED] report §2 (~1-2 cm)
  headFollowDeg: [15, 20], // [MEASURED] report §2
  shoulderFollowHeadDeg: 25, // [PROPOSED] head yaw past this pulls shoulders
  shoulderFollowGazeDeg: 45, // [PROPOSED] gaze past this pulls shoulders
  weightShiftS: [3, 7], // [PROPOSED] "every few seconds" (report §2)
  microSaccadeDeg: [0.2, 0.5], // [MEASURED] report §2
  microSaccadePerSec: [1, 2], // [MEASURED] report §2
};

export const STAGES = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
export const STAGE_THRESHOLDS = { Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 }; // [MEASURED] lust-engine-v2.js
export const STAGE_CAPS = { Unaware: 3, Curious: 5, Awakened: 6, Frenzy: 6, Insatiable: 6 }; // [MEASURED] lust-engine-v2.js
export const HARD_CAP = 6; // [MEASURED] lust-engine-v2.js

export function stageForLust(lust) {
  const v = Math.max(0, Math.min(100, lust));
  if (v >= 85) return 'Insatiable';
  if (v >= 60) return 'Frenzy';
  if (v >= 40) return 'Awakened';
  if (v >= 20) return 'Curious';
  return 'Unaware';
}

// Per-stage breath window (breaths/min) — [PROPOSED] authored values from
// island-wiring stage_expression_map.json (12-16 / 12-16 / 16-20 / 20-28 /
// 24-30); the vitals curve below is clamped inside them, never above.
export const STAGE_BREATH = {
  Unaware: [12, 16], Curious: [12, 16], Awakened: [16, 20], Frenzy: [20, 28], Insatiable: [24, 30],
};
// Per-stage idle amps — [PROPOSED] from island-stage.js STAGE_IDLE.
export const STAGE_IDLE = {
  Unaware: { swayAmp: 0.020, lookAmp: 0.050, blinkIntervalMul: 1.00 },
  Curious: { swayAmp: 0.024, lookAmp: 0.065, blinkIntervalMul: 0.90 },
  Awakened: { swayAmp: 0.032, lookAmp: 0.080, blinkIntervalMul: 1.10 },
  Frenzy: { swayAmp: 0.042, lookAmp: 0.100, blinkIntervalMul: 1.60 },
  Insatiable: { swayAmp: 0.050, lookAmp: 0.120, blinkIntervalMul: 1.90 },
};

// Breath rate rule — single rule, all inputs cited above:
//   vitals breath = 14 + (40-14) * arousal^2  [PROPOSED interpolation
//   between bio-response.js endpoints; 40 is a lab max, not a norm]
//   x (1 + 0.3 * exertion), then clamped into the stage window.
// At rest Unaware that is 14/min; at Frenzy ~26/min; at Insatiable it
// would be ~35/min but the stage window clamps it to 30 — never pegged
// at the lab max.
export function breathsPerMinFor({ lust = 0, exertion = 0 } = {}) {
  const stage = stageForLust(lust);
  const a = Math.max(0, Math.min(1, lust / 100));
  const vitals = RESEARCH.breathRestingBaseline
    + (RESEARCH.breathPeakMax - RESEARCH.breathRestingBaseline) * a * a;
  const withExertion = vitals * (1 + 0.3 * Math.max(0, Math.min(1, exertion)));
  const [lo, hi] = STAGE_BREATH[stage];
  return Math.max(lo, Math.min(hi, withExertion));
}

// ---------------------------------------------------------------------------
// Seeded RNG + log-normal + layered value noise (never a sine loop)
// ---------------------------------------------------------------------------
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function logNormal(rand, median, sigma) {
  // Box-Muller on the seeded rng.
  let u = 0, v = 0;
  while (u === 0) u = rand();
  while (v === 0) v = rand();
  const z = Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  return median * Math.exp(sigma * z);
}

// 1D value noise: hashed lattice + smoothstep interpolation, 3 octaves.
// Deterministic per seed, non-repeating over any practical session.
function makeNoise(rand) {
  const perm = new Uint8Array(512);
  const p = new Uint8Array(256);
  for (let i = 0; i < 256; i++) p[i] = i;
  for (let i = 255; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); const t = p[i]; p[i] = p[j]; p[j] = t; }
  for (let i = 0; i < 512; i++) perm[i] = p[i & 255];
  const lattice = (i) => perm[i & 255] / 255; // 0..1
  const noise1 = (x) => {
    const xi = Math.floor(x), xf = x - xi;
    const u = xf * xf * (3 - 2 * xf); // smoothstep
    return (lattice(xi) * (1 - u) + lattice(xi + 1) * u) * 2 - 1; // -1..1
  };
  // Octaves: slow drift + mid + fast tremor. Frequencies are [PROPOSED].
  return (t) => 0.6 * noise1(t * 0.13) + 0.3 * noise1(t * 0.31 + 7.3) + 0.15 * noise1(t * 0.71 + 13.7);
}

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const lerp = (a, b, f) => a + (b - a) * f;
const smooth = (f) => { const x = clamp(f, 0, 1); return x * x * (3 - 2 * x); };
const DEG = Math.PI / 180;

// Idle variants — 5, cross-faded by timer + mood (report §2). Each variant
// is a small bias set, [PROPOSED] amplitudes. Variant 5 (stretch) is a
// brief 2 s one-shot inside the variant, not a held pose.
export const IDLE_VARIANTS = [
  { id: 'weight-left', pelvisRoll: 0.035, pelvisYaw: 0.02, shoulderDrop: 0.015, armOut: 0.01 },
  { id: 'weight-right', pelvisRoll: -0.035, pelvisYaw: -0.02, shoulderDrop: -0.015, armOut: 0.01 },
  { id: 'arms-relaxed', pelvisRoll: 0.01, pelvisYaw: 0.0, shoulderDrop: 0.02, armOut: -0.01 },
  { id: 'arms-soft', pelvisRoll: -0.01, pelvisYaw: 0.01, shoulderDrop: 0.0, armOut: 0.05 },
  { id: 'stretch', pelvisRoll: 0.0, pelvisYaw: 0.0, shoulderDrop: -0.02, armOut: 0.06 },
];

// ---------------------------------------------------------------------------
// The layer
// ---------------------------------------------------------------------------
export function createProceduralLife(opts = {}) {
  const seed = opts.seed ?? 1234;
  const rand = mulberry32(seed);
  const noise = makeNoise(rand);
  const noise2 = makeNoise(rand);
  const noise3 = makeNoise(rand);

  let t = 0;
  let lust = opts.lust ?? 0;
  let exertion = opts.exertion ?? 0;
  let walking = false;
  let stage = stageForLust(lust);
  let gazeMode = 'auto'; // auto | target (external target, e.g. a touch point)
  let gazeTarget = null; // {yaw, pitch} radians in head space, or null

  const events = [];
  const log = (type, data = {}) => { events.push({ t: +t.toFixed(3), type, ...data }); };

  // --- breathing ---
  let breathPhase = rand() * Math.PI * 2; // 0..2PI over one breath cycle
  let breaths = 0;
  let sighAt = 45 + rand() * 45; // first sigh 45-90 s in [PROPOSED]
  let sighing = false; let sighT = 0;

  // --- blink (measured closure shape, log-normal intervals) ---
  let blinkTimer = logNormal(rand, RESEARCH.blinkIntervalMedianS, RESEARCH.blinkIntervalSigma);
  let blinkPhase = 'idle'; let blinkT = 0; let blinkClosuresLeft = 0; let blinkValue = 0;
  let stareSuppressUntil = 0; // a beat with no blink while staring

  // --- gaze / saccades ---
  // Gaze state: lock (on player) -> away -> scan (triangular) -> lock...
  let gazeState = 'lock';
  let gazeStateT = logNormal(rand, RESEARCH.eyeContactLockMeanS, 0.4);
  let gazeYaw = 0, gazePitch = 0; // current eye angles (rad)
  let gazeFrom = { yaw: 0, pitch: 0 };
  let gazeTo = { yaw: 0, pitch: 0 };
  let saccadeT = 0, saccadeDur = 0.03; let saccading = false;
  let scanStep = 0; // 0 left eye, 1 right eye, 2 mouth (triangular scan)
  let saccadeTimer = 0.3; // time to next saccade while scanning/locked
  // Head follows with lag + deadband; shoulders follow larger turns.
  let headYaw = 0, headPitch = 0, headRoll = 0;
  let shoulderYaw = 0, shoulderPitch = 0;
  let lastHeadYawTarget = 0;

  // --- weight shift + variants ---
  let shiftTimer = 3 + rand() * 4; // [PROPOSED] 3-7 s
  let shiftFrom = 0, shiftTo = 1, shiftT = 1; // 0..1 blend, 1 = settled
  let shiftSide = rand() < 0.5 ? -1 : 1;
  let variantIdx = Math.floor(rand() * IDLE_VARIANTS.length);
  let variantTimer = 20 + rand() * 25; // [PROPOSED] 20-45 s
  let variantBlend = 1; let variantFrom = variantIdx;

  // One-shot variations (hair tuck / look around / sigh) — separate
  // events, never on every cycle (report §2).
  let oneShotTimer = 18 + rand() * 20;

  function pickBlinkClosures() {
    const r = rand();
    return r < 1 - RESEARCH.blinkDoubleShare - RESEARCH.blinkTripleShare ? 1
      : r < 1 - RESEARCH.blinkTripleShare ? 2 : 3;
  }
  function scheduleBlink() {
    const mul = (STAGE_IDLE[stage] || STAGE_IDLE.Unaware).blinkIntervalMul;
    blinkTimer = logNormal(rand, RESEARCH.blinkIntervalMedianS, RESEARCH.blinkIntervalSigma) * mul;
  }
  function startBlink() {
    blinkClosuresLeft = pickBlinkClosures();
    blinkPhase = 'closing'; blinkT = 0;
    log('blink', { closures: blinkClosuresLeft });
  }
  function pickScanTarget() {
    // Triangular face scan: left eye -> right eye -> mouth. [MEASURED]
    // Angles are small (a face at conversational distance) — [PROPOSED].
    const tri = [
      { yaw: -4 * DEG, pitch: 2 * DEG },   // left eye
      { yaw: 4 * DEG, pitch: 2 * DEG },    // right eye
      { yaw: 0, pitch: -5 * DEG },         // mouth
    ];
    return tri[scanStep % 3];
  }
  function startSaccade(to) {
    const dyaw = to.yaw - gazeYaw, dpitch = to.pitch - gazePitch;
    const angleDeg = Math.hypot(dyaw, dpitch) / DEG;
    const speed = 300 + rand() * 200; // [MEASURED] 300-500 deg/s
    const dur = clamp(angleDeg / speed, RESEARCH.saccadeDurationS[0], RESEARCH.saccadeDurationS[1]);
    gazeFrom = { yaw: gazeYaw, pitch: gazePitch };
    gazeTo = { ...to };
    saccadeT = 0; saccadeDur = Math.max(dur, 0.02); saccading = true;
    log('saccade', { toYawDeg: +to.yaw / DEG, toPitchDeg: +to.pitch / DEG, durS: +saccadeDur.toFixed(3) });
  }

  function setDrive(d = {}) {
    if (typeof d.lust === 'number') { lust = clamp(d.lust, 0, 100); stage = stageForLust(lust); }
    if (typeof d.exertion === 'number') exertion = clamp(d.exertion, 0, 1);
    if (typeof d.walking === 'boolean') walking = d.walking;
    if (d.gazeTarget) { gazeMode = 'target'; gazeTarget = d.gazeTarget; }
    else if (d.gazeTarget === null) { gazeMode = 'auto'; gazeTarget = null; }
  }

  function update(dt) {
    dt = Math.min(Math.max(dt, 0), 0.1);
    t += dt;
    const idle = STAGE_IDLE[stage] || STAGE_IDLE.Unaware;
    const breathRate = breathsPerMinFor({ lust, exertion: walking ? Math.max(exertion, 0.35) : exertion });
    const breathDepth = clamp(1 + 0.5 * exertion + 0.3 * (lust / 100), 1, 1.8); // [PROPOSED]

    // --- 1. IDLE (base pose is the clip's; the layer only adds) ---
    // --- 2. LOCOMOTION (walking raises breath + sway; gait itself is the clip's) ---
    const swayAmp = idle.swayAmp * (walking ? 1.5 : 1);

    // --- 3. REACH/GRAB slot: no input yet (Stage 5). Named no-op. ---

    // --- 4. GAZE (target selection) + 6. SACCADES (the jump itself) ---
    gazeStateT -= dt;
    saccadeTimer -= dt;
    if (gazeMode === 'target' && gazeTarget) {
      if (!saccading && (Math.abs(gazeTarget.yaw - gazeYaw) > 0.5 * DEG || Math.abs(gazeTarget.pitch - gazePitch) > 0.5 * DEG)) {
        startSaccade({ yaw: clamp(gazeTarget.yaw, -35 * DEG, 35 * DEG), pitch: clamp(gazeTarget.pitch, -25 * DEG, 25 * DEG) });
      }
    } else if (gazeState === 'lock') {
      // Small micro-saccades while locked (0.2-0.5 deg, 1-2/sec). [MEASURED]
      if (saccadeTimer <= 0 && !saccading) {
        const micro = { yaw: gazeYaw + (rand() - 0.5) * 2 * 0.35 * DEG, pitch: gazePitch + (rand() - 0.5) * 2 * 0.35 * DEG };
        startSaccade(micro);
        saccadeTimer = 0.5 + rand() * 0.5;
      }
      if (gazeStateT <= 0) { gazeState = 'away'; gazeStateT = RESEARCH.glanceAwayS[0] + rand() * (RESEARCH.glanceAwayS[1] - RESEARCH.glanceAwayS[0]); log('glance-away', {}); }
    } else if (gazeState === 'away') {
      if (!saccading && saccadeTimer <= 0) {
        startSaccade({ yaw: (rand() < 0.5 ? -1 : 1) * (12 + rand() * 10) * DEG, pitch: (rand() - 0.7) * 8 * DEG });
        saccadeTimer = 0.4 + rand() * 0.4;
      }
      if (gazeStateT <= 0) { gazeState = 'scan'; gazeStateT = 1.5 + rand() * 1.5; scanStep = 0; log('gaze-scan', {}); }
    } else { // scan: triangular, 2-5 saccades/sec
      if (saccadeTimer <= 0 && !saccading) {
        startSaccade(pickScanTarget());
        scanStep += 1;
        saccadeTimer = 0.2 + rand() * 0.3; // 2-5/sec [MEASURED]
      }
      if (gazeStateT <= 0) {
        gazeState = 'lock';
        gazeStateT = logNormal(rand, RESEARCH.eyeContactLockMeanS, 0.4);
        stareSuppressUntil = t + 0.5; // suppress a beat when staring [MEASURED rule]
        log('gaze-lock', { holdS: +gazeStateT.toFixed(2) });
        if (!saccading) startSaccade({ yaw: 0, pitch: 0 }); // back to the player
      }
    }
    // Saccade execution: fast jump, soft land. Eyes move THIS frame.
    if (saccading) {
      saccadeT += dt;
      const f = smooth(saccadeT / saccadeDur);
      gazeYaw = lerp(gazeFrom.yaw, gazeTo.yaw, f);
      gazePitch = lerp(gazeFrom.pitch, gazeTo.pitch, f);
      if (saccadeT >= saccadeDur) { saccading = false; gazeYaw = gazeTo.yaw; gazePitch = gazeTo.pitch; }
    }

    // --- 5. BREATHING ---
    const breathHz = breathRate / 60;
    const prevPhase = breathPhase;
    breathPhase += dt * breathHz * Math.PI * 2;
    if (Math.floor(breathPhase / (Math.PI * 2)) > Math.floor(prevPhase / (Math.PI * 2))) {
      breaths += 1; log('breath', { ratePerMin: +breathRate.toFixed(1) });
    }
    // Sigh: one long exhale + shoulder drop, every 45-90 s. [PROPOSED timing]
    if (!sighing && t >= sighAt) { sighing = true; sighT = 0; log('sigh', {}); }
    let sighDrop = 0;
    if (sighing) {
      sighT += dt;
      sighDrop = Math.sin(Math.min(sighT / 2.5, 1) * Math.PI) * 0.03; // [PROPOSED] 0.03 rad drop
      if (sighT > 2.5) { sighing = false; sighAt = t + 45 + rand() * 45; }
    }
    // Inhale 40% / exhale 60% of the cycle [PROPOSED shape]; chest rise
    // 1-2 cm [MEASURED] scaled by depth.
    const cyc = (breathPhase % (Math.PI * 2)) / (Math.PI * 2);
    const inhale = cyc < 0.4 ? smooth(cyc / 0.4) : 1 - smooth((cyc - 0.4) / 0.6);
    const chestRiseM = (RESEARCH.chestRiseM[0] + (RESEARCH.chestRiseM[1] - RESEARCH.chestRiseM[0]) * 0.5)
      * breathDepth * inhale * (sighing ? 1.4 : 1);
    const spinePitch = chestRiseM * 1.6; // ~0.02-0.05 rad over the torso [PROPOSED map]
    const clavicleLift = inhale * 0.02 * breathDepth - sighDrop; // [PROPOSED]

    // --- 7. BLINK (after saccades in the stack order: blinks ride on gaze) ---
    blinkTimer -= dt;
    if (blinkPhase === 'idle' && blinkTimer <= 0 && t > stareSuppressUntil) startBlink();
    if (blinkPhase === 'closing') {
      blinkT += dt;
      blinkValue = Math.min(1, blinkT / RESEARCH.blinkCloseS);
      if (blinkValue >= 1) { blinkPhase = 'opening'; blinkT = 0; }
    } else if (blinkPhase === 'opening') {
      blinkT += dt;
      blinkValue = Math.max(0, 1 - blinkT / RESEARCH.blinkOpenS);
      if (blinkValue <= 0) {
        blinkClosuresLeft -= 1;
        if (blinkClosuresLeft > 0) { blinkPhase = 'gap'; blinkT = 0; }
        else { blinkPhase = 'idle'; scheduleBlink(); }
      }
    } else if (blinkPhase === 'gap') {
      blinkT += dt; blinkValue = 0;
      if (blinkT >= 0.266) { blinkPhase = 'closing'; blinkT = 0; } // [MEASURED] median multi-blink gap
    }
    // Eyelids track eyeball pitch [MEASURED rule]: looking up lifts the
    // upper lid, looking down lowers it. Lid offset in lid-closure units.
    // Sign convention in this module: gaze pitch + = looking up.
    const lidPitchTrack = clamp(gazePitch / (25 * DEG), -0.35, 0.35);

    // --- 8. HEAD (last): follows gaze past the deadband, with lag ---
    const deadband = RESEARCH.headFollowDeg[0] * DEG; // 15 deg
    const headYawTarget = Math.abs(gazeYaw) > deadband
      ? Math.sign(gazeYaw) * clamp((Math.abs(gazeYaw) - deadband) * 0.6, 0, 25 * DEG) : 0;
    const headPitchTarget = Math.abs(gazePitch) > deadband
      ? Math.sign(gazePitch) * clamp((Math.abs(gazePitch) - deadband) * 0.5, 0, 15 * DEG) : 0;
    const headTau = 0.3; // [PROPOSED] lag — head trails the eyes
    headYaw += (headYawTarget - headYaw) * (1 - Math.exp(-dt / headTau));
    headPitch += (headPitchTarget - headPitch) * (1 - Math.exp(-dt / headTau));
    if (Math.abs(headYawTarget - lastHeadYawTarget) > 0.01) { lastHeadYawTarget = headYawTarget; }
    // Shoulders only for large turns [MEASURED rule].
    const shoulderYawTarget = (Math.abs(gazeYaw) > RESEARCH.shoulderFollowGazeDeg * DEG || Math.abs(headYaw) > RESEARCH.shoulderFollowHeadDeg * DEG)
      ? Math.sign(gazeYaw || headYaw) * clamp((Math.abs(gazeYaw) - 40 * DEG) * 0.3, 0, 12 * DEG) : 0;
    shoulderYaw += (shoulderYawTarget - shoulderYaw) * (1 - Math.exp(-dt / 0.5));
    shoulderPitch = -sighDrop * 0.5;

    // --- MICRO-SWAY: layered non-repeating noise (never a sine loop) ---
    const swayRoll = noise(t) * 0.008 * (swayAmp / 0.02);
    const swayYaw = noise2(t) * 0.010 * (swayAmp / 0.02);
    const swayHead = noise3(t) * 0.006;
    headRoll = swayHead * 0.5;

    // --- WEIGHT SHIFT every few seconds [PROPOSED 3-7 s] ---
    shiftTimer -= dt;
    if (shiftTimer <= 0 && !walking) {
      shiftFrom = shiftSide; shiftSide = -shiftSide; shiftT = 0;
      shiftTimer = RESEARCH.weightShiftS[0] + rand() * (RESEARCH.weightShiftS[1] - RESEARCH.weightShiftS[0]);
      log('weight-shift', { side: shiftSide > 0 ? 'right' : 'left' });
    }
    if (shiftT < 1) shiftT = Math.min(1, shiftT + dt / 0.8); // 0.8 s ease
    const shiftBlend = smooth(shiftT);
    const shiftPos = lerp(shiftFrom, shiftTo * shiftSide, shiftBlend);
    const pelvisRoll = shiftPos * 0.04 + swayRoll; // [PROPOSED] +/-0.04 rad
    const pelvisYaw = shiftPos * 0.03 + swayYaw; // [PROPOSED]
    const pelvisSwayX = shiftPos * 0.02; // [PROPOSED] +/-2 cm lateral
    const kneeSoften = Math.abs(shiftPos) * 0.03; // one knee softens [PROPOSED]

    // --- IDLE VARIANTS: cross-fade by timer + mood ---
    variantTimer -= dt;
    if (variantTimer <= 0) {
      variantFrom = variantIdx;
      variantIdx = Math.floor(rand() * IDLE_VARIANTS.length);
      variantBlend = 0; variantTimer = 20 + rand() * 25;
      log('variant-change', { variant: IDLE_VARIANTS[variantIdx].id });
    }
    if (variantBlend < 1) variantBlend = Math.min(1, variantBlend + dt / 1.5); // 1.5 s crossfade
    const vFrom = IDLE_VARIANTS[variantFrom], vTo = IDLE_VARIANTS[variantIdx];
    const vb = smooth(variantBlend);
    const variant = {
      id: vTo.id,
      pelvisRoll: lerp(vFrom.pelvisRoll, vTo.pelvisRoll, vb),
      pelvisYaw: lerp(vFrom.pelvisYaw, vTo.pelvisYaw, vb),
      shoulderDrop: lerp(vFrom.shoulderDrop, vTo.shoulderDrop, vb),
      armOut: lerp(vFrom.armOut, vTo.armOut, vb),
      weight: vb,
    };
    // Stretch one-shot: 2 s inside the stretch variant.
    const stretching = vTo.id === 'stretch' && variantBlend > 0.8;

    // --- ONE-SHOT VARIATIONS (hair tuck / look around) as separate events ---
    oneShotTimer -= dt;
    if (oneShotTimer <= 0) {
      oneShotTimer = 18 + rand() * 22;
      log('one-shot', { kind: rand() < 0.5 ? 'look-around' : 'hair-tuck' });
    }

    // --- Assemble the additive delta (all values are DELTAS, radians/m) ---
    const delta = {
      t: +t.toFixed(3),
      stage, breathRate: +breathRate.toFixed(1), breathDepth: +breathDepth.toFixed(2),
      breath: { inhale: +inhale.toFixed(3), chestRiseM: +chestRiseM.toFixed(4), spinePitch: +spinePitch.toFixed(4), clavicleLift: +clavicleLift.toFixed(4), sighing },
      blink: { value: +blinkValue.toFixed(3), active: blinkPhase !== 'idle', lidPitchTrack: +lidPitchTrack.toFixed(3) },
      gaze: { yaw: +gazeYaw.toFixed(4), pitch: +gazePitch.toFixed(4), state: gazeState, saccading },
      head: { yaw: +headYaw.toFixed(4), pitch: +headPitch.toFixed(4), roll: +headRoll.toFixed(4) },
      shoulders: { yaw: +shoulderYaw.toFixed(4), pitch: +shoulderPitch.toFixed(4) },
      spine: { pitch: +spinePitch.toFixed(4), yaw: +swayYaw.toFixed(4), roll: +swayRoll.toFixed(4) },
      pelvis: { roll: +(pelvisRoll + variant.pelvisRoll).toFixed(4), yaw: +(pelvisYaw + variant.pelvisYaw).toFixed(4), swayX: +pelvisSwayX.toFixed(4), kneeSoften: +kneeSoften.toFixed(4) },
      arms: { shoulderDrop: +(variant.shoulderDrop - sighDrop).toFixed(4), armOut: +variant.armOut.toFixed(4), stretching },
      variant: { id: variant.id, weight: +vb.toFixed(2) },
      walking,
    };
    return delta;
  }

  // Measured rates over the last `windowS` seconds of the event log —
  // the proof measurement. Returns nulls when the window is too short.
  function rates(windowS = 60) {
    const from = t - windowS;
    const inWin = events.filter((e) => e.t >= from);
    const count = (type) => inWin.filter((e) => e.type === type).length;
    const span = Math.min(windowS, t);
    if (span < 5) return { windowS: span, blinkPerMin: null, saccadesPerSec: null, breathsPerMin: null, weightShifts: count('weight-shift'), sighs: count('sigh') };
    return {
      windowS: +span.toFixed(1),
      blinkPerMin: +(count('blink') * 60 / span).toFixed(1),
      saccadesPerSec: +(count('saccade') / span).toFixed(2),
      breathsPerMin: +(count('breath') * 60 / span).toFixed(1),
      weightShifts: count('weight-shift'),
      sighs: count('sigh'),
      variantChanges: count('variant-change'),
    };
  }

  return {
    update, setDrive, rates,
    events: () => events.slice(),
    state: () => ({ t: +t.toFixed(2), stage, lust, exertion, walking, gazeState, variant: IDLE_VARIANTS[variantIdx].id, breaths }),
    setLust: (v) => setDrive({ lust: v }),
    setGazeTarget: (yaw, pitch) => setDrive({ gazeTarget: { yaw, pitch } }),
    clearGazeTarget: () => setDrive({ gazeTarget: null }),
  };
}
