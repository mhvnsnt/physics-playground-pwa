// Bio-response simulation — STAGED ONLY. Own code, plain JavaScript.
// Jay's order 2026-11-05: the game must feel like REAL physics, a REAL
// simulation — not animation-based like HS2. This module simulates how
// toys/objects/insertion drive the body's reactions: stimulation build-up,
// spasm/tremor chains, fluids (production, accumulation, release), and
// breathing/heart-rate proxies.
//
// Sources (read them before changing a number):
//   RESEARCH-PHYSIOLOGY.md — published research, cited with sample sizes.
//   MEASUREMENTS.md — our own tracked videos, recomputed from CSVs.
// LABELLING RULE: every number is [MEASURED] (with its source) or
// [PROPOSED] (a tuning starting point, never a research finding). A number
// with no label is a bug — flag it, do not ship it.
// Authority for lust stages/caps: ../integrated-rebuild/modules/lust-engine-v2.js
// (thresholds 0/20/40/60/85, caps 3/5/6/6/6, hard cap +6 per interaction).
// This module SUGGESTS lust gains; it never mutates lust state itself.
//
// What the research does NOT support (do not add it later without a source):
// - No per-toy-shape response data exists. Any shape-class bonus is [PROPOSED].
// - No tremor frequency/amplitude/propagation data exists for orgasm, per toy
//   or otherwise. Any tremor timing is [PROPOSED], artistic, not physiological.
// - No lubrication volume in mL is measured. Fluid volumes below are case-report
//   values or ranges, never population constants.
// - Vocalisation is NOT an orgasm marker (Brewer & Hendrie 2011, n=71).
//   This module takes no vocalisation input, ever.

// ---------------------------------------------------------------------------
// Measured constants (research findings — do not retune these)
// ---------------------------------------------------------------------------

// Lubrication onset: first sign of stimulation, 10-30 s after effective
// stimulation is perceived. Mechanism: plasma transudate, not a gland
// secretion. [MEASURED: Masters & Johnson 1966, lab n=694]
export const LUBRICATION_ONSET_S = { min: 10, max: 30 };
// Resolution: vasocongestion disperses ~15 min after orgasm; without orgasm
// labial vasocongestion can persist up to 3 hours. [MEASURED: Masters & Johnson 1966]
export const RESOLUTION_MIN = { withOrgasm: 15, withoutOrgasm: 180 };

// Orgasm contraction series: contractions of the orgasmic platform, pelvic
// floor, uterus and anal sphincter begin 2-4 s after the orgasm is sensed,
// at ~0.8 s intervals at first, lengthening and weakening as it subsides.
// Count 3-15 per orgasm (mild 3-5, intense 8-15); first 5-6 felt most.
// [MEASURED: Masters & Johnson 1966]
export const ORGASM_CONTRACTION_INTERVAL_S = 0.8;
export const ORGASM_ONSET_DELAY_S = { min: 2, max: 4 };
export const ORGASM_CONTRACTIONS = { min: 3, max: 15, mild: [3, 5], intense: [8, 15] };
// Propagation ORDER (pelvis first, then wider body as myotonia releases) is
// described in the literature; the TIMING of the spread is NOT quantified —
// the per-group delays in startOrgasm are [PROPOSED].
export const SPASM_GROUPS = ['pelvicFloor', 'uterus', 'abdomen', 'legs'];

// Time to orgasm: 14 min partnered, 8 min masturbation (average); difficulty
// group 17 min partnered. [MEASURED: Rowland et al. 2018, n=2,304, self-report]
// These are reference anchors, NOT timers the sim enforces.
export const TIME_TO_ORGASM_MIN = { partnered: 14, solo: 8 };

// Wand, measured (not nominal): 89 Hz low / 101 Hz high, ~0.45 mm
// displacement, ~186 m/s^2 acceleration — highest of 7 devices tested.
// [MEASURED: Prause et al. 2012, n=7 devices, lab accelerometer]
export const WAND_MEASURED = { freqHz: [89, 101], displacementMm: 0.45, accelMs2: 186 };
// Krause-corpuscle tuning 40-80 Hz is MICE ONLY (Qi et al. 2024, Nature).
// The wand's 89-101 Hz sits ABOVE the mouse optimum — frequency alone does
// not predict outcome. Do not present 40-80 Hz as a human optimum.
export const KRAUSE_TUNING_NOTE = 'mice-only 40-80 Hz (Qi 2024); human tuning unmeasured';

