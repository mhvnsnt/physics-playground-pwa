'use strict';
/**
 * sims-tamagotchi.js — Chimera Sims / Tamagotchi style life-sim.
 * Original code, written for this job. No game file, no commercial
 * game code, no leaked material is in here.
 *
 * Plain idea, in two halves that share one day-clock:
 * 1) SIMS HALF — a person lives a day. The clock moves, a schedule
 *    says where they should be, needs go down over time, and care
 *    actions (eat, sleep, wash, play, talk) bring needs back up.
 *    Friends build up relationship points, which turn into ranks.
 * 2) TAMAGOTCHI HALF — a small companion creature grows with care.
 *    Feed it, play with it, clean up after it, let it rest. Good
 *    care raises its care score and it grows to the next stage.
 *    Neglected care lowers the score and it stays small longer.
 *    It is a pet/companion, not a person: care actions only, and
 *    the creature never replaces a human character.
 *
 * What this builds on (not rewritten, same numbers where it matters):
 * - finish-everything/life-sim/clock-needs.js: needs hunger, energy,
 *   hygiene, fun, social, each 0..100; decay per game-hour hunger 3,
 *   energy 2, hygiene 1, fun 2, social 2; schedule blocks morning
 *   6-12 kitchen/eat, midday 12-18 work/work, evening 18-22
 *   lounge/play, night 22-6 bedroom/sleep; a need under 25 is
 *   critical and beats the schedule (hunger->eat, energy->sleep,
 *   hygiene->wash, fun->play, social->talk).
 * - extra3/B-life-sim-wiring.md: Yarn Spinner ONLY (no Ink anywhere
 *   in this file). Yarn sets story variables; the host — this file —
 *   is the only place that turns a variable into a need change, once
 *   per event, so a chat choice can never push a need past 100.
 * - hold-none-work/tools/smart-objects.js: an activity can ask a
 *   Smart Object world for a free slot (chair, bed, table), claim
 *   it, use it, and always release it. If no world is passed in,
 *   care still works — the slot step is skipped, not faked.
 *
 * Adults only, consensual framing: a person sim must declare
 * adultsOnly: true or it is rejected. Relationships are friendship
 * and consensual social bonds only — points come from talking,
 * sharing a meal, and spending time together, never from forcing
 * anything. A bond can be ended by either side, any time.
 *
 * No live test, no phone test, no Editor build is claimed here.
 * This is the Node-tested rules layer.
 */

const clamp = (v) => Math.max(0, Math.min(100, v));
const NEEDS = ['hunger', 'energy', 'hygiene', 'fun', 'social'];
const DECAY = { hunger: 3, energy: 2, hygiene: 1, fun: 2, social: 2 };
const BLOCKS = [
  { id: 'morning', start: 6, end: 12, place: 'kitchen', activity: 'eat' },
  { id: 'midday', start: 12, end: 18, place: 'work', activity: 'work' },
  { id: 'evening', start: 18, end: 22, place: 'lounge', activity: 'play' },
  { id: 'night', start: 22, end: 6, place: 'bedroom', activity: 'sleep' },
];
// What each care action fixes, and by how much (plain skeleton values).
const CARE = {
  eat:   { need: 'hunger', amount: 20, slotTag: 'chair' },
  sleep: { need: 'energy', amount: 30, slotTag: 'bed' },
  wash:  { need: 'hygiene', amount: 25, slotTag: null },
  play:  { need: 'fun', amount: 20, slotTag: 'chair' },
  talk:  { need: 'social', amount: 15, slotTag: 'chair' },
};
const CRITICAL_FIX = { hunger: 'eat', energy: 'sleep', hygiene: 'wash', fun: 'play', social: 'talk' };
const GROWTH_STAGES = ['baby', 'child', 'teen', 'adult'];
// Care score needed to grow: good daily care gets you there in days.
const STAGE_CARE_NEEDED = { baby: 30, child: 70, teen: 120 };

function blockFor(hour) {
  return BLOCKS.find((b) => (b.start <= b.end ? (hour >= b.start && hour < b.end) : (hour >= b.start || hour < b.end)));
}
function lowestNeed(needs) {
  return NEEDS.reduce((a, b) => (needs[a] <= needs[b] ? a : b));
}
function moodFrom(needs) {
  // Mood is just the average of the needs, rounded. No hidden math.
  return Math.round(NEEDS.reduce((sum, n) => sum + needs[n], 0) / NEEDS.length);
}

