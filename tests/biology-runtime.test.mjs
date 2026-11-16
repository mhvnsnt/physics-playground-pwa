// biology-runtime.test.mjs — body-state engine checks (BIOLOGY-SYSTEM §3 + §7).
// Run: node tests/biology-runtime.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { createBodyState, deriveLimits } from '../docs/build-a-bitch/biology-runtime/body-state.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const load = (n) => JSON.parse(readFileSync(join(here, '../docs/build-a-bitch/biology-profiles', n), 'utf8'));
const adri = load('adri-biology-profile-v1.json');
const megami = load('megami-biology-profile-v1.json');
let checks = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); checks += 1; console.log('  ok -', msg); };
const count = (b, t) => b.events.filter((e) => e.type === t).length;

// --- (a) limits are HER profile fields, structurally different per character
console.log('(a) per-character limits (owner rule part 1)');
{
  const la = deriveLimits(adri), lm = deriveLimits(megami);
  ok(la.bladderCapacityMl === 320 && lm.bladderCapacityMl === 420, 'bladder capacity from profile: Adri 320 mL vs Megami 420 mL');
  ok(la.gastricComfortMl === 800 && lm.gastricComfortMl === 1000, 'gastric capacity from profile: Adri 800 mL vs Megami 1000 mL');
  ok(Math.abs(la.gagEffectiveThreshold - 0.105) < 1e-9, 'Adri gag threshold 0.15 × sensitive 0.7 = 0.105');
  ok(Math.abs(lm.gagEffectiveThreshold - 0.56) < 1e-9, 'Megami gag threshold 0.35 × low 1.6 = 0.56');
  ok(la.rectalUrgencyMl !== lm.rectalUrgencyMl, 'rectal urgency derived per profile (tone × transit), not a global constant');
}

// --- (b) gastric hard limit: clamps at HER ceiling, limit event fires
console.log('(b) gastric limit');
{
  const b = createBodyState(adri);
  b.eat({ volume_ml: 2000, fat_g: 10, fiber_g: 2, dominant_colour: 'test' });
  ok(b.state().stomach_fill_ml <= b.limits.gastricHardMl, `fill clamped at her hard limit (${b.state().stomach_fill_ml} ≤ ${Math.round(b.limits.gastricHardMl)})`);
  ok(count(b, 'gastric_limit') === 1, 'gastric_limit event fired at HER limit, excess routed to emetic load');
}

// --- (c) bladder: never exceeds HER capacity; capacity reflex voids involuntarily
console.log('(c) bladder capacity reflex');
{
  const b = createBodyState(adri, { initialBladderMl: 300 });
  let maxSeen = 0, fired = false;
  for (let m = 0; m < 480 && !fired; m++) {
    b.tick(1, {});
    maxSeen = Math.max(maxSeen, b.state().bladder_ml);
    if (count(b, 'void_involuntary')) fired = true;
  }
  ok(fired, 'void_involuntary fired when fill reached her capacity');
  ok(maxSeen <= 320, `bladder never exceeded her 320 mL capacity (max seen ${maxSeen})`);
  const ev = b.events.find((e) => e.type === 'void_involuntary');
  ok(ev && ev.source_field === 'bladder_capacity_class', 'void payload names its profile source field');
}

// --- (d) gastrocolic coupling: urge lands inside the 15–90 min post-meal window
console.log('(d) gastrocolic reflex');
{
  const b = createBodyState(adri); // IBS-leaning flag amplifies (health_flags)
  b.eat({ volume_ml: 650, fat_g: 25, fiber_g: 6, coffee: true, dominant_colour: 'oat-brown' });
  for (let m = 0; m < 120; m++) b.tick(1, {});
  const g = b.events.find((e) => e.type === 'gastrocolic_urge');
  ok(!!g, 'gastrocolic_urge fired after breakfast');
  ok(g.minutes_after_meal >= 15 && g.minutes_after_meal <= 90, `urge at ${g.minutes_after_meal} min post-meal — inside the 15–90 min window`);
  ok(g.amplified === true, 'IBS-leaning amplification recorded from her health_flags');
}

// --- (e) rectal urge FADES when deferred (accommodation, not a monotonic climb)
console.log('(e) urge fade');
{
  const b = createBodyState(adri, { initialRectalG: 250 });
  for (let m = 0; m < 10; m++) b.tick(1, { asleep: true });
  ok(count(b, 'bowel_urge') >= 1, 'urgency registered');
  ok(count(b, 'bowel_urge_faded') >= 1, 'bowel_urge_faded fired — deferred urge accommodates in ~1–2 min');
  ok(b.state().rectal_g === 250, 'no release while deferred below her max (fade is not a release)');
}

