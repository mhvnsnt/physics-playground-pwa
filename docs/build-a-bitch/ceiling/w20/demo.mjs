// demo.mjs — W20 clinical runtime demo: one integrated scenario through all
// four modules, printing a JSON trace. Run: `node demo.mjs`
// Scenario: a subject swallows, then rectal filling climbs the Levin ladder,
// RAIR fires, evacuation is attempted; a vagal dip lowers thresholds mid-run;
// an orgasm contraction train and a blush event are sampled as physical
// parameters only (concordance rule: no desire/consent inference anywhere).
import { VagusHub, hrvFromRR } from './vagus.mjs';
import { ReflexArc, orgasmContractionTrain, REFLEX_TABLE } from './reflex-arcs.mjs';
import { LevinLadder, RectoVesicalCrossInhibition } from './elimination.mjs';
import { SphincterStateMachine } from './sphincter_state_machine.mjs';

const trace = { scenario: 'w20-clinical-demo', steps: [] };
const step = (name, data) => trace.steps.push({ name, ...data });

// 1. Vagal hub: steady RR then a variable RR series (HeartPy-style input).
const hub = new VagusHub();
step('vagus.baseline', hub.ingestRR(Array.from({ length: 30 }, () => 1000)));
step('vagus.variable', hub.ingestRR(Array.from({ length: 30 }, (_, i) => (i % 2 === 0 ? 900 : 1100))));
step('vagus.hrv-features', hrvFromRR(Array.from({ length: 30 }, (_, i) => (i % 2 === 0 ? 900 : 1100))));

// 2. Swallow arc end-to-end (CITED pharyngeal ~1 s, LES 15–30 mmHg, relax ~5 s).
const swallow = new ReflexArc('swallow', hub);
step('reflex.swallow', swallow.runToCompletion(0.9));
step('reflex.swallow.table', {
  lesRestMmHg: REFLEX_TABLE.swallow.lesRestMmHg.value,
  lesRelaxS: REFLEX_TABLE.swallow.lesRelaxS.value,
  lesOpeningMm: REFLEX_TABLE.swallow.lesOpeningMm.value,
  tlesrDurationS: REFLEX_TABLE.swallow.tlesrDurationS.value, // null: NOT-VERIFIED
});

// 3. Gag arc (design latency — no citable value exists).
const gag = new ReflexArc('gag', hub);
step('reflex.gag', gag.runToCompletion(0.9));

// 4. Elimination: fill the Levin ladder, RAIR, evacuation attempt.
const ladder = new LevinLadder('female');
const ias = new SphincterStateMachine();
step('elimination.fill-35ml', { stage: ladder.fill(35), snapshot: ladder.snapshot() });
step('elimination.fill-95ml', { stage: ladder.fill(60), snapshot: ladder.snapshot() });
step('elimination.rair-35ml', ias.rair(35));
step('elimination.evacuation-blocked', ladder.attemptEvacuation(54, 63)); // Deshmukh medians
step('elimination.evacuation-open', ladder.attemptEvacuation(80, 63));
step('elimination.ias-close', ias.close());

// 5. Cross-inhibition: full rectum suppresses detrusor drive.
const x = new RectoVesicalCrossInhibition();
step('elimination.cross-inhibition', x.step(1.0, 0.5));

// 6. Orgasm contraction train — physical parameters only.
const train = orgasmContractionTrain({ count: 10, intervalS: 0.8 });
step('reflex.orgasm-train', {
  count: train.train.length,
  durationS: train.durationS,
  durationMeanCitedS: train.durationMeanCitedS,
  firstAmplitude: train.train[0].amplitude,
  peakAmplitude: Math.max(...train.train.map((c) => c.amplitude)),
  interpretation: train.interpretation,
});

// 7. Blush — cited Steurer flux rise, physical parameter only.
step('reflex.blush', {
  fluxRiseAU: REFLEX_TABLE.blush.fluxRiseAU.value,
  returnToBaselineS: REFLEX_TABLE.blush.returnToBaselineS.value,
  interpretation: 'PHYSICAL-ONLY — blood-flow multiplier, never desire/consent',
});

// 8. Pupil — physical parameter only.
step('reflex.pupil', {
  dilationPctDesign: REFLEX_TABLE.pupil.dilationPct.value,
  interpretation: REFLEX_TABLE.pupil.interpretation,
});

console.log(JSON.stringify(trace, null, 2));
