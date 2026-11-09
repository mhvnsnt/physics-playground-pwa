/* Physics Playground — LAB: Biology Runtime (body-state engine).
 *
 * WHAT THIS IS FOR (read this first): the working body-state machine
 * from docs/build-a-bitch/BIOLOGY-SYSTEM.md §3 + §7. One instance per
 * character, instantiated FROM her biology-profile/v1 JSON — every
 * capacity, threshold and rate is read from HER profile fields (see
 * deriveLimits / deriveRates). There are no per-character constants
 * in this file and no global capacity constants: population numbers
 * appear only as cited ANCHORS that her fields scale (fluids
 * inventory: ~/workspace/research_notes/bodily-fluids-complete-
 * inventory-20261109-0519; GAG-RESEARCH = docs/build-a-bitch/
 * GAG-VOMIT-SCIENCE.md as wired in BIOLOGY-SYSTEM §7).
 *
 * OWNER RULE (2026-11-08 23:31 CST), structural, not a comment:
 * "it varies per bitch per how her body is set up and her biological
 * limits and exertions." (1) LIMITS ARE PER-CHARACTER DATA — when a
 * state reaches HER limit the limit event fires (forced release,
 * reflex, refusal-by-body); state is clamped, never silently over
 * her limit. (2) EXERTION IS A LIVE AXIS — her current exertion
 * modifies sweat, gastric, transit, urine, fatigue and lubrication
 * rates in real time (EXERTION_MODS below).
 *
 * HONESTY FLAGS carried from the research (binding):
 *  - Sebum has NO acute reflex (inventory §5): it is a slow
 *    endocrine variable only; stress/exertion never move it.
 *  - Arousal lubrication has NO validated flow curve (inventory §6;
 *    single old figure 0.7 mL/15 min): the profile gain stays a
 *    DESIGN parameter; levels here are relative units.
 *  - Crying-episode tear volume is UNMEASURED (inventory §2): tear
 *    totals accumulate at the measured reflex RATE and are flagged.
 *  - Fear voiding/defecation has NO defensible pooled rate
 *    (inventory §10/§11): modelled low-probability / high-threshold,
 *    never a fixed %.
 *  - Squirting is a BLADDER-state event (Salama 2015, inventory §8);
 *    female ejaculate is a separate small Skene secretion.
 *  - Vomit exit velocity was never measured: 2–3 m/s is DERIVED
 *    (GAG-RESEARCH §5) and labelled in every expulsion payload.
 *  - FLUID APPEARANCE (2026-11-09): colour + consistency are computed
 *    by fluid-appearance.mjs from state + profile + recent inputs.
 *    Every excretory event (void, bowel_release, expulsion, leaks,
 *    squirt, female_ejaculate, sweat_onset, fear_evacuation) carries
 *    an `appearance` payload; meals may declare pigments[] (beetroot,
 *    B2, dyes…) which age on the pigment clock and tint later outputs.
 *    Tables + sources: FLUID-VARIANCE-SPEC.md.
 *  - Physical reactions are never coded as desire/consent
 *    (concordance r≈0.26, BIOLOGY-SYSTEM §4).
 */

/* PORT NOTE (2026-11-09, biology-runtime respawn): this module is the
 * ESM port of the body-state engine salvaged from the previous lane's
 * lab/lab-biology.js (died in a daemon restart; logic reused, Lab
 * registration dropped). It lives beside the organ layer and CONSUMES
 * it: organs are constructed from the same profile JSON and ticked
 * through the documented interface (tick(dtSeconds, stimuli),
 * getState()) — see organEmit / the organ block in tick(). */
import { VaginalCanal, RectalCanal, Uterus } from './organ-reactivity.mjs';
import * as FA from './fluid-appearance.mjs';

'use strict';

