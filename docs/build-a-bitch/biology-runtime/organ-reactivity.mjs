// organ-reactivity.mjs — LIVING-ORGAN reactivity layer (Module 1)
// Build-A-Bitch biology stack, Physique Lab (mhvnsnt/physics-playground-pwa).
//
// Organs as active, stimulus-reacting systems, driven per character from her
// biology-profile/v1 JSON. STANDALONE: the body-state runtime consumes these
// classes through the tick/stimuli/event interface below; nothing here imports
// the runtime.
//
// Value provenance: every population constant carries a status —
//   MEASURED            instrumented literature value (source named)
//   SINGLE-SOURCE       one study / n=1 — usable, flagged
//   PARTIAL             secondary-source timing (M&J), flagged
//   ASSUMPTION          modelled sync/plausibility, never measured — flagged
//   PROVISIONAL-RESEARCH derived placeholder a research run will refine
// Primary research: living-organ-reactivity report 2026-11-09
// (~/workspace/research_notes/living-organ-reactivity-20261109-0522/report.md)
// + BIOLOGY-SYSTEM.md honesty rules (tone always recovers to her own baseline;
// physical signs never indicate desire or consent — concordance r≈0.26).
//
// GENERALISATION LIMIT (cite in any consumer doc): most sex-physiology data
// are n=9–26, 1966–1994, young nulliparous lab samples.

// ---------------------------------------------------------------------------
// Shared contraction generator — ORGASM IS ONE GENERATOR (architecture rule).
// Bohlen's instrumented recordings: anal and vaginal contraction waveforms
// synchronise 1:1, same count, anal amplitude HIGHER. Independent oscillators
// per organ are a modelling error; there is exactly one pelvic train and each
// organ reads it with its own gain. Uterus sync is ASSUMED (Meston: never
// measured simultaneously) and every uterus contraction event says so.
// ---------------------------------------------------------------------------

export const CONTRACTION_TRAIN = {
  // Interval starts ~0.6 s and LENGTHENS ~+0.1 s per contraction (Bohlen,
  // instrumented). The flat 0.8 s figure is Masters & Johnson's uninstrumented
  // observation — kept as a label only, never used as the interval.
  intervalStartS: 0.6,          // MEASURED (Bohlen)
  intervalLengtheningS: 0.1,    // MEASURED (Bohlen)
  mjLabelIntervalS: 0.8,        // LABEL-ONLY (M&J, uninstrumented)
  amplitudePeakIndex: 7,        // amplitude peaks ~7th–8th contraction (Bohlen)
  analGain: 1.3,                // anal amplitude > vaginal — PROVISIONAL-RESEARCH magnitude, direction MEASURED
  patterns: {
    // Type I: ~13 s of regular contractions. Type II: ~50.6 s with an
    // irregular tail. 'none': 2/11 women showed NO regular contractions
    // despite reported orgasm — a valid profile outcome, not an error.
    I: { nominalDurationS: 13, countRange: [8, 15] },
    II: { nominalDurationS: 50.6, countRange: [10, 15] },
    none: { nominalDurationS: 0, countRange: [0, 0] },
  },
};

export class PelvicContractionTrain {
  constructor({ pattern = 'I', intensity01 = 0.7 } = {}) {
    if (!CONTRACTION_TRAIN.patterns[pattern]) throw new Error(`unknown orgasm pattern: ${pattern}`);
    this.pattern = pattern;
    this.intensity01 = Math.min(1, Math.max(0, intensity01));
    this.t = 0;               // seconds since train start
    this.index = 0;           // contractions emitted so far
    this.nextAt = pattern === 'none' ? Infinity : 0;
    this.done = pattern === 'none';
  }
  intervalFor(i) {
    return CONTRACTION_TRAIN.intervalStartS + CONTRACTION_TRAIN.intervalLengtheningS * i;
  }
  amplitudeFor(i) {
    const peak = CONTRACTION_TRAIN.amplitudePeakIndex;
    const rise = Math.min(1, (i + 1) / peak);
    const fall = i < peak ? 1 : Math.max(0.15, 1 - (i - peak + 1) / 9);
    return this.intensity01 * rise * fall;
  }
  /** Advance the train; returns contraction events whose time falls in (t, t+dt]. */
  tick(dt) {
    const events = [];
    if (this.done) return events;
    const end = this.t + dt;
    while (this.nextAt <= end) {
      const i = this.index;
      const amp = this.amplitudeFor(i);
      events.push({
        type: 'pelvic-contraction',
        t: this.nextAt,
        index: i,
        intervalS: this.intervalFor(i),
        amplitude01: amp,
        organs: {
          vaginal: { amplitude01: amp },
          anal: { amplitude01: Math.min(1, amp * CONTRACTION_TRAIN.analGain) },
          uterus: { amplitude01: amp, syncStatus: 'ASSUMPTION — uterine sync never measured simultaneously (Meston)' },
        },
      });
      this.index += 1;
      this.nextAt += this.intervalFor(this.index);
      const spec = CONTRACTION_TRAIN.patterns[this.pattern];
      if (this.index >= spec.countRange[1] || this.nextAt > spec.nominalDurationS * 1.35) { this.done = true; break; }
    }
    this.t = end;
    return events;
  }
}

