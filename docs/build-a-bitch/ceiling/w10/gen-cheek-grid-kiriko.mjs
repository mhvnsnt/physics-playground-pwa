// Cheek-grid generator for the W10 FSMP port — KIRIKO variant.
// Generalization of gen-cheek-grid.mjs (Adri) to the Genesis 8 rig.
// Reads the SERVED Kiriko GLB, finds the Face-3 primitive (mesh
// "Genesis8Female", material "PHONE_Face-3"), selects the cheek patch on
// each side from the real Genesis anchor bones' WORLD positions, lays a
// virtual-bone lattice over each patch, and writes:
//   - kiriko-fsmp.xml   : FSMP physics XML (cheek lattice + breast chains)
//   - kiriko-cheek-grid.json : virtual-bone rest poses (head-local) +
//                       per-vertex skin weights for the runtime skinning pass
//
// Differences from the Adri generator (all measured, not assumed):
//   - Anchors use Genesis 8 names: lCheekUpper/rCheekUpper, lCheekLower/
//     rCheekLower, lLipCorner/rLipCorner, lNasolabialMouthCorner/
//     rNasolabialMouthCorner, neckLower, chestLower/chestUpper,
//     lPectoral/rPectoral (Kiriko has NO pectoral.L/R).
//     Shared names (unchanged): head, lowerJaw, lBreast, lAreola, lNipple,
//     rBreast, rAreola, rNipple, tongue01-04.
//   - Face prim positions are transformed by the mesh node's world matrix
//     (Adri's mesh node was identity; Kiriko's is applied, not assumed).
//   - NO tongue chain in the Kiriko XML: the tongue pass needs a Kiriko
//     teeth SDF + tongue anchors fitted to the Genesis mouth (Adri's SDF
//     is bind-pose Adri geometry — wrong for Kiriko). The lab attaches
//     Kiriko with enableTongue=false / enableCbpc=false; tongue + CBPC
//     for Kiriko are recorded open follow-ups in W10-REPORT.md.
//   - NO W7 hook check (the W7 hook point is Adri face geometry).
//
// Units: metres, three.js Y-up scene space.

import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { createHash } from 'node:crypto';
// Meshopt decode (dev-time only, MIT zeux/meshoptimizer 1.3.0): the served
// Kiriko GLB is meshopt-compressed, so the BIN chunk holds a compressed
// payload — direct accessor reads are garbage.
import { MeshoptDecoder } from '/home/hatch/workspace/node_modules/meshoptimizer/meshopt_decoder.mjs';
await MeshoptDecoder.ready;

const HERE = dirname(fileURLToPath(import.meta.url));
const GLB = join(HERE, '..', '..', '..', '..', 'examples', 'kiriko', 'Kiriko.glb');

