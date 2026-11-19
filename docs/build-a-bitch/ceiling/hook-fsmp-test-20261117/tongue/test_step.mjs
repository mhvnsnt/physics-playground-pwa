// Smoke test for tongue_step.js: 2 frames through the real landed modules.
import { readFileSync } from 'node:fs';
import { createTongueStep } from './tongue_step.js';
const W = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue/';
const tet = JSON.parse(readFileSync(W + 'w8w9/adri-tongue-tet.json', 'utf8'));
const mouth = JSON.parse(readFileSync(W + 'w8w9/adri-mouth.json', 'utf8'));
const clip = JSON.parse(readFileSync('/home/hatch/workspace/_hook-fsmp-test-20261117/render_data_hook_r4.json', 'utf8'));
const boneMats = JSON.parse(readFileSync(W + 'bone_matrices.json', 'utf8'));
const step = createTongueStep({ tetData: tet, mouthData: mouth });
const ALLB = ['tongue01','tongue02','tongue03','tongue04','ik_tongue01','ik_tongue02','ik_tongue03','ik_tongue04','lowerJaw','lowerTeeth'];
const rest = boneMats.rest;
const nodeRest = tet.nodes;
const skin = nodeRest.map((p) => {
  const ds = ALLB.map((b, bi) => [bi, Math.hypot(p[0]-rest[b].pBlender[0], p[1]-rest[b].pBlender[1], p[2]-rest[b].pBlender[2])]).sort((a,b)=>a[1]-b[1]);
  const w0 = 1/Math.max(ds[0][1],0.002), w1 = 1/Math.max(ds[1][1],0.002);
  return [[ds[0][0], w0/(w0+w1)], [ds[1][0], w1/(w0+w1)]];
});
function applyMat(R,t,p){return [R[0][0]*p[0]+R[0][1]*p[1]+R[0][2]*p[2]+t[0],R[1][0]*p[0]+R[1][1]*p[1]+R[1][2]*p[2]+t[1],R[2][0]*p[0]+R[2][1]*p[1]+R[2][2]*p[2]+t[2]];}
for (const fno of [208, 228]) {
  const ch = clip.frames[fno].ch;
  const bm = boneMats.frames[String(fno)];
  const seed = new Float32Array(nodeRest.length*3);
  for (let i=0;i<nodeRest.length;i++){
    let x=0,y=0,z=0;
    for (const [bi,w] of skin[i]){ const {R,t}=bm[ALLB[bi]]; const p=applyMat(R,t,nodeRest[i]); x+=w*p[0]; y+=w*p[1]; z+=w*p[2]; }
    seed[i*3]=x; seed[i*3+1]=y; seed[i*3+2]=z;
  }
  const out = step.frame({ ch, seedPositions: seed, jawAngleRad: bm.jawAngleRad, jawDelta: { R: bm.lowerJaw.R, t: bm.lowerJaw.t }, dt: 1/30 });
  let nan=0; for (const v of out.skinned) if (!Number.isFinite(v)) nan++;
  console.log(`f${fno}: skinned ${out.skinned.length/3} verts, non-finite ${nan}, contacts ${out.diagnostics.contacts}, maxPen ${out.diagnostics.maxPenMm.toFixed(2)}mm, clear ${out.diagnostics.minClearBeforeMm.toFixed(2)} -> ${out.diagnostics.minClearAfterMm.toFixed(2)}mm (${out.diagnostics.worstAfter}), tipCorr ${out.diagnostics.tipCorrectionMm.toFixed(2)}mm, volDrift ${out.diagnostics.volDriftVsBindPct.toFixed(1)}%`);
}
console.log('TONGUE_STEP SMOKE OK');