// ---------------------------------------------------------------------------
// Profile access helpers — fields are {value, class, confidence, ...} objects.
// ---------------------------------------------------------------------------
const pv = (profile, name, fallback) => {
  const f = profile?.profile?.[name];
  return (f && typeof f.value === 'number') ? f.value : fallback;
};

// ---------------------------------------------------------------------------
// VAGINAL CANAL
// Pressures: high-pressure-zone peak ~31 mmHg rest / ~50 mmHg squeeze
// (Guaderrama). DEVICE RULE: Guaderrama/Camtech-frame numbers never mix with
// Peritron cmH2O numbers in the same computation (same rule as sphincter
// manometry scales in BIOLOGY-SYSTEM).
// Accommodation/compliance time-course: UNMEASURED in humans — the creep
// curve here is PROVISIONAL-RESEARCH (see deformation.mjs, same constants).
// ---------------------------------------------------------------------------
export const VAGINAL_CONSTANTS = {
  hpzRestMmHg: 31,        // MEASURED (Guaderrama)
  hpzSqueezeMmHg: 50,     // MEASURED (Guaderrama)
  bcrLatencyMs: [30, 45], // MEASURED bulbocavernosus reflex latency
  resolution: {           // PARTIAL (M&J secondary timings)
    platformMin: [5, 10], colourRugaeMin: [10, 15],
    fullWithOrgasmMin: [15, 30], fullWithoutOrgasmH: [2, 6],
  },
};

export class VaginalCanal {
  constructor(profile) {
    this.onsetS = pv(profile, 'lubrication_onset_s', 20);
    this.lubeGain = pv(profile, 'lubrication_rate_gain', 1.0);
    this.lengthGainCm = pv(profile, 'aroused_length_gain_cm', 3);
    this.complianceDelta = pv(profile, 'compliance_arousal_delta', 0.5);
    this.state = {
      arousal01: 0, lubrication01: 0, tenting01: 0, compliance01: 0.2,
      toneMmHg: VAGINAL_CONSTANTS.hpzRestMmHg, phase: 'rest',
      resolutionClockS: 0,
    };
    this._stimulusTimeS = 0;
    this._train = null;
  }
  /** stimuli: { arousal01, squeeze01, orgasmPattern|null } */
  tick(dt, stimuli = {}) {
    const events = [];
    const s = this.state;
    const target = Math.min(1, Math.max(0, stimuli.arousal01 ?? s.arousal01));
    s.arousal01 += (target - s.arousal01) * Math.min(1, dt / 20); // slow vasocongestion approach
    // Lubrication: onset delay after effective stimulation, then gain-scaled rise.
    if (target > 0.15) {
      this._stimulusTimeS += dt;
      if (this._stimulusTimeS >= this.onsetS) {
        s.lubrication01 = Math.min(1, s.lubrication01 + dt * 0.02 * this.lubeGain * target);
      }
    } else {
      this._stimulusTimeS = 0;
      s.lubrication01 = Math.max(0, s.lubrication01 - dt * 0.005);
    }
    s.tenting01 += ((target > 0.4 ? target : 0) - s.tenting01) * Math.min(1, dt / 30);
    s.compliance01 = 0.2 + 0.8 * this.complianceDelta * s.arousal01; // direction MEASURED, magnitude profile draw
    s.toneMmHg = VAGINAL_CONSTANTS.hpzRestMmHg +
      (VAGINAL_CONSTANTS.hpzSqueezeMmHg - VAGINAL_CONSTANTS.hpzRestMmHg) * (stimuli.squeeze01 ?? 0);
    if (stimuli.orgasmPattern && !this._train) {
      this._train = new PelvicContractionTrain({ pattern: stimuli.orgasmPattern, intensity01: target });
      s.phase = 'orgasm';
      events.push({ type: 'orgasm-start', pattern: stimuli.orgasmPattern });
    }
    if (this._train) {
      for (const ev of this._train.tick(dt)) {
        events.push({ ...ev, organView: { vaginalAmplitude01: ev.organs.vaginal.amplitude01 } });
      }
      if (this._train.done) { this._train = null; s.phase = 'resolution'; s.resolutionClockS = 0; events.push({ type: 'orgasm-end' }); }
    } else if (s.phase === 'resolution') {
      s.resolutionClockS += dt; // clocks in VAGINAL_CONSTANTS.resolution (PARTIAL)
    } else if (s.phase === 'rest' && s.arousal01 > 0.1) s.phase = 'arousal';
    else if (s.arousal01 <= 0.1 && s.phase === 'arousal') s.phase = 'rest';
    return events;
  }
  getState() {
    const s = this.state;
    return { ...s, tentingLengthGainCm: s.tenting01 * this.lengthGainCm, trainActive: !!this._train };
  }
}

