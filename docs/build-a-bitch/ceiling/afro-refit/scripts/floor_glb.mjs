// SDF FLOOR for the assembled afro GLB: every mass vert with BodySDF
// distance < CLEAR is projected onto the CLEAR iso-surface along the SDF
// gradient (BodySDF.project — the collision core's own projection). This
// replaces the radial-floor attempts: clearance is measured from the true
// surface, in 3D, locally — no axis geometry, no stray-blob chasing.
// In:  work/megami-hair-angel-afro-REFIT-FINAL-a.glb (banked assembly)
// Out: work/megami-hair-angel-afro-REFIT-FINAL.glb (floored; dome untouched)
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');
const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));
const CLEAR = 0.008;
const W = '/home/hatch/workspace/_afro-refit-20261110/work';
// FRAME OF RECORD = the bake/SDF frame (bind-world): F = local + SHIFT,
// SHIFT = the v4 head-joint delta the whole collision pipeline measures in
// (bake header shift [0,-0.1491,0.001]; body Head 1.4802 vs afro head joint
// 1.6293, IBM-measured). The first floor pass used the hair-fit frame
// (local + delta_build, origin 6.8mm higher) and left 189 verts inside in
// THIS frame (worst -64mm at the deltoid) — that pass is preserved as
// REFIT-FINAL-cfloor.glb; this pass starts from the banked assembly and
// floors in the frame the sim measures.
const delta = [0, -0.1491, 0.001];
console.log('frame delta (F = local + delta):', delta.map(v => v.toFixed(4)).join(','));

const buf = readFileSync(W + '/megami-hair-angel-afro-REFIT-FINAL-a.glb');
const jsonLen = buf.readUInt32LE(12);
const g = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
const binOff = 20 + jsonLen + 8;
const bin = Buffer.from(buf.subarray(binOff)); // copy (patched in place)
const prim = g.meshes[0].primitives[1];
const acc = g.accessors[prim.attributes.POSITION];
const bv = g.bufferViews[acc.bufferView];
const stride = bv.byteStride && bv.byteStride !== 12 ? bv.byteStride : 12;
const base = (bv.byteOffset || 0) + (acc.byteOffset || 0);
const N = acc.count;
console.log(`mass verts ${N}, stride ${stride}`);
const pos = new Float32Array(N * 3);
for (let v = 0; v < N; v++) for (let c = 0; c < 3; c++) pos[v * 3 + c] = buf.readFloatLE(binOff + base + v * stride + c * 4);
let moved = 0, maxMove = 0, insideBefore = 0;
const p = [0, 0, 0];
for (let v = 0; v < N; v++) {
  const x = pos[v * 3] + delta[0], y = pos[v * 3 + 1] + delta[1], z = pos[v * 3 + 2] + delta[2];
  const d = sdf.sample(x, y, z);
  if (d < 0) insideBefore++;
  if (d >= CLEAR) continue;
  p[0] = x; p[1] = y; p[2] = z;
  sdf.project(p, CLEAR, 5);
  const mv = Math.hypot(p[0] - x, p[1] - y, p[2] - z);
  if (mv > 0) { moved++; if (mv > maxMove) maxMove = mv; }
  pos[v * 3] = p[0] - delta[0]; pos[v * 3 + 1] = p[1] - delta[1]; pos[v * 3 + 2] = p[2] - delta[2];
}
console.log(`inside before: ${insideBefore}; moved ${moved} verts, max move ${(maxMove * 1000).toFixed(1)}mm`);
// verify + write back
let mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity], insideAfter = 0, minD = Infinity;
for (let v = 0; v < N; v++) {
  for (let c = 0; c < 3; c++) { const val = pos[v * 3 + c]; if (val < mn[c]) mn[c] = val; if (val > mx[c]) mx[c] = val; bin.writeFloatLE(val, base + v * stride + c * 4); }
  const d = sdf.sample(pos[v * 3] + delta[0], pos[v * 3 + 1] + delta[1], pos[v * 3 + 2] + delta[2]);
  if (d < 0) insideAfter++;
  if (d < minD) minD = d;
}
console.log(`inside after: ${insideAfter}; min SDF over mass: ${(minD * 1000).toFixed(2)}mm (clearance target ${CLEAR * 1000}mm)`);
acc.min = mn; acc.max = mx;
const nj = Buffer.from(JSON.stringify(g), 'utf8');
const njPad = Buffer.concat([nj, Buffer.alloc((4 - nj.length % 4) % 4, 0x20)]);
const out = Buffer.concat([
  Buffer.from('glTF'), (() => { const b = Buffer.alloc(8); b.writeUInt32LE(2, 0); b.writeUInt32LE(12 + 8 + njPad.length + 8 + bin.length, 4); return b; })(),
  (() => { const b = Buffer.alloc(4); b.writeUInt32LE(njPad.length, 0); return b; })(), Buffer.from('JSON'), njPad,
  (() => { const b = Buffer.alloc(4); b.writeUInt32LE(bin.length, 0); return b; })(), Buffer.from('BIN\0'), bin,
]);
writeFileSync(W + '/megami-hair-angel-afro-REFIT-FINAL.glb', out);
console.log('wrote REFIT-FINAL.glb', out.length, 'sha256', createHash('sha256').update(out).digest('hex'));
writeFileSync(W + '/floor-report.json', JSON.stringify({ clear_mm: CLEAR * 1000, insideBefore, insideAfter, moved, maxMoveMm: +(maxMove * 1000).toFixed(1), minSdfMm: +(minD * 1000).toFixed(2) }, null, 1));
