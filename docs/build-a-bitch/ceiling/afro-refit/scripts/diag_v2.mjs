// Afro v2 node measurements (mirrors the v1 diag protocol exactly where
// comparable): settled pair for the v2 bake (capsules IN vs OUT), and a
// head-turn LAG experiment run identically on the v1 and v2 bakes.
import { readFileSync, writeFileSync } from 'node:fs';
const V2SOLVER = await import('/home/hatch/workspace/_afro-refit-20261110/scripts/hair-strands-v2.js');
const V1SOLVER = await import('/home/hatch/workspace/_collision-20261109/work-afro/hair-strands-afro.js');
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');

const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const MY = '/home/hatch/workspace/_afro-refit-20261110/work/bake/';
const colData = JSON.parse(readFileSync(CB + 'megami-collision.json', 'utf8'));
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));

// ---- body joint bind positions from IBMs (bind-world frame) ----
const bodyBuf = readFileSync('/home/hatch/workspace/_megami-rebuild-20261109/glb/megami-angel-pilot2-v5.glb');
const bclen = bodyBuf.readUInt32LE(12); const bg = JSON.parse(bodyBuf.subarray(20, 20 + bclen).toString('utf8')); const bBinOff = 20 + bclen + 8;
function accB(idx) { const a = bg.accessors[idx]; const bv = bg.bufferViews[a.bufferView]; const off = bBinOff + (bv.byteOffset || 0) + (a.byteOffset || 0);
  const ncomp = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }[a.type]; const T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[a.componentType];
  const stride = bv.byteStride && bv.byteStride !== ncomp * (T === Float32Array ? 4 : T === Uint32Array ? 4 : 2) ? bv.byteStride : 0;
  if (stride) { const out = new Float32Array(a.count * ncomp); const dv = new DataView(bodyBuf.buffer, bodyBuf.byteOffset + off);
    for (let vI = 0; vI < a.count; vI++) for (let cI = 0; cI < ncomp; cI++) out[vI * ncomp + cI] = dv.getFloat32(vI * stride + cI * 4, true); return out; }
  return new T(bodyBuf.buffer, bodyBuf.byteOffset + off, a.count * ncomp); }
function invAffine(m) { const o = new Float64Array(16);
  o[0]=m[0];o[1]=m[4];o[2]=m[8]; o[4]=m[1];o[5]=m[5];o[6]=m[9]; o[8]=m[2];o[9]=m[6];o[10]=m[10];
  o[12]=-(o[0]*m[12]+o[4]*m[13]+o[8]*m[14]); o[13]=-(o[1]*m[12]+o[5]*m[13]+o[9]*m[14]); o[14]=-(o[2]*m[12]+o[6]*m[13]+o[10]*m[14]); o[15]=1; return o; }
const bskin = bg.skins[0]; const bIBM = accB(bskin.inverseBindMatrices);
const J = {};
bskin.joints.forEach((jn, ji) => { const w = invAffine(bIBM.slice(ji * 16, ji * 16 + 16)); J[bg.nodes[jn].name] = [w[12], w[13], w[14]]; });
console.log('Head joint:', J.Head.map(v => v.toFixed(4)).join(','));
const SPH = colData.spheres.map(s => ({ c: [J[s.bone][0] + s.offset[0], J[s.bone][1] + s.offset[1], J[s.bone][2] + s.offset[2]], r: s.radius + (s.margin || 0), friction: s.friction ?? 0.35 }));
const CAPS = colData.capsules.map(c => ({ a: J[c.boneA], b: J[c.boneB], r: c.radius + (c.margin || 0), friction: c.friction ?? 0.35 }));
console.log('capsules posed:', colData.capsules.map(c => `${c.boneA}->${c.boneB} r=${(c.radius + (c.margin || 0)).toFixed(3)}`).join(' | '));
const SDFX = { body: sdf, fromWorld: (() => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; })(), toWorld: (() => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; })(), margin: colData.sdf.margin || 0, friction: colData.sdf.friction ?? 0.35 };
const IDENT = () => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };

// mass prim indices (identical in source + refit GLBs) for deform integrity
const glb = readFileSync('/home/hatch/workspace/_hair-fit-20261109/glb/megami-hair-angel-afro.glb');
const clen = glb.readUInt32LE(12); const js = JSON.parse(glb.subarray(20, 20 + clen).toString('utf8')); const binOff = 20 + clen + 8;
function accData(idx) { const a = js.accessors[idx]; const bv = js.bufferViews[a.bufferView]; const off = binOff + (bv.byteOffset || 0) + (a.byteOffset || 0);
  const ncomp = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type]; const T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[a.componentType];
  return new T(glb.buffer, glb.byteOffset + off, a.count * ncomp); }
