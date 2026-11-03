/* Physique Lab — Softbody Grab (served lab).
 * Plain words, non-graphic: a 2D demo of softbody grab deformation for
 * a consensual adult NSFW sandbox, adults only, private use only.
 * Nearby points move out along their direction, most at the grab
 * point, fading to nothing at the edge of the grab radius.
 * falloff = max(0, 1 - distance / radius).
 * This demo draws a circle on a small canvas. Applying the same math
 * to a real model mesh is done by the local module, not by this demo,
 * and is NOT claimed as done here. This lab does not claim the
 * pointer, so the camera keeps working.
 */
(function () {
  'use strict';
  function falloff(d, radius) {
    if (!(radius > 0)) return 0;
    var v = 1 - Math.max(0, d) / radius;
    return v > 0 ? v : 0;
  }
  if (typeof window !== 'undefined' && window.PhysicsLab) {
    var Lab = window.PhysicsLab;
    var radius = 60, grab = 0.8, expansion = 20, canvasEl = null;
    function draw() {
      if (!canvasEl || !canvasEl.getContext) return;
      var c = canvasEl.getContext('2d'); if (!c) return;
      var w = canvasEl.width, h = canvasEl.height, cx = w / 2, cy = h / 2;
      c.clearRect(0, 0, w, h);
      c.beginPath();
      for (var i = 0; i <= 60; i++) {
        var a = (i / 60) * Math.PI * 2;
        // Grab point is at the top of the circle; distance is along the rim.
        var rimDist = Math.abs(a - Math.PI * 1.5) * 50;
        var r = 50 + falloff(rimDist, radius) * grab * expansion;
        var x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
        if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
      }
      c.closePath(); c.stroke();
    }
    Lab.labs = Lab.labs || {};
    Lab.labs.bulge = {
      title: 'Softbody Grab',
      hint: 'Adults only, consensual NSFW sandbox, private use. A softbody grab demo — numbers and a drawing, not a mesh edit.',
      enter: function () { draw(); },
      exit: function () {},
      update: function () {},
      onPointerDown: function () { return false; }, // camera keeps the pointer
      buildControls: function (el) {
        if (Lab.ui && Lab.ui.note) Lab.ui.note(el, 'Adults only, consensual NSFW sandbox, private use only. Move the sliders to see the grab shape change. This is a 2D demo — applying it to a real model is a separate step, not done by this demo.');
        if (Lab.ui && Lab.ui.slider) {
          Lab.ui.slider(el, 'Grab radius', 10, 120, 5, radius, function (v) { radius = v; draw(); });
          Lab.ui.slider(el, 'Grab strength', 0, 1, 0.05, grab, function (v) { grab = v; draw(); });
          Lab.ui.slider(el, 'Expansion', 0, 40, 1, expansion, function (v) { expansion = v; draw(); });
        }
        if (typeof document !== 'undefined') { canvasEl = document.createElement('canvas'); canvasEl.width = 320; canvasEl.height = 200; el.appendChild(canvasEl); }
        draw();
      },
      _falloff: falloff
    };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { falloff: falloff };
})();
