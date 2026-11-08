/* Physique Lab — TEMPLATE lab: tap-to-poke + jiggle-dot spring.
 * Original template code, written fresh for Physique Lab. Not copied from any game.
 * How to use: copy this file into a new lab, rename it, and wire it to a real model.
 * It does NOT need a model file to read — it shows the structure with plain numbers.
 *
 * Rules it follows (from physics-playground-pwa lab/lab-touch.js, Jay's own code):
 * - A lab only claims a touch when one finger lands within 42 px of a jiggle dot.
 * - Everything else belongs to the camera (OrbitControls). Two fingers are never claimed.
 * - Tap window 320 ms. Hold 500 ms. Double-tap cancels the first tap's poke.
 */

// One jiggle dot: a soft part that springs back after a poke.
function makeJiggleDot() {
  return {
    // Spring numbers. Tune these with the bounce-jiggle-test template.
    stiffness: 0.55, // higher = snappier spring back
    damping: 0.35,   // higher = settles faster, less wobble
    delay: 0.12,     // higher = lags further behind the body
    // Current state. Start at rest (0 = no offset).
    offset: 0,
    velocity: 0,
  };
}

// One spring step. Call this every frame with the time since the last frame (dt, seconds).
function stepJiggle(dot, dt) {
  // Pull back toward rest (0), slowed by damping. This is a plain spring, nothing more.
  const pull = -dot.offset * dot.stiffness;
  dot.velocity = (dot.velocity + pull * dt) * (1 - dot.damping * dt);
  dot.offset += dot.velocity * dt;
  return dot.offset;
}

// A poke adds a push to the dot. Bigger push = bigger wobble. That is all a poke is.
function poke(dot, strength) {
  dot.velocity += strength;
}

// Touch claim rule. Returns true ONLY when this lab should take the touch.
// x, y = where the finger landed (canvas pixels). dots = list of {x, y} jiggle dots.
function shouldClaimTouch(x, y, dots) {
  const CLAIM_RADIUS_PX = 42;
  for (const dot of dots) {
    const dx = x - dot.x;
    const dy = y - dot.y;
    if (dx * dx + dy * dy <= CLAIM_RADIUS_PX * CLAIM_RADIUS_PX) return true;
  }
  return false; // Give the touch back to the camera.
}

// Timing constants, kept from the tested touch work. Do not guess new ones.
const TAP_WINDOW_MS = 320;
const HOLD_MS = 500;

// Example wiring (pseudo-code — wire this to the real lab's pointer events):
//   onPointerDown(e): if (e.pointerCount !== 1) return false; // pinch stays with camera
//   if (!shouldClaimTouch(e.x, e.y, dots)) return false;      // drag stays with camera
//   start a tap timer (TAP_WINDOW_MS). If a second tap lands in that window, cancel the
//   first poke. If the finger holds past HOLD_MS, treat it as a hold, not a tap.
//   On tap: poke(nearestDot, 1.0). On hold: poke(nearestDot, 0.3) every frame while held.