// ---------------------------------------------------------------------------
// RECTAL / ANAL CANAL
// Resting pressure comes from HER profile (Chaliha-scale manometry). IAS
// carries ~85% of resting tone (MEASURED). RAIR: threshold ~20 mL, ~95%
// relaxation of the IAS component, total event duration 22–26 s (MEASURED).
// Compliance 11.5 ± 4.6 mL/mmHg (Rao), capacity 200–500 mL at 40 mmHg,
// non-linear. Accommodation τ UNMEASURED — PROVISIONAL. Fatigue: squeeze
// increment decays within 20 s of sustained squeeze; voluntary ceiling
// ~3 min; recovery beyond 60 s rest UNMEASURED — modelled conservatively.
// Rectal motor complexes 2–3/min baseline (MEASURED).
// ---------------------------------------------------------------------------
export const RECTAL_CONSTANTS = {
  iasFractionOfRest: 0.85,        // MEASURED
  rairThresholdMl: 20,            // MEASURED
  rairRelaxationFraction: 0.95,   // MEASURED (~95% of IAS component)
  rairDurationS: [22, 26],        // MEASURED
  complianceMlPerMmHg: 11.5,      // MEASURED (Rao) ± 4.6
  complianceSd: 4.6,
  capacityMlAt40MmHg: [200, 500], // MEASURED range, non-linear curve
  motorComplexPerMin: [2, 3],     // MEASURED
  fatigueDecayS: 20,              // MEASURED (increment decays within 20 s)
  voluntaryCeilingS: 180,         // MEASURED (~3 min)
  accommodationTauS: 270,         // adopts tissue τ≈270 s (in-vivo skin, MEASURED); rectal-specific τ UNMEASURED
  squeezeRestRatio: 1.8,          // PROVISIONAL-RESEARCH (Chaliha squeeze/rest ≈ 106/59 population ratio)
  // TRAINING IS RELAXATION, NOT STRETCHING (practice study 2026-11-09):
  // the internal sphincter releases after 30–90 s of stillness on an
  // exhale. Capacity progression is a RELAXATION-SKILL curve (her training
  // state), never tissue permanently stretching. Clinician protocol in
  // print (Goldstein): dilator holds 3–5 s at resistance, 8–12 reps ×
  // 2–3 sets, 2–3×/week, size up every ~2 weeks.
  stillnessReleaseS: [30, 90],    // MEASURED (clinical protocol literature)
  // HARD RULE: NO 'permanent loosening per session' accumulator exists in
  // this model — no source supports one. Long-term manometry conflicts
  // (Miles: lower resting + symptoms; Chun: lower resting, NO defects, NO
  // incontinence, intact squeeze) and is read as LEARNED RELAXATION.
  // Resting pressure always returns to her profile baseline.
  permanentChangeModelled: false,
};

