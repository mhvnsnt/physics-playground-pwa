// CBPC sphere fitter for the W10 FSMP port.
//
// CBPC (methods-only — source NOT LOCATED, Nexus only; see STACK-RANKED.md
// R5 #2) fits collision spheres to the body per zone (centre + radius) so
// flesh zones collide with hands and other body parts. This is a
// clean-room own-build: spheres are fitted from the Adri GLB's own skin
// weights, in original code.
//
// Output: adri-cbpc.json —
//   spheres: [{ bone, center (bone-local), radius }] on KINEMATIC bones
//            (the sphere rides the bone's animation)
//   dynamicRadii: { boneName: radius } for the DYNAMIC physics bones
//            (cheek lattice + breast chain), fitted from the mesh
//            vertices weighted to each bone.
//
// Fitting: for a bone, take the mesh vertices whose strongest skin weight
// is that bone (JOINTS_0/WEIGHTS_0 over all 18 primitives); centre =
// weighted centroid, radius = 95th-percentile distance from the centre
// (robust to stray verts). Centres are converted to the bone's LOCAL
// space via the inverse of the bone's world matrix at bind.

import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));
const GLB = '/home/hatch/workspace/_three-bodies-20261109/glb/Adri.glb';

// --- minimal glTF reader (same math as gen-cheek-grid.mjs) ---
function parseGlb(path) {
  const buf = readFileSync(path);
  const jsonLen = buf.readUInt32LE(12);
  const json = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
  let off = 20 + jsonLen;
  const binLen = buf.readUInt32LE(off);
  const bin = buf.subarray(off + 8, off + 8 + binLen);
  return { json, bin };
}
const COMP = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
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
function quatToMat(q) {
  const [x, y, z, w] = q;
  const x2 = x + x, y2 = y + y, z2 = z + z;
  const xx = x * x2, xy = x * y2, xz = x * z2;
  const yy = y * y2, yz = y * z2, zz = z * z2;
  const wx = w * x2, wy = w * y2, wz = w * z2;
  return [1 - (yy + zz), xy - wz, xz + wy, 0, xy + wz, 1 - (xx + zz), yz - wx, 0, xz - wy, yz + wx, 1 - (xx + yy), 0, 0, 0, 0, 1];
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
  return [m[0] * v[0] + m[1] * v[1] + m[2] * v[2] + m[3], m[4] * v[0] + m[5] * v[1] + m[6] * v[2] + m[7], m[8] * v[0] + m[9] * v[1] + m[10] * v[2] + m[11]];
}
function matInverse(m) {
  const a = m, inv = new Array(16);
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
function matToQuat(m) {
  // Row-major 4x4 rotation -> {x,y,z,w}.
  const tr = m[0] + m[5] + m[10];
  let x, y, z, w;
  if (tr > 0) {
    const s = Math.sqrt(tr + 1) * 2;
    w = 0.25 * s; x = (m[9] - m[6]) / s; y = (m[2] - m[8]) / s; z = (m[4] - m[1]) / s;
  } else if (m[0] > m[5] && m[0] > m[10]) {
    const s = Math.sqrt(1 + m[0] - m[5] - m[10]) * 2;
    w = (m[9] - m[6]) / s; x = 0.25 * s; y = (m[1] + m[4]) / s; z = (m[2] + m[8]) / s;
  } else if (m[5] > m[10]) {
    const s = Math.sqrt(1 + m[5] - m[0] - m[10]) * 2;
    w = (m[2] - m[8]) / s; x = (m[1] + m[4]) / s; y = 0.25 * s; z = (m[6] + m[9]) / s;
  } else {
    const s = Math.sqrt(1 + m[10] - m[0] - m[5]) * 2;
    w = (m[4] - m[1]) / s; x = (m[2] + m[8]) / s; y = (m[6] + m[9]) / s; z = 0.25 * s;
  }
  return { x, y, z, w };
}
function nodeLocalMatrix(n) {
  if (n.matrix) return [...n.matrix];
  const t = n.translation || [0, 0, 0];
  const r = n.rotation || [0, 0, 0, 1];
  const s = n.scale || [1, 1, 1];
  const rm = quatToMat(r);
  const rs = [rm[0] * s[0], rm[1] * s[1], rm[2] * s[2], 0, rm[4] * s[0], rm[5] * s[1], rm[6] * s[2], 0, rm[8] * s[0], rm[9] * s[1], rm[10] * s[2], 0, 0, 0, 0, 1];
  return matMul([1, 0, 0, t[0], 0, 1, 0, t[1], 0, 0, 1, t[2], 0, 0, 0, 1], rs);
}
const vsub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const vlen = (a) => Math.hypot(a[0], a[1], a[2]);

// --- main ---
const gltf = parseGlb(GLB);
const { json } = gltf;
const nodeWorld = new Array(json.nodes.length).fill(null);
function walkNode(idx, parentWorld) {
  const world = parentWorld ? matMul(parentWorld, nodeLocalMatrix(json.nodes[idx])) : nodeLocalMatrix(json.nodes[idx]);
  nodeWorld[idx] = world;
  for (const c of json.nodes[idx].children || []) walkNode(c, world);
}
for (const scene of json.scenes) for (const r of scene.nodes) walkNode(r, null);
const nameToNode = {};
json.nodes.forEach((n, i) => { if (n.name) nameToNode[n.name] = i; });
const skin = json.skins[0];
const jointName = (j) => json.nodes[skin.joints[j]].name;

// Gather every skinned vertex: position + strongest joint + weight.
const verts = []; // { p, joint, w }
for (const prim of json.meshes[0].primitives) {
  const pos = readAccessor(gltf, prim.attributes.POSITION);
  const joints = readAccessor(gltf, prim.attributes.JOINTS_0);
  const weights = readAccessor(gltf, prim.attributes.WEIGHTS_0);
  for (let i = 0; i < pos.length; i++) {
    let bi = 0, bw = -1;
    for (let k = 0; k < 4; k++) {
      if (weights[i][k] > bw) { bw = weights[i][k]; bi = joints[i][k]; }
    }
    verts.push({ p: pos[i], joint: jointName(bi), w: bw });
  }
}
console.log(`verts total: ${verts.length}`);

// Centroid-spread fit (fallback for small bones): centre = weighted
// centroid of the bone's dominant verts, radius = 95th-percentile 3D
// distance. Used only when the cross-section slice has <8 verts.
function fitSphere(boneName) {
  const vs = verts.filter((v) => v.joint === boneName && v.w > 0.1);
  if (vs.length < 8) return null;
  const c = [0, 0, 0];
  for (const v of vs) { c[0] += v.p[0]; c[1] += v.p[1]; c[2] += v.p[2]; }
  c[0] /= vs.length; c[1] /= vs.length; c[2] /= vs.length;
  const ds = vs.map((v) => vlen(vsub(v.p, c))).sort((a, b) => a - b);
  const r95 = ds[Math.floor(ds.length * 0.95)];
  return { n: vs.length, center: c, radius: r95 };
}

// --- axis-based cross-section fit ---
// A CBPC sphere is a cross-section of the body at the bone: centre ON the
// bone axis (parent origin -> child origin), radius = 95th-percentile
// perpendicular distance of the middle-slice verts to the axis. A
// centroid/3D-spread fit is too fat: the upper-arm sphere (r=80 mm) and
// the breast sphere (r=93 mm) overlapped by 10 mm AT REST, which would
// push the breast off the arm before any motion.
const nodeParent = {};
json.nodes.forEach((n, i) => { for (const c of n.children || []) nodeParent[c] = i; });
function boneOrigin(idx) {
  const w = nodeWorld[idx];
  return [w[3], w[7], w[11]];
}
function boneAxis(name) {
  const idx = nameToNode[name];
  if (idx === undefined) return null;
  const pIdx = nodeParent[idx];
  const children = json.nodes[idx].children || [];
  const a = pIdx !== undefined ? boneOrigin(pIdx) : boneOrigin(idx);
  const b = children.length ? boneOrigin(children[0]) : boneOrigin(idx);
  // Axis: from the bone origin toward its child (or from its parent when
  // the bone has no child); the sphere centre is the bone origin itself.
  return { origin: boneOrigin(idx), dir: children.length ? vsub(b, boneOrigin(idx)) : vsub(boneOrigin(idx), a) };
}
function fitCrossSection(boneName) {
  const vs = verts.filter((v) => v.joint === boneName && v.w > 0.1);
  if (vs.length < 8) return null;
  const axis = boneAxis(boneName);
  if (!axis) return null;
  const dl = vlen(axis.dir);
  if (dl < 1e-6) return null;
  const d = [axis.dir[0] / dl, axis.dir[1] / dl, axis.dir[2] / dl];
  // Middle slice: t in [0.2, 0.8] of the axis length, measured from the
  // bone origin (t=0 at the origin; negative t allowed for parent-side).
  const slice = [];
  for (const v of vs) {
    const rel = vsub(v.p, axis.origin);
    const t = rel[0] * d[0] + rel[1] * d[1] + rel[2] * d[2];
    if (t < -0.02 * dl || t > 0.8 * dl) continue;
    const perp = vsub(rel, [d[0] * t, d[1] * t, d[2] * t]);
    slice.push({ t, r: vlen(perp) });
  }
  if (slice.length < 8) return null;
  const meanT = slice.reduce((s, s2) => s + s2.t, 0) / slice.length;
  const rs = slice.map((s) => s.r).sort((a, b) => a - b);
  const r95 = rs[Math.floor(rs.length * 0.95)];
  const center = [axis.origin[0] + d[0] * meanT, axis.origin[1] + d[1] * meanT, axis.origin[2] + d[2] * meanT];
  return { n: slice.length, center, radius: r95 };
}

// CBPC spheres on kinematic bones (the body the flesh collides with).
const SPHERE_BONES = [
  'DEF-upper_arm.L', 'DEF-upper_arm.R', 'DEF-forearm.L', 'DEF-forearm.R',
  'DEF-spine.002', 'DEF-spine.003', 'DEF-thigh.L', 'DEF-thigh.R',
];
const spheres = [];
for (const name of SPHERE_BONES) {
  const idx = nameToNode[name];
  if (idx === undefined) { console.log(`sphere bone ${name}: NOT IN GLB`); continue; }
  const fit = fitCrossSection(name);
  if (!fit) { console.log(`sphere bone ${name}: no verts`); continue; }
  const world = nodeWorld[idx];
  const local = matVec(matInverse(world), fit.center);
  // restPose: the bone's bind world transform, so a consumer (test, bench,
  // runtime) can build a pose provider without re-reading the GLB.
  const q = matToQuat(world);
  spheres.push({
    bone: name,
    center: local.map((v) => +v.toFixed(6)),
    radius: +fit.radius.toFixed(6),
    nVerts: fit.n,
    restPose: {
      pos: [+world[3].toFixed(6), +world[7].toFixed(6), +world[11].toFixed(6)],
      quat: { x: +q.x.toFixed(6), y: +q.y.toFixed(6), z: +q.z.toFixed(6), w: +q.w.toFixed(6) },
    },
  });
  console.log(`sphere ${name}: n=${fit.n} centerWorld=[${fit.center.map((v) => v.toFixed(3)).join(', ')}] r=${(fit.radius * 1000).toFixed(1)} mm`);
}

// Dynamic-bone radii (the flesh zones that collide).
const grid = JSON.parse(readFileSync(join(HERE, 'cheek-grid.json'), 'utf8'));
const dynamicRadii = {};
{
  // Cheek: half the mean lattice spacing (unchanged — a lattice, not a
  // body segment, so the cross-section fit does not apply).
  const bySide = {};
  for (const b of grid.virtualBones) (bySide[b.side] = bySide[b.side] || []).push(b);
  for (const side of ['L', 'R']) {
    const bs = bySide[side];
    let sum = 0, n = 0;
    for (const a of bs) for (const b of bs) {
      if (a === b) continue;
      const d = vlen(vsub(a.world, b.world));
      if (d > 0.001 && d < 0.03) { sum += d; n++; }
    }
    const spacing = n ? sum / n : 0.012;
    for (const b of bs) dynamicRadii[b.name] = +(spacing / 2).toFixed(6);
    console.log(`cheek ${side}: mean neighbour spacing ${(spacing * 1000).toFixed(1)} mm -> radius ${((spacing / 2) * 1000).toFixed(1)} mm (${bs.length} bones)`);
  }
  // Breast: MEDIAN perpendicular distance from the link axis (the
  // flesh core, not the far edge). The 95th-percentile cross-section
  // (121 mm) makes the breast sphere overlap the arm sphere by 13 mm AT
  // REST, which would shove the breast off the arm before any motion.
  // The median (~60 mm) keeps the rest gap clean and still catches a
  // real clip when the breast swings into the arm.
  for (const name of ['lBreast', 'rBreast', 'lAreola', 'rAreola', 'lNipple', 'rNipple']) {
    const vs = verts.filter((v) => v.joint === name && v.w > 0.1);
    const axis = boneAxis(name);
    let r = null;
    if (axis && vs.length >= 8) {
      const dl = vlen(axis.dir);
      const d = [axis.dir[0] / dl, axis.dir[1] / dl, axis.dir[2] / dl];
      const rs = [];
      for (const v of vs) {
        const rel = vsub(v.p, axis.origin);
        const t = rel[0] * d[0] + rel[1] * d[1] + rel[2] * d[2];
        const perp = vsub(rel, [d[0] * t, d[1] * t, d[2] * t]);
        rs.push(vlen(perp));
      }
      rs.sort((a, b) => a - b);
      r = rs[Math.floor(rs.length * 0.5)];
    }
    if (r === null || r === undefined) {
      const fit = fitSphere(name);
      if (!fit) { console.log(`breast radius ${name}: no verts`); continue; }
      r = fit.radius;
    }
    dynamicRadii[name] = +r.toFixed(6);
    console.log(`breast radius ${name}: n=${vs.length} r=${(r * 1000).toFixed(1)} mm (median)`);
  }
}

const out = {
  model: 'adri',
  source: 'Adri.glb (workhorse) — spheres fitted from skin weights; kinematic spheres 95th-percentile cross-section, dynamic breast radii median (flesh core)',
  units: 'm',
  space: 'sphere centres are bone-LOCAL (they ride the bone); dynamic radii are in metres',
  spheres,
  dynamicRadii,
  // Pairs that never collide: the breast chain is ANCHORED to the chest
  // (pectoral / DEF-spine.003) and sits on the belly sphere at rest — a
  // chest/belly sphere would shove the breast off the body before any
  // motion. FSMP's own mechanism is <no-collide-with-bone> (S3 §1.5);
  // this is the CBPC equivalent. The cheek excludes nothing (no head
  // sphere in the asset; the arms are its real collision partner).
  excludes: {
    lBreast: ['DEF-spine.003', 'DEF-spine.002'],
    rBreast: ['DEF-spine.003', 'DEF-spine.002'],
    lAreola: ['DEF-spine.003', 'DEF-spine.002'],
    rAreola: ['DEF-spine.003', 'DEF-spine.002'],
    lNipple: ['DEF-spine.003', 'DEF-spine.002'],
    rNipple: ['DEF-spine.003', 'DEF-spine.002'],
  },
};
writeFileSync(join(HERE, 'adri-cbpc.json'), JSON.stringify(out, null, 1));
console.log(`wrote adri-cbpc.json (${spheres.length} spheres, ${Object.keys(dynamicRadii).length} dynamic radii)`);
