// sphincter_state_machine.mjs — W20 clinical runtime: generic sphincter FSM.
// Finding C-73. Original code, written for this repo (no vendored source).
//
// One state machine drives every sphincter in the model (internal/external
// anal sphincter, LES, UES, bladder neck) from a pressure config. Config
// defaults are CITED Carrington HRAM normals; a second preset carries the
// Sharma portable-manometry numbers with its manometry-system tag — the two
// systems are DIFFERENT GENERATIONS (finding C-74) and must never be mixed
// without the tag.
//
// CITED defaults (Carrington et al. 2014, Neurogastroenterol Motil 26:625–
// 635, 115 healthy volunteers, HRAM; via the BSG London-Classification
// template which cites "Normal values according to Carrington et al, NGM 2014"):
//   mean resting pressure 45 mmHg (range 33–101)
//   incremental squeeze pressure 118 mmHg (range 45–315)
//   anal canal length 3.6 cm (range 2.3–4.9)
//   cough: anal 54 mmHg, rectal 38 mmHg (anal > rectal)
//   push: max rectal pressure 41 mmHg (>18), anal decrease 22 mmHg (>0)
//
// Sharma preset (Sharma et al. 2021, Neurogastroenterol Motil 33:e14067,
// portable Mcompass manometry — DIFFERENT manometry generation):
//   female <50 y resting range 58–90 mmHg (per finding C-74; the exact
//   Sharma table values were not re-fetched as numbers in this round —
//   the preset is sourced FROM THE FINDING and tagged as such, with the
//   manometrySystem tag mandatory on every reading).
//
// NOT CITED / NOT VERIFIED — left null or DESIGN-PARAMETER, never defaulted:
//   - diameter-vs-pressure aperture curve ("butthole opens" visual has no
//     citable curve — C-65 open sub-gap). apertureMm() is a DESIGN-PARAMETER
//     linear map, labelled at the call site.
//   - sex-stratified RAIR latency (C-65 open sub-gap).
//   - flatus volume/velocity (C-75 NOT-RANKED).
//
// CONCORDANCE RULE (standing): physical parameters only.

export const SOURCE_TAGS = Object.freeze({
  CITED: 'CITED',
  DESIGN_PARAMETER: 'DESIGN-PARAMETER',
  FROM_FINDING: 'FROM-FINDING-C-74',
});

export const SPHINCTER_STATES = Object.freeze([
  'TONIC_CLOSED', 'RELAXING', 'OPEN', 'SQUEEZING', 'REFRACTORY',
]);

// Carrington 2014 HRAM defaults (CITED, see header).
export const CARRINGTON_HRAM = Object.freeze({
  manometrySystem: 'HRAM (Carrington 2014, NGM 26:625-635)',
  restingPressureMmHg: { mean: 45, range: [33, 101] },
  squeezeIncrementMmHg: { mean: 118, range: [45, 315] },
  canalLengthCm: { mean: 3.6, range: [2.3, 4.9] },
  coughAnalMmHg: 54,
  coughRectalMmHg: 38,
  pushMaxRectalMmHg: 41,
  pushAnalDecreaseMmHg: 22,
  source: SOURCE_TAGS.CITED,
});

// Sharma 2021 portable-manometry preset (FROM-FINDING-C-74 — see header).
// Do NOT mix with Carrington numbers without carrying the system tag.
export const SHARMA_PORTABLE_FEMALE_UNDER_50 = Object.freeze({
  manometrySystem: 'portable Mcompass (Sharma 2021, NGM 33:e14067)',
  restingPressureMmHg: { range: [58, 90] },
  source: SOURCE_TAGS.FROM_FINDING,
  note: 'Female <50 y resting range per finding C-74; different manometry generation from Carrington HRAM.',
});

// Deshmukh 2022 HRAM medians (CITED) — a second HRAM anchor for push.
// Female: resting 94 (48–117), max squeeze 147 (83–259), rectal push 54,
// anal push 63; male: resting 88 (33–132), max squeeze 165 (90–377),
// rectal push 70, anal push 82.
export const DESHMUKH_HRAM_2022 = Object.freeze({
  manometrySystem: 'HRAM water-perfused 20-channel (Deshmukh 2022, JNM 28:401-408)',
  female: Object.freeze({ restingMedian: 94, restingRange: [48, 117], maxSqueezeMedian: 147, maxSqueezeRange: [83, 259], rectalPushMedian: 54, analPushMedian: 63 }),
  male: Object.freeze({ restingMedian: 88, restingRange: [33, 132], maxSqueezeMedian: 165, maxSqueezeRange: [90, 377], rectalPushMedian: 70, analPushMedian: 82 }),
  source: SOURCE_TAGS.CITED,
});