// Documented size ladder for consumers (practice study): start Ø 2–2.5 cm,
// steps 0.5–1 cm, large tier 4.5–6 cm, extreme catalogued 9.2 cm; fist class
// = palm circumference 18.7 cm (F) / 21.2 cm (M), ANSUR II.
export const SIZE_LADDER = {
  startDiameterCm: [2, 2.5], stepCm: [0.5, 1], largeDiameterCm: [4.5, 6],
  extremeCataloguedCm: 9.2, fistPalmCircumferenceCm: { F: 18.7, M: 21.2 },
  source: 'practice study 2026-11-09 (clinical + catalogue + ANSUR II)',
};

// GAPE timing — two-component decay after load removal. Photogenic peak
// τ≈20–60 s is INFERENCE (no measured gape timing exists anywhere);
// residual looseness ~2 h is LORE. Both labelled, never presented as
// measured. PASSIVE gape (residual relaxation) and ACTIVE gape
// (performer-produced on cue) look identical and are functionally
// opposite — state carries which one it is.
export const GAPE_CONSTANTS = {
  peakTauS: [20, 60], peakStatus: 'INFERENCE — no measured gape timing exists',
  residualTauS: 2 * 3600, residualStatus: 'LORE — community-reported ~2 h',
};

// BDSM STATE MODEL — three layers, kept separate in code (practice study):
// (1) performed resistance = theatre; (2) performed loss-of-control =
// skilled relaxation (MORE control, not less); (3) real reflex loss =
// RAIR, sphincter fatigue, orgasmic train, pathological states. Only
// layer 3 is physiology; layers 1–2 are performance state a scene system
// tracks under different names. RACK is the operative framework for edge
// play (named/accepted risk); drop onset up to ~72 h (no incidence data).
export const CONTROL_LAYERS = {
  performedResistance: 'theatre',
  performedLossOfControl: 'skilled-relaxation',
  realReflexLoss: ['rair', 'sphincter-fatigue', 'orgasmic-train', 'pathological'],
};

