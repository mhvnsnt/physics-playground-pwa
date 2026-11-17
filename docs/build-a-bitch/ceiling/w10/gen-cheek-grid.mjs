// Cheek-grid generator for the W10 FSMP port.
//
// Reads the Adri workhorse GLB, finds the Face-2 primitive (mesh[0]
// primitives[1], material "Face-2"), selects the cheek patch on each side
// from the real anchor bones' WORLD positions, lays a virtual-bone lattice
// over each patch, and writes:
//   - adri-fsmp.xml   : FSMP physics XML (cheek lattice + breast chains)
//   - cheek-grid.json : virtual-bone rest poses (head-local) + per-vertex
//                       skin weights for the runtime skinning pass
//
// The cheek mesh follows by skinning to the virtual bones, NOT by a
// soft-body mesh. Virtual bones are parented to `head` in the skeleton
// adapter (their rest pose is head-local); the XML only carries physics
// fields — rest transforms come from the skeleton, per FSMP.
//
// Units: metres, three.js Y-up scene space. The mesh node's world
// transform is identity, so Face-2 POSITION values are already world
// positions at bind pose.

import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));
const GLB = '/home/hatch/workspace/_three-bodies-20261109/glb/Adri.glb';
const W7_HOOK = [-0.040892552584409714, 1.6136609315872192, 0.0802529975771904]; // W7 cheek meta, world space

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
  return { json, bin };
}

const COMP = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const NCOMP = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };

