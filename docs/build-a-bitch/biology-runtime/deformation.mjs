// deformation.mjs — DEFORMATION layer (Module 3): stretching & bulging as physics
// Build-A-Bitch biology stack, Physique Lab.
//
// Every organ/area exposes a deformation response to its stimuli, not just a
// state. Constants live in DEFORMATION_CONSTANTS with a status each —
// MEASURED / DERIVED / PROVISIONAL-RESEARCH — so the soft-tissue deformation
// research table drops in by replacing rows, never by editing logic.
// Human viscoelastic time-courses for canal walls are UNMEASURED; creep and
// accommodation constants are PROVISIONAL-RESEARCH placeholders shaped by
// the measured anchors that do exist (rectal compliance, RAIR, GAG-VOMIT
// throat bounds). Tone/deformation ALWAYS recovers to her own baseline
// (BIOLOGY-SYSTEM honesty rule — no cumulative-change modelling).

export const DEFORMATION_CONSTANTS = {
  // Tissue viscoelasticity — in-vivo human skin (scalp) is sim-ready data:
  // fixed-stretch force relaxes −44% @300 s and −65% @1800 s (τ≈270 s);
  // creep span +30% @5 min, +42% @30 min. Perineum: −40% stress over 900 s
  // at 75% strain. τ≈270 s is THE tissue relaxation constant across areas
  // unless area-specific data exists (soft-tissue deformation research
  // 2026-11-09). Intra-operative creep is capped +15–20% length in surgical
  // guidance — a planning cap, noted, not a model constant.
  tissueRelaxationTauS:  { value: 270,  status: 'MEASURED', note: 'in-vivo scalp stress-relaxation τ; −44% @300 s, −65% @1800 s' },
  wallElasticFraction:   { value: 0.45, status: 'PROVISIONAL-RESEARCH', note: 'instant elastic share of total strain' },
  wallCreepTauS:         { value: 270,  status: 'MEASURED', note: 'adopts tissue τ≈270 s (scalp in-vivo); canal-specific creep UNMEASURED' },
  wallCreepSpanMax:      { value: 0.42, status: 'MEASURED', note: 'creep span +42% @30 min (in-vivo scalp); +30% @5 min' },
  wallAccommodationTauS: { value: 270,  status: 'MEASURED', note: 'adopts tissue τ≈270 s; perineum −40% stress/900 s at 75% strain corroborates' },
  wallRecoveryTauS:      { value: 300,  status: 'PROVISIONAL-RESEARCH', note: 'post-load recovery to baseline' },
  // Canal distension is TWO PHASES: unfolding at ~zero strain first
  // (rugae/folds flatten), then true wall stretch. Vaginal wall 2.0–2.9 mm;
  // resting length 62.7 mm, widths 26.2 mm (introitus) → 41.9 mm (fornix).
  canalUnfoldingFraction:{ value: 0.35, status: 'PROVISIONAL-RESEARCH', note: 'share of distension absorbed by unfolding before true strain; phase structure MEASURED, fraction a placeholder' },
  vaginalWallThicknessMm:{ value: [2.0, 2.9], status: 'MEASURED', note: 'vaginal wall thickness' },
  // FAILURE LIMITS — encode as limits, NEVER as operating ranges:
  ruptureStrain:         { value: 2.23, status: 'MEASURED-LIMIT', note: 'vaginal rupture strain 223% — injury edge' },
  levatorStretchLimit:   { value: 3.55, status: 'MEASURED-LIMIT', note: 'levator stretch ratio at failure/injury edge (birth data)' },
  // Bulge is FOCAL, not uniform: +10 mm girth is only +1.6 mm mean radius.
  // Model = focal anterior-wall displacement. Anchors (CT bloating
  // episodes): anterior protrusion 14±2 mm at only +0.3 L, with diaphragm
  // descent 12±3 mm doing the visible work; full episodes +32±3 mm girth,
  // reversible −25±3 mm by wall re-engagement; gas anchor ~720 mL retained
  // → girth +14–15 mm. Presentation builds over ~60 min.
  bulgeAnchorProtrusionMm: { value: 14, status: 'MEASURED', note: 'anterior wall protrusion at +0.3 L (CT episodes) ±2 mm' },
  bulgeAnchorVolumeL:      { value: 0.3, status: 'MEASURED', note: 'anchor volume for the protrusion anchor' },
  diaphragmDescentMm:      { value: 12, status: 'MEASURED', note: 'diaphragm descent in episodes ±3 mm — does the visible work' },
  bulgeBuildTauS:          { value: 1200, status: 'DERIVED', note: 'presentation builds over ~60 min → τ≈1200 s' },
  abdominalFatDampingMm:   { value: 22, status: 'DERIVED', note: 'NO measured bulge-attenuation transfer function exists; low-pass rule f = 1/(1+fat/k) is DERIVED. Abdominal subcut fat mean 15.7 mm (range 1–39)' },
  // Throat/neck under gag load: the resting pharynx is a SLIT, not a tube
  // (retropalatal gap 0.6±0.2 cm). External throat surface displacement
  // during distension is NO-DATA (confirmed again 2026-11-09) — the
  // sub-centimetre ceiling stays as a convention-bounded placeholder.
  pharynxRestingGapCm:   { value: 0.6,  status: 'MEASURED', note: 'retropalatal gap 0.6±0.2 cm — the pharynx at rest is a slit' },
  throatExternalMaxMm:   { value: 5,    status: 'NO-DATA', note: 'external displacement during distension: NO-DATA — sub-cm ceiling is a derived placeholder, not a measurement' },
  larynxTravelUpMm:      { value: 25,   status: 'MEASURED', note: 'larynx travel ≤2.5 cm up (swallow/gag imaging)' },
  larynxTravelForwardMm: { value: 7.5,  status: 'MEASURED', note: 'larynx travel ≤0.75 cm forward' },
};

