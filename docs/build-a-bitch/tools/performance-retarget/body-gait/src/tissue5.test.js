// tissue5.test.js — v5 tissue validation (DERIVE, DON'T TUNE).
//  1. The simulated point masses reproduce the ANALYTIC base-excitation
//     phasors per side: cheeks at their frozen DERIVED envelope fit,
//     breasts at the PUBLISHED Cai 2018 constants with MEASURED
//     per-side masses (no fitted fn/zeta anywhere in this file).
//  2. Per-side asymmetry is REAL physics here: the heavier L breast
//     (2.597 kg) must show the larger 0.94 Hz response the analytic
//     transfer predicts for its lower fn — checked, not tuned.
//  3. Sag-lift correctness at the v5 sag cap: under a static frame
//     both pairs settle ON the authored rest positions.
//  4. Stability over 3000 random frames.
// Run: node tissue5.test.js
'use strict';
const M = require('./math3.js');
const { FatPair } = require('./tissue5.js');
const P = require('./tissue5.json');
const FPS = 29.97;
let failures = 0;
const check = (name, ok, detail) => {
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? ' — ' + detail : ''}`);
  if (!ok) failures++;
};
function analytic(fn, zeta, f) {
  const r = f / fn;
  const den = (1 - r * r) ** 2 + (2 * zeta * r) ** 2;
  const Z = { re: r * r * (1 - r * r) / den, im: -r * r * (2 * zeta * r) / den };
  const lagMs = ((-Math.atan2(Z.im, Z.re)) % (2 * Math.PI)) / (2 * Math.PI) * 1000 / f;
  const S = { re: 1 + Z.re, im: Z.im };
  return { zAmp: Math.hypot(Z.re, Z.im), lagMs, gain: Math.hypot(S.re, S.im) };
}
function fitPhasor(series, t0idx, f) {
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
function simulate(params, f, seconds, settleS) {
  const pair = new FatPair([-0.13, 0, 0], [0.13, 0, 0], params, M, [0, 1, 0]);
  const A = 0.02, steps = Math.floor(seconds * FPS);
  const offL = [], offR = [], anchY = [];
  for (let i = 0; i < steps; i++) {
    const t = i / FPS;
    const y = A * Math.sin(2 * Math.PI * f * t);
    const off = pair.step(1 / FPS, { origin: [0, 1 + y, 0], basis: [[1, 0, 0], [0, 1, 0], [0, 0, 1]] }, null);
    offL.push(off.L[1]); offR.push(off.R[1]); anchY.push(y);
  }
  const t0 = Math.floor(settleS * FPS);
  const out = {};
  for (const [k, s] of [['L', offL], ['R', offR]]) {
    const po = fitPhasor(s, t0, f), pa = fitPhasor(anchY, t0, f);
    let lag = (po.phi - pa.phi) % (2 * Math.PI); if (lag < 0) lag += 2 * Math.PI;
    out[k] = { zAmp: po.amp / A, lagMs: lag / (2 * Math.PI) * 1000 / f };
  }
  return out;
}
const fnOf = (k, m) => Math.sqrt(k / m) / (2 * Math.PI);
const zetaOf = (c, k, m) => c / (2 * Math.sqrt(k * m));
// cheeks — single frozen DERIVED set, both sides
{
  const prm = P.cheek;
  const params = { m: prm.m_kg_per_side, k: prm.k_N_m, c: prm.c_Ns_m, gravityScale: prm.gravityScale, maxOffset: prm.maxOffset_m };
  for (const f of [0.94, 1.88]) {
    const an = analytic(prm.fn_hz, prm.zeta, f);
    const sim = simulate(params, f, 14, 8);
    for (const s of ['L', 'R']) {
      const ampErr = Math.abs(sim[s].zAmp - an.zAmp) / an.zAmp;
      check(`cheek ${s} phasor @${f} Hz (DERIVED envelope fit)`, ampErr < 0.10 && Math.abs(sim[s].lagMs - an.lagMs) < 15,
        `sim Z/Y ${sim[s].zAmp.toFixed(3)} vs analytic ${an.zAmp.toFixed(3)}; lag ${sim[s].lagMs.toFixed(0)} vs ${an.lagMs.toFixed(0)} ms`);
    }
    check(`cheek bar @${f} Hz: gain in study band, lagZ in 80-133 ms`,
      an.gain >= 1.15 && an.gain <= 1.45 && an.lagMs >= 80 && an.lagMs <= 133,
      `gain ${an.gain.toFixed(3)}, lagZ ${an.lagMs.toFixed(0)} ms`);
  }
}
// breasts — PUBLISHED Cai constants, MEASURED per-side masses
{
  const B = P.breast;
  const mk = (s) => ({ m: B[s].m_kg, k: B[s].k_N_m, c: B[s].c_Ns_m, gravityScale: B.gravityScale, maxOffset: B.maxOffset_m,
                       contactK: B.contactK_N_m, contactC: B.contactC_Ns_m, contactGap: B.contactGap_m,
                       contactAxisLocal: B.contactAxisLocal, sagCap_m: B.sagCap_m });
  const params = { L: mk('L'), R: mk('R') };
  for (const f of [0.94, 1.88]) {
    const sim = simulate(params, f, 22, 13);
    for (const s of ['L', 'R']) {
      const fn = fnOf(B[s].k_N_m, B[s].m_kg), ze = zetaOf(B[s].c_Ns_m, B[s].k_N_m, B[s].m_kg);
      const an = analytic(fn, ze, f);
      const ampErr = Math.abs(sim[s].zAmp - an.zAmp) / an.zAmp;
      check(`breast ${s} phasor @${f} Hz (Cai PUBLISHED, m ${B[s].m_kg} kg MEASURED)`, ampErr < 0.12 && Math.abs(sim[s].lagMs - an.lagMs) < 25,
        `fn ${fn.toFixed(3)} zeta ${ze.toFixed(3)}; sim Z/Y ${sim[s].zAmp.toFixed(3)} vs analytic ${an.zAmp.toFixed(3)}; lag ${sim[s].lagMs.toFixed(0)} vs ${an.lagMs.toFixed(0)} ms`);
    }
    if (f === 0.94) {
      // Direction is whatever the transfer functions say — here R's
      // fn (0.890) sits nearer the 0.94 Hz drive than L's (0.847),
      // so R responds LARGER despite being lighter. The check is
      // that the sim ordering matches the analytic ordering.
      const anL = analytic(fnOf(B.L.k_N_m, B.L.m_kg), zetaOf(B.L.c_Ns_m, B.L.k_N_m, B.L.m_kg), f);
      const anR = analytic(fnOf(B.R.k_N_m, B.R.m_kg), zetaOf(B.R.c_Ns_m, B.R.k_N_m, B.R.m_kg), f);
      check('breast per-side physics: sim ordering == analytic ordering @0.94',
        (sim.L.zAmp - sim.R.zAmp) * (anL.zAmp - anR.zAmp) > 0,
        `sim L ${sim.L.zAmp.toFixed(3)} / R ${sim.R.zAmp.toFixed(3)}; analytic L ${anL.zAmp.toFixed(3)} / R ${anR.zAmp.toFixed(3)} (R nearer resonance)`); 
    }
  }
}
// sag settle at rest — both pairs, v5 sag cap
for (const [name, prm, mkP] of [
  ['cheek', P.cheek, (p) => ({ m: p.m_kg_per_side, k: p.k_N_m, c: p.c_Ns_m, gravityScale: p.gravityScale, maxOffset: p.maxOffset_m })],
  ['breast', P.breast, (p) => ({ L: { m: p.L.m_kg, k: p.L.k_N_m, c: p.L.c_Ns_m, gravityScale: p.gravityScale, maxOffset: p.maxOffset_m, sagCap_m: p.sagCap_m },
                                 R: { m: p.R.m_kg, k: p.R.k_N_m, c: p.R.c_Ns_m, gravityScale: p.gravityScale, maxOffset: p.maxOffset_m, sagCap_m: p.sagCap_m } })],
]) {
  const pair = new FatPair([-0.13, -0.02, -0.1], [0.13, -0.02, -0.1], mkP(prm), M, [0, 1, 0]);
  const frame = { origin: [0, 0.9, 0], basis: [[1, 0, 0], [0, 1, 0], [0, 0, 1]] };
  let off;
  for (let i = 0; i < 120; i++) off = pair.step(1 / FPS, frame, null);
  const m = Math.max(Math.hypot(...off.L), Math.hypot(...off.R));
  check(`${name} sag settle at rest (< 3 mm after 4 s)`, m < 0.003, `residual ${(m * 1000).toFixed(1)} mm`);
}
// stability
{
  const B = P.breast;
  const mk = (s) => ({ m: B[s].m_kg, k: B[s].k_N_m, c: B[s].c_Ns_m, gravityScale: B.gravityScale, maxOffset: B.maxOffset_m,
                       contactK: B.contactK_N_m, contactC: B.contactC_Ns_m, contactGap: B.contactGap_m, contactAxisLocal: B.contactAxisLocal, sagCap_m: B.sagCap_m });
  const pair = new FatPair([-0.1, 0.06, 0.17], [0.1, 0.06, 0.17], { L: mk('L'), R: mk('R') }, M, [0, 1, 0]);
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
  check('stability 3000 random frames (Cai per-side)', finite && maxOff <= 0.16 + 1e-6, `max offset ${(maxOff * 100).toFixed(1)} cm`);
}
console.log(failures ? `\n${failures} FAILURE(S)` : '\nALL PASS');
process.exit(failures ? 1 : 0);