export class SphincterStateMachine {
  constructor(config = {}) {
    const base = config.preset ?? CARRINGTON_HRAM;
    this.manometrySystem = base.manometrySystem;
    this.restingPressureMmHg = config.restingPressureMmHg ?? base.restingPressureMmHg.mean;
    this.squeezeIncrementMmHg = config.squeezeIncrementMmHg ?? base.squeezeIncrementMmHg.mean;
    this.canalLengthCm = config.canalLengthCm ?? base.canalLengthCm.mean;
    // RAIR relaxation fraction: the IAS pressure drop on rectal distension.
    // DESIGN-PARAMETER — no citable RAIR drop fraction was fetched.
    this.rairDropFraction = config.rairDropFraction ?? 0.5;
    this.state = 'TONIC_CLOSED';
    this.pressureMmHg = this.restingPressureMmHg;
    this.apertureMm = 0;
    this.t = 0;
    this.elapsed = 0;
  }

  // Rectoanal inhibitory reflex: rectal volume >= threshold relaxes the IAS.
  // Threshold default: Deshmukh first-sensation volume, females 30 mL (CITED).
  // The pressure DROP FRACTION is DESIGN-PARAMETER (see header).
  rair(rectalVolumeMl, thresholdMl = 30) {
    if (typeof rectalVolumeMl !== 'number' || rectalVolumeMl < 0) {
      throw new Error('rair: rectalVolumeMl must be a non-negative number');
    }
    if (rectalVolumeMl < thresholdMl) return { triggered: false, pressureMmHg: this.pressureMmHg };
    this.state = 'RELAXING';
    this.pressureMmHg = this.restingPressureMmHg * (1 - this.rairDropFraction);
    return {
      triggered: true,
      pressureMmHg: this.pressureMmHg,
      dropFraction: this.rairDropFraction,
      dropFractionSource: SOURCE_TAGS.DESIGN_PARAMETER,
      state: this.state,
    };
  }

  // Voluntary squeeze: pressure = resting + increment (Carrington CITED
  // means). Endurance decay is DESIGN-PARAMETER.
  squeeze(holdS = 0) {
    this.state = 'SQUEEZING';
    const decay = holdS > 0 ? Math.max(0.5, 1 - 0.02 * holdS) : 1; // DESIGN-PARAMETER decay
    this.pressureMmHg = this.restingPressureMmHg + this.squeezeIncrementMmHg * decay;
    return { state: this.state, pressureMmHg: this.pressureMmHg, decaySource: SOURCE_TAGS.DESIGN_PARAMETER };
  }

  // Open the sphincter. Aperture is a DESIGN-PARAMETER linear map because
  // NO citable diameter-vs-pressure curve exists (C-65 open sub-gap).
  // maxApertureMm is a caller-supplied design parameter, default 20 mm.
  open(maxApertureMm = 20) {
    this.state = 'OPEN';
    this.pressureMmHg = 0;
    this.apertureMm = maxApertureMm;
    return {
      state: this.state,
      apertureMm: this.apertureMm,
      apertureSource: SOURCE_TAGS.DESIGN_PARAMETER,
      note: 'No citable diameter-vs-pressure aperture curve exists (C-65); aperture is a design-parameter map, never a measured claim.',
    };
  }

  // Return to tonic closure.
  close() {
    this.state = 'TONIC_CLOSED';
    this.pressureMmHg = this.restingPressureMmHg;
    this.apertureMm = 0;
    return { state: this.state, pressureMmHg: this.pressureMmHg };
  }

  // Push / defecation gradient check (Deshmukh 2022 CITED medians as the
  // reference: female rectal push 54 vs anal push 63 — note anal exceeds
  // rectal at rest push in medians; a positive gradient needs the RAIR
  // relaxation above or a stronger rectal drive).
  gradient(rectalPressureMmHg, analPressureMmHg) {
    return {
      gradientMmHg: rectalPressureMmHg - analPressureMmHg,
      canEvacuate: rectalPressureMmHg > analPressureMmHg,
    };
  }

  step(dt) {
    if (typeof dt !== 'number' || dt <= 0) throw new Error('step: dt must be positive (s)');
    this.elapsed += dt;
    this.t += dt;
    return this.state;
  }

  snapshot() {
    return {
      state: this.state,
      pressureMmHg: this.pressureMmHg,
      apertureMm: this.apertureMm,
      restingPressureMmHg: this.restingPressureMmHg,
      squeezeIncrementMmHg: this.squeezeIncrementMmHg,
      canalLengthCm: this.canalLengthCm,
      manometrySystem: this.manometrySystem,
    };
  }
}

export default SphincterStateMachine;
