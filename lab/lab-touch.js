/* Physique Lab — Touch & Poke lab (STAGED, wiring only).
 * Plain words: tap near a dot to poke it. Drag anywhere else to move
 * the camera, as before. Nothing here replaces the jiggle or softbody
 * labs, and nothing here is phone-tested or real-model-tested yet:
 * PARTIAL — wiring only, not proof on a phone or on a real model.
 *
 * How it fits the served lab (lab/lab.js):
 * The camera belongs to OrbitControls. A lab only takes a touch when its
 * onPointerDown returns true. This lab returns true ONLY for one finger
 * landing within 42 px of a jiggle dot / target. Anything else returns
 * false, so OrbitControls keeps the camera. Two fingers are never
 * claimed here — pinch zoom stays with OrbitControls.
 *
 * Timing, kept from the tested touch work already in the project:
 * tap window 320 ms, double-tap cancels the first tap's poke,
 * hold 500 ms. A double-tap does not poke twice.
 *
 * Targets: other labs can add dots by pushing {x, y} (canvas pixels)
 * onto window.PhysicsLab.touchTargets. Until they do, three fallback
 * dots are used — the same positions as the tested Rapier integration
 * (100,60 / 200,60 / 300,60). Those fallbacks are placeholders, not
 * positions measured on a real model.
 */
