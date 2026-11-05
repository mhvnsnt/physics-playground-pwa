/* Gameplay touch classification — staged, research-backed thresholds.
 * Source: deep-research area-c (character select + live preview):
 * tap <~300 ms + <~10 px + raycast hit = poke; drag >=10 px = orbit;
 * pinch = zoom; double-tap = frame. No whole-scene raycast: the caller
 * passes an explicit selectables list and does the raycast itself;
 * this module only classifies the gesture from pointer events.
 * Browser + Node compatible (no DOM use here). */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplayTouch = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const TAP_MAX_MS = 300, TAP_MAX_PX = 10, DRAG_MIN_PX = 10, DOUBLE_TAP_MAX_MS = 300;
  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }
  // Classify a completed single-pointer press. Returns 'poke' | 'orbit' | 'none'.
  // poke requires a raycast hit (hit=true from the caller's selectables raycast).
  function classifyPress(start, end, hit) {
    const dt = end.t - start.t, d = dist(start, end);
    if (dt <= TAP_MAX_MS && d <= TAP_MAX_PX) return hit ? 'poke' : 'none';
    if (d >= DRAG_MIN_PX) return 'orbit';
    return 'none';
  }
  // Pinch: given two pointer tracks, return the scale factor (>1 = zoom in).
  function pinchScale(before, after) {
    const d0 = dist(before[0], before[1]), d1 = dist(after[0], after[1]);
    if (d0 === 0) return 1;
    return d1 / d0;
  }
  // Double-tap: second tap within DOUBLE_TAP_MAX_MS of the first tap's end.
  function isDoubleTap(firstTapEndT, secondTapStartT) {
    return secondTapStartT - firstTapEndT <= DOUBLE_TAP_MAX_MS;
  }
  // Frame distance from a bounding sphere radius (research: distance from
  // bounding-sphere radius, polar clamp, OrbitControls damping 0.05).
  function frameDistance(boundingSphereRadius, fovDeg) {
    const fov = (fovDeg * Math.PI) / 180;
    return boundingSphereRadius / Math.tan(fov / 2);
  }
  return { TAP_MAX_MS, TAP_MAX_PX, DRAG_MIN_PX, DOUBLE_TAP_MAX_MS,
    classifyPress, pinchScale, isDoubleTap, frameDistance };
});