// Heart rate / breathing: plateau 100-160 bpm; orgasm peak up to 180 bpm and
// breathing up to 40+ breaths/min are LAB MAXIMA, not typical values (couples
// lab: men rarely topped 130 bpm, women lower). [MEASURED: Masters & Johnson
// 1966 for maxima; Harvard Health couples-lab summary for the typical-range
// caution] Interpolation between the endpoints is [PROPOSED].
export const VITALS = {
  restingHr: 70, // [PROPOSED] resting baseline for the sim
  plateauHr: [100, 160], // [MEASURED]
  peakHrMax: 180, // [MEASURED] lab ceiling, not a norm
  restingBreath: 14, // [PROPOSED] breaths/min baseline
  peakBreathMax: 40, // [MEASURED] lab maximum
};

// Fluids — two separate events (the literature supports two fluids, not one):
// (a) female ejaculate: scanty thick whitish prostatic fluid, ~0.9 mL,
//     PSA ~3,990 ng/mL. [MEASURED: Rubio-Casillas & Jannini 2011, n=1 case report]
// (b) squirting: large-volume diluted urine from the bladder, ~121 mL in the
//     case report, 50-900 mL via catheter; bladder empty -> full -> empty on
//     ultrasound. [MEASURED: Rubio-Casillas 2011 n=1; Salama et al. 2015 n=7;
//     Schubach 2001 n=7; Inoue et al. 2022 n=5 dye study]
// Volumes are case-report values / ranges, NEVER population constants.
// Whether a given character does either is per-character variation [PROPOSED].
export const FLUID_EJACULATE_ML = 0.9; // [MEASURED n=1]
export const FLUID_SQUIRT_ML = { typical: 121, range: [50, 900] }; // [MEASURED n=1/n=7]

// Clitoral stimulation and orgasm (survey, probability sample):
// intercourse alone enough 18.4%; clitoral necessary 36.6%; helps 36.0%.
// [MEASURED: Herbenick et al. 2018, n=1,055]
export const CLITORAL_NEED = { aloneEnough: 0.184, necessary: 0.366, helps: 0.36 };

// Vocalisation is NOT an orgasm marker: orgasms peak in foreplay, vocalisation
// peaks around the partner's climax; 66% used vocal noises to help the partner
// climax, 87% for the partner's self-esteem. [MEASURED: Brewer & Hendrie 2011,
// n=71] This module takes NO vocalisation input. Ever.
export const VOCALISATION_NOT_ORGASM_METER =
  'Brewer & Hendrie 2011 n=71: vocalisation is partly voluntary/social and dissociated from female orgasm timing. Never use it as the orgasm meter.';

// Belly displacement, measured by the deformation pipeline (Kiriko, true front
// belly v2): max 0.137 m, mean 0.0523 m. [MEASURED: deformation-work]
// The belly-bulge hook threshold itself is still OWED (null = refuses to fire).
export const BELLY_DISPLACEMENT_MEASURED_M = { max: 0.137, mean: 0.0523 };

// Rhythm reference bands MEASURED from our own tracked videos (hip-centre
// oscillation, normalised units, proxy only — movement amplitude, never tissue
// displacement). Meter: 15-frame rolling-median detrend, FFT 0.5-12 Hz on runs
// >=30 frames, teleport threshold 0.05 norm/frame. [MEASURED: MEASUREMENTS.md]
// These are stimulation RHYTHMS, not orgasm tremor (no tremor Hz is measured
// anywhere). Three batch-1 high-frequency peaks were CORRECTED and must never
// be used: v155 "6.52 Hz" -> 2.51 Hz jump-rope; v124 "6.06 Hz" -> posing;
// v130 "0.265" -> dental-ad turn.
export const MEASURED_RHYTHMS = {
  oral: { freqHz: [1.25, 2.2], amp: [0.0119, 0.0225], videos: [397, 399, 401], note: 'episodic, not monotonic build (397: two peaks with return to baseline)' },
  hold: { freqHz: [2.6, 2.6], amp: [0.0347, 0.0347], videos: [429], note: 'body keeps oscillating DURING the aperture hold; hold has no release in-window' },
  toyEngaged: { freqHz: [1.5, 1.9], amp: [0.013, 0.021], videos: [432], note: 'steady rhythm, plug visible but untracked' },
  slow: { freqHz: [0.59, 0.62], amp: [0.0189, 0.0226], videos: [439], note: 'slowest rhythm in the set, hand-led' },
  impact: { freqHz: [1.01, 1.09], amp: [0.0085, 0.0138], videos: [442], note: 'strike-cycle rhythm only; individual strikes hand-keyed, not in CSVs' },
  pegging: { freqHz: [0.95, 0.95], amp: [0.0052, 0.0052], videos: [438], note: 'cleanest track (0 teleports), very small amplitude, steady held framing' },
  cucumberBursts: { freqHz: [1.66, 2.98], ampPx: 7.29, videos: ['masturhub-109026'], note: 'episodic: 24 stroke bursts, longest 8.5 s; FFT 1.66 Hz vs zero-crossing 2.98 Hz — report both, neither is "the" rate; tip-mouth proximity is NOT contact' },
};

