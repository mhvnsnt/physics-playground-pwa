/* Physics Playground — LAB: Biology Runtime (fluid appearance layer).
 *
 * WHAT THIS IS: the low-level colour + consistency engine of the
 * materials layer. The FLUIDS-INVENTORY.md inventory says WHAT each
 * fluid is, how fast it is made and what fires it; this module says
 * WHAT IT LOOKS LIKE when it comes out — computed from the same inputs
 * the physiology runs on: her state (hydration, transit, cycle
 * phase), her profile (susceptibilities, classes) and her recent
 * INPUTS (meals and drinks carry pigment loads — beetroot,
 * B-vitamins, dyes — exactly as they carry fat and fibre).
 * STANDALONE by design: materials.mjs composes this module into the
 * public descriptor API, and this module imports nothing from the
 * engine — the wiring runs the other way: body-state.mjs imports
 * this module and decorates its events with these outputs at
 * emission (landed in PR #133 — see BIOLOGICAL-MATERIALS.md §11).
 *
 * Full parameter tables, sources and the design reads live in
 * docs/build-a-bitch/BIOLOGICAL-MATERIALS.md. Every colour below is an
 * anchor from that doc; mixing is linear in RGB (a documented
 * approximation — pigment mixing in a fluid column is not linear in
 * reality, but the anchors and the DRIVERS are the researched part).
 *
 * HONESTY RULES (binding, same as the inventory):
 *  - Sebum has NO acute route (INV §5): sebumSurface() takes no
 *    stress/exertion/arousal input, by design. It is a slow class
 *    descriptor only.
 *  - Blood states (hematuria, GI bleed, hematospermia) are INPUT
 *    HOOKS with default 0/'none'. The engine has no injury model;
 *    nothing here invents bleeding. They exist so a scene/state that
 *    legitimately sets them gets the researched appearance
 *    (acid hematin, melena, rust-brown old blood).
 *  - Chromhidrosis (coloured sweat) is case-report rare (StatPearls
 *    NBK554395): default OFF for every character; a profile must
 *    explicitly carry the class for it to exist.
 *  - Beeturia susceptibility is a population-sampled DESIGN seed
 *    (10–14% of people excrete betanin visibly in urine) unless her
 *    profile sets the field — for real-person-based characters this
 *    is a fictional game attribute, not a claim about the person.
 *  - Stool water fraction by Bristol type is a DERIVED mapping
 *    (stool form ↔ water content/transit, Lewis & Heaton 1997) and
 *    is labelled DERIVED wherever it surfaces.
 */

'use strict';

