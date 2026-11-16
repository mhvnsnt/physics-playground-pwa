// tissue3.test.js — v3 tissue validation.
//  1. The simulated point-mass reproduces the ANALYTIC base-excitation
//     phasors (the fit model) at the gait frequencies, for both the
//     fitted cheek parameters and the Cai-anchored breast parameters.
//  2. Sag-lift correctness: under a static frame the points settle ON
//     the authored rest positions (offset -> 0).
//  3. Stability: 3000 frames of random anchor motion keep offsets
//     finite and bounded.
// Run: node tissue3.test.js
'use strict';
const M = require('./math3.js');
const { FatPair } = require('./tissue3.js');
const P = require('./tissue3.json');
const FPS = 29.97;
let failures = 0;
const check = (name, ok, detail) => {
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? ' — ' + detail : ''}`);
  if (!ok) failures++;
};

function analytic(fn, zeta, f) {
  const r = f / fn;
  const Z = { re: r * r * (1 - r * r) / ((1 - r * r) ** 2 + (2 * zeta * r) ** 2),
              im: -r * r * (2 * zeta * r) / ((1 - r * r) ** 2 + (2 * zeta * r) ** 2) };
  const amp = Math.hypot(Z.re, Z.im);
  const lagMs = ((-Math.atan2(Z.im, Z.re)) % (2 * Math.PI)) / (2 * Math.PI) * 1000 / f;
  const S = { re: 1 + Z.re, im: Z.im };
  return { zAmp: amp, lagMs, gain: Math.hypot(S.re, S.im) };
}
function fitPhasor(series, t0idx, f) {
  // least squares on [cos, sin, 1] — the constant term matters: the
  // record window is not an integer number of cycles and the offset
  // series carry the sag DC (same leak fixed in bode_v2.js).
  const w = 2 * Math.PI * f;
  let cc = 0, ss = 0, cs = 0, c1 = 0, s1 = 0, xc = 0, xs = 0, x1 = 0, n = 0;
  for (let i = t0idx; i < series.length; i++) {
    const t = i / FPS, c = Math.cos(w * t), s = Math.sin(w * t), x = series[i];
    cc += c * c; ss += s * s; cs += c * s; c1 += c; s1 += s; xc += x * c; xs += x * s; x1 += x; n++;
  }
  const A = [[cc, cs, c1], [cs, ss, s1], [c1, s1, n]], bv = [xc, xs, x1];
  const det = A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]);
  const rep = (col) => {
    const Mx = A.map((row, r) => row.map((v, c) => c === col ? bv[r] : v));
    return (Mx[0][0] * (Mx[1][1] * Mx[2][2] - Mx[1][2] * Mx[2][1]) - Mx[0][1] * (Mx[1][0] * Mx[2][2] - Mx[1][2] * Mx[2][0]) + Mx[0][2] * (Mx[1][0] * Mx[2][1] - Mx[1][1] * Mx[2][0])) / det;
  };
  const a = rep(0), b = rep(1);
  return { amp: Math.hypot(a, b), phi: Math.atan2(b, a) };
}
function simulate(params, f, seconds = 14) {
  const pair = new FatPair([-0.13, 0, 0], [0.13, 0, 0], params, M, [0, 1, 0]);
  const A = 0.02, steps = Math.floor(seconds * FPS);
  const offY = [], anchY = [];
  for (let i = 0; i < steps; i++) {
    const t = i / FPS;
    const y = A * Math.sin(2 * Math.PI * f * t);
    const frame = { origin: [0, 1 + y, 0], basis: [[1, 0, 0], [0, 1, 0], [0, 0, 1]] };
    const off = pair.step(1 / FPS, frame, null);
    offY.push(off.L[1]); anchY.push(y);
  }
  const t0 = Math.floor(8 * FPS);
  const po = fitPhasor(offY, t0, f), pa = fitPhasor(anchY, t0, f);
  let lag = (po.phi - pa.phi) % (2 * Math.PI); if (lag < 0) lag += 2 * Math.PI;
  return { zAmp: po.amp / A, lagMs: lag / (2 * Math.PI) * 1000 / f };
}

for (const [name, prm, fnKey] of [['cheek', P.cheek, 'fn_hz'], ['breast', P.breast, 'fn_hz']]) {
  const params = { m: prm.m_kg_per_side, k: prm.k_N_m, c: prm.c_Ns_m, gravityScale: prm.gravityScale, maxOffset: prm.maxOffset_m,
                   contactK: prm.contactK_N_m, contactC: prm.contactC_Ns_m, contactGap: prm.contactGap_m, contactAxisLocal: prm.contactAxisLocal };
  for (const f of [0.94, 1.88]) {
    const an = analytic(prm[fnKey], prm.zeta, f);
    const sim = simulate(params, f);
    const ampErr = Math.abs(sim.zAmp - an.zAmp) / an.zAmp;
    const lagErr = Math.abs(sim.lagMs - an.lagMs);
    check(`${name} phasor @${f} Hz`, ampErr < 0.10 && lagErr < 15,
      `sim Z/Y ${sim.zAmp.toFixed(3)} vs analytic ${an.zAmp.toFixed(3)} (err ${(ampErr * 100).toFixed(1)}%); lag sim ${sim.lagMs.toFixed(0)} ms vs analytic ${an.lagMs.toFixed(0)} ms`);
    if (name === 'cheek') {
      check(`${name} bar @${f} Hz: gain in study band, lagZ in 80-133 ms`,
        an.gain >= 1.15 && an.gain <= 1.45 && an.lagMs >= 80 && an.lagMs <= 133,
        `gain ${an.gain.toFixed(3)}, lagZ ${an.lagMs.toFixed(0)} ms`);
    }
  }
}

// sag settle: static frame, offsets -> ~0
{
  const prm = P.cheek;
  const pair = new FatPair([-0.13, -0.02, -0.1], [0.13, -0.02, -0.1],
    { m: prm.m_kg_per_side, k: prm.k_N_m, c: prm.c_Ns_m, gravityScale: prm.gravityScale, maxOffset: prm.maxOffset_m }, M, [0, 1, 0]);
  const frame = { origin: [0, 0.9, 0], basis: [[1, 0, 0], [0, 1, 0], [0, 0, 1]] };
  let off;
  for (let i = 0; i < 120; i++) off = pair.step(1 / FPS, frame, null);
  const m = Math.max(Math.hypot(...off.L), Math.hypot(...off.R));
  check('sag settle at rest (< 3 mm after 4 s)', m < 0.003, `residual offset ${(m * 1000).toFixed(1)} mm`);
}
// stability: random anchor walk
{
  const prm = P.breast;
  const pair = new FatPair([-0.1, 0.06, 0.17], [0.1, 0.06, 0.17],
    { m: prm.m_kg_per_side, k: prm.k_N_m, c: prm.c_Ns_m, gravityScale: prm.gravityScale, maxOffset: prm.maxOffset_m,
      contactK: prm.contactK_N_m, contactC: prm.contactC_Ns_m, contactGap: prm.contactGap_m, contactAxisLocal: prm.contactAxisLocal }, M, [0, 1, 0]);
  let o = [0, 0.9, 0], maxOff = 0, finite = true;
  let seed = 42; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff - 0.5;
  for (let i = 0; i < 3000; i++) {
    o = [o[0] + rnd() * 0.01, 0.9 + rnd() * 0.01, o[2] + rnd() * 0.01];
    const off = pair.step(1 / FPS, { origin: o, basis: [[1, 0, 0], [0, 1, 0], [0, 0, 1]] }, null);
    for (const s of ['L', 'R']) {
      const v = Math.hypot(...off[s]);
      if (!Number.isFinite(v)) finite = false;
      maxOff = Math.max(maxOff, v);
    }
  }
  check('stability 3000 random frames', finite && maxOff <= 0.16 + 1e-6, `max offset ${(maxOff * 100).toFixed(1)} cm`);
}
console.log(failures ? `\n${failures} FAILURE(S)` : '\nALL PASS');
process.exit(failures ? 1 : 0);
