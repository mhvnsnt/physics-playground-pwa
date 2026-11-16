/* Physics Playground — LAB: Biology Runtime (materials layer).
 *
 * BIOLOGY VARIANCE EXPANSION — the API layer. Research doc:
 * docs/build-a-bitch/BIOLOGICAL-MATERIALS.md; data tables:
 * materials-data.mjs; low-level pigment/appearance engine:
 * fluid-appearance.mjs (this module composes it, it does not
 * duplicate its tables).
 *
 *   describeMaterials(profile, snapshot, inputs)
 *     profile  — a landed biology-profile/v1 JSON ({subject, profile:{...}})
 *     snapshot — a body-state-like snapshot; every field optional
 *                ({hydration, transitH, bristol, cyclePhase,
 *                  gastricSolidFraction, tMin})
 *     inputs   — scenario inputs, every field optional:
 *                { nowMin,
 *                  diet: { pigments: [{id, dose, atMin}], mealName, mealHex },
 *                  hydration, meds: [routeId...], cyclePhase, transitH,
 *                  bristol, deferH, solidFraction, eventIndex,
 *                  illness: { giBleedUpper, giBleedLower, bileFlow,
 *                             steatorrhea, hematuria, bilirubin, pubs,
 *                             porphyria, vomitBlood, hematospermia,
 *                             leukocytospermia },
 *                  exertion, abstinenceDays, diluteUrine, surfaceDyeHex }
 *
 *   → { urine, stool, vomit, sebum, sweat, saliva, cervical_mucus,
 *       discharge, skene, semen } — each a descriptor:
 *       { material, colour_hex, colour_label, consistency_class,
 *         viscosity, chunkiness, opacity, mechanism,
 *         confidence_label, drivers[], flags[] }
 *
 * PURE + DETERMINISTIC: same (profile, snapshot, inputs) → same
 * output, always. Per-character variance comes only from her landed
 * profile fields + the seeded variance hooks in fluid-appearance.
 * Illness/blood routes are input HOOKS (default off): the engine has
 * no injury or disease model and this layer invents none.
 * The numeric viscosity/chunkiness/opacity fields are CONVENTION
 * renderer parameters hung on the measured classes (see
 * materials-data.mjs CONSISTENCY_NOTES).
 */

'use strict';

import * as FA from './fluid-appearance.mjs';
import { PALETTES, DRIVERS, MED_ROUTES, CONSISTENCY_NOTES } from './materials-data.mjs';

