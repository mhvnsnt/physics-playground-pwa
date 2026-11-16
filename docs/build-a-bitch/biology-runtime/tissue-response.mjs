// tissue-response.mjs — TISSUE-RESPONSE layer (Module 2): bruising + petechiae
// Build-A-Bitch biology stack, Physique Lab.
//
// BRUISING SCIENCE, HONESTLY: forensic research is unambiguous that bruise
// colour CANNOT be aged like a clock. Langlois & Gresham (369 bruises): the
// only definite rule is yellow ⇒ older than 18 h. Maguire systematic review:
// clinicians are <40% accurate ageing bruises to 24 h and colour-based ageing
// "has no scientific basis" as a deterministic chart. This module therefore
// implements a STOCHASTIC state machine — haemoglobin breakdown products as
// probabilistic branches with ±50% timing randomisation — and encodes the
// yellow rule as the single hard constraint. Any deterministic
// colour-by-age table would be pseudoscience and is deliberately absent.
//
// Machine structure (per living-organ-reactivity research 2026-11-09):
// haemosiderin (brown) is a PARALLEL branch, not the end of a sequence —
// green (biliverdin), yellow (bilirubin) and brown (haemosiderin) can
// co-occur. Deep bruises may surface 1–2 days late or never; on dark skin
// early phases are invisible and tenderness precedes visibility.
// Repeat-impact dose-response is UNMEASURED: cumulative load is modelled as
// plain superposition of active bruises (no invented multiplier).

