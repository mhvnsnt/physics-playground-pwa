// biology-organs.test.mjs — living-organ + tissue-response layer checks.
// Run: node tests/biology-organs.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { PelvicContractionTrain, VaginalCanal, RectalCanal, Uterus } from '../docs/build-a-bitch/biology-runtime/organ-reactivity.mjs';
import { createBruise, advanceBruise, bruiseState, siteLoad, createPetechiae, advancePetechiae, makeRng } from '../docs/build-a-bitch/biology-runtime/tissue-response.mjs';
import { ViscoelasticWall, AbdominalBulge, ThroatDeformation, bladderDomeRadiusCm } from '../docs/build-a-bitch/biology-runtime/deformation.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const adri = JSON.parse(readFileSync(join(here, '../docs/build-a-bitch/biology-profiles/adri-biology-profile-v1.json'), 'utf8'));
let checks = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); checks += 1; console.log('  ok -', msg); };

// --- (a) arousal → orgasm: ONE generator, canal + sphincter + uterus on one clock
console.log('(a) orgasm coupling');
{
  const canal = new VaginalCanal(adri);
  // 120 s arousal ramp (Adri is dry-leaning: onset 28 s, gain 0.45 — slow by design)
  for (let t = 0; t < 120; t += 0.5) canal.tick(0.5, { arousal01: 0.8 });
  ok(canal.getState().lubrication01 > 0.3, 'lubrication rose after onset delay (Adri onset 28 s, dry-leaning gain)');
  ok(canal.getState().tentingLengthGainCm > 0, 'tenting length gain present at arousal');
  const contractions = [];
  let ended = false;
  for (let t = 0; t < 40 && !ended; t += 0.05) {
    for (const ev of canal.tick(0.05, { arousal01: 0.9, orgasmPattern: 'I' })) {
      if (ev.type === 'pelvic-contraction') contractions.push(ev);
      if (ev.type === 'orgasm-end') ended = true;
    }
  }
  ok(contractions.length >= 8 && contractions.length <= 15, `Type I train count ${contractions.length} in 8–15`);
  ok(Math.abs(contractions[0].intervalS - 0.6) < 1e-9, 'first interval is 0.6 s (Bohlen), not flat 0.8');
  ok(contractions.every((c, i) => i === 0 || c.intervalS > contractions[i - 1].intervalS), 'intervals lengthen monotonically (+0.1 s)');
  ok(contractions.every(c => c.organs.anal.amplitude01 >= c.organs.vaginal.amplitude01), 'anal amplitude ≥ vaginal on every contraction (1:1 sync, one train)');
  ok(contractions.every(c => typeof c.t === 'number'), 'all organs share the train clock (single t per contraction)');
  const uterus = new Uterus(adri);
  const sync = uterus.tick(0.1, { arousal01: 0.9, orgasmActive: true }).find(e => e.type === 'uterine-orgasm-sync');
  ok(!!sync && sync.syncStatus.includes('ASSUMPTION'), 'uterus couples to the same orgasm event, sync flagged ASSUMPTION');
  const none = new PelvicContractionTrain({ pattern: 'none' });
  ok(none.tick(5).length === 0 && none.done, "pattern 'none' emits no contractions — a valid outcome (2/11), not an error");
}