function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
function round3(v) { return Math.round(v * 1000) / 1000; }
function hexToRgb(hex) {
  var h = String(hex).replace('#', '');
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}
function rgbToHex(rgb) {
  return '#' + rgb.map(function (v) { return clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0'); }).join('').toUpperCase();
}
function mixHex(a, b, t) {
  var A = hexToRgb(a), B = hexToRgb(b); t = clamp(t, 0, 1);
  return rgbToHex([A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, A[2] + (B[2] - A[2]) * t]);
}
function field(profile, key) {
  var f = profile && profile.profile && profile.profile[key];
  return f || {};
}
function fieldClass(profile, key) { return field(profile, key).class || null; }
function fieldValue(profile, key) {
  var v = field(profile, key).value;
  return (v === undefined || v === null) ? null : v;
}

/* Hydration habit class → hydration state. CONVENTION mapping (the
 * Armstrong scale itself is MEASURED; where a class sits on it is a
 * design read, overridden by any explicit hydration input). */
var HYDRATION_BY_CLASS = { low: 0.45, typical: 0.65, high: 0.82 };
/* Bristol from transit when no form is given. DERIVED from the
 * Lewis & Heaton form ↔ transit relation. */
function bristolFromTransit(transitH) {
  if (transitH <= 10) return 7;
  if (transitH <= 16) return 6;
  if (transitH <= 24) return 5;
  if (transitH <= 34) return 4;
  if (transitH <= 46) return 3;
  if (transitH <= 60) return 2;
  return 1;
}
var BRISTOL_CHUNK = [0.85, 0.7, 0.45, 0.25, 0.35, 0.15, 0];

function descriptor(material, o) {
  return {
    material: material,
    colour_hex: o.hex,
    colour_label: o.label,
    consistency_class: o.consistency,
    viscosity: round3(o.viscosity),
    chunkiness: round3(o.chunkiness),
    opacity: round3(o.opacity),
    mechanism: o.mechanism,
    confidence_label: o.confidence,
    drivers: o.drivers || [],
    flags: o.flags || []
  };
}

function describeMaterials(profile, snapshot, inputs) {
  snapshot = snapshot || {};
  inputs = inputs || {};
  var subject = (profile && profile.subject) || 'character';
  var hooks = FA.deriveVarianceHooks(profile, subject);
  var nowMin = inputs.nowMin !== undefined ? inputs.nowMin
    : (snapshot.tMin !== undefined ? snapshot.tMin : 0);
  var diet = inputs.diet || {};
  var clock = diet.pigments || [];
  var illness = inputs.illness || {};
  var meds = inputs.meds || [];
  var phase = inputs.cyclePhase || snapshot.cyclePhase || 'follicular';

  var hydration = inputs.hydration !== undefined ? inputs.hydration
    : (snapshot.hydration !== undefined ? snapshot.hydration
      : (HYDRATION_BY_CLASS[fieldClass(profile, 'hydration_habit_class')] !== undefined
        ? HYDRATION_BY_CLASS[fieldClass(profile, 'hydration_habit_class')] : 0.65));

  /* ---------------- URINE ---------------- */
  var uActive = FA.activePigments(clock, nowMin, 'urine', hooks);
  var uFa = FA.urineAppearance({
    hydration: hydration, active: uActive,
    menses: phase === 'menses' || !!inputs.menses,
    dilute: !!inputs.diluteUrine,
    bilirubin: illness.bilirubin ? 1 : 0,
    blood: illness.hematuria ? 1 : 0
  });
  var uHex = uFa.hex, uDrivers = uFa.drivers.slice(), uFlags = [];
  meds.forEach(function (m) {
    var r = MED_ROUTES[m];
    if (r && r.urine) { uHex = mixHex(uHex, r.urine, 0.75); uDrivers.push('medication route: ' + r.note); }
  });
  if (illness.pubs) {
    uHex = mixHex(uHex, '#6C4AB0', 0.8);
    uDrivers.push('PUBS hook: bacterial indoxyl sulfatase/phosphatase → indigo + indirubin (purple urine bag syndrome)');
    uFlags.push('pubs');
  }
  if (illness.porphyria) {
    uHex = mixHex(uHex, '#6E243E', 0.7);
    uDrivers.push('porphyria hook: porphyrin intermediates — port-wine urine');
    uFlags.push('porphyria');
  }
  if (illness.hematuria) uFlags.push('hematuria-hook');
  if (illness.bilirubin) uFlags.push('bilirubinuria-hook');
  var urine = descriptor('urine', {
    hex: uHex, label: uFa.name,
    consistency: 'watery; turbidity ' + uFa.turbidity + ', foam ' + uFa.foam,
    viscosity: 0.05, chunkiness: 0,
    opacity: clamp(0.08 + (uFa.armstrong_level - 1) / 7 * 0.25, 0, 0.4),
    mechanism: uDrivers.join('; '),
    confidence: inputs.diluteUrine ? 'DERIVED' : 'MEASURED',
    drivers: uDrivers, flags: uFlags
  });
  urine.armstrong_level = uFa.armstrong_level;

  /* ---------------- STOOL ---------------- */
  var transitRange = fieldValue(profile, 'whole_gut_transit_h');
  var profileTransit = Array.isArray(transitRange) ? (transitRange[0] + transitRange[1]) / 2 : 29;
  var transitH = inputs.transitH !== undefined ? inputs.transitH
    : (snapshot.transitH !== undefined ? snapshot.transitH : profileTransit);
  var effectiveTransit = transitH + (inputs.deferH || 0); /* deferred urge = longer dwell */
  var bristolExplicit = inputs.bristol !== undefined ? inputs.bristol
    : (snapshot.bristol !== undefined ? snapshot.bristol : null);
  var bristol = bristolExplicit !== null ? bristolExplicit
    : (fieldValue(profile, 'stool_form_typical') !== null ? fieldValue(profile, 'stool_form_typical')
      : bristolFromTransit(effectiveTransit));
  if (bristolExplicit === null && inputs.deferH) {
    /* her typical form, firmed by the extra dwell — DERIVED rule */
    bristol = clamp(bristol - Math.floor(inputs.deferH / 12), 1, 7);
  }
  var sActive = FA.activePigments(clock, nowMin, 'stool', hooks);
  var sFa = FA.stoolAppearance({
    bristol: bristol, transitH: effectiveTransit, active: sActive,
    bileFlow: illness.bileFlow !== undefined ? illness.bileFlow : 1,
    steatorrhea: illness.steatorrhea ? 1 : 0,
    bloodUpper: illness.giBleedUpper ? 1 : 0,
    bloodLower: illness.giBleedLower ? 1 : 0
  });
  var sHex = sFa.hex, sDrivers = sFa.drivers.slice(), sFlags = (sFa.tags || []).slice();
  meds.forEach(function (m) {
    var r = MED_ROUTES[m];
    if (r && r.stool) { sHex = mixHex(sHex, r.stool, 0.7); sDrivers.push('medication route: ' + r.note); }
  });
  var sLabel = sFa.name;
  if (illness.giBleedUpper && sFa.consistency.indexOf('tarry') >= 0) {
    sLabel = 'black, tarry (melena)'; sFlags.push('melena', 'upper-GI blood flag');
  }
  if (illness.giBleedLower) sFlags.push('hematochezia-hook');
  if (illness.bileFlow !== undefined && illness.bileFlow < 1) sFlags.push('acholic-route');
  var stool = descriptor('stool', {
    hex: sHex, label: sLabel,
    consistency: sFa.consistency,
    viscosity: clamp(1.1 - sFa.water_fraction, 0.05, 0.55),
    chunkiness: BRISTOL_CHUNK[sFa.bristol - 1],
    opacity: 0.98,
    mechanism: sDrivers.join('; ') + ' | water fraction: ' + sFa.water_fraction_basis,
    confidence: 'DERIVED',
    drivers: sDrivers, flags: sFlags
  });
  stool.bristol = sFa.bristol;
  stool.water_fraction = sFa.water_fraction;
  stool.transit_h = Math.round(effectiveTransit * 10) / 10;

  /* ---------------- VOMIT ---------------- */
  var solid = inputs.solidFraction !== undefined ? inputs.solidFraction
    : (snapshot.gastricSolidFraction !== undefined ? snapshot.gastricSolidFraction : 0.45);
  var vFa = FA.vomitAppearance({
    solidFraction: solid,
    mealName: diet.mealName, mealHex: diet.mealHex,
    eventIndex: inputs.eventIndex || 0,
    blood: illness.vomitBlood || null
  });
  var vomit = descriptor('vomit', {
    hex: vFa.hex, label: vFa.name,
    consistency: vFa.consistency,
    viscosity: clamp(0.6 - solid * 0.45, 0.1, 0.6),
    chunkiness: solid,
    opacity: clamp(0.55 + 0.45 * solid, 0, 1),
    mechanism: vFa.drivers.join('; '),
    confidence: illness.vomitBlood ? 'MEASURED' : (vFa.bile_fraction > 0.3 ? 'MEASURED' : 'CONVENTION'),
    drivers: vFa.drivers,
    flags: illness.vomitBlood ? ['blood-hook:' + illness.vomitBlood] : []
  });
  vomit.bile_fraction = vFa.bile_fraction;
  vomit.solid_fraction = vFa.solid_fraction;

  /* ---------------- SEBUM (no acute route — by design) --------- */
  var sebFa = FA.sebumSurface({ sebumClass: inputs.sebumClass || fieldClass(profile, 'sebum_level_class') || 'typical' });
  var sebum = descriptor('sebum', {
    hex: '#E8D9A0', label: 'pale-yellow lipid film',
    consistency: 'surface film; sheen ' + sebFa.sheen + '; ' + sebFa.rebuild_h,
    viscosity: 0.6, chunkiness: 0, opacity: 0.25,
    mechanism: sebFa.drivers.join('; '),
    confidence: 'CONVENTION',
    drivers: sebFa.drivers, flags: ['no-acute-route']
  });
  sebum.sheen = sebFa.sheen;

  /* ---------------- SWEAT ---------------- */
  var swFa = FA.sweatAppearance({
    chromhidrosisClass: hooks.chromhidrosisClass,
    lipofuscinOxidation: hooks.lipofuscinOxidation,
    surfaceDyeHex: inputs.surfaceDyeHex
  });
  var sweat = descriptor('sweat', {
    hex: swFa.hex, label: swFa.name,
    consistency: 'watery; rate class ' + (fieldClass(profile, 'sweat_rate_class') || 'typical') + ' (rate driven by exertion axis, colour is not)',
    viscosity: 0.03, chunkiness: 0, opacity: 0.05,
    mechanism: swFa.drivers.join('; '),
    confidence: hooks.chromhidrosisClass !== 'none' ? 'MEASURED' : 'MEASURED',
    drivers: swFa.drivers,
    flags: hooks.chromhidrosisClass !== 'none' ? ['chromhidrosis:profile-gated'] : []
  });

  /* ---------------- SALIVA ---------------- */
  var salivaRate = fieldValue(profile, 'saliva_rate_class');
  var ropy = hydration < 0.5 || !!inputs.dryMouth;
  var saliva = descriptor('saliva', {
    hex: ropy ? '#E9EDE6' : '#F4F6F5', label: ropy ? 'ropy, viscous' : 'clear, watery',
    consistency: ropy ? 'mucous-dominant, ropy' : 'serous, watery',
    viscosity: ropy ? 0.45 : 0.06, chunkiness: 0, opacity: ropy ? 0.3 : 0.06,
    mechanism: 'saliva rate class ' + (fieldClass(profile, 'saliva_rate_class') || 'typical') +
      (salivaRate ? ' (' + salivaRate + ' L/day)' : '') +
      (ropy ? '; mucous fraction dominates at low hydration / sympathetic drive' : '; serous baseline'),
    confidence: 'DERIVED', drivers: [], flags: []
  });

  /* ---------------- CERVICAL MUCUS + DISCHARGE ----------------- */
  var dFa = FA.dischargeAppearance({ phase: phase, baselineMlDay: fieldValue(profile, 'discharge_baseline') });
  var mucusPattern = field(profile, 'cervical_mucus_pattern').value || {};
  var mucus = descriptor('cervical_mucus', {
    hex: dFa.hex, label: dFa.name,
    consistency: dFa.consistency,
    viscosity: phase === 'periovulatory' ? 0.15 : 0.55, chunkiness: 0,
    opacity: phase === 'periovulatory' ? 0.1 : 0.5,
    mechanism: dFa.drivers.join('; ') +
      (mucusPattern.ovulation_mg_per_day ? ' | her mucus pattern: ~' + mucusPattern.ovulation_mg_per_day + ' mg/day at ovulation, water ' +
        (mucusPattern.water_pct_range ? mucusPattern.water_pct_range.join('–') : '?') + '%' : ''),
    confidence: 'MEASURED', drivers: dFa.drivers, flags: []
  });
  var discharge = descriptor('discharge', {
    hex: dFa.hex, label: dFa.name,
    consistency: dFa.consistency,
    viscosity: mucus.viscosity, chunkiness: 0, opacity: mucus.opacity,
    mechanism: dFa.drivers.join('; '),
    confidence: 'MEASURED', drivers: dFa.drivers, flags: []
  });

  /* ---------------- SKENE (female ejaculate) ------------------- */
  var skFa = FA.skeneAppearance();
  var skene = descriptor('skene', {
    hex: skFa.hex, label: skFa.name,
    consistency: skFa.consistency,
    viscosity: 0.05, chunkiness: 0, opacity: 0.15,
    mechanism: skFa.drivers.join('; '),
    confidence: 'MEASURED', drivers: skFa.drivers, flags: []
  });

  /* ---------------- SEMEN (spec surface — profiled engine is female) */
  var semFa = FA.semenAppearance({
    abstinenceDays: inputs.abstinenceDays || 0,
    dilute: !!inputs.semenDilute,
    blood: illness.hematospermia || null,
    leukocytes: illness.leukocytospermia ? 1 : 0
  });
  var semDrivers = semFa.drivers.slice();
  semDrivers.push('diet colour/sweetness claims (e.g. pineapple): LORE — no controlled-trial evidence, excluded from mechanics');
  var semen = descriptor('semen', {
    hex: semFa.hex, label: semFa.name,
    consistency: semFa.consistency,
    viscosity: inputs.semenDilute ? 0.15 : 0.5, chunkiness: 0, opacity: 0.8,
    mechanism: semDrivers.join('; '),
    confidence: 'MEASURED', drivers: semDrivers,
    flags: illness.hematospermia ? ['hematospermia-hook'] : []
  });

  return {
    subject: subject,
    urine: urine, stool: stool, vomit: vomit, sebum: sebum, sweat: sweat,
    saliva: saliva, cervical_mucus: mucus, discharge: discharge,
    skene: skene, semen: semen
  };
}

function describeMaterial(profile, snapshot, inputs, material) {
  var all = describeMaterials(profile, snapshot, inputs);
  return all[material] || null;
}

export {
  describeMaterials, describeMaterial,
  bristolFromTransit, HYDRATION_BY_CLASS,
  PALETTES, DRIVERS, MED_ROUTES, CONSISTENCY_NOTES
};
export default {
  describeMaterials, describeMaterial,
  bristolFromTransit, HYDRATION_BY_CLASS,
  PALETTES, DRIVERS, MED_ROUTES, CONSISTENCY_NOTES
};
