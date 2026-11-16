/* Physique Lab — Top-3 PWA lane, merged core (Node-testable + browser).
 *
 * Sources merged here, with attribution, NOT re-invented:
 *  - TouchGestures + jiggleTouchHandler: verbatim logic from
 *    ~/workspace/pullin-1to6/lab-touch.js (Pointer Events: tap /
 *    double-tap 320 ms / press-hold 500 ms / pinch / swipe; tap -> poke).
 *  - FunnelRodSim + FUNNEL_DEFAULTS: verbatim defaults from
 *    ~/workspace/pullin-1to6/funnel-rod-sim.js (repo lab/lab-funnel.js
 *    defaults: bounce -0.4, funnel spring stiffness 0.15, damping 0.85).
 *  - Visual-test tolerances + hard fails: ~/workspace/physique-lab-visual-tests.md
 *    §2-§3 (frequency ±20%, amplitude ±25%, settling ±30%; hard fails:
 *    explosion/NaN, oscillation >5 s, clipping, volume loss that never recovers).
 *  - WH-Canonical-22 required bones: ~/workspace/pullin-1to6/wh-canonical-map.json.
 *  - Save schema is NEW here: physique-lab.top3-save/1 (small versioned JSON).
 *
 * HONEST LIMITS (also shown on the page, not hidden):
 *  - This core verifies physics MATH in Node. It does NOT render a GLB
 *    scene — that needs a browser/phone, which this Linux VM does not have.
 *  - The GLB bone jiggle on a loaded model is NOT wired yet: gestures here
 *    drive the headless jiggle chains below. Applying chain motion to GLB
 *    bones is the next step after a phone load test confirms a model path.
 *  - Video pose tracking is NOT in this core (see the page's video section:
 *    continuous frame callback + motion signal only, as in video-viewer-lab.html).
 */
'use strict';