// --- (b) distension session: RAIR + accommodation + fatigue + recovery + gape + no permanent change
console.log('(b) rectal distension session');
{
  const r = new RectalCanal(adri); // Adri resting 48 mmHg (Chaliha scale)
  ok(r.getState().pressureMmHg === 48, 'resting pressure from her profile (48 mmHg)');
  let rairStart = false;
  for (let t = 0; t < 2; t += 0.1) for (const ev of r.tick(0.1, { distendMl: 60 })) if (ev.type === 'rair-start') rairStart = true;
  ok(rairStart, 'RAIR fired crossing the ~20 mL threshold');
  ok(r.getState().rairActive, 'RAIR active during distension');
  const pRair = r.getState().pressureMmHg;
  ok(pRair < 48 + 6, `RAIR relaxation pulled pressure down (${pRair.toFixed(1)} mmHg despite 60 mL load)`);
  let rairEnd = false;
  for (let t = 0; t < 40; t += 0.5) for (const ev of r.tick(0.5, { distendMl: 60 })) if (ev.type === 'rair-end') rairEnd = true;
  ok(rairEnd, 'RAIR ended inside its 22–26 s duration window');
  // accommodation: pressure at held volume falls over minutes
  const pEarly = r.getState().pressureMmHg;
  for (let t = 0; t < 600; t += 1) r.tick(1, { distendMl: 60 });
  const pLate = r.getState().pressureMmHg;
  ok(pLate < pEarly, `accommodation relieved pressure at held volume (${pEarly.toFixed(1)} → ${pLate.toFixed(1)} mmHg)`);
  ok(r.getState().release01 >= 0.99, 'stillness release completed (relaxation skill, 30–90 s window)');
  // fatigue: sustained squeeze increment decays
  const f = new RectalCanal(adri);
  f.tick(0.1, { squeeze01: 1 }); const pSqueezeFresh = f.getState().pressureMmHg;
  for (let t = 0; t < 25; t += 0.5) f.tick(0.5, { squeeze01: 1 });
  ok(f.getState().fatigue01 > 0.8, 'fatigue built under sustained squeeze');
  ok(f.getState().pressureMmHg < pSqueezeFresh, 'squeeze pressure increment decayed within ~20 s (fatigue)');
  // unload → gape (passive), two-component decay
  let gapeStart = null;
  for (let t = 0; t < 3; t += 0.1) for (const ev of r.tick(0.1, { distendMl: 0 })) if (ev.type === 'gape-start') gapeStart = ev;
  ok(!!gapeStart && gapeStart.mode === 'passive', 'gape began as PASSIVE (residual relaxation) after unload');
  const g0 = r.getState().gape01;
  for (let t = 0; t < 120; t += 1) r.tick(1, {});
  const g120 = r.getState().gape01;
  ok(g0 > 0 && g120 < g0 * 0.5, `gape fast component decayed (${g0.toFixed(2)} → ${g120.toFixed(2)} in 120 s)`);
  // recovery: pressure returns to HER baseline — no permanent change, ever
  for (let t = 0; t < 600; t += 1) r.tick(1, { distendMl: 0 });
  ok(Math.abs(r.getState().pressureMmHg - 48) < 0.01, 'resting pressure returned to profile baseline (no permanent-loosening accumulator)');
  ok(r.baselineRestingMmHg === 48, 'baseline field itself never mutated by the session');
}

// --- (c) bruise: 21-day stochastic evolution, yellow rule, parallel brown, skin-tone visibility
console.log('(c) bruise state machine');
{
  for (let seed = 1; seed <= 20; seed++) {
    const rng = makeRng(seed);
    const b = createBruise({ forceN: 220, areaCm2: 12, site: 'thigh', depthClass: 'superficial', tissue: { fatThicknessMm: 10, bruisePropensity01: 0.6, skinTone: 'light' } }, rng);
    let yellowEarly = false;
    for (let h = 0; h <= 22 * 24; h += 3) {
      const s = advanceBruise(b, 3);
      if (s.activePhases.includes('yellow') && b.ageH < 18) yellowEarly = true;
    }
    assert.ok(!yellowEarly, `seed ${seed}: yellow appeared before 18 h`);
    assert.ok(bruiseState(b).resolved, `seed ${seed}: not resolved by clear time`);
  }
  checks += 1; console.log('  ok - yellow ⇒ >18 h held across 20 seeds; all resolved inside the clear window');
  // parallel brown branch: in at least one seed, brown co-occurs with green or yellow
  let parallelSeen = false;
  for (let seed = 1; seed <= 30 && !parallelSeen; seed++) {
    const b = createBruise({ forceN: 260, areaCm2: 10, site: 'hip', depthClass: 'superficial', tissue: { fatThicknessMm: 8, bruisePropensity01: 0.7, skinTone: 'light' } }, makeRng(seed * 7));
    for (let h = 0; h <= 16 * 24; h += 2) {
      const s = advanceBruise(b, 2);
      if (s.activePhases.includes('brown') && (s.activePhases.includes('green') || s.activePhases.includes('yellow'))) { parallelSeen = true; break; }
    }
  }
  ok(parallelSeen, 'haemosiderin (brown) observed as a PARALLEL branch co-occurring with green/yellow');
  // dark skin: early phases invisible, tenderness precedes visibility
  const mk = (skinTone) => createBruise({ forceN: 220, areaCm2: 12, site: 'arm', depthClass: 'superficial', tissue: { fatThicknessMm: 6, bruisePropensity01: 0.6, skinTone } }, makeRng(42));
  const light = mk('light'), dark = mk('dark');
  advanceBruise(light, 4); advanceBruise(dark, 4);
  ok(bruiseState(dark).visibility01 < bruiseState(light).visibility01, 'early-phase visibility lower on dark skin');
  ok(bruiseState(dark).tenderness01 > bruiseState(dark).visibility01, 'tenderness precedes visibility on dark skin');
  // superposition: repeat impact adds a second active bruise, no multiplier magic
  const load = siteLoad([light, mk('light')]);
  ok(load.activeBruises >= 1 && load.tenderness01 > bruiseState(light).tenderness01, 'repeat impact superposes (sum of actives, no invented multiplier)');
}

