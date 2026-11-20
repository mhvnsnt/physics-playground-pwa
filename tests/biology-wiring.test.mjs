// Biology wiring checks — the body-state engine's live-build wiring
// (lab/lab-biology.js). Run from the repo root:
//   node tests/biology-wiring.test.mjs
// Proves: (1) the lab's pure core maps roster names to the landed
// profiles; (2) panel rows/bulge inputs/face channels derive from a
// REAL engine state (the engine is imported, not re-implemented);
// (3) the same 24 h schedule diverges between Adri's and Megami's
// profiles with field-traced events (per-character variation law);
// (4) the registration edits are present in lab.js / lab-perf-boot.js
// / sw.js. The 83 engine checks live in biology-runtime.test.mjs +
// biology-organs.test.mjs and must still pass unchanged.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
const core = require(join(root, 'lab', 'lab-biology.js'));
const Bio = (await import(join(root, 'docs/build-a-bitch/biology-runtime/body-state.mjs'))).default;
const loadProfile = (slug) => JSON.parse(readFileSync(
  join(root, 'docs/build-a-bitch/biology-profiles', slug + '-biology-profile-v1.json'), 'utf8'));

let fails = 0;
function check(name, ok, detail) {
  console.log((ok ? 'PASS' : 'FAIL') + ' ' + name + (detail ? ' — ' + detail : ''));
  if (!ok) fails++;
}

/* --- 1. roster name -> profile slug --- */
check('slug: Adri', core.slugForModelName('Adri') === 'adri');
check("slug: Lae'zel", core.slugForModelName("Lae'zel") === 'lae-zel');
check('slug: Yeah!-Chan (gal) strips variant tag', core.slugForModelName('Yeah!-Chan (gal)') === 'yeah-chan');
check('slug: Jessy 2.0', core.slugForModelName('Jessy 2.0') === 'jessy-2-0');
check("slug: O'rn", core.slugForModelName("O'rn") === 'o-rn');
check('slug: Chun-li Summer', core.slugForModelName('Chun-li Summer') === 'chun-li-summer');
check('slug: Wolf womens', core.slugForModelName('Wolf womens') === 'wolf-womens');
check('profileForModel: Megami bound', core.profileForModel('Megami') === 'megami');
check('profileForModel: prop entries unbound (named gap, not a guess)', core.profileForModel('Speculum') === null);
check('46 profiles registered', core.PROFILE_SLUGS.length === 46, core.PROFILE_SLUGS.length + ' slugs');
check('profile URL shape', core.profileUrl('adri') === 'docs/build-a-bitch/biology-profiles/adri-biology-profile-v1.json');

/* --- 2. panel derivations from a real engine state --- */
const adri = loadProfile('adri');
const body = Bio.createBodyState(adri);
body.eat({ volume_ml: 650, fat_g: 25, fiber_g: 6, fermentable_g: 4, coffee: true, dominant_colour: 'oat-brown' });
for (let i = 0; i < 120; i++) body.tick(1, {});
const st = body.state();
const rows = core.stateRows(st, body.limits);
check('stateRows: 12 rows', rows.length === 12, rows.length + ' rows');
const stomach = rows.find((r) => r.id === 'stomach');
check('stateRows: stomach frac within (0,1] after a meal', stomach.frac > 0 && stomach.frac <= 1, 'frac ' + stomach.frac);
check('stateRows: stomach text names her limit', stomach.text.includes(String(Math.round(body.limits.gastricComfortMl)) + ' mL'));
const bi = core.bulgeInputs(st);
check('bulgeInputs: gastric litres match state', Math.abs(bi.gastricL - st.stomach_fill_ml / 1000) < 1e-9);
check('bulgeInputs: bowel = intestinal + rectal', Math.abs(bi.bowelL - (st.intestinal_load_ml + st.rectal_g) / 1000) < 1e-9);
const fc = core.faceChannels({ noseSneer: 0.9, mouthUpperUp: 0.5, mouthShrugLower: 0.6, browDown: 0.4, jawOpen: 0.2, eyeSquint: 0.8, tongueOut: 0.1 });
check('faceChannels: bilateral pairs + singles', fc.noseSneerLeft === 0.9 && fc.noseSneerRight === 0.9 && fc.jawOpen === 0.2 && fc.tongueOut === 0.1 && fc.mouthShrugLower === 0.6);
check('faceChannels: zero channels omitted', !('browDownLeft' in core.faceChannels({ noseSneer: 0, mouthUpperUp: 0, mouthShrugLower: 0, browDown: 0, jawOpen: 0, eyeSquint: 0, tongueOut: 0 })));
const bulgeHits = core.resolveBulgeMorphs(['jawOpen', 'GP_Penetration Bulge', 'Belly Big', 'smile']);
check('resolveBulgeMorphs: finds bulge + belly, ignores face', bulgeHits.length === 2 && bulgeHits[0].name === 'GP_Penetration Bulge', JSON.stringify(bulgeHits.map((h) => h.name)));
check('eventLine: names source_field', core.eventLine({ t_h: 7.25, type: 'gastrocolic_urge', source_field: 'bowel_events_per_week' }).includes('← bowel_events_per_week'));
check('eventLine: clock format', core.eventLine({ t_h: 7.25, type: 'eat' }).startsWith('07:15'));

/* --- 3. per-character divergence on the same schedule --- */
const megami = loadProfile('megami');
const runA = core.runSchedule(Bio.createBodyState, adri);
const runM = core.runSchedule(Bio.createBodyState, megami);
check('divergence: limits differ (her data, not global constants)',
  runA.limits.bladderCapacityMl !== runM.limits.bladderCapacityMl,
  'bladder Adri ' + runA.limits.bladderCapacityMl + ' vs Megami ' + runM.limits.bladderCapacityMl);
const div = core.divergenceSummary(runA, runM);
check('divergence: traces differ on identical inputs', div.firstDiff !== null,
  div.firstDiff ? ('event #' + (div.firstDiff.index + 1) + ': ' + div.firstDiff.a + ' | ' + div.firstDiff.b) : 'traces identical');
const traced = runA.events.concat(runM.events).filter((e) => e.source_field);
check('divergence: major events trace to named profile fields', traced.length > 0, traced.length + ' field-traced events');

/* --- 4. registration edits present --- */
const labJs = readFileSync(join(root, 'lab', 'lab.js'), 'utf8');
const boot = readFileSync(join(root, 'lab', 'lab-perf-boot.js'), 'utf8');
const sw = readFileSync(join(root, 'sw.js'), 'utf8');
check('lab.js: biology in picker order', labJs.includes("'buildabitch', 'biology', 'morph'"));
check('lab.js: biology title', labJs.includes("biology: 'Biology — Body State'"));
check('lab.js: biology is a model lab', /MODEL_LABS = \{[^}]*biology: 1/.test(labJs));
check('perf-boot: biology group loads the lab', boot.includes("'biology': ['lab/lab-biology.js']"));
check('perf-boot: Lab tab loads biology group', boot.includes("loadGroup('biology')"));
const swVersion = Number((sw.match(/const CACHE = 'physics-playground-v(\d+)';/) || [])[1] || 0);
check('sw: cache bumped to v67 or later', swVersion >= 67);

console.log(fails ? '\n' + fails + ' FAILURES' : '\nALL WIRING CHECKS PASSED');
process.exit(fails ? 1 : 0);