// Seeded RNG (mulberry32) — tests and replays must be deterministic.
export function makeRng(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const BRUISE_CONSTANTS = {
  // Capillary failure pressure ~85 kPa is an FE-MODEL ESTIMATE only (no
  // in-vivo threshold exists) — severity scaling anchor, flagged.
  capillaryFailureKpa: 85, capillaryFailureStatus: 'MODEL-ESTIMATE (FE), no in-vivo threshold',
  timingJitter: 0.5,               // ±50% randomisation on every transition
  yellowMinAgeH: 18,               // HARD RULE (Langlois & Gresham): yellow ⇒ >18 h
  clearDays: [14, 21],             // typical full resolution window
  deepSurfaceDelayDays: [1, 2],    // deep bruises surface late or never
  phases: {
    // nominal onset windows (hours), each jittered ±50% per bruise
    red:        { fromH: 0,   toH: 12 },   // fresh haemoglobin, hours
    bluePurple: { fromH: 6,   toH: 72 },   // deoxyhaemoglobin, hours–days
    green:      { fromH: 96,  toH: 192 },  // biliverdin branch, days (~4–8 d)
    yellow:     { fromH: 120, toH: 288 },  // bilirubin branch, days (~5–12 d); never < 18 h (hard rule dominates)
    brown:      { fromH: 120, toH: 336 },  // haemosiderin — PARALLEL branch, may co-occur with green/yellow
  },
  tendernessPeakH: [24, 48], // PROVISIONAL-RESEARCH (clinical course, not a measured curve)
};

// Visibility by skin tone: early red/blue phases do not read on dark skin;
// tenderness precedes any visible sign. Encoded as per-phase visibility.
const PHASE_VISIBILITY = {
  // [light, medium, dark] skin visibility 0..1 per phase
  red: [0.9, 0.6, 0.15], bluePurple: [0.95, 0.75, 0.3],
  green: [0.8, 0.6, 0.35], yellow: [0.85, 0.6, 0.3], brown: [0.7, 0.6, 0.45],
};
const SKIN_INDEX = { light: 0, medium: 1, dark: 2 };

/**
 * Create a bruise from an impact event.
 * impact: { forceN, areaCm2, site, depthClass: 'superficial'|'deep',
 *           tissue: { fatThicknessMm, bruisePropensity01, skinTone } }
 * Fat damps effective pressure (thicker fat, deeper vessels — direction
 * supported, coefficient PROVISIONAL-RESEARCH).
 */
export function createBruise(impact, rng = Math.random) {
  const area = Math.max(0.5, impact.areaCm2 || 10);
  const pressureKpa = (impact.forceN || 0) / area * 10; // N/cm² → kPa
  const fat = impact.tissue?.fatThicknessMm ?? 10;
  const fatDamping = 1 / (1 + fat / 25); // PROVISIONAL-RESEARCH coefficient
  const effectiveKpa = pressureKpa * fatDamping;
  const propensity = impact.tissue?.bruisePropensity01 ?? 0.5;
  const severity01 = Math.min(1, (effectiveKpa / BRUISE_CONSTANTS.capillaryFailureKpa) * (0.6 + 0.8 * propensity));
  const jitter = () => 1 + (rng() * 2 - 1) * BRUISE_CONSTANTS.timingJitter;
  const windows = {};
  for (const [name, w] of Object.entries(BRUISE_CONSTANTS.phases)) {
    let fromH = w.fromH * jitter();
    if (name === 'yellow') fromH = Math.max(fromH, BRUISE_CONSTANTS.yellowMinAgeH + rng() * 24);
    windows[name] = { fromH, toH: Math.max(fromH + 6, w.toH * jitter()) };
  }
  const clearH = Math.min(22 * 24, (BRUISE_CONSTANTS.clearDays[0] + rng() * (BRUISE_CONSTANTS.clearDays[1] - BRUISE_CONSTANTS.clearDays[0])) * 24 * (0.8 + 0.35 * severity01));
  const deep = impact.depthClass === 'deep';
  const surfaceDelayH = deep ? (BRUISE_CONSTANTS.deepSurfaceDelayDays[0] + rng() * 1) * 24 : 0;
  const neverSurfaces = deep && rng() < 0.2; // deep bruises may never surface
  return {
    kind: 'bruise', site: impact.site, bornAtH: 0, ageH: 0,
    pressureKpa, effectiveKpa, severity01, windows, clearH,
    surfaceDelayH, neverSurfaces,
    skinTone: impact.tissue?.skinTone ?? 'medium',
    tendernessPeakH: BRUISE_CONSTANTS.tendernessPeakH[0] + rng() * (BRUISE_CONSTANTS.tendernessPeakH[1] - BRUISE_CONSTANTS.tendernessPeakH[0]),
  };
}

/** Bruise state at its current age — call after advancing ageH (hours). */
export function bruiseState(b) {
  const age = b.ageH;
  const surfaced = !b.neverSurfaces && age >= b.surfaceDelayH;
  const activePhases = [];
  if (surfaced && age < b.clearH) {
    for (const [name, w] of Object.entries(b.windows)) {
      if (age >= w.fromH && age <= w.toH) activePhases.push(name);
    }
    if (activePhases.length === 0 && age > 0) activePhases.push('bluePurple'); // between windows, the base tone persists
  }
  const si = SKIN_INDEX[b.skinTone] ?? 1;
  let visibility01 = 0;
  for (const p of activePhases) visibility01 = Math.max(visibility01, (PHASE_VISIBILITY[p]?.[si] ?? 0.5) * b.severity01);
  // Tenderness: rises to peak, then decays toward clear — present BEFORE
  // visibility on dark skin / pre-surfacing deep bruises.
  const tp = b.tendernessPeakH;
  const tenderness01 = age >= b.clearH ? 0
    : age <= tp ? b.severity01 * (0.3 + 0.7 * (age / tp))
    : b.severity01 * Math.max(0, 1 - (age - tp) / (b.clearH - tp));
  return {
    ageH: age, activePhases, surfaced, visibility01,
    tenderness01, resolved: age >= b.clearH,
  };
}

export function advanceBruise(b, dtH) { b.ageH += dtH; return bruiseState(b); }

/**
 * Cumulative load at a site = SUPERPOSITION of active bruises.
 * Repeat-impact dose-response is UNMEASURED — no synergy multiplier is
 * invented; overlapping bruises simply add visible/tender load and the
 * newest restarts its own stochastic clock.
 */
export function siteLoad(bruises) {
  let vis = 0, tend = 0, active = 0;
  for (const b of bruises) {
    const s = bruiseState(b);
    if (!s.resolved) { active += 1; vis = Math.max(vis, s.visibility01); tend += s.tenderness01; }
  }
  return { activeBruises: active, visibility01: vis, tenderness01: Math.min(1.5, tend) };
}

// ---------------------------------------------------------------------------
// PETECHIAE — the negative-pressure sibling of bruising: suction ruptures
// mucosal capillaries (palatal/mucosal petechiae are a documented dental /
// ENT finding under negative pressure). Own mechanism (negative, not impact
// pressure) and own evolution timeline: appear within hours, red→purple,
// resolve ~7–14 days. Suction threshold is PROVISIONAL-RESEARCH (the
// soft-tissue deformation research refines it); resolution window from
// case literature (palatal lesions resolving ~1–2 weeks).
// ---------------------------------------------------------------------------
export const PETECHIAE_CONSTANTS = {
  // GATE (verified clinical, soft-tissue deformation research 2026-11-09):
  // palatal petechiae mechanism = forceful distal CONTACT + negative
  // pressure → submucosal rupture. Adult oral suction measures only
  // −31…−90 mmHg (straw tasks) — below skin-bruising doses — so suction
  // ALONE never triggers in this model; contact is required. (The
  // −197 mmHg figure is INFANT breastfeeding data — never transferred.)
  adultOralSuctionMmHg: [31, 90], // MEASURED range, straw tasks
  appearAtH: 48,                  // lesion appears ~2 days post-event (case series)
  peakDays: [2, 5],               // peak visibility days 2–5
  resolveDays: [5, 7],            // resolves <7 days typical; ≤2 weeks in the 10-case series
  resolveMaxDays: 14,
  lesionNote: 'round disc ~3 cm, clear centre, soft palate (case series)',
  // Skin suction analogue (cupping literature, LABELLED ANALOGUE — hickey
  // dose-response has NO measured studies): −300 mmHg × 5 min produces
  // petechiae/ecchymosis; ~−600 mmHg ≥10 min marks for weeks; suction
  // blister (epidermal separation) median −210 mmHg × 75 min.
  skinSuctionAnalogue: { petechiaeMmHg: -300, petechiaeMin: 5, weeksMarkMmHg: -600, weeksMarkMin: 10, blisterMmHg: -210, blisterMin: 75, status: 'ANALOGUE (cupping), hickey dose-response NO-DATA' },
};

export function createPetechiae({ site = 'palate', negativePressureMmHg = 0, contact01 = 0, durationS = 0 } = {}, rng = Math.random) {
  // Suction without forceful contact produces NOTHING in this model.
  const contactGate = contact01 >= 0.5;
  const suctionDepth = Math.min(1, Math.abs(negativePressureMmHg) / PETECHIAE_CONSTANTS.adultOralSuctionMmHg[1]);
  const severity01 = contactGate ? Math.min(1, (0.35 + 0.65 * suctionDepth) * contact01 * Math.min(1, durationS / 20 + 0.4)) : 0;
  const clearH = (PETECHIAE_CONSTANTS.resolveDays[0] + rng() * (PETECHIAE_CONSTANTS.resolveDays[1] - PETECHIAE_CONSTANTS.resolveDays[0])) * 24;
  return { kind: 'petechiae', site, ageH: 0, severity01, clearH, gateStatus: 'MEASURED mechanism (contact + negative pressure); dose curve PROVISIONAL-RESEARCH' };
}

export function petechiaeState(p) {
  const age = p.ageH;
  // Appears ~2 days post-event, peaks days 2–5, then fades to clear.
  const appeared = age >= PETECHIAE_CONSTANTS.appearAtH;
  const present = p.severity01 > 0.05 && appeared && age < p.clearH;
  const colour = 'red-purple'; // mucosal marks skip the skin green/yellow stages
  const peakMidH = ((PETECHIAE_CONSTANTS.peakDays[0] + PETECHIAE_CONSTANTS.peakDays[1]) / 2) * 24;
  const envelope = !present ? 0 : age <= peakMidH
    ? 0.6 + 0.4 * ((age - PETECHIAE_CONSTANTS.appearAtH) / Math.max(1, peakMidH - PETECHIAE_CONSTANTS.appearAtH))
    : Math.max(0, 1 - (age - peakMidH) / Math.max(1, p.clearH - peakMidH));
  return { ageH: age, present, appeared, colour, intensity01: p.severity01 * envelope, resolved: age >= p.clearH };
}

export function advancePetechiae(p, dtH) { p.ageH += dtH; return petechiaeState(p); }
