'use strict';
/**
 * chimera-lab.js — the Chimera MIXING layer for Physique Lab.
 * Original code, written for this job. No game file, no teardown file,
 * no ROM, no leaked material, and no other game's code is in here.
 *
 * What "Chimera" means here: Jay's own private hobby project on Lyra
 * (Unreal 5.8), built by MIXING bits and pieces from many worlds —
 * a town system from one place, a fight system from another, a studio
 * from a third — instead of rebuilding any one game in full.
 * This file is the mixing layer: it does not contain any of those games.
 * It contains the SHAPES those systems share (worlds, movesets as data,
 * rival memory, faction flags, calendar + bonds, needs + clock, creature
 * sliders, a spring jiggle point), so the Lyra project and the phone lab
 * can mix them without copying anyone's files.
 *
 * What it builds on (already in this workspace, not duplicated here):
 *   ../tools/prototype-spring-jiggle.js  (spring math — re-stated small here
 *     so this file also runs standalone in a browser)
 *   ../tools/prototype-touch-claim.js  (tap/hold/drag rules)
 *   ../tools/yarn-runner.js            (dialogue nodes)
 *   ../tools/smart-objects.js          (find/claim/use/release slots)
 *   ../tools/retarget-maps.json        (Mixamo/Manny/VRM bone maps)
 * The Lyra side maps to the existing skeleton features:
 *   PL_Core, PL_CharacterWheel, PL_Lab, PL_World, PL_LifeSim, PL_Fight,
 *   PL_Physics  (see ../lyra/unreal-skeleton/PhysiqueLab.uproject)
 *
 * Adults-only gate: a character card is only accepted when it says
 * adultsOnly: true. Cards without that flag are rejected, not fixed up.
 * This file holds no explicit content and no model file.
 */