function readAccessor(gltf, idx) {
  const acc = gltf.json.accessors[idx];
  const bv = gltf.json.bufferViews[acc.bufferView];
  const stride = bv.byteStride || NCOMP[acc.type] * COMP[acc.componentType].BYTES_PER_ELEMENT;
  const base = (bv.byteOffset || 0) + (acc.byteOffset || 0);
  const Arr = COMP[acc.componentType];
  const n = NCOMP[acc.type];
  const out = [];
  for (let i = 0; i < acc.count; i++) {
    const o = base + i * stride;
    const row = [];
    for (let k = 0; k < n; k++) row.push(new Arr(gltf.bin.buffer, gltf.bin.byteOffset + o + k * Arr.BYTES_PER_ELEMENT, 1)[0]);
    out.push(row.length === 1 ? row[0] : row);
  }
  return out;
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
function matTranspose3(m) {
  return [m[0], m[4], m[8], m[1], m[5], m[9], m[2], m[6], m[10]];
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
  inv[14] = -a[0] * a[5] * a[14] + a[0] * a[6] * a[13] + a[4] * a[1] * a[14] - a[4] * a[2] * a[13] - a[12] * a[1] * a[6] + a[12] * a[2] * a[5];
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

const ANCHORS = ['head', 'neck', 'cheekUpper.L', 'cheekUpper.R', 'cheekLower.L', 'cheekLower.R',
  'lipCorner.L', 'lipCorner.R', 'nasolabialMouthCorner.L', 'nasolabialMouthCorner.R',
  'lowerJaw', 'DEF-spine.003', 'DEF-spine.004', 'pectoral.L', 'pectoral.R',
  'lBreast', 'rBreast', 'lAreola', 'rAreola', 'lNipple', 'rNipple'];
const anchorPos = {};
for (const a of ANCHORS) anchorPos[a] = anchorWorld(a);
console.log('--- anchor world positions (m) ---');
for (const a of ANCHORS) console.log(`  ${a}: [${anchorPos[a].map((v) => v.toFixed(4)).join(', ')}]`);
// Sanity: W7 hook point vs the R cheek anchors.
const hookSide = W7_HOOK[0] < 0 ? 'R' : 'L';
console.log(`W7 hook ${JSON.stringify(W7_HOOK)} falls on the ${hookSide} side (x sign).`);
console.log(`  dist hook->lipCorner.${hookSide}: ${(vlen(vsub(W7_HOOK, anchorPos[`lipCorner.${hookSide}`])) * 1000).toFixed(1)} mm`);
console.log(`  dist hook->cheekUpper.${hookSide}: ${(vlen(vsub(W7_HOOK, anchorPos[`cheekUpper.${hookSide}`])) * 1000).toFixed(1)} mm`);
console.log(`  dist hook->cheekLower.${hookSide}: ${(vlen(vsub(W7_HOOK, anchorPos[`cheekLower.${hookSide}`])) * 1000).toFixed(1)} mm`);

// Face-2 primitive (mesh[0].primitives[1], material "Face-2").
const prim = json.meshes[0].primitives[1];
if (json.materials[prim.material].name !== 'Face-2') throw new Error('prim[1] is not Face-2');
const pos = readAccessor(gltf, prim.attributes.POSITION);
const nor = readAccessor(gltf, prim.attributes.NORMAL);
console.log(`Face-2: ${pos.length} verts`);
// Face-2 POSITION is mesh-local; the mesh node's world transform is
// identity (verified: node 727 has no TRS, parent 728 Adri Rig has none),
// so mesh-local == world. Verify the head anchor sits inside the face.
const headP = anchorPos.head;
let minY = Infinity, maxY = -Infinity, minX = Infinity, maxX = -Infinity;
for (const p of pos) {
  minY = Math.min(minY, p[1]); maxY = Math.max(maxY, p[1]);
  minX = Math.min(minX, p[0]); maxX = Math.max(maxX, p[0]);
}
console.log(`Face-2 bounds: x[${minX.toFixed(3)}, ${maxX.toFixed(3)}] y[${minY.toFixed(3)}, ${maxY.toFixed(3)}] head y=${headP[1].toFixed(3)}`);

// ---------------------------------------------------------------------------
// Cheek patch + lattice per side
// ---------------------------------------------------------------------------
const GRID_COLS = 5, GRID_ROWS = 4;
const PATCH_RADIUS_MM = 32; // around the cheek centroid
const LIP_EXCLUDE_MM = 12; // keep the lip ring out of the lattice

function buildSide(side) {
  const up = anchorPos[`cheekUpper.${side}`];
  const low = anchorPos[`cheekLower.${side}`];
  const corner = anchorPos[`lipCorner.${side}`];
  const naso = anchorPos[`nasolabialMouthCorner.${side}`];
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
    patch.push({ i, p, n: nor[i] });
  }
  console.log(`cheek ${side}: centroid=[${centroid.map((v) => v.toFixed(4)).join(', ')}] radius=${(radius * 1000).toFixed(1)} mm patchVerts=${patch.length}`);
  if (patch.length < 20) throw new Error(`cheek ${side} patch too small (${patch.length} verts)`);
  // Cheek plane: mean normal; basis u (lateral) / v (vertical) in the plane.
  const nMean = vnorm(vmean(patch.map((v) => v.n)));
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
// W7 hook check: the hook point must be inside the R patch (nearest lattice bone close).
{
  const ds = sideR.bones.map((b) => ({ b, d: vlen(vsub(W7_HOOK, b.world)) })).sort((a, b) => a.d - b.d);
  console.log(`W7 hook -> nearest R lattice bone ${ds[0].b.name}: ${(ds[0].d * 1000).toFixed(1)} mm`);
}

// Head-local rest poses for the virtual bones.
const headWorld = nodeWorld[nameToNode.head];
const headInv = matInverse(headWorld);
const virtualBones = lattice.map((b) => {
  const local = matVec(headInv, b.world);
  return { name: b.name, parent: 'head', side: b.side, row: b.row, col: b.col, headLocal: local.map((v) => +v.toFixed(6)), world: b.world.map((v) => +v.toFixed(6)), nVerts: b.nVerts };
});

// Breast chains (real bones): rest separations from world anchors.
function chainDist(a, b) { return vlen(vsub(anchorPos[a], anchorPos[b])); }
const breastChains = {
  L: [['pectoral.L', 'lBreast'], ['lBreast', 'lAreola'], ['lAreola', 'lNipple']],
  R: [['pectoral.R', 'rBreast'], ['rBreast', 'rAreola'], ['rAreola', 'rNipple']],
};
for (const side of ['L', 'R']) {
  for (const [a, b] of breastChains[side]) {
    console.log(`breast ${side}: ${a} -> ${b} rest ${(chainDist(a, b) * 1000).toFixed(1)} mm`);
  }
}
console.log(`breast chain roots: DEF-spine.003->pectoral.L ${(chainDist('DEF-spine.003', 'pectoral.L') * 1000).toFixed(1)} mm, DEF-spine.003->pectoral.R ${(chainDist('DEF-spine.003', 'pectoral.R') * 1000).toFixed(1)} mm`);

// ---------------------------------------------------------------------------
// Outputs
// ---------------------------------------------------------------------------
// Tongue chain (from gen-tongue.mjs): lowerJaw is already in anchorsWorld;
// tongue01-04 merge in here so the bench/test mock skeletons carry them.
const tongueAnchors = JSON.parse(readFileSync(join(HERE, 'tongue-anchors.json'), 'utf8'));
for (const [name, rec] of Object.entries(tongueAnchors.bones)) {
  if (name.startsWith('tongue0')) anchorPos[name] = rec.three;
}

const gridJson = {
  model: 'adri',
  source: 'Adri.glb (workhorse, sha256 fda4424e…)',
  units: 'm',
  space: 'three.js Y-up scene space; virtual-bone rest poses are head-local',
  grid: { cols: GRID_COLS, rows: GRID_ROWS, patchRadiusMm: PATCH_RADIUS_MM, lipExcludeMm: LIP_EXCLUDE_MM },
  anchorsWorld: Object.fromEntries(Object.entries(anchorPos).map(([k, v]) => [k, v.map((x) => +x.toFixed(6))])),
  w7HookCheck: { hook: W7_HOOK, side: hookSide },
  virtualBones,
  weights: { ...sideL.weights, ...sideR.weights },
  patchVerts: { L: sideL.patchVerts, R: sideR.patchVerts },
};
writeFileSync(join(HERE, 'cheek-grid.json'), JSON.stringify(gridJson, null, 1));
console.log('wrote cheek-grid.json');

// XML
const TASSEL_BONE = `<mass>0.5</mass><inertia x="20" y="20" z="20"/><linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping><friction>0.2</friction><restitution>0</restitution><gravity-factor>1</gravity-factor><margin-multiplier>0.2</margin-multiplier>`;
const CHEEK_BONE = `<mass>0.1</mass><inertia x="5" y="5" z="5"/><linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping><friction>0.2</friction><restitution>0</restitution><gravity-factor>0</gravity-factor><margin-multiplier>0.2</margin-multiplier>`;
// NOTE: cheek mass/inertia are DERIVED-AND-LABELLED (tassel values scaled
// to a small skin patch: 0.5 -> 0.1 kg, inertia 20 -> 5). gravity-factor 0
// is DELIBERATE, not a cheat: a cheek skin patch is adhered to the skull —
// its weight is borne by the underlying tissue, not by the physics
// constraint. With gravity-factor 1 the lattice sagged 13-18 mm to its
// +/-10 mm 6DoF limits under its own weight (bench 2026-11-17) and the
// face drooped; with 0 it holds rest and the tent still works because the
// finger drives the bone through collision, not gravity. The breast chains
// keep gravity-factor 1 (they genuinely hang).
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
xmlLines.push('<!-- Adri FSMP physics — W10 port (GPL-3.0, see LICENSE).');
xmlLines.push('     Units: metres, three.js Y-up. All bone fields explicit (S4 gap 2:');
xmlLines.push('     no Bullet defaults are invented — the port requires every field).');
xmlLines.push('     Cheek lattice: virtual bones parented to `head` in the skeleton');
xmlLines.push('     adapter (rest poses in cheek-grid.json); the Face-2 cheek patch');
xmlLines.push('     follows by skinning to them. Breast chains are real bones.');
xmlLines.push('     Field values are the shipped HDT-SMP tassel values (Nexus mod');
xmlLines.push('     76813) unless labelled DERIVED below. -->');
xmlLines.push('<system>');
xmlLines.push('  <bone-default>' + TASSEL_BONE + '</bone-default>');
xmlLines.push('  <!-- Kinematic anchors (mass 0): the real skeleton drives them. -->');
xmlLines.push(boneEl('head', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
// pectoral.L/R are kinematic anchors too: they are chest bones driven by
// the spine animation, and the dynamic breast chain hangs off them. (An
// earlier draft made them dynamic with nothing constraining them to the
// spine — they would have fallen under gravity, dragging the breast.)
xmlLines.push(boneEl('pectoral.L', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
xmlLines.push(boneEl('pectoral.R', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
xmlLines.push(boneEl('lowerJaw', '<mass>0</mass>' + TASSEL_BONE.replace(/<mass>0.5<\/mass>/, '')));
xmlLines.push('  <!-- Breast chains (real bones, tassel values). -->');
for (const n of ['lBreast', 'lAreola', 'lNipple', 'rBreast', 'rAreola', 'rNipple']) {
  xmlLines.push(boneEl(n, TASSEL_BONE));
}
xmlLines.push('  <!-- Tongue chain (real bones, DERIVED-AND-LABELLED). -->');
xmlLines.push('  <!-- lowerJaw is a kinematic anchor (mass 0) above. Tongue mass:');
xmlLines.push('       a human tongue is ~70 g; 4 bones -> 0.015 kg each, inertia 1.');
xmlLines.push('       gravity-factor 1 (the tongue genuinely hangs); the 6DoF');
xmlLines.push('       angular stiffness below holds the sculpt at rest. Teeth');
xmlLines.push('       collision is a port-side pass (fsmp-tongue.mjs, W8W9 SDF),');
xmlLines.push('       not an FSMP XML feature. -->');
const TONGUE_BONE = `<mass>0.015</mass><inertia x="1" y="1" z="1"/><linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping><friction>0.2</friction><restitution>0</restitution><gravity-factor>1</gravity-factor><margin-multiplier>0.2</margin-multiplier>`;
for (const n of ['tongue01', 'tongue02', 'tongue03', 'tongue04']) xmlLines.push(boneEl(n, TONGUE_BONE));
xmlLines.push('  <!-- Cheek lattice (virtual bones, DERIVED mass/inertia: 0.1 kg / 5). -->');
for (const b of virtualBones) xmlLines.push(boneEl(b.name, CHEEK_BONE));
xmlLines.push('  <constraint-group>');
// Cheek virtual bone -> head: 6DoF, linear +/-10 mm (the tent needs the
// travel), angular +/-0.2 rad (tighter than the tassel default: the frame
// offset from the bone origin is ~10 cm, so a loose angular limit lets
// rotation swing the frame point by centimetres and softens the hold).
// linearStiffness 20 (DERIVED-AND-LABELLED): a spring toward the rest
// position. With stiffness 0 the bone is FREE inside its +/-10 mm box
// (the limit only engages past the box) and the lattice as a whole drifts
// as a unit — after an 8 mm poke the neighbours were still 4.2 mm out at
// 3 s. k=20 on a 0.1 kg bone gives ~0.4 s return. The tassel file uses 0
// because tassels hang free; a cheek patch glued to the skull needs the
// restoring spring.
for (const b of virtualBones) xmlLines.push(genericEl(b.name, 'head', 0.01, 0.2, 0, 20));
// Breast chain links: 6DoF, translation locked, swing +/-0.6 rad.
// angularStiffness 30 (DERIVED-AND-LABELLED): a spring toward the rest
// angle so the chain holds the sculpt at rest instead of creeping down to
// a pendulum hang (bench: 20 mm nipple droop over 10 s with stiffness 0).
// 30 N*m/rad holds the ~0.74 N*m gravity torque to ~1.4 deg while still
// letting the chain swing when hit — the jiggle test below confirms it.
for (const side of ['L', 'R']) {
  for (const [a, b] of breastChains[side]) xmlLines.push(genericEl(a, b, 0, 0.6, 30));
}
// Tongue chain links: 6DoF, translation locked, swing +/-0.6 rad,
// angularStiffness 10 (DERIVED-AND-LABELLED): holds the ~0.15 N tongue
// weight to a small angle while letting the tongue flex when it slides.
for (const [a, b] of [['lowerJaw', 'tongue01'], ['tongue01', 'tongue02'], ['tongue02', 'tongue03'], ['tongue03', 'tongue04']]) {
  xmlLines.push(genericEl(a, b, 0, 0.6, 10));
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
xmlLines.push('  <!-- Tongue chain springs (consecutive links). -->');
for (const [a, b] of [['lowerJaw', 'tongue01'], ['tongue01', 'tongue02'], ['tongue02', 'tongue03'], ['tongue03', 'tongue04']]) xmlLines.push(springEl(a, b));
xmlLines.push('</system>');
writeFileSync(join(HERE, 'adri-fsmp.xml'), xmlLines.join('\n') + '\n');
console.log(`wrote adri-fsmp.xml (${xmlLines.length} lines, ${lattice.length} cheek bones, ${springPairs.size} lattice springs)`);
