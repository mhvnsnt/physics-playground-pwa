/* Physique Lab — Softbody grab deformation (safe module).
 * Plain words: when you grab a soft spot, nearby points move out along
 * their normal direction, most at the grab point, fading to nothing at
 * the edge of the grab radius. A gentle pulse is added, tied to the
 * meter above. This is a generic softbody effect for the sandbox.
 * falloff(d, R) = max(0, 1 - d/R). displacement = falloff * grab * expansion
 *   + sin(2*pi*f*t) * saturation * pulse, where f = 1 Hz by default.
 */
(function (root) {
  'use strict';
  function falloff(d, radius) {
    if (!(radius > 0)) return 0;
    if (d < 0) d = 0;
    var v = 1 - d / radius;
    return v > 0 ? v : 0;
  }
  function displace(distance, radius, grab, expansion, opts) {
    opts = opts || {};
    var t = opts.time || 0;
    var saturation = opts.saturation || 0;
    var pulse = opts.pulse !== undefined ? opts.pulse : 0.05;
    var pulseTerm = Math.sin(2 * Math.PI * (opts.frequency || 1) * t) * saturation * pulse;
    return falloff(distance, radius) * (grab || 0) * (expansion || 0) + pulseTerm;
  }
  // Move a point along its normal. point/normal are [x,y,z] arrays.
  function displacedPoint(point, normal, amount) {
    return [point[0] + normal[0] * amount, point[1] + normal[1] * amount, point[2] + normal[2] * amount];
  }
  var api = { falloff: falloff, displace: displace, displacedPoint: displacedPoint };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PhysiqueFriendIdeas = root.PhysiqueFriendIdeas || {};
  root.PhysiqueFriendIdeas.bulge = api;
})(typeof window !== 'undefined' ? window : globalThis);
