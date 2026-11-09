// Emission-pattern layer checks.
// Run: node docs/build-a-bitch/tests/emission-patterns.test.mjs
// Anchors are the researched ones from EMISSION-PATTERNS.md:
// squirt is a bladder event bounded by the snapshot (Salama 2015);
// the emetic phase rule (retch expels NOTHING, Iqbal 2008) with a
// strictly declining expulsion series; orgasm-train pulse timing is
// IMPORTED from organ-reactivity (Bohlen intervals lengthen ~+0.1 s);
// repeated-burst fatigue decays pulse volume; two profiles diverge
// under identical drivers. Velocity honesty: null + never-measured
// wherever the literature has no instrumented value.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import assert from 'node:assert';
import { emissionPattern, rateCurve, PATTERN_CLASSES } from '../biology-runtime/emission-patterns.mjs';
import { PelvicContractionTrain } from '../biology-runtime/organ-reactivity.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const load = (n) => JSON.parse(readFileSync(join(root, 'biology-profiles', n), 'utf8'));
const adri = load('adri-biology-profile-v1.json');
const megami = load('megami-biology-profile-v1.json');

let checks = 0;
function check(name, fn) { fn(); checks++; console.log('  ok —', name); }

console.log('emission-pattern layer:');

/* 0 — taxonomy is the doc's six classes */
check('pattern classes are the six of EMISSION-PATTERNS §1', () => {
  assert.deepStrictEqual(PATTERN_CLASSES, ['single_burst', 'repeated_bursts', 'continuous_stream', 'stepped', 'dribble', 'rate_flow']);
});

/* 1 — squirt bounded by bladder snapshot volume (Salama 2015) */
check('squirt total never exceeds the snapshot bladder volume (Salama bound)', () => {
  for (const fill of [40, 120, 300]) {
    const r = emissionPattern('squirt', adri, { bladderMl: fill, arousal01: 0.9 }, {});
    assert.ok(r.total_volume_ml <= fill, `fill ${fill}: total ${r.total_volume_ml}`);
    assert.ok(r.total_volume_ml > 0, 'event fires with content present');
  }
  const full = emissionPattern('squirt', adri, { bladderMl: 300, arousal01: 0.9 }, {});
  assert.ok(full.total_volume_ml >= 15, 'full bladder reaches the measured band floor: ' + full.total_volume_ml);
  assert.ok(full.pulses.every((p) => p.velocity_ms === null), 'squirt velocity is null — never measured');
  assert.strictEqual(full.velocity_status, 'never-measured');
  const empty = emissionPattern('squirt', adri, { bladderMl: 0 }, {});
  assert.strictEqual(empty.total_volume_ml, 0, 'empty bladder → no event');
});

/* 2 — emetic series strictly declines; retch pulses carry volume 0 */
check('emetic series: retches expel nothing, expulsions strictly decline, velocity never fabricated', () => {
  const r = emissionPattern('emesis', adri, { gastricMl: 900 }, { stimulus01: 0.9 });
  const retches = r.pulses.filter((p) => p.kind === 'retch');
  const expulsions = r.pulses.filter((p) => p.kind === 'expulsion');
  assert.ok(retches.length >= 3, 'retch cluster present: ' + retches.length);
  assert.ok(retches.every((p) => p.volume_ml === 0), 'PHASE RULE: every retch carries volume 0');
  assert.ok(retches.every((p) => p.pressure_mmhg === 69), 'retch pressure = Iqbal mean 69 mmHg');
  assert.ok(expulsions.length >= 2, 'multi-expulsion series');
  for (let i = 1; i < expulsions.length; i++) {
    assert.ok(expulsions[i].volume_ml < expulsions[i - 1].volume_ml,
      `expulsion ${i} (${expulsions[i].volume_ml}) < expulsion ${i - 1} (${expulsions[i - 1].volume_ml})`);
  }
  assert.ok(r.total_volume_ml <= 900, 'series bounded by gastric fill');
  assert.ok(r.total_volume_ml >= 400 && r.total_volume_ml <= 1350, 'series inside the measured band: ' + r.total_volume_ml);
  assert.ok(r.pulses.every((p) => p.velocity_ms === null), 'vomit velocity null on every pulse');
  assert.strictEqual(r.velocity_status, 'never-measured');
});

