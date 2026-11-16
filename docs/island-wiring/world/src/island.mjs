// OPEN-WORLD ISLAND — MGI-like map / areas / NPC placement / wandering / shops / events.
// Own code. Pattern rebuilt from OBSERVED Monster Girl Island: Prologue behaviour
// (see RESEARCH.md): shipwrecked protagonist wakes on an island; fully 3D over-world
// map; areas include village/town, forests, beaches, caves; quests are fetch/help
// jobs from residents (e.g. Faranne's lost crabs — find items around the village);
// an NPC helper (Ophelia) gives a phone tracker app (Crabdar 9000) that points to
// quest items; Shift = run; talk to residents to advance; multiple dialogue choices
// and branching events. No MGI code, art, dialogue, or quest text is copied.
// COORDINATION with staged integrated-rebuild world (~/workspace/integrated-rebuild/):
// world.html is a fixed full-screen canvas with orbit camera; select-world.js lays the
// village square out on open ground with NPC walk lines x=8, x=-8, x=0, z=8, z=-6 and
// real Toybox prop rows at z=+3.5 / -3.5; world-content.js loads the 14 real prop GLBs;
// houses/trees are OWED there (no real environment files on disk). This island map
// REUSES those exact walk lines / prop rows as the village square coordinates, so the
// two staged worlds agree instead of duplicating a second layout.
export const AREAS = {
  village: { label: 'Village', center: [0, 0], bounds: { x: [-20, 20], z: [-20, 20] },
    desc: 'Houses, market stalls, the square with the prop rows (z=+3.5/-3.5) and NPC walk lines x=8/-8/0, z=8/-6.',
    unlockedFromStart: true, npcs: ['adri', 'kiriko'] },
  lake:    { label: 'Lake', center: [35, 5], bounds: { x: [22, 48], z: [-8, 18] },
    desc: 'Swimming and sunbathing; midday lake event.', unlockedFromStart: true, npcs: ['qhala'] },
  forest:  { label: 'Forest', center: [-30, 15], bounds: { x: [-48, -12], z: [2, 28] },
    desc: 'Foraging paths, fireflies at dusk.', unlockedFromStart: true, npcs: [] },
  beach:   { label: 'Beach', center: [10, -35], bounds: { x: [-8, 28], z: [-48, -22] },
    desc: 'Shore, shells, sunset spot.', unlockedFromStart: false, unlock: 'Meet 3 residents', npcs: [] },
  caves:   { label: 'Caves', center: [-35, -30], bounds: { x: [-50, -20], z: [-45, -15] },
    desc: 'Cool dark caves; late-story area.', unlockedFromStart: false, unlock: 'Reach Awakened with any character', npcs: [] },
};
// Area graph: edges with walk minutes (run = walk/2, MGI Shift-run pattern).
export const AREA_EDGES = [
  ['village', 'lake', 6], ['village', 'forest', 7], ['village', 'beach', 9],
  ['lake', 'beach', 8], ['forest', 'caves', 10], ['village', 'caves', 14], ['forest', 'lake', 11],
];
export function neighbors(area) {
  return AREA_EDGES.filter(([a, b]) => a === area || b === area)
    .map(([a, b, m]) => ({ area: a === area ? b : a, minutes: m }));
}
// BFS shortest walk route (minutes). Returns { path, minutes } or null.
export function findRoute(from, to) {
  if (from === to) return { path: [from], minutes: 0 };
  const prev = { [from]: null }; const cost = { [from]: 0 }; const q = [from];
  while (q.length) {
    const cur = q.shift();
    for (const { area, minutes } of neighbors(cur)) {
      const c = cost[cur] + minutes;
      if (cost[area] === undefined || c < cost[area]) { cost[area] = c; prev[area] = cur; q.push(area); }
    }
  }
  if (prev[to] === undefined) return null;
  const path = []; let cur = to;
  while (cur) { path.unshift(cur); cur = prev[cur]; }
  return { path, minutes: cost[to] };
}
export const WALK_SPEED = 1.4; // m/s walk; run is 2x (Shift), MGI pattern
export const RUN_SPEED = 2.8;
// Seeded RNG (mulberry32) so wander is deterministic in tests.
export function seededRand(seed) {
  let a = seed >>> 0;
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
// Wander: pick a random waypoint inside the NPC's current area bounds, walk to it,
// idle a while, repeat. Returns a new waypoint; never leaves the area bounds.
export function pickWanderTarget(area, rand) {
  const b = AREAS[area].bounds;
  return { x: b.x[0] + rand() * (b.x[1] - b.x[0]), z: b.z[0] + rand() * (b.z[1] - b.z[0]) };
}
export function stepToward(pos, target, speed, dt) {
  const dx = target.x - pos.x, dz = target.z - pos.z;
  const d = Math.hypot(dx, dz);
  if (d < 0.05) return { ...pos, arrived: true };
  const s = Math.min(d, speed * dt);
  return { x: pos.x + (dx / d) * s, z: pos.z + (dz / d) * s, arrived: s >= d - 1e-9 };
}
// NPC placement: home area + current position, from life-sim schedules.
export function placeNPCs(hour, scheduleAt) {
  const out = {};
  for (const slug of ['adri', 'kiriko', 'qhala']) {
    const slot = scheduleAt(slug, hour);
    out[slug] = { area: slot?.area ?? 'village', activity: slot?.activity ?? 'idle',
      pos: { x: AREAS[slot?.area ?? 'village'].center[0], z: AREAS[slot?.area ?? 'village'].center[1] } };
  }
  return out;
}
// ---- Shops / events / quest triggers (data-driven) ----
export const SHOPS = [
  { id: 'market-stall', area: 'village', sells: ['food', 'flowers', 'craft-goods'], openHours: [8, 18] },
  { id: 'lakeside-stall', area: 'lake', sells: ['swim-gear', 'snacks'], openHours: [10, 16] },
];
export function shopOpen(shop, hour) { return hour >= shop.openHours[0] && hour < shop.openHours[1]; }
// Quest/event triggers: condition objects evaluated against game state.
// (MGI pattern: fetch/help jobs from residents; tracker-app pointer for lost items.)
export const QUEST_TRIGGERS = [
  { id: 'lost-crabs', area: 'village', giver: 'adri', requires: { met: ['adri'], flags: [] },
    text: 'Dinner supplies went missing around the village — help find them.' },
  { id: 'lake-lesson', area: 'lake', giver: 'qhala', requires: { met: ['qhala'], flags: [] },
    text: 'A swimming lesson at the lake, if you ask nicely.' },
  { id: 'forest-herbs', area: 'forest', giver: 'kiriko', requires: { met: ['kiriko'], flags: ['lost-crabs-done'] },
    text: 'Gather forest herbs for the village shop.' },
];
export function triggersAvailable(state) {
  // state: { area, met:Set/array, flags:Set/array, stageBySlug:{} }
  const met = new Set(state.met ?? []), flags = new Set(state.flags ?? []);
  return QUEST_TRIGGERS.filter((q) =>
    q.area === state.area &&
    q.requires.met.every((m) => met.has(m)) &&
    q.requires.flags.every((f) => flags.has(f)));
}
// Fast travel: only to unlocked areas; locked areas name their unlock condition.
export function canFastTravel(area, state) {
  const a = AREAS[area];
  if (!a) return { ok: false, reason: `Unknown area ${area}` };
  if (a.unlockedFromStart) return { ok: true };
  const unlocked = (state.unlockedAreas ?? []).includes(area);
  return unlocked ? { ok: true } : { ok: false, reason: `Locked: ${a.unlock}` };
}
export const VILLAGE_WALK_LINES = [ // shared with integrated-rebuild/select-world.js
  { x: 8, axis: 'x' }, { x: -8, axis: 'x' }, { x: 0, axis: 'x' }, { z: 8, axis: 'z' }, { z: -6, axis: 'z' }];
export const PROP_ROWS_Z = [3.5, -3.5]; // shared with integrated-rebuild/world-content.js