/* ---------- small utils ---------- */
function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
function hashSeed(str) {
  var h = 2166136261;
  for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
function mulberry32(seed) {
  var a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    var t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
/* profile field accessors: biology-profile/v1 wraps every field as
 * {class, value, unit, sampled_percentile, distribution_source,
 * confidence}. The engine reads class/value only. */
function pv(profile, key, fallback) {
  var f = profile && profile.profile && profile.profile[key];
  return (f && f.value !== null && f.value !== undefined) ? f.value : fallback;
}
function pc(profile, key, fallback) {
  var f = profile && profile.profile && profile.profile[key];
  return (f && f.class !== null && f.class !== undefined) ? f.class : fallback;
}
function pRaw(profile, key) {
  return profile && profile.profile ? profile.profile[key] : undefined;
}

/* ---------- population anchors (cited; scaled by her fields) ---- */
/* Fluids inventory sections are cited as INV §n. These are anchors,
 * never per-character limits by themselves. */
var ANCHOR = {
  rectalPerceptionRangeMl: [11, 68],   /* INV §11 manometry */
  rectalUrgencyMl: 200,                /* INV §11 */
  rectalMaxMl: 400,                    /* INV §11 max tolerated */
  urineDayMlH: 55, urineNightMlH: 25,  /* INV §10: 50–60 day, 20–30 night */
  salivaRestMlMin: 0.35,               /* INV §1: 0.3–0.4 rest */
  salivaStimCapMlMin: 2.0,             /* INV §1 / GAG-RESEARCH §7 cap */
  tearBasalUlMin: 1.2,                 /* INV §2 */
  tearReflexUlMin: 120,                /* INV §2: ~100x basal */
  gastricHardCeilingFactor: 1.5,       /* §2.1: comfortable 1–1.5 L vs ~2 L max */
  expulsionBandMl: [400, 1350],        /* GAG-RESEARCH §4 induced-episode band */
  expulsionVelocityMs: 2.5,            /* GAG-RESEARCH §5 DERIVED (2–3) */
  expulsionFlowLs: 0.69                /* GAG-RESEARCH §5 DERIVED continuity */
};

/* ---------- per-character limits (OWNER RULE part 1) ------------ */
/* Every limit the engine enforces, computed from HER profile.
 * Direct fields are used verbatim; derived ones name their profile
 * inputs and their population anchor. */
/* ---------- extreme-tail policy (owner direction 2026-11-08 23:52 CST) ----------
 * "Take our models in game to extremes biologically with real extreme
 * biological results and reactions." Per-character limits ACCEPT
 * extreme-tail profile values: nothing in this engine clamps a profile
 * value to a population median or a typical range. Validation runs
 * ONLY against the absolute measured human envelope below, and it
 * FLAGS — never rejects, never clamps. A trained character whose
 * capacities sit far out on the measured distribution runs at those
 * capacities; consequence behaviour at her limit (pressure behaviour,
 * reflex events, fatigue) reads from her profile / organ-layer
 * parameters, so measured extreme-expansion envelopes drop in as
 * profile data with no engine changes. */
var TYPICAL_RANGE = {   /* population-typical bands — flagging only */
  gastricComfortMl: [800, 1500], bladderCapacityMl: [200, 700],
  rectalUrgencyMl: [150, 280], rectalMaxMl: [250, 520],
  analToneMmHg: [40, 120], gagEffectiveThreshold: [0.05, 0.8], vomitThreshold: [0.2, 1.0]
};
var HUMAN_ENVELOPE = {  /* absolute measured human bounds — flagging only */
  gastricComfortMl: [200, 4000], bladderCapacityMl: [50, 2000],
  rectalUrgencyMl: [30, 800], rectalMaxMl: [50, 1500],
  analToneMmHg: [5, 260], gagEffectiveThreshold: [0, 3], vomitThreshold: [0, 3]
};
function envelopeFlags(limits) {
  var flags = [];
  for (var k in TYPICAL_RANGE) {
    var v = limits[k];
    if (typeof v !== 'number' || !isFinite(v)) continue;
    var t = TYPICAL_RANGE[k], e = HUMAN_ENVELOPE[k];
    if (v < e[0] || v > e[1]) flags.push({ field: k, value: Math.round(v * 100) / 100, status: 'beyond-envelope', typical: t, envelope: e, note: 'outside the absolute measured human envelope — accepted as profile data, flagged for review' });
    else if (v < t[0] || v > t[1]) flags.push({ field: k, value: Math.round(v * 100) / 100, status: 'beyond-typical', typical: t, envelope: e, note: 'extreme-tail value inside the measured envelope — accepted, not clamped' });
  }
  return flags;
}

function deriveLimits(P) {
  var gastricCap = pv(P, 'gastric_capacity_class', 1000);
  var bladderCap = pv(P, 'bladder_capacity_class', 420);
  var urgeFrac = pv(P, 'urge_threshold_fraction', 0.4);
  var analTone = pv(P, 'anal_sphincter_tone_class', 59);   /* mmHg, INV §11 / BIO §2.6 */
  var pelvicTone = pv(P, 'pelvic_floor_tone_class', 35);   /* cmH2O squeeze */
  var gagClass = pc(P, 'gag_reflex_class', 'typical');
  var gagClassFactor = { absent: Infinity, low: 1.6, typical: 1.0, sensitive: 0.7, hypersensitive: 0.45 }[gagClass];
  if (gagClassFactor === undefined) gagClassFactor = 1.0;
  /* Rectal limits DERIVED from her profile: population anchors
   * (urgency 200 mL at tone ~60 mmHg, average transit) scaled by
   * her anal sphincter tone AND her transit draw — a slow-transit
   * rectum accommodates and tolerates more before urgency (the
   * constipation-pattern tail), a fast one less. */
  var transitMidForRectal = (pv(P, 'whole_gut_transit_h', [18, 40])[0] + pv(P, 'whole_gut_transit_h', [18, 40])[1]) / 2;
  /* NO typical-range clamps (extreme-tail policy above): her tone and
   * transit derive her rectal limits wherever they land; the envelope
   * pass below flags outliers, it does not pull them back. */
  var rectalUrgency = ANCHOR.rectalUrgencyMl * (0.6 + 0.4 * transitMidForRectal / 28) * Math.pow(analTone / 60, 0.3);
  var rectalMax = rectalUrgency * (ANCHOR.rectalMaxMl / ANCHOR.rectalUrgencyMl);
  var rectalPerception = rectalUrgency * 0.2;
  var limits = {
    gastricComfortMl: gastricCap,
    gastricHardMl: gastricCap * ANCHOR.gastricHardCeilingFactor,
    bladderCapacityMl: bladderCap,
    bladderUrgeMl: Math.max(25, urgeFrac * bladderCap),
    rectalPerceptionMl: rectalPerception,
    rectalUrgencyMl: rectalUrgency,
    rectalMaxMl: rectalMax,
    gagClass: gagClass,
    gagEffectiveThreshold: pv(P, 'gag_threshold', 0.3) * gagClassFactor,
    vomitThreshold: pv(P, 'vomit_threshold', 0.6),
    /* Sphincter fatigue ceiling from her anal tone (fatigue units
     * are abstract; the CEILING is hers — unclamped, per policy). */
    fatigueCeiling: (typeof analTone === 'number' && isFinite(analTone) && analTone > 0) ? analTone : 60,
    pelvicToneCmH2O: pelvicTone,
    analToneMmHg: analTone
  };
  limits.flags = envelopeFlags(limits);
  return limits;
}

/* Stretch limit per orifice at current arousal (BIOLOGY-SYSTEM §4:
 * compliance is arousal-coupled and temporary; tone always recovers
 * to her own baseline). Returns a 0..~1.6 relative limit. */
function stretchLimitFor(P, limits, orifice, arousal) {
  var delta = pv(P, 'compliance_arousal_delta', 0.35);
  var base;
  if (orifice === 'vaginal') {
    base = { low: 0.7, typical: 1.0, high: 1.3 }[pc(P, 'vaginal_compliance_class', 'typical')];
    if (base === undefined) base = 1.0;
  } else { /* anal: inverse of her sphincter tone — unclamped per the
            * extreme-tail policy; the 0.15 floor is numeric sanity
            * only (tone beyond the measured envelope would otherwise
            * drive the factor non-positive). */
    base = Math.max(0.15, 1.15 - limits.analToneMmHg / 250);
  }
  return base * (1 + delta * (arousal || 0));
}

/* ---------- per-character rates --------------------------------- */
function classFactor(map, cls, fallback) {
  var v = map[cls];
  return v === undefined ? fallback : v;
}
function deriveRates(P) {
  var transit = pv(P, 'whole_gut_transit_h', [18, 40]);
  var hydrationClass = pc(P, 'hydration_habit_class', 'typical');
  return {
    tHalfSolidsMin: pv(P, 'gastric_emptying_halftime_solids_min', 95),
    tHalfLiquidsMin: pv(P, 'gastric_emptying_halftime_liquids_min', 25),
    transitLoH: transit[0], transitHiH: transit[1],
    transitMidH: (transit[0] + transit[1]) / 2,
    bowelPerWeek: pv(P, 'bowel_events_per_week', 7),
    urineRateFactor: pv(P, 'urine_production_rate_class', 0.65), /* ×100 ≈ mL/h day anchor */
    salivaFactor: pv(P, 'saliva_rate_class', 1.0),
    sweatFactor: classFactor({ low: 0.6, typical: 1.0, high: 1.4 }, pc(P, 'sweat_rate_class', 'typical'), 1.0),
    activityFloor: classFactor({ low: 0.12, typical: 0.25, high: 0.38 }, pc(P, 'activity_level_class', 'typical'), 0.25),
    fiberSensitivity: classFactor({ low: 0.6, typical: 1.0, high: 1.5 }, pc(P, 'fiber_sensitivity', 'typical'), 1.0),
    ibsLeaning: (pv(P, 'health_flags', []) || []).indexOf('ibs-leaning') !== -1,
    caffeine: pc(P, 'caffeine_use', 'none'),
    hydrationBase: classFactor({ low: 0.45, typical: 0.65, high: 0.8 }, hydrationClass, 0.65),
    lubricationGain: pv(P, 'lubrication_rate_gain', 1.0),       /* DESIGN parameter, INV §6 */
    lubricationOnsetS: pv(P, 'lubrication_onset_s', 20),        /* INV §6: 10–30 s */
    arousalFluidCoupling: pv(P, 'arousal_fluid_coupling', 0.85),
    stressLubricationFactor: (function () {
      var mods = pv(P, 'lubrication_modifiers', {}) || {};
      var s = String(mods.stress || '');
      if (/strong/.test(s)) return 0.8;
      if (/mild/.test(s)) return 0.35;
      return 0.5;
    })(),
    toneRecoveryRate: pv(P, 'tone_recovery_rate', 0.7),
    gagAdaptation: classFactor({ slow: 0.02, typical: 0.05, fast: 0.1 }, pc(P, 'gag_adaptation_rate', 'typical'), 0.05),
    cycleLengthDays: pv(P, 'cycle_length_days', 29),
    cycleWaterKg: pv(P, 'cycle_weight_water_range_kg', [0, 0.5]),
    stoolFormTypical: pv(P, 'stool_form_typical', 4),
    dischargeBaselineMlDay: pv(P, 'discharge_baseline', 2.5)
  };
}

/* ---------- EXERTION modifiers (OWNER RULE part 2) -------------- */
/* Applied live from state.exertion (0..1, floored by her activity
 * class). Sources: design §3.2 (activity modifies transit), INV §4
 * (thermal sweat latency/rate under exertion), standard exercise
 * physiology for gastric slowing at high intensity and reduced
 * renal output; fatigue accumulation is the engine's coupling of
 * exertion to her sphincter/pelvic recovery fields. */
function exertionMods(ex, rates) {
  var high = clamp((ex - 0.6) / 0.4, 0, 1);
  return {
    gastricFactor: 1 - 0.35 * high,
    transitFactor: 1 + 0.25 * ex,
    urineFactor: 1 - 0.25 * ex,
    sweatThermalMlH: ex >= 0.55 ? rates.sweatFactor * 450 * ex : 0,
    sweatLatencyMin: Math.max(1.5, 8 - 6 * ex),
    fatigueInPerMin: ex > 0.75 ? 0.8 * ex : 0,
    lubricationFactor: 1 - 0.2 * ex,
    heartRate: Math.round(60 + 78 * ex),
    respiration: Math.round(12 + 16 * ex)
  };
}

/* ---------- the body-state machine ------------------------------ */
function createBodyState(profileJson, opts) {
  opts = opts || {};
  var P = profileJson;
  var subject = P.subject || 'character';
  var rng = mulberry32(hashSeed(subject));
  var L = deriveLimits(P);
  var R = deriveRates(P);
  /* Fluid-appearance variance hooks (fluid-appearance.mjs): read from
   * her profile fields when present, else population-sampled ONCE and
   * frozen — a DESIGN seed, flagged in hooks.beeturiaBasis. */
  var FA_HOOKS = FA.deriveVarianceHooks(P, subject);

  /* Living-organ layer (PR #84) consumed via its documented
   * interface: same profile in, named stimuli per tick, organ events
   * merged into this body's event log with via='organ-reactivity'. */
  var organs = {
    vaginal: new VaginalCanal(P),
    rectal: new RectalCanal(P),
    uterus: new Uterus(P)
  };
  function organEmit(ev) {
    /* Continuous organ clocks (uterine peristalsis, rectal motor
     * complexes) are background physiology, not scene events: they
     * are tallied in S.organClockCounts (exposed via state()) instead
     * of flooding the merged event log. Discrete organ events —
     * RAIR, gape, orgasm train, uterus sync — merge normally. */
    if (ev.type === 'uterine-peristalsis' || ev.type === 'rectal-motor-complex') {
      S.organClockCounts[ev.type] = (S.organClockCounts[ev.type] || 0) + 1;
      return null;
    }
    var e = { type: ev.type, subject: subject, via: 'organ-reactivity' };
    for (var k in ev) if (k !== 'type') e[k] = ev[k];
    e.t_h = Math.round(S.tMin / 60 * 1000) / 1000;
    S.events.push(e);
    return e;
  }

  var S = {
    tMin: 0,
    /* §3.1 state variables */
    stomachContents: [],        /* meal records, colour is data */
    stomachFillMl: 0,
    intestinalLoadMl: 0,
    absorptionPoolMl: 0,
    rectalG: 0,                 /* ~1 g ≈ 1 mL for threshold purposes */
    residuePackets: [],         /* {g, readyAtMin, delivered} */
    gasPackets: [],             /* {ml, readyAtMin} */
    gasMl: 0,
    bladderMl: 0,
    satiety: 0,
    hydration: R.hydrationBase,
    arousal: 0, stress: 0, exertion: R.activityFloor, asleep: false, heat: false,
    lubricationLevel: 0, lubricationOnsetAtMin: -1,
    fatigue: 0,
    salivaPoolMl: 0,
    tearsMl: 0, tearReflex: false,
    sweatThermalMl: 0, sweatThermalActive: false, sweatLatencyTimerMin: 0,
    gsrSpikeAtMin: -10,         /* emotional sweat (skin conductance) */
    skinBlush: 0, blushAtMin: -10, skinPallor: 0, skinFlush: 0,
    cycleDay: opts.cycleDay || 1,
    mensesMl: 0,
    pigmentClock: [],           /* dietary pigment loads {id, dose, atMin} — aged by tick, tint fluids via fluid-appearance.mjs */
    sebumClass: pc(P, 'sebum_level_class', 'typical'), /* slow endocrine only */
    squirtEnabled: !!opts.squirtEnabled,
    lactating: !!opts.lactating,
    letdownAtMin: -1, letdownCue: null,
    /* emetic machine (BIOLOGY-SYSTEM §7) */
    emetic: { phase: 'idle', phaseTMin: 0, load: 0, gagLoad: 0, refractoryUntilMin: -1, eventIndex: 0, adaptBonus: 0, lastStimulusMin: -100 },
    /* urge bookkeeping */
    bladderUrgeFired: false, bowelUrgeLevel: 0, bowelUrgeSinceMin: -1, bowelDeferredUntilMin: -1,
    gastrocolicWindows: [],     /* {fromMin, toMin, strength, urgeFired} */
    organClockCounts: {},       /* tallied continuous organ clocks (see organEmit) */
    remWindowFiredAtMin: -1000,
    events: []
  };
  /* Steady-state colon seed: her typical inter-event accumulation,
   * so a 24 h window shows her rhythm instead of an empty gut. */
  var dailyResidueG = 260 * clamp(30 / R.transitMidH, 0.55, 1.15);
  S.rectalG = dailyResidueG * (24 / (168 / R.bowelPerWeek)) * 0.45;
  /* test/demo initial-state overrides (never used by scenes) */
  if (opts.initialRectalG !== undefined) S.rectalG = opts.initialRectalG;
  if (opts.initialBladderMl !== undefined) S.bladderMl = opts.initialBladderMl;

  function emit(type, payload) {
    var e = { t_h: Math.round(S.tMin / 60 * 1000) / 1000, type: type, subject: subject };
    if (payload) for (var k in payload) e[k] = payload[k];
    S.events.push(e);
    return e;
  }
  function stomachColour() {
    var tot = 0, best = null, bestHex = null, bestW = -1, solidW = 0;
    for (var i = 0; i < S.stomachContents.length; i++) {
      var m = S.stomachContents[i];
      tot += m.volume_ml;
      if (m.volume_ml > bestW) { bestW = m.volume_ml; best = m.dominant_colour; bestHex = m.colour_hex || null; }
      solidW += m.volume_ml * (1 - (m.liquid_fraction || 0));
    }
    return { colour: best || 'bile-green', hex: bestHex, solidFraction: tot > 0 ? solidW / tot : 0 };
  }

  /* ----- fluid appearance (fluid-appearance.mjs) ------------------
   * Every excretory event is decorated with an `appearance` payload
   * computed from live state (hydration, transit, cycle), HER
   * variance hooks and the pigment clock. See FLUID-VARIANCE-SPEC.md. */
  function activeFor(target) { return FA.activePigments(S.pigmentClock, S.tMin, target, FA_HOOKS); }
  function urineApp(extra) {
    return FA.urineAppearance(Object.assign(
      { hydration: S.hydration, active: activeFor('urine'), menses: S.cycleDay <= 5 }, extra || {}));
  }
  function bowelForm() { return clamp(Math.round(R.stoolFormTypical + (R.transitMidH > 35 ? -0.5 : 0.3)), 1, 7); }
  function stoolApp(bristol) {
    return FA.stoolAppearance({ bristol: bristol || bowelForm(), transitH: R.transitMidH, active: activeFor('stool') });
  }

  /* ----- inputs ----- */
  function eat(meal) {
    var rec = {
      volume_ml: meal.volume_ml || 0,
      kcal: meal.kcal || 0, fat_g: meal.fat_g || 0, fiber_g: meal.fiber_g || 0,
      fermentable_g: meal.fermentable_g || 0,
      liquid_fraction: meal.liquid_fraction !== undefined ? meal.liquid_fraction : 0.55,
      dominant_colour: meal.dominant_colour || 'mixed',
      colour_hex: meal.colour_hex || null,   /* explicit dye colour wins over the name table (fluid-appearance) */
      coffee: !!meal.coffee,
      remaining_ml: meal.volume_ml || 0,
      eatenAtMin: S.tMin
    };
    /* dietary pigment loads start their clock at the meal: beetroot
     * betacyanin, B2 riboflavin, food dyes… (fluid-appearance PIGMENTS) */
    if (Array.isArray(meal.pigments)) for (var pg = 0; pg < meal.pigments.length; pg++)
      S.pigmentClock.push({ id: meal.pigments[pg].id, dose: meal.pigments[pg].dose, atMin: S.tMin });
    S.stomachContents.push(rec);
    S.stomachFillMl += rec.volume_ml;
    if (S.stomachFillMl > L.gastricHardMl) {
      /* HER hard limit: fill clamps, excess goes straight to the
       * emetic load — the body refuses what it cannot hold. */
      var excess = S.stomachFillMl - L.gastricHardMl;
      S.stomachFillMl = L.gastricHardMl;
      rec.remaining_ml -= excess;
      S.emetic.load += 0.5;
      emit('gastric_limit', { limit_ml: Math.round(L.gastricHardMl), excess_ml: Math.round(excess), source_field: 'gastric_capacity_class' });
    }
    /* residue packet: arrives in the colon after her transit draw */
    var transitSampleH = R.transitLoH + rng() * (R.transitHiH - R.transitLoH);
    var residueG = (18 + rec.fiber_g * 9 + rec.volume_ml * 0.03) * clamp(30 / R.transitMidH, 0.55, 1.15);
    S.residuePackets.push({ g: residueG, readyAtMin: S.tMin + transitSampleH * 0.55 * 60, delivered: false });
    if (rec.fermentable_g > 0)
      S.gasPackets.push({ ml: rec.fermentable_g * 11, readyAtMin: S.tMin + (3 + rng() * 3) * 60, delivered: false });
    /* gastrocolic reflex (INV §11): window 15–90 min post-meal,
     * strongest after the first meal of the day; fat, coffee, and an
     * IBS-leaning draw (her health_flags) amplify it. */
    var firstMeal = S.stomachContents.length === 1 || (S.tMin % 1440) < 600;
    var strength = 0.7 + Math.min(0.5, rec.fat_g / 60) + (rec.coffee || R.caffeine === 'high' ? 0.3 : 0) + (firstMeal ? 0.4 : 0);
    if (R.ibsLeaning) strength *= 1.8;
    /* a glass of water does not drive the reflex — meals do */
    if (rec.volume_ml >= 300)
      S.gastrocolicWindows.push({ fromMin: S.tMin + 15, toMin: S.tMin + 90, strength: strength, urgeFired: false });
    emit('eat', { volume_ml: rec.volume_ml, colour: rec.dominant_colour, pigment_ids: Array.isArray(meal.pigments) ? meal.pigments.map(function (p) { return p.id; }) : [] });
    return rec;
  }
  function drink(ml, colour, pigments) {
    return eat({ volume_ml: ml, liquid_fraction: 0.95, dominant_colour: colour || 'clear', pigments: pigments });
  }
  function setInputs(inp) {
    if (!inp) return;
    if (inp.arousal !== undefined) {
      var was = S.arousal;
      S.arousal = clamp(inp.arousal, 0, 1);
      if (was <= 0.15 && S.arousal > 0.15)
        S.lubricationOnsetAtMin = S.tMin + R.lubricationOnsetS / 60;
    }
    if (inp.stress !== undefined) S.stress = clamp(inp.stress, 0, 1);
    if (inp.exertion !== undefined) S.exertion = Math.max(R.activityFloor, clamp(inp.exertion, 0, 1));
    if (inp.asleep !== undefined) S.asleep = !!inp.asleep;
    if (inp.heat !== undefined) S.heat = !!inp.heat;
  }

  /* ----- voluntary gates ----- */
  function voidBladder() {
    if (S.bladderMl < 40) return null;
    var v = S.bladderMl * 0.92;
    S.bladderMl -= v;
    S.bladderUrgeFired = false;
    return emit('void', { volume_ml: Math.round(v), voluntary: true, appearance: urineApp() });
  }
  function releaseBowel() {
    if (S.rectalG < L.rectalPerceptionMl) return null;
    var v = S.rectalG * 0.9;
    S.rectalG -= v;
    S.bowelUrgeLevel = 0; S.bowelUrgeSinceMin = -1;
    var form = bowelForm();
    return emit('bowel_release', { volume_g: Math.round(v), bristol: form, voluntary: true, appearance: stoolApp(form) });
  }
  function deferBowel() { S.bowelDeferredUntilMin = S.tMin + 25; }

  /* ----- involuntary routes (INV §10/§11 + §7) ----- */
  function applyAbdominalSpike(kind) {
    /* stress leak: pressure spike vs HER pelvic floor tone */
    var frac = S.bladderMl / L.bladderCapacityMl;
    if (frac <= 0.6) return null;
    var leak = clamp((frac - 0.4) * 60 * (40 / Math.max(15, L.pelvicToneCmH2O)), 0, 50);
    if (leak < 1) return null;
    S.bladderMl -= leak;
    return emit('stress_leak', { trigger: kind, volume_ml: Math.round(leak * 10) / 10, source_field: 'pelvic_floor_tone_class', appearance: urineApp() });
  }
  function applyLaughter() {
    /* giggle incontinence: case-literature only, low probability,
     * COMPLETE emptying when it fires (INV §10 route 3) */
    var frac = S.bladderMl / L.bladderCapacityMl;
    if (frac >= 0.75 && rng() < 0.05) {
      var v = S.bladderMl * 0.95;
      S.bladderMl -= v;
      return emit('giggle_void', { volume_ml: Math.round(v), note: 'case-literature route, low probability (INV §10)', appearance: urineApp() });
    }
    return applyAbdominalSpike('laugh');
  }
  function applyFright() {
    /* NO pooled rate exists (INV §10/§11): low-probability,
     * high-threshold only — near-full bladder AND urgent rectum. */
    var bf = S.bladderMl / L.bladderCapacityMl;
    if (bf >= 0.9 && S.rectalG >= L.rectalUrgencyMl && rng() < 0.1) {
      var v = S.bladderMl * 0.9;
      S.bladderMl -= v;
      var b = S.rectalG * 0.85;
      S.rectalG -= b;
      return emit('fear_evacuation', { urine_ml: Math.round(v), stool_g: Math.round(b), note: 'low-probability/high-threshold model — no defensible pooled rate (INV §10/§11)', appearance: { urine: urineApp(), stool: stoolApp() } });
    }
    S.gsrSpikeAtMin = S.tMin;
    return null;
  }
  function applySocialTrigger() { S.blushAtMin = S.tMin; return emit('blush', { note: 'sympathetic, social-evaluative only; cannot be willed (INV §15)' }); }
  function applyIrritant() { S.tearReflex = true; return null; }
  function applyStrain(units) { S.fatigue += units; }
  function applyStretch(orifice, amount) {
    var lim = stretchLimitFor(P, L, orifice, S.arousal);
    if (amount > lim) {
      emit('limit_refusal', { orifice: orifice, attempted: Math.round(amount * 100) / 100, limit: Math.round(lim * 100) / 100, note: 'refusal-by-body: her stretch limit at current arousal (BIOLOGY-SYSTEM §4)' });
      amount = lim;
    }
    S.fatigue += amount * 8;
    return amount;
  }
  function applyGagStimulus(intensity, zoneFactor) {
    var em = S.emetic;
    if (S.tMin - em.lastStimulusMin > 10) em.adaptBonus = 0;
    em.lastStimulusMin = S.tMin;
    var effThreshold = L.gagEffectiveThreshold + em.adaptBonus;
    if (isFinite(effThreshold)) {
      var add = Math.max(0, intensity * (zoneFactor || 1) - effThreshold) * 0.5;
      em.gagLoad += add;
      em.adaptBonus = Math.min(em.adaptBonus + R.gagAdaptation * intensity, L.gagEffectiveThreshold * 0.5 || 0);
    }
    /* an absent-gag draw contributes ~no load at any depth (§7.2) */
    return em.gagLoad;
  }
  function applyOrgasm(orgasmOpts) {
    var out = [];
    /* organ layer: the same orgasm starts the canal's ONE pelvic
     * contraction train (Bohlen) and the uterus sync event. */
    var pat = (orgasmOpts && orgasmOpts.pattern) || 'I';
    var cev = organs.vaginal.tick(0.1, { arousal01: S.arousal, orgasmPattern: pat });
    for (var ci = 0; ci < cev.length; ci++) out.push(organEmit(cev[ci]));
    var uev = organs.uterus.tick(0.1, { arousal01: S.arousal, orgasmActive: true });
    for (var ui = 0; ui < uev.length; ui++) out.push(organEmit(uev[ui]));
    if (S.arousal >= 0.6)
      out.push(emit('female_ejaculate', { volume_ml: Math.round((1 + rng() * 3) * 10) / 10, source: 'Skene glands — distinct from squirting (INV §8)', appearance: FA.skeneAppearance() }));
    if (S.squirtEnabled && S.bladderMl >= 30) {
      /* squirting = bladder-state event (Salama 2015): the bladder
       * that filled during arousal empties at the event */
      var v = S.bladderMl * 0.8;
      S.bladderMl -= v;
      out.push(emit('squirt', { volume_ml: Math.round(v), source: 'bladder-origin transurethral (Salama 2015, INV §8)', appearance: urineApp({ dilute: true }) }));
    } else if (S.bladderMl / L.bladderCapacityMl >= 0.9) {
      out.push(emit('coital_leak', { note: 'event type only — prevalence data unusable, no rate modelled (INV §10)' }));
    }
    if (S.lactating) { S.letdownCue = 'orgasm'; S.letdownAtMin = S.tMin + 0.5 + rng(); }
    return out;
  }
  function applyLactationCue(cue) {
    if (!S.lactating) return null;
    S.letdownCue = cue; S.letdownAtMin = S.tMin + 0.5 + rng() * 1.5; /* 30 s–2 min, INV §9 */
    return null;
  }

  /* ----- emetic machine (BIOLOGY-SYSTEM §7) ----- */
  function emeticPressure(phase) {
    /* Iqbal 2008 (GAG-RESEARCH §2, VERIFIED): retch mean 69 / max
     * 281; expulsion mean 82 / max 290 mmHg. Spikes are RARE. */
    if (phase === 'retch') return rng() < 0.12 ? 200 + rng() * 81 : 55 + rng() * 30;
    if (phase === 'expulsion') return rng() < 0.12 ? 220 + rng() * 70 : 68 + rng() * 28;
    return 0;
  }
  function faceStack() {
    /* §7.4 FACS sequence, ARKit-52 channel names */
    var ph = S.emetic.phase;
    if (ph === 'prodrome' || ph === 'retch')
      return { noseSneer: 0.9, mouthUpperUp: 0.9, mouthShrugLower: 0.6, browDown: 0.6, jawOpen: 0, eyeSquint: ph === 'retch' ? 0.8 : 0.3, tongueOut: 0 };
    if (ph === 'expulsion')
      return { noseSneer: 0.7, mouthUpperUp: 0.7, mouthShrugLower: 0.3, browDown: 0.4, jawOpen: 1.0, eyeSquint: 0.7, tongueOut: 1.0 };
    if (ph === 'clearance')
      return { noseSneer: 0.4, mouthUpperUp: 0.4, mouthShrugLower: 0.2, browDown: 0.2, jawOpen: 0.15, eyeSquint: 0.5, tongueOut: 0.2 };
    return { noseSneer: 0, mouthUpperUp: 0, mouthShrugLower: 0, browDown: 0, jawOpen: 0, eyeSquint: 0, tongueOut: 0 };
  }
  function startProdrome() {
    var em = S.emetic;
    em.phase = 'prodrome'; em.phaseTMin = 0; em.eventIndex = 0;
    S.skinPallor = 0.8; S.tearReflex = true;
    emit('emetic_prodrome', { note: 'pallor + cold sweat + hypersalivation (INV §12); emitter off' });
    emit('tear_overflow', { note: 'reflex tearing ~100x basal; episode volume UNMEASURED (INV §2)' });
  }
  function runEmetic(dtMin) {
    var em = S.emetic;
    em.phaseTMin += dtMin;
    if (em.phase === 'prodrome') {
      S.salivaPoolMl += Math.min(ANCHOR.salivaStimCapMlMin, ANCHOR.salivaRestMlMin * R.salivaFactor * 5) * dtMin * 0.5;
      if (em.phaseTMin >= 0.5 + (em.eventIndex * 0)) { em.phase = 'retch'; em.phaseTMin = 0; }
    } else if (em.phase === 'retch') {
      /* PHASE RULE (§7.1): retching expels NOTHING. */
      var pulses = 3 + Math.floor(rng() * 3);
      for (var i = 0; i < pulses; i++)
        emit('retch', { pressure_mmhg: Math.round(emeticPressure('retch')), emitter_ml: 0 });
      S.skinFlush = 0.5; /* transient, locked to pressure spikes (§7.5) */
      em.phase = 'expulsion'; em.phaseTMin = 0;
    } else if (em.phase === 'expulsion') {
      var maxEvents = S.stomachFillMl > 1100 ? 3 : (S.stomachFillMl > 700 ? 2 : 1);
      while (em.eventIndex < maxEvents && S.stomachFillMl > 30) {
        var idx = em.eventIndex;
        var frac = 0.6 * Math.pow(0.45, idx); /* steeply declining series (§7.3) */
        var vol = Math.min(S.stomachFillMl * frac, ANCHOR.expulsionBandMl[1]);
        var sc = stomachColour();
        var colour = (idx > 0 && sc.solidFraction < 0.25) ? 'bile-green' : sc.colour;
        var durS = clamp(vol / (ANCHOR.expulsionFlowLs * 1000) * 1000 / 1000, 0.6, 2.0);
        emit('expulsion', {
          event_index: idx, volume_ml: Math.round(vol),
          colour: colour, velocity_m_s: ANCHOR.expulsionVelocityMs, velocity_basis: 'DERIVED 2–3 m/s — exit velocity never measured (GAG-RESEARCH §5)',
          duration_s: Math.round(durS * 10) / 10,
          pressure_mmhg: Math.round(emeticPressure('expulsion')),
          appearance: FA.vomitAppearance({ mealName: colour, mealHex: sc.hex, solidFraction: sc.solidFraction, eventIndex: idx })
        });
        /* remove expelled volume across records, oldest first */
        var rem = vol;
        while (rem > 0 && S.stomachContents.length) {
          var m = S.stomachContents[0];
          var take = Math.min(m.remaining_ml, rem);
          m.remaining_ml -= take; rem -= take;
          if (m.remaining_ml <= 0.5) S.stomachContents.shift();
        }
        S.stomachFillMl = Math.max(0, S.stomachFillMl - vol);
        em.eventIndex++;
      }
      em.phase = 'clearance'; em.phaseTMin = 0;
    } else if (em.phase === 'clearance') {
      if (em.phaseTMin >= 0.5) {
        em.phase = 'idle'; em.load = 0; em.gagLoad = 0;
        em.refractoryUntilMin = S.tMin + 30;
        S.skinPallor = 0.2; S.tearReflex = false;
        emit('emetic_refractory', { duration_min: 30 });
      }
    }
  }

  /* ----- the tick (§3.2 processes + fluids inventory) ----- */
  function tick(dtMin, inputs) {
    setInputs(inputs);
    var before = S.events.length;
    var mods = exertionMods(S.exertion, R);
    var isNight = S.asleep;

    /* cycle clock: day rollover */
    var dayBefore = Math.floor(S.tMin / 1440);
    S.tMin += dtMin;
    if (Math.floor(S.tMin / 1440) > dayBefore) {
      S.cycleDay = (S.cycleDay % R.cycleLengthDays) + 1;
      if (S.cycleDay === 1) emit('menses_start', { note: 'hormonal, no voluntary control (INV §17)' });
    }
    if (S.cycleDay <= 5) S.mensesMl += (S.cycleDay <= 2 ? 9 : 5) * (dtMin / 1440); /* ~30–40 mL/cycle avg, heaviest days 1–2 */

    /* gastric emptying: first-order per record (§3.2) */
    var emptiedLiquid = 0, emptiedSolid = 0;
    for (var i = S.stomachContents.length - 1; i >= 0; i--) {
      var m = S.stomachContents[i];
      var fatStretch = 1 + m.fat_g / 60, fiberStretch = 1 + m.fiber_g / 40;
      var thL = R.tHalfLiquidsMin, thS = R.tHalfSolidsMin * fatStretch * fiberStretch;
      var liq = m.remaining_ml * (m.liquid_fraction || 0), sol = m.remaining_ml - liq;
      var dL = liq * (1 - Math.pow(0.5, dtMin / thL)) * mods.gastricFactor;
      var dS = sol * (1 - Math.pow(0.5, dtMin / thS)) * mods.gastricFactor;
      m.remaining_ml -= (dL + dS);
      emptiedLiquid += dL; emptiedSolid += dS;
      if (m.remaining_ml <= 0.5) S.stomachContents.splice(i, 1);
    }
    S.stomachFillMl = Math.max(0, S.stomachFillMl - emptiedLiquid - emptiedSolid);
    S.absorptionPoolMl += emptiedLiquid * 0.7;
    S.intestinalLoadMl = Math.max(0, S.intestinalLoadMl + emptiedSolid - S.intestinalLoadMl * dtMin / (R.transitMidH * 30));
    var gastricStress = S.stomachFillMl > L.gastricComfortMl ? (S.stomachFillMl - L.gastricComfortMl) / L.gastricComfortMl : 0;
    if (gastricStress > 0.3) S.emetic.load += gastricStress * dtMin * 0.02;
    S.satiety = clamp(0.75 * (S.stomachFillMl / L.gastricComfortMl) + 0.25 * clamp(S.intestinalLoadMl / 300, 0, 1), 0, 1);

    /* bladder: baseline production (day/night, INV §10) + absorbed
     * meal fluid; exertion suppresses renal output (EXERTION_MODS) */
    var prodMlH = (isNight ? ANCHOR.urineNightMlH : ANCHOR.urineDayMlH) * (R.urineRateFactor / 0.65) * (0.7 + 0.6 * S.hydration) * mods.urineFactor;
    if (S.squirtEnabled && S.arousal > 0.3) prodMlH *= 2; /* bladder fills during arousal (Salama 2015) */
    var absorbed = Math.min(S.absorptionPoolMl, 25 * dtMin / 60);
    S.absorptionPoolMl -= absorbed;
    S.bladderMl += prodMlH * dtMin / 60 + absorbed;
    S.hydration = clamp(S.hydration - dtMin / 1440 * 0.05 + absorbed / 4000, 0.2, 1);
    if (S.bladderMl >= L.bladderUrgeMl && !S.bladderUrgeFired) {
      S.bladderUrgeFired = true;
      emit('bladder_urge', { fill_ml: Math.round(S.bladderMl), urge_ml: Math.round(L.bladderUrgeMl), source_field: 'urge_threshold_fraction × bladder_capacity_class' });
    }
    if (S.bladderMl >= L.bladderCapacityMl * 0.85 && S.bladderMl < L.bladderCapacityMl)
      if (!S._fullFired) { S._fullFired = true; emit('bladder_full', { fill_ml: Math.round(S.bladderMl) }); }
    if (S.bladderMl >= L.bladderCapacityMl) {
      /* HER capacity is the limit: the reflex fires, she voids */
      var v = S.bladderMl * 0.92;
      S.bladderMl -= v; S.bladderUrgeFired = false; S._fullFired = false;
      emit('void_involuntary', { volume_ml: Math.round(v), cause: 'capacity reflex — cortical inhibition overridden (INV §10)', limit_ml: Math.round(L.bladderCapacityMl), source_field: 'bladder_capacity_class', appearance: urineApp() });
    }
    if (S.bladderMl < L.bladderUrgeMl * 0.7) { S.bladderUrgeFired = false; S._fullFired = false; }

    /* colon: residue delivery + gastrocolic windows (INV §11) */
    var gcBoost = 1, gcActive = null;
    for (var w = S.gastrocolicWindows.length - 1; w >= 0; w--) {
      var win = S.gastrocolicWindows[w];
      if (S.tMin > win.toMin) { S.gastrocolicWindows.splice(w, 1); continue; }
      if (S.tMin >= win.fromMin) { gcBoost = Math.max(gcBoost, win.strength); gcActive = win; }
    }
    for (var p = 0; p < S.residuePackets.length; p++) {
      var pk = S.residuePackets[p];
      if (!pk.delivered && S.tMin >= pk.readyAtMin) {
        var add = pk.g * Math.min(1, dtMin / 60) * gcBoost * mods.transitFactor;
        S.rectalG += add; pk.g -= add;
        if (pk.g <= 0.5) pk.delivered = true;
      }
    }
    /* the motility surge also raises rectal sensitivity: the urge
     * threshold inside a window drops with window strength */
    if (gcActive && !gcActive.urgeFired && S.rectalG >= L.rectalPerceptionMl * clamp(1.2 / gcActive.strength, 0.35, 1)) {
      gcActive.urgeFired = true;
      emit('gastrocolic_urge', { minutes_after_meal: Math.round(S.tMin - (gcActive.fromMin - 15)), strength: Math.round(gcActive.strength * 100) / 100, amplified: R.ibsLeaning, source: 'gastrocolic reflex, 15–90 min window (INV §11)' });
    }
    /* rectal urge levels + the FADE (INV §11: deferred urge fades in
     * ~1–2 min as the rectum accommodates — not a monotonic climb) */
    if (S.rectalG >= L.rectalPerceptionMl && S.bowelUrgeLevel === 0) {
      S.bowelUrgeLevel = 1;
      emit('bowel_urge', { level: 'perception', fill_g: Math.round(S.rectalG) });
    }
    if (S.rectalG >= L.rectalUrgencyMl && S.bowelUrgeLevel < 2) {
      S.bowelUrgeLevel = 2; S.bowelUrgeSinceMin = S.tMin;
      emit('bowel_urge', { level: 'urgency', fill_g: Math.round(S.rectalG), limit_g: Math.round(L.rectalUrgencyMl), source_field: 'anal_sphincter_tone_class (derived, INV §11 anchors)' });
    }
    if (S.bowelUrgeLevel === 2 && S.bowelUrgeSinceMin > 0) {
      var deferred = S.asleep || S.tMin < S.bowelDeferredUntilMin || S.exertion > 0.5;
      if (deferred && S.tMin - S.bowelUrgeSinceMin >= 2 && S.rectalG < L.rectalMaxMl) {
        S.bowelUrgeLevel = 1; S.bowelUrgeSinceMin = -1;
        S.bowelDeferredUntilMin = S.tMin + 20;
        emit('bowel_urge_faded', { note: 'rectal accommodation — urge fades in ~1–2 min when deferred (INV §11)' });
      }
    }
    if (S.rectalG >= L.rectalMaxMl) {
      var bv = S.rectalG * 0.9;
      S.rectalG -= bv; S.bowelUrgeLevel = 0; S.bowelUrgeSinceMin = -1;
      emit('bowel_release', { volume_g: Math.round(bv), voluntary: false, cause: 'max tolerated volume — her rectal limit (INV §11)', limit_g: Math.round(L.rectalMaxMl), appearance: stoolApp() });
    }

    /* flatus: fermentation peaks hours after the meal (INV §16) */
    for (var g = 0; g < S.gasPackets.length; g++) {
      var gp = S.gasPackets[g];
      if (!gp.delivered && S.tMin >= gp.readyAtMin) { S.gasMl += gp.ml; gp.delivered = true; }
    }
    if (S.gasMl >= 100) {
      var gv = 33 + rng() * 92;
      S.gasMl -= gv;
      emit('flatus', { volume_ml: Math.round(gv), involuntary: S.asleep });
    }

    /* saliva (INV §1): basal × her class factor; stimulated cap in
     * prodrome handled by the emetic machine; pool = unswallowed */
    var salivaRate = ANCHOR.salivaRestMlMin * R.salivaFactor * (S.asleep ? 0.1 : 1);
    if (S.salivaPoolMl > 15) { emit('saliva_spill', { pool_ml: Math.round(S.salivaPoolMl) }); S.salivaPoolMl -= 10; }

    /* tears (INV §2): basal 1.2 µL/min; reflex ~100x */
    var tearRate = S.tearReflex ? ANCHOR.tearReflexUlMin : ANCHOR.tearBasalUlMin;
    S.tearsMl += tearRate * dtMin / 1000;

    /* sweat: emotional = fastest involuntary response in the body
     * (latency 1–3 s, INV §4) — exposed as a conductance curve;
     * thermal is a separate, minutes-latency system (INV §4) */
    if (S.stress > 0.55 && S.tMin - S.gsrSpikeAtMin > 1) S.gsrSpikeAtMin = S.tMin;
    if ((S.exertion >= 0.55 || S.heat) && !S.sweatThermalActive) {
      S.sweatLatencyTimerMin += dtMin;
      if (S.sweatLatencyTimerMin >= mods.sweatLatencyMin) {
        S.sweatThermalActive = true;
        emit('sweat_onset', { latency_min: Math.round(mods.sweatLatencyMin * 10) / 10, exertion: S.exertion, appearance: FA.sweatAppearance({ chromhidrosisClass: FA_HOOKS.chromhidrosisClass, lipofuscinOxidation: FA_HOOKS.lipofuscinOxidation }) });
      }
    } else if (S.exertion < 0.2 && !S.heat) { S.sweatThermalActive = false; S.sweatLatencyTimerMin = 0; }
    if (S.sweatThermalActive) S.sweatThermalMl += mods.sweatThermalMlH * dtMin / 60; /* rate already carries her sweatFactor via exertionMods */

    /* lubrication (INV §6): onset delay is hers; gain is a DESIGN
     * parameter; stress and exertion suppress; REM route in sleep */
    var effArousal = S.arousal;
    if (S.asleep) {
      var cyc = S.tMin % 90;
      if (cyc < 10) {
        effArousal = Math.max(effArousal, 0.3);
        if (S.tMin - S.remWindowFiredAtMin > 60) { S.remWindowFiredAtMin = S.tMin; emit('rem_vasocongestion', { note: 'sleep route — lubrication without desire (INV §6 non-concordance)' }); }
      }
    }
    var lubTarget = 0;
    if (effArousal > 0.15 && S.tMin >= S.lubricationOnsetAtMin) {
      var cycMod = (S.cycleDay >= R.cycleLengthDays - 16 && S.cycleDay <= R.cycleLengthDays - 12) ? 1.25 : 1.0;
      lubTarget = R.lubricationGain * R.arousalFluidCoupling * effArousal * cycMod *
        (1 - S.stress * R.stressLubricationFactor) * mods.lubricationFactor;
    }
    var lubTau = lubTarget > S.lubricationLevel ? 3 : 12;
    var lubBefore = S.lubricationLevel;
    S.lubricationLevel += (lubTarget - S.lubricationLevel) * Math.min(1, dtMin / lubTau);
    if (lubBefore < 0.1 && S.lubricationLevel >= 0.1)
      emit('lubrication_onset', { onset_s: R.lubricationOnsetS, gain: R.lubricationGain, gain_basis: 'DESIGN parameter — no validated flow curve exists (INV §6)' });

    /* fatigue: exertion/strain accumulate against HER ceiling;
     * recovery runs at her tone_recovery_rate (§4: tone recovers) */
    if (mods.fatigueInPerMin > 0) S.fatigue += mods.fatigueInPerMin * dtMin;
    else if (S.exertion < 0.3) S.fatigue = Math.max(0, S.fatigue - R.toneRecoveryRate * 3 * dtMin);
    if (S.fatigue >= L.fatigueCeiling) {
      S.fatigue = L.fatigueCeiling * 0.4;
      emit('sphincter_fatigue_limit', { ceiling: Math.round(L.fatigueCeiling), source_field: 'anal_sphincter_tone_class' });
      if (S.rectalG >= L.rectalUrgencyMl * 0.8) {
        var fv = S.rectalG * 0.85; S.rectalG -= fv; S.bowelUrgeLevel = 0;
        emit('bowel_release', { volume_g: Math.round(fv), voluntary: false, cause: 'sphincter fatigue at her ceiling', appearance: stoolApp() });
      } else if (S.bladderMl >= L.bladderCapacityMl * 0.8) {
        var lv = Math.min(50, S.bladderMl * 0.1); S.bladderMl -= lv;
        emit('stress_leak', { trigger: 'fatigue', volume_ml: Math.round(lv), appearance: urineApp() });
      }
    }

    /* emetic trigger + machine */
    var em = S.emetic;
    em.gagLoad = Math.max(0, em.gagLoad - 0.03 * dtMin);
    em.adaptBonus = Math.max(0, em.adaptBonus - 0.002 * dtMin);
    /* pigment clock housekeeping: drop loads past their clear window */
    if (S.pigmentClock.length) S.pigmentClock = S.pigmentClock.filter(function (pe) {
      var pd = FA.pigmentDef(pe.id);
      return pd && (S.tMin - pe.atMin) / 60 <= pd.clearH + 1;
    });
    var totalLoad = em.load + em.gagLoad;
    if (em.phase === 'idle' && S.tMin >= em.refractoryUntilMin && totalLoad >= L.vomitThreshold)
      startProdrome();
    if (em.phase !== 'idle') runEmetic(dtMin);
    S.skinFlush = Math.max(0, S.skinFlush - dtMin * 0.2);
    S.skinPallor = Math.max(0, S.skinPallor - dtMin * 0.05);

    /* lactation let-down (INV §9): conditioned reflex, 30 s–2 min,
     * inhibited by stress — milk present but will not eject */
    if (S.letdownAtMin > 0 && S.tMin >= S.letdownAtMin) {
      if (S.stress > 0.6) emit('letdown_inhibited', { cue: S.letdownCue, note: 'stress/pain suppress oxytocin release (INV §9)' });
      else emit('letdown', { cue: S.letdownCue, delay_min: 1 });
      S.letdownAtMin = -1; S.letdownCue = null;
    }

    /* living-organ layer tick: organs run on the same clock, fed by
     * body state — arousal drives canal + uterine elevation, rectal
     * fill (g ≈ mL) is the rectal canal's distension stimulus, and
     * the engine's cycle phase maps to the uterus phase vocabulary. */
    var dtSec = dtMin * 60;
    organs.uterus.setCyclePhase({ menses: 'menses', follicular: 'late_follicular', periovulatory: 'late_follicular', luteal: 'late_luteal' }[cyclePhase()] || 'late_follicular');
    var oev, oi;
    oev = organs.vaginal.tick(dtSec, { arousal01: S.arousal });
    for (oi = 0; oi < oev.length; oi++) organEmit(oev[oi]);
    oev = organs.rectal.tick(dtSec, { distendMl: Math.round(S.rectalG) });
    for (oi = 0; oi < oev.length; oi++) organEmit(oev[oi]);
    oev = organs.uterus.tick(dtSec, { arousal01: S.arousal });
    for (oi = 0; oi < oev.length; oi++) organEmit(oev[oi]);

    return S.events.slice(before);
  }

  /* ----- snapshot ----- */
  function gsrNow() {
    var dtS = (S.tMin - S.gsrSpikeAtMin) * 60;
    if (dtS < 2) return 0;                       /* latency 1–3 s */
    if (dtS < 5) return (dtS - 2) / 3;           /* peak 3–5 s */
    return Math.exp(-(dtS - 5) / 15);            /* resolves 10–20 s */
  }
  function cyclePhase() {
    var d = S.cycleDay, len = R.cycleLengthDays, ov = len - 14;
    if (d <= 5) return 'menses';
    if (d >= ov - 2 && d <= ov + 1) return 'periovulatory';
    if (d > ov + 1) return 'luteal';
    return 'follicular';
  }
  function state() {
    var mods = exertionMods(S.exertion, R);
    var phase = cyclePhase();
    var waterKg = phase === 'menses' || phase === 'luteal' ? R.cycleWaterKg[1] : R.cycleWaterKg[0];
    return {
      subject: subject, t_h: Math.round(S.tMin / 60 * 100) / 100,
      limits: L, rates_summary: { transit_mid_h: R.transitMidH, bowel_per_week: R.bowelPerWeek },
      stomach_fill_ml: Math.round(S.stomachFillMl), satiety: Math.round(S.satiety * 100) / 100,
      intestinal_load_ml: Math.round(S.intestinalLoadMl),
      rectal_g: Math.round(S.rectalG), bladder_ml: Math.round(S.bladderMl),
      hydration: Math.round(S.hydration * 100) / 100,
      arousal: S.arousal, stress: S.stress, exertion: S.exertion,
      heart_rate: mods.heartRate + Math.round(S.stress * 22), respiration: mods.respiration + Math.round(S.stress * 10),
      lubrication_level: Math.round(S.lubricationLevel * 1000) / 1000,
      fatigue: Math.round(S.fatigue * 10) / 10, fatigue_ceiling: Math.round(L.fatigueCeiling),
      saliva_pool_ml: Math.round(S.salivaPoolMl * 10) / 10,
      tears_ml: Math.round(S.tearsMl * 1000) / 1000,
      sweat_thermal_ml: Math.round(S.sweatThermalMl), sweat_gsr: Math.round(gsrNow() * 100) / 100,
      skin: { blush: S.tMin - S.blushAtMin < 3 ? 1 : 0, pallor: Math.round(S.skinPallor * 100) / 100, flush: Math.round(S.skinFlush * 100) / 100 },
      gas_ml: Math.round(S.gasMl),
      cycle: { day: S.cycleDay, phase: phase, water_retention_kg: waterKg, menses_ml: Math.round(S.mensesMl * 10) / 10 },
      sebum_class: S.sebumClass, /* slow endocrine variable — no acute route exists (INV §5) */
      fluid_appearance: {
        hooks: FA_HOOKS,
        urine_now: urineApp(),
        discharge_now: FA.dischargeAppearance({ phase: phase, baselineMlDay: R.dischargeBaselineMlDay }),
        sebum_surface: FA.sebumSurface({ sebumClass: S.sebumClass }),
        sweat_now: FA.sweatAppearance({ chromhidrosisClass: FA_HOOKS.chromhidrosisClass, lipofuscinOxidation: FA_HOOKS.lipofuscinOxidation }),
        active_pigments: { urine: activeFor('urine'), stool: activeFor('stool') }
      },
      emetic: { phase: S.emetic.phase, load: Math.round((S.emetic.load + S.emetic.gagLoad) * 100) / 100, threshold: L.vomitThreshold },
      face_stack: faceStack(),
      stretch_limits: { vaginal: Math.round(stretchLimitFor(P, L, 'vaginal', S.arousal) * 100) / 100, anal: Math.round(stretchLimitFor(P, L, 'anal', S.arousal) * 100) / 100 },
      organs: { vaginal: organs.vaginal.getState(), rectal: organs.rectal.getState(), uterus: organs.uterus.getState() },
      organ_clock_counts: S.organClockCounts
    };
  }

  return {
    subject: subject, limits: L, rates: R, organs: organs, varianceHooks: FA_HOOKS,
    eat: eat, drink: drink, setInputs: setInputs, tick: tick,
    voidBladder: voidBladder, releaseBowel: releaseBowel, deferBowel: deferBowel,
    applyAbdominalSpike: applyAbdominalSpike, applyLaughter: applyLaughter,
    applyFright: applyFright, applySocialTrigger: applySocialTrigger,
    applyIrritant: applyIrritant, applyStrain: applyStrain, applyStretch: applyStretch,
    applyGagStimulus: applyGagStimulus, applyOrgasm: applyOrgasm,
    applyLactationCue: applyLactationCue,
    faceStack: faceStack, state: state,
    events: S.events
  };
}

export { ANCHOR, deriveLimits, deriveRates, exertionMods, stretchLimitFor, createBodyState, TYPICAL_RANGE, HUMAN_ENVELOPE, envelopeFlags };
export default { ANCHOR, deriveLimits, deriveRates, exertionMods, stretchLimitFor, createBodyState, TYPICAL_RANGE, HUMAN_ENVELOPE, envelopeFlags };
