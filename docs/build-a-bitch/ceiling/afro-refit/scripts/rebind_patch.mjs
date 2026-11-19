/* V4 bindings patcher (lane-local). Re-binds mass verts whose
   baked offset from their guide is a long lever arm (>40mm) to
   their genuinely nearest guide particle, when one is much
   nearer (<25mm and < half the current offset). New binding uses
   A = identity and off = the vert's bind offset expressed in the
   solver's own bind frame at that particle, so the solver's
   deform() at bind reproduces the vert EXACTLY (asserted for
   every vert before anything is written). The sheet verts
   (>=1,014,300) are never touched. Output: a v3 bake pair in
   work/bake/ (same planar layout the solver loader reads). */
import { readFileSync, writeFileSync } from 'node:fs';
import { execSync } from 'node:child_process';

// node-loadable copy of the browser solver (collision import -> file URL)
{
  let src = readFileSync(new URL('./hair-strands-v4-browser.js', import.meta.url), 'utf8');
  src = src.replace("from '/_collision-20261109/build/game/js/collision.js'",
    "from 'file:///home/hatch/workspace/_collision-20261109/build/game/js/collision.js'");
  writeFileSync('/tmp/solver-node.mjs', src);
}
const { StrandHairSystem } = await import('/tmp/solver-node.mjs');

const LANE = '/home/hatch/workspace/_afro-refit-20261110';
const header = JSON.parse(readFileSync(`${LANE}/work/bake/megami-afro-v2-strands.json`, 'utf8'));
const binBuf = readFileSync(`${LANE}/work/bake/megami-afro-v2-strands.bin`);
const NV = header.counts.verts;

// GLB bind positions (mass prim = meshes[0].primitives[1])
const glb = readFileSync(`${LANE}/work/megami-hair-angel-afro-REFIT-FINAL.glb`);
const jsonLen = glb.readUInt32LE(12);
const gltf = JSON.parse(glb.toString('utf8', 20, 20 + jsonLen));
const binOff = 20 + jsonLen + 8;
const prim = gltf.meshes[0].primitives[1];
const pa = gltf.accessors[prim.attributes.POSITION], pbv = gltf.bufferViews[pa.bufferView];
const glbPos = new Float32Array(glb.buffer, glb.byteOffset + binOff + (pbv.byteOffset || 0) + (pa.byteOffset || 0), NV * 3);

const sys = new StrandHairSystem(header, binBuf.buffer.slice(binBuf.byteOffset, binBuf.byteOffset + binBuf.byteLength),
  { substeps: 3, iterations: 6, bendStiffness: 0.15, selfCollide: 0, collision: false });
const IDENT = new Float64Array(16); IDENT[0] = IDENT[5] = IDENT[10] = IDENT[15] = 1;
sys.setAnchor(IDENT, IDENT);

const buf0 = new Float32Array(NV * 3);
sys.deform(buf0);
let maxBindErr = 0;
for (let i = 0; i < NV * 3; i++) maxBindErr = Math.max(maxBindErr, Math.abs(buf0[i] - glbPos[i]));
console.log(`bind reproduction vs GLB: max err ${(maxBindErr * 1000).toFixed(3)}mm`);

