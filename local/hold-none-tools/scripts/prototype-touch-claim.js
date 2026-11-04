'use strict';
/**
 * STATUS: PROTOTYPE — honest label, do not present as finished.
 * prototype-touch-claim.js — phone tap / hold / drag rules.
 *
 * Pattern pulled from: physics-playground-pwa lab/lab-touch.js via the
 * mechanics pull-in map (one-finger claim only near a jiggle dot/target;
 * everything else goes to the camera), rebuilt here in original code.
 * Numbers kept from that pattern: claim radius 42 px, tap <= 320 ms,
 * hold >= 500 ms, drag if the finger moved more than 10 px.
 * What it is NOT: a tested phone screen. No touch device was used in
 * this run — the rules below are unit-tested only (see prototypes.test.js).
 */
const CLAIM_RADIUS_PX = 42;
const TAP_MAX_MS = 320;
const HOLD_MIN_MS = 500;
const DRAG_MIN_PX = 10;

function claimTouch(x, y, targets, radius = CLAIM_RADIUS_PX) {
  let best = null; let bestD = Infinity;
  for (const t of targets) {
    const d = Math.hypot(t.x - x, t.y - y);
    if (d <= radius && d < bestD) { best = t; bestD = d; }
  }
  return best; // null = finger goes to camera orbit, not to a poke
}

function classifyGesture({ durationMs, movedPx }) {
  if (movedPx > DRAG_MIN_PX) return 'drag';
  if (durationMs >= HOLD_MIN_MS) return 'hold';
  if (durationMs <= TAP_MAX_MS) return 'tap';
  return 'press'; // between tap and hold: no action yet, wait for release/hold
}

module.exports = { CLAIM_RADIUS_PX, TAP_MAX_MS, HOLD_MIN_MS, DRAG_MIN_PX, claimTouch, classifyGesture };
