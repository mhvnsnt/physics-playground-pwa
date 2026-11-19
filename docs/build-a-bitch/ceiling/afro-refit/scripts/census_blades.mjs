// V4 DIAGNOSIS step 1: census of wide triangles in the REFIT-FINAL
// mass prim at BIND. Which rendered tris are the "blades"? Where do
// they live (bake-frame anatomy), and which vert ranges do they
// touch (tube ranges vs the 2,413-vert sheet)?
import { readFileSync, writeFileSync } from 'node:fs';
const W = '/home/hatch/workspace/_afro-refit-20261110/work';
const buf = readFileSync(W + '/megami-hair-angel-afro-REFIT-FINAL.glb');
const jsonLen = buf.readUInt32LE(12);
const g = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
const binOff = 20 + jsonLen + 8;
const prim = g.meshes[0].primitives[1];
console.log('mass prim material:', g.materials[prim.material].name, 'mode:', prim.mode);
const accP = g.accessors[prim.attributes.POSITION];
const bvP = g.bufferViews[accP.bufferView];
const stride = bvP.byteStride && bvP.byteStride !== 12 ? bvP.byteStride : 12;
const baseP = (bvP.byteOffset || 0) + (accP.byteOffset || 0);
const N = accP.count;
const pos = new Float32Array(N * 3);
for (let v = 0; v < N; v++) for (let c = 0; c < 3; c++) pos[v * 3 + c] = buf.readFloatLE(binOff + baseP + v * stride + c * 4);
const accI = g.accessors[prim.indices];
const bvI = g.bufferViews[accI.bufferView];
const baseI = (bvI.byteOffset || 0) + (accI.byteOffset || 0);
const NT = accI.count / 3;
const idx = new Uint32Array(NT * 3);
const readIdx = accI.componentType === 5125
  ? (i) => buf.readUInt32LE(binOff + baseI + i * 4)
  : (i) => buf.readUInt16LE(binOff + baseI + i * 2);
for (let i = 0; i < NT * 3; i++) idx[i] = readIdx(i);
console.log(`verts ${N}, tris ${NT}, index type ${accI.componentType}`);
// tube/sheet split hypothesis: 6300 tubes x 161 verts = 1,014,300,
// sheet = remaining 2,413 verts at the END of the buffer.
const TUBE_END = 6300 * 161;
console.log('tube-end hypothesis boundary:', TUBE_END, 'sheet verts:', N - TUBE_END);
const delta = [0, -0.1491, 0.001]; // local -> bake/SDF frame
const HC = [0, 1.4802 + 0.055, -0.0025 + 0.0033];
function region(x, y, z) {
  const dHead = Math.hypot(x - HC[0], y - HC[1], z - HC[2]);
  const rAxis = Math.hypot(x, z + 0.012);
  if (dHead < 0.135) return 'HEAD';
  if (y >= 1.375 && rAxis < 0.088) return 'NECK';
  if (y >= 1.355 && Math.abs(x) >= 0.088) return x < 0 ? 'SHOULDER-L' : 'SHOULDER-R';
  if (y >= 1.185) return z >= -0.012 ? 'CHEST' : 'BACK';
  return 'LOWER-TORSO';
}
const dist = (a, b) => Math.hypot(pos[a * 3] - pos[b * 3], pos[a * 3 + 1] - pos[b * 3 + 1], pos[a * 3 + 2] - pos[b * 3 + 2]);
const buckets = { e20: 0, e50: 0, e100: 0, e150: 0 };
let worst = { edge: 0, tri: -1 };
const wide = []; // tris with maxEdge > 50mm
let sheetTris = 0, mixedTris = 0, tubeTris = 0;
const wideByClass = { sheet: 0, mixed: 0, tube: 0 };
const wideRegions = {};
for (let t = 0; t < NT; t++) {
  const a = idx[t * 3], b = idx[t * 3 + 1], c = idx[t * 3 + 2];
  const m = Math.max(dist(a, b), dist(b, c), dist(c, a));
  if (m > 0.02) buckets.e20++;
  if (m > 0.05) buckets.e50++;
  if (m > 0.10) buckets.e100++;
  if (m > 0.15) buckets.e150++;
  if (m > worst.edge) worst = { edge: m, tri: t, a, b, c };
  const inSheet = (v) => v >= TUBE_END;
  const ns = (inSheet(a) ? 1 : 0) + (inSheet(b) ? 1 : 0) + (inSheet(c) ? 1 : 0);
  const cls = ns === 3 ? 'sheet' : ns === 0 ? 'tube' : 'mixed';
  if (cls === 'sheet') sheetTris++; else if (cls === 'mixed') mixedTris++; else tubeTris++;
  if (m > 0.05) {
    wideByClass[cls]++;
    const cx = (pos[a * 3] + pos[b * 3] + pos[c * 3]) / 3 + delta[0];
    const cy = (pos[a * 3 + 1] + pos[b * 3 + 1] + pos[c * 3 + 1]) / 3 + delta[1];
    const cz = (pos[a * 3 + 2] + pos[b * 3 + 2] + pos[c * 3 + 2]) / 3 + delta[2];
    const r = region(cx, cy, cz);
    wideRegions[r] = (wideRegions[r] || 0) + 1;
    wide.push({ tri: t, a, b, c, maxEdgeMm: +(m * 1000).toFixed(1), cls, region: r, centroid: [+cx.toFixed(3), +cy.toFixed(3), +cz.toFixed(3)] });
  }
}
console.log('edge buckets (tris with maxEdge > X):', buckets);
console.log('worst tri:', worst.tri, 'maxEdge mm:', +(worst.edge * 1000).toFixed(1), 'verts:', worst.a, worst.b, worst.c);
console.log('tri classes: sheet', sheetTris, 'mixed', mixedTris, 'tube', tubeTris);
console.log('wide (>50mm) by class:', wideByClass);
console.log('wide (>50mm) by bind region:', wideRegions);
wide.sort((x, y) => y.maxEdgeMm - x.maxEdgeMm);
console.log('top 15 widest tris:', JSON.stringify(wide.slice(0, 15), null, 1));
writeFileSync(W + '/blade-census.json', JSON.stringify({ N, NT, buckets, worst, sheetTris, mixedTris, tubeTris, wideByClass, wideRegions, wide }, null, 1));
console.log('wrote work/blade-census.json with', wide.length, 'wide tris');
