// Rig inspection for Adri_small.glb: joint rest positions, model bounds,
// cheek-vertex weight centroids (which bones carry the glute surface).
'use strict';
const path = require('path');
const M = require('./math3.js');
const { loadGLB } = require('./glb.js');
const G = loadGLB(path.join(__dirname, 'Adri_small.glb'));

function worldMats() {
  const map = new Map();
  (function upd(n, pm) {
    const lm = M.mcompose(n.p, n.q, n.s);
    const wm = pm ? M.mmul(pm, lm) : lm;
    map.set(n, wm);
    n.children.forEach(c => upd(c, wm));
  })(G.wrap, null);
  return map;
}
const WM = worldMats();
const wp = n => { const m = WM.get(n); return [m[12], m[13], m[14]]; };

const want = ['DEF-spine', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003', 'DEF-spine.004',
  'DEF-spine.005', 'DEF-spine.006', 'DEF-spine.007', 'torso',
  'DEF-thigh.L', 'DEF-thigh.R', 'DEF-shin.L', 'DEF-shin.R', 'DEF-foot.L', 'DEF-foot.R',
  'DEF-toe.L', 'DEF-toe.R', 'DEF-upper_arm.L', 'DEF-upper_arm.R', 'DEF-forearm.L', 'DEF-forearm.R',
  'DEF-hand.L', 'DEF-hand.R', 'DEF-shoulder.L', 'DEF-shoulder.R', 'DEF-pelvis.L', 'DEF-pelvis.R'];
console.log('== joints ==');
for (const name of want) {
  const b = G.byName[name];
  console.log(name.padEnd(18), b ? wp(b).map(v => v.toFixed(3)).join(' ') : 'MISSING');
}
console.log('total joints:', G.joints.length, 'nodes:', G.nodes.length);

// model bounds at rest (skinning at rest = bind pose positions)
let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
for (const pr of G.prims) {
  for (let v = 0; v < pr.pos.length / 3; v++) {
    for (let a = 0; a < 3; a++) {
      const val = pr.pos[v * 3 + a];
      if (val < mn[a]) mn[a] = val; if (val > mx[a]) mx[a] = val;
    }
  }
}
console.log('bind bounds min', mn.map(v => v.toFixed(3)).join(' '), 'max', mx.map(v => v.toFixed(3)).join(' '));

// joint index by name
const jIdx = {};
G.joints.forEach((j, i) => { jIdx[j.name] = i; });
const spineI = jIdx['DEF-spine'], thLi = jIdx['DEF-thigh.L'], thRi = jIdx['DEF-thigh.R'];
const twLi = jIdx['DEF-thigh.L.001'], twRi = jIdx['DEF-thigh.R.001'];
console.log('joint idx spine/thighL/thighR/twistL/twistR:', spineI, thLi, thRi, twLi, twRi);

// cheek centroids: verts behind pelvis (z < hipZ), in pelvis height band,
// weighted by (spine+thigh+pelvis) influence; split by x sign.
const hipC = wp(G.byName['DEF-spine']);
for (const side of ['L', 'R']) {
  const thI = side === 'L' ? thLi : thRi, twI = side === 'L' ? twLi : twRi;
  let sw = 0, cx = 0, cy = 0, cz = 0, wSpine = 0, wThigh = 0, wTwist = 0, wOther = 0, n = 0;
  for (const pr of G.prims) {
    const jIs16 = pr.joints.BYTES_PER_ELEMENT === 2;
    for (let v = 0; v < pr.pos.length / 3; v++) {
      const x = pr.pos[v * 3], y = pr.pos[v * 3 + 1], z = pr.pos[v * 3 + 2];
      if (Math.abs(y - hipC[1]) > 0.16 || z > hipC[2] - 0.02) continue;
      if (side === 'L' ? x < 0.01 : x > -0.01) continue;
      let ws = 0, wt = 0, ww = 0, wo = 0;
      for (let k = 0; k < 4; k++) {
        const j = pr.joints[v * 4 + k], w = pr.wgt[v * 4 + k];
        if (j === spineI) ws += w; else if (j === thI) wt += w; else if (j === twI) ww += w; else wo += w;
      }
      const tot = ws + wt + ww;
      if (tot < 0.35) continue;
      const wsum = ws + wt + ww + wo;
      sw += wsum; cx += x * wsum; cy += y * wsum; cz += z * wsum;
      wSpine += ws; wThigh += wt; wTwist += ww; wOther += wo; n++;
    }
  }
  console.log(`cheek ${side}: verts ${n} centroid`, [cx / sw, cy / sw, cz / sw].map(v => v.toFixed(3)).join(' '),
    'shares spine', (wSpine / sw).toFixed(3), 'thigh', (wThigh / sw).toFixed(3), 'twist', (wTwist / sw).toFixed(3), 'other', (wOther / sw).toFixed(3));
}