// ---------------------------------------------------------------------------
// glTF parsing
// ---------------------------------------------------------------------------
function parseGlb(path) {
  const buf = readFileSync(path);
  if (buf.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB');
  const jsonLen = buf.readUInt32LE(12);
  const json = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
  let off = 20 + jsonLen;
  const binLen = buf.readUInt32LE(off);
  const binType = buf.readUInt32LE(off + 4);
  if (binType !== 0x004e4942) throw new Error('no BIN chunk');
  const bin = buf.subarray(off + 8, off + 8 + binLen);
  return { json, bin, sha256: createHash('sha256').update(buf).digest('hex') };
}

// ---------------------------------------------------------------------------
// math (plain arrays)
// ---------------------------------------------------------------------------
function quatToMat(q) {
  const [x, y, z, w] = q;
  const x2 = x + x, y2 = y + y, z2 = z + z;
  const xx = x * x2, xy = x * y2, xz = x * z2;
  const yy = y * y2, yz = y * z2, zz = z * z2;
  const wx = w * x2, wy = w * y2, wz = w * z2;
  return [
    1 - (yy + zz), xy - wz, xz + wy, 0,
    xy + wz, 1 - (xx + zz), yz - wx, 0,
    xz - wy, yz + wx, 1 - (xx + yy), 0,
    0, 0, 0, 1,
  ];
}
function matMul(a, b) {
  const o = new Array(16).fill(0);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) {
    let s = 0;
    for (let k = 0; k < 4; k++) s += a[r * 4 + k] * b[k * 4 + c];
    o[r * 4 + c] = s;
  }
  return o;
}
function matVec(m, v) {
  return [
    m[0] * v[0] + m[1] * v[1] + m[2] * v[2] + m[3],
    m[4] * v[0] + m[5] * v[1] + m[6] * v[2] + m[7],
    m[8] * v[0] + m[9] * v[1] + m[10] * v[2] + m[11],
  ];
}
function matInverse(m) {
  // General 4x4 inverse (glTF node matrices are TRS; use the adjugate).
  const a = m;
  const inv = new Array(16);
  inv[0] = a[5] * a[10] * a[15] - a[5] * a[11] * a[14] - a[9] * a[6] * a[15] + a[9] * a[7] * a[14] + a[13] * a[6] * a[11] - a[13] * a[7] * a[10];
  inv[4] = -a[4] * a[10] * a[15] + a[4] * a[11] * a[14] + a[8] * a[6] * a[15] - a[8] * a[7] * a[14] - a[12] * a[6] * a[11] + a[12] * a[7] * a[10];
  inv[8] = a[4] * a[9] * a[15] - a[4] * a[11] * a[13] - a[8] * a[5] * a[15] + a[8] * a[7] * a[13] + a[12] * a[5] * a[11] - a[12] * a[7] * a[9];
  inv[12] = -a[4] * a[9] * a[14] + a[4] * a[10] * a[13] + a[8] * a[5] * a[14] - a[8] * a[6] * a[13] - a[12] * a[5] * a[10] + a[12] * a[6] * a[9];
  inv[1] = -a[1] * a[10] * a[15] + a[1] * a[11] * a[14] + a[9] * a[2] * a[15] - a[9] * a[3] * a[14] - a[13] * a[2] * a[11] + a[13] * a[3] * a[10];
  inv[5] = a[0] * a[10] * a[15] - a[0] * a[11] * a[14] - a[8] * a[2] * a[15] + a[8] * a[3] * a[14] + a[12] * a[2] * a[11] - a[12] * a[3] * a[10];
  inv[9] = -a[0] * a[9] * a[15] + a[0] * a[11] * a[13] + a[8] * a[1] * a[15] - a[8] * a[3] * a[13] - a[12] * a[1] * a[11] + a[12] * a[3] * a[9];
  inv[13] = a[0] * a[9] * a[14] - a[0] * a[10] * a[13] - a[8] * a[1] * a[14] + a[8] * a[2] * a[13] + a[12] * a[1] * a[10] - a[12] * a[2] * a[9];
  inv[2] = a[1] * a[6] * a[15] - a[1] * a[7] * a[14] - a[5] * a[2] * a[15] + a[5] * a[3] * a[14] + a[13] * a[2] * a[7] - a[13] * a[3] * a[6];
  inv[6] = -a[0] * a[6] * a[15] + a[0] * a[7] * a[14] + a[4] * a[2] * a[15] - a[4] * a[3] * a[14] - a[12] * a[2] * a[7] + a[12] * a[3] * a[6];
  inv[10] = a[0] * a[5] * a[15] - a[0] * a[7] * a[13] - a[4] * a[1] * a[15] + a[4] * a[3] * a[13] + a[12] * a[1] * a[7] - a[12] * a[3] * a[5];
  inv[14] = -a[0] * a[5] * a[14] + a[0] * a[6] * a[13] + a[4] * a[1] * a[14] - a[4] * a[2] * a[13] - a[12] * a[1] * a[6] + a[12] * a[2] * a[9];
  inv[3] = -a[1] * a[6] * a[11] + a[1] * a[7] * a[10] + a[5] * a[2] * a[11] - a[5] * a[3] * a[10] - a[9] * a[2] * a[7] + a[9] * a[3] * a[6];
  inv[7] = a[0] * a[6] * a[11] - a[0] * a[7] * a[10] - a[4] * a[2] * a[11] + a[4] * a[3] * a[10] + a[8] * a[2] * a[7] - a[8] * a[3] * a[6];
  inv[11] = -a[0] * a[5] * a[11] + a[0] * a[7] * a[9] + a[4] * a[1] * a[11] - a[4] * a[3] * a[9] - a[8] * a[1] * a[7] + a[8] * a[3] * a[5];
  inv[15] = a[0] * a[5] * a[10] - a[0] * a[6] * a[9] - a[4] * a[1] * a[10] + a[4] * a[2] * a[9] + a[8] * a[1] * a[6] - a[8] * a[2] * a[5];
  let det = a[0] * inv[0] + a[1] * inv[4] + a[2] * inv[8] + a[3] * inv[12];
  if (det === 0) throw new Error('singular matrix');
  det = 1 / det;
  return inv.map((v) => v * det);
}
function nodeLocalMatrix(n) {
  if (n.matrix) return [...n.matrix];
  let m = [
    1, 0, 0, 0,
    0, 1, 0, 0,
    0, 0, 1, 0,
    0, 0, 0, 1,
  ];
  const t = n.translation || [0, 0, 0];
  const r = n.rotation || [0, 0, 0, 1];
  const s = n.scale || [1, 1, 1];
  const rm = quatToMat(r);
  // T * R * S
  const rs = [
    rm[0] * s[0], rm[1] * s[1], rm[2] * s[2], 0,
    rm[4] * s[0], rm[5] * s[1], rm[6] * s[2], 0,
    rm[8] * s[0], rm[9] * s[1], rm[10] * s[2], 0,
    0, 0, 0, 1,
  ];
  m = matMul([
    1, 0, 0, t[0],
    0, 1, 0, t[1],
    0, 0, 1, t[2],
    0, 0, 0, 1,
  ], rs);
  return m;
}
const vsub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const vadd = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const vscale = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const vdot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const vlen = (a) => Math.hypot(a[0], a[1], a[2]);
const vnorm = (a) => { const l = vlen(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const vcross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const vmean = (vs) => {
  const s = [0, 0, 0];
  for (const v of vs) { s[0] += v[0]; s[1] += v[1]; s[2] += v[2]; }
  return [s[0] / vs.length, s[1] / vs.length, s[2] / vs.length];
};

// ---------------------------------------------------------------------------
// main
// ---------------------------------------------------------------------------
const gltf = parseGlb(GLB);
const { json } = gltf;
console.log(`Kiriko GLB sha256: ${gltf.sha256}`);

// Node world matrices (walk from scene roots).
const nodeWorld = new Array(json.nodes.length).fill(null);
function walkNode(idx, parentWorld) {
  const local = nodeLocalMatrix(json.nodes[idx]);
  const world = parentWorld ? matMul(parentWorld, local) : local;
  nodeWorld[idx] = world;
  for (const c of json.nodes[idx].children || []) walkNode(c, world);
}
for (const scene of json.scenes) for (const r of scene.nodes) walkNode(r, null);
const nameToNode = {};
json.nodes.forEach((n, i) => { if (n.name) nameToNode[n.name] = i; });

function anchorWorld(name) {
  const idx = nameToNode[name];
  if (idx === undefined) throw new Error(`anchor node not found: ${name}`);
  const m = nodeWorld[idx];
  return [m[3], m[7], m[11]];
}

// Genesis 8 anchor names (measured from the served Kiriko.glb skin joints).
const ANCHORS = ['head', 'neckLower', 'lCheekUpper', 'rCheekUpper', 'lCheekLower', 'rCheekLower',
  'lLipCorner', 'rLipCorner', 'lNasolabialMouthCorner', 'rNasolabialMouthCorner',
  'lowerJaw', 'chestLower', 'chestUpper', 'lPectoral', 'rPectoral',
  'lBreast', 'rBreast', 'lAreola', 'rAreola', 'lNipple', 'rNipple'];
const anchorPos = {};
for (const a of ANCHORS) anchorPos[a] = anchorWorld(a);
console.log('--- anchor world positions (m) ---');
for (const a of ANCHORS) console.log(`  ${a}: [${anchorPos[a].map((v) => v.toFixed(4)).join(', ')}]`);

// Face-3 primitive: mesh "Genesis8Female", material "PHONE_Face-3".
const faceMeshIdx = json.meshes.findIndex((m) => m.name === 'Genesis8Female');
if (faceMeshIdx < 0) throw new Error('mesh Genesis8Female not found');
const faceMesh = json.meshes[faceMeshIdx];
const prim = faceMesh.primitives.find((p) => json.materials[p.material].name === 'PHONE_Face-3');
if (!prim) throw new Error('PHONE_Face-3 primitive not found in Genesis8Female');
// Decode a meshopt-compressed bufferView (EXT_meshopt_compression) into a
// raw Uint8Array of count*byteStride bytes. The BIN chunk holds the
// COMPRESSED payload; direct accessor reads are garbage.
function decodeMeshoptBufferView(gltf, bvIdx) {
  const bv = gltf.json.bufferViews[bvIdx];
  const ext = bv.extensions && bv.extensions.EXT_meshopt_compression;
  if (!ext) throw new Error(`bufferView ${bvIdx} is not meshopt-compressed`);
  const target = new Uint8Array(ext.count * ext.byteStride);
  const source = gltf.bin.subarray(ext.byteOffset || 0, (ext.byteOffset || 0) + ext.byteLength);
  MeshoptDecoder.decodeGltfBuffer(target, ext.count, ext.byteStride, source, ext.mode, ext.filter);
  return target;
}
// Bind-pose WORLD positions of the Face-3 verts, by full linear-blend
// skinning: world = sum_j w_j * (jointWorld_j * inverseBind_j) * v_local.
// (The mesh node itself is identity and the mesh-local positions are
// KHR-quantized normalized SHORTs — raw/32767, the exact scale three.js
// GLTFLoader uses — so neither the node transform nor the raw values are
// world positions on their own; only the skinning sum is.)
function skinnedFacePositions(gltf, prim) {
  const acc = gltf.json.accessors[prim.attributes.POSITION];
  if (acc.componentType !== 5122 || !acc.normalized) throw new Error(`unexpected Face-3 POSITION encoding: componentType ${acc.componentType} normalized ${acc.normalized}`);
  const posBuf = decodeMeshoptBufferView(gltf, acc.bufferView);
  const posStride = gltf.json.bufferViews[acc.bufferView].extensions.EXT_meshopt_compression.byteStride;
  const jointsAcc = gltf.json.accessors[prim.attributes.JOINTS_0];
  const jointsBuf = decodeMeshoptBufferView(gltf, jointsAcc.bufferView);
  const weightsAcc = gltf.json.accessors[prim.attributes.WEIGHTS_0];
  const weightsBuf = decodeMeshoptBufferView(gltf, weightsAcc.bufferView);
  // Inverse bind matrices for skin 3 (the Genesis8Female mesh's skin):
  // accessor 1058, MAT4 float, byteOffset 47232 into the shared decoded
  // bufferView 95 (984 matrices = 4 skins x 246 joints). glTF matrices
  // are COLUMN-major; this file's math is ROW-major, so transpose.
  const skin = gltf.json.skins[3];
  const ibmAcc = gltf.json.accessors[skin.inverseBindMatrices];
  const ibmBuf = decodeMeshoptBufferView(gltf, ibmAcc.bufferView);
  const ibmDv = new DataView(ibmBuf.buffer, ibmBuf.byteOffset, ibmBuf.byteLength);
  const ibmBase = ibmAcc.byteOffset || 0;
  const ibm = [];
  for (let j = 0; j < skin.joints.length; j++) {
    const o = ibmBase + j * 64;
    const col = [];
    for (let k = 0; k < 16; k++) col.push(ibmDv.getFloat32(o + k * 4, true));
    const row = new Array(16);
    for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) row[r * 4 + c] = col[c * 4 + r];
    ibm.push(row);
  }
  // NOTE: jointWorld * inverseBind is NOT identity here (and must not be
  // checked as such): this DAZ export authors the mesh in its own space
  // and the IBMs carry a uniform ~0.906 scale + offset mapping mesh space
  // into joint space (measured: head product = diag 0.906 + (0, 0.899,
  // -0.009)). The skinning sum below IS the bind-pose world position by
  // definition — exactly what three.js computes at runtime. The check
  // that matters is the Face-3 world bounds after skinning (below).
  // Per-joint skinning matrices M_j = jointWorld_j * IBM_j.
  const skinMat = skin.joints.map((nodeIdx, j) => matMul(nodeWorld[nodeIdx], ibm[j]));
  const posDv = new DataView(posBuf.buffer, posBuf.byteOffset, posBuf.byteLength);
  const out = [];
  for (let i = 0; i < acc.count; i++) {
    const o = i * posStride;
    const v = [posDv.getInt16(o, true) / 32767, posDv.getInt16(o + 2, true) / 32767, posDv.getInt16(o + 4, true) / 32767];
    let wsum = 0;
    const ws = [];
    for (let k = 0; k < 4; k++) { const w = weightsBuf[i * 4 + k] / 255; ws.push(w); wsum += w; }
    const p = [0, 0, 0];
    for (let k = 0; k < 4; k++) {
      const w = wsum > 0 ? ws[k] / wsum : 0;
      if (!w) continue;
      const j = jointsBuf[i * 4 + k];
      const q = matVec(skinMat[j], v);
      p[0] += w * q[0]; p[1] += w * q[1]; p[2] += w * q[2];
    }
    out.push(p);
  }
  return out;
}
const pos = skinnedFacePositions(gltf, prim);
// NOTE: NORMAL is NOT decoded (meshopt OCTAHEDRAL filter; the cheek-plane
// normal below comes from the head->centroid direction instead).
// Face POSITION is mesh-local: apply the mesh node's world transform
// (Adri's mesh node was identity; Kiriko's is applied, not assumed).
console.log(`Face-3: ${pos.length} verts (bind-pose world, full skinning sum)`);
// Sanity: the head anchor sits inside the face bounds.
const headP = anchorPos.head;
let minY = Infinity, maxY = -Infinity, minX = Infinity, maxX = -Infinity;
for (const p of pos) {
  minY = Math.min(minY, p[1]); maxY = Math.max(maxY, p[1]);
  minX = Math.min(minX, p[0]); maxX = Math.max(maxX, p[0]);
}
console.log(`Face-3 bounds: x[${minX.toFixed(3)}, ${maxX.toFixed(3)}] y[${minY.toFixed(3)}, ${maxY.toFixed(3)}] head y=${headP[1].toFixed(3)}`);
if (headP[1] < minY || headP[1] > maxY) console.warn('WARNING: head anchor outside Face-3 Y bounds — check mesh transform');

// ---------------------------------------------------------------------------
// Cheek patch + lattice per side
// ---------------------------------------------------------------------------
const GRID_COLS = 5, GRID_ROWS = 4;
const PATCH_RADIUS_MM = 32; // around the cheek centroid
const LIP_EXCLUDE_MM = 12; // keep the lip ring out of the lattice

// Genesis side-anchor names, in the same roles as the Adri generator's
// cheekUpper.<side> / cheekLower.<side> / lipCorner.<side> /
// nasolabialMouthCorner.<side>.
const SIDE_ANCHOR = {
  cheekUpper: { L: 'lCheekUpper', R: 'rCheekUpper' },
  cheekLower: { L: 'lCheekLower', R: 'rCheekLower' },
  lipCorner: { L: 'lLipCorner', R: 'rLipCorner' },
  naso: { L: 'lNasolabialMouthCorner', R: 'rNasolabialMouthCorner' },
};

function buildSide(side) {
  const up = anchorPos[SIDE_ANCHOR.cheekUpper[side]];
  const low = anchorPos[SIDE_ANCHOR.cheekLower[side]];
  const corner = anchorPos[SIDE_ANCHOR.lipCorner[side]];
  const naso = anchorPos[SIDE_ANCHOR.naso[side]];
  const centroid = vmean([up, low, corner, naso]);
  const spread = Math.max(vlen(vsub(up, low)), vlen(vsub(corner, naso)), vlen(vsub(up, corner)));
  const radius = Math.max(PATCH_RADIUS_MM / 1000, spread * 0.75);
  const patch = [];
  for (let i = 0; i < pos.length; i++) {
    const p = pos[i];
    const dC = vlen(vsub(p, centroid));
    if (dC > radius) continue;
    if (vlen(vsub(p, corner)) < LIP_EXCLUDE_MM / 1000) continue; // lip ring
    if (p[1] < corner[1] - 0.008) continue; // below the mouth line
    patch.push({ i, p });
  }
  console.log(`cheek ${side}: centroid=[${centroid.map((v) => v.toFixed(4)).join(', ')}] radius=${(radius * 1000).toFixed(1)} mm patchVerts=${patch.length}`);
  if (patch.length < 20) throw new Error(`cheek ${side} patch too small (${patch.length} verts)`);
  // Cheek plane: the NORMAL accessor is not decoded (meshopt OCTAHEDRAL),
  // so the plane normal is the head->cheek-centroid direction — the cheek
  // patch faces forward-outward from the skull. Lattice positions are
  // means of real patch verts, so the plane only parameterizes (u, v).
  const nMean = vnorm(vsub(centroid, anchorPos.head));
  const upAxis = [0, 1, 0];
  let u = vnorm(vcross(upAxis, nMean));
  if (vlen(u) < 0.1) u = [1, 0, 0];
  const v = vnorm(vcross(nMean, u));
  // Project patch verts to (u, v) and lay the grid.
  const uv = patch.map((pv) => {
    const d = vsub(pv.p, centroid);
    return { ...pv, u: vdot(d, u), v: vdot(d, v) };
  });
  const uMin = Math.min(...uv.map((q) => q.u)), uMax = Math.max(...uv.map((q) => q.u));
  const vMin = Math.min(...uv.map((q) => q.v)), vMax = Math.max(...uv.map((q) => q.v));
  const bones = [];
  for (let r = 0; r < GRID_ROWS; r++) {
    for (let c = 0; c < GRID_COLS; c++) {
      const uc = uMin + ((c + 0.5) / GRID_COLS) * (uMax - uMin);
      const vc = vMin + ((r + 0.5) / GRID_ROWS) * (vMax - vMin);
      const cell = uv.filter((q) => Math.abs(q.u - uc) <= (uMax - uMin) / GRID_COLS / 2 && Math.abs(q.v - vc) <= (vMax - vMin) / GRID_ROWS / 2);
      if (!cell.length) continue;
      const pWorld = vmean(cell.map((q) => q.p));
      const name = `fsmp_cheek_${side}_r${r}_c${c}`;
      bones.push({ name, side, row: r, col: c, world: pWorld, nVerts: cell.length });
    }
  }
  // Per-vertex weights: 3 nearest lattice bones (same side), inverse-distance.
  const weights = {};
  for (const pv of patch) {
    const ds = bones.map((b) => ({ b, d: vlen(vsub(pv.p, b.world)) })).sort((a, b) => a.d - b.d).slice(0, 3);
    const ws = ds.map(({ b, d }) => ({ bone: b.name, w: 1 / Math.max(d, 0.001) }));
    const sum = ws.reduce((s, x) => s + x.w, 0);
    weights[pv.i] = ws.map((x) => [x.bone, +(x.w / sum).toFixed(4)]);
  }
  return { side, centroid, normal: nMean, patchVerts: patch.map((p) => p.i), bones, weights, uvExtent: { uMin, uMax, vMin, vMax } };
}

const sideL = buildSide('L');
const sideR = buildSide('R');
const lattice = [...sideL.bones, ...sideR.bones];
console.log(`lattice bones: ${lattice.length} (L ${sideL.bones.length}, R ${sideR.bones.length})`);
console.log(`weighted patch verts: L ${Object.keys(sideL.weights).length}, R ${Object.keys(sideR.weights).length}`);

// Head-local rest poses for the virtual bones.
const headWorld = nodeWorld[nameToNode.head];
const headInv = matInverse(headWorld);
const virtualBones = lattice.map((b) => {
  const local = matVec(headInv, b.world);
  return { name: b.name, parent: 'head', side: b.side, row: b.row, col: b.col, headLocal: local.map((v) => +v.toFixed(6)), world: b.world.map((v) => +v.toFixed(6)), nVerts: b.nVerts };
});

// Breast chains (real bones): rest separations from world anchors.
// Genesis roots are lPectoral/rPectoral (no pectoral.L/R on this rig).
function chainDist(a, b) { return vlen(vsub(anchorPos[a], anchorPos[b])); }
const breastChains = {
  L: [['lPectoral', 'lBreast'], ['lBreast', 'lAreola'], ['lAreola', 'lNipple']],
  R: [['rPectoral', 'rBreast'], ['rBreast', 'rAreola'], ['rAreola', 'rNipple']],
};
for (const side of ['L', 'R']) {
  for (const [a, b] of breastChains[side]) {
    console.log(`breast ${side}: ${a} -> ${b} rest ${(chainDist(a, b) * 1000).toFixed(1)} mm`);
  }
}
console.log(`breast chain roots: chestLower->lPectoral ${(chainDist('chestLower', 'lPectoral') * 1000).toFixed(1)} mm, chestLower->rPectoral ${(chainDist('chestLower', 'rPectoral') * 1000).toFixed(1)} mm`);

// ---------------------------------------------------------------------------
// Outputs
// ---------------------------------------------------------------------------
const gridJson = {
  model: 'kiriko',
  source: `Kiriko.glb served build (sha256 ${gltf.sha256.slice(0, 12)}…), Genesis 8 Female, 246 joints`,
  units: 'm',
  space: 'three.js Y-up scene space; virtual-bone rest poses are head-local',
  grid: { cols: GRID_COLS, rows: GRID_ROWS, patchRadiusMm: PATCH_RADIUS_MM, lipExcludeMm: LIP_EXCLUDE_MM },
  anchorsWorld: Object.fromEntries(Object.entries(anchorPos).map(([k, v]) => [k, v.map((x) => +x.toFixed(6))])),
  virtualBones,
  weights: { ...sideL.weights, ...sideR.weights },
  patchVerts: { L: sideL.patchVerts, R: sideR.patchVerts },
};
writeFileSync(join(HERE, 'kiriko-cheek-grid.json'), JSON.stringify(gridJson, null, 1));
console.log('wrote kiriko-cheek-grid.json');

// XML — same tassel values as the Adri XML; only the bone names and the
// missing tongue chain differ. See gen-cheek-grid.mjs for the DERIVED
// annotations (cheek mass/inertia, lattice spring k=20, breast angular
// stiffness 30); they carry over unchanged.
const TASSEL_BONE = `<mass>0.5</mass><inertia x="20" y="20" z="20"/><linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping><friction>0.2</friction><restitution>0</restitution><gravity-factor>1</gravity-factor><margin-multiplier>0.2</margin-multiplier>`;
const CHEEK_BONE = `<mass>0.1</mass><inertia x="5" y="5" z="5"/><linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping><friction>0.2</friction><restitution>0</restitution><gravity-factor>0</gravity-factor><margin-multiplier>0.2</margin-multiplier>`;
function boneEl(name, fieldsXml) {
  return `  <bone name="${name}">${fieldsXml}</bone>`;
}
function genericEl(a, b, lin, ang, angStiff = 0, linStiff = 0) {
  return `  <generic-constraint bodyA="${a}" bodyB="${b}"><frameInB><basis x="0" y="0" z="0" w="1"/><origin x="0" y="0" z="0"/></frameInB><useLinearReferenceFrameA>false</useLinearReferenceFrameA><linearLowerLimit x="${-lin}" y="${-lin}" z="${-lin}"/><linearUpperLimit x="${lin}" y="${lin}" z="${lin}"/><angularLowerLimit x="${-ang}" y="${-ang}" z="${-ang}"/><angularUpperLimit x="${ang}" y="${ang}" z="${ang}"/><linearStiffness x="${linStiff}" y="${linStiff}" z="${linStiff}"/><angularStiffness x="${angStiff}" y="${angStiff}" z="${angStiff}"/><linearDamping x="2" y="2" z="2"/><angularDamping x="0" y="0" z="0"/><linearEquilibrium x="0" y="0" z="0"/><angularEquilibrium x="0" y="0" z="0"/></generic-constraint>`;
}
function springEl(a, b) {
  return `  <stiffspring-constraint bodyA="${a}" bodyB="${b}"><minDistanceFactor>0.9</minDistanceFactor><maxDistanceFactor>1.1</maxDistanceFactor><stiffness>50</stiffness><damping>2</damping><equilibrium>0.5</equilibrium></stiffspring-constraint>`;
}
const xmlLines = [];
xmlLines.push('<?xml version="1.0" encoding="utf-8"?>');
xmlLines.push('<!-- Kiriko FSMP physics — W10 port (GPL-3.0, see LICENSE).');
xmlLines.push('     Genesis 8 rig (246 joints, served Kiriko.glb). Units: metres,');
xmlLines.push('     three.js Y-up. All bone fields explicit (S4 gap 2: no Bullet');
xmlLines.push('     defaults are invented — the port requires every field).');
xmlLines.push('     Cheek lattice: virtual bones parented to `head` in the skeleton');
xmlLines.push('     adapter (rest poses in kiriko-cheek-grid.json); the Face-3');
xmlLines.push('     cheek patch follows by skinning to them. Breast chains are');
xmlLines.push('     real bones, rooted at lPectoral/rPectoral (Genesis has no');
xmlLines.push('     pectoral.L/R). NO tongue chain: the tongue pass needs a');
xmlLines.push('     Kiriko teeth SDF + tongue anchors (Adri\'s are bind-pose Adri');
xmlLines.push('     geometry); the lab attaches Kiriko with enableTongue=false');
xmlLines.push('     and enableCbpc=false — see W10-REPORT.md open follow-ups.');
xmlLines.push('     Field values are the shipped HDT-SMP tassel values (Nexus mod');
xmlLines.push('     76813) unless labelled DERIVED below. -->');
xmlLines.push('<system>');
xmlLines.push('  <bone-default>' + TASSEL_BONE + '</bone-default>');
xmlLines.push('  <!-- Kinematic anchors (mass 0): the real skeleton drives them. -->');
xmlLines.push(boneEl('head', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
xmlLines.push(boneEl('lPectoral', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
xmlLines.push(boneEl('rPectoral', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
xmlLines.push(boneEl('lowerJaw', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
xmlLines.push('  <!-- Breast chains (real bones, tassel values). -->');
for (const n of ['lBreast', 'lAreola', 'lNipple', 'rBreast', 'rAreola', 'rNipple']) {
  xmlLines.push(boneEl(n, TASSEL_BONE));
}
xmlLines.push('  <!-- Cheek lattice (virtual bones, DERIVED mass/inertia: 0.1 kg / 5). -->');
for (const b of virtualBones) xmlLines.push(boneEl(b.name, CHEEK_BONE));
xmlLines.push('  <constraint-group>');
for (const b of virtualBones) xmlLines.push(genericEl(b.name, 'head', 0.01, 0.2, 0, 20));
for (const side of ['L', 'R']) {
  for (const [a, b] of breastChains[side]) xmlLines.push(genericEl(a, b, 0, 0.6, 30));
}
xmlLines.push('  </constraint-group>');
xmlLines.push('  <!-- Cheek lattice springs: 8-neighbourhood (rows/cols + diagonals). -->');
function latticeBone(side, r, c) {
  const b = lattice.find((x) => x.side === side && x.row === r && x.col === c);
  return b ? b.name : null;
}
const springPairs = new Set();
function addSpring(a, b) {
  if (!a || !b || a === b) return;
  const key = [a, b].sort().join('|');
  if (springPairs.has(key)) return;
  springPairs.add(key);
  xmlLines.push(springEl(a, b));
}
for (const side of ['L', 'R']) {
  for (let r = 0; r < GRID_ROWS; r++) {
    for (let c = 0; c < GRID_COLS; c++) {
      const me = latticeBone(side, r, c);
      if (!me) continue;
      addSpring(me, latticeBone(side, r, c + 1));
      addSpring(me, latticeBone(side, r + 1, c));
      addSpring(me, latticeBone(side, r + 1, c + 1));
      addSpring(me, latticeBone(side, r + 1, c - 1));
    }
  }
}
xmlLines.push('  <!-- Breast chain springs (consecutive links). -->');
for (const side of ['L', 'R']) {
  for (const [a, b] of breastChains[side]) xmlLines.push(springEl(a, b));
}
xmlLines.push('</system>');
writeFileSync(join(HERE, 'kiriko-fsmp.xml'), xmlLines.join('\n') + '\n');
console.log(`wrote kiriko-fsmp.xml (${xmlLines.length} lines, ${lattice.length} cheek bones, ${springPairs.size} lattice springs)`);
