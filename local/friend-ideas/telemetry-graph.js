/* Physique Lab — Telemetry graph (safe module).
 * Plain words: a small 2D line graph that draws the meter over time.
 * It can be shown or hidden with a toggle. No act data, just numbers:
 * time on the bottom, meter value 0..1 on the side.
 */
(function (root) {
  'use strict';
  function createSeries(maxPoints) {
    var pts = [];
    var max = (maxPoints && maxPoints > 0) ? maxPoints : 300;
    return {
      push: function (v) { pts.push(v < 0 ? 0 : (v > 1 ? 1 : v)); while (pts.length > max) pts.shift(); },
      get points() { return pts.slice(); },
      clear: function () { pts.length = 0; }
    };
  }
  // Pure point mapping, testable without a canvas: returns [x, y] pairs
  // in a width x height box, y flipped so 1 is at the top.
  function toPoints(series, width, height) {
    if (!series.length) return [];
    var n = series.length;
    return series.map(function (v, i) {
      var x = n === 1 ? 0 : (i / (n - 1)) * width;
      return [x, height - v * height];
    });
  }
  function draw(canvas, series) {
    if (!canvas || typeof canvas.getContext !== 'function') return false;
    var ctx = canvas.getContext('2d');
    if (!ctx) return false;
    var w = canvas.width, h = canvas.height;
    ctx.clearRect(0, 0, w, h);
    ctx.beginPath();
    toPoints(series, w, h).forEach(function (p, i) {
      if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
    });
    ctx.stroke();
    return true;
  }
  var api = { createSeries: createSeries, toPoints: toPoints, draw: draw };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PhysiqueFriendIdeas = root.PhysiqueFriendIdeas || {};
  root.PhysiqueFriendIdeas.telemetry = api;
})(typeof window !== 'undefined' ? window : globalThis);