// --- (f) exertion is a live axis (owner rule part 2): same girl, same meal, different timeline
console.log('(f) exertion axis');
{
  const rest = createBodyState(adri), work = createBodyState(adri);
  for (const b of [rest, work]) b.eat({ volume_ml: 600, fat_g: 20, fiber_g: 5, dominant_colour: 'x' });
  work.setInputs({ exertion: 0.85 });
  for (let m = 0; m < 60; m++) { rest.tick(1, {}); work.tick(1, {}); }
  ok(count(work, 'sweat_onset') === 1 && count(rest, 'sweat_onset') === 0, 'thermal sweat onset only under exertion (minutes-latency system)');
  ok(work.state().sweat_thermal_ml > 0 && rest.state().sweat_thermal_ml === 0, `sweat volume diverges: ${work.state().sweat_thermal_ml} mL vs 0 at rest`);
  ok(work.state().stomach_fill_ml > rest.state().stomach_fill_ml, 'high exertion slows gastric emptying — same meal, fuller stomach');
  ok(work.state().heart_rate > rest.state().heart_rate, 'heart rate rides the exertion axis');
}

// --- (g) sebum: slow endocrine variable ONLY — no acute route from stress/exertion
console.log('(g) sebum honesty flag');
{
  const b = createBodyState(adri);
  const before = b.state().sebum_class;
  b.setInputs({ stress: 1, exertion: 1 });
  for (let m = 0; m < 120; m++) b.tick(1, {});
  ok(b.state().sebum_class === before, 'sebum class unchanged by acute stress/exertion (checked-and-excluded claim)');
}

// --- (h) fear voiding: high-threshold gate — sub-threshold states NEVER fire it
console.log('(h) fear voiding gate');
{
  const b = createBodyState(adri, { initialBladderMl: 150, initialRectalG: 50 });
  for (let i = 0; i < 25; i++) b.applyFright();
  ok(count(b, 'fear_evacuation') === 0, 'no fear evacuation below her thresholds (low-probability/high-threshold model, no fixed %)');
}

// --- (i) squirting is a BLADDER event; ejaculate is a separate gland event
console.log('(i) squirt vs ejaculate');
{
  const b = createBodyState(adri, { squirtEnabled: true, initialBladderMl: 200 });
  b.setInputs({ arousal: 0.9 });
  const before = b.state().bladder_ml;
  b.applyOrgasm();
  const sq = b.events.find((e) => e.type === 'squirt');
  const ej = b.events.find((e) => e.type === 'female_ejaculate');
  ok(!!sq && /bladder/.test(sq.source), 'squirt emitted as a bladder-origin event (Salama 2015)');
  ok(!!ej && /Skene/.test(ej.source), 'female_ejaculate emitted separately as a Skene secretion');
  ok(b.state().bladder_ml < before, 'bladder volume actually dropped at the squirt event');
}

// --- (j) emetic machine: PHASE RULE — retching expels nothing; series declines
console.log('(j) emetic phase rule + declining series');
{
  const b = createBodyState(adri); // sensitive gag 0.105, vomit threshold 0.45
  b.drink(400, 'lime-green');
  b.eat({ volume_ml: 500, fat_g: 10, fiber_g: 2, dominant_colour: 'lime-green' });
  for (let i = 0; i < 6; i++) { b.applyGagStimulus(0.85, 1); for (let q = 0; q < 8; q++) b.tick(0.25, {}); }
  for (let q = 0; q < 40; q++) b.tick(0.25, {});
  const retches = b.events.filter((e) => e.type === 'retch');
  const exps = b.events.filter((e) => e.type === 'expulsion');
  ok(retches.length > 0 && retches.every((e) => e.emitter_ml === 0), `all ${retches.length} retches emitted 0 mL — retching expels nothing (§7.1)`);
  ok(exps.length >= 2, `expulsion series ran (${exps.length} events)`);
  ok(exps[1].volume_ml < exps[0].volume_ml, `series declines steeply: ${exps[0].volume_ml} → ${exps[1].volume_ml} mL`);
  ok(exps.every((e) => /DERIVED/.test(e.velocity_basis)), 'stream velocity labelled DERIVED on every expulsion (never measured)');
}

// --- (k) organ layer consumption: organs tick on the engine clock and report state
console.log('(k) organ-layer consumption');
{
  const b = createBodyState(adri);
  b.setInputs({ arousal: 0.8 });
  for (let m = 0; m < 180; m++) b.tick(1, {});
  const peri = b.state().organ_clock_counts['uterine-peristalsis'] || 0;
  ok(peri > 0, `uterus ticked through the engine (${peri} peristalsis cycles tallied via organ-reactivity)`);
  ok(b.state().organs.vaginal.lubrication01 > 0, 'vaginal canal state advanced by engine arousal stimuli');
  ok(typeof b.state().organs.rectal.pressureMmHg === 'number', 'rectal canal pressure state exposed');
  b.applyOrgasm();
  ok(b.events.some((e) => e.via === 'organ-reactivity' && (e.type === 'orgasm-start' || e.type === 'uterine-orgasm-sync')), 'orgasm drove the organ contraction train + uterus sync');
}

