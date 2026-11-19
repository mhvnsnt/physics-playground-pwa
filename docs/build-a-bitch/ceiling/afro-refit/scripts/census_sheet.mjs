// V4 DIAGNOSIS step 1b: what IS the 2,413-vert sheet? Extent,
// location, planarity at bind; and which tubes own the wide tris.
import { readFileSync } from 'node:fs';
const W = '/home/hatch/workspace/_afro-refit-20261110/work';
const buf = readFileSync(W + '/megami-hair-angel-afro-REFIT-FINAL.glb');
const jsonLen = buf.readUInt32LE(12);
const g = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
const binOff = 20 + jsonLen + 8;
const prim = g.meshes[0].primitives[1];
const accP = g.accessors[prim.attributes.POSITION];
const bvP = g.bufferViews[accP.bufferView];
const stride = bvP.byteStride && bvP.byteStride !== 12 ? bvP.byteStride : 12;
const baseP = (bvP.byteOffset || 0) + (accP.byteOffset || 0);
const N = accP.count;
const pos = new Float32Array(N * 3);
for (let v = 0; v < N; v++) for (let c = 0; c < 3; c++) pos[v * 3 + c] = buf.readFloatLE(binOff + baseP + v * stride + c * 4);
const TUBE_END = 6300 * 161, SHEET_N = N - TUBE_END;
const delta = [0, -0.1491, 0.001];
// sheet bbox in bake frame
let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9], cen = [0, 0, 0];
for (let v = TUBE_END; v < N; v++) for (let c = 0; c < 3; c++) {
  const val = pos[v * 3 + c] + delta[c];
  if (val < mn[c]) mn[c] = val; if (val > mx[c]) mx[c] = val; cen[c] += val;
}
cen = cen.map(s => s / SHEET_N);
console.log('sheet verts:', SHEET_N);
console.log('sheet bbox bake-frame min:', mn.map(v => +v.toFixed(3)), 'max:', mx.map(v => +v.toFixed(3)));
console.log('sheet extent mm:', mn.map((v, c) => +((mx[c] - v) * 1000).toFixed(0)));
console.log('sheet centroid bake-frame:', cen.map(v => +v.toFixed(3)));
// sheet normal spread: sample vert normals via neighbouring sheet verts is
// overkill; instead report z-thickness vs x/y spread = flat-card signature.
// tube ownership of wide tris (from census file)
const census = JSON.parse(readFileSync(W + '/blade-census.json', 'utf8'));
const tubes = {};
for (const w of census.wide) {
  for (const v of [w.a, w.b, w.c]) {
    const t = Math.floor(v / 161);
    tubes[t] = (tubes[t] || 0) + 1;
  }
}
const tubeList = Object.entries(tubes).sort((a, b) => b[1] - a[1]);
console.log('wide tris touch', tubeList.length, 'distinct tubes; top:', tubeList.slice(0, 12).map(([t, n]) => `tube ${t} (verts ${t * 161}-${t * 161 + 160}) x${n}`).join(' | '));
// bind positions of the worst tube's verts (tube of the worst tri)
const wt = Math.floor(census.worst.a / 161);
let tmn = [1e9, 1e9, 1e9], tmx = [-1e9, -1e9, -1e9];
for (let v = wt * 161; v < wt * 161 + 161; v++) for (let c = 0; c < 3; c++) {
  const val = pos[v * 3 + c] + delta[c];
  if (val < tmn[c]) tmn[c] = val; if (val > tmx[c]) tmx[c] = val;
}
console.log(`worst tri's tube ${wt} bbox bake-frame:`, tmn.map(v => +v.toFixed(3)), '->', tmx.map(v => +v.toFixed(3)));