(function (root) {
  const clamp = (v, min, max) => Math.min(max, Math.max(min, v));

  // --- Worlds: pick 1-5, the mix is the game. No world is a whole game. ---
  const WORLDS = {
    town: { id: 'town', name: 'Town', systems: ['life-sim', 'dialogue', 'calendar', 'shops'], slots: ['chair', 'counter', 'stage'] },
    arena: { id: 'arena', name: 'Arena', systems: ['fight', 'moveset', 'rival-memory'], slots: ['ring-corner', 'stage'] },
    studio: { id: 'studio', name: 'Studio', systems: ['posing', 'camera', 'dialogue'], slots: ['stage', 'chair'] },
    lab: { id: 'lab', name: 'Lab', systems: ['physics', 'jiggle', 'touch'], slots: ['test-pad'] },
    wilds: { id: 'wilds', name: 'Wilds', systems: ['creature-creator', 'factions', 'open-world'], slots: ['clearing'] },
  };

  function createMix(worldIds) {
    const ids = [...new Set(worldIds || [])];
    const unknown = ids.filter((id) => !WORLDS[id]);
    if (unknown.length) return { ok: false, errors: [`unknown world(s): ${unknown.join(', ')}`] };
    if (ids.length === 0) return { ok: false, errors: ['pick at least one world'] };
    const systems = [...new Set(ids.flatMap((id) => WORLDS[id].systems))];
    const slots = [...new Set(ids.flatMap((id) => WORLDS[id].slots))];
    return { ok: true, errors: [], worlds: ids.map((id) => WORLDS[id].name), systems, slots };
  }

  // --- Moveset as data: a move is numbers + a name, never a copied clip. ---
  function validateMoveset(moveset) {
    const errors = [];
    if (!moveset || !Array.isArray(moveset.moves) || moveset.moves.length === 0) {
      return { ok: false, errors: ['moveset needs at least one move'] };
    }
    const seen = new Set();
    moveset.moves.forEach((m, i) => {
      if (!m.id) errors.push(`move ${i}: missing id`);
      else if (seen.has(m.id)) errors.push(`move ${i}: duplicate id ${m.id}`);
      else seen.add(m.id);
      if (!m.name) errors.push(`move ${i}: missing name`);
      const f = m.frames || {};
      for (const k of ['startup', 'active', 'recovery']) {
        if (!Number.isInteger(f[k]) || f[k] < 0) errors.push(`move ${m.id || i}: frames.${k} must be a whole number >= 0`);
      }
      if (typeof m.damage !== 'number' || m.damage < 0) errors.push(`move ${m.id || i}: damage must be >= 0`);
    });
    return { ok: errors.length === 0, errors };
  }

  // --- Rival memory (Nemesis PATTERN, original data): rivals remember results. ---
  class RivalMemory {
    constructor() { this.rivals = new Map(); }
    recordResult(rivalId, playerWon) {
      const r = this.rivals.get(rivalId) || { wins: 0, losses: 0, streak: 0, tag: 'new' };
      if (playerWon) { r.wins++; r.streak = r.streak > 0 ? r.streak + 1 : 1; }
      else { r.losses++; r.streak = r.streak < 0 ? r.streak - 1 : -1; }
      // Tag is a story label from RESULTS only — no game data involved.
      r.tag = r.streak <= -2 ? 'heated' : r.wins >= 3 ? 'respected-rival' : r.losses >= 3 ? 'dominant' : 'new';
      this.rivals.set(rivalId, r);
      return r;
    }
    get(rivalId) { return this.rivals.get(rivalId) || null; }
  }

  // --- Factions + honour flags (Fallout PATTERN, original flags). ---
  class Factions {
    constructor() { this.honor = 0; this.flags = {}; }
    addHonor(n) { this.honor += n; return this.honor; }
    setFlag(faction, flag, value) {
      if (!this.flags[faction]) this.flags[faction] = {};
      this.flags[faction][flag] = value;
    }
    getFlag(faction, flag) { return (this.flags[faction] || {})[flag]; }
    standing() {
      if (this.honor >= 25) return 'allied';
      if (this.honor >= 10) return 'friendly';
      if (this.honor >= 0) return 'neutral';
      if (this.honor >= -10) return 'wary';
      return 'hostile';
    }
  }

  // --- Calendar + social bonds (Persona PATTERN, original numbers). ---
  class Calendar {
    constructor() { this.day = 1; this.bonds = {}; }
    advanceDay() { this.day++; return this.day; }
    weekday() { return ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][(this.day - 1) % 7]; }
    addBond(person, points) {
      this.bonds[person] = clamp((this.bonds[person] || 0) + points, 0, 100);
      return { points: this.bonds[person], rank: Math.min(10, Math.floor(this.bonds[person] / 10)) };
    }
  }

  // --- Needs + clock (Sims / life-sim PATTERN, original numbers). ---
  function tickNeeds(state, hours) {
    const s = { energy: state.energy, hunger: state.hunger, mood: state.mood };
    s.energy = clamp(s.energy - 4 * hours, 0, 100);
    s.hunger = clamp(s.hunger - 6 * hours, 0, 100);
    s.mood = clamp(s.mood - 2 * hours, 0, 100);
    const warnings = [];
    if (s.energy < 25) warnings.push('tired');
    if (s.hunger < 25) warnings.push('hungry');
    if (s.mood < 25) warnings.push('low mood');
    return { ...s, warnings };
  }

  // --- Creature creator sliders (Spore PATTERN, original sliders). ---
  function createCreature(sliders) {
    const out = {};
    for (const key of ['body', 'limbs', 'tail', 'ears', 'bulk']) {
      out[key] = clamp(typeof sliders[key] === 'number' ? sliders[key] : 50, 0, 100);
    }
    return out;
  }

  // --- Character card gate (adults only, no exceptions in this build). ---
  function validateCharacterCard(card) {
    const errors = [];
    if (!card || typeof card.name !== 'string' || !card.name.trim()) errors.push('card needs a name');
    if (!card || card.adultsOnly !== true) errors.push('card must declare adultsOnly: true');
    if (!card || typeof card.sliders !== 'object') errors.push('card needs sliders');
    return { ok: errors.length === 0, errors };
  }

  // --- One spring jiggle point (same math as tools/prototype-spring-jiggle.js). ---
  class SpringPoint {
    constructor({ rest = 0, stiffness = 120, damping = 12 } = {}) {
      this.rest = rest; this.stiffness = stiffness; this.damping = damping;
      this.pos = rest; this.vel = 0;
    }
    poke(impulse) { this.vel += impulse; }
    step(dt) {
      this.vel += (-this.stiffness * (this.pos - this.rest) - this.damping * this.vel) * dt;
      this.pos += this.vel * dt;
      return this.pos;
    }
  }

  const ChimeraLab = {
    WORLDS, createMix, validateMoveset, RivalMemory, Factions, Calendar,
    tickNeeds, createCreature, validateCharacterCard, SpringPoint, clamp,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = ChimeraLab;
  root.ChimeraLab = ChimeraLab;
})(typeof globalThis !== 'undefined' ? globalThis : this);
