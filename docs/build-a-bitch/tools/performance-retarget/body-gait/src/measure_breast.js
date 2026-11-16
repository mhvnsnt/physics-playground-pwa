// measure_breast.js — Adri's breast anchors measured from her own GLB:
// per-side region = vertices with weight >= 0.25 on lBreast / rBreast.
// Reports: centroid (world + DEF-spine.003-local), carrier weight shares
// in the region, ellipsoid volume (covariance eigen -> semi-axes
// a = sqrt(5 lambda) for a uniform ellipsoid) and mass at the published
// breast density 945 kg/m^3 (Scurr group). Output: breast_measure.json.
'use strict';
const M = require('./math3.js');
const { loadGLB } = require('./glb.js');
const path = require('path');

const G = loadGLB(path.join(__dirname, 'Adri_small.glb'));
const worldMats = new Map();
function updateWorld(n, parentM) {
  const lm = M.mcompose(n.p, n.q, n.s);
  const wm = parentM ? M.mmul(parentM, lm) : lm;
  worldMats.set(n, wm);
  for (const c of n.children) updateWorld(c, wm);
}
updateWorld(G.wrap, null);
const jIdx = {};
G.joints.forEach((j, i) => { jIdx[j.name] = i; });
const wp = (name) => { const m = worldMats.get(G.byName[name]); return [m[12], m[13], m[14]]; };

function region(side) {
  const bI = jIdx[side === 'L' ? 'lBreast' : 'rBreast'];
  const cand = ['lBreast', 'rBreast', 'pectoral.L', 'pectoral.R', 'DEF-spine.001', 'DEF-spine.002',
    'DEF-spine.003', 'DEF-spine.004', 'DEF-spine.005', 'chest', 'DEF-spine'];
  const shares = {}; let totW = 0;
  const pts = [];
  for (const pr of G.prims) {
    for (let v = 0; v < pr.pos.length / 3; v++) {
      let bw = 0; const wBy = {};
      for (let k = 0; k < 4; k++) {
        const j = pr.joints[v * 4 + k], w = pr.wgt[v * 4 + k];
        if (w === 0) continue;
        const nm = G.joints[j].name;
        if (j === bI) bw += w;
        if (cand.includes(nm)) wBy[nm] = (wBy[nm] || 0) + w;
      }
      if (bw >= 0.25) {
        pts.push([pr.pos[v * 3], pr.pos[v * 3 + 1], pr.pos[v * 3 + 2]]);
        totW += bw;
        for (const nm in wBy) shares[nm] = (shares[nm] || 0) + wBy[nm];
      }
    }
  }
  const n = pts.length;
  const cen = [0, 1, 2].map(c => pts.reduce((s, p) => s + p[c], 0) / n);
  // covariance -> eigen (symmetric 3x3, Jacobi)
  const cov = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  for (const p of pts) {
    const d = [p[0] - cen[0], p[1] - cen[1], p[2] - cen[2]];
    for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) cov[a][b] += d[a] * d[b] / n;
  }
  const A = cov.map(r => r.slice());
  for (let it = 0; it < 60; it++) {
    let p = 0, q = 1, mx = Math.abs(A[0][1]);
    if (Math.abs(A[0][2]) > mx) { p = 0; q = 2; mx = Math.abs(A[0][2]); }
    if (Math.abs(A[1][2]) > mx) { p = 1; q = 2; mx = Math.abs(A[1][2]); }
    if (mx < 1e-14) break;
    const app = A[p][p], aqq = A[q][q], apq = A[p][q];
    const phi = 0.5 * Math.atan2(2 * apq, app - aqq);
    const c = Math.cos(phi), s = Math.sin(phi);
    for (let k = 0; k < 3; k++) {
      const akp = A[k][p], akq = A[k][q];
      A[k][p] = c * akp - s * akq; A[k][q] = s * akp + c * akq;
    }
    for (let k = 0; k < 3; k++) {
      const apk = A[p][k], aqk = A[q][k];
      A[p][k] = c * apk - s * aqk; A[q][k] = s * apk + c * aqk;
    }
  }
  const eig = [A[0][0], A[1][1], A[2][2]].map(v => Math.max(v, 0));
  const semi = eig.map(l => Math.sqrt(5 * l)); // uniform-ellipsoid semi-axes
  const vol = 4 / 3 * Math.PI * semi[0] * semi[1] * semi[2];
  const shareOut = {};
  let sumShares = 0;
  for (const nm in shares) sumShares += shares[nm];
  for (const nm in shares) shareOut[nm] = +(shares[nm] / sumShares).toFixed(3);
  // centroid in DEF-spine.003 local space
  const inv3 = M.minv(worldMats.get(G.byName['DEF-spine.003']));
  const cenLocal3 = M.mpoint(inv3, cen);
  const breastBoneWP = wp(side === 'L' ? 'lBreast' : 'rBreast');
  return {
    side, nVerts: n, centroidWorld: cen.map(v => +v.toFixed(4)),
    centroidSpine003Local: cenLocal3.map(v => +v.toFixed(4)),
    breastBoneWorld: breastBoneWP.map(v => +v.toFixed(4)),
    semiAxesM: semi.map(v => +v.toFixed(4)),
    volumeL: +(vol * 1000).toFixed(3),
    massKg_at_945: +(vol * 945).toFixed(3),
    carrierShares: shareOut,
  };
}

const out = { L: region('L'), R: region('R'), spine003World: wp('DEF-spine.003'), spineWorld: wp('DEF-spine') };
require('fs').writeFileSync(__dirname + '/../breast_measure.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
