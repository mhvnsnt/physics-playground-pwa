// Fluid Appearance Sweep — proof that colour + consistency are computed
// from state + profile + recent inputs, with real per-character variance.
// Run:  node docs/build-a-bitch/biology-runtime/sweep-fluid-appearance.mjs
// Writes sweep-fluid-appearance-swatches.html beside itself (colour proof
// rendered from the module's own hex outputs). Spec: ../FLUID-VARIANCE-SPEC.md
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import Bio from './body-state.mjs';
import * as FA from './fluid-appearance.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');
const load = (n) => JSON.parse(readFileSync(join(root, 'biology-profiles', n), 'utf8'));
const adri = load('adri-biology-profile-v1.json');
const megami = load('megami-biology-profile-v1.json');
const swatches = [];
const sw = (label, a) => { if (a && a.hex) swatches.push({ label, hex: a.hex }); };
const line = (label, a, extra) =>
  console.log(`  ${label.padEnd(46)} ${a.hex}  ${a.name}${a.consistency ? ' — ' + a.consistency : ''}${extra ? '  [' + extra + ']' : ''}\n      drivers: ${a.drivers.join('; ')}`);

/* ---------- 1. hydration → urine (the Armstrong ramp) ------------- */
console.log('\n== 1. URINE: hydration sweep (Armstrong scale, urochrome dilution) ==');
for (const h of [1.0, 0.85, 0.7, 0.55, 0.4, 0.25, 0.2]) {
  const a = FA.urineAppearance({ hydration: h });
  console.log(`  hydration ${h.toFixed(2)}  Armstrong ~${a.armstrong_level}  ${a.hex}  ${a.name}`);
  sw(`urine @ hydration ${h}`, a);
}

/* ---------- 2. three meals → three vomit colours ------------------ */
console.log('\n== 2. VOMIT: three meals in, three colours out (Adri, engine-driven) ==');
function vomitRun(meal) {
  const b = Bio.createBodyState(adri);
  for (let i = 0; i < 3; i++) b.eat(meal);           /* overfill past her hard limit + gag train = the documented trigger route */
  for (let i = 0; i < 10; i++) { b.applyGagStimulus(0.9, 1); for (let q = 0; q < 4; q++) b.tick(0.25); }
  for (let q = 0; q < 40; q++) b.tick(0.25);
  return b.events.filter((e) => e.type === 'expulsion');
}
const meals = [
  { label: 'beetroot meal (beet-red + betacyanin)', meal: { volume_ml: 900, fat_g: 20, fiber_g: 5, dominant_colour: 'beet-red', pigments: [{ id: 'betacyanin', dose: 1 }] } },
  { label: 'blue velvet cake meal (dye)', meal: { volume_ml: 900, fat_g: 25, fiber_g: 2, dominant_colour: 'blue-dye', colour_hex: '#2456C8', pigments: [{ id: 'dye_blue', dose: 1 }] } },
  { label: 'spinach meal (spinach-green)', meal: { volume_ml: 900, fat_g: 15, fiber_g: 9, dominant_colour: 'spinach-green', pigments: [{ id: 'chlorophyll', dose: 1 }] } },
];
for (const m of meals) {
  const ex = vomitRun(m.meal);
  console.log(` ${m.label}: ${ex.length} expulsions`);
  for (const e of ex) { line(`  event ${e.event_index} (${e.volume_ml} mL)`, e.appearance, `bile ${e.appearance.bile_fraction}`); sw(`vomit: ${m.label} #${e.event_index}`, e.appearance); }
}
console.log('  read: event 0 carries the meal colour; later events drain to biliverdin green as the bile fraction takes over.');

/* ---------- 3. the beeturia gate: same beets, two women ----------- */
console.log('\n== 3. BEETURIA GATE: identical beet meal, Adri vs Megami (as-shipped profiles) ==');
function beetDay(profile) {
  const b = Bio.createBodyState(profile, { initialRectalG: 300, initialBladderMl: 200 });
  b.eat({ volume_ml: 500, fat_g: 10, fiber_g: 6, dominant_colour: 'beet-red', pigments: [{ id: 'betacyanin', dose: 1 }] });
  for (let i = 0; i < 36; i++) b.tick(5);            /* 3 h: past the 2 h beeturia onset */
  const v = b.voidBladder();
  const r = b.releaseBowel();
  return { b, v, r };
}
for (const p of [adri, megami]) {
  const { b, v, r } = beetDay(p);
  console.log(` ${p.subject}: beeturiaSusceptible=${b.varianceHooks.beeturiaSusceptible} (${b.varianceHooks.beeturiaBasis})`);
  if (v) { line('  urine @ +3 h', v.appearance); sw(`${p.subject} urine after beets`, v.appearance); }
  if (r) { line('  stool @ +3 h', r.appearance); sw(`${p.subject} stool after beets`, r.appearance); }
}
console.log('  read: the urine gate is HERS (population 10–14%); the stool tint is NOT gated — both women show it.');

