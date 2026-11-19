// Afro v2 settled measurement — same instruments as v1's diag_afro_settled
// (full-mass deform penStats + mass-tri edge integrity + particle stats),
// capsule subsets selectable: OFF | A (SDF+sphere, = v1 ON config) |
// B (A + neck-head + shoulder capsules) | C (B + chest) | D (full, + arms).
// Solver: hair-strands-v2.js (per-guide bend ON).
const { StrandHairSystem } = await import('/home/hatch/workspace/_afro-refit-20261110/scripts/hair-strands-v2.js');
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');
import { readFileSync, writeFileSync } from 'node:fs';
const MODE = process.argv[2] || 'A';
const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const W = '/home/hatch/workspace/_afro-refit-20261110/work';
const header = JSON.parse(readFileSync(W + '/bake/megami-afro-v2-strands.json', 'utf8'));
const binBuf = readFileSync(W + '/bake/megami-afro-v2-strands.bin');
const bin = binBuf.buffer.slice(binBuf.byteOffset, binBuf.byteOffset + binBuf.byteLength);
const colData = JSON.parse(readFileSync(CB + 'megami-collision.json', 'utf8'));
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));
const J = { Head: [0, 1.4802, -0.0025], Neck: [0, 1.4049, -0.0115], Spine2: [0, 1.1925, -0.0140],
  LeftShoulder: [-0.0410, 1.4184, -0.0101], LeftArm: [-0.1963, 1.4401, -0.0123], LeftForeArm: [-0.4466, 1.4314, 0.0257],
  RightShoulder: [0.0410, 1.4184, -0.0101], RightArm: [0.1963, 1.4401, -0.0123], RightForeArm: [0.4466, 1.4314, 0.0257] };
const IDENT = () => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };
const SPH = colData.spheres.map(s => ({ c: [J[s.bone][0] + s.offset[0], J[s.bone][1] + s.offset[1], J[s.bone][2] + s.offset[2]], r: s.radius + (s.margin || 0), friction: s.friction ?? 0.35 }));
const SDFX = { body: sdf, fromWorld: IDENT(), toWorld: IDENT(), margin: colData.sdf.margin || 0, friction: colData.sdf.friction ?? 0.35 };
const CAPS = {
  neckHead: { a: J.Neck, b: J.Head, r: 0.085, friction: 0.35 },
  shL: { a: J.LeftShoulder, b: J.LeftArm, r: 0.121, friction: 0.35 },
  shR: { a: J.RightShoulder, b: J.RightArm, r: 0.119, friction: 0.35 },
  chest: { a: J.Spine2, b: J.Neck, r: 0.249, friction: 0.35 },
  armL: { a: J.LeftArm, b: J.LeftForeArm, r: 0.331, friction: 0.35 },
  armR: { a: J.RightArm, b: J.RightForeArm, r: 0.331, friction: 0.35 },
};
const SUBSETS = { A: [], B: ['neckHead', 'shL', 'shR'], C: ['neckHead', 'shL', 'shR', 'chest'], D: ['neckHead', 'shL', 'shR', 'chest', 'armL', 'armR'] };
// mass prim indices from the FINAL GLB (integrity edges)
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
function run(tag, withCol, caps) {
  const sys = new StrandHairSystem(header, bin, { substeps: 3, iterations: 6, bendStiffness: 0.15, collision: withCol });
  sys.setAnchor(IDENT(), IDENT());
  sys.setCollision({ spheres: SPH, capsules: caps, sdf: SDFX });
  const out = new Float32Array(header.counts.verts * 3);
  const res = { tag, capsules: caps.length };
  if (tag !== 'OFF') { sys.deform(out); res.bind = { ...penStats(out), ...edges(out) }; console.log('BIND', JSON.stringify(res.bind)); }
  const p0 = Float64Array.from(sys.particlePositions());
  for (let f = 0; f < 200; f++) sys.step(1 / 60);
  sys.deform(out);
  res.settled = { ...penStats(out), ...edges(out) };
  const pos = sys.particlePositions(); let deep = 0, deepFree = 0, dySum = 0, dyMin = 0;
  for (let i = 0; i < sys.particleCount(); i++) {
    const d = sdf.sample(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
    if (-d > deep) deep = -d;
    if (sys.invMass[i] !== 0 && -d > deepFree) deepFree = -d;
    const dy = pos[i * 3 + 1] - p0[i * 3 + 1]; dySum += dy; if (dy < dyMin) dyMin = dy;
  }
  res.particles = { deepestAllMm: +(deep * 1000).toFixed(1), deepestFreeMm: +(deepFree * 1000).toFixed(1), meanDyMm: +(dySum / sys.particleCount() * 1000).toFixed(1), maxFallMm: +(-dyMin * 1000).toFixed(1), attached: sys.attachedParticles, fringeGuides: sys.fringeGuides };
  console.log(tag, JSON.stringify(res));
  return res;
}
const out = { mode: MODE, guides: header.counts.guides, particles: header.counts.particles };
if (MODE === 'OFF') out.off = run('OFF', false, []);
else out[MODE] = run(MODE, true, SUBSETS[MODE].map(k => CAPS[k]));
writeFileSync(`${W}/settled-v2-${MODE}.json`, JSON.stringify(out, null, 1));
console.log('wrote settled-v2-' + MODE + '.json');
