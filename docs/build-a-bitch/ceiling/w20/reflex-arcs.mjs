// reflex-arcs.mjs — W20 clinical runtime: reflex-arc state machines.
// Finding C-73 / C-68. Original code, written for this repo (no vendored source).
//
// One generic arc FSM + a per-reflex timing table. Every timing/pressure
// number carries its provenance inline: CITED (fetched in the R8 round —
// see R8-PULL-ROUND.md) or DESIGN-PARAMETER (no citable value exists; the
// audit's NOT-RANKED list explicitly includes gag / micturition / cough
// latencies, UES pressure, flatus volume/velocity — do not guess them).
//
// CONCORDANCE RULE (standing): physical signs are never coded as desire or
// consent. The pupil / blush / orgasm arcs output PHYSICAL parameters only
// (diameter change %, blood-flow multiplier, contraction train). Chivers et
// al. 2010: r ~ 0.26 between women's self-reported desire and genital
// response — a physical sign is not a mental state, and this module never
// maps one to the other.

import { VagusHub } from './vagus.mjs';

export const SOURCE_TAGS = Object.freeze({
  CITED: 'CITED',
  DESIGN_PARAMETER: 'DESIGN-PARAMETER',
});

// ---------------------------------------------------------------------------
// Per-reflex timing / parameter table. `source` is per-field, not per-row:
// a row can mix CITED numbers with DESIGN-PARAMETER ones, and the code that
// consumes a field can read which it is.
// ---------------------------------------------------------------------------
export const REFLEX_TABLE = Object.freeze({
  gag: {
    afferent: 'CN IX (glossopharyngeal) -> nucleus tractus solitarius',
    efferent: 'CN X / nucleus ambiguus -> pharyngeal constrictors',
    latencyS: { value: 0.25, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Gag latency not found in open literature (C-75 NOT-RANKED); do not quote.' },
    durationS: { value: 1.0, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Single gag event duration; design value.' },
    refractoryS: { value: 2.0, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design value.' },
  },
  vomit: {
    afferent: 'Vagal afferents + area postrema -> vomiting centre (medulla)',
    efferent: 'Diaphragm + abdominal wall + LES relaxation (vagovagal)',
    prodromeS: { value: 5.0, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Nausea prodrome; design value.' },
    retchCount: { value: 3, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Retch count before expulsion; design value.' },
    retchIntervalS: { value: 1.5, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design value.' },
    lesRelaxS: { value: 5.0, source: SOURCE_TAGS.CITED, note: 'StatPearls, Physiology, Lower Esophageal Sphincter (Rosen/Winters 2023): swallow-induced LES relaxation ~5 s; LES also relaxes for vomiting (Bailey & Love).' },
  },
  swallow: {
    afferent: 'CN IX / X -> swallowing centre (NTS + nucleus ambiguus)',
    efferent: 'Sequential pharyngeal constrictors + UES/LES relaxation',
    oralTransitS: { value: 1.5, source: SOURCE_TAGS.CITED, note: 'Oral transit <1–1.5 s (Logemann 1997, via CSD teaching slides); pharyngeal phase 1–2 s, esophageal phase 8–10 s (Guyton & Hall 11th ed. via WikiLectures).' },
    pharyngealS: { value: 1.0, source: SOURCE_TAGS.CITED, note: 'Pharyngeal phase ~1 s (StatPearls-adjacent teaching value; Guyton range 1–2 s).' },
    esophagealS: { value: 9.0, source: SOURCE_TAGS.CITED, note: 'Esophageal transit 8–10 s (Guyton & Hall 11th ed.); scintigraphy mean 8.8 s (J Nucl Med transit table).' },
    lesRestMmHg: { value: [15, 30], source: SOURCE_TAGS.CITED, note: 'StatPearls LES: tonically contracted 15–30 mmHg (mean ~30).' },
    lesRelaxS: { value: 5.0, source: SOURCE_TAGS.CITED, note: 'StatPearls LES: swallow-induced relaxation ~5 s (6–10 s in the mechanism section); relaxes to ~3 mmHg (intragastric).' },
    lesOpeningMm: { value: 13, source: SOURCE_TAGS.CITED, note: 'StatPearls LES: ~13 mm opening required for free bolus passage.' },
    // NOT VERIFIED — do not use as a cited value:
    // TLESR duration "10–45 s" (finding C-67) was NOT confirmed in this round.
    tlesrDurationS: { value: null, source: 'NOT-VERIFIED', note: 'TLESR 10–45 s (finding C-67) NOT confirmed by direct fetch 2026-11-17; left null, never defaulted.' },
    uesPressureMmHg: { value: null, source: 'NOT-VERIFIED', note: 'UES pressure unverified (C-67 open sub-gap); left null.' },
  },
  defecation: {
    afferent: 'Rectal distension -> pelvic splanchnic -> sacral cord (S2–S4)',
    efferent: 'RAIR: internal anal sphincter relaxation; external sphincter voluntary',
    rairTriggerVolumeMl: { value: 30, source: SOURCE_TAGS.CITED, note: 'Deshmukh et al. JNM 2022: first-sensation threshold, females 30 mL (males 40 mL).' },
    rairLatencyS: { value: null, source: 'NOT-VERIFIED', note: 'No sex-stratified RAIR latency found (C-65 open sub-gap); left null.' },
    balloonExpulsionNormalS: { value: 60, source: SOURCE_TAGS.CITED, note: 'Sharma et al. Neurogastroenterol Motil 2021: normal rectal balloon expulsion <60 s.' },
    rectalPressurePushMmHg: { value: 54, source: SOURCE_TAGS.CITED, note: 'Deshmukh 2022: rectal pressure during push, females 54 mmHg (males 70).' },
  },
  micturition: {
    afferent: 'Bladder stretch -> pelvic nerve -> pontine micturition centre',
    efferent: 'Detrusor contraction + internal urethral sphincter relaxation',
    latencyS: { value: null, source: 'NOT-VERIFIED', note: 'Micturition latency not found (C-75 NOT-RANKED); left null.' },
    detrusorPressureMmHg: { value: null, source: 'NOT-VERIFIED', note: 'No citable detrusor pressure fetched in this round; left null.' },
  },
  vasovagal: {
    afferent: 'Bezold–Jarisch / baroreceptor afferents -> NTS',
    efferent: 'Vagal bradycardia + sympathetic withdrawal -> HR/BP fall',
    hrDropBpm: { value: 20, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design magnitude for a vasovagal episode; no citable per-episode value fetched.' },
    onsetS: { value: 3.0, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design value.' },
  },
  pupil: {
    afferent: 'Retinal / cortical arousal input -> Edinger–Westphal + sympathetic',
    efferent: 'Iris sphincter (parasympathetic) vs dilator (sympathetic)',
    // Physical parameter only. Attard-Johnson et al. 2021 meta-analysis
    // (Arch Sex Behav 50:3385–3411): pupil dilation discriminated preferred
    // stimuli in heterosexual/gay men; in heterosexual women the effect was
    // small and non-significant; lesbian women dilated more to male stimuli.
    // The module reports diameter change % and NEVER an interpretation.
    dilationPct: { value: 8, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design magnitude for a visible dilation event; the meta-analysis reports effect sizes, not a citable % diameter change.' },
    latencyS: { value: 0.5, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design value.' },
    interpretation: 'PHYSICAL-ONLY — diameter change % is a physical sign, never desire/consent (Chivers 2010, r~0.26).',
  },
  blush: {
    afferent: 'Embarrassment / social-attention input -> sympathetic + beta-adrenergic',
    efferent: 'Facial venous vasodilation (beta-adrenoceptor mediated)',
    // Drummond 1997 (Psychophysiology 34:163–168): beta-blockade prevented
    // blood-flow increase in infrequent blushers during mental arithmetic
    // and partially inhibited vasodilation during singing; alpha blockade
    // did not affect blushing. Steurer et al. 1997 (Vasa 26:135–136, case):
    // forehead skin blood flux 20 -> 45 arbitrary units, return to baseline
    // after ~3 min. No blush colorimetry/flow numbers exist (C-70 open gap).
    fluxRiseAU: { value: [20, 45], source: SOURCE_TAGS.CITED, note: 'Steurer et al. 1997 case report: forehead laser-Doppler flux 20 -> 45 AU during blush.' },
    returnToBaselineS: { value: 180, source: SOURCE_TAGS.CITED, note: 'Steurer et al. 1997: flux returned to baseline after ~3 min.' },
    flowMultiplier: { value: 2.25, source: SOURCE_TAGS.CITED, note: 'Derived from the Steurer case (45/20); single-case ratio, not a population value.' },
    colorimetry: { value: null, source: 'NOT-VERIFIED', note: 'No blush colorimetry numbers (C-70 open sub-gap); left null.' },
  },
  orgasm: {
    afferent: 'Pudendal / pelvic afferents -> sacral cord + brainstem',
    efferent: 'Rhythmic pelvic-floor contractions (pubococcygeus), 0.8 s class',
    // Bohlen et al. 1982 (Arch Sex Behav 11:367–386): 11 women, 3 occasions
    // each; near perceived orgasm onset a series of REGULAR contractions
    // began in 9 subjects; anal and vaginal waveforms SYNCHRONIZED with the
    // SAME number of contractions in each lumen; amplitudes initially low,
    // increased through the first half of the series, then decreased.
    // Geer & Quartararo 1976: mean orgasm duration 16.7 s (range 7.5–25 s).
    // Levin & Wylie 2016 (J Sex Med): on arousal, low-amplitude VPAs convert
    // to high-amplitude VPAs; a 1-min arousal already shifts the measure.
    durationMeanS: { value: 16.7, source: SOURCE_TAGS.CITED, note: 'Geer & Quartararo 1976: mean orgasm duration 16.7 s, range 7.5–25 s (n=7).' },
    durationRangeS: { value: [7.5, 25], source: SOURCE_TAGS.CITED, note: 'Geer & Quartararo 1976.' },
    contractionIntervalS: { value: 0.8, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Classic 0.8 s interval NOT re-fetched as a cited value in this round; design default, labelled.' },
    synchronizedLumens: { value: true, source: SOURCE_TAGS.CITED, note: 'Bohlen 1982: anal and vaginal contraction waveforms synchronized, same count.' },
    amplitudeEnvelope: { value: 'rise-then-fall', source: SOURCE_TAGS.CITED, note: 'Bohlen 1982: amplitudes low at onset, increase through first half, then decrease.' },
    interpretation: 'PHYSICAL-ONLY — contraction train is a physical sign, never desire/consent (Chivers 2010, r~0.26).',
  },
  cough: {
    afferent: 'Airway irritant receptors -> vagal afferents -> NTS',
    efferent: 'Forced expiration + transient anal-sphincter pressure rise',
    analPressureMmHg: { value: 54, source: SOURCE_TAGS.CITED, note: 'Carrington HRAM normals via BSG template: cough anal pressure 54 mmHg, rectal 38 mmHg (anal > rectal).' },
    rectalPressureMmHg: { value: 38, source: SOURCE_TAGS.CITED, note: 'Same source.' },
    latencyS: { value: null, source: 'NOT-VERIFIED', note: 'Cough latency not found (C-75 NOT-RANKED); left null.' },
  },
  sexFlush: {
    afferent: 'Sexual arousal -> sympathetic + parasympathetic vasodilation',
    efferent: 'Cutaneous vasodilation (chest/face "sex flush")',
    flowMultiplier: { value: 1.5, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design value; no citable sex-flush flow number fetched.' },
    onsetS: { value: 10.0, source: SOURCE_TAGS.DESIGN_PARAMETER, note: 'Design value.' },
  },
});

// ---------------------------------------------------------------------------
// Generic reflex-arc FSM: IDLE -> AFFERENT -> CENTRAL -> EFFERENT ->
// REFRACTORY -> IDLE. step(dt) advances time; trigger() starts an arc.
// Vagal tone scales thresholds: gain > 1 lowers the stimulus needed.
// ---------------------------------------------------------------------------
export const ARC_STATES = Object.freeze([
  'IDLE', 'AFFERENT', 'CENTRAL', 'EFFERENT', 'REFRACTORY',
]);

export class ReflexArc {
  constructor(name, vagusHub = null) {
    if (!REFLEX_TABLE[name]) throw new Error(`ReflexArc: unknown reflex "${name}"`);
    this.name = name;
    this.table = REFLEX_TABLE[name];
    this.vagus = vagusHub instanceof VagusHub ? vagusHub : new VagusHub();
    this.state = 'IDLE';
    this.t = 0; // time in current state (s)
    this.stimulus = 0; // 0..1 stimulus strength that triggered the arc
    this.events = []; // { time, state, note } log for the demo trace
    this.elapsed = 0;
  }

  // Stimulus threshold after vagal gain. DESIGN-PARAMETER base thresholds:
  // no citable per-reflex stimulus thresholds exist; 0.5 is the neutral base.
  threshold() {
    const gain = this.vagus.thresholdGain().gain;
    return 0.5 / gain;
  }

  trigger(stimulus01) {
    if (this.state !== 'IDLE') return false;
    if (typeof stimulus01 !== 'number' || stimulus01 < 0 || stimulus01 > 1) {
      throw new Error('trigger: stimulus must be in [0, 1]');
    }
    if (stimulus01 < this.threshold()) return false;
    this.stimulus = stimulus01;
    this._enter('AFFERENT');
    return true;
  }

  _enter(state) {
    this.state = state;
    this.t = 0;
    this.events.push({ time: this.elapsed, state, stimulus: this.stimulus });
  }

  // Phase durations for this arc, in seconds (design values where un-cited).
  _phaseDurations() {
    const d = {
      AFFERENT: this.table.latencyS?.value ?? 0.25,
      CENTRAL: 0.1,
      EFFERENT: this.table.durationS?.value
        ?? this.table.pharyngealS?.value
        ?? this.table.durationMeanS?.value
        ?? 1.0,
      REFRACTORY: this.table.refractoryS?.value ?? 1.0,
    };
    return d;
  }

  step(dt) {
    if (typeof dt !== 'number' || dt <= 0) throw new Error('step: dt must be positive (s)');
    this.elapsed += dt;
    if (this.state === 'IDLE') return this.state;
    this.t += dt;
    const d = this._phaseDurations();
    const order = ['AFFERENT', 'CENTRAL', 'EFFERENT', 'REFRACTORY'];
    const i = order.indexOf(this.state);
    if (i >= 0 && this.t >= d[this.state]) {
      if (i === order.length - 1) {
        this.stimulus = 0;
        this._enter('IDLE');
      } else {
        this._enter(order[i + 1]);
      }
    }
    return this.state;
  }

  // Run the arc to completion from a trigger, at fixed dt. Returns the trace.
  runToCompletion(stimulus01, dt = 0.05, maxS = 120) {
    if (!this.trigger(stimulus01)) return { triggered: false, trace: this.events };
    let guard = 0;
    while (this.state !== 'IDLE' && guard * dt < maxS) {
      this.step(dt);
      guard++;
    }
    return { triggered: true, trace: this.events, elapsedS: this.elapsed };
  }

  snapshot() {
    return { reflex: this.name, state: this.state, tInStateS: this.t, stimulus: this.stimulus };
  }
}

// ---------------------------------------------------------------------------
// Orgasm contraction train (Bohlen 1982 envelope). Pure physical parameters.
// count: number of regular contractions; intervalS: spacing (design default
// 0.8 s — see table note). Amplitudes follow the CITED rise-then-fall
// envelope: low at onset, peak near the middle, falling after.
// ---------------------------------------------------------------------------
export function orgasmContractionTrain({ count = 10, intervalS = REFLEX_TABLE.orgasm.contractionIntervalS.value, peakAmplitude = 1.0 } = {}) {
  if (!Number.isInteger(count) || count < 1) throw new Error('orgasmContractionTrain: count must be a positive integer');
  if (typeof intervalS !== 'number' || intervalS <= 0) throw new Error('orgasmContractionTrain: intervalS must be positive');
  const train = [];
  for (let i = 0; i < count; i++) {
    // Rise through the first half, fall after (Bohlen 1982, CITED envelope).
    const phase = count === 1 ? 0.5 : i / (count - 1);
    const envelope = phase <= 0.5 ? 0.4 + 1.2 * phase : 1.0 - 1.2 * (phase - 0.5);
    train.push({
      index: i,
      onsetS: i * intervalS,
      amplitude: Math.max(0.1, peakAmplitude * envelope),
      // Anal and vaginal lumens fire together, same count (Bohlen 1982, CITED).
      lumens: ['anal', 'vaginal'],
    });
  }
  return {
    train,
    durationS: (count - 1) * intervalS,
    durationMeanCitedS: REFLEX_TABLE.orgasm.durationMeanS.value,
    durationRangeCitedS: REFLEX_TABLE.orgasm.durationRangeS.value,
    interpretation: REFLEX_TABLE.orgasm.interpretation,
  };
}

// Registry: every arc the finding names.
export const REFLEX_NAMES = Object.freeze(Object.keys(REFLEX_TABLE));

export function createAllArcs(vagusHub = null) {
  const hub = vagusHub instanceof VagusHub ? vagusHub : new VagusHub();
  const arcs = {};
  for (const name of REFLEX_NAMES) arcs[name] = new ReflexArc(name, hub);
  return arcs;
}

export default ReflexArc;