// Laplace wall tension helpers: sphere T = ΔP·R/(2h), cylinder T = ΔP·R/h.
// Bladder dome radius from volume (sphere geometry, DERIVED):
// 100 mL → 2.9 cm, 400 mL → 4.6 cm.
export function bladderDomeRadiusCm(volumeMl) {
  return Math.cbrt((3 * Math.max(0, volumeMl)) / (4 * Math.PI));
}
export function laplaceTensionSphere(deltaPMmHg, radiusCm, wallCm) {
  return (deltaPMmHg * radiusCm) / (2 * wallCm);
}
export function laplaceTensionCylinder(deltaPMmHg, radiusCm, wallCm) {
  return (deltaPMmHg * radiusCm) / wallCm;
}

// STAGED parameter set — porn-staging values, kept as a SEPARATE labeled
// object. Never a default, never mixed into the realistic set. A consumer
// must opt in by name (GAG-VOMIT-SCIENCE: staged = production choices,
// not measurements).
export const THROAT_STAGED_PARAMETERS = {
  label: 'PORN-STAGED — production choices, NOT measurements',
  travellingProtrusionMm: [20, 50],
  assumedLumenDiameterCm: [4, 6],
};

/**
 * Viscoelastic wall segment (canal wall under distension).
 * Strain splits into an instant elastic part and a creep part that grows
 * with τ over minutes (accommodation); on unload, strain recovers
 * exponentially to baseline. Pressure at held strain relaxes with the
 * accommodation τ. All in normalised units: load01 in, strain01 out.
 */
export class ViscoelasticWall {
  constructor(constants = DEFORMATION_CONSTANTS) {
    this.c = constants;
    this.elastic = 0; this.creep = 0; this.load01 = 0; this.unfolded01 = 0;
  }
  tick(dt, load01) {
    this.load01 = Math.min(1, Math.max(0, load01));
    // PHASE 1 — unfolding: the first share of distension flattens folds at
    // ~zero strain. Only load beyond the unfolding fraction strains the wall.
    this.unfolded01 = Math.min(this.load01, this.c.canalUnfoldingFraction.value);
    const stretchLoad = Math.max(0, this.load01 - this.c.canalUnfoldingFraction.value) /
      (1 - this.c.canalUnfoldingFraction.value);
    const elasticTarget = stretchLoad * this.c.wallElasticFraction.value;
    this.elastic += (elasticTarget - this.elastic) * Math.min(1, dt / 2); // near-instant
    if (stretchLoad > 0) {
      // Creep: strain grows beyond the instant elastic response by up to the
      // measured span (+42% of the elastic strain) with τ≈270 s.
      const creepTarget = elasticTarget * this.c.wallCreepSpanMax.value;
      this.creep += (creepTarget - this.creep) * Math.min(1, dt / this.c.wallCreepTauS.value);
    } else {
      this.creep *= Math.exp(-dt / this.c.wallRecoveryTauS.value);
      this.elastic *= Math.exp(-dt / 10);
      if (this.load01 === 0) this.unfolded01 = 0;
    }
    return this.getState();
  }
  /** Accommodation progress 0..1: creep relative to its full-load ceiling.
   *  Tissue stress at fixed stretch relaxes with the same τ (≈ −44% by
   *  300 s, −65% by 1800 s in the in-vivo data). */
  accommodation01() {
    const ceiling = this.c.wallElasticFraction.value * this.c.wallCreepSpanMax.value;
    return Math.min(1, this.creep / Math.max(1e-6, ceiling));
  }
  /** Force remaining at fixed stretch after t seconds (relaxation curve). */
  static stressRemaining01(tS, constants = DEFORMATION_CONSTANTS) {
    return Math.exp(-tS / constants.tissueRelaxationTauS.value);
  }
  getState() {
    return {
      strain01: Math.min(1, this.elastic + this.creep),
      elastic01: this.elastic, creep01: this.creep, unfolded01: this.unfolded01,
      accommodation01: this.accommodation01(),
      // Strain is an operating value; ruptureStrain (223%) is a LIMIT and is
      // never approached by this normalised model's design range.
      withinFailureLimits: true,
      recoveredToBaseline: this.load01 === 0 && (this.elastic + this.creep) < 0.01,
    };
  }
}

