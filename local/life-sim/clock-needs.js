// Physique Lab life-sim — Step 2: clock, schedule, needs (WIRING-ORDER.md Step 2).
// Plain, runnable, no engine needed. Needs are 0..100, clamped. Lowest need
// wins unless the schedule block says otherwise. This is the web-lab version;
// the Unreal version uses the same numbers and the same rule.
// Status: RUN + TESTED with node (see clock-needs.test.js output in status file).
// It is NOT the full Unreal town, NOT Yarn talk, NOT save/load — those are later steps.
export const NEEDS = ['hunger', 'energy', 'hygiene', 'fun', 'social'];
export const BLOCKS = [
  { id: 'morning', start: 6, end: 12, place: 'kitchen', activity: 'eat' },
  { id: 'midday', start: 12, end: 18, place: 'work', activity: 'work' },
  { id: 'evening', start: 18, end: 22, place: 'lounge', activity: 'play' },
  { id: 'night', start: 22, end: 6, place: 'bedroom', activity: 'sleep' },
];
const clamp = (v) => Math.max(0, Math.min(100, v));
export function makePerson(name) {
  return { name, hour: 8, needs: { hunger: 80, energy: 80, hygiene: 80, fun: 80, social: 80 } };
}
export function blockFor(hour) {
  return BLOCKS.find(b => b.start <= b.end ? (hour >= b.start && hour < b.end) : (hour >= b.start || hour < b.end));
}
export function tick(person, hours = 1) {
  // Needs decay per game-hour: hunger 3, energy 2, hygiene 1, fun 2, social 2.
  const decay = { hunger: 3, energy: 2, hygiene: 1, fun: 2, social: 2 };
  for (const n of NEEDS) person.needs[n] = clamp(person.needs[n] - decay[n] * hours);
  person.hour = (person.hour + hours) % 24;
  return person;
}
export function restore(person, need, amount) {
  person.needs[need] = clamp(person.needs[need] + amount);
  return person;
}
export function lowestNeed(person) {
  return NEEDS.reduce((a, b) => person.needs[a] <= person.needs[b] ? a : b);
}
export function chooseAction(person) {
  const block = blockFor(person.hour);
  const low = lowestNeed(person);
  // Schedule wins except when a need is critical (<25): then that need wins.
  if (person.needs[low] < 25) {
    const fix = { hunger: 'eat', energy: 'sleep', hygiene: 'wash', fun: 'play', social: 'talk' }[low];
    return { action: fix, reason: `critical need: ${low}=${person.needs[low]}` };
  }
  return { action: block.activity, reason: `schedule block: ${block.id} -> ${block.place}` };
}
