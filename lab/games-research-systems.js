// Physique Lab — own-build life-sim / interaction systems.
// Written from scratch for this project. It follows public design patterns
// studied from the games in catalog.md (day clock, affection scores, job
// money, housing upgrades, expression and physiology parameters). It does
// NOT contain, copy, or load any commercial game code, art, model, or audio.
// Adult/mature content here is system numbers only, consensual adult framing,
// with a Stop control that always wins. Private use only.
'use strict';

// Day clock + action points: Summertime Saga / Harem Hotel pattern, rebuilt.
export function createDayClock({ day = 1, hour = 8, actionPoints = 10 } = {}) {
  const s = { day, hour, actionPoints };
  return {
    state: () => ({ ...s }),
    spendAction(n = 1) { if (s.actionPoints < n) return false; s.actionPoints -= n; return true; },
    advanceHours(h = 1) { s.hour += h; if (s.hour >= 24) { s.hour -= 24; s.day += 1; s.actionPoints = 10; } },
  };
}

// Affection / trust / loyalty: one score per character, with a cap and decay.
export function createAffection({ score = 0, cap = 100 } = {}) {
  let v = score;
  return {
    value: () => v,
    add(n) { v = Math.max(0, Math.min(cap, v + n)); return v; },
    decay(n = 1) { v = Math.max(0, v - n); return v; },
  };
}

// Job + money + housing upgrades: Sugar Service / Harem Hotel pattern, rebuilt.
export function createEconomy({ money = 0 } = {}) {
  const s = { money, upgrades: [] };
  return {
    state: () => ({ money: s.money, upgrades: [...s.upgrades] }),
    earn(n) { s.money += n; return s.money; },
    buyUpgrade(name, cost) {
      if (s.money < cost) return false;
      s.money -= cost; s.upgrades.push(name); return true;
    },
  };
}

// Expression + micro-expression parameters (blend values 0..1, with timing).
// No facial mesh is bundled here; a character's own shapekeys consume these.
export function createExpression() {
  const p = { blink: 0, gazeX: 0, gazeY: 0, brow: 0, mouth: 0, headTilt: 0, tension: 0 };
  return {
    params: () => ({ ...p }),
    set(k, v) { if (k in p) p[k] = Math.max(-1, Math.min(1, v)); },
    // Micro-expression: a brief, small change that settles back to baseline.
    micro(k, amount, settle = 0.5) { this.set(k, amount); setTimeout(() => this.set(k, amount * settle), 120); },
  };
}

// Physiology parameters (numbers only): breathing rate, heart rate, tension,
// flush as a shader parameter 0..1, and a Stop flag that zeroes stimulus.
export function createPhysiology() {
  const p = { breathPerMin: 14, heartBpm: 72, tension: 0, flush: 0, stopped: false };
  return {
    params: () => ({ ...p }),
    stop() { p.stopped = true; p.tension = 0; p.flush = 0; },
    resume() { p.stopped = false; },
    // Stimulus response curve: input intensity 0..1 and duration seconds.
    // Habituation: repeated input in a short window gives a smaller rise.
    stimulate(intensity, seconds, recentCount = 0) {
      if (p.stopped) return { ...p };
      const hab = Math.max(0.3, 1 - recentCount * 0.15);
      const rise = intensity * Math.min(seconds, 10) * 0.1 * hab;
      p.tension = Math.min(1, p.tension + rise);
      p.heartBpm = Math.min(140, 72 + p.tension * 40);
      p.breathPerMin = Math.min(30, 14 + p.tension * 10);
      p.flush = Math.min(1, p.flush + rise * 0.5);
      return { ...p };
    },
    settle(seconds = 1) {
      const f = Math.max(0, 1 - seconds * 0.1);
      p.tension *= f; p.flush *= f;
      p.heartBpm = 72 + p.tension * 40; p.breathPerMin = 14 + p.tension * 10;
      return { ...p };
    },
  };
}

// Soft-tissue jiggle defaults (Verlet/XPBD, per prior Physique Lab profiles).
// Per-character tuning is a separate, measured step and is not guessed here.
export const JIGGLE_DEFAULTS = { stiffness: 60, damping: 1.4, gravity: -9.8, xpbdIterations: 12, xpbdDamping: 0.12, xpbdCompliance: 0.8 };