/* ---------- 4. surface completeness ------------------------------- */
console.log('\n== 4. SURFACE: discharge by phase / semen variants / sebum / sweat ==');
for (const ph of ['menses', 'follicular', 'periovulatory', 'luteal']) {
  const a = FA.dischargeAppearance({ phase: ph, baselineMlDay: 2.5 });
  line(`discharge: ${ph}`, a); sw(`discharge ${ph}`, a);
}
line('semen: baseline', FA.semenAppearance({}));
line('semen: 7 d abstinence', FA.semenAppearance({ abstinenceDays: 7 }));
line('semen: hematospermia fresh (hook)', FA.semenAppearance({ blood: 'fresh' }));
line('semen: hematospermia old (hook)', FA.semenAppearance({ blood: 'old' }));
line('semen: leukocytospermia (hook)', FA.semenAppearance({ leukocytes: true }));
for (const c of ['dry', 'typical', 'oily']) {
  const s = FA.sebumSurface({ sebumClass: c });
  console.log(`  sebum class ${c.padEnd(8)} sheen=${s.sheen}  ${s.film}`);
}
line('sweat: default', FA.sweatAppearance({}));
for (const ox of [0, 0.5, 1]) {
  const a = FA.sweatAppearance({ chromhidrosisClass: 'apocrine', lipofuscinOxidation: ox });
  line(`sweat: chromhidrosis oxidation ${ox}`, a); sw(`chromhidrotic sweat ox=${ox}`, a);
}

/* ---------- 5. chromhidrosis through the engine (profile-gated) --- */
console.log('\n== 5. ENGINE: chromhidrosis fires only when HER profile carries the class ==');
const chromProfile = JSON.parse(JSON.stringify(megami));
chromProfile.profile.chromhidrosis_class = { class: 'apocrine', value: null, confidence: 'sweep harness — set to prove the gate' };
const cb = Bio.createBodyState(chromProfile);
cb.setInputs({ exertion: 0.85 });
for (let i = 0; i < 30 && !cb.events.some((e) => e.type === 'sweat_onset'); i++) cb.tick(1, { exertion: 0.85 });
const so = cb.events.find((e) => e.type === 'sweat_onset');
if (so) { line('sweat_onset appearance (gated profile)', so.appearance); sw('engine sweat_onset (chromhidrosis profile)', so.appearance); }
const nb = Bio.createBodyState(megami);
nb.setInputs({ exertion: 0.85 });
for (let i = 0; i < 30 && !nb.events.some((e) => e.type === 'sweat_onset'); i++) nb.tick(1, { exertion: 0.85 });
const so2 = nb.events.find((e) => e.type === 'sweat_onset');
if (so2) line('sweat_onset appearance (Megami as-shipped)', so2.appearance);

/* ---------- swatch sheet ------------------------------------------ */
const cells = swatches.map((s) =>
  `  <figure><div style="background:${s.hex}"></div><figcaption>${s.label}<br><b>${s.hex}</b></figcaption></figure>`).join('\n');
writeFileSync(join(here, 'sweep-fluid-appearance-swatches.html'),
  `<!doctype html><meta charset="utf-8"><title>Fluid appearance sweep — swatches</title>
<style>body{font:14px system-ui;background:#111;color:#eee}div.grid{display:flex;flex-wrap:wrap;gap:10px}figure{margin:0;width:150px}figure div{height:64px;border:1px solid #555;border-radius:6px}figcaption{font-size:11px;margin-top:4px}</style>
<h1>Fluid appearance sweep — swatches rendered from the module's own hex outputs</h1>
<p>Generated by sweep-fluid-appearance.mjs — every colour below is an engine/module output, not a chosen palette.</p>
<div class="grid">\n${cells}\n</div>\n`);
console.log(`\nswatches written: sweep-fluid-appearance-swatches.html (${swatches.length} colours)`);
