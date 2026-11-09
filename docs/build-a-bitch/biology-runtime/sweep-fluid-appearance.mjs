// Fluid Appearance Sweep — proof that colour + consistency are computed
// from state + profile + recent inputs, with real per-character variance.
// STANDALONE: exercises the materials layer (materials.mjs composing
// fluid-appearance.mjs) directly — no body-state wiring required.
// Run:  node docs/build-a-bitch/biology-runtime/sweep-fluid-appearance.mjs
// Writes sweep-fluid-appearance-swatches.html beside itself (colour proof
// rendered from the layer's own hex outputs). Spec: ../BIOLOGICAL-MATERIALS.md
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as FA from './fluid-appearance.mjs';
import { describeMaterials } from './materials.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');
const load = (n) => JSON.parse(readFileSync(join(root, 'biology-profiles', n), 'utf8'));
const adri = load('adri-biology-profile-v1.json');
const megami = load('megami-biology-profile-v1.json');
const swatches = [];
const sw = (label, hex) => { if (hex) swatches.push({ label, hex }); };
const lineFA = (label, a, extra) =>
  console.log(`  ${label.padEnd(46)} ${a.hex}  ${a.name}${a.consistency ? ' — ' + a.consistency : ''}${extra ? '  [' + extra + ']' : ''}\n      drivers: ${a.drivers.join('; ')}`);
const lineMat = (label, d, extra) =>
  console.log(`  ${label.padEnd(46)} ${d.colour_hex}  ${d.colour_label} — ${d.consistency_class}${extra ? '  [' + extra + ']' : ''}\n      mechanism: ${d.mechanism}`);

/* ---------- 1. hydration → urine (the Armstrong ramp) ------------- */
console.log('\n== 1. URINE: hydration sweep (Armstrong scale, urochrome dilution) ==');
for (const h of [1.0, 0.85, 0.7, 0.55, 0.4, 0.25, 0.2]) {
  const a = FA.urineAppearance({ hydration: h });
  console.log(`  hydration ${h.toFixed(2)}  Armstrong ~${a.armstrong_level}  ${a.hex}  ${a.name}`);
  sw(`urine @ hydration ${h}`, a.hex);
}

/* ---------- 2. three meals → three vomit series ------------------- */
console.log('\n== 2. VOMIT: three dyed meals, expulsion series (Adri, materials layer) ==');
const meals = [
  { label: 'beetroot meal (beet-red)', diet: { mealName: 'beet-red', mealHex: '#A4133C' } },
  { label: 'blue velvet cake meal (dye)', diet: { mealName: 'blue-dye', mealHex: '#2456C8' } },
  { label: 'spinach meal (spinach-green)', diet: { mealName: 'spinach-green', mealHex: '#3E6B2F' } },
];
const seriesSolids = [0.5, 0.25, 0.08];
for (const m of meals) {
  console.log(` ${m.label}:`);
  seriesSolids.forEach((solid, idx) => {
    const d = describeMaterials(adri, {}, { diet: m.diet, solidFraction: solid, eventIndex: idx }).vomit;
    lineMat(`  event ${idx} (solids ${solid})`, d, `bile ${d.bile_fraction}`);
    sw(`vomit: ${m.label} #${idx}`, d.colour_hex);
  });
}
console.log('  read: event 0 carries the meal colour; later events drain to biliverdin green as the bile fraction takes over.');

/* ---------- 3. the beeturia gate: same beets, two women ----------- */
console.log('\n== 3. BEETURIA GATE: identical beet intake, Adri vs Megami (as-shipped profiles) ==');
const beetInputs = { nowMin: 180, diet: { pigments: [{ id: 'betacyanin', dose: 1, atMin: 0 }] } };
for (const p of [adri, megami]) {
  const hooks = FA.deriveVarianceHooks(p, p.subject);
  console.log(` ${p.subject}: beeturiaSusceptible=${hooks.beeturiaSusceptible} (${hooks.beeturiaBasis})`);
  const d = describeMaterials(p, {}, beetInputs);
  lineMat('  urine @ +3 h', d.urine);
  lineMat('  stool @ +3 h', d.stool);
  sw(`${p.subject} urine after beets`, d.urine.colour_hex);
  sw(`${p.subject} stool after beets`, d.stool.colour_hex);
}
console.log('  read: the urine gate is HERS (population 10–14%); the stool tint is NOT gated — both women show it.');

