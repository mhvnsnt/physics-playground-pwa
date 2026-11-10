// Mass-model consistency tests (mass-model/v1 collection).
// Policy mirrors the biology runtime: validation FLAGS, never rejects —
// stylised bodies outside the population envelope are reported, not dropped.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(readFileSync(join(here, '..', 'docs', 'build-a-bitch',
  'biology-runtime', 'mass-models.json'), 'utf8'));

let pass = 0, fail = 0;
const check = (ok, label) => { ok ? pass++ : fail++; if (!ok) console.log('FAIL:', label); };
const finiteDeep = (o) => o === null || typeof o !== 'object'
  ? (typeof o !== 'number' || Number.isFinite(o))
  : Object.values(o).every(finiteDeep);

const EXPECTED_UNMEASURED = ['spooki','essi','poppy','lestya','biofemale','succubus','o-rn',
  'sha','zen','saku-ra','kinpo','waterfall','awa-pop','nightwolf','cyborg-x','michiko',
  'star','torch','onyx','theory','daldri','rahkasa','kasumi','wolf-womens'];
const DELEVA_SUM = 0.0668 + 0.4257 + 2 * (0.0255 + 0.0138 + 0.0056 + 0.1478 + 0.0481 + 0.0129);

check(data.schema === 'mass-model-collection/v1', 'collection schema');
check(data.characters.length === 46, `46 characters (got ${data.characters.length})`);

for (const c of data.characters) {
  const t = c.slug;
  check(finiteDeep(c), `${t}: no NaN/Infinity anywhere`);
  const fracSum = Object.values(c.segments_kg).reduce((s, x) => s + x.fraction_of_total, 0);
  check(Math.abs(fracSum - DELEVA_SUM) < 1e-9, `${t}: fractions are the de Leva set (sum ${fracSum})`);
  const segSum = Object.values(c.segments_kg).reduce((s, x) => s + x.mass_kg, 0);
  check(Math.abs(segSum - c.total_mass_kg.value) <= 0.02 * c.total_mass_kg.value + 0.05,
    `${t}: segment masses sum to total (${segSum.toFixed(2)} vs ${c.total_mass_kg.value})`);
  check(c.total_mass_kg.value > 15 && c.total_mass_kg.value < 260,
    `${t}: total mass inside the hard plausibility envelope`);
  check(Math.abs(c.bmi.value - c.total_mass_kg.value / c.height_m.value ** 2) < 0.15,
    `${t}: BMI consistent with mass/height`);
  check(c.body_fat_fraction.value > 0.02 && c.body_fat_fraction.value < 0.85,
    `${t}: body-fat fraction sane (Gallagher bridge extrapolates high-BMI stylised bodies; flagged in spec)`);
  check(Math.abs(c.gravity.sag_factor - (1 + 0.45 * c.body_fat_fraction.value)) < 0.01,
    `${t}: sag factor follows the PR #12 law as documented`);
  // Per-field honesty: a character whose sheet field was recorded unusable in
  // ROSTER-GAPS must show the fallback for THAT field, not a silent fill.
  const FIELD_UNUSABLE = { // slug -> fields that must fall back, per ROSTER-GAPS
    goldenthumbs: ['height'], madelyn: ['mass'], scarlett: ['mass', 'height'],
    'yeah-chan': ['mass', 'height'],
  };
  if (EXPECTED_UNMEASURED.includes(t)) {
    check(c.total_mass_kg.class === 'UNMEASURED', `${t}: gap character stays UNMEASURED, never silently filled`);
    check(c.gaps_class.startsWith('UNMEASURED'), `${t}: gaps_class flags the gap`);
  } else if (FIELD_UNUSABLE[t]) {
    for (const f of FIELD_UNUSABLE[t]) {
      if (f === 'mass') check(c.total_mass_kg.class === 'UNMEASURED', `${t}: unusable sheet mass excluded -> fallback`);
      if (f === 'height') check(c.height_m.class === 'UNMEASURED', `${t}: unusable sheet height excluded -> fallback`);
    }
    if (!FIELD_UNUSABLE[t].includes('mass')) check(c.total_mass_kg.class === 'DERIVED', `${t}: mass still derives from sheet`);
    if (!FIELD_UNUSABLE[t].includes('height')) check(c.height_m.class === 'MEASURED', `${t}: height still measured`);
  } else {
    check(c.total_mass_kg.class === 'DERIVED' && c.height_m.class === 'MEASURED',
      `${t}: sheet character derives mass from measured geometry`);
  }
  if (c.total_mass_kg.class === 'UNMEASURED') {
    check(Math.abs(c.total_mass_kg.value - 73.63) < 0.5,
      `${t}: UNMEASURED mass is exactly the labelled population fallback`);
  }
}

const adri = data.characters.find((c) => c.slug === 'adri');
check(adri.tissue_carriers.breast_L.mass_kg === 2.60 && adri.tissue_carriers.breast_R.mass_kg === 2.35,
  'adri: measured breast carriers L 2.60 / R 2.35 kg (mesh volume x 945)');
const withBreast = data.characters.filter((c) => c.tissue_carriers.breast_L);
check(withBreast.length === 1, 'only adri carries breast geometry — no invented carriers elsewhere');

console.log(`mass-model: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
