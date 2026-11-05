// LIFE-SIM CORE — Sims-like needs / routines / relationships / events / mood+lust.
// Own code, data-driven. Pattern rebuilt from OBSERVED Sims behaviour (see RESEARCH.md):
// 8 motives, 0..100, decay over game-hours, objects advertise what they satisfy
// (smart objects), the Sim picks the highest-utility advertisement, mood is the
// weighted sum of motives. No Sims code, art, or dialogue is used.
// Decay hours measured from published Sims guides: hunger 8h, bladder 7h,
// energy 14h, hygiene 16h, social 18h, fun 12h, comfort 8h, room 24h to empty.
export const NEEDS = {
  hunger:   { label: 'Hunger',   hoursToEmpty: 8,  critical: true,  weight: 1.5 },
  bladder:  { label: 'Bladder',  hoursToEmpty: 7,  critical: true,  weight: 1.4 },
  energy:   { label: 'Energy',   hoursToEmpty: 14, critical: true,  weight: 1.3 },
  hygiene:  { label: 'Hygiene',  hoursToEmpty: 16, critical: false, weight: 1.0 },
  social:   { label: 'Social',   hoursToEmpty: 18, critical: false, weight: 1.0 },
  fun:      { label: 'Fun',      hoursToEmpty: 12, critical: false, weight: 1.0 },
  comfort:  { label: 'Comfort',  hoursToEmpty: 8,  critical: false, weight: 0.9 },
  room:     { label: 'Room',     hoursToEmpty: 24, critical: false, weight: 0.7 },
  lust:     { label: 'Lust',     hoursToEmpty: 48, critical: false, weight: 1.2, island: true },
};
export const clamp01 = (v) => Math.max(0, Math.min(100, v));
export function newNeeds(overrides = {}) {
  const n = {};
  for (const k of Object.keys(NEEDS)) n[k] = overrides[k] ?? 80;
  return n;
}
// Advance needs by gameHours. Context flags speed/slow decay (Sims-observed:
// bladder decays faster while eating; energy does not drop while sleeping).
export function tickNeeds(needs, gameHours, ctx = {}) {
  const out = { ...needs };
  for (const [k, def] of Object.entries(NEEDS)) {
    let rate = 100 / def.hoursToEmpty;
    if (k === 'bladder' && ctx.eating) rate *= 1.5;
    if (k === 'energy' && ctx.sleeping) rate = 0;
    if (k === 'social' && ctx.withOthers) rate = 0;
    if (k === 'lust' && ctx.alone) rate *= 0.5; // lust builds slower alone
    out[k] = clamp01(out[k] - rate * gameHours);
  }
  return out;
}
// Motive curve: physiological needs spike in urgency when low, flatten when full;
// social/fun stay useful even when high (Maslovian, per GMTK "How The Sims Think").
export function urgency(needKey, value) {
  const def = NEEDS[needKey];
  const deficit = (100 - value) / 100;
  if (['hunger', 'bladder', 'energy'].includes(needKey)) return Math.pow(deficit, 2) * def.weight;
  return (0.25 + 0.75 * deficit) * deficit * def.weight; // never drops to zero
}
// A smart object advertises { need, gain, distance }. Utility = urgency * gain,
// discounted a little by distance (Sims paper: distance is a small multiplier).
export function scoreAdvertisement(needKey, value, ad) {
  const distFactor = 1 / (1 + (ad.distance ?? 0) * 0.05);
  return urgency(needKey, value) * (ad.gain ?? 0) * distFactor;
}
export function pickBestAction(needs, advertisements) {
  let best = null, bestScore = -Infinity;
  for (const ad of advertisements) {
    const s = scoreAdvertisement(ad.need, needs[ad.need] ?? 50, ad);
    if (s > bestScore) { bestScore = s; best = ad; }
  }
  return best;
}
export function applyAction(needs, ad) {
  const out = { ...needs };
  out[ad.need] = clamp01(out[ad.need] + (ad.gain ?? 0));
  for (const [k, g] of Object.entries(ad.sideEffects ?? {})) out[k] = clamp01(out[k] + g);
  return out;
}
// Mood: weighted mean of the 8 classic motives (lust excluded from mood — it has
// its own stage meter). Critical need at 0 => collapsed flag (Sims: pass out).
export function mood(needs) {
  let sum = 0, w = 0;
  for (const [k, def] of Object.entries(NEEDS)) {
    if (def.island) continue;
    sum += needs[k] * def.weight; w += def.weight;
  }
  const value = sum / w;
  const collapsed = ['hunger', 'bladder', 'energy'].some((k) => needs[k] <= 0);
  return { value: Math.round(value * 10) / 10, label: value >= 75 ? 'Happy' : value >= 50 ? 'Okay' : value >= 25 ? 'Unhappy' : 'Miserable', collapsed };
}
// ---- Relationships: pair score -100..100, status bands (Sims-observed pattern) ----
export function relationshipStatus(score) {
  if (score <= -60) return 'Enemy';
  if (score <= -20) return 'Disliked';
  if (score < 20) return 'Acquaintance';
  if (score < 50) return 'Friend';
  if (score < 80) return 'Close Friend';
  return 'Romantic';
}
export function newRelationship() { return { score: 0, status: 'Acquaintance', interactions: 0, lastMetDay: 0 }; }
export function interact(rel, delta, day) {
  const score = Math.max(-100, Math.min(100, rel.score + delta));
  return { score, status: relationshipStatus(score), interactions: rel.interactions + 1, lastMetDay: day };
}
// ---- Daily events: data-driven triggers evaluated each game hour ----
export const DAILY_EVENTS = [
  { id: 'morning-market', hour: 8, area: 'village', text: 'The village market opens; stalls set out the morning catch.' },
  { id: 'lake-noon', hour: 12, area: 'lake', text: 'Midday sun on the lake; someone is always swimming at noon.' },
  { id: 'forest-dusk', hour: 18, area: 'forest', text: 'Fireflies come out over the forest path at dusk.' },
  { id: 'festival-friday', hour: 19, area: 'village', weekday: 5, text: 'Friday bonfire on the village green.' },
];
export function eventsDue(day, hour, area, firedIds = new Set()) {
  return DAILY_EVENTS.filter((e) =>
    e.hour === hour && e.area === area && (e.weekday === undefined || e.weekday === day % 7) && !firedIds.has(`${day}:${e.id}`));
}
// ---- Per-character daily schedules (data, not code) ----
export const SCHEDULES = {
  adri: [
    { from: 7, to: 9, area: 'village', activity: 'breakfast-market' },
    { from: 9, to: 12, area: 'lake', activity: 'swim' },
    { from: 12, to: 14, area: 'village', activity: 'lunch-rest' },
    { from: 14, to: 18, area: 'forest', activity: 'forage-walk' },
    { from: 18, to: 22, area: 'village', activity: 'evening-social' },
    { from: 22, to: 7, area: 'village', activity: 'sleep' },
  ],
  kiriko: [
    { from: 6, to: 9, area: 'forest', activity: 'training' },
    { from: 9, to: 13, area: 'village', activity: 'shop-work' },
    { from: 13, to: 17, area: 'lake', activity: 'fish-rest' },
    { from: 17, to: 21, area: 'village', activity: 'evening-social' },
    { from: 21, to: 6, area: 'village', activity: 'sleep' },
  ],
  qhala: [
    { from: 8, to: 11, area: 'lake', activity: 'sunbathe' },
    { from: 11, to: 15, area: 'forest', activity: 'hunt-forage' },
    { from: 15, to: 19, area: 'village', activity: 'trade' },
    { from: 19, to: 23, area: 'lake', activity: 'night-swim' },
    { from: 23, to: 8, area: 'forest', activity: 'sleep' },
  ],
};
export function scheduleAt(slug, hour) {
  const s = SCHEDULES[slug];
  if (!s) return null;
  return s.find((e) => (e.from <= e.to ? hour >= e.from && hour < e.to : hour >= e.from || hour < e.to)) ?? null;
}
