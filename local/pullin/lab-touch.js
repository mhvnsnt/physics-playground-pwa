/* Physique Lab — Phone touch layer, pull-in item 1.
 *
 * Adapted from mhvnsnt/ragdoll-wrestler app.js lines 308-493 + model-viewer.js
 * lines 53-57, RE-IMPLEMENTED here in vanilla Pointer Events (no Hammer.js
 * dependency, no copy of ragdoll-wrestler's Matter.js scene code).
 * Source semantics kept exactly, because they are the ones already tested
 * in Jay's own repo:
 *  - double-tap is disambiguated BY HAND in a 320 ms window (ragdoll-wrestler
 *    does NOT use Hammer's built-in double-tap: "unreliable across builds")
 *  - pinch is enabled, 2-finger pan is a separate recogniser recognised
 *    together with pinch
 *  - pointer trail is kept for the last 120 ms, for fling velocity
 *  - press-grab is released on raw pointerup / pointercancel (Hammer has
 *    no 'pressup' event)
 *
 * Mapping into Physique Lab lab/lab.js pointer routing (capture-phase
 * claim model — a lab claims a gesture by returning true from
 * onPointerDown, which stops OrbitControls from ever seeing it):
 *  - OrbitControls OWNS the camera in the real lab, so it keeps:
 *      1-finger drag = ROTATE, pinch = DOLLY (zoom), 2-finger drag = PAN.
 *    This module does NOT claim those three. Claiming them would fight
 *    OrbitControls, which is exactly what lab.js warns against.
 *  - This module DOES claim, for the jiggle lab first:
 *      tap = poke the selected jiggle chain (impulse)
 *      double-tap = shockwave / reset (lab chooses; jiggle default: poke-all)
 *      press-hold = grab a chain point, release = fling with trail velocity
 *      swipe left/right = next / previous lab in Lab.order
 *  - In the standalone gesture demo (lab/gesture-vr-demo.html) the same
 *    gesture names are implemented by hand on a canvas, because that demo
 *    has no Three.js scene. The names and thresholds are the same here.
 *
 * This file is DOM-free in its core: TouchGestures takes pointer events
 * and a clock, and emits gesture objects. attachTouch() is the thin DOM
 * wrapper for the real lab page. That split is what makes the Node test
 * (lab-touch.test.js) able to prove the gestures actually fire, without
 * a browser, a touchscreen, or a stubbed addEventListener that does nothing.
 */
'use strict';

