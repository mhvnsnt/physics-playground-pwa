// tissue5.js — v5 soft-tissue secondary dynamics: TRUE point masses.
// Engine identical to tissue3.js (same integrator, same substep
// anchor interpolation) with ONE extension: FatPair accepts per-side
// parameter sets + a cohesion override (see FatPair doc). tissue3.js
// is kept untouched so the v3/v4 test suites stay green as shipped.
//
// Replaces the v2 port's VRM-style spring tips (tissue.js) as the render
// driver. Why (frequency-domain diagnosis in bode_v2.js, run on the
// actual ported code): the v2 step is an exponential pull (rate
// k = 1.633/s, tau ~ 612 ms) + per-substep velocity drag + a rigid-link
// projection. It has NO resonance anywhere in 0.3-3 Hz — vertical gain
// falls monotonically 0.72 -> 0.21 — and the secondary offset at the
// 0.94 Hz gait drive lags the driver by ~438 ms (the band test's 433 ms
// differential measurement, reproduced to 5 ms). The v2 "jiggle" is a
// low-pass failure-to-follow, not an oscillation; its printed
// frequencyHz (sqrt(k/m)/2pi = 0.095 Hz) never acts inside the step.
//
// This module implements the physical object those parameters claim to
// describe: a point mass m on a spring (k N/m) with a viscous damper
// (c N s/m), integrated in WORLD space, semi-implicit Euler, 240 Hz:
//     a = (-k (p - anchor) - c (v - anchorVel)) / m + g * gravityScale
//     v += a h ;  p += v h
// Anchors ride body frames (pelvis frame for cheeks, chest frame for
// breasts). Each anchor is LIFTED along the body-up direction by the
// full static sag deflection sag = m g gravityScale / k (0.20 m safety
// cap), so at rest orientation the mass settles exactly on the authored
// rest position: the model's rest shape is already the gravity-settled
// shape, and the sag term models load CHANGE, not a constant droop.
// Per-axis transfer function under base excitation (the fitting model):
//     Z/Y = -r^2 / ((1 - r^2) + 2 i zeta r),   r = f / f_n,
//     f_n = sqrt(k/m) / 2pi,   zeta = c / (2 sqrt(k m))
// — a real resonance, fittable to measured tissue waveforms.
//
// Parameters come from data, per tissue class (params/tissue3.json):
//   cheeks  — (f_n, zeta) FIT to the optical-flow-measured reel
//             waveforms (fit_tissue.py, of_tissue.json); mass from the
//             repo mass law (STAR high-fat profile, as wired in v2):
//             4.605 kg total glutes -> 2.30 kg per cheek point.
//   breasts — anchored to the only published constants (Cai 2018:
//             suspensory k = 73.5 N/m, c = 1.83 N s/m; chest support
//             k = 658 N/m, c = 2.07 as a one-sided compression limit),
//             with Adri's per-breast mass measured from her own GLB
//             geometry (ellipsoid volume x 945 kg/m^3 breast density).
// MASS-MODEL WIRING (follow-on to PR #158): pose5.js builds the
// breast parameter sets by READING Adri's mass-model record via
// tissue_mass_model.js (breast_L/R masses + the Cai springs the
// record attaches); tissue5.json mirrors the record's values and
// tissue5.massmodel.test.js asserts they stay equal. The cheek set
// stays the frozen envelope fit — the mass model asserts no cheek
// carrier for any character (see tissue_mass_model.cheekCarrierStatus).
// One class for every fat anchor: FatPoint/FatPair. Cheeks and breasts
// differ only in parameters, anchor frame and carrier mapping.
'use strict';

const GRAV = [0, -9.81, 0];