const idxArr = accData(js.meshes[0].primitives[1].indices);
function penStats(out, nv) { let inside = 0, maxPen = 0, sumPen = 0;
  for (let v = 0; v < nv; v++) { const d = sdf.sample(out[v * 3], out[v * 3 + 1], out[v * 3 + 2]); if (d < 0) { inside++; sumPen += -d; if (-d > maxPen) maxPen = -d; } }
  return { inside, maxPenM: +maxPen.toFixed(4), meanPenInsideM: inside ? +(sumPen / inside).toFixed(4) : 0 }; }
function edges(out) { let cnt = 0, w = 0;
  const e3 = (i, j) => Math.hypot(out[i * 3] - out[j * 3], out[i * 3 + 1] - out[j * 3 + 1], out[i * 3 + 2] - out[j * 3 + 2]);
  for (let t = 0; t < idxArr.length / 3; t++) { const m = Math.max(e3(idxArr[t * 3], idxArr[t * 3 + 1]), e3(idxArr[t * 3 + 1], idxArr[t * 3 + 2]), e3(idxArr[t * 3 + 2], idxArr[t * 3])); if (m > w) w = m; if (m > 0.05) cnt++; }
  return { trisOver50mm: cnt, worstEdgeMm: +(w * 1000).toFixed(1) }; }

