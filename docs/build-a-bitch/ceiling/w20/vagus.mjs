// vagus.mjs — W20 clinical runtime: autonomic (vagus) hub.
// Finding C-73 / C-68. Original code, written for this repo (no vendored source).
//
// Role: the vagus nerve is the hub for gag / vomit / defecation / micturition
// (finding C-68). This module turns measured heart-rate variability into a
// vagal-tone estimate and a threshold gain that the reflex arcs consume.
//
// MEASUREMENT INPUTS (per finding C-73, ranked):
//   - HeartPy (paulvangentcom/heartrate_analysis_python, master ef48d23b,
//     LICENSE MIT 2021 — GPL-3.0 was the 2018 v1.2.4 paper release) -> RMSSD/SDNN
//   - NeuroKit2 (neuropsychology/NeuroKit, master f49ad489, MIT) -> HRV features
// This module does NOT vendor either tool. It consumes the RR-interval series
// (or the HRV features those tools output) through plain function arguments,
// so either tool can feed it from Python via JSON, or a JS HRV implementation
// can call hrvFromRR() directly.
//
// HONESTY LABELS (standing rule: never present a design number as a cited one):
//   - CITED: a number fetched from a named source in R8-PULL-ROUND.md.
//   - DESIGN-PARAMETER: no citable value exists in the open literature
//     (audit C-68: "no quantitative vagal-tone->threshold gain equation —
//     hub ships with labelled design gain"; "HRV<->vagal-tone mapping
//     (RMSSD norms by age/sex) not verified"). Every such number below is
//     tagged DESIGN-PARAMETER at its definition site and in the docs.
//
// CONCORDANCE RULE (standing): physical signs are never coded as desire or
// consent. This hub outputs physical parameters only (tone, gain, HR, RMSSD).
// Nothing in this module infers a mental state.

export const SOURCE_TAGS = Object.freeze({
  CITED: 'CITED',
  DESIGN_PARAMETER: 'DESIGN-PARAMETER',
});

// ---------------------------------------------------------------------------
// HRV features from an RR-interval series (ms). Pure computation, no claims.
// Same measure names HeartPy / NeuroKit2 emit: SDNN, RMSSD, pNN50, pNN20.
// ---------------------------------------------------------------------------
export function hrvFromRR(rrMs) {
  if (!Array.isArray(rrMs) || rrMs.length < 2) {
    throw new Error('hrvFromRR: need an array of at least 2 RR intervals (ms)');
  }
  for (const v of rrMs) {
    if (typeof v !== 'number' || !Number.isFinite(v) || v <= 0) {
      throw new Error('hrvFromRR: RR intervals must be positive finite numbers (ms)');
    }
  }
  const n = rrMs.length;
  const meanRR = rrMs.reduce((a, b) => a + b, 0) / n;
  const sdnn = Math.sqrt(
    rrMs.reduce((a, b) => a + (b - meanRR) ** 2, 0) / (n - 1),
  );
  let sumSqDiff = 0;
  let nn50 = 0;
  let nn20 = 0;
  for (let i = 1; i < n; i++) {
    const d = rrMs[i] - rrMs[i - 1];
    sumSqDiff += d * d;
    if (Math.abs(d) > 50) nn50++;
    if (Math.abs(d) > 20) nn20++;
  }
  const rmssd = Math.sqrt(sumSqDiff / (n - 1));
  const meanHR = 60000 / meanRR;
  return {
    count: n,
    meanRRms: meanRR,
    meanHRbpm: meanHR,
    sdnnMs: sdnn,
    rmssdMs: rmssd,
    pnn50: nn50 / (n - 1),
    pnn20: nn20 / (n - 1),
  };
}

// ---------------------------------------------------------------------------
// Vagal-tone classification from RMSSD.
// DESIGN-PARAMETER: RMSSD norms by age/sex were NOT verified in the R8 round
// (audit C-68 open gap). These cut points are tunable defaults for the hub's
// internal gain mapping only — they are NOT population norms and must not be
// quoted as such. Change them via the constructor options.
// ---------------------------------------------------------------------------
export const DEFAULT_VAGAL_TONE_CUTS = Object.freeze({
  lowBelowMs: 20,
  highAboveMs: 50,
  source: SOURCE_TAGS.DESIGN_PARAMETER,
  note: 'Tunable hub defaults, NOT population norms (RMSSD age/sex norms unverified, C-68).',
});

export function classifyVagalTone(rmssdMs, cuts = DEFAULT_VAGAL_TONE_CUTS) {
  if (typeof rmssdMs !== 'number' || !Number.isFinite(rmssdMs) || rmssdMs < 0) {
    throw new Error('classifyVagalTone: rmssdMs must be a non-negative finite number');
  }
  if (rmssdMs < cuts.lowBelowMs) return 'low';
  if (rmssdMs > cuts.highAboveMs) return 'high';
  return 'mid';
}