// ---------------------------------------------------------------------------
// Lust stages (mirror of lust-engine-v2.js — that file is the authority)
// ---------------------------------------------------------------------------
export const STAGES = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
export const STAGE_THRESHOLDS = { Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 };
export const STAGE_CAPS = { Unaware: 3, Curious: 5, Awakened: 6, Frenzy: 6, Insatiable: 6 };
export const HARD_CAP = 6;

export function stageForLust(lust) {
  const v = Math.max(0, Math.min(100, lust));
  if (v >= 85) return 'Insatiable';
  if (v >= 60) return 'Frenzy';
  if (v >= 40) return 'Awakened';
  if (v >= 20) return 'Curious';
  return 'Unaware';
}

// Zones (same set as the lust engine): entry = lower-third anterior wall
// (most nerve-dense, quickest); mid-anterior = CUV complex (pressure-sensitive,
// builds with sustained stimulation); deep = anterior fornix/cervix (slowest,
// needs high arousal + tenting first, can hurt if arousal is low).
// [MEASURED principle: female-response.md §3; Whipple 2015; Masters & Johnson 1966]
export const ZONES = ['entry', 'mid-anterior', 'deep'];
// Deep acts need high arousal first or they are refused/uncomfortable.
// The 0.7 threshold is [PROPOSED]; the principle (deep needs high arousal) is [MEASURED].
export const DEEP_ZONE_MIN_AROUSAL = 0.7; // [PROPOSED]

