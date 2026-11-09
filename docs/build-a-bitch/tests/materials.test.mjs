// Biology Variance Expansion — materials layer checks.
// Run: node docs/build-a-bitch/tests/materials.test.mjs
// Anchors are the researched ones from BIOLOGICAL-MATERIALS.md:
// bile takeover across an expulsion series, the demo's lime-green
// expulsion, melena, riboflavin urine, transit/defer → Bristol,
// per-profile divergence, the sebum no-acute rule, PUBS, palette
// integrity (no colour without a mechanism), semen-diet LORE.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import assert from 'node:assert';
import { describeMaterials, bristolFromTransit, PALETTES } from '../biology-runtime/materials.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const load = (n) => JSON.parse(readFileSync(join(root, 'biology-profiles', n), 'utf8'));
const adri = load('adri-biology-profile-v1.json');
const megami = load('megami-biology-profile-v1.json');

let checks = 0;
function check(name, fn) { fn(); checks++; console.log('  ok —', name); }
function rgb(hex) { const h = hex.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); }
function luminance(hex) { const [r, g, b] = rgb(hex); return 0.2126 * r + 0.7152 * g + 0.0722 * b; }

console.log('materials layer:');

/* 1 — bile-green vomit after gastric emptying */
check('vomit turns bile-green as the stomach empties (bile fraction rises across the series)', () => {
  const d = describeMaterials(adri, {}, { solidFraction: 0.08, eventIndex: 2 });
  assert.ok(d.vomit.bile_fraction >= 0.6, 'bile fraction ' + d.vomit.bile_fraction);
  const [r, g, b] = rgb(d.vomit.colour_hex);
  assert.ok(g >= r && g >= b, 'green-dominant hex ' + d.vomit.colour_hex);
  assert.ok(/bile|biliverdin/i.test(d.vomit.mechanism), 'mechanism names bile');
});

/* 2 — Adri's lime-green demo expulsion stays reproducible */
check("Adri's lime-green gag-probe expulsion is deterministic and reproducible", () => {
  const inputs = { diet: { mealName: 'lime-green', mealHex: '#9BC53D' }, solidFraction: 0.5, eventIndex: 1 };
  const a = describeMaterials(adri, {}, inputs).vomit;
  const b = describeMaterials(adri, {}, inputs).vomit;
  assert.deepStrictEqual(a, b);
  const [r, g, bl] = rgb(a.colour_hex);
  assert.ok(g > r && g > bl, 'lime-green dominant: ' + a.colour_hex);
});

/* 3 — dark tarry = upper-GI blood flag (melena) */
check('upper-GI blood hook produces tarry melena with the flag set', () => {
  const d = describeMaterials(adri, {}, { illness: { giBleedUpper: 1 }, transitH: 30 });
  assert.ok(d.stool.flags.includes('melena'), 'flags: ' + d.stool.flags);
  assert.ok(d.stool.flags.includes('upper-GI blood flag'));
  assert.ok(/tarry/.test(d.stool.consistency_class), d.stool.consistency_class);
  assert.ok(luminance(d.stool.colour_hex) < 45, 'very dark: ' + d.stool.colour_hex);
});

/* 4 — neon-yellow urine under B-vitamins */
check('riboflavin load drives urine to fluorescent neon yellow-green', () => {
  const base = describeMaterials(adri, {}, { nowMin: 60 }).urine;
  const d = describeMaterials(adri, {}, { nowMin: 60, diet: { pigments: [{ id: 'riboflavin', dose: 1, atMin: 0 }] } }).urine;
  assert.notStrictEqual(d.colour_hex, base.colour_hex);
  assert.ok(/riboflavin/.test(d.mechanism), d.mechanism);
  const [, g] = rgb(d.colour_hex);
  assert.ok(g >= 200, 'green channel high (neon): ' + d.colour_hex);
});

/* 5 — deferred urge / transit effects on Bristol class */
check('deferred urge (longer dwell) firms her typical Bristol form; transit map is monotone', () => {
  const base = describeMaterials(adri, {}, {});
  const deferred = describeMaterials(adri, {}, { deferH: 24 });
  assert.strictEqual(base.stool.bristol, 2, 'Adri profile form');
  assert.ok(deferred.stool.bristol < base.stool.bristol, 'deferred firms: ' + deferred.stool.bristol);
  assert.ok(deferred.stool.water_fraction < base.stool.water_fraction, 'less water');
  assert.ok(bristolFromTransit(10) > bristolFromTransit(60), 'fast transit looser than slow');
});