/* ---------- colour utils (RGB mixing; anchors are the data) ----- */
function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
function hexToRgb(hex) {
  var h = String(hex).replace('#', '');
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}
function rgbToHex(rgb) {
  return '#' + rgb.map(function (v) { return clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0'); }).join('').toUpperCase();
}
function mixRgb(a, b, t) {
  t = clamp(t, 0, 1);
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
}
function rgbToHsl(rgb) {
  var r = rgb[0] / 255, g = rgb[1] / 255, b = rgb[2] / 255;
  var mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, h = 0, s = 0;
  if (mx !== mn) {
    var d = mx - mn;
    s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
    if (mx === r) h = ((g - b) / d + (g < b ? 6 : 0));
    else if (mx === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
  }
  return [Math.round(h), Math.round(s * 100) / 100, Math.round(l * 100) / 100];
}
function appearance(name, rgb, extra) {
  var out = { name: name, hex: rgbToHex(rgb), rgb: rgb.map(function (v) { return Math.round(v); }), hsl: rgbToHsl(rgb), drivers: [] };
  if (extra) for (var k in extra) out[k] = extra[k];
  return out;
}

/* ---------- meal colour names already used by the engine -------- */
/* body-state meals carry dominant_colour as a NAME ('tomato-red'…).
 * This table gives those names physical anchors; a meal may also
 * carry colour_hex directly, which wins. */
var MEAL_COLOUR_HEX = {
  'oat-brown': '#9A7B4F', 'garden-green': '#4E7A2E', 'tomato-red': '#B33A26',
  'bile-green': '#5A7A1E', 'mixed': '#8A6D4B', 'clear': '#E6E1CE',
  'beet-red': '#A4133C', 'turmeric-gold': '#D9A41B', 'berry-purple': '#5B2A6E',
  'charcoal-black': '#1E1E1E', 'blue-dye': '#2456C8', 'curry-orange': '#C97A24',
  'spinach-green': '#3E6B2F', 'berry-pink': '#C23B6E'
};
function mealHex(name, explicitHex) {
  if (explicitHex) return explicitHex;
  return MEAL_COLOUR_HEX[name] || MEAL_COLOUR_HEX['mixed'];
}

/* ---------- dietary / systemic PIGMENT loads -------------------- */
/* The variance engine's input vocabulary. A meal/drink declares
 * pigments: [{id, dose 0..1}]; the body clock ages them; each
 * pigment tints the fluids in its `targets` while its window runs.
 * onset_h = time to visible effect, clear_h = fully cleared by.
 * Sources per entry: BIOLOGICAL-MATERIALS.md §2 + Appendix A. */
var PIGMENTS = {
  betacyanin: { /* beetroot / red dragon fruit — betanin */
    label: 'betacyanin (beetroot / red dragon fruit)',
    urine: '#CE3366', stool: '#A4133C', onsetH: 2, clearH: 36,
    urineGated: true, /* beeturia: only ~10–14% excrete it visibly in urine; stool tint is NOT gated */
    note: 'pseudohematuria/pseudohematochezia — pigment, not blood (case-report + clinical reviews)'
  },
  riboflavin: { /* vitamin B2 / B-complex / energy drinks */
    label: 'riboflavin (vitamin B2)',
    urine: '#DDE82A', onsetH: 0.5, clearH: 6, urineGated: false,
    note: 'fluorescent yellow-green; excreted surplus, overrides the hydration read while active'
  },
  anthocyanin: { /* blackberries, blueberries, rhubarb, ube, red cabbage */
    label: 'anthocyanin (dark berries / rhubarb / ube)',
    urine: '#B04A6E', stool: '#45304E', onsetH: 3, clearH: 30, urineGated: false,
    note: 'urine tint is pH-dependent (pink-red in alkaline urine); stool goes blue-purple/dark'
  },
  chlorophyll: { /* leafy greens, matcha, spirulina, green dye */
    label: 'chlorophyll / green food colour',
    stool: '#3E6B2F', onsetH: 6, clearH: 48, urineGated: false,
    note: 'stool green on top of the fast-transit biliverdin route'
  },
  curcumin: { /* turmeric / curry */
    label: 'curcumin (turmeric)',
    urine: '#E3C93B', stool: '#C9A227', onsetH: 2, clearH: 24, urineGated: false,
    note: 'mild yellow deepening of both'
  },
  carotene: { /* carrots, sweet potato, squash — chronic loads */
    label: 'carotene (carrot / sweet potato)',
    urine: '#E8A33D', stool: '#C77B3A', onsetH: 6, clearH: 48, urineGated: false,
    note: 'orange tint; sustained excess also yellows skin (carotenemia — chronic, not acute)'
  },
  dye_blue: { /* FD&C Blue 1 class / methylene-blue class colourants */
    label: 'blue colourant (FD&C Blue 1 class)',
    urine: '#2E6E8E', stool: '#2F5D50', onsetH: 1, clearH: 24, urineGated: false,
    note: 'the documented blue-green urine/stool route — the vivid end of the real variance range'
  },
  dye_red: { /* Red 40 class colourants, red drinks/cakes */
    label: 'red colourant (Red 40 class)',
    urine: '#C23B4E', stool: '#B03030', onsetH: 2, clearH: 36, urineGated: false,
    note: 'documented red stool/urine mimic of blood at high dose'
  },
  charcoal: { /* activated charcoal */
    label: 'activated charcoal',
    stool: '#191919', onsetH: 6, clearH: 48, urineGated: false,
    note: 'uniform black stool — a melena confounder, texture stays formed (not tarry)'
  },
  iron_bismuth: { /* iron supplements, bismuth subsalicylate */
    label: 'iron / bismuth',
    stool: '#232323', onsetH: 8, clearH: 60, urineGated: false,
    note: 'black-green stool — the classic benign melena mimic (clinical teaching)'
  },
  senna: { /* senna / cascara laxative class */
    label: 'senna-class anthraquinones',
    urine: '#A67C2E', onsetH: 4, clearH: 24, urineGated: false,
    note: 'yellow-brown urine, pink in alkaline urine (StatPearls urinalysis table)'
  }
};
function pigmentDef(id) { return PIGMENTS[id] || null; }

/* Trapezoid window: ramps in over onset, holds, decays to clear. */
function pigmentStrengthAt(entry, tMin) {
  var def = PIGMENTS[entry.id];
  if (!def) return 0;
  var ageH = (tMin - entry.atMin) / 60;
  if (ageH < 0 || ageH > def.clearH) return 0;
  var dose = entry.dose === undefined ? 1 : entry.dose;
  var up = def.onsetH <= 0 ? 1 : clamp(ageH / def.onsetH, 0, 1);
  var down = clamp((def.clearH - ageH) / (def.clearH * 0.4), 0, 1);
  return dose * Math.min(up, down);
}
/* Active pigment tints for one target fluid ('urine'|'stool').
 * Returns [{id, hex, strength, note}] — urine betacyanin is gated
 * by HER susceptibility hook; stool betacyanin is not. */
function activePigments(clock, tMin, target, hooks) {
  var out = [];
  for (var i = 0; i < (clock || []).length; i++) {
    var e = clock[i], def = PIGMENTS[e.id];
    if (!def || !def[target]) continue;
    var s = pigmentStrengthAt(e, tMin);
    if (s <= 0.01) continue;
    if (target === 'urine' && def.urineGated && !(hooks && hooks.beeturiaSusceptible)) continue;
    out.push({ id: e.id, hex: def[target], strength: Math.round(s * 100) / 100, note: def.note });
  }
  return out;
}

/* ---------- per-character variance HOOKS ------------------------ */
/* Read from her biology-profile/v1 fields when present; otherwise
 * sampled ONCE from the population figure and frozen (seeded by
 * subject, same hash the engine uses) — a DESIGN seed, flagged as
 * such in the returned basis strings. */
function hashSeed(str) {
  var h = 2166136261;
  for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
function fieldOf(profileJson, key) {
  var f = profileJson && profileJson.profile && profileJson.profile[key];
  return f || undefined;
}
function deriveVarianceHooks(profileJson, subject) {
  var beet = fieldOf(profileJson, 'beeturia_susceptible');
  var susceptible, basis;
  if (beet && beet.value !== null && beet.value !== undefined) {
    susceptible = !!beet.value; basis = 'profile field beeturia_susceptible';
  } else {
    susceptible = (hashSeed(String(subject || 'character')) % 1000) < 120;
    basis = 'DESIGN seed from population 10–14% beeturia prevalence (profile field absent)';
  }
  var chrom = fieldOf(profileJson, 'chromhidrosis_class');
  var chromClass = (chrom && (chrom.class || chrom.value)) || 'none';
  var ox = fieldOf(profileJson, 'lipofuscin_oxidation');
  return {
    beeturiaSusceptible: susceptible,
    beeturiaBasis: basis,
    chromhidrosisClass: chromClass, /* 'none' unless her profile says otherwise — case-report rare */
    lipofuscinOxidation: (ox && typeof ox.value === 'number') ? ox.value : 0.5
  };
}

/* ---------- URINE ------------------------------------------------ */
/* Base ramp = the Armstrong 8-point urine colour scale (Armstrong
 * et al. 1994), RGB anchors as adapted by Hahn et al. (Södersjukhuset
 * photographic lab values, republished open-access in Front Nutr
 * 2021). The engine's hydration state (0.2..1) maps onto the scale:
 * colour is urochrome at ~constant production diluted by water —
 * the scale position IS the concentration read. */
var ARMSTRONG_RGB = [
  [255, 255, 199], [255, 251, 186], [255, 249, 164], [255, 232, 77],
  [245, 227, 157], [229, 201, 135], [207, 159, 72], [147, 140, 74]
];
var ARMSTRONG_NAMES = ['pale straw', 'pale straw-yellow', 'straw yellow', 'yellow', 'dark yellow', 'amber', 'dark amber', 'brown-amber'];
function armstrong(hydration) {
  var pos = clamp((1 - clamp(hydration, 0.2, 1)) / 0.8, 0, 1) * 7; /* hydration 1 → level 1, 0.2 → level 8 */
  var lo = Math.floor(pos), hi = Math.min(7, lo + 1), t = pos - lo;
  return { rgb: mixRgb(ARMSTRONG_RGB[lo], ARMSTRONG_RGB[hi], t), level: Math.round(pos) + 1 };
}
/* opts: { hydration, active:[{hex,strength,id,note}], menses,
 * dilute (squirt fluid — Salama 2015: bladder fluid emptied during
 * arousal is DILUTE, near-clear), blood 0..1 (hook, default 0),
 * bilirubin 0..1 (hook, default 0 — cholestasis-class dark tea +
 * yellow foam) } */
function urineAppearance(opts) {
  opts = opts || {};
  var hydration = opts.dilute ? Math.max(opts.hydration || 0.65, 0.97) : (opts.hydration === undefined ? 0.65 : opts.hydration);
  var base = armstrong(hydration);
  var rgb = base.rgb;
  var drivers = ['urochrome concentration — Armstrong level ~' + base.level + (opts.dilute ? ' (dilute: arousal-emptied bladder fluid, Salama 2015)' : '')];
  var active = opts.active || [];
  for (var i = 0; i < active.length; i++) {
    rgb = mixRgb(rgb, hexToRgb(active[i].hex), clamp(active[i].strength * 0.85, 0, 0.9));
    drivers.push('pigment: ' + active[i].id + ' @' + active[i].strength);
  }
  if (opts.menses) { rgb = mixRgb(rgb, hexToRgb('#C98A7A'), 0.18); drivers.push('menstrual contamination tinge (documented urinalysis confounder)'); }
  if (opts.bilirubin) { rgb = mixRgb(rgb, hexToRgb('#7A4A16'), clamp(opts.bilirubin, 0, 1) * 0.8); drivers.push('bilirubinuria hook — dark tea colour, yellow foam'); }
  if (opts.blood) { rgb = mixRgb(rgb, hexToRgb('#9E2B25'), clamp(opts.blood, 0, 1) * 0.75); drivers.push('hematuria hook (input-set, not modelled)'); }
  var name = ARMSTRONG_NAMES[base.level - 1];
  if (active.length) name = active[active.length - 1].id + '-tinted ' + name;
  if (opts.dilute) name = 'near-clear dilute';
  return appearance(name, rgb, {
    armstrong_level: base.level,
    turbidity: opts.bilirubin ? 0.3 : 0.05,
    foam: opts.bilirubin ? 'yellow (bilirubin)' : 'white, transient',
    drivers: drivers
  });
}

/* ---------- STOOL ------------------------------------------------ */
/* Base colour is the bile-pigment pathway: bile enters green-yellow
 * (bilirubin/biliverdin); colonic bacteria reduce it to brown
 * stercobilin. Transit time sets how complete the reduction is —
 * fast transit keeps green/yellow, slow transit darkens. Form is the
 * Bristol type (Lewis & Heaton 1997); water fraction by type is a
 * DERIVED mapping. bileFlow<1 = the acholic route (no pigment
 * reaches the gut → clay). steatorrhea = unabsorbed fat: pale,
 * greasy, floating. Blood hooks: upper (digested in transit →
 * melena, black + tarry) vs lower (red, streaked). */
var BRISTOL_TEXTURE = ['separate hard lumps', 'sausage-shaped but lumpy', 'sausage with surface cracks', 'smooth soft sausage', 'soft blobs, clear-cut edges', 'fluffy mushy pieces', 'watery, no solid pieces'];
var BRISTOL_WATER = [0.62, 0.66, 0.70, 0.75, 0.80, 0.86, 0.93]; /* DERIVED mapping, flagged */
function stoolAppearance(opts) {
  opts = opts || {};
  var bristol = clamp(Math.round(opts.bristol || 4), 1, 7);
  var transitH = opts.transitH === undefined ? 29 : opts.transitH;
  var reduction = clamp((transitH - 6) / 30, 0, 1); /* biliverdin-green → stercobilin-brown completeness */
  var rgb = mixRgb(hexToRgb('#7A7A2E'), hexToRgb('#6B4226'), reduction);
  if (transitH > 45) rgb = mixRgb(rgb, hexToRgb('#3E2723'), clamp((transitH - 45) / 40, 0, 0.5)); /* long colonic dwell darkens further */
  var drivers = ['stercobilin from bilirubin reduction (transit ' + Math.round(transitH) + ' h)'];
  var bileFlow = opts.bileFlow === undefined ? 1 : opts.bileFlow;
  if (bileFlow < 1) {
    rgb = mixRgb(rgb, hexToRgb('#B3A58C'), (1 - bileFlow) * 0.9);
    drivers.push('acholic route: bile pigment not reaching the gut → clay (bileFlow ' + bileFlow + ')');
  }
  var active = opts.active || [];
  for (var i = 0; i < active.length; i++) {
    rgb = mixRgb(rgb, hexToRgb(active[i].hex), clamp(active[i].strength * 0.8, 0, 0.9));
    drivers.push('pigment: ' + active[i].id + ' @' + active[i].strength);
  }
  var consistency = BRISTOL_TEXTURE[bristol - 1];
  var tags = [];
  if (opts.steatorrhea) {
    rgb = mixRgb(rgb, hexToRgb('#D6BC7A'), clamp(opts.steatorrhea, 0, 1) * 0.75);
    consistency += ', greasy and bulky'; tags.push('floats', 'oily sheen', 'hard to flush');
    drivers.push('steatorrhea hook: unabsorbed fat (input-set)');
  }
  if (opts.bloodUpper) {
    var mel = clamp(opts.bloodUpper, 0, 1) * clamp((transitH - 8) / 20, 0.25, 1); /* needs dwell time to digest */
    rgb = mixRgb(rgb, hexToRgb('#17120E'), mel * 0.95);
    if (mel > 0.4) { consistency = 'tarry, sticky (melena)'; tags.push('tarry'); }
    drivers.push('upper-GI blood hook: acid/enzyme-digested → melena (input-set)');
  }
  if (opts.bloodLower) {
    rgb = mixRgb(rgb, hexToRgb('#8E2323'), clamp(opts.bloodLower, 0, 1) * 0.45);
    tags.push('red streaking (hematochezia hook)');
    drivers.push('lower-GI blood hook: undigested red (input-set)');
  }
  return appearance('bristol-' + bristol + ' stool', rgb, {
    bristol: bristol,
    consistency: consistency,
    water_fraction: BRISTOL_WATER[bristol - 1],
    water_fraction_basis: 'DERIVED from Bristol form ↔ water/transit relation (Lewis & Heaton 1997)',
    tags: tags,
    drivers: drivers
  });
}

/* ---------- VOMIT ------------------------------------------------ */
/* Vomitus = the meal, partly digested: the solid fraction keeps the
 * meal's colour, the liquid fraction trends to gastric fluid, and
 * as the stomach empties the bile fraction takes over (biliverdin
 * green — the engine already flips later/low-solid events to
 * 'bile-green'; here it becomes a continuous mix). Blood hooks:
 * 'coffee' = blood + gastric acid → acid hematin, dark granular;
 * 'fresh' = bright red hematemesis. Dyes in the meal pass straight
 * through — the meal colour_hex IS the dye route. */
function vomitAppearance(opts) {
  opts = opts || {};
  var solid = opts.solidFraction === undefined ? 0.45 : opts.solidFraction;
  var meal = hexToRgb(mealHex(opts.mealName, opts.mealHex));
  var rgb = mixRgb(hexToRgb('#CFC493'), meal, clamp(0.35 + solid * 0.65, 0, 1)); /* liquid part = pale gastric fluid */
  var drivers = ['meal colour (' + (opts.mealName || 'mixed') + ') at solid fraction ' + Math.round(solid * 100) / 100];
  var bileFrac = opts.eventIndex > 0 ? clamp(0.45 + 0.25 * opts.eventIndex, 0, 0.9)
    : (solid < 0.25 ? 0.55 : 0.12);
  rgb = mixRgb(rgb, hexToRgb('#66751F'), bileFrac);
  if (bileFrac > 0.3) drivers.push('bile fraction ' + Math.round(bileFrac * 100) / 100 + ' (biliverdin green)');
  var texture = solid > 0.5 ? 'chunky, recognisable food solids' : (solid > 0.2 ? 'mixed solids in fluid' : 'watery fluid');
  if (opts.blood === 'coffee') {
    rgb = mixRgb(rgb, hexToRgb('#2E1B10'), 0.7);
    texture = 'granular, coffee-ground (acid hematin)';
    drivers.push('blood + gastric acid → acid hematin hook (input-set)');
  } else if (opts.blood === 'fresh') {
    rgb = mixRgb(rgb, hexToRgb('#9E1B1B'), 0.5);
    texture += ', blood-streaked';
    drivers.push('fresh blood hook — bright red hematemesis (input-set)');
  }
  return appearance('vomitus', rgb, {
    solid_fraction: Math.round(solid * 100) / 100,
    bile_fraction: Math.round(bileFrac * 100) / 100,
    consistency: texture,
    drivers: drivers
  });
}

/* ---------- GENITAL FLUIDS --------------------------------------- */
/* Skene (female ejaculate): small-volume, clear-to-milky — distinct
 * from squirting, which is bladder fluid and reuses urineAppearance
 * with dilute:true (INV §8). */
function skeneAppearance() {
  return appearance('clear-translucent', hexToRgb('#EFEDE6'), {
    consistency: 'thin, watery; 1–4 mL class volumes',
    drivers: ['Skene gland secretion — distinct from bladder-origin squirting (INV §8, Pastor 2017 review)']
  });
}
/* Vaginal discharge baseline by cycle phase (INV §7): the mucus
 * clock the engine already runs (cyclePhase) rendered as colour +
 * consistency. Arousal transudate itself is clear (INV §6). */
function dischargeAppearance(opts) {
  opts = opts || {};
  var table = {
    menses: { name: 'menstrual flow', hex: '#7A2E22', consistency: 'fluid blood + shed lining, flow varies by day', drivers: ['menses phase of her cycle clock'] },
    follicular: { name: 'creamy white', hex: '#EFE7D2', consistency: 'creamy, sticky, low stretch', drivers: ['post-menses progesterone-type mucus rebuilding (INV §7)'] },
    periovulatory: { name: 'clear egg-white', hex: '#F7F4EC', consistency: 'clear, slippery, stretchy — spinnbarkeit 3–5 cm (to 8+)', drivers: ['oestrogen peak: water content ~98%, fertile-type mucus (INV §7)'] },
    luteal: { name: 'thick white', hex: '#F2EFE6', consistency: 'thick, tacky plug, low volume', drivers: ['progesterone-dominant luteal mucus (INV §7)'] }
  };
  var t = table[opts.phase] || table.follicular;
  var out = appearance(t.name, hexToRgb(t.hex), { consistency: t.consistency, drivers: t.drivers.slice() });
  if (opts.baselineMlDay) out.drivers.push('her discharge_baseline: ' + opts.baselineMlDay + ' mL/day class');
  return out;
}
/* Semen (INV §14) — module-level completeness: the body-state
 * engine is profiled on women, so this is spec/sweep surface, not
 * an engine event. Colour drivers: abstinence ageing (faint yellow
 * cast), urine admixture, hematospermia (fresh pink-red → oxidised
 * rust-brown), leukocytospermia (yellow-green, infection hook). */
function semenAppearance(opts) {
  opts = opts || {};
  var rgb = hexToRgb('#ECEAE4');
  var drivers = ['seminal plasma: whitish-grey opalescent baseline'];
  var abst = opts.abstinenceDays || 0;
  if (abst > 2) { rgb = mixRgb(rgb, hexToRgb('#E3D9A8'), clamp((abst - 2) / 8, 0, 0.5)); drivers.push('aged fluid after ' + abst + ' d abstinence — faint yellow cast'); }
  if (opts.dilute) { rgb = mixRgb(rgb, hexToRgb('#F4F4F2'), 0.5); drivers.push('frequent-ejaculation dilution — clearer, thinner'); }
  if (opts.blood === 'fresh') { rgb = mixRgb(rgb, hexToRgb('#C47474'), 0.55); drivers.push('hematospermia hook: fresh blood — pink-red (input-set)'); }
  if (opts.blood === 'old') { rgb = mixRgb(rgb, hexToRgb('#7A4A3A'), 0.6); drivers.push('hematospermia hook: oxidised old blood — rust-brown (input-set)'); }
  if (opts.leukocytes) { rgb = mixRgb(rgb, hexToRgb('#B9BC5E'), 0.5); drivers.push('leukocytospermia hook: yellow-green (input-set)'); }
  var out = appearance('semen', rgb, { drivers: drivers });
  out.consistency = opts.dilute ? 'thin, watery' : 'gel-like on emission, liquefies in 15–30 min (PSA-driven)';
  return out;
}

/* ---------- SKIN SURFACE: sebum + sweat -------------------------- */
/* Sebum: slow endocrine class descriptor ONLY (INV §5 honesty rule
 * — this function accepts no acute input because physiology has
 * none). Colour note: sebum itself is a pale-yellow oil; what a
 * renderer needs is the SHEEN level and film rebuild time. */
function sebumSurface(opts) {
  opts = opts || {};
  var map = { absent: 0.05, dry: 0.2, low: 0.3, typical: 0.5, high: 0.75, oily: 0.9 };
  var sheen = map[opts.sebumClass] !== undefined ? map[opts.sebumClass] : 0.5;
  return {
    sheen: sheen,
    film: 'pale-yellow lipid film (#E8D9A0 at full coat)',
    rebuild_h: 'surface film restored 1–2 h after degreasing (reservoir delivery, INV §5)',
    drivers: ['sebum_level_class: ' + (opts.sebumClass || 'typical') + ' — slow endocrine variable; NO acute modulation exists (INV §5)']
  };
}
/* Sweat: colourless by default. Coloured sweat exists in exactly
 * three documented forms (StatPearls NBK554395): apocrine
 * chromhidrosis (oxidised lipofuscin: yellow → green → blue →
 * black with oxidation state), eccrine chromhidrosis (ingested
 * water-soluble pigments/dyes excreted in sweat) and
 * pseudochromhidrosis (surface chromogens). All are hooks: the
 * apocrine form needs HER profile class; the eccrine form rides
 * the same pigment vocabulary as urine/stool. */
var LIPOFUSCIN_RAMP = ['#D9B23A', '#8A8A3A', '#5F7A3A', '#33536E', '#1C2733'];
function sweatAppearance(opts) {
  opts = opts || {};
  if (opts.chromhidrosisClass && opts.chromhidrosisClass !== 'none') {
    var ox = clamp(opts.lipofuscinOxidation === undefined ? 0.5 : opts.lipofuscinOxidation, 0, 1);
    var pos = ox * (LIPOFUSCIN_RAMP.length - 1), lo = Math.floor(pos), hi = Math.min(LIPOFUSCIN_RAMP.length - 1, lo + 1);
    var rgb = mixRgb(hexToRgb(LIPOFUSCIN_RAMP[lo]), hexToRgb(LIPOFUSCIN_RAMP[hi]), pos - lo);
    return appearance('chromhidrotic sweat', rgb, {
      drivers: ['apocrine chromhidrosis: oxidised lipofuscin at oxidation ' + ox + ' (StatPearls NBK554395) — profile-gated, case-report rare']
    });
  }
  if (opts.surfaceDyeHex) {
    return appearance('surface-tinted sweat', hexToRgb(opts.surfaceDyeHex), {
      drivers: ['pseudochromhidrosis hook: colourless sweat tinted by a surface chromogen (input-set)']
    });
  }
  return appearance('colourless', hexToRgb('#F2F5F4'), {
    drivers: ['eccrine/apocrine sweat is colourless; odour develops only via skin bacteria on apocrine secretion (INV §4)']
  });
}

export {
  MEAL_COLOUR_HEX, mealHex, PIGMENTS, pigmentDef, pigmentStrengthAt, activePigments,
  deriveVarianceHooks, ARMSTRONG_RGB, ARMSTRONG_NAMES,
  urineAppearance, stoolAppearance, vomitAppearance,
  skeneAppearance, dischargeAppearance, semenAppearance,
  sebumSurface, sweatAppearance
};
export default {
  MEAL_COLOUR_HEX, mealHex, PIGMENTS, pigmentDef, pigmentStrengthAt, activePigments,
  deriveVarianceHooks, ARMSTRONG_RGB, ARMSTRONG_NAMES,
  urineAppearance, stoolAppearance, vomitAppearance,
  skeneAppearance, dischargeAppearance, semenAppearance,
  sebumSurface, sweatAppearance
};
