// Roster pattern library — small pure-logic game-system factories, one per
// reference pattern (Lyra, HS2, Koikatsu, VR Kanojo, VR Paradise, Fortnite,
// SF6/Tekken/WWE, Ghost of Tsushima, Genshin, Sims, TLOU2, Stardew, Persona,
// Tomodachi, Witcher/House Party, Skyrim). No DOM, no engine, no I/O: each
// factory holds its own state and exposes the verbs the game calls.
// Spec: tests/roster/roster-patterns.test.mjs (every behaviour below is
// pinned by an assertion there).

// Lyra: game mode + ability cooldowns.
export function createGameMode() {
  let state = 'idle';
  const readyAt = new Map(); // ability -> timestamp (ms) when usable again
  return {
    start() { state = 'playing'; return state; },
    useAbility(name) {
      const now = Date.now();
      if ((readyAt.get(name) || 0) > now) return false;
      readyAt.set(name, now + 1000); // 1 s cooldown
      return true;
    },
  };
}

// HS2: character creator presets + seeded randomize.
export function createCreator() {
  const PRESETS = { curvy: { bust: 0.85, waist: 0.6, hips: 0.8 } };
  let values = {};
  return {
    preset(name) {
      if (!PRESETS[name]) return false;
      values = { ...PRESETS[name] };
      return true;
    },
    values() { return { ...values }; },
    randomize(seed) {
      // mulberry32 — deterministic per seed, repeatable across calls.
      let s = seed >>> 0;
      const rnd = () => {
        s |= 0; s = (s + 0x6D2B79F5) | 0;
        let t = Math.imul(s ^ (s >>> 15), 1 | s);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
      return { bust: rnd(), waist: rnd(), hips: rnd(), height: rnd() };
    },
  };
}

// Koikatsu: pose + expression library lookups.
export function createPoseLibrary() {
  const POSES = { waving: { armR: 1.0, armL: 0.2 } };
  const EXPRESSIONS = { smile: { smile: 0.8 } };
  return {
    pose(name) { return POSES[name] || null; },
    expression(name) { return EXPRESSIONS[name] || null; },
  };
}

// VR Kanojo: gaze + proximity attention, touch response.
export function createGazeProximity() {
  return {
    attention(gaze, proximity) {
      const value = gaze * proximity;
      const zone = proximity >= 0.75 ? 'near' : proximity >= 0.4 ? 'mid' : 'far';
      return { zone, value };
    },
    touchResponse(value, zone) {
      if (zone === 'near' && value >= 0.5) return 'warm';
      if (zone === 'near') return 'cool';
      return 'none';
    },
  };
}

// VR Paradise: room items toggle on interact.
export function createRoom() {
  const items = { lamp: { state: 'off' } };
  return {
    interact(name) {
      const it = items[name];
      if (!it) return null;
      it.state = it.state === 'on' ? 'off' : 'on';
      return { ...it };
    },
  };
}

// Fortnite: emote wheel — one active emote at a time.
export function createEmoteWheel() {
  let active = null;
  return {
    trigger(name) { active = name; return true; },
    active() { return active; },
  };
}

// SF6/Tekken/WWE: spendable meter + Tekken-style heat window.
export function createMeter() {
  let value = 100;
  let heatUntil = 0;
  return {
    spend(n) { if (value < n) return false; value -= n; return true; },
    value() { return value; },
    activateHeat(durationMs) { heatUntil = Date.now() + durationMs; },
    heatActive() { return Date.now() < heatUntil; },
  };
}

// Ghost of Tsushima: guide wind points toward the objective heading.
export function createGuideWind() {
  let objective = 0; // heading in degrees
  let heading = 0;
  return {
    setObjective(deg) { objective = deg; },
    guide() {
      const diff = ((objective - heading + 540) % 360) - 180;
      if (diff > 10) return 'right';
      if (diff < -10) return 'left';
      return 'ahead';
    },
  };
}

// Genshin: elemental trait combos, order-independent.
export function createTraitCombo() {
  const COMBOS = { 'flow+spark': 'steam', 'spark+flow': 'steam' };
  return {
    combine(a, b) { return COMBOS[a + '+' + b] || null; },
  };
}

// Sims: needs decay over time; mood follows the average need.
export function createNeeds() {
  const needs = { hunger: 80, energy: 80, fun: 80, social: 80 };
  return {
    tick() { for (const k of Object.keys(needs)) needs[k] = Math.max(0, needs[k] - 1); },
    mood() {
      const avg = Object.values(needs).reduce((a, b) => a + b, 0) / 4;
      if (avg >= 60) return 'happy';
      if (avg >= 30) return 'ok';
      return 'sad';
    },
  };
}

// TLOU2: awareness from distance + line of sight + noise.
export function createAwareness() {
  return {
    sense(distance, seen, noise) {
      if (seen && distance <= 5) return { state: 'alert' };
      if (seen || noise > 0.5) return { state: 'suspicious' };
      return { state: 'calm' };
    },
  };
}

// Stardew: plant, wait the grow days, harvest.
export function createCrops() {
  const GROW_DAYS = { tomato: 2 };
  let day = 0;
  const fields = new Map();
  let nextId = 1;
  return {
    plant(crop) {
      const id = nextId++;
      fields.set(id, { crop, plantedDay: day, growDays: GROW_DAYS[crop] || 2 });
      return id;
    },
    advanceDay() { day += 1; },
    harvest(fieldId) {
      const f = fields.get(fieldId);
      if (!f) return null;
      if (day - f.plantedDay >= f.growDays) { fields.delete(fieldId); return f.crop; }
      return null;
    },
  };
}

// Persona: day planner + social-link ranks.
export function createSchedule() {
  const plan = new Map();
  const ranks = new Map();
  return {
    planDay(day, slot, activity) { plan.set(day + ':' + slot, activity); },
    planned(day, slot) { return plan.get(day + ':' + slot) || null; },
    rankUp(person) { const r = (ranks.get(person) || 0) + 1; ranks.set(person, r); return r; },
  };
}

// Tomodachi: the top personality trait drives the idle pick.
export function createPersonality(traits) {
  const IDLES = { humor: 'joke', kindness: 'help', curiosity: 'explore' };
  return {
    idlePick() {
      let top = null; let topV = -Infinity;
      for (const [k, v] of Object.entries(traits || {})) {
        if (v > topV) { topV = v; top = k; }
      }
      return IDLES[top] || 'idle';
    },
  };
}

// Witcher/House Party: persistent choice flags.
export function createFlags() {
  const flags = new Map();
  return {
    choose(key, value) { flags.set(key, value); },
    get(key) { return flags.has(key) ? flags.get(key) : null; },
  };
}

// Skyrim: mod registry — two mods touching the same tag conflict.
export function createModRegistry() {
  const mods = [];
  return {
    add(name, tags) { mods.push({ name, tags: tags || [] }); },
    conflicts() {
      const seen = new Map();
      const out = [];
      for (const m of mods) {
        for (const t of m.tags) {
          if (seen.has(t)) out.push({ tag: t, mods: [seen.get(t), m.name] });
          else seen.set(t, m.name);
        }
      }
      return out;
    },
  };
}

// Runs every system once and returns the headline results.
export function demo() {
  const gm = createGameMode();
  const gameMode = gm.start();
  const cp = createCrops();
  const field = cp.plant('tomato');
  cp.advanceDay(); cp.advanceDay();
  const harvest = cp.harvest(field);
  const mr = createModRegistry();
  mr.add('mod-a', ['physics']); mr.add('mod-b', ['physics']);
  return { gameMode, harvest, modConflicts: mr.conflicts() };
}