// ---------------------------------------------------------------------------
// Per-toy profiles. Every effect number is [PROPOSED] unless tagged [MEASURED].
// glb: the Toybox phone GLB on disk (gap-fill-work/stage/blender-exports/).
// channel: which system the toy stimulates — clitoral and internal are
// DIFFERENT systems (Krause-dense clitoris vs pressure/CUV anterior wall vs
// vagus deep route), never the same input with a different number.
// ---------------------------------------------------------------------------
export const TOY_PROFILES = {
  wand: {
    name: 'Magic Wand (Hitachi-type)', glb: 'MagicWand_phone.glb',
    channel: 'clitoral', zone: 'entry',
    measured: { freqHz: WAND_MEASURED.freqHz, displacementMm: WAND_MEASURED.displacementMm, accelMs2: WAND_MEASURED.accelMs2 },
    // Best-studied toy: 52.5% lifetime use, clinically the best-documented route
    // to orgasm for women with orgasm difficulty. [MEASURED: Herbenick 2009 n=2,056; Prause 2012]
    arousalRate: 1.0, // [PROPOSED] reference rate — the wand is the fastest reliable route, set to 1.0 and rate everything else against it
    note: 'External clitoral use and internal-attachment use are different systems; this profile is external only.',
  },
  wandAttachment: {
    name: 'Wand with internal attachment', glb: 'MagicWand_phone.glb',
    channel: 'internal', zone: 'mid-anterior',
    measured: null, // No study tests these attachments. [RESEARCH-PHYSIOLOGY.md §1]
    arousalRate: 0.7, // [PROPOSED] anatomy-coupled guess only: presses the CUV complex (Buisson 2014)
    note: 'Any claim this is faster/slower/stronger than external use is extrapolation.',
  },
  dildoStraight: {
    name: 'Dildo — straight', glb: 'DoggyDong_phone.glb',
    channel: 'internal', zone: 'mid-anterior',
    measured: null, // No per-shape study exists. [RESEARCH-PHYSIOLOGY.md §6.1]
    arousalRate: 0.6, // [PROPOSED]
    note: 'Penetration alone sufficient for orgasm in 18.4% (Herbenick 2018) — per-character variation, not a toy constant.',
  },
  dildoCurved: {
    name: 'Dildo — curved / anterior-wall', glb: 'DoggyDong_phone.glb',
    channel: 'internal', zone: 'mid-anterior',
    measured: null, // No head-to-head curved-vs-straight study. [RESEARCH-PHYSIOLOGY.md §5.3]
    arousalRate: 0.7, // [PROPOSED] anatomy-coupled: a curve presses the anterior wall (CUV complex, Buisson 2014); angle matters (Hensel 2021 n=3,017: 76% adjust angle)
    note: 'Any measured advantage over straight is unproven.',
  },
  dildoTextured: {
    name: 'Dildo — textured / ribbed', glb: 'Corncob_phone.glb',
    channel: 'internal', zone: 'mid-anterior',
    measured: null, // No study measures texture effects at all.
    arousalRate: 0.6, // [PROPOSED] — any texture bonus is pure game invention.
    note: 'Texture bonus: none supported.',
  },
  dildoLarge: {
    name: 'Dildo — large / horse-style', glb: 'HorseDilder_phone.glb',
    channel: 'internal', zone: 'deep',
    measured: null, // No optimal size exists; larger does not reliably increase pleasure. [MEASURED negative: female-response.md §5]
    arousalRate: 0.5, // [PROPOSED] bigger is NOT better; matching is (LUST-RESEARCH.md §4). Large + low arousal = discomfort.
    note: 'Large toys are a big peak ONLY when they match her zone and rhythm; otherwise uncomfortable. Deep zone gate applies.',
  },
  doubleEnder: {
    name: 'Double-ended dildo', glb: 'DoubleEnder_phone.glb',
    channel: 'internal', zone: 'mid-anterior',
    measured: null,
    arousalRate: 0.6, // [PROPOSED]
    note: 'No tracked source for any double-ended use.',
  },
  floorDildo: {
    name: 'Floor / suction dildo', glb: 'FloorDildo_phone.glb',
    channel: 'internal', zone: 'mid-anterior',
    measured: null,
    arousalRate: 0.6, // [PROPOSED]
    note: 'No tracked source.',
  },
  plug: {
    name: 'Butt plug', glb: null, // No plug GLB in the Toybox 13; 432 shows one visible, untracked.
    channel: 'anal', zone: 'entry',
    measured: null, // No anal-stimulation response physiology exists in the literature. [RESEARCH-PHYSIOLOGY.md §6.8]
    arousalRate: 0.4, // [PROPOSED] — any anal-toy response curve is extrapolation. Pelvic floor is shared anatomy, so SOME interaction with the contraction series is plausible but unmeasured.
    note: 'Visible but untracked in video 432; no object track.',
  },
  beads: {
    name: 'Anal beads', glb: 'BenWa_phone.glb',
    channel: 'anal', zone: 'entry',
    measured: null,
    arousalRate: 0.4, // [PROPOSED] — no physiology measured.
    note: 'BenWa GLB is the closest staged prop; beads themselves have no tracked source.',
  },
  suction: {
    name: 'Suction / air-pulse', glb: null, // No suction GLB in the Toybox 13.
    channel: 'clitoral', zone: 'entry',
    measured: null, // No peer-reviewed head-to-head trial vs vibration; "78% faster" is unverified, "under 3 min" is manufacturer research. [RESEARCH-PHYSIOLOGY.md §6.7]
    arousalRate: 0.9, // [PROPOSED] promising, plausible, unproven vs vibration — NOT "faster".
    note: 'Do not model suction as faster than vibration. No lab numbers exist.',
  },
  fingers: {
    name: 'Fingers / hands', glb: null,
    channel: 'both', zone: 'mid-anterior',
    measured: null, // No tracked fisting source: video 433's hand is out of frame the whole segment.
    arousalRate: 0.7, // [PROPOSED] — once a working rhythm is found, HOLDING it matters more than varying it (practitioner consensus; no lab switch-point measured).
    note: 'No finger/wrist timing exists for any fisting act. Highest-value owed clip.',
  },
  cucumber: {
    name: 'Cucumber (smooth rigid object, oral)', glb: null,
    channel: 'oral', zone: 'entry',
    // THE ONLY object-tracked source in the library. [MEASURED: MEASUREMENTS.md §5]
    measured: { bursts: 24, longestBurstS: 8.5, tipMouthFftHz: 1.66, zeroCrossingHz: 2.98, deepestHoldFrame: 977, visibility: 0.818 },
    arousalRate: 0.6, // [PROPOSED] — the track measures object timing, not arousal.
    note: 'Oral only. 2D proximity is NOT contact. Episodic bursts, no single tempo.',
  },
  lube: {
    name: 'Lube tube (lubricant, not a toy)', glb: 'LubeTube_phone.glb',
    channel: 'none', zone: 'entry',
    measured: null,
    arousalRate: 0, // [PROPOSED] lube does not create arousal; it lowers friction. Modelled as a comfort/friction modifier, not stimulation.
    note: 'Lubrication itself is a transudate (10-30 s onset); bottled lube is a separate, player-supplied aid.',
  },
};