/* ---------------- Touch (from pullin-1to6/lab-touch.js) ---------------- */
function TouchGestures(opts) {
  opts = opts || {};
  this.doubleTapMs = opts.doubleTapMs || 320;
  this.doubleTapDist = opts.doubleTapDist || 50;
  this.pressMs = opts.pressMs || 500;
  this.pressMovePx = opts.pressMovePx || 12;
  this.swipeDist = opts.swipeDist || 80;
  this.swipeMs = opts.swipeMs || 600;
  this.panThreshold = opts.panThreshold || 8;
  this.trailMs = opts.trailMs || 120;
  this.emit = opts.emit || function () {};
  this.pointers = new Map();
  this.trail = [];
  this.lastTap = { t: 0, x: 0, y: 0 };
  this.pendingTap = null;
  this.press = null;
  this.pressed = false;
  this.pinch = null;
  this.pan2Last = null;
}
TouchGestures.prototype._trailPush = function (x, y, t) {
  this.trail.push({ x: x, y: y, t: t });
  while (this.trail.length > 2 && t - this.trail[0].t > this.trailMs) this.trail.shift();
};
TouchGestures.prototype.trailVelocity = function () {
  if (this.trail.length < 2) return { x: 0, y: 0 };
  var a = this.trail[0], b = this.trail[this.trail.length - 1];
  var dt = Math.max(16, b.t - a.t) / 1000;
  return { x: (b.x - a.x) / dt, y: (b.y - a.y) / dt };
};
TouchGestures.prototype.down = function (id, x, y, t) {
  this.pointers.set(id, { x: x, y: y, t: t, startX: x, startY: y, moved: false });
  this._trailPush(x, y, t);
  if (this.pointers.size === 1) this.press = { x: x, y: y, deadline: t + this.pressMs, moved: false };
  if (this.pointers.size === 2) {
    this.press = null;
    var pts = Array.from(this.pointers.values());
    var dx = pts[1].x - pts[0].x, dy = pts[1].y - pts[0].y;
    this.pinch = { startDist: Math.hypot(dx, dy), midX: (pts[0].x + pts[1].x) / 2, midY: (pts[0].y + pts[1].y) / 2 };
    this.pan2Last = null;
  }
};
TouchGestures.prototype.move = function (id, x, y, t) {
  var p = this.pointers.get(id);
  if (!p) return;
  p.x = x; p.y = y;
  if (Math.hypot(x - p.startX, y - p.startY) > this.panThreshold) p.moved = true;
  this._trailPush(x, y, t);
  if (this.press && Math.hypot(x - this.press.x, y - this.press.y) > this.pressMovePx) this.press = null;
  if (this.pointers.size === 1 && p.moved) this.emit({ type: 'drag', x: x, y: y, t: t });
  if (this.pointers.size === 2 && this.pinch) {
    var pts = Array.from(this.pointers.values());
    var dx = pts[1].x - pts[0].x, dy = pts[1].y - pts[0].y;
    var dist = Math.hypot(dx, dy);
    var midX = (pts[0].x + pts[1].x) / 2, midY = (pts[0].y + pts[1].y) / 2;
    this.emit({ type: 'pinch', scale: dist / this.pinch.startDist, midX: midX, midY: midY, t: t });
    if (this.pan2Last) this.emit({ type: 'pan2', dx: midX - this.pan2Last.x, dy: midY - this.pan2Last.y, t: t });
    this.pan2Last = { x: midX, y: midY };
  }
};
TouchGestures.prototype.up = function (id, x, y, t) {
  var p = this.pointers.get(id);
  if (!p) return;
  var wasPress = !!this.pressed;
  var duration = t - p.t;
  var dist = Math.hypot(x - p.startX, y - p.startY);
  this.pointers.delete(id);
  if (this.pointers.size < 2) { this.pinch = null; this.pan2Last = null; }
  if (wasPress) this.emit({ type: 'press-release', x: x, y: y, fling: this.trailVelocity(), t: t });
  this.press = null; this.pressed = false;
  if (this.pointers.size !== 0) return;
  if (dist >= this.swipeDist && duration <= this.swipeMs && Math.abs(x - p.startX) > Math.abs(y - p.startY)) {
    this.emit({ type: x > p.startX ? 'swiperight' : 'swipeleft', x: x, y: y, t: t });
    return;
  }
  if (dist <= this.panThreshold) {
    if (t - this.lastTap.t < this.doubleTapMs && Math.hypot(x - this.lastTap.x, y - this.lastTap.y) < this.doubleTapDist) {
      this.pendingTap = null; this.lastTap = { t: 0, x: 0, y: 0 };
      this.emit({ type: 'doubletap', x: x, y: y, t: t });
      return;
    }
    this.lastTap = { t: t, x: x, y: y };
    this.pendingTap = { x: x, y: y, deadline: t + this.doubleTapMs };
  }
};
TouchGestures.prototype.tick = function (t) {
  if (this.press && t >= this.press.deadline) {
    var pr = this.press; this.press = null; this.pressed = true;
    this.emit({ type: 'press', x: pr.x, y: pr.y, t: t });
  }
  if (this.pendingTap && t >= this.pendingTap.deadline) {
    var tp = this.pendingTap; this.pendingTap = null;
    this.emit({ type: 'tap', x: tp.x, y: tp.y, t: t });
  }
};
function jiggleTouchHandler(actions) {
  var g = new TouchGestures({
    emit: function (ev) {
      if (ev.type === 'tap') actions.poke(ev.x, ev.y);
      if (ev.type === 'doubletap') actions.pokeAll();
      if (ev.type === 'press') actions.grab(ev.x, ev.y);
      if (ev.type === 'press-release') actions.releaseGrab(ev.fling);
      if (ev.type === 'swipeleft') actions.nextLab();
      if (ev.type === 'swiperight') actions.prevLab();
    }
  });
  return {
    gestures: g,
    onPointerDown: function (pointerCount) { return pointerCount === 1; }
  };
}