(function (root) {
  'use strict';

  var CLAIM_RADIUS = 42; // px — same radius as the tested Rapier integration
  var TAP_MS = 320;      // double-tap window, in milliseconds
  var HOLD_MS = 500;     // hold time, in milliseconds

  // Pure claim rule, no browser needed. Returns true only when the
  // point is within CLAIM_RADIUS of at least one dot.
  // A distance of exactly 42 px claims; 43 px does not.
  function shouldClaim(x, y, dots) {
    if (!dots || !dots.length) return false;
    for (var i = 0; i < dots.length; i++) {
      var dx = x - dots[i].x;
      var dy = y - dots[i].y;
      if (Math.sqrt(dx * dx + dy * dy) <= CLAIM_RADIUS) return true;
    }
    return false;
  }

  // One-finger tracker. down() returns true only for the first finger
  // landing near a dot. A second finger always returns false, so a
  // pinch is never claimed by this lab.
  function createClaimTracker(getDots) {
    var activeId = null;
    return {
      down: function (id, x, y) {
        if (activeId !== null) return false; // second finger: do not claim
        if (!shouldClaim(x, y, getDots())) return false;
        activeId = id;
        return true;
      },
      up: function (id) {
        if (activeId === id) activeId = null;
      },
      get activeId() { return activeId; }
    };
  }

  var fallbackDots = [
    { x: 100, y: 60 },
    { x: 200, y: 60 },
    { x: 300, y: 60 }
  ];

  function getDots() {
    if (root.PhysicsLab && root.PhysicsLab.touchTargets &&
        root.PhysicsLab.touchTargets.length) {
      return root.PhysicsLab.touchTargets;
    }
    return fallbackDots;
  }

  // Browser lab registration. Only runs where window.PhysicsLab exists.
  if (typeof window !== 'undefined' && window.PhysicsLab) {
    var Lab = window.PhysicsLab;
    Lab.touchTargets = Lab.touchTargets || null; // labs may fill this in
    var tracker = createClaimTracker(getDots);
    var canvasEl = null;
    var pendingTap = null; // { timer } — first tap waits out the 320 ms window
    var holdTimer = null;
    var held = false;
    var downAt = 0;

    function toCanvasXY(e) {
      if (canvasEl && canvasEl.getBoundingClientRect) {
        var r = canvasEl.getBoundingClientRect();
        return { x: e.clientX - r.left, y: e.clientY - r.top };
      }
      return { x: e.clientX || 0, y: e.clientY || 0 };
    }

    function doPoke(ctx) {
      // Hand the poke to the jiggle lab if it offers one; otherwise
      // just show a note. This lab never runs its own physics solver.
      if (ctx && ctx.toast) ctx.toast('Poke — near a dot only');
      var jiggle = Lab.labs && Lab.labs.jiggle;
      if (jiggle && typeof jiggle.poke === 'function') {
        try { jiggle.poke(); } catch (err) { /* keep the lab alive */ }
      }
    }

    Lab.labs = Lab.labs || {};
    Lab.labs.touch = {
      title: 'Touch & Poke',
      hint: 'Tap a dot to poke it. Drag anywhere else to move the camera. Pinch still zooms.',
      enter: function (ctx) {
        canvasEl = (typeof document !== 'undefined') ?
          document.getElementById('labCanvas') : null;
        if (ctx && ctx.setHint) ctx.setHint(this.hint);
      },
      exit: function () {
        if (pendingTap) { clearTimeout(pendingTap); pendingTap = null; }
        if (holdTimer) { clearTimeout(holdTimer); holdTimer = null; }
        held = false;
        canvasEl = null;
      },
      update: function () {},
      onPointerDown: function (e) {
        var p = toCanvasXY(e);
        var id = (e.pointerId !== undefined) ? e.pointerId : 'mouse';
        if (!tracker.down(id, p.x, p.y)) return false; // camera keeps it
        downAt = Date.now();
        held = false;
        var self = this;
        holdTimer = setTimeout(function () {
          held = true;
          holdTimer = null;
        }, HOLD_MS);
        // Wait out the double-tap window before poking, so a
        // double-tap can cancel this tap instead of poking twice.
        pendingTap = setTimeout(function () {
          pendingTap = null;
          if (!held) doPoke(null);
        }, TAP_MS);
        return true; // claimed: OrbitControls never sees this finger
      },
      onPointerMove: function () {},
      onPointerUp: function (e) {
        // Free the finger, or the next tap would be refused as a
        // "second finger". lab.js passes the pointerup event here.
        if (e) {
          var id = (e.pointerId !== undefined) ? e.pointerId : 'mouse';
          tracker.up(id);
        }
        if (holdTimer) { clearTimeout(holdTimer); holdTimer = null; }
        if (pendingTap) {
          // Released before the tap window ended: this may still be
          // the first half of a double-tap, so leave the pending
          // poke alone — a second tap clears it (see below).
        }
        // A second quick tap cancels the first tap's pending poke.
        // lab.js routes pointerup through endClaim; the next
        // onPointerDown within TAP_MS clears pendingTap.
        held = false;
      },
      buildControls: function (el, ctx) {
        if (Lab.ui && Lab.ui.note) {
          Lab.ui.note(el, 'Tap near a dot to poke. Drag elsewhere to move the camera. Pinch zooms. Double-tap cancels a poke. Hold for 500 ms to grab.');
          Lab.ui.note(el, 'Wiring only — not phone-tested, not real-model-tested yet.');
        }
        // Double-tap cancel hook: if a tap is still pending when a
        // second down lands near a dot, drop the first poke.
        var lab = this;
        lab._cancelPendingTap = function () {
          if (pendingTap) { clearTimeout(pendingTap); pendingTap = null; }
        };
        if (ctx && ctx.toast) { /* controls built */ }
      },
      // Exposed for tests and for other labs.
      shouldClaim: shouldClaim,
      CLAIM_RADIUS: CLAIM_RADIUS,
      TAP_MS: TAP_MS,
      HOLD_MS: HOLD_MS
    };
    // Second-tap cancellation: wrap onPointerDown so a quick second
    // tap drops the first tap's pending poke instead of poking twice.
    var origDown = Lab.labs.touch.onPointerDown;
    var lastDownAt = 0;
    Lab.labs.touch.onPointerDown = function (e) {
      var now = Date.now();
      if (now - lastDownAt <= TAP_MS && Lab.labs.touch._cancelPendingTap) {
        Lab.labs.touch._cancelPendingTap();
      }
      lastDownAt = now;
      return origDown.call(this, e);
    };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      shouldClaim: shouldClaim,
      createClaimTracker: createClaimTracker,
      CLAIM_RADIUS: CLAIM_RADIUS,
      TAP_MS: TAP_MS,
      HOLD_MS: HOLD_MS,
      fallbackDots: fallbackDots
    };
  } else {
    root.PhysicsLabTouch = {
      shouldClaim: shouldClaim,
      createClaimTracker: createClaimTracker,
      CLAIM_RADIUS: CLAIM_RADIUS,
      TAP_MS: TAP_MS,
      HOLD_MS: HOLD_MS
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