// ---------------------------------------------------------------------------
// State
// ---------------------------------------------------------------------------
export function createBioState(opts = {}) {
  return {
    id: opts.id || 'character',
    // Arousal 0-1. Builds with effective stimulation; decays without it.
    arousal: opts.arousal ?? 0,
    // Stimulation clock: seconds of CONTINUOUS effective stimulation.
    // Resets when stimulation stops or is ineffective.
    stimSeconds: opts.stimSeconds ?? 0,
    // Lubrication state machine: 'dry' -> 'wetting' -> 'wet' -> 'resolution'.
    fluidState: opts.fluidState || 'dry',
    lubrication: opts.lubrication ?? 0, // 0-1, production after onset
    bladder: opts.bladder ?? 0.2, // 0-1, fills during arousal [MEASURED: Salama 2015]
    // Per-character variation [PROPOSED] — variation is the strongest finding,
    // so these are per-character, never universal defaults in the design doc.
    clitoralNeed: opts.clitoralNeed || 'helps', // 'needs' | 'helps' | 'not-needed' (Herbenick 2018 proportions)
    ejaculates: opts.ejaculates ?? false, // [PROPOSED] per-character
    squirts: opts.squirts ?? false, // [PROPOSED] per-character; prevalence 10-54% is definitional chaos, not a rate
    zoneSensitivity: opts.zoneSensitivity || { entry: 1.0, 'mid-anterior': 0.8, deep: 0.5 }, // [PROPOSED]
    // Orgasm state
    orgasmCount: opts.orgasmCount ?? 0,
    inOrgasm: false,
    contractionSeries: null, // filled by startOrgasm
    // Post-orgasm sensitivity window: clitoral hypersensitivity lasting
    // seconds to minutes (duration unmeasured per person). [MEASURED principle,
    // unmeasured duration: RESEARCH-PHYSIOLOGY.md §4.4]
    sensitiveUntil: 0, // sim-seconds clock; 0 = not sensitive
    clock: opts.clock ?? 0, // sim seconds elapsed
    // Last event, for the game to show/animate (system-level only).
    lastEvent: null,
  };
}