export class RectalCanal {
  constructor(profile, { relaxationSkill01 = 0.3 } = {}) {
    this.restingMmHg = pv(profile, 'anal_sphincter_tone_class', 59);
    this.baselineRestingMmHg = this.restingMmHg; // NEVER mutated by sessions (hard rule)
    this.compliance = RECTAL_CONSTANTS.complianceMlPerMmHg; // per-profile sampling is a consumer option
    this.relaxationSkill01 = relaxationSkill01; // her training state (design parameter)
    this.state = {
      volumeMl: 0, pressureMmHg: this.restingMmHg, rairActive: false,
      rairClockS: 0, fatigue01: 0, squeeze01: 0, accommodation01: 0,
      release01: 0, stillnessS: 0, gape01: 0, gapeMode: null, gapeClockS: 0,
    };
    this._mcClockS = 0;
    this._peakVolumeMl = 0;
  }
  pressureForVolume(ml) {
    // Non-linear: resting + volume/compliance with a stiffening tail near capacity.
    const base = this.restingMmHg + ml / this.compliance;
    const capMid = (RECTAL_CONSTANTS.capacityMlAt40MmHg[0] + RECTAL_CONSTANTS.capacityMlAt40MmHg[1]) / 2;
    const tail = Math.pow(Math.max(0, ml - capMid) / capMid, 2) * 10;
    return base + tail;
  }
  /** stimuli: { distendMl (set absolute volume), squeeze01, gapeMode } */
  tick(dt, stimuli = {}) {
    const events = [];
    const s = this.state;
    // Relaxation skill: stillness under held load (no straining) releases
    // the internal sphincter over 30–90 s — faster for a trained character.
    if (s.volumeMl > 0 && (stimuli.squeeze01 ?? 0) < 0.1) {
      s.stillnessS += dt;
      const releaseWindow = RECTAL_CONSTANTS.stillnessReleaseS[1] -
        (RECTAL_CONSTANTS.stillnessReleaseS[1] - RECTAL_CONSTANTS.stillnessReleaseS[0]) * this.relaxationSkill01;
      s.release01 = Math.min(1, s.stillnessS / releaseWindow);
    } else if (s.volumeMl === 0) { s.stillnessS = 0; s.release01 = 0; }
    // Gape state after load removal (two-component decay; see GAPE_CONSTANTS).
    if (s.volumeMl === 0 && this._peakVolumeMl >= RECTAL_CONSTANTS.rairThresholdMl) {
      if (s.gapeClockS === 0 && s.gape01 === 0) {
        s.gape01 = Math.min(1, this._peakVolumeMl / 300) * (0.5 + 0.5 * s.accommodation01);
        s.gapeMode = stimuli.gapeMode ?? 'passive'; // residual relaxation unless cued active
        events.push({ type: 'gape-start', mode: s.gapeMode, level01: s.gape01, timingStatus: GAPE_CONSTANTS.peakStatus });
      }
      this._peakVolumeMl = 0;
    }
    if (s.gape01 > 0) {
      s.gapeClockS += dt;
      const g0 = s.gape01;
      const fast = 0.7 * Math.exp(-dt / ((GAPE_CONSTANTS.peakTauS[0] + GAPE_CONSTANTS.peakTauS[1]) / 2));
      const slow = 0.3 * Math.exp(-dt / GAPE_CONSTANTS.residualTauS);
      s.gape01 = g0 * (fast + slow);
      if (s.gape01 < 0.01) { s.gape01 = 0; s.gapeMode = null; s.gapeClockS = 0; events.push({ type: 'gape-end' }); }
    }
    if (typeof stimuli.distendMl === 'number') {
      const before = s.volumeMl;
      s.volumeMl = Math.max(0, stimuli.distendMl);
      if (s.volumeMl > this._peakVolumeMl) this._peakVolumeMl = s.volumeMl;
      // RAIR fires on rapid distension crossing the threshold volume.
      if (!s.rairActive && s.volumeMl >= RECTAL_CONSTANTS.rairThresholdMl && s.volumeMl > before) {
        s.rairActive = true; s.rairClockS = 0;
        events.push({ type: 'rair-start', volumeMl: s.volumeMl, thresholdMl: RECTAL_CONSTANTS.rairThresholdMl });
      }
      // Accommodation: at held volume, wall creep relieves pressure over
      // time (stress relaxation, τ≈270 s; relief cap ~40% from the perineum
      // anchor −40%/900 s at 75% strain). On emptying, accommodation resets.
      if (s.volumeMl > 0) {
        s.accommodation01 += (1 - s.accommodation01) * Math.min(1, dt / RECTAL_CONSTANTS.accommodationTauS);
      } else s.accommodation01 = 0;
    }
    // Squeeze + fatigue: increment decays within 20 s of sustained squeeze.
    s.squeeze01 = stimuli.squeeze01 ?? 0;
    if (s.squeeze01 > 0) {
      s.fatigue01 = Math.min(1, s.fatigue01 + dt / RECTAL_CONSTANTS.fatigueDecayS * s.squeeze01);
    } else {
      // Recovery beyond 60 s rest is UNMEASURED — conservative slow recovery, flagged.
      s.fatigue01 = Math.max(0, s.fatigue01 - dt / 120);
    }
    const squeezeMmHg = this.restingMmHg * (RECTAL_CONSTANTS.squeezeRestRatio - 1) * s.squeeze01 * (1 - 0.85 * s.fatigue01);
    let p = this.pressureForVolume(s.volumeMl) * (1 - 0.4 * s.accommodation01) * (1 - 0.45 * s.release01) + squeezeMmHg;
    if (s.rairActive) {
      s.rairClockS += dt;
      const iasComponent = this.restingMmHg * RECTAL_CONSTANTS.iasFractionOfRest;
      p -= iasComponent * RECTAL_CONSTANTS.rairRelaxationFraction;
      const dur = RECTAL_CONSTANTS.rairDurationS[0];
      if (s.rairClockS >= dur) { s.rairActive = false; events.push({ type: 'rair-end', durationS: s.rairClockS }); }
    }
    s.pressureMmHg = Math.max(0, p);
    // Baseline rectal motor complexes 2–3/min.
    this._mcClockS += dt;
    const mcPeriod = 60 / ((RECTAL_CONSTANTS.motorComplexPerMin[0] + RECTAL_CONSTANTS.motorComplexPerMin[1]) / 2);
    if (this._mcClockS >= mcPeriod) { this._mcClockS = 0; events.push({ type: 'rectal-motor-complex' }); }
    return events;
  }
  getState() { return { ...this.state }; }
}