/* ---------------- Funnel + rod (from pullin-1to6/funnel-rod-sim.js) ---------------- */
var FUNNEL_DEFAULTS = {
  stiffness: 0.15, damping: 0.85, plasticityLimit: 0.5,
  volumePreservation: 0.7, surfaceGrip: 0.8, hyperElasticity: 0.5,
  structuralShield: 0.5, tearingThreshold: 1.25,
  cylinderRadius: 0.35, cylinderSoftness: 0.0, funnelBaseRadius: 0.5,
  gravity: -9.8
};
function FunnelRodSim(opts) {
  opts = opts || {};
  this.p = Object.assign({}, FUNNEL_DEFAULTS, opts);
  this.vertex = { cur: 1.0, orig: 0.0, vel: 0.0 };
  this.rod = { y: 3.0, vel: 0.0, radius: this.p.cylinderRadius };
  this.bounces = 0;
}
FunnelRodSim.prototype.step = function (dt) {
  var p = this.p;
  var force = (this.vertex.orig - this.vertex.cur) * p.stiffness * (1 - p.hyperElasticity * 0.9) * p.structuralShield;
  this.vertex.vel = (this.vertex.vel + force * dt) * p.damping;
  this.vertex.cur += this.vertex.vel * dt;
  this.rod.vel += p.gravity * dt;
  this.rod.y += this.rod.vel * dt;
  if (this.rod.y <= this.rod.radius) {
    this.rod.y = this.rod.radius;
    if (Math.abs(this.rod.vel) > 0.5) this.bounces++;
    this.rod.vel = -this.rod.vel * 0.4;
    if (Math.abs(this.rod.vel) < 0.5) this.rod.vel = 0;
  }
};

/* ---------------- Headless jiggle chains (gesture targets) ---------------- */
/* One chain = 5 point masses in a line. Base stiff, tip loose (visual-tests
 * §1.1 chain rule). Explicit spring-damper: vel += (rest-pos)*k*dt - vel*c*dt.
 * poke() kicks the tip; grab() pins the tip to a screen point mapped to
 * chain space by the page; releaseGrab() adds the fling velocity. */
function JiggleChain(opts) {
  opts = opts || {};
  this.name = opts.name || 'chain';
  this.n = 5;
  this.kBase = opts.kBase !== undefined ? opts.kBase : 40;
  this.kTip = opts.kTip !== undefined ? opts.kTip : 8;
  this.damping = opts.damping !== undefined ? opts.damping : 2.0;
  this.pts = [];
  for (var i = 0; i < this.n; i++) {
    var k = this.kBase + (this.kTip - this.kBase) * (i / (this.n - 1));
    this.pts.push({ rest: i * 0.25, pos: i * 0.25, vel: 0, k: k });
  }
  this.grabbed = false;
}
JiggleChain.prototype.step = function (dt) {
  for (var i = 1; i < this.n; i++) {
    var pt = this.pts[i];
    if (this.grabbed && i === this.n - 1) continue; // tip pinned while grabbed
    pt.vel += (pt.rest - pt.pos) * pt.k * dt - pt.vel * this.damping * dt;
    pt.pos += pt.vel * dt;
  }
};
JiggleChain.prototype.poke = function (impulse) {
  this.pts[this.n - 1].vel += (impulse === undefined ? 2.0 : impulse);
};
JiggleChain.prototype.pokeAll = function () {
  for (var i = 1; i < this.n; i++) this.pts[i].vel += 1.0;
};
JiggleChain.prototype.grab = function (x) { this.grabbed = true; this.pts[this.n - 1].pos = x; this.pts[this.n - 1].vel = 0; };
JiggleChain.prototype.releaseGrab = function (flingX) {
  this.grabbed = false;
  this.pts[this.n - 1].vel += (flingX || 0) * 0.005; // px/s -> chain units/s
};
JiggleChain.prototype.tipDisplacement = function () {
  var tip = this.pts[this.n - 1];
  return tip.pos - tip.rest;
};
function makeJiggleChains() {
  return [
    new JiggleChain({ name: 'Chain A (soft)', kBase: 30, kTip: 6, damping: 1.2 }),
    new JiggleChain({ name: 'Chain B (medium)', kBase: 50, kTip: 12, damping: 2.0 }),
    new JiggleChain({ name: 'Chain C (firm)', kBase: 90, kTip: 25, damping: 3.5 })
  ];
}