// ---------------------------------------------------------------------------
// Stimulation step. Pure-ish: returns an event list, mutates only the state
// passed in. input: { toyId, zone, intensity 0-1, contact (bool) }.
// dt in seconds. Rhythm (Hz) is accepted and recorded but does NOT drive
// arousal by itself — no dose-response curve exists in humans.
// ---------------------------------------------------------------------------
export function tickBio(state, input = {}, dt = 1) {
  const events = [];
  state.clock += dt;
  const toy = TOY_PROFILES[input.toyId] || null;
  const zone = input.zone || (toy ? toy.zone : 'entry');
  const intensity = Math.max(0, Math.min(1, input.intensity ?? 0));
  const contact = input.contact !== false && intensity > 0;

  // Sensitivity window: stimulation during it is uncomfortable, not arousing.
  const sensitive = state.clock < state.sensitiveUntil;
  if (sensitive && contact) {
    events.push({ type: 'too-sensitive', at: state.clock });
    state.stimSeconds = 0;
    return events;
  }

  if (!contact || !toy) {
    // No stimulation: arousal decays, stimulation clock resets.
    // Decay rate is [PROPOSED] — no desire-decay numbers exist in the literature.
    state.arousal = Math.max(0, state.arousal - 0.02 * dt);
    state.stimSeconds = 0;
    fluidTick(state, dt, false);
    return events;
  }

  // Deep-zone gate: deep acts need high arousal first or they are
  // refused/uncomfortable. Principle [MEASURED]; threshold [PROPOSED].
  if (zone === 'deep' && state.arousal < DEEP_ZONE_MIN_AROUSAL) {
    events.push({ type: 'deep-refused', at: state.clock, reason: 'low-arousal', arousal: state.arousal });
    state.stimSeconds = 0;
    return events;
  }

  state.stimSeconds += dt;

  // Arousal build-up. Rate = toy rate x zone sensitivity x intensity.
  // The RATES are [PROPOSED]; the PRINCIPLES are [MEASURED]:
  // - clitoral is the reliable route for most women (Herbenick 2018);
  // - deep is slowest and needs high arousal first;
  // - holding a working rhythm matters (no lab switch-point measured).
  // Time-to-orgasm anchor (14 min partnered / 8 min solo, Rowland 2018) is a
  // reference, NOT a timer: arousal here is a 0-1 state, not a countdown.
  const zoneSens = state.zoneSensitivity[zone] ?? 0.8;
  const channelMatch = toy.channel === 'clitoral' && state.clitoralNeed === 'needs' ? 1.2
    : toy.channel === 'clitoral' && state.clitoralNeed === 'not-needed' ? 0.8
    : 1.0; // [PROPOSED] per-character matching, from Herbenick variation data
  const rate = 0.01 * toy.arousalRate * zoneSens * channelMatch * (0.5 + intensity); // [PROPOSED]
  state.arousal = Math.min(1, state.arousal + rate * dt);

  // Lubrication: onset 10-30 s after EFFECTIVE stimulation. [MEASURED]
  // Effective = contact + intensity > 0.3 (the 0.3 is [PROPOSED]).
  if (state.fluidState === 'dry' && state.stimSeconds >= LUBRICATION_ONSET_S.min && intensity > 0.3) {
    state.fluidState = 'wetting';
    events.push({ type: 'lubrication-onset', at: state.clock, afterS: state.stimSeconds });
  }
  if (state.fluidState === 'wetting') {
    state.lubrication = Math.min(1, state.lubrication + (dt / (LUBRICATION_ONSET_S.max - LUBRICATION_ONSET_S.min)));
    if (state.lubrication >= 1) {
      state.fluidState = 'wet';
      events.push({ type: 'lubricated', at: state.clock });
    }
  }

  // Bladder fills during arousal. [MEASURED: Salama 2015 — bladder empty ->
  // full during stimulation, empty again after squirting]
  if (state.arousal > 0.5) {
    state.bladder = Math.min(1, state.bladder + 0.005 * dt); // [PROPOSED] fill rate
  }

  fluidTick(state, dt, true);

  // Orgasm threshold: arousal reaches 1 with sustained effective stimulation.
  if (state.arousal >= 1 && !state.inOrgasm) {
    events.push(...startOrgasm(state, intensity));
  }

  state.lastEvent = events.length ? events[events.length - 1] : state.lastEvent;
  return events;
}

// Fluid state machine step. Called by tickBio; exported for tests.
// withStim: whether stimulation is currently happening.
export function fluidTick(state, dt = 1, withStim = false) {
  if (state.fluidState === 'wet' && !withStim) {
    // Resolution without orgasm is slow: vasocongestion can persist up to
    // 3 hours. [MEASURED] The sim disperses lubrication slowly. [PROPOSED rate]
    state.lubrication = Math.max(0, state.lubrication - (dt / (RESOLUTION_MIN.withoutOrgasm * 60)));
    if (state.lubrication <= 0) state.fluidState = 'dry';
  }
  if (state.fluidState === 'resolution') {
    // Resolution with orgasm: ~15 min. [MEASURED]
    state.lubrication = Math.max(0, state.lubrication - (dt / (RESOLUTION_MIN.withOrgasm * 60)));
    if (state.lubrication <= 0) {
      state.fluidState = 'dry';
      state.inOrgasm = false;
    }
  }
  return state.fluidState;
}