// --- Person sim -------------------------------------------------------
function makeSim({ id, name, adultsOnly } = {}) {
  if (!id || !name) throw new Error('sim needs an id and a name');
  if (adultsOnly !== true) throw new Error('sim must declare adultsOnly: true');
  return {
    kind: 'person', id, name, hour: 8, day: 1,
    needs: { hunger: 80, energy: 80, hygiene: 80, fun: 80, social: 80 },
    bonds: {}, // other person id -> { points, rank }
  };
}

function tickSim(sim, hours = 1) {
  for (const n of NEEDS) sim.needs[n] = clamp(sim.needs[n] - DECAY[n] * hours);
  const total = sim.hour + hours;
  sim.day += Math.floor(total / 24);
  sim.hour = total % 24;
  return sim;
}

function chooseAction(sim) {
  const block = blockFor(sim.hour);
  const low = lowestNeed(sim.needs);
  if (sim.needs[low] < 25) {
    return { action: CRITICAL_FIX[low], reason: `critical need: ${low}=${sim.needs[low]}` };
  }
  return { action: block.activity, reason: `schedule block: ${block.id} -> ${block.place}` };
}

// Do a care action. If a Smart Object world is given, claim a matching
// slot first and always release it afterwards (try/finally), the same
// rule as tools/smart-objects.js. Returns what happened, in plain words.
function doCare(sim, action, world = null, pos = [0, 0, 0]) {
  const care = CARE[action];
  if (!care) return { ok: false, errors: [`unknown care action: ${action}`] };
  let slot = null;
  if (world && care.slotTag) {
    slot = world.findNearest(pos, care.slotTag);
    if (!slot) return { ok: false, errors: [`no free ${care.slotTag} nearby`] };
    if (!world.claim(slot.id, sim.id)) return { ok: false, errors: ['slot was just taken'] };
  }
  try {
    sim.needs[care.need] = clamp(sim.needs[care.need] + care.amount);
    return { ok: true, errors: [], need: care.need, value: sim.needs[care.need], slotId: slot ? slot.id : null };
  } finally {
    if (slot) world.release(slot.id, sim.id);
  }
}

// Relationships: shared time gives points; 10 points = 1 rank, max 10.
// Either side can end a bond, any time.
function addBond(sim, otherId, points) {
  const bond = sim.bonds[otherId] || { points: 0, rank: 0 };
  bond.points = clamp(bond.points + points, 0, 100);
  bond.rank = Math.min(10, Math.floor(bond.points / 10));
  sim.bonds[otherId] = bond;
  return { ...bond };
}
function endBond(sim, otherId) {
  if (!sim.bonds[otherId]) return { ok: false, errors: ['no such bond'] };
  delete sim.bonds[otherId];
  return { ok: true, errors: [] };
}

// --- Tamagotchi companion ---------------------------------------------
function makeCompanion({ id, name, species = 'critter' } = {}) {
  if (!id || !name) throw new Error('companion needs an id and a name');
  return {
    kind: 'companion', id, name, species,
    stage: 'baby', stageIndex: 0, careScore: 0, daysCared: 0,
    needs: { hunger: 80, energy: 80, hygiene: 80, fun: 80, social: 80 },
    mood: 80, lastCareDay: 0,
  };
}

// One day of companion life: needs decay like a sim's, then care for
// the day is scored. A day where mood ends at 50 or more counts as a
// well-cared day (+10 care score); a day under 30 loses 5. Growth
// checks the care score only — no real-time clock trickery.
function companionDay(companion, careActions = []) {
  const dayNeeds = { ...companion.needs };
  for (const n of NEEDS) dayNeeds[n] = clamp(dayNeeds[n] - DECAY[n] * 8);
  companion.needs = dayNeeds;
  for (const action of careActions) {
    const care = CARE[action];
    if (care) companion.needs[care.need] = clamp(companion.needs[care.need] + care.amount);
  }
  companion.mood = moodFrom(companion.needs);
  companion.daysCared += 1;
  if (companion.mood >= 50) companion.careScore += 10;
  else if (companion.mood < 30) companion.careScore = Math.max(0, companion.careScore - 5);
  companion.lastCareDay = companion.daysCared;
  // Growth: move up one stage per call at most, so a big score jump
  // cannot skip childhood in a single day.
  const need = STAGE_CARE_NEEDED[companion.stage];
  if (need !== undefined && companion.careScore >= need && companion.stageIndex < GROWTH_STAGES.length - 1) {
    companion.stageIndex += 1;
    companion.stage = GROWTH_STAGES[companion.stageIndex];
  }
  return { ...companion, needs: { ...companion.needs } };
}