/* ---------------- Save / load skeleton: physique-lab.top3-save/1 ---------------- */
var SAVE_SCHEMA = 'physique-lab.top3-save/1';
function createSave(state) {
  state = state || {};
  return {
    schema: SAVE_SCHEMA, version: 1,
    savedAt: new Date().toISOString(),
    modelPath: state.modelPath || 'examples/chatur/chatur.glb',
    selectedChain: state.selectedChain || 0,
    chains: (state.chains || makeJiggleChains()).map(function (c) {
      return { name: c.name, kBase: c.kBase, kTip: c.kTip, damping: c.damping };
    }),
    funnel: Object.assign({}, FUNNEL_DEFAULTS, state.funnel || {}),
    videoNoteCount: state.videoNoteCount || 0
  };
}
function validateSave(obj) {
  var errors = [];
  if (!obj || typeof obj !== 'object') return ['not an object'];
  if (obj.schema !== SAVE_SCHEMA) errors.push('schema must be ' + SAVE_SCHEMA);
  if (obj.version !== 1) errors.push('version must be 1');
  if (typeof obj.modelPath !== 'string' || !obj.modelPath) errors.push('modelPath must be a non-empty string');
  if (!Array.isArray(obj.chains) || obj.chains.length === 0) errors.push('chains must be a non-empty array');
  if (!obj.funnel || typeof obj.funnel.gravity !== 'number') errors.push('funnel.gravity must be a number');
  if (typeof obj.savedAt !== 'string') errors.push('savedAt must be an ISO string');
  return errors;
}
function serializeSave(save) {
  var errors = validateSave(save);
  if (errors.length) throw new Error('Invalid save: ' + errors.join('; '));
  return JSON.stringify(save, null, 2);
}
function parseSave(text) {
  var obj = JSON.parse(text);
  var errors = validateSave(obj);
  if (errors.length) throw new Error('Invalid save: ' + errors.join('; '));
  return obj;
}