// ---------------------------------------------------------------------------
// Orgasm: contraction series + fluid release + vitals + resolution.
// intensity 0-1: mild orgasm 3-5 contractions, intense 8-15. [MEASURED]
// ---------------------------------------------------------------------------
export function startOrgasm(state, intensity = 0.8) {
  const intense = intensity >= 0.7;
  const count = intense
    ? 8 + Math.floor(Math.random() * 8) // 8-15 [MEASURED]
    : 3 + Math.floor(Math.random() * 3); // 3-5 [MEASURED]
  const delay = ORGASM_ONSET_DELAY_S.min + Math.random() * (ORGASM_ONSET_DELAY_S.max - ORGASM_ONSET_DELAY_S.min); // 2-4 s [MEASURED]
  // Contraction series: 0.8 s intervals, lengthening + weakening as it subsides.
  // [MEASURED interval + count; the lengthening/weakening shape is described, not
  // quantified — the decay factor below is [PROPOSED].]
  const contractions = [];
  let t = state.clock + delay;
  for (let i = 0; i < count; i++) {
    // Propagation: pelvis first, then wider body. ORDER [MEASURED]; the
    // per-group delays are [PROPOSED] (timing of spread is not quantified).
    const group = SPASM_GROUPS[Math.min(i, SPASM_GROUPS.length - 1)];
    contractions.push({
      index: i,
      at: t,
      group,
      // Strength fades across the series; first 5-6 felt most strongly. [MEASURED]
      strength: Math.max(0.2, 1 - (i / count) * 0.8), // [PROPOSED] fade shape
    });
    t += ORGASM_CONTRACTION_INTERVAL_S * (1 + (i / count) * 0.5); // [PROPOSED] lengthening
  }
  state.inOrgasm = true;
  state.orgasmCount += 1;
  state.contractionSeries = contractions;
  // Post-orgasm sensitivity window: seconds to minutes, duration unmeasured.
  // [PROPOSED] 60 s default.
  state.sensitiveUntil = state.clock + 60; // [PROPOSED]
  state.arousal = 0.3; // drops after orgasm, not to zero — re-arousal possible in seconds-minutes, no male-style refractory period. [MEASURED principle; 0.3 is PROPOSED]
  state.fluidState = 'resolution';

  const events = [{ type: 'orgasm', at: state.clock, contractions: count, intense, delayS: delay }];
  // Fluid release at orgasm — two separate events, per-character:
  // (a) ejaculate: ~0.9 mL prostatic fluid. [MEASURED n=1 case report]
  if (state.ejaculates) {
    events.push({ type: 'fluid-ejaculate', at: state.clock, volumeMl: FLUID_EJACULATE_ML, source: 'prostate/Skene', label: '[MEASURED n=1]' });
  }
  // (b) squirt: bladder-sourced, only if the bladder filled during arousal.
  // [MEASURED: Salama 2015 n=7; volume range 50-900 mL, typical case ~121 mL]
  if (state.squirts && state.bladder >= 0.6) {
    events.push({ type: 'fluid-squirt', at: state.clock, volumeMl: FLUID_SQUIRT_ML.typical, volumeRangeMl: FLUID_SQUIRT_ML.range, source: 'bladder', label: '[MEASURED range n=7; typical n=1]' });
    state.bladder = 0.1; // bladder empties. [MEASURED: Salama 2015]
  }
  state.lastEvent = events[events.length - 1];
  return events;
}

// ---------------------------------------------------------------------------
// Vitals proxy: heart rate + breathing from arousal. Endpoints [MEASURED],
// interpolation [PROPOSED]. Peak values are lab maxima, not norms — the sim
// must never peg every orgasm at 180 bpm.
// ---------------------------------------------------------------------------
export function vitalsForArousal(arousal) {
  const a = Math.max(0, Math.min(1, arousal));
  const hr = a < 0.5
    ? VITALS.restingHr + (VITALS.plateauHr[0] - VITALS.restingHr) * (a / 0.5)
    : VITALS.plateauHr[0] + (VITALS.plateauHr[1] - VITALS.plateauHr[0]) * ((a - 0.5) / 0.5);
  const breath = VITALS.restingBreath + (VITALS.peakBreathMax - VITALS.restingBreath) * a * a;
  return {
    heartRateBpm: Math.round(hr), // [PROPOSED] interpolation between [MEASURED] endpoints
    breathsPerMin: Math.round(breath), // [PROPOSED] interpolation; peak 40+ is a [MEASURED] lab max
    note: 'Peak 180 bpm / 40+ breaths/min are lab maxima, not typical values.',
  };
}