// ---------------------------------------------------------------------------
// UTERUS
// Peristalsis by cycle phase (cine-MRI meta-analysis, n=365): menses
// 0.33–3.0/min fundus→cervix @ ~13.6 mmHg; late follicular 3–6/min
// cervix→fundus @ ~2.9 mmHg; late luteal 0.8–1.8/min. Resting intrauterine
// pressure ~18 mmHg, contraction amplitude ~86 mmHg (36–156). Orgasm
// pressure: ONE n=1 study (Fox 1970) — SINGLE-SOURCE. The orgasm
// 'insuck'/sperm-transport claim is CONTESTED (evidence favours little/no
// role) — exposed as a flag, NEVER as a mechanism. Oxytocin ~2.5→4.4 pg/mL
// at orgasm, elevated at 5 min, back to baseline ~30 min. Uterus returns to
// resting position 3–4 min post-orgasm (displacement in cm UNMEASURED).
// ---------------------------------------------------------------------------
export const UTERUS_CONSTANTS = {
  restingIupMmHg: 18,                 // MEASURED
  contractionAmplitudeMmHg: [36, 156],// MEASURED range, mid ~86
  phases: {
    menses:          { perMin: [0.33, 3.0], direction: 'fundus-to-cervix', pressureMmHg: 13.6 },
    late_follicular: { perMin: [3, 6],      direction: 'cervix-to-fundus', pressureMmHg: 2.9 },
    late_luteal:     { perMin: [0.8, 1.8],  direction: 'mixed',            pressureMmHg: null },
  },
  oxytocin: { baselinePgMl: 2.5, orgasmPgMl: 4.4, elevatedMin: 5, baselineByMin: 30 }, // MEASURED
  positionRecoveryMin: [3, 4],        // MEASURED timing; displacement UNMEASURED
  orgasmPressureStatus: 'SINGLE-SOURCE (Fox 1970, n=1: +40 → −26 cmH2O post-orgasm)',
  insuckHypothesis: 'CONTESTED — evidence favours little/no role; flag only, never a mechanism',
};

export class Uterus {
  constructor(profile, { cyclePhase = 'late_follicular' } = {}) {
    this.cycleLengthDays = pv(profile, 'cycle_length_days', 28);
    this.phase = cyclePhase;
    this.state = { iupMmHg: UTERUS_CONSTANTS.restingIupMmHg, oxytocinPgMl: UTERUS_CONSTANTS.oxytocin.baselinePgMl, elevated01: 0, postOrgasmClockS: null };
    this._periClockS = 0;
  }
  setCyclePhase(phase) { if (UTERUS_CONSTANTS.phases[phase]) this.phase = phase; }
  /** stimuli: { arousal01, orgasmActive } — orgasmActive comes from the shared train. */
  tick(dt, stimuli = {}) {
    const events = [];
    const s = this.state;
    const spec = UTERUS_CONSTANTS.phases[this.phase];
    const perMin = (spec.perMin[0] + spec.perMin[1]) / 2;
    this._periClockS += dt;
    if (this._periClockS >= 60 / perMin) {
      this._periClockS = 0;
      events.push({ type: 'uterine-peristalsis', direction: spec.direction, pressureMmHg: spec.pressureMmHg });
    }
    s.elevated01 += ((stimuli.arousal01 ?? 0) - s.elevated01) * Math.min(1, dt / 45); // arousal elevation (tenting couple)
    if (stimuli.orgasmActive) {
      s.oxytocinPgMl = UTERUS_CONSTANTS.oxytocin.orgasmPgMl;
      s.postOrgasmClockS = 0;
      events.push({ type: 'uterine-orgasm-sync', syncStatus: 'ASSUMPTION — never measured simultaneously with canal contractions', pressureStatus: UTERUS_CONSTANTS.orgasmPressureStatus });
    }
    if (s.postOrgasmClockS !== null) {
      s.postOrgasmClockS += dt;
      const tMin = s.postOrgasmClockS / 60;
      // Oxytocin: elevated at 5 min, back to baseline by ~30 min.
      if (tMin > 5) {
        const k = Math.min(1, (tMin - 5) / 25);
        s.oxytocinPgMl = UTERUS_CONSTANTS.oxytocin.orgasmPgMl + (UTERUS_CONSTANTS.oxytocin.baselinePgMl - UTERUS_CONSTANTS.oxytocin.orgasmPgMl) * k;
      }
      if (tMin >= UTERUS_CONSTANTS.positionRecoveryMin[1]) { s.postOrgasmClockS = null; events.push({ type: 'uterus-position-recovered', note: 'timing MEASURED; displacement in cm UNMEASURED' }); }
    }
    return events;
  }
  getState() { return { ...this.state, cyclePhase: this.phase, insuckHypothesis: UTERUS_CONSTANTS.insuckHypothesis }; }
}