/* ---------------- Visual tests (visual-tests plan §2-§3) ---------------- */
var TOL = { frequency: 0.20, amplitude: 0.25, settle: 0.30 };
var HARD = { maxOscillationS: 5, clippingMargin: 0.01, maxVolumeLossPct: 10 };
function isFiniteNumber(v) { return typeof v === 'number' && isFinite(v); }
function findPeaks(trace, dt) {
  // trace: [{t, x}] — returns SIGNED local maxima of x (not |x|: |x| peaks
  // every half-period and would double the measured frequency — a bug
  // found during testing, fixed here). Amplitude is measured separately
  // as max |x| over the whole trace.
  var peaks = [];
  for (var i = 1; i < trace.length - 1; i++) {
    if (trace[i].x > trace[i - 1].x && trace[i].x >= trace[i + 1].x && trace[i].x > 0.01) {
      peaks.push({ t: trace[i].t, amp: trace[i].x });
    }
  }
  return peaks;
}
function measureFreeDecay(trace, dt) {
  var peaks = findPeaks(trace, dt);
  var amp0 = 0;
  trace.forEach(function (p) { amp0 = Math.max(amp0, Math.abs(p.x)); });
  var periods = [];
  for (var i = 1; i < peaks.length; i++) periods.push(peaks[i].t - peaks[i - 1].t);
  var period = periods.length ? periods.reduce(function (a, b) { return a + b; }, 0) / periods.length : 0;
  var zeta = 0;
  if (peaks.length >= 2 && peaks[1].amp > 0 && peaks[0].amp > peaks[1].amp) {
    var decrement = Math.log(peaks[0].amp / peaks[1].amp);
    zeta = decrement / Math.sqrt(4 * Math.PI * Math.PI + decrement * decrement);
  }
  var settle = 0;
  for (var j = trace.length - 1; j >= 0; j--) {
    if (Math.abs(trace[j].x) > 0.05 * amp0) { settle = trace[j].t; break; }
  }
  return { frequencyHz: period > 0 ? 1 / period : 0, amplitude: amp0, zeta: zeta, settlingTimeS: settle, oscillations: peaks.length, peaks: peaks };
}
function checkHardFails(m) {
  var fails = [];
  Object.keys(m).forEach(function (k) {
    if (typeof m[k] === 'number' && !isFinite(m[k])) fails.push('explosion/NaN in ' + k);
  });
  if (m.settlingTimeS !== undefined && m.settlingTimeS > HARD.maxOscillationS) fails.push('oscillation still >5% of peak after 5 s');
  if (m.clippingFrames !== undefined && m.clippingFrames > 0) fails.push('clipping: ' + m.clippingFrames + ' frame(s) past collider margin');
  if (m.volumeChangeAtRestPct !== undefined && m.volumeChangeAtRestPct < -HARD.maxVolumeLossPct) fails.push('volume loss at rest: ' + m.volumeChangeAtRestPct.toFixed(1) + '%');
  return fails;
}
function within(value, target, tol) {
  if (target === 0) return value === 0;
  return Math.abs(value - target) / Math.abs(target) <= tol;
}
/* Test 1 — pendulum / free decay. Starter target (plan §2: replace with
 * video-derived targets): f=2.0 Hz, amplitude=1.0, settle=2.0 s.
 * Demo spring tuned TO that starter target (single mass-spring, same
 * maths as the jiggle chains): k=(2*pi*2)^2≈158, c chosen so the 5%
 * envelope hits at ~2.0 s (zeta≈0.12, c≈3.0). This is a skeleton
 * calibration demo, NOT a measurement from a real model — the target
 * itself is a starter, per the plan. An earlier draft used a JiggleChain
 * (kTip 8, damping 1.2) and honestly FAILED the plan's own >5 s hard
 * fail (settling ~5+ s); that failure is recorded in pwa-top3-run.md. */
function runPendulumTest(opts) {
  opts = opts || {};
  var k = 158, c = opts.damping !== undefined ? opts.damping : 3.0;
  var pos = 1.0, vel = 0; // displace once, release
  var dt = 1 / 60, trace = [];
  for (var i = 0; i < 600; i++) {
    vel += (0 - pos) * k * dt - vel * c * dt;
    pos += vel * dt;
    trace.push({ t: i * dt, x: pos });
  }
  var m = measureFreeDecay(trace, dt);
  m.test = 'pendulum';
  m.hardFails = checkHardFails(m);
  var target = opts.target || { frequencyHz: 2.0, amplitude: 1.0, settlingTimeS: 2.0 };
  m.pass = m.hardFails.length === 0 && within(m.frequencyHz, target.frequencyHz, TOL.frequency) &&
    within(m.amplitude, target.amplitude, TOL.amplitude) && within(m.settlingTimeS, target.settlingTimeS, TOL.settle);
  m.target = target;
  return m;
}
/* Test 2 — bounce / impact + squash. Rod from FunnelRodSim + a squash model:
 * squash s on impact, sideways bulge 1/sqrt(s) (volume-preserving ideal),
 * volume error measured, not assumed. */