class FatPoint {
  /** params: {m, k, c, gravityScale, maxOffset, contactK?, contactC?,
   *  contactGap?}. contactAxisWorld is set by the owner pair per step. */
  constructor(params) {
    this.p = params;
    // Static deflection m g gs / k, FULL value: the anchor is the
    // deep-attachment fiction the surface point hangs from, so rest
    // settle is exact. Capped (params.sagCap_m, default 0.20 m)
    // purely as a runaway guard. V5 note: at Adri's MEASURED breast
    // mass (2.60/2.35 kg) on the PUBLISHED Cai stiffness (73.5 N/m)
    // the true sag is 0.347/0.313 m — above the old cap — so the
    // breast set ships sagCap_m 0.5 (ASSUMPTION, guard only): the
    // full lift keeps the authored rest shape exact and the DYNAMICS
    // stay pure Cai; capping the lift would instead bake a constant
    // 11-15 cm droop into every frame, which is a modelling error,
    // not physics.
    const gs0 = params.gravityScale === undefined ? 1 : params.gravityScale;
    this.sag = Math.min(params.m * 9.81 * gs0 / params.k, params.sagCap_m === undefined ? 0.20 : params.sagCap_m);
    this.pos = null;
    this.vel = [0, 0, 0];
    this.contactAxisWorld = null;
  }
  /** One integration substep. anchorWorld/restWorld: current anchor and
   *  un-lifted rest positions (world). anchorVel: world anchor velocity
   *  (held constant across the render step's substeps by the caller). */
  step(h, anchorWorld, restWorld, anchorVel) {
    const p = this.p;
    if (!this.pos) { this.pos = restWorld.slice(); this.vel = [0, 0, 0]; }
    const rel = [this.pos[0] - anchorWorld[0], this.pos[1] - anchorWorld[1], this.pos[2] - anchorWorld[2]];
    const rv = [this.vel[0] - anchorVel[0], this.vel[1] - anchorVel[1], this.vel[2] - anchorVel[2]];
    let fx = -p.k * rel[0] - p.c * rv[0];
    let fy = -p.k * rel[1] - p.c * rv[1];
    let fz = -p.k * rel[2] - p.c * rv[2];
    if (p.contactK && this.contactAxisWorld) {
      const ax = this.contactAxisWorld;
      const d = rel[0] * ax[0] + rel[1] * ax[1] + rel[2] * ax[2]; // + = into the chest
      const gap = p.contactGap || 0;
      if (d > gap) {
        const va = rv[0] * ax[0] + rv[1] * ax[1] + rv[2] * ax[2];
        const fc = -p.contactK * (d - gap) - (p.contactC || 0) * va;
        fx += fc * ax[0]; fy += fc * ax[1]; fz += fc * ax[2];
      }
    }
    const gs = p.gravityScale === undefined ? 1 : p.gravityScale;
    this.vel[0] += (fx / p.m + GRAV[0] * gs) * h;
    this.vel[1] += (fy / p.m + GRAV[1] * gs) * h;
    this.vel[2] += (fz / p.m + GRAV[2] * gs) * h;
    this.pos[0] += this.vel[0] * h;
    this.pos[1] += this.vel[1] * h;
    this.pos[2] += this.vel[2] * h;
    const ox = this.pos[0] - restWorld[0], oy = this.pos[1] - restWorld[1], oz = this.pos[2] - restWorld[2];
    const ol = Math.hypot(ox, oy, oz), maxO = p.maxOffset || 0.16;
    if (ol > maxO) {
      const s = maxO / ol;
      this.pos = [restWorld[0] + ox * s, restWorld[1] + oy * s, restWorld[2] + oz * s];
    }
    if (!Number.isFinite(this.pos[0] + this.pos[1] + this.pos[2])) {
      this.pos = restWorld.slice(); this.vel = [0, 0, 0];
    }
  }
}

/**
 * A left/right FatPoint pair on one anchor body frame, with the repo's
 * XPBD pair cohesion (stiffness 0.8 — the value the v2 band test
 * verified keeps >= 90% of the L/R differential), applied once per
 * render step after the substeps.
 * frame = {origin:[3], basis:[[3],[3],[3]]} — world origin and the
 * anchor frame's local X/Y/Z axes in world. liftDirLocal: unit body-up
 * in the anchor frame's local coords (sag lift direction).
 */
