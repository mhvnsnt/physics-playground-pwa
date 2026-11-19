// Afro v3 settled smoke test: v2 config-A settled state reproduced with
// the v3 solver, then collideMass applied once — penStats + tri integrity
// before/after. Expect BEFORE ~= v2 settled-v2-A (inside 10,603, tris 419).
const { StrandHairSystem } = await import('/home/hatch/workspace/_afro-refit-20261110/scripts/hair-strands-v3.js');
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');
import { readFileSync } from 'node:fs';
const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const W = '/home/hatch/workspace/_afro-refit-20261110/work';
const header = JSON.parse(readFileSync(W + '/bake/megami-afro-v2-strands.json', 'utf8'));
const binBuf = readFileSync(W + '/bake/megami-afro-v2-strands.bin');
const bin = binBuf.buffer.slice(binBuf.byteOffset, binBuf.byteOffset + binBuf.byteLength);
const colData = JSON.parse(readFileSync(CB + 'megami-collision.json', 'utf8'));
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));
const J = { Head: [0, 1.4802, -0.0025] };
const IDENT = () => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };
const SPH = colData.spheres.map(s => ({ c: [J[s.bone][0] + s.offset[0], J[s.bone][1] + s.offset[1], J[s.bone][2] + s.offset[2]], r: s.radius + (s.margin || 0), friction: s.friction ?? 0.35 }));
const SDFX = { body: sdf, fromWorld: IDENT(), toWorld: IDENT(), margin: colData.sdf.margin || 0, friction: colData.sdf.friction ?? 0.35 };
const glb = readFileSync(W + '/megami-hair-angel-afro-REFIT-FINAL.glb');
const clen = glb.readUInt32LE(12); const js = JSON.parse(glb.subarray(20, 20 + clen).toString('utf8')); const binOff = 20 + clen + 8;
function accData(idx) { const a = js.accessors[idx]; const bv = js.bufferViews[a.bufferView]; const off = binOff + (bv.byteOffset || 0) + (a.byteOffset || 0);
  const ncomp = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type]; const T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[a.componentType];
  return new T(glb.buffer, glb.byteOffset + off, a.count * ncomp); }
const prim = header.prims[0];
const idxArr = accData(js.meshes[prim.mesh].primitives[prim.prim].indices);
function penStats(out) { let inside = 0, maxPen = 0, sumPen = 0;
  for (let v = 0; v < header.counts.verts; v++) { const d = sdf.sample(out[v * 3], out[v * 3 + 1], out[v * 3 + 2]); if (d < 0) { inside++; sumPen += -d; if (-d > maxPen) maxPen = -d; } }
  return { inside, maxPenM: +maxPen.toFixed(4), meanPenInsideM: inside ? +(sumPen / inside).toFixed(4) : 0 }; }
function edges(out) { let cnt = 0, w = 0;
  const e3 = (i, j) => Math.hypot(out[i * 3] - out[j * 3], out[i * 3 + 1] - out[j * 3 + 1], out[i * 3 + 2] - out[j * 3 + 2]);
  for (let t = 0; t < idxArr.length / 3; t++) { const m = Math.max(e3(idxArr[t * 3], idxArr[t * 3 + 1]), e3(idxArr[t * 3 + 1], idxArr[t * 3 + 2]), e3(idxArr[t * 3 + 2], idxArr[t * 3])); if (m > w) w = m; if (m > 0.05) cnt++; }
  return { trisOver50mm: cnt, worstEdgeMm: +(w * 1000).toFixed(1) }; }
const sys = new StrandHairSystem(header, bin, { substeps: 3, iterations: 6, bendStiffness: 0.15, collision: true });
sys.setAnchor(IDENT(), IDENT());
sys.setCollision({ spheres: SPH, capsules: [], sdf: SDFX });
const out = new Float32Array(header.counts.verts * 3);
sys.deform(out);
console.log('BIND   ', JSON.stringify({ ...penStats(out), ...edges(out) }));
for (let f = 0; f < 200; f++) sys.step(1 / 60);
sys.deform(out);
console.log('SETTLED-BEFORE', JSON.stringify({ ...penStats(out), ...edges(out) }));
let t0 = Date.now();
const st = sys.collideMass(out, { standoff: 0.003, damp: 1, index: idxArr, smoothIters: 2, smoothLambda: 0.5 });
console.log('COLLIDE', JSON.stringify(st), 'ms', Date.now() - t0);
console.log('SETTLED-AFTER ', JSON.stringify({ ...penStats(out), ...edges(out) }));
t0 = Date.now();
sys.deform(out); const st2 = sys.collideMass(out, { standoff: 0.003, damp: 1, index: idxArr, smoothIters: 2, smoothLambda: 0.5 }); console.log('SETTLED-REFRESH (fresh deform, same state)', JSON.stringify(penStats(out)));
console.log('COLLIDE-2nd (idempotence)', JSON.stringify(st2), 'ms', Date.now() - t0);
console.log('SETTLED-AFTER2', JSON.stringify({ ...penStats(out), ...edges(out) }));
// ---- smoothing parameter sweep (same settled state, fresh deform per combo)
for (const [iters, lam] of [[3, 0.5], [4, 0.5], [3, 0.65], [4, 0.65], [6, 0.5]]) {
  sys.deform(out);
  const s = sys.collideMass(out, { standoff: 0.003, damp: 1, index: idxArr, smoothIters: iters, smoothLambda: lam });
  console.log(`SWEEP iters=${iters} lambda=${lam}`, JSON.stringify({ ...penStats(out), ...edges(out), maxDispM: s.maxDispM }));
}