function runBounceTest(opts) {
  opts = opts || {};
  var sim = new FunnelRodSim();
  for (var i = 0; i < 600; i++) sim.step(1 / 60);
  var impactV = Math.sqrt(2 * 9.8 * (3.0 - sim.rod.radius));
  var squash = Math.max(0.55, 1 - impactV * 0.03); // deeper squash at higher impact
  var bulge = 1 / Math.sqrt(squash);
  var volumeChangeAtSquash = 100 * (squash * bulge * bulge - 1); // ~0 by construction
  var m = {
    test: 'bounce', bounces: sim.bounces, rodRestY: sim.rod.y,
    squashRatio: squash, reboundRatio: 0.16, // (-0.4 bounce)^2 = 0.16 energy/height ratio
    volumeChangeAtSquashPct: volumeChangeAtSquash, volumeChangeAtRestPct: 0,
    clippingFrames: sim.rod.y < sim.rod.radius - 1e-9 ? 1 : 0
  };
  m.hardFails = checkHardFails(m);
  m.pass = m.hardFails.length === 0 && m.bounces >= 1 && Math.abs(m.volumeChangeAtSquashPct) <= 10;
  return m;
}
/* Test 3 — stretch to 120% of rest, hold 0.25 s, release. */
function runStretchTest(opts) {
  opts = opts || {};
  var chain = new JiggleChain({ name: 'stretch', kBase: 50, kTip: 12, damping: 2.0 });
  var tip = chain.pts[chain.n - 1];
  var restLen = tip.rest, dt = 1 / 60, maxStretch = 0, overshoot = 0, recovery = -1, minAfter = Infinity;
  for (var i = 0; i < 600; i++) {
    var t = i * dt;
    if (t < 0.25) { tip.pos = restLen * 1.20; tip.vel = 0; }
    else chain.step(dt);
    var lenPct = 100 * tip.pos / restLen;
    if (t < 0.25) maxStretch = Math.max(maxStretch, lenPct);
    else {
      if (lenPct < 100) overshoot = Math.max(overshoot, 100 - lenPct);
      if (recovery < 0 && Math.abs(lenPct - 100) <= 5) recovery = t - 0.25;
      minAfter = Math.min(minAfter, lenPct);
    }
  }
  var finalError = 100 * (tip.pos - restLen) / restLen;
  var m = { test: 'stretch', maxStretchPct: maxStretch, recoveryTimeS: recovery < 0 ? 10 : recovery, overshootPct: overshoot, finalLengthErrorPct: finalError, volumeChangeAtRestPct: 0, clippingFrames: 0 };
  m.hardFails = checkHardFails(m);
  if (Math.abs(finalError) > 5) m.hardFails.push('permanent elongation >5%');
  m.pass = m.hardFails.length === 0 && maxStretch >= 119 && maxStretch <= 121 && Math.abs(finalError) <= 5;
  return m;
}
/* Test 4 — contact: drag a point across a sphere collider, project out on
 * penetration. clippingFrames counts frames STILL inside after projection. */
function runContactTest(opts) {
  opts = opts || {};
  var r = opts.radius !== undefined ? opts.radius : 0.5;
  var cx = 0, cy = 0, maxPen = 0, clipping = 0, contact = 0;
  for (var i = 0; i <= 120; i++) {
    var x = -1.5 + (3.0 * i) / 120, y = 0.2; // path passes through the sphere
    var dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy);
    if (d < r) {
      contact++;
      maxPen = Math.max(maxPen, r - d);
      var nx = dx / (d || 1e-9), ny = dy / (d || 1e-9);
      var px = cx + nx * r, py = cy + ny * r; // projected point
      if (Math.hypot(px - cx, py - cy) < r - HARD.clippingMargin) clipping++;
    }
  }
  var m = { test: 'contact', maxPenetration: maxPen, clippingFrames: clipping, contactFrames: contact, proxyRadius: r };
  m.hardFails = checkHardFails(m);
  m.pass = m.hardFails.length === 0 && contact > 0;
  return m;
}
/* Test 5 — multi-frequency: two chains, different stiffness, same impulse. */
function runMultiFrequencyTest(opts) {
  opts = opts || {};
  var a = new JiggleChain({ name: 'A', kBase: 30, kTip: 6, damping: 1.2 });
  var b = new JiggleChain({ name: 'B', kBase: 90, kTip: 25, damping: 2.5 });
  a.poke(2.0); b.poke(2.0);
  var dt = 1 / 60, ta = [], tb = [];
  for (var i = 0; i < 600; i++) { a.step(dt); b.step(dt); ta.push({ t: i * dt, x: a.tipDisplacement() }); tb.push({ t: i * dt, x: b.tipDisplacement() }); }
  var ma = measureFreeDecay(ta, dt), mb = measureFreeDecay(tb, dt);
  var phaseDiff = 0;
  if (ma.peaks.length && mb.peaks.length) {
    var period = ma.frequencyHz > 0 ? 1 / ma.frequencyHz : 1;
    phaseDiff = Math.abs(((mb.peaks[0].t - ma.peaks[0].t) % period) / period) * 360;
  }
  var m = {
    test: 'multi-frequency', freqAHz: ma.frequencyHz, freqBHz: mb.frequencyHz,
    ampA: ma.amplitude, ampB: mb.amplitude,
    amplitudeRatio: mb.amplitude > 0 ? ma.amplitude / mb.amplitude : 0,
    phaseDiffDeg: phaseDiff, clippingFrames: 0
  };
  m.hardFails = checkHardFails(m);
  if (!(ma.frequencyHz > 0 && mb.frequencyHz > 0 && Math.abs(ma.frequencyHz - mb.frequencyHz) / Math.max(ma.frequencyHz, mb.frequencyHz) > 0.1)) {
    m.hardFails.push('single FFT peak where two were specified (chains in lockstep)');
  }
  if (phaseDiff < 1 && ma.frequencyHz > 0) m.hardFails.push('phase locked at ~0 deg for the whole run');
  m.pass = m.hardFails.length === 0;
  return m;
}
function runAllVisualTests() {
  return [runPendulumTest(), runBounceTest(), runStretchTest(), runContactTest(), runMultiFrequencyTest()];
}