/* ---------- 4. surface completeness ------------------------------- */
console.log('\n== 4. SURFACE: discharge by phase / semen variants / sebum / sweat ==');
for (const ph of ['menses', 'follicular', 'periovulatory', 'luteal']) {
  const a = FA.dischargeAppearance({ phase: ph, baselineMlDay: 2.5 });
  lineFA(`discharge: ${ph}`, a); sw(`discharge ${ph}`, a.hex);
}
lineFA('semen: baseline', FA.semenAppearance({}));
lineFA('semen: 7 d abstinence', FA.semenAppearance({ abstinenceDays: 7 }));
lineFA('semen: hematospermia fresh (hook)', FA.semenAppearance({ blood: 'fresh' }));
lineFA('semen: hematospermia old (hook)', FA.semenAppearance({ blood: 'old' }));
lineFA('semen: leukocytospermia (hook)', FA.semenAppearance({ leukocytes: true }));
for (const c of ['dry', 'typical', 'oily']) {
  const s = FA.sebumSurface({ sebumClass: c });
  console.log(`  sebum class ${c.padEnd(8)} sheen=${s.sheen}  ${s.film}`);
}
lineFA('sweat: default', FA.sweatAppearance({}));
for (const ox of [0, 0.5, 1]) {
  const a = FA.sweatAppearance({ chromhidrosisClass: 'apocrine', lipofuscinOxidation: ox });
  lineFA(`sweat: chromhidrosis oxidation ${ox}`, a); sw(`chromhidrotic sweat ox=${ox}`, a.hex);
}

/* ---------- 5. per-character divergence, identical inputs --------- */
console.log('\n== 5. DIVERGENCE: Adri vs Megami, identical inputs, different materials ==');
for (const p of [adri, megami]) {
  const d = describeMaterials(p, {}, {});
  lineMat(`${p.subject} stool`, d.stool, `Bristol ${d.stool.bristol}, transit ${d.stool.transit_h} h`);
  lineMat(`${p.subject} urine`, d.urine, `Armstrong ${d.urine.armstrong_level}`);
  console.log(`  ${`${p.subject} sebum`.padEnd(46)} sheen=${d.sebum.sheen}  ${d.sebum.colour_label}`);
  sw(`${p.subject} stool (baseline)`, d.stool.colour_hex);
}

/* ---------- swatch sheet ------------------------------------------ */
const cells = swatches.map((s) =>
  `  <figure><div style="background:${s.hex}"></div><figcaption>${s.label}<br><b>${s.hex}</b></figcaption></figure>`).join('\n');
writeFileSync(join(here, 'sweep-fluid-appearance-swatches.html'),
  `<!doctype html><meta charset="utf-8"><title>Fluid appearance sweep — swatches</title>
<style>body{font:14px system-ui;background:#111;color:#eee}div.grid{display:flex;flex-wrap:wrap;gap:10px}figure{margin:0;width:150px}figure div{height:64px;border:1px solid #555;border-radius:6px}figcaption{font-size:11px;margin-top:4px}</style>
<h1>Fluid appearance sweep — swatches rendered from the materials layer's own hex outputs</h1>
<p>Generated by sweep-fluid-appearance.mjs — every colour below is a module output (materials.mjs / fluid-appearance.mjs), not a chosen palette.</p>
<div class="grid">\n${cells}\n</div>\n`);
console.log(`\nswatches written: sweep-fluid-appearance-swatches.html (${swatches.length} colours)`);
