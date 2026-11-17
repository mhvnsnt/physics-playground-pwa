/* tongue_step.js — Child B (tongue collision) seam for the hook-FSMP harness.
 *
 * STATUS (2026-11-17 ~06:50 EST): STUB. The harness's default tongue path is
 * the v3 kinematic drivers + FSMP drive() of tongue01-04 to their clip-driven
 * world positions (see index.html driveTongue()). That path REPRODUCES the
 * v3 tongue, including its clipping (kinematic ground truth, Child B:
 * worst -12.26 mm vs lower teeth @ f228, 143/158 tongue-out frames).
 *
 * Child B delivers the fix by defining window.__tongueStep here. The hook
 * is called AFTER fsmpHandle.step() and BEFORE the cheek skinning + render,
 * once per frame:
 *   window.__tongueStep = function(frameIndex, ch) { ... }
 * It may:
 *  (a) apply per-frame CORRECTED tongue bone poses from a baked JSON
 *      (preferred: Child B's Node XPBD run over all 158 tongue-out frames
 *      -> tongue_corrected.json, {frame: {tongue01: {p:[x,y,z], q:[x,y,z,w]},
 *      ...}} in WORLD space; convert to parent-local with the harness's
 *      boneByNorm/wQuat/setWorldQuat helpers — note those live inside the
 *      harness closure, so the baked file should instead carry LOCAL
 *      position+quaternion deltas, or the step can fetch and apply via
 *      window.__boneByNorm if the harness exposes it), or
 *  (b) run a live solve in the browser (W8 xpbd-tongue.mjs as an ESM import
 *      + the jaw-bucketed teeth SDF), reading the posed skeleton each frame.
 * Whichever form lands, it must ALSO write a per-frame record the capture
 * script can read — window.__tongueMeasure = {minSdfMm, collisions} — so
 * the measure file carries the corrected numbers, not the kinematic ones.
 *
 * Until this file defines __tongueStep, the harness renders the v3 tongue
 * (clipping intact) and __measure reports tongueSdfMm: null. Do NOT claim
 * zero clipping from a render made with this stub.
 */
window.__tongueStep = null;