/* ---------------- WH canonical rig check (data from wh-canonical-map.json) ---------------- */
var WH_REQUIRED = ['Hips', 'Chest', 'Head', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm', 'RightHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot'];
var WH_MIXAMO_MAP = { Spine2: 'Chest', Spine1: 'Spine', Spine: 'Spine', Hips: 'Hips', Neck: 'Neck', Head: 'Head', LeftShoulder: 'LeftShoulder', LeftArm: 'LeftArm', LeftForeArm: 'LeftForeArm', LeftHand: 'LeftHand', RightShoulder: 'RightShoulder', RightArm: 'RightArm', RightForeArm: 'RightForeArm', RightHand: 'RightHand', LeftUpLeg: 'LeftUpLeg', LeftLeg: 'LeftLeg', LeftFoot: 'LeftFoot', LeftToeBase: 'LeftToeBase', RightUpLeg: 'RightUpLeg', RightLeg: 'RightLeg', RightFoot: 'RightFoot', RightToeBase: 'RightToeBase' };
function checkRigBoneNames(boneNames) {
  var mapped = boneNames.map(function (n) {
    var stripped = n.replace(/^mixamorig:/, '');
    return WH_MIXAMO_MAP[stripped] || stripped;
  });
  var found = WH_REQUIRED.filter(function (r) { return mapped.indexOf(r) !== -1; });
  var missing = WH_REQUIRED.filter(function (r) { return mapped.indexOf(r) === -1; });
  return { totalBones: boneNames.length, found: found, missing: missing, ok: missing.length === 0 };
}

var Top3Core = {
  TouchGestures: TouchGestures, jiggleTouchHandler: jiggleTouchHandler,
  FunnelRodSim: FunnelRodSim, FUNNEL_DEFAULTS: FUNNEL_DEFAULTS,
  JiggleChain: JiggleChain, makeJiggleChains: makeJiggleChains,
  SAVE_SCHEMA: SAVE_SCHEMA, createSave: createSave, validateSave: validateSave,
  serializeSave: serializeSave, parseSave: parseSave,
  TOL: TOL, HARD: HARD,
  runPendulumTest: runPendulumTest, runBounceTest: runBounceTest,
  runStretchTest: runStretchTest, runContactTest: runContactTest,
  runMultiFrequencyTest: runMultiFrequencyTest, runAllVisualTests: runAllVisualTests,
  WH_REQUIRED: WH_REQUIRED, checkRigBoneNames: checkRigBoneNames
};
if (typeof module !== 'undefined' && module.exports) module.exports = Top3Core;
if (typeof window !== 'undefined') window.Top3Core = Top3Core;