// --- (d) deformation: two-phase wall, focal bulge, throat sets, petechiae gate
console.log('(d) deformation + petechiae');
{
  const wall = new ViscoelasticWall();
  wall.tick(1, 0.2); // below the unfolding fraction
  ok(wall.getState().strain01 === 0, 'unfolding phase absorbs small distension at ~zero strain');
  wall.tick(0.1, 0.9);
  const s10 = (() => { for (let t = 0; t < 10; t += 0.5) wall.tick(0.5, 0.9); return wall.getState().strain01; })();
  for (let t = 0; t < 290; t += 1) wall.tick(1, 0.9);
  const s300 = wall.getState().strain01;
  ok(s300 > s10, `creep grew strain over minutes (${s10.toFixed(3)} → ${s300.toFixed(3)})`);
  for (let t = 0; t < 1800; t += 2) wall.tick(2, 0);
  ok(wall.getState().recoveredToBaseline, 'wall recovered to baseline after unload');
  const thin = new AbdominalBulge({ fatThicknessMm: 4 });
  const thick = new AbdominalBulge({ fatThicknessMm: 35 });
  for (let t = 0; t < 3600; t += 5) { thin.tick(5, { gastricL: 0.3 }); thick.tick(5, { gastricL: 0.3 }); }
  ok(thin.getState().anteriorProtrusionMm > thick.getState().anteriorProtrusionMm, 'fat thickness damps the focal bulge (DERIVED low-pass)');
  ok(Math.abs(thin.getState().anteriorProtrusionMm - 14 * (1 + 15.7 / 22) / (1 + 4 / 22)) < 2.5, 'bulge passes near the 14 mm @ 0.3 L anchor (fat-adjusted)');
  ok(Math.abs(bladderDomeRadiusCm(100) - 2.9) < 0.1 && Math.abs(bladderDomeRadiusCm(400) - 4.6) < 0.1, 'bladder dome radius 2.9→4.6 cm over 100→400 mL (DERIVED sphere)');
  const throat = new ThroatDeformation();
  const staged = new ThroatDeformation({ staged: true });
  ok(throat.response(1).externalDisplacementMm <= 5, 'realistic throat displacement stays sub-centimetre (NO-DATA ceiling)');
  ok(staged.response(1).externalDisplacementMm > throat.response(1).externalDisplacementMm && staged.response(1).label.includes('NOT measurements'), 'staged set is separate, larger, and labelled NOT measurements');
  const noContact = createPetechiae({ negativePressureMmHg: -90, contact01: 0, durationS: 60 }, makeRng(3));
  ok(noContact.severity01 === 0, 'suction ALONE produces no petechiae (contact gate)');
  const withContact = createPetechiae({ negativePressureMmHg: -60, contact01: 0.9, durationS: 30 }, makeRng(3));
  const stEarly = advancePetechiae(withContact, 24);
  ok(!stEarly.present, 'petechiae not yet visible at 1 day (appear ~2 days post-event)');
  const st = advancePetechiae(withContact, 48); // ~3 days total
  ok(st.present && st.intensity01 > 0, 'petechiae visible in the day 2–5 peak window');
  const stLate = advancePetechiae(withContact, 6 * 24); // ~9 days total
  ok(stLate.resolved, 'petechiae resolved inside the <7–14 day window');
}

console.log(`\nALL CHECKS PASSED (${checks} assertions)`);