// ---------------------------------------------------------------------------
// Threshold gain: how vagal tone shifts reflex thresholds.
// DESIGN-PARAMETER: no citable vagal-tone -> threshold gain equation exists
// (audit C-68). This is a bounded logistic map, labelled at the call site:
//   gain = 1 + gainSpan * (tone - 0.5) * 2   (tone in [0,1], gain in [1-span, 1+span])
// High vagal tone lowers thresholds (gain > 1 = easier to trigger);
// low tone raises them. The SPAN is a design choice, default 0.25.
// ---------------------------------------------------------------------------
export function vagalThresholdGain(vagalTone01, gainSpan = 0.25) {
  if (typeof vagalTone01 !== 'number' || vagalTone01 < 0 || vagalTone01 > 1) {
    throw new Error('vagalThresholdGain: vagalTone01 must be in [0, 1]');
  }
  return {
    gain: 1 + gainSpan * (vagalTone01 - 0.5) * 2,
    source: SOURCE_TAGS.DESIGN_PARAMETER,
    note: 'No citable vagal-tone->threshold gain equation exists (C-68); bounded logistic design map.',
  };
}

// RMSSD -> vagal tone in [0,1] for the gain map above. DESIGN-PARAMETER:
// a saturating map over the tunable cut range, not a physiological equation.
export function rmssdToTone01(rmssdMs, cuts = DEFAULT_VAGAL_TONE_CUTS) {
  if (typeof rmssdMs !== 'number' || !Number.isFinite(rmssdMs) || rmssdMs < 0) {
    throw new Error('rmssdToTone01: rmssdMs must be a non-negative finite number');
  }
  const lo = cuts.lowBelowMs;
  const hi = cuts.highAboveMs;
  if (rmssdMs <= lo) return 0;
  if (rmssdMs >= hi) return 1;
  // Smoothstep between the cuts.
  const t = (rmssdMs - lo) / (hi - lo);
  return t * t * (3 - 2 * t);
}

// ---------------------------------------------------------------------------
// VagusHub — stateful hub. Feed it RR intervals (HeartPy/NeuroKit2 output)
// and/or a heart-rate reading; read tone + gain for the reflex arcs.
// ---------------------------------------------------------------------------
export class VagusHub {
  constructor(options = {}) {
    this.cuts = { ...DEFAULT_VAGAL_TONE_CUTS, ...(options.cuts ?? {}) };
    this.gainSpan = options.gainSpan ?? 0.25;
    this.hrv = null; // last hrvFromRR() result
    this.hrBpm = null;
    this.tone01 = 0.5; // neutral until a measurement arrives
    this.vagalToneClass = 'mid';
    this.samplesIngested = 0;
  }

  // Ingest an RR series (ms) as produced by HeartPy/NeuroKit2 peak detection.
  ingestRR(rrMs) {
    this.hrv = hrvFromRR(rrMs);
    this.hrBpm = this.hrv.meanHRbpm;
    this.tone01 = rmssdToTone01(this.hrv.rmssdMs, this.cuts);
    this.vagalToneClass = classifyVagalTone(this.hrv.rmssdMs, this.cuts);
    this.samplesIngested += rrMs.length;
    return this.snapshot();
  }

  // Ingest a heart-rate reading alone (no HRV: tone stays at its last value).
  ingestHR(hrBpm) {
    if (typeof hrBpm !== 'number' || !Number.isFinite(hrBpm) || hrBpm <= 0) {
      throw new Error('ingestHR: hrBpm must be a positive finite number');
    }
    this.hrBpm = hrBpm;
    return this.snapshot();
  }

  // Ingest HRV features computed elsewhere (e.g. a HeartPy JSON export).
  // Accepts { rmssdMs, sdnnMs?, meanHRbpm? }.
  ingestHRVFeatures(features) {
    if (!features || typeof features.rmssdMs !== 'number' || features.rmssdMs < 0) {
      throw new Error('ingestHRVFeatures: features.rmssdMs (ms) is required');
    }
    this.hrv = { ...features };
    if (typeof features.meanHRbpm === 'number') this.hrBpm = features.meanHRbpm;
    this.tone01 = rmssdToTone01(features.rmssdMs, this.cuts);
    this.vagalToneClass = classifyVagalTone(features.rmssdMs, this.cuts);
    this.samplesIngested += 1;
    return this.snapshot();
  }

  thresholdGain() {
    return vagalThresholdGain(this.tone01, this.gainSpan);
  }

  // Autonomic balance split. DESIGN-PARAMETER: the tone->split map is a hub
  // design choice, not a cited sympathovagal-balance equation.
  autonomicBalance() {
    const parasympathetic = this.tone01;
    const sympathetic = 1 - this.tone01;
    return {
      parasympathetic,
      sympathetic,
      source: SOURCE_TAGS.DESIGN_PARAMETER,
      note: 'Design split from vagal tone; not a cited sympathovagal-balance equation.',
    };
  }

  snapshot() {
    return {
      hrBpm: this.hrBpm,
      rmssdMs: this.hrv?.rmssdMs ?? null,
      sdnnMs: this.hrv?.sdnnMs ?? null,
      vagalTone01: this.tone01,
      vagalToneClass: this.vagalToneClass,
      thresholdGain: this.thresholdGain().gain,
      samplesIngested: this.samplesIngested,
    };
  }
}

export default VagusHub;