// --- (l) 24 h divergence: identical schedule, different women (demo policy, compact)
console.log('(l) 24 h divergence');
{
  const day = (profile) => {
    const b = createBodyState(profile);
    for (let minute = 0; minute < 1440; minute++) {
      if (minute === 60) b.eat({ volume_ml: 650, fat_g: 25, fiber_g: 6, fermentable_g: 4, coffee: true, dominant_colour: 'oat-brown' });
      if (minute === 420) b.eat({ volume_ml: 700, fat_g: 20, fiber_g: 8, fermentable_g: 12, dominant_colour: 'garden-green' });
      if (minute === 660) b.setInputs({ exertion: 0.85 });
      if (minute === 720) b.setInputs({ exertion: 0.2 });
      if (minute === 810) b.eat({ volume_ml: 800, fat_g: 35, fiber_g: 5, fermentable_g: 3, dominant_colour: 'tomato-red' });
      const asleep = minute >= 1020;
      b.tick(1, { asleep });
      const st = b.state();
      if (!asleep && st.bladder_ml >= b.limits.bladderCapacityMl * 0.75) b.voidBladder();
      if (!asleep && (minute < 660 || minute >= 720) && st.rectal_g >= b.limits.rectalUrgencyMl) b.releaseBowel();
    }
    return b;
  };
  const a = day(adri), m = day(megami);
  const sig = (b) => b.events.map((e) => e.type).join(',');
  ok(sig(a) !== sig(m), 'event timelines differ under an identical schedule');
  ok(count(a, 'gastrocolic_urge') !== count(m, 'gastrocolic_urge') || count(a, 'bowel_release') !== count(m, 'bowel_release') || count(a, 'void') !== count(m, 'void'),
    `traceable divergence — gastrocolic urges A${count(a, 'gastrocolic_urge')}/M${count(m, 'gastrocolic_urge')}, bowel releases A${count(a, 'bowel_release')}/M${count(m, 'bowel_release')}, voids A${count(a, 'void')}/M${count(m, 'void')}`);
  ok(a.state().sweat_thermal_ml !== m.state().sweat_thermal_ml, `same exercise block, different sweat (her sweat_rate_class): A${a.state().sweat_thermal_ml} vs M${m.state().sweat_thermal_ml} mL`);
}

console.log('(m) extreme-tail profiles: flagged, never clamped (owner direction 2026-11-08 23:52 CST)');
{
  ok(deriveLimits(adri).flags.length === 0 && deriveLimits(megami).flags.length === 0, 'landed roster profiles flag nothing — their values sit inside the typical bands');
  const extreme = JSON.parse(JSON.stringify(megami));
  const set = (k, v) => { extreme.profile[k] = { ...extreme.profile[k], value: v }; };
  set('bladder_capacity_class', 1100); set('gastric_capacity_class', 2600);
  set('anal_sphincter_tone_class', 180); set('whole_gut_transit_h', [60, 120]);
  const L = deriveLimits(extreme);
  ok(L.bladderCapacityMl === 1100 && L.gastricComfortMl === 2600, 'extreme capacities pass through unclamped (1100 mL bladder, 2600 mL gastric)');
  ok(L.rectalUrgencyMl > 280, `rectal urgency ${Math.round(L.rectalUrgencyMl)} exceeds the old typical cap 280 — derived from her tone × transit, not pulled back`);
  ok(L.fatigueCeiling === 180, 'fatigue ceiling = her extreme tone (180), not clamped to the old 90');
  ok(L.flags.some(f => f.field === 'bladderCapacityMl' && f.status === 'beyond-typical'), 'extreme values are FLAGGED beyond-typical in limits.flags');
  ok(L.flags.every(f => f.status === 'beyond-typical' || f.status === 'beyond-envelope'), 'validation flags only — nothing is ever rejected');
  const b = createBodyState(extreme, { initialBladderMl: 1000 });
  for (let m = 0; m < 30; m++) b.tick(1, {});
  ok(count(b, 'void_involuntary') === 0 && b.state().bladder_ml >= 1000, "engine honours her extreme capacity — no reflex void at a typical girl's overflow point");
  const beyond = JSON.parse(JSON.stringify(megami));
  beyond.profile.bladder_capacity_class = { ...beyond.profile.bladder_capacity_class, value: 2600 };
  const Lb = deriveLimits(beyond);
  ok(Lb.bladderCapacityMl === 2600 && Lb.flags.some(f => f.field === 'bladderCapacityMl' && f.status === 'beyond-envelope'), 'beyond-envelope values are accepted as data and flagged beyond-envelope — still not clamped');
}

console.log(`\nbiology-runtime: ${checks} checks passed`);