/* 3 — orgasm-train intervals lengthen ~+0.1 s, IMPORTED from organ-reactivity */
check('orgasm train: intervals lengthen ~+0.1 s (Bohlen), and squirt pulses ride the imported train', () => {
  const train = new PelvicContractionTrain({ pattern: 'I', intensity01: 0.8 });
  const events = train.tick(200);
  assert.ok(events.length >= 5, 'train emits a series: ' + events.length);
  for (let i = 1; i < events.length; i++) {
    const d = events[i].intervalS - events[i - 1].intervalS;
    assert.ok(Math.abs(d - 0.1) < 0.001, `interval step ${i}: +${d}`);
  }
  const r = emissionPattern('squirt', adri, { bladderMl: 300, arousal01: 1, orgasmPattern: 'I' }, { intensity01: 0.8 });
  assert.strictEqual(r.pattern_class, 'repeated_bursts');
  assert.ok(r.pulses.length >= 2, 'burst cluster present');
  for (let i = 0; i < r.pulses.length; i++) {
    assert.ok(Math.abs(r.pulses[i].t_offset_s - events[i].t) < 0.001,
      `pulse ${i} t=${r.pulses[i].t_offset_s} == train t=${events[i].t} (imported, not reimplemented)`);
  }
});

/* 4 — repeated-burst fatigue decays pulse amplitude/volume */
check('repeated bursts decay: every later pulse is smaller (fatigue + depletion)', () => {
  const r = emissionPattern('squirt', megami, { bladderMl: 420, arousal01: 1 }, {});
  assert.ok(r.pulses.length >= 3, 'multi-pulse train: ' + r.pulses.length);
  for (let i = 1; i < r.pulses.length; i++) {
    assert.ok(r.pulses[i].volume_ml < r.pulses[i - 1].volume_ml,
      `pulse ${i} (${r.pulses[i].volume_ml}) < pulse ${i - 1} (${r.pulses[i - 1].volume_ml})`);
  }
  const m = emissionPattern('male_ejaculate', megami, {}, { abstinenceDays: 3 });
  const vols = m.pulses.map((p) => p.volume_ml);
  assert.ok(vols[3] < vols[0] && vols[5] <= vols[2], 'male train: late pulses are the emptiest');
  assert.ok(m.pulses.every((p) => p.velocity_ms === null), 'semen velocity null — the 28 mph figure is LORE');
});

/* 5 — two profiles diverge under identical drivers */
check('Adri and Megami diverge under identical drivers (per-character limits are profile data)', () => {
  // Emetic gate: stimulus 0.6 clears Adri's vomit_threshold (0.45), not Megami's (0.78).
  const a = emissionPattern('emesis', adri, { gastricMl: 800 }, { stimulus01: 0.6 });
  const m = emissionPattern('emesis', megami, { gastricMl: 800 }, { stimulus01: 0.6 });
  assert.ok(a.total_volume_ml > 0, 'Adri fires: ' + a.total_volume_ml);
  assert.strictEqual(m.total_volume_ml, 0, 'Megami does not fire under the identical stimulus');
  // Squirt: same snapshot, different totals (her capacity + pelvic-floor tone).
  const sa = emissionPattern('squirt', adri, { bladderMl: 250, arousal01: 0.9 }, {});
  const sm = emissionPattern('squirt', megami, { bladderMl: 250, arousal01: 0.9 }, {});
  assert.notStrictEqual(sa.total_volume_ml, sm.total_volume_ml,
    `squirt totals diverge: Adri ${sa.total_volume_ml} vs Megami ${sm.total_volume_ml}`);
  // Female ejaculate: Skene volume follows her lubrication gain (0.45 vs 2.1).
  const ea = emissionPattern('female_ejaculate', adri, {}, {});
  const em = emissionPattern('female_ejaculate', megami, {}, {});
  assert.ok(em.total_volume_ml > ea.total_volume_ml, 'ejaculate volume follows profile gain');
  assert.ok(ea.total_volume_ml >= 1 && em.total_volume_ml <= 10, 'both inside the measured few-mL class');
});

/* 6 — determinism + rate systems honesty */
check('determinism, and rate systems carry their measured absences', () => {
  const a = emissionPattern('void', adri, { bladderMl: 350 }, {});
  const b = emissionPattern('void', adri, { bladderMl: 350 }, {});
  assert.deepStrictEqual(a, b);
  assert.ok(a.pulses[0].velocity_ms >= 0.5 && a.pulses[0].velocity_ms <= 0.8, 'void exit velocity inside the DERIVED band');
  const sebum = rateCurve('sebum', adri, {});
  assert.strictEqual(sebum.onset_latency_s, null, 'sebum has NO acute onset — measured absence');
  const sweat = rateCurve('emotional_sweat', adri, {});
  assert.ok(sweat.onset_latency_s >= 1 && sweat.onset_latency_s <= 3, 'emotional sweat latency 1–3 s');
});

console.log(`\nemission-patterns: ${checks} checks passed`);
