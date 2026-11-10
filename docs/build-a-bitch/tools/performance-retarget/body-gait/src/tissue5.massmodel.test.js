// tissue5.massmodel.test.js — mass-model consumer wiring (follow-on
// to PP PR #158). Proves the tissue fitter's Adri parameters ARE the
// mass-model record's values (read, not copied), that the pose-path
// parameter construction (tissue_mass_model.breastPairParams, the
// exact function pose5.js calls) reproduces tissue5.json's breast
// set, and that a character whose record carries null breast
// carriers (Megami) loads through the same path and reports
// carriers-absent honestly instead of inventing values.
// Run: node tissue5.massmodel.test.js
'use strict';
const assert = require('assert');
const P = require('./tissue5.json');
const MM = require('./tissue_mass_model.js');

let failures = 0;
const check = (name, fn) => {
  try { fn(); console.log(`PASS  ${name}`); }
  catch (e) { failures++; console.log(`FAIL  ${name} — ${e.message}`); }
};

// ---- Adri: fitter parameters equal the record's values ----
const adri = MM.loadMassModelRecord('adri');
const guards = {
  gravityScale: P.breast.gravityScale, maxOffset_m: P.breast.maxOffset_m,
  contactGap_m: P.breast.contactGap_m, contactAxisLocal: P.breast.contactAxisLocal,
  sagCap_m: P.breast.sagCap_m,
};
for (const s of ['L', 'R']) {
  const rec = adri.tissue_carriers[`breast_${s}`];
  check(`adri breast ${s}: tissue5.json mass == mass-model record`, () => {
    assert.strictEqual(P.breast[s].m_kg, rec.mass_kg);
    assert.strictEqual(P.breast[s].k_N_m, adri.tissue_carriers.spring.k_above_N_per_m);
    assert.strictEqual(P.breast[s].c_Ns_m, adri.tissue_carriers.spring.c_above_Ns_per_m);
  });
  check(`adri breast ${s}: pose-path params (breastPairParams) == tissue5.json set`, () => {
    const out = MM.breastPairParams(adri, s, guards);
    assert.strictEqual(out.carriers_absent, false);
    assert.strictEqual(out.params.m, P.breast[s].m_kg);
    assert.strictEqual(out.params.k, P.breast[s].k_N_m);
    assert.strictEqual(out.params.c, P.breast[s].c_Ns_m);
    assert.strictEqual(out.params.contactK, P.breast.contactK_N_m);
    assert.strictEqual(out.params.contactC, P.breast.contactC_Ns_m);
    assert.strictEqual(out.params.gravityScale, P.breast.gravityScale);
    assert.strictEqual(out.params.maxOffset, P.breast.maxOffset_m);
    assert.strictEqual(out.params.sagCap_m, P.breast.sagCap_m);
  });
}
check('adri: contact springs == record spring (Cai below pair)', () => {
  assert.strictEqual(P.breast.contactK_N_m, adri.tissue_carriers.spring.k_below_N_per_m);
  assert.strictEqual(P.breast.contactC_Ns_m, adri.tissue_carriers.spring.c_below_Ns_per_m);
});
check('adri: gravity sag factor + total mass read from record', () => {
  const g = MM.gravityAndTotal(adri);
  assert.strictEqual(g.sag_factor, adri.gravity.sag_factor);
  assert.strictEqual(g.total_mass_kg, adri.total_mass_kg.value);
  assert.strictEqual(g.g_m_per_s2, 9.81);
});

// ---- Cheeks: the mass model asserts no carrier — status is honest ----
check('cheek carrier status: not asserted by the mass model (envelope fit stays labelled)', () => {
  const st = MM.cheekCarrierStatus(adri);
  assert.strictEqual(st.in_mass_model, false);
  assert.strictEqual(st.status, 'not-asserted');
  assert.ok(P.cheek.source_classes['m_kg_per_side'].includes('DERIVED'),
    'tissue5.json cheek mass stays the labelled DERIVED envelope value');
});

// ---- Megami: same path, carriers null → carriers-absent, no invention ----
const megami = MM.loadMassModelRecord('megami');
for (const s of ['L', 'R']) {
  check(`megami breast ${s}: carriers null → carriers_absent, params null`, () => {
    const out = MM.breastPairParams(megami, s, guards);
    assert.strictEqual(out.carriers_absent, true);
    assert.strictEqual(out.params, null);
    assert.ok(out.note && out.note.length > 0, 'record reason is surfaced');
  });
}
check('megami: record itself carries null carriers + note (fixture sanity)', () => {
  assert.strictEqual(megami.tissue_carriers.breast_L, null);
  assert.strictEqual(megami.tissue_carriers.breast_R, null);
  assert.ok(megami.tissue_carriers.breast_note.includes('no breast geometry'));
});
check('megami: non-carrier reads still load (sag factor, total mass, segments)', () => {
  const g = MM.gravityAndTotal(megami);
  assert.strictEqual(g.total_mass_kg, megami.total_mass_kg.value);
  assert.ok(megami.segments_kg.thigh_L.mass_kg > 0);
});

console.log(failures ? `\n${failures} FAILURE(S)` : '\nALL PASS');
process.exit(failures ? 1 : 0);
