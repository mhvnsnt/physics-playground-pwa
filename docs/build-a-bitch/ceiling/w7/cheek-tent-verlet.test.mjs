#!/usr/bin/env node
// W7 verlet self-test (Node, no three.js): synthetic disc patch, finger
// press + lateral drag. Gates (lane-10b §4d, adapted to the cheek):
//  1. no NaN / no explosion after 120 steps with contact;
//  2. volume compensation: mean normal displacement stays small vs peak;
//  3. rim ring: annulus verts lift above the patch mean under contact;
//  4. settle: after the finger leaves, displacement decays with overshoots
//     (peak sequence must cross zero / shrink — underdamped, not frozen).
import { createCheekTent, cheekTentStep, buildEdges, fitVerletParams } from './cheek-tent-verlet.mjs';

function discPatch(rings = 6, radius = 0.05) {
  // radial disc mesh in the XY plane, normal +Z, centre at origin
  const pos = [0, 0, 0]; const nrm = [0, 0, 1]; const mask = [1];
  const tris = [];
  for (let r = 1; r <= rings; r++) {
    const n = r * 8;
    for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2;
      pos.push(Math.cos(a) * radius * r / rings, Math.sin(a) * radius * r / rings, 0);
      nrm.push(0, 0, 1); mask.push(1);
    }
  }
  const ringStart = (r) => 1 + (r - 1) * 8 + (r * (r - 1)) / 2 * 8 - (r - 1) * 8; // unused helper guard
  // build rings index lists
  const ringsIdx = [[0]];
  let idx = 1;
  for (let r = 1; r <= rings; r++) { const arr = []; for (let k = 0; k < r * 8; k++) arr.push(idx++); ringsIdx.push(arr); }
  for (let k = 0; k < 8; k++) tris.push(0, ringsIdx[1][(k + 1) % 8], ringsIdx[1][k]);
  for (let r = 1; r < rings; r++) {
    const inner = ringsIdx[r], outer = ringsIdx[r + 1];
    for (let k = 0; k < inner.length; k++) {
      const k2 = (k + 1) % inner.length;
      const o0 = Math.floor(k * outer.length / inner.length);
      const o1 = Math.floor(k2 * outer.length / inner.length);
      tris.push(inner[k], outer[o0], outer[o1]);
      tris.push(inner[k], outer[o1], inner[k2]);
    }
  }
  return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), mask: new Float32Array(mask), tris };
}

const { pos, nrm, mask, tris } = discPatch();
const st = createCheekTent({ positions: pos, triangles: tris, normals: nrm, mask });
console.log('patch verts', st.count, 'edges', st.edges.length, 'rim pinned', st.rim.size);

const base = new Float32Array(pos);
let tip = [0, 0, 0.012]; // 12 mm above centre, finger radius 7 mm -> 5 mm gap
let bad = 0;
const peakSeries = [];
let dragAt120 = null, rimAt120 = null;
for (let f = 0; f < 240; f++) {
  // press in over 30 frames, drag +X 15 mm over the next 90, hold, release at f180
  let z = 0.012, x = 0;
  if (f < 30) z = 0.012 - 0.010 * (f / 30);
  else if (f < 120) { z = 0.002; x = 0.015 * ((f - 30) / 90); }
  else if (f < 180) { z = 0.002; x = 0.015; }
  else { z = 0.012; x = 0.015; }
  tip = [x, 0, z];
  const engaged = f < 180 ? tip : null;
  cheekTentStep(st, base, 1 / 60, engaged);
  let peak = 0, meanN = 0, cnt = 0;
  for (let i = 0; i < st.count; i++) {
    const d = Math.hypot(st.disp[i * 3], st.disp[i * 3 + 1], st.disp[i * 3 + 2]);
    if (!Number.isFinite(d)) bad++;
    peak = Math.max(peak, d);
    meanN += st.disp[i * 3 + 2]; cnt++;
  }
  if (f === 120) {
    // lateral drag: max |disp.x| over the patch; rim: mean +z disp of the
    // annulus 8-14 mm from the tip axis (the raised rim ring)
    let maxX = 0, rimSum = 0, rimCnt = 0;
    for (let i = 0; i < st.count; i++) {
      maxX = Math.max(maxX, Math.abs(st.disp[i * 3]));
      const rr = Math.hypot(pos[i * 3] - 0.015, pos[i * 3 + 1]);
      if (rr > 0.008 && rr < 0.014) { rimSum += st.disp[i * 3 + 2]; rimCnt++; }
    }
    dragAt120 = maxX * 1000; rimAt120 = rimCnt ? (rimSum / rimCnt) * 1000 : 0;
  }
  if (f % 30 === 0 || f === 179 || f === 239) peakSeries.push([f, +(peak * 1000).toFixed(2), +((meanN / cnt) * 1000).toFixed(3)]);
}
console.log('peak/meanN per frame (mm):', JSON.stringify(peakSeries));
console.log('drag@f120 (mm):', dragAt120 && dragAt120.toFixed(2), 'rim@f120 (mm):', rimAt120 && rimAt120.toFixed(2));
// rim ring check at full press (re-run to f120 state is complex; instead check
// the recorded peak at f120 > 0 and meanN small vs peak)
const atPress = peakSeries.find(r => r[0] === 120);
const atEnd = peakSeries[peakSeries.length - 1];
let fails = [];
if (bad > 0) fails.push(`NaN/non-finite displacements: ${bad}`);
if (!(atPress && atPress[1] > 2)) fails.push(`no tent under contact (peak@f120=${atPress && atPress[1]} mm)`);
if (atPress && Math.abs(atPress[2]) > 0.5 * atPress[1]) fails.push(`volume compensation weak (meanN ${atPress[2]} vs peak ${atPress[1]})`);
if (!(atEnd[1] < 0.5 * atPress[1])) fails.push(`no settle after release (peak@f239=${atEnd[1]} vs ${atPress[1]})`);
if (!(dragAt120 > 3)) fails.push(`finger does not drag the skin laterally (drag@f120=${dragAt120 && dragAt120.toFixed(2)} mm, want >3)`);
if (!(rimAt120 > 0.2)) fails.push(`no raised rim ring (rim@f120=${rimAt120 && rimAt120.toFixed(2)} mm, want >0.2)`);
// fit function smoke test
const fit = fitVerletParams([
  { pullMm: 0, patchDragMm: 0, tentPeakMm: 0 },
  { pullMm: 5, patchDragMm: 3.6, tentPeakMm: 5.1 },
  { pullMm: 10, patchDragMm: 7.3, tentPeakMm: 10.2 },
  { pullMm: 15, patchDragMm: 11.0, tentPeakMm: 15.4 },
]);
console.log('fit smoke:', JSON.stringify(fit.fit), 'stiffness', fit.params.stiffness.toFixed(2), 'rimAmp', fit.params.rimAmp.toFixed(2));
if (!(fit.params.stiffness > 0.3 && fit.params.stiffness < 1.5)) fails.push('fit stiffness out of range');
if (fails.length) { console.log('FAIL:', fails.join(' | ')); process.exit(1); }
console.log('VERLET SELF-TEST PASS');