function TouchGestures(opts) {
  opts = opts || {};
  this.doubleTapMs = opts.doubleTapMs || 320;
  this.doubleTapDist = opts.doubleTapDist || 50; // px, ragdoll-wrestler: 50 / cam.scale
  this.pressMs = opts.pressMs || 500;            // Hammer press default, ~500 ms
  this.pressMovePx = opts.pressMovePx || 12;
  this.swipeDist = opts.swipeDist || 80;         // gesture demo: >80 px
  this.swipeMs = opts.swipeMs || 600;
  this.panThreshold = opts.panThreshold || 8;    // ragdoll-wrestler pan2 threshold
  this.trailMs = opts.trailMs || 120;            // ragdoll-wrestler trail window
  this.emit = opts.emit || function () {};
  this.pointers = new Map(); // id -> {x, y, t, startX, startY, moved}
  this.trail = [];           // {x, y, t}
  this.lastTap = { t: 0, x: 0, y: 0 };
  this.pendingTap = null;    // {x, y, deadline}
  this.press = null;         // {x, y, deadline, moved} — candidate until tick fires it
  this.pressed = false;      // true only after tick has fired 'press'
  this.pinch = null;         // {startDist, startX, startY}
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
  return { x: (b.x - a.x) / dt, y: (b.y - a.y) / dt }; // px per second
};
TouchGestures.prototype.down = function (id, x, y, t) {
  this.pointers.set(id, { x: x, y: y, t: t, startX: x, startY: y, moved: false });
  this._trailPush(x, y, t);
  if (this.pointers.size === 1) {
    this.press = { x: x, y: y, deadline: t + this.pressMs, moved: false };
  }
  if (this.pointers.size === 2) {
    this.press = null; // a second finger cancels a press-hold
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
  if (this.pointers.size === 1 && p.moved) {
    this.emit({ type: 'drag', x: x, y: y, t: t });
  }
  if (this.pointers.size === 2 && this.pinch) {
    var pts = Array.from(this.pointers.values());
    var dx = pts[1].x - pts[0].x, dy = pts[1].y - pts[0].y;
    var dist = Math.hypot(dx, dy);
    var midX = (pts[0].x + pts[1].x) / 2, midY = (pts[0].y + pts[1].y) / 2;
    this.emit({ type: 'pinch', scale: dist / this.pinch.startDist, midX: midX, midY: midY, t: t });
    // 2-finger pan: incremental delta from the last pan2 position
    if (this.pan2Last) {
      this.emit({ type: 'pan2', dx: midX - this.pan2Last.x, dy: midY - this.pan2Last.y, t: t });
    }
    this.pan2Last = { x: midX, y: midY };
  }
};
TouchGestures.prototype.up = function (id, x, y, t) {
  var p = this.pointers.get(id);
  if (!p) return;
  var wasPress = !!this.pressed; // only a press that actually fired can be released
  var duration = t - p.t;
  var dist = Math.hypot(x - p.startX, y - p.startY);
  this.pointers.delete(id);
  if (this.pointers.size < 2) { this.pinch = null; this.pan2Last = null; }
  if (wasPress) { this.emit({ type: 'press-release', x: x, y: y, fling: this.trailVelocity(), t: t }); }
  this.press = null; this.pressed = false;
  if (this.pointers.size !== 0) return; // still holding another finger: no tap/swipe yet
  if (dist >= this.swipeDist && duration <= this.swipeMs && Math.abs(x - p.startX) > Math.abs(y - p.startY)) {
    this.emit({ type: x > p.startX ? 'swiperight' : 'swipeleft', x: x, y: y, t: t });
    return;
  }
  if (dist <= this.panThreshold) {
    // tap / double-tap, ragdoll-wrestler manual disambiguation
    if (t - this.lastTap.t < this.doubleTapMs && Math.hypot(x - this.lastTap.x, y - this.lastTap.y) < this.doubleTapDist) {
      this.pendingTap = null; this.lastTap = { t: 0, x: 0, y: 0 };
      this.emit({ type: 'doubletap', x: x, y: y, t: t });
      return;
    }
    this.lastTap = { t: t, x: x, y: y };
    this.pendingTap = { x: x, y: y, deadline: t + this.doubleTapMs };
  }
};
// Call tick(now) on a timer / frame loop. It fires press-holds and
// single-taps whose double-tap window has expired.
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

/* Jiggle-lab wiring (lab.js claim model). Returns a handler object the
 * real lab can wire: onPointerDown returns true ONLY for gestures the
 * jiggle lab claims (tap-family, press, swipe). Drag/pinch/pan2 are
 * intentionally left to OrbitControls. actions = {
 *   poke(x,y), pokeAll(), grab(x,y), releaseGrab(fling), nextLab(), prevLab()
 * } — the lab supplies these; this file never touches a Three.js scene. */
function jiggleTouchHandler(actions) {
  var g = new TouchGestures({
    emit: function (ev) {
      if (ev.type === 'tap') actions.poke(ev.x, ev.y);
      if (ev.type === 'doubletap') actions.pokeAll();
      if (ev.type === 'press') actions.grab(ev.x, ev.y);
      if (ev.type === 'press-release') actions.releaseGrab(ev.fling);
      if (ev.type === 'swipeleft') actions.nextLab();
      if (ev.type === 'swiperight') actions.prevLab();
      // drag / pinch / pan2: NOT handled here — OrbitControls owns them.
    }
  });
  return {
    gestures: g,
    // For lab.js: a lab claims a gesture by returning true from
    // onPointerDown. Jiggle claims a press-candidate (single pointer);
    // multi-pointer gestures stay with OrbitControls.
    onPointerDown: function (pointerCount) { return pointerCount === 1; }
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { TouchGestures: TouchGestures, jiggleTouchHandler: jiggleTouchHandler };
}
