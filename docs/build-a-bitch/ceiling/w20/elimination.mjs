// elimination.mjs — W20 clinical runtime: elimination (Levin ladder +
// recto-vesicourethral cross-inhibition). Finding C-73.
// Original code, written for this repo (no vendored source).
//
// Volumes are CITED from Deshmukh et al. 2022 (J Neurogastroenterol Motil
// 28:401–408, DOI 10.5056/jnm21107) and Sharma et al. 2021 (Neurogastroenterol
// Motil 33:e14067). Cross-inhibition GAINS are DESIGN-PARAMETER: the
// mechanism (rectal distension inhibits the detrusor and vice versa) is
// textbook physiology, but no citable gain equation was fetched in the R8
// round — the gains are labelled, tunable, and never quoted as measured.
//
// CONCORDANCE RULE (standing): physical parameters only. Nothing here infers
// desire or consent from a physical sign.

export const SOURCE_TAGS = Object.freeze({
  CITED: 'CITED',
  DESIGN_PARAMETER: 'DESIGN-PARAMETER',
});

// Rectal sensation volumes (mL), Deshmukh et al. JNM 2022, Table 2 —
// medians, healthy Indian volunteers, water-perfused HRAM.
// Female first sensation 30 mL, desire 90 mL, max tolerable 140 mL;
// male 40 / 105 / 160 mL. (Sharma 2021, portable manometry, agrees in kind:
// pressures influenced by age and sex; exact Sharma volumes were not the
// fetched numbers — Deshmukh is the cited table.)
export const RECTAL_VOLUMES_ML = Object.freeze({
  female: Object.freeze({ firstSensation: 30, desireToDefecate: 90, maxTolerable: 140 }),
  male: Object.freeze({ firstSensation: 40, desireToDefecate: 105, maxTolerable: 160 }),
  source: SOURCE_TAGS.CITED,
  citation: 'Deshmukh et al. 2022, J Neurogastroenterol Motil 28:401-408, Table 2 (medians).',
});

// Normal balloon expulsion: <60 s (Sharma et al. 2021, CITED).
export const BALLOON_EXPULSION_NORMAL_S = Object.freeze({
  value: 60,
  source: SOURCE_TAGS.CITED,
  citation: 'Sharma et al. 2021, Neurogastroenterol Motil 33:e14067.',
});

export const LADDER_STAGES = Object.freeze([
  'EMPTY', 'FILLING', 'FIRST_SENSATION', 'URGE', 'MAX_TOLERABLE', 'EVACUATION',
]);

// ---------------------------------------------------------------------------
// Levin ladder (TLP ladder as named in finding C-73).
// NOTE: the finding names it the "Levin TLP ladder"; the expansion of "TLP"
// was NOT verified in this round, so no expansion is asserted anywhere.
// What IS implemented is the staged rectal-volume ladder: stage boundaries
// are the CITED Deshmukh volumes above. The ladder is sex-parameterised
// because the cited volumes differ by sex.
// ---------------------------------------------------------------------------
export class LevinLadder {
  constructor(sex = 'female') {
    if (!RECTAL_VOLUMES_ML[sex]) throw new Error('LevinLadder: sex must be "female" or "male"');
    this.sex = sex;
    this.volumes = RECTAL_VOLUMES_ML[sex];
    this.volumeMl = 0;
    this.stage = 'EMPTY';
    this.evacuatedMl = 0;
  }

  stageFor(volumeMl) {
    const v = this.volumes;
    if (volumeMl <= 0) return 'EMPTY';
    if (volumeMl < v.firstSensation) return 'FILLING';
    if (volumeMl < v.desireToDefecate) return 'FIRST_SENSATION';
    if (volumeMl < v.maxTolerable) return 'URGE';
    return 'MAX_TOLERABLE';
  }

  // Add rectal volume (mL); returns the new stage.
  fill(volumeMl) {
    if (typeof volumeMl !== 'number' || volumeMl < 0) {
      throw new Error('fill: volumeMl must be a non-negative number');
    }
    this.volumeMl += volumeMl;
    this.stage = this.stageFor(this.volumeMl);
    return this.stage;
  }

  // Voluntary evacuation attempt. Succeeds only if the rectoanal gradient
  // permits it: rectal pressure must exceed anal residual pressure.
  // Pressures in mmHg. CITED anchors: rectal pressure during push —
  // females 54 mmHg (Deshmukh 2022); anal pressure during push — females
  // 63 mmHg (Deshmukh 2022). The gradient rule itself is textbook
  // physiology; the caller supplies the live pressures.
  attemptEvacuation(rectalPressureMmHg, analResidualMmHg) {
    if (typeof rectalPressureMmHg !== 'number' || typeof analResidualMmHg !== 'number') {
      throw new Error('attemptEvacuation: pressures must be numbers (mmHg)');
    }
    const gradient = rectalPressureMmHg - analResidualMmHg;
    if (gradient <= 0) {
      return { evacuated: false, gradientMmHg: gradient, reason: 'rectoanal gradient <= 0 — anal pressure exceeds rectal pressure (dyssynergic pattern)' };
    }
    const evacuated = this.volumeMl;
    this.evacuatedMl += evacuated;
    this.volumeMl = 0;
    this.stage = 'EMPTY';
    return { evacuated: true, evacuatedMl: evacuated, gradientMmHg: gradient, reason: 'positive rectoanal gradient' };
  }

  snapshot() {
    return {
      sex: this.sex,
      volumeMl: this.volumeMl,
      stage: this.stage,
      thresholdsMl: { ...this.volumes },
      evacuatedTotalMl: this.evacuatedMl,
    };
  }
}

// ---------------------------------------------------------------------------
// Recto-vesicourethral cross-inhibition.
// Mechanism (textbook): rectal distension inhibits detrusor contraction and
// bladder filling inhibits rectal urge — the two pelvic organs share sacral
// circuitry and inhibit each other. GAINS are DESIGN-PARAMETER (no citable
// gain equation fetched): each organ's drive is multiplied by
// (1 - gain * otherOrganFill01), clamped at >= 0.
// ---------------------------------------------------------------------------
export class RectoVesicalCrossInhibition {
  constructor(options = {}) {
    this.rectalInhibitsBladderGain = options.rectalInhibitsBladderGain ?? 0.6;
    this.bladderInhibitsRectalGain = options.bladderInhibitsRectalGain ?? 0.5;
    this.source = SOURCE_TAGS.DESIGN_PARAMETER;
    this.note = 'Cross-inhibition gains are DESIGN-PARAMETER; mechanism is textbook, no citable gain equation fetched (R8 round).';
  }

  // rectalFill01 / bladderFill01: 0 (empty) .. 1 (max tolerable).
  // Returns the inhibited drives (0..1) for detrusor and rectal urge.
  step(rectalFill01, bladderFill01) {
    for (const [name, v] of [['rectalFill01', rectalFill01], ['bladderFill01', bladderFill01]]) {
      if (typeof v !== 'number' || v < 0 || v > 1) {
        throw new Error(`step: ${name} must be in [0, 1]`);
      }
    }
    const detrusorDrive = Math.max(0, bladderFill01 * (1 - this.rectalInhibitsBladderGain * rectalFill01));
    const rectalUrge = Math.max(0, rectalFill01 * (1 - this.bladderInhibitsRectalGain * bladderFill01));
    return {
      detrusorDrive,
      rectalUrge,
      inhibited: detrusorDrive < bladderFill01 || rectalUrge < rectalFill01,
      gainsSource: this.source,
    };
  }
}

export default LevinLadder;
