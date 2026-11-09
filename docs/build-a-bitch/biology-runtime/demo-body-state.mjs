// Biology Runtime demo: 24 h of body-state for Adri and Megami from
// their landed biology-profile/v1 JSONs, plus a gag-probe scene.
// Run:  node docs/build-a-bitch/biology-runtime/demo-body-state.mjs
// Same meals, same schedule for both — every divergence in the two
// timelines traces to a named profile field (setup/limits) or to the
// live exertion axis (state), per the owner's rule (2026-11-08):
// "it varies per bitch per how her body is set up and her biological
// limits and exertions."
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import Bio from './body-state.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const load = (n) => JSON.parse(readFileSync(join(root, 'biology-profiles', n), 'utf8'));

const SCHEDULE = [
  { at: 60, run: (b) => b.eat({ volume_ml: 650, fat_g: 25, fiber_g: 6, fermentable_g: 4, coffee: true, dominant_colour: 'oat-brown' }), label: 'breakfast (+coffee)' },
  { at: 180, run: (b) => b.applyAbdominalSpike('cough'), label: 'coughing fit' },
  { at: 240, run: (b) => b.drink(250), label: 'water 250 mL' },
  { at: 420, run: (b) => b.eat({ volume_ml: 700, fat_g: 20, fiber_g: 8, fermentable_g: 12, dominant_colour: 'garden-green' }), label: 'lunch' },
  { at: 540, run: (b) => b.drink(250), label: 'water 250 mL' },
  { at: 660, run: (b) => b.setInputs({ exertion: 0.85 }), label: 'EXERCISE starts (exertion 0.85)' },
  { at: 720, run: (b) => b.setInputs({ exertion: 0.2 }), label: 'exercise ends' },
  { at: 810, run: (b) => b.eat({ volume_ml: 800, fat_g: 35, fiber_g: 5, fermentable_g: 3, dominant_colour: 'tomato-red' }), label: 'dinner' },
  { at: 900, run: (b) => { b.drink(200); b.applySocialTrigger(); b.applyLaughter(); }, label: 'water + embarrassing compliment + laughter' },
  { at: 1020, run: (b) => b.setInputs({ asleep: true }), label: 'sleep' },
];
const MAJOR = new Set(['eat', 'void', 'void_involuntary', 'stress_leak', 'giggle_void', 'bowel_release', 'bowel_urge', 'bowel_urge_faded', 'gastrocolic_urge', 'bladder_urge', 'sweat_onset', 'gastric_limit', 'emetic_prodrome', 'expulsion', 'blush', 'rem_vasocongestion', 'flatus', 'menses_start']);
const clock = (startMin, tMin) => {
  const m = (startMin + tMin) % 1440;
  return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(Math.floor(m % 60)).padStart(2, '0');
};

export function simulateDay(profile) {
  const b = Bio.createBodyState(profile);
  const log = [];
  for (let minute = 0; minute < 1440; minute++) {
    for (const s of SCHEDULE) if (s.at === minute) { s.run(b); log.push({ at: minute, label: s.label }); }
    const asleep = minute >= 1020;
    b.tick(1, { asleep });
    // driver policy: voluntary gates when awake; bowel release is
    // deferred while exercising (watch the urge fade instead)
    const st = b.state();
    if (!asleep && st.bladder_ml >= b.limits.bladderCapacityMl * 0.75) b.voidBladder();
    if (!asleep && minute < 660 || !asleep && minute >= 720) {
      if (st.rectal_g >= b.limits.rectalUrgencyMl) b.releaseBowel();
    }
  }
  return { body: b, log };
}