/* 6 — two profiles, identical inputs, different materials */
check('Adri vs Megami diverge under identical inputs (stool form, sebum, transit)', () => {
  const a = describeMaterials(adri, {}, {});
  const m = describeMaterials(megami, {}, {});
  assert.strictEqual(a.stool.bristol, 2);
  assert.strictEqual(m.stool.bristol, 4);
  assert.notStrictEqual(a.stool.colour_hex, m.stool.colour_hex);
  assert.notStrictEqual(a.stool.consistency_class, m.stool.consistency_class);
  assert.notStrictEqual(a.sebum.sheen, m.sebum.sheen, 'dry vs typical sebum sheen');
  assert.ok(a.stool.transit_h > m.stool.transit_h, 'Adri slower transit');
});

/* 7 — sebum has NO acute route */
check('sebum descriptor is identical under rest vs maximal exertion (no acute modulation)', () => {
  const rest = describeMaterials(adri, {}, { exertion: 0 }).sebum;
  const max = describeMaterials(adri, {}, { exertion: 0.95 }).sebum;
  assert.deepStrictEqual(rest, max);
  assert.ok(rest.flags.includes('no-acute-route'));
});

/* 8 — PUBS purple urine hook */
check('PUBS hook yields purple urine via indigo + indirubin', () => {
  const d = describeMaterials(adri, {}, { illness: { pubs: 1 } }).urine;
  assert.ok(d.flags.includes('pubs'));
  const [r, g, b] = rgb(d.colour_hex);
  assert.ok(b > g && r > g, 'purple balance: ' + d.colour_hex);
  assert.ok(/indigo/.test(d.mechanism) && /indirubin/.test(d.mechanism));
});

/* 9 — acholic stool + bilirubinuria travel together */
check('biliary obstruction route pairs clay stool with dark-tea urine', () => {
  const d = describeMaterials(adri, {}, { illness: { bileFlow: 0, bilirubin: 1 } });
  assert.ok(d.stool.flags.includes('acholic-route'));
  assert.ok(d.urine.flags.includes('bilirubinuria-hook'));
});

/* 10 — beeturia: stool tint is NOT population-gated */
check('betacyanin tints stool for any profile (urine gate does not apply to stool)', () => {
  const inputs = { nowMin: 360, diet: { pigments: [{ id: 'betacyanin', dose: 1, atMin: 0 }] } };
  assert.ok(/betacyanin/.test(describeMaterials(adri, {}, inputs).stool.mechanism));
  assert.ok(/betacyanin/.test(describeMaterials(megami, {}, inputs).stool.mechanism));
});

/* 11 — palette integrity: no colour without a mechanism */
check('every palette entry names a mechanism and a valid label; hex-less only for LORE', () => {
  const labels = new Set(['MEASURED', 'DERIVED', 'CONVENTION', 'LORE']);
  let total = 0;
  for (const [material, entries] of Object.entries(PALETTES)) {
    assert.ok(entries.length > 0, material + ' palette non-empty');
    for (const e of entries) {
      total++;
      assert.ok(e.mechanism && e.mechanism.length > 10, material + ': mechanism present');
      assert.ok(labels.has(e.confidence_label), material + ': label ' + e.confidence_label);
      if (e.hex === null) assert.strictEqual(e.confidence_label, 'LORE', material + ': hex-less must be LORE');
      else assert.ok(/^#[0-9A-F]{6}$/.test(e.hex), material + ': hex ' + e.hex);
    }
  }
  assert.ok(total >= 40, 'palette breadth: ' + total);
  assert.ok(PALETTES.urine.length >= 10 && PALETTES.stool.length >= 10 && PALETTES.vomit.length >= 6);
});

/* 12 — semen: baseline anchor + diet claims stay LORE, never mechanics */
check('semen baseline is the measured anchor; diet inputs cannot move its colour (LORE excluded)', () => {
  const base = describeMaterials(adri, {}, {}).semen;
  assert.strictEqual(base.colour_hex, '#ECEAE4');
  const withDiet = describeMaterials(adri, {}, { diet: { mealName: 'pineapple' } }).semen;
  assert.strictEqual(withDiet.colour_hex, base.colour_hex);
  assert.ok(/LORE/.test(withDiet.mechanism), 'diet claims labelled LORE in mechanism');
  const lore = PALETTES.semen.find(e => e.confidence_label === 'LORE');
  assert.ok(lore && lore.hex === null, 'LORE palette entry carries no colour');
});

console.log(`\nmaterials.test: ${checks} checks passed`);