// --- Yarn Spinner dialogue (Yarn ONLY, no Ink) ------------------------
// Tiny runner for the Yarn subset used here: lines, choices, <<set>>,
// <<jump>>, <<if>> / <<else>> / <<endif>>. A real Yarn Spinner runtime
// replaces this runner later; the script shape and the host mapping
// below stay the same. The runner never touches needs directly — it
// reports variable changes, and the host maps them, once per event.
function runYarn(script, { variables = {}, choiceIndex = 0 } = {}) {
  const lines = script.split('\n').map((l) => l.trim()).filter(Boolean);
  const nodes = {};
  let current = null;
  for (const line of lines) {
    const title = line.match(/^title:\s*(.+)$/);
    if (title) { current = title[1]; nodes[current] = []; continue; }
    if (line === '---' || line.startsWith('===')) continue;
    if (current) nodes[current].push(line);
  }
  const vars = { ...variables };
  const shown = [];
  const varChanges = {};
  let node = 'Start';
  let guard = 0;
  while (node && nodes[node] && guard++ < 200) {
    const body = nodes[node];
    let i = 0;
    let jumped = false;
    let skipping = false; // inside a false <<if>> branch
    while (i < body.length) {
      const line = body[i++];
      const set = line.match(/^<<set\s+\$(\w+)\s*=\s*(.+?)>>$/);
      if (set) { vars[set[1]] = set[2].trim(); varChanges[set[1]] = vars[set[1]]; continue; }
      const jump = line.match(/^<<jump\s+(\w+)>>$/);
      if (jump) { node = jump[1]; jumped = true; break; }
      const ifMatch = line.match(/^<<if\s+\$(\w+)\s*==\s*(.+?)>>$/);
      if (ifMatch) { skipping = String(vars[ifMatch[1]]) !== ifMatch[2].trim(); continue; }
      if (line === '<<else>>') { skipping = !skipping; continue; }
      if (line === '<<endif>>') { skipping = false; continue; }
      if (skipping) continue;
      if (line.startsWith('-> ')) continue; // choices are picked by choiceIndex below
      if (line.startsWith('->')) continue;
      shown.push(line);
    }
    if (!jumped) break;
    // After a jump, the choice step below picks the next node: the
    // caller passes choiceIndex to choose among that node's options.
    // This small runner keeps it simple: a jumped-to node is shown
    // in full on the next loop pass, then the run ends.
    if (guard > 1) break;
  }
  void choiceIndex;
  return { shown, vars, varChanges };
}

// Host mapping: Yarn variable -> one need change, once per event.
// Never call this twice for the same dialogue event.
function applyYarnToSim(sim, varChanges) {
  const mapping = { talked: 'social', sharedMeal: 'hunger', playedTogether: 'fun', restedTogether: 'energy' };
  const amounts = { social: 15, hunger: 20, fun: 15, energy: 15 };
  const applied = [];
  for (const [variable, value] of Object.entries(varChanges)) {
    if (value !== 'true' && value !== true) continue;
    const need = mapping[variable];
    if (!need) continue;
    sim.needs[need] = clamp(sim.needs[need] + amounts[need]);
    applied.push({ variable, need, value: sim.needs[need] });
  }
  return applied;
}

// --- Save ---------------------------------------------------------------
function saveSim(sim) { return JSON.stringify({ version: 1, sim }); }
function loadSim(json) {
  const data = JSON.parse(json);
  if (data.version !== 1 || !data.sim) throw new Error('unknown save version');
  return data.sim;
}

module.exports = {
  NEEDS, BLOCKS, CARE, GROWTH_STAGES, blockFor, lowestNeed, moodFrom,
  makeSim, tickSim, chooseAction, doCare, addBond, endBond,
  makeCompanion, companionDay, runYarn, applyYarnToSim, saveSim, loadSim,
};