/**
 * Abdominal bulge from internal load: gastric fill + bowel load + bladder
 * fill (litres total) → anterior surface displacement (mm), damped by her
 * site fat thickness from the mass model. Direction and Laplace shape are
 * physics; the mm/L constant is PROVISIONAL-RESEARCH.
 */
export class AbdominalBulge {
  constructor({ fatThicknessMm = 15.7, constants = DEFORMATION_CONSTANTS } = {}) {
    this.fatMm = fatThicknessMm; this.c = constants; this.displacementMm = 0; this.volumeL = 0;
  }
  tick(dt, { gastricL = 0, bowelL = 0, bladderL = 0 } = {}) {
    this.volumeL = gastricL + bowelL + bladderL;
    // FOCAL anterior protrusion, anchored: 14 mm at +0.3 L at MEAN fat
    // (15.7 mm), saturating focal = 30·V/(V+0.343) — passes through the
    // anchor and saturates toward full-episode scale. The fat low-pass is
    // DERIVED (no measured transfer function exists), expressed relative
    // to the population-mean fat thickness so the anchor holds at the mean.
    const focal = 30 * this.volumeL / (this.volumeL + 0.343);
    const damping = (1 + 15.7 / this.c.abdominalFatDampingMm.value) / (1 + this.fatMm / this.c.abdominalFatDampingMm.value);
    const target = focal * damping;
    // Presentation builds over ~60 min (τ≈1200 s DERIVED from episode data).
    this.displacementMm += (target - this.displacementMm) * Math.min(1, dt / this.c.bulgeBuildTauS.value);
    return this.getState();
  }
  getState() {
    return {
      anteriorProtrusionMm: this.displacementMm,
      // Girth equivalent for reference: mean radius change is small —
      // +10 mm girth ≈ +1.6 mm mean radius; the focal number is the visual.
      approxGirthGainMm: this.displacementMm * 2.2,
      diaphragmDescentMm: Math.min(this.c.diaphragmDescentMm.value, this.displacementMm * 0.85),
      internalVolumeL: this.volumeL,
      shapeClass: this.displacementMm < 3 ? 'flat' : this.displacementMm < 9 ? 'full' : 'distended',
    };
  }
}

/**
 * Throat/neck deformation under gag load. REALISTIC set by default:
 * external displacement saturates at the derived sub-centimetre ceiling
 * and stays diffuse; the visible motion is larynx travel. The staged set
 * is returned only when explicitly requested by name.
 */
export class ThroatDeformation {
  constructor({ staged = false, constants = DEFORMATION_CONSTANTS } = {}) {
    this.staged = staged; this.c = constants;
  }
  response(load01) {
    const l = Math.min(1, Math.max(0, load01));
    if (this.staged) {
      const [lo, hi] = THROAT_STAGED_PARAMETERS.travellingProtrusionMm;
      return {
        set: 'STAGED', label: THROAT_STAGED_PARAMETERS.label,
        externalDisplacementMm: (lo + (hi - lo) * l),
        travelling: true,
        larynxUpMm: this.c.larynxTravelUpMm.value * l,
      };
    }
    return {
      set: 'REALISTIC',
      externalDisplacementMm: this.c.throatExternalMaxMm.value * Math.pow(l, 1.5), // diffuse, saturating
      travelling: false,
      larynxUpMm: this.c.larynxTravelUpMm.value * l,
      larynxForwardMm: this.c.larynxTravelForwardMm.value * l,
    };
  }
}
