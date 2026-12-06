/* Physique Lab — live dials (2026-12-05).
 * One small state object for the lab's live controls, shared by the
 * Live Physics lab and anything else that drives the solvers:
 *
 *   gravity    0..2    scale on the engine gravity param (1.0 = -9.8)
 *   stiffness  0.25..3 multiplies every chain's stiff (measured or not)
 *   mass       0.25..3 heavier = less damping, more sag (engine formula)
 *   squish     0.5..2.5 multiplies per-category sizes (clamped by engine)
 *   timeScale  0.05..1 slow-motion factor on dt
 *   frozen     bool    step() gets dt 0
 *   stepOnce   bool    one fixed 1/60 step, then back to frozen
 *
 * applyToEngine(engine, dials) writes the dials into a JiggleEngine
 * instance (lab/core/jiggle-engine.js): gravity goes to params.gravity,
 * the scales go to engine.setDialScales(). stepDt(dials, dt) is the
 * only clock math, so a test can prove a dial reaches the solver
 * without a browser. UMD: window.LiveDials / module.exports. Own code. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LiveDials = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var RANGES = {
  gravity: [0, 2], stiffness: [0.25, 3], mass: [0.25, 3],
  squish: [0.5, 2.5], timeScale: [0.05, 1]
};
var STEP_DT = 1 / 60;

function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

function create(over) {
  var d = {
    gravity: 1, stiffness: 1, mass: 1, squish: 1,
    timeScale: 1, frozen: false, stepOnce: false
  };
  if (over) for (var k in d) if (typeof over[k] === typeof d[k]) d[k] = over[k];
  return sanitize(d);
}

function sanitize(d) {
  for (var k in RANGES) {
    if (typeof d[k] === 'number' && isFinite(d[k])) d[k] = clamp(d[k], RANGES[k][0], RANGES[k][1]);
  }
  d.frozen = !!d.frozen;
  d.stepOnce = !!d.stepOnce;
  return d;
}

function set(dials, key, value) {
  if (!dials) return dials;
  if (key in RANGES && typeof value === 'number' && isFinite(value)) {
    dials[key] = clamp(value, RANGES[key][0], RANGES[key][1]);
  } else if (key === 'frozen' || key === 'stepOnce') {
    dials[key] = !!value;
  }
  return dials;
}

/* Write the dials into a jiggle engine. Returns what was written. */
function applyToEngine(engine, dials) {
  var written = {};
  if (!engine || !dials) return written;
  sanitize(dials);
  if (engine.params) {
    engine.params.gravity = dials.gravity;
    written.gravity = engine.params.gravity;
  }
  if (typeof engine.setDialScales === 'function') {
    engine.setDialScales({
      stiffness: dials.stiffness, mass: dials.mass, squish: dials.squish
    });
    written.stiffness = dials.stiffness;
    written.mass = dials.mass;
    written.squish = dials.squish;
  }
  return written;
}

/* The clock: frozen -> 0 (or one fixed step), else dt * timeScale. */
function stepDt(dials, dt) {
  if (!dials) return dt;
  if (dials.frozen) {
    if (dials.stepOnce) { dials.stepOnce = false; return STEP_DT; }
    return 0;
  }
  return dt * (typeof dials.timeScale === 'number' ? dials.timeScale : 1);
}

return {
  RANGES: RANGES, STEP_DT: STEP_DT,
  create: create, sanitize: sanitize, set: set,
  applyToEngine: applyToEngine, stepDt: stepDt
};
}));
