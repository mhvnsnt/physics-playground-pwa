/* Physique Lab — Funnel + Rod phone UI, pull-in item 2.
 *
 * Funnel/rod is ALREADY in the repo: physics-playground-pwa lab/lab-funnel.js
 * (SoftFunnel mass-spring + HardCylinder rod, gravity fall + floor bounce
 * -0.4, friction 0.8 when released, aperture ring that dilates with contact,
 * spawn/gravity/rod-radius/rod-softness controls already in buildControls).
 * This file does NOT re-port the React original and does NOT duplicate
 * lab-funnel.js. It is:
 *  (a) a phone-first control panel that calls the EXISTING lab-funnel
 *      functions (spawnRod / spawnBall / P.* parameters / resetFunnel),
 *      including an aperture readout (the ring's current scale, which the
 *      stock panel does not show as a number), and
 *  (b) a headless funnel+rod physics core with the SAME defaults, so the
 *      rod fall / bounce / funnel return-to-rest can be verified in Node
 *      on a machine with no browser, no touchscreen, and no Three.js lab.
 * Honest limit: the Three.js funnel lab itself cannot be run on this
 * Linux VM (no browser binary here), so (b) verifies the physics math,
 * not the rendered Three.js scene. The rendered scene still needs Jay's
 * phone test, in the same order as the gesture demo.
 */
'use strict';
// --- (b) headless core, defaults verbatim from lab/lab-funnel.js ---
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
  // one funnel vertex, displaced from rest, mass-spring to rest pose
  this.vertex = { cur: 1.0, orig: 0.0, vel: 0.0 };
  // HardCylinder rod: y position, velocity, floor at y=0
  this.rod = { y: 3.0, vel: 0.0, radius: this.p.cylinderRadius };
  this.bounces = 0;
}
FunnelRodSim.prototype.step = function (dt) {
  var p = this.p;
  // SoftFunnel: spring force = (rest-current) * stiffness * (1-hyper*0.9) * shield; velocity *= damping
  var force = (this.vertex.orig - this.vertex.cur) * p.stiffness * (1 - p.hyperElasticity * 0.9) * p.structuralShield;
  this.vertex.vel = (this.vertex.vel + force * dt) * p.damping;
  this.vertex.cur += this.vertex.vel * dt;
  // HardCylinder rod: gravity fall, floor bounce -0.4, friction 0.8 on release (here: bounce damped by 0.4, horizontal friction not modelled in 1D)
  this.rod.vel += p.gravity * dt;
  this.rod.y += this.rod.vel * dt;
  if (this.rod.y <= this.rod.radius) {
    this.rod.y = this.rod.radius;
    if (Math.abs(this.rod.vel) > 0.5) this.bounces++;
    this.rod.vel = -this.rod.vel * 0.4; // bounce -0.4 from lab-funnel.js
    if (Math.abs(this.rod.vel) < 0.5) this.rod.vel = 0;
  }
};
// --- (a) phone panel for the EXISTING lab-funnel lab ---
// Call with the lab's own objects: buildFunnelPhonePanel(el, {P, spawnRod, spawnBall, resetFunnel, getApertureScale, toast})
// It creates only buttons/sliders that call those functions; it never
// re-implements the funnel, the rod, or the aperture ring.
function buildFunnelPhonePanel(el, lab) {
  function btn(label, fn) {
    var b = document.createElement('button'); b.type = 'button'; b.textContent = label;
    b.addEventListener('click', fn); el.appendChild(b); return b;
  }
  function slider(label, min, max, step, val, fn) {
    var row = document.createElement('label'); row.textContent = label + ' ';
    var input = document.createElement('input');
    input.type = 'range'; input.min = min; input.max = max; input.step = step; input.value = val;
    input.addEventListener('input', function () { fn(parseFloat(input.value)); });
    row.appendChild(input); el.appendChild(row); return input;
  }
  btn('Spawn rod', function () { lab.spawnRod((Math.random() - 0.5) * 2.5, (Math.random() - 0.5) * 2.5); });
  btn('Spawn soft sphere', function () { lab.spawnBall('soft'); });
  btn('Spawn rigid ball', function () { lab.spawnBall('rigid'); });
  btn('Reset funnel', function () { lab.resetFunnel(); });
  slider('Gravity', -20, 0, 0.2, lab.P.gravity, function (v) { lab.P.gravity = v; });
  slider('Rod radius', 0.12, 0.9, 0.02, lab.P.cylinderRadius, function (v) { lab.P.cylinderRadius = v; });
  slider('Rod softness', 0, 1, 0.05, lab.P.cylinderSoftness, function (v) { lab.P.cylinderSoftness = v; });
  slider('Funnel stiffness', 0.02, 0.6, 0.01, lab.P.stiffness, function (v) { lab.P.stiffness = v; });
  var aperture = document.createElement('p');
  aperture.textContent = 'Aperture: —';
  el.appendChild(aperture);
  // Aperture readout, refreshed by the lab's frame loop calling refresh().
  return { refresh: function () { if (lab.getApertureScale) aperture.textContent = 'Aperture scale: ' + lab.getApertureScale().toFixed(2); } };
}
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { FunnelRodSim: FunnelRodSim, FUNNEL_DEFAULTS: FUNNEL_DEFAULTS, buildFunnelPhonePanel: buildFunnelPhonePanel };
}