function printDay(profile) {
  const { body } = simulateDay(profile);
  console.log(`\n================ ${profile.subject} — 24 h (start 06:00) ================`);
  console.log('limits (from her profile):', JSON.stringify({
    gastric_ml: body.limits.gastricComfortMl, bladder_ml: body.limits.bladderCapacityMl,
    rectal_urgency_g: Math.round(body.limits.rectalUrgencyMl), rectal_max_g: Math.round(body.limits.rectalMaxMl),
    gag_threshold: Math.round(body.limits.gagEffectiveThreshold * 100) / 100, vomit_threshold: body.limits.vomitThreshold,
    fatigue_ceiling: Math.round(body.limits.fatigueCeiling),
  }));
  const schedByMinute = new Map(SCHEDULE.map((s) => [s.at, s.label]));
  let lastSched = -1;
  for (const e of body.events) {
    const minute = Math.round(e.t_h * 60);
    for (const s of SCHEDULE) if (s.at > lastSched && s.at <= minute) { console.log(`  [${clock(360, s.at)}] -- ${s.label}`); lastSched = s.at; }
    if (!MAJOR.has(e.type)) continue;
    const detail = Object.entries(e)
      .filter(([k]) => !['t_h', 'type', 'subject'].includes(k))
      .map(([k, v]) => `${k}=${v}`).join(' ');
    console.log(`  [${clock(360, minute)}] ${e.type} ${detail}`);
  }
  const st = body.state();
  const counts = {};
  for (const e of body.events) counts[e.type] = (counts[e.type] || 0) + 1;
  console.log('end state:', JSON.stringify({
    stomach_ml: st.stomach_fill_ml, rectal_g: st.rectal_g, bladder_ml: st.bladder_ml,
    sweat_thermal_ml: st.sweat_thermal_ml, fatigue: st.fatigue, cycle: st.cycle.phase,
  }));
  console.log('event counts:', JSON.stringify(counts));
  return body;
}

function gagProbe(profile) {
  const b = Bio.createBodyState(profile);
  b.drink(400, 'lime-green');
  for (let i = 0; i < 6; i++) {
    b.applyGagStimulus(0.85, 1);
    for (let q = 0; q < 8; q++) b.tick(0.25);
  }
  for (let q = 0; q < 24; q++) b.tick(0.25);
  const em = b.events.filter((e) => ['emetic_prodrome', 'retch', 'expulsion', 'emetic_refractory'].includes(e.type));
  console.log(`\n---- gag probe: ${profile.subject} (gag class=${b.limits.gagClass}, effective threshold=${Math.round(b.limits.gagEffectiveThreshold * 100) / 100}, vomit threshold=${b.limits.vomitThreshold}) ----`);
  if (!em.length) console.log('  no emetic events — her gag draw + vomit threshold hold (same stimulus train)');
  for (const e of em) console.log(`  t+${e.t_h}h ${e.type} ${e.volume_ml ? 'vol=' + e.volume_ml + 'mL colour=' + e.colour : ''}${e.emitter_ml !== undefined ? ' emitter_ml=' + e.emitter_ml : ''}${e.pressure_mmhg ? ' ' + e.pressure_mmhg + 'mmHg' : ''}`);
  return b;
}

const adri = load('adri-biology-profile-v1.json');
const megami = load('megami-biology-profile-v1.json');
const a = printDay(adri);
const m = printDay(megami);
gagProbe(adri);
gagProbe(megami);

console.log('\n================ divergence summary ================');
const count = (b, t) => b.events.filter((e) => e.type === t).length;
const first = (b, t) => { const e = b.events.find((x) => x.type === t); return e ? clock(360, Math.round(e.t_h * 60)) : '—'; };
console.log(`first gastrocolic urge:  Adri ${first(a, 'gastrocolic_urge')} (IBS-amplified, health_flags) vs Megami ${first(m, 'gastrocolic_urge')}`);
console.log(`bowel releases (24 h):   Adri ${count(a, 'bowel_release')} (bowel_events_per_week=4, transit 30–65 h) vs Megami ${count(m, 'bowel_release')} (8/week, transit 18–40 h)`);
console.log(`voids (24 h):            Adri ${count(a, 'void') + count(a, 'void_involuntary')} (bladder 320 mL) vs Megami ${count(m, 'void') + count(m, 'void_involuntary')} (bladder 420 mL)`);
console.log(`bowel urge fades:        Adri ${count(a, 'bowel_urge_faded')} vs Megami ${count(m, 'bowel_urge_faded')} (deferral during exercise/sleep — rectal accommodation)`);
console.log(`sweat (exercise block):  Adri ${a.state().sweat_thermal_ml} mL (sweat_rate_class=low) vs Megami ${m.state().sweat_thermal_ml} mL (typical) — same exertion, her rate`);
