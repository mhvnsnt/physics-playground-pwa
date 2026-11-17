// Extract the tongue chain rest positions from the Adri GLB and the
// per-bone flesh radius from the W8W9 tongue surface (mouth.json).
//
// The tongue bones (tongue01-04) are real GLB joints; lowerJaw is their
// parent. Positions are recorded in BOTH frames:
//   - three: three.js Y-up (the W10 port's frame) — the XML + the pass
//   - blender: Blender Z-up (the W8W9 assets' frame: SDF probes, tongue
//     surface, tet mesh) — cross-checks against the SDF box.
// Conversion (verified against DEF-spine.007 head == the W10 head anchor):
//   three (x, y, z) = blender (x, z, -y).
//   blender (x, y, z) = three (x, -z, y).
//
// Radius: for each tongue bone, the median distance to its 10 nearest
// tongue-surface verts (mouth.json 'tongue' verts, Blender space) — the
// local flesh thickness around the bone. The pass treats each tongue bone
// as a sphere of this radius against the teeth SDF.

import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));
const GLB = '/home/hatch/workspace/_three-bodies-20261109/glb/Adri.glb';

function parseGlb(path) {
  const buf = readFileSync(path);
  const jsonLen = buf.readUInt32LE(12);
  const json = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
  let off = 20 + jsonLen;
  const binLen = buf.readUInt32LE(off);
  const bin = buf.subarray(off + 8, off + 8 + binLen);
  return { json, bin };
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
function nodeLocalMatrix(n) {
  if (n.matrix) return [...n.matrix];
  const t = n.translation || [0, 0, 0];
  const r = n.rotation || [0, 0, 0, 1];
  const s = n.scale || [1, 1, 1];
  const rm = quatToMat(r);
  const rs = [rm[0] * s[0], rm[1] * s[1], rm[2] * s[2], 0, rm[4] * s[0], rm[5] * s[1], rm[6] * s[2], 0, rm[8] * s[0], rm[9] * s[1], rm[10] * s[2], 0, 0, 0, 0, 1];
  return matMul([1, 0, 0, t[0], 0, 1, 0, t[1], 0, 0, 1, t[2], 0, 0, 0, 1], rs);
}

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

const NAMES = ['lowerJaw', 'tongue01', 'tongue02', 'tongue03', 'tongue04', 'ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04'];
const out = { model: 'adri', source: 'Adri.glb workhorse + W8W9 mouth.json tongue surface', bones: {} };
for (const name of NAMES) {
  const idx = nameToNode[name];
  if (idx === undefined) { console.log(`${name}: NOT IN GLB`); continue; }
  const w = nodeWorld[idx];
  const three = [w[3], w[7], w[11]];
  const blender = [three[0], -three[2], three[1]];
  out.bones[name] = { three: three.map((v) => +v.toFixed(6)), blender: blender.map((v) => +v.toFixed(6)) };
  console.log(`${name}: three=[${three.map((v) => v.toFixed(4)).join(', ')}] blender=[${blender.map((v) => v.toFixed(4)).join(', ')}]`);
}

// Radii from the W8W9 tongue surface (Blender space, 143 verts).
const mouth = JSON.parse(readFileSync('/tmp/w10-mouth.json', 'utf8'));
const surf = mouth.tongue.verts;
console.log(`tongue surface verts: ${surf.length}`);
for (const name of ['tongue01', 'tongue02', 'tongue03', 'tongue04']) {
  const b = out.bones[name];
  if (!b) continue;
  const p = b.blender;
  const ds = surf.map((v) => Math.hypot(v[0] - p[0], v[1] - p[1], v[2] - p[2])).sort((a, c) => a - c);
  const median10 = ds.slice(0, 10).sort((a, c) => a - c)[5];
  const r = median10;
  out.bones[name].radius = +r.toFixed(6);
  console.log(`${name}: radius (median dist to 10 nearest surface verts) ${(r * 1000).toFixed(1)} mm; nearest ${(ds[0] * 1000).toFixed(1)} mm`);
}

// SDF box check: are the tongue bones inside the probe grid?
const sdf = JSON.parse(readFileSync('/tmp/w10-sdf.json', 'utf8'));
const xs = [...new Set(sdf.probes.map((p) => p.p[0]))].sort((a, b) => a - b);
const ys = [...new Set(sdf.probes.map((p) => p.p[1]))].sort((a, b) => a - b);
const zs = [...new Set(sdf.probes.map((p) => p.p[2]))].sort((a, b) => a - b);
console.log(`SDF box: x [${xs[0]}, ${xs[xs.length - 1]}] y [${ys[0]}, ${ys[ys.length - 1]}] z [${zs[0]}, ${zs[zs.length - 1]}]`);
for (const name of ['tongue01', 'tongue02', 'tongue03', 'tongue04']) {
  const b = out.bones[name];
  if (!b) continue;
  const [x, y, z] = b.blender;
  const inside = x >= xs[0] && x <= xs[xs.length - 1] && y >= ys[0] && y <= ys[ys.length - 1] && z >= zs[0] && z <= zs[zs.length - 1];
  console.log(`${name}: inside SDF box: ${inside}`);
}
writeFileSync(join(HERE, 'tongue-anchors.json'), JSON.stringify(out, null, 1));
console.log('wrote tongue-anchors.json');