// frames at bind (frT/frN were computed by deform() on bind pos)
const { frT, frN, bindPts, gStart, gCount } = sys;
const SHEET0 = 1014300;
const offLenOf = (v) => Math.hypot(sys.bOff[v * 3], sys.bOff[v * 3 + 1], sys.bOff[v * 3 + 2]);
const patches = [];
for (let v = 0; v < SHEET0; v++) {
  const ol = offLenOf(v);
  if (ol <= 0.04) continue;
  const px = buf0[v * 3], py = buf0[v * 3 + 1], pz = buf0[v * 3 + 2];
  let bestD = Infinity, bestP = -1, bestG = -1;
  for (let g = 0; g < sys.G; g++) {
    const bp = bindPts[g], st = gStart[g];
    for (let k = 0; k < gCount[g]; k++) {
      const dx = bp[k * 3] - px, dy = bp[k * 3 + 1] - py, dz = bp[k * 3 + 2] - pz;
      const d = dx * dx + dy * dy + dz * dz;
      if (d < bestD) { bestD = d; bestP = st + k; bestG = g; }
    }
  }
  bestD = Math.sqrt(bestD);
  if (bestD < Math.min(0.025, ol * 0.5)) patches.push({ v, g: bestG, p: bestP, d: bestD, oldOff: ol });
}
console.log(`flagged+patchable verts: ${patches.length}`);
const perTube = {};
for (const p of patches) perTube[Math.floor(p.v / 161)] = (perTube[Math.floor(p.v / 161)] || 0) + 1;
console.log('per-tube patch counts (top):', Object.entries(perTube).sort((a, b) => b[1] - a[1]).slice(0, 12));

for (const { v, g, p } of patches) {
  const st = gStart[g], k = p - st;
  const d = [buf0[v * 3] - bindPts[g][k * 3], buf0[v * 3 + 1] - bindPts[g][k * 3 + 1], buf0[v * 3 + 2] - bindPts[g][k * 3 + 2]];
  let T = [frT[p * 3], frT[p * 3 + 1], frT[p * 3 + 2]];
  const tl = Math.hypot(...T); T = T.map(x => x / tl);
  let N = [frN[p * 3], frN[p * 3 + 1], frN[p * 3 + 2]];
  const dn = N[0] * T[0] + N[1] * T[1] + N[2] * T[2];
  N = N.map((x, i) => x - dn * T[i]);
  const nl = Math.hypot(...N); N = N.map(x => x / nl);
  const B = [T[1] * N[2] - T[2] * N[1], T[2] * N[0] - T[0] * N[2], T[0] * N[1] - T[1] * N[0]];
  sys.bGuide[v] = g;
  sys.bS[v] = k;
  sys.bOff[v * 3] = T[0] * d[0] + T[1] * d[1] + T[2] * d[2];
  sys.bOff[v * 3 + 1] = N[0] * d[0] + N[1] * d[1] + N[2] * d[2];
  sys.bOff[v * 3 + 2] = B[0] * d[0] + B[1] * d[1] + B[2] * d[2];
  for (let i = 0; i < 9; i++) sys.bA[v * 9 + i] = (i % 4 === 0) ? 1 : 0;
}
const buf1 = new Float32Array(NV * 3);
sys.deform(buf1);
let maxPatchErr = 0;
for (let i = 0; i < NV * 3; i++) maxPatchErr = Math.max(maxPatchErr, Math.abs(buf1[i] - buf0[i]));
console.log(`post-patch bind reproduction: max err over ALL verts ${(maxPatchErr * 1000).toFixed(4)}mm`);
if (maxPatchErr > 0.002) { console.error('PATCH NOT EXACT — refusing to write'); process.exit(1); }

// serialize in the loader's planar layout
const out = new Uint8Array(NV * 2 + NV * 4 + NV * 12 + NV * 36);
out.set(new Uint8Array(new Uint16Array(sys.bGuide).buffer), 0);
out.set(new Uint8Array(new Float32Array(sys.bS).buffer), NV * 2);
out.set(new Uint8Array(new Float32Array(sys.bOff).buffer), NV * 2 + NV * 4);
out.set(new Uint8Array(new Float32Array(sys.bA).buffer), NV * 2 + NV * 4 + NV * 12);
writeFileSync(`${LANE}/work/bake/megami-afro-v3-strands.bin`, out);
const h2 = { ...header, patched: `v4 rebind ${patches.length} verts (off>40mm -> nearest particle), bind-exact` };
writeFileSync(`${LANE}/work/bake/megami-afro-v3-strands.json`, JSON.stringify(h2));
console.log('wrote work/bake/megami-afro-v3-strands.{bin,json}');