function loadBake(prefix) {
  const header = JSON.parse(readFileSync(prefix + '.json', 'utf8'));
  const binBuf = readFileSync(prefix + '.bin');
  return { header, bin: binBuf.buffer.slice(binBuf.byteOffset, binBuf.byteOffset + binBuf.byteLength) };
}
function settledRun(Solver, bake, posedSet, tag, opts = {}) {
  const sys = new Solver.StrandHairSystem(bake.header, bake.bin, { substeps: 3, iterations: 6, bendStiffness: 0.15, collision: true, ...opts });
  sys.setAnchor(IDENT(), IDENT());
  sys.setCollision(posedSet);
  const nv = bake.header.counts.verts;
  const out = new Float32Array(nv * 3);
  const res = { tag };
  sys.deform(out); res.bind = { ...penStats(out, nv), ...edges(out) }; console.log(tag, 'BIND', JSON.stringify(res.bind));
  const p0 = Float64Array.from(sys.particlePositions());
  for (let f = 0; f < 200; f++) sys.step(1 / 60);
  sys.deform(out);
  res.settled = { ...penStats(out, nv), ...edges(out) };
  const pos = sys.particlePositions(); let deep = 0, deepFree = 0, dySum = 0, dyMin = 0;
  for (let i = 0; i < sys.particleCount(); i++) {
    const d = sdf.sample(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
    if (-d > deep) deep = -d;
    if (sys.invMass[i] !== 0 && -d > deepFree) deepFree = -d;
    const dy = pos[i * 3 + 1] - p0[i * 3 + 1]; dySum += dy; if (dy < dyMin) dyMin = dy;
  }
  res.particles = { deepestAllMm: +(deep * 1000).toFixed(1), deepestFreeMm: +(deepFree * 1000).toFixed(1), meanDyMm: +(dySum / sys.particleCount() * 1000).toFixed(1), maxFallMm: +(-dyMin * 1000).toFixed(1), attached: sys.attachedParticles, fringeGuides: sys.fringeGuides };
  console.log(tag, 'SETTLED', JSON.stringify(res.settled), JSON.stringify(res.particles));
  return res;
}

// ---------------- settled pairs ----------------
const v2bake = loadBake(MY + 'megami-afro-v2-strands');
const setCapsIn = { spheres: SPH, capsules: CAPS, sdf: SDFX };
const setCapsOut = { spheres: SPH, capsules: [], sdf: SDFX };
const settled = {};
settled.v2_capsIn = settledRun(V2SOLVER, v2bake, setCapsIn, 'V2 CAPS-IN');
settled.v2_capsOut = settledRun(V2SOLVER, v2bake, setCapsOut, 'V2 CAPS-OUT');
writeFileSync(MY + 'diag-v2-settled.json', JSON.stringify(settled, null, 1));
console.log('wrote diag-v2-settled.json');

// ---------------- head-turn lag experiment ----------------
function rotYAbout(theta, Jp) {
  const c = Math.cos(theta), s = Math.sin(theta);
  const m = new Float64Array(16);
  m[0] = c; m[1] = 0; m[2] = -s; m[4] = 0; m[5] = 1; m[6] = 0; m[8] = s; m[9] = 0; m[10] = c; m[15] = 1;
  m[12] = Jp[0] - (c * Jp[0] + s * Jp[2]); m[13] = 0; m[14] = Jp[2] - (-s * Jp[0] + c * Jp[2]);
  return m;
}
function lagRun(Solver, bake, posedSet, tag) {
  const sys = new Solver.StrandHairSystem(bake.header, bake.bin, { substeps: 3, iterations: 6, bendStiffness: 0.15, collision: true });
  sys.setAnchor(IDENT(), IDENT());
  sys.setCollision(posedSet);
  for (let f = 0; f < 200; f++) sys.step(1 / 60);
  // guide tips (last particle of guides with >=5 particles)
  const tips = []; { let st = 0; for (const g of bake.header.guides) { if (g.points.length >= 5) tips.push(st + g.points.length - 1); st += g.points.length; } }
  const Jp = J.Head;
  const FRAMES = 240, PERIOD = 120, AMP = 0.55;
  const series = [];
  let prevPhi = null, unwrapped = 0;
  for (let f = 0; f < FRAMES; f++) {
    const theta = AMP * Math.sin(2 * Math.PI * f / PERIOD);
    sys.setHeadPose(rotYAbout(theta, Jp));
    sys.step(1 / 60);
    const pos = sys.particlePositions();
    let sx = 0, sz = 0, inside = 0;
    for (const ti of tips) { sx += Math.sin(Math.atan2(pos[ti * 3] - Jp[0], pos[ti * 3 + 2] - Jp[2])); sz += Math.cos(Math.atan2(pos[ti * 3] - Jp[0], pos[ti * 3 + 2] - Jp[2])); }
    const phi = Math.atan2(sx / tips.length, sz / tips.length);
    if (prevPhi !== null) { let d = phi - prevPhi; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; unwrapped += d; } else unwrapped = phi;
    prevPhi = phi;
    for (let i = 0; i < sys.particleCount(); i++) if (sdf.sample(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]) < 0) inside++;
    series.push({ f, theta: +theta.toFixed(4), tipAz: +unwrapped.toFixed(4), particleInside: inside });
  }
  // lag by cross-correlation over the second cycle (steady state)
  const seg = series.slice(120);
  let bestLag = 0, bestCorr = -Infinity;
  for (let lag = -30; lag <= 30; lag++) {
    let num = 0, da = 0, db = 0;
    for (let i = 0; i < seg.length; i++) {
      const a = seg[i].theta, b = seg[(i + lag + seg.length) % seg.length].tipAz;
      num += a * b; da += a * a; db += b * b;
    }
    const corr = num / Math.max(Math.sqrt(da * db), 1e-12);
    if (corr > bestCorr) { bestCorr = corr; bestLag = lag; }
  }
  const tipAmp = (Math.max(...seg.map(s => s.tipAz)) - Math.min(...seg.map(s => s.tipAz))) / 2;
  const res = { tag, tips: tips.length, lagFrames: bestLag, lagMs: +(bestLag * 1000 / 60).toFixed(1), corr: +bestCorr.toFixed(3),
    tipAmplitudeRad: +tipAmp.toFixed(3), driveAmplitudeRad: AMP, amplitudeRatio: +(tipAmp / AMP).toFixed(3),
    particleInsideMax: Math.max(...series.map(s => s.particleInside)), particleInsideMean: +(series.reduce((a, s) => a + s.particleInside, 0) / series.length).toFixed(1) };
  console.log(tag, 'LAG', JSON.stringify(res));
  return { res, series };
}
const v1bake = loadBake(CB + 'megami-afro-strands');
const lag1 = lagRun(V1SOLVER, v1bake, setCapsOut, 'V1');
const lag2 = lagRun(V2SOLVER, v2bake, setCapsIn, 'V2');
writeFileSync(MY + 'lag-experiment.json', JSON.stringify({ v1: lag1.res, v2: lag2.res, v1Series: lag1.series, v2Series: lag2.series }, null, 1));
console.log('wrote lag-experiment.json');