// ---------------------------------------------------------------------------
// Lust-engine wiring: suggest a lust gain for a bio event. Returns the gain
// (0-6), never mutates lust state. Respects the hard cap (+6) and the
// per-stage cap from the lust engine. lust: current 0-100 value.
// ---------------------------------------------------------------------------
export function lustDeltaForEvent(event, lust = 0) {
  if (!event || !event.type) return 0;
  const stage = stageForLust(lust);
  const cap = STAGE_CAPS[stage];
  let gain = 0;
  switch (event.type) {
    case 'orgasm': gain = 6; break; // [PROPOSED] an orgasm is a peak moment; capped by the engine's +6 rule
    case 'fluid-squirt':
    case 'fluid-ejaculate': gain = 2; break; // [PROPOSED] a first fluid release is memorable, not a stage-jump by itself
    case 'lubricated': gain = 1; break; // [PROPOSED] first wetting is a small positive signal
    case 'deep-refused': gain = 0; break; // refused acts cost nothing [DESIGN.md]
    default: gain = 0;
  }
  return Math.min(gain, HARD_CAP, cap);
}

// ---------------------------------------------------------------------------
// Belly / deformation hook. Mirrors belly-bulge-hook.js: NO threshold is
// invented. The threshold is OWED to the deformation system; default null
// means the hook refuses to fire. The measured displacement range (Kiriko
// belly v2: max 0.137 m, mean 0.0523 m) is a REFERENCE, not a threshold.
// ---------------------------------------------------------------------------
export const BELLY_BULGE_THRESHOLD_OWED = null;

export function createBellyHook(opts = {}) {
  return {
    threshold: opts.threshold ?? BELLY_BULGE_THRESHOLD_OWED,
    thresholdSource: opts.thresholdSource || 'OWED — deformation system has not supplied a measured threshold yet',
    referenceM: BELLY_DISPLACEMENT_MEASURED_M, // [MEASURED] Kiriko belly v2
    eventsSeen: 0,
    eventsFired: 0,
  };
}

// event: { displacementM, area } — displacement in metres, from the
// deformation system (measured, never guessed). Returns { ok, fired, reason }.
export function handleBellyDisplacement(hook, event) {
  hook.eventsSeen += 1;
  if (!event || typeof event.displacementM !== 'number' || !event.area) {
    return { ok: false, fired: false, reason: 'incomplete-event' };
  }
  if (event.area !== 'belly') return { ok: false, fired: false, reason: 'wrong-area' };
  if (hook.threshold == null) {
    return { ok: false, fired: false, reason: 'threshold-owed', message: 'No measured belly-displacement threshold has been supplied by the deformation system yet — the hook will not fire on a guessed value.' };
  }
  if (event.displacementM < hook.threshold) {
    return { ok: false, fired: false, reason: 'below-threshold', displacementM: event.displacementM, threshold: hook.threshold };
  }
  hook.eventsFired += 1;
  return { ok: true, fired: true, reason: 'measured-displacement', displacementM: event.displacementM };
}

// ---------------------------------------------------------------------------
// Measured rhythm lookup (for the motion layer): the hip-centre oscillation
// bands our videos actually show during stimulation. Proxy only.
// ---------------------------------------------------------------------------
export function rhythmForToy(toyId) {
  switch (toyId) {
    case 'wand':
    case 'suction': return MEASURED_RHYTHMS.oral; // closest measured band; wand itself has NO tracked video — this is a reference, not a wand measurement
    case 'dildoLarge': return MEASURED_RHYTHMS.hold;
    case 'plug': return MEASURED_RHYTHMS.toyEngaged;
    case 'fingers': return MEASURED_RHYTHMS.slow;
    case 'cucumber': return MEASURED_RHYTHMS.cucumberBursts;
    default: return null; // no measured band — do not invent one
  }
}