class FatPair {
  /** V5: params may be a single set (v3/v4 behaviour) or {L, R}
   *  per-side sets, plus an optional pair-level cohesion override
   *  (params.cohesion, default 0.8 = the v2-verified XPBD value).
   *  Per-side sets exist because the v4 delta showed the two cheeks
   *  do NOT share a transfer: the reel's bounce and roll arrive at
   *  the R anchor in anti-phase at 0.94 Hz (anchor-Y amp L 3.06 cm vs
   *  R 1.14 cm on the v4 drive), so one (fn, zeta) cannot be honest
   *  for both sides. Mass stays the measured per-side mass; a per-side
   *  fit moves (fn, zeta) only. */
  constructor(restLocalL, restLocalR, params, M, liftDirLocal) {
    this.M = M;
    this.restLocalL = restLocalL.slice();
    this.restLocalR = restLocalR.slice();
    const pL = params.L || params, pR = params.R || params;
    this.cohesion = params.cohesion === undefined ? 0.8 : params.cohesion;
    this.L = new FatPoint(pL);
    this.R = new FatPoint(pR);
    this.restDist = M.vlen(M.vsub(restLocalL, restLocalR));
    this.substeps = 16; // 29.97 fps * 16 ~ 480 Hz — at 240 Hz the
    // semi-implicit integrator's own phase error at the cheek
    // stiffness (wn = 12.1 rad/s) was ~18 ms; 480 Hz halves it and
    // the cost is trivial (four points).
    this.liftDirLocal = liftDirLocal || [0, 1, 0];
    this.contactAxisLocal = params.contactAxisLocal || null;
    this.prevFrame = null;
  }
  toWorld(frame, local) {
    const M = this.M;
    return M.vadd(frame.origin,
      M.vadd(M.vscale(frame.basis[0], local[0]),
        M.vadd(M.vscale(frame.basis[1], local[1]), M.vscale(frame.basis[2], local[2]))));
  }
  lerpFrame(a, b, alpha) {
    const M = this.M;
    return {
      origin: M.vlerp(a.origin, b.origin, alpha),
      basis: a.basis.map((ax, i) => M.vnorm(M.vlerp(ax, b.basis[i], alpha))),
    };
  }
  /** Advance one render step (dt). impulse: optional {L:[3], R:[3]}
   *  world velocity kicks (foot-plant impulse channel, per side).
   *  Returns {L, R} world offsets from the un-lifted rest positions.
   *
   *  The anchor is INTERPOLATED across the substeps (previous frame ->
   *  this frame). This is load-bearing, not polish: holding the anchor
   *  fixed for the whole render step (zero-order hold) while feeding
   *  the damper a frame-averaged velocity collapses the phase response
   *  — measured on the bench: cheek lag at 0.94 Hz fell from the
   *  analytic 104 ms to 7-25 ms under ZOH, at nearly correct amplitude,
   *  i.e. ZOH silently turns the oscillator quasi-static. With
   *  substep interpolation the same point reproduces the analytic
   *  phasor (tissue3.test.js). */
  step(dt, frame, impulse) {
    const M = this.M;
    if (!this.prevFrame) this.prevFrame = frame;
    const lift = (rest, sag) => M.vadd(rest, M.vscale(this.liftDirLocal, sag));
    const liftL = lift(this.restLocalL, this.L.sag);
    const liftR = lift(this.restLocalR, this.R.sag);
    const anchorL1 = this.toWorld(frame, liftL);
    const anchorR1 = this.toWorld(frame, liftR);
    const anchorL0 = this.toWorld(this.prevFrame, liftL);
    const anchorR0 = this.toWorld(this.prevFrame, liftR);
    const velL = M.vscale(M.vsub(anchorL1, anchorL0), 1 / dt);
    const velR = M.vscale(M.vsub(anchorR1, anchorR0), 1 / dt);
    const restL = this.toWorld(frame, this.restLocalL);
    const restR = this.toWorld(frame, this.restLocalR);
    if (this.contactAxisLocal) {
      const ax = M.vnorm(this.toWorld({ origin: [0, 0, 0], basis: frame.basis }, this.contactAxisLocal));
      this.L.contactAxisWorld = ax; this.R.contactAxisWorld = ax;
    }
    if (impulse) {
      if (impulse.L) this.L.vel = M.vadd(this.L.vel, impulse.L);
      if (impulse.R) this.R.vel = M.vadd(this.R.vel, impulse.R);
    }
    const h = dt / this.substeps;
    for (let s = 0; s < this.substeps; s++) {
      const fs = this.lerpFrame(this.prevFrame, frame, (s + 1) / this.substeps);
      this.L.step(h, this.toWorld(fs, liftL), this.toWorld(fs, this.restLocalL), velL);
      this.R.step(h, this.toWorld(fs, liftR), this.toWorld(fs, this.restLocalR), velR);
    }
    this.prevFrame = { origin: frame.origin.slice(), basis: frame.basis.map(b => b.slice()) };
    // XPBD pair cohesion (position level, split equally, k = 0.8)
    const d = M.vsub(this.R.pos, this.L.pos);
    const dist = M.vlen(d);
    if (dist > 1e-9) {
      const diff = (dist - this.restDist) / dist * 0.5 * this.cohesion;
      this.L.pos = M.vadd(this.L.pos, M.vscale(d, diff));
      this.R.pos = M.vsub(this.R.pos, M.vscale(d, diff));
    }
    return { L: M.vsub(this.L.pos, restL), R: M.vsub(this.R.pos, restR) };
  }
}

module.exports = { FatPoint, FatPair };
