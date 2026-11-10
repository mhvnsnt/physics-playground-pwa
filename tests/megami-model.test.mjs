// Megami served GLB — load-correctness + real-animation regression test (2026-11-10).
//
// Why this exists: PR #104 (dcf0ea7) shipped a Megami.glb whose meshopt
// encode was followed by an "inverse-bind repair" that forced every skin to
// K = JointWorld x IBM = I. With KHR_mesh_quantization the per-mesh
// dequantisation frame lives in K, so forcing K = I collapsed every mesh to
// its normalised [-1,1] box: the body rendered as a shapeless black cluster
// around the floor. It stayed invisible in-game only because the viewer's
// no-statue gate hid her (0 clips -> named gap). This test decodes the
// SHIPPED bytes with the game's own vendored meshopt decoder and checks the
// two things that actually broke:
//   1. bind consistency + placement: K is constant across every weighted
//      joint of a skin (the WH bindcheck instrument, docs/handoffs/
//      PARVATI-V4-ATTIRE1-LANDING-2026-11-09.md in Western Heart), and the
//      bind-pose body (K applied to POSITION) spans the skeleton's height
//      and sits over its feet - a unit-box collapse fails this.
//   2. real animation: MegamiIdle + MegamiWalk exist, and their keyframe
//      VALUES move the arm and leg chains (same thresholds as
//      lab/core/anim-stack.js), so the Models viewer's no-statue gate
//      passes on real data, not a flag.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { createRequire } from 'node:module';
import { MeshoptDecoder } from '../vendor/three/meshopt_decoder.mjs';
const req = createRequire(import.meta.url);
const THREE = req('../vendor/three/three.min.js');

// Two registry entries share this contract (2026-11-10, owner t71):
//  - "Megami" = the new default look: WH Angel default body v4 (customization/profiles/megami-angel.json),
//    476 morphs = the 474 Daz morphs + AngelFace + AngelBody; AngelFace ships at default weight 0
//    (WH face hold), AngelBody at 1 (the registered body).
//  - "Megami (Parvati attire and face)" = WH attire1 (PR #1694), 474 morphs.
const MODELS = [
  { label: 'Megami (default, Angel body v4)', file: '../examples/megami/Megami_default_angel_v4.glb', morphs: 474 + 2,
    defaults: { AngelFace: 0, AngelBody: 1 },
    // AngelAfro: no afro ships until a fitted build passes the WH hair-fit gate (docs/megami-afro-attach-audit-2026-11-10.md).
    // Bare default look: the outfit + rejected straight-hair pieces WH's own v4 stage hides are not shipped.
    absentNodes: ['AngelAfro', 'Goggles', 'Full', 'AngelHairScalpCap', 'AngelHairStraight', 'AngelHeadband', 'Bottom', 'Gaunlet', 'Shoes', 'Top'],
    presentNodes: ['Parvati Mesh', 'Hair.001', 'Eyebrow', 'Eyelashes'] },
  { label: 'Megami (Parvati attire and face)', file: '../examples/megami/Megami.glb', morphs: 474, defaults: {}, absentNodes: [], presentNodes: [] },
];
const PAGES_CAP = 25 * 1024 * 1024;

function parseGlb(buf) {
  const jsonLen = buf.readUInt32LE(12);
  const json = JSON.parse(buf.subarray(20, 20 + jsonLen).toString('utf8'));
  const binLen = buf.readUInt32LE(20 + jsonLen);
  const bin = buf.subarray(28 + jsonLen, 28 + jsonLen + binLen);
  return { json, bin };
}
const COMP = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const NCOMP = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const NORM = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };

function makeReader(json, bin) {
  const views = new Map();
  function view(i) {
    if (views.has(i)) return views.get(i);
    const bv = json.bufferViews[i];
    const ext = bv.extensions && bv.extensions.EXT_meshopt_compression;
    let bytes;
    if (ext) {
      const src = bin.subarray(ext.byteOffset || 0, (ext.byteOffset || 0) + ext.byteLength);
      bytes = new Uint8Array(ext.count * ext.byteStride);
      MeshoptDecoder.decodeGltfBuffer(bytes, ext.count, ext.byteStride, src, ext.mode, ext.filter || 'NONE');
      bytes = { u8: bytes, stride: ext.byteStride };
    } else {
      const o = bv.byteOffset || 0;
      bytes = { u8: new Uint8Array(bin.buffer, bin.byteOffset + o, bv.byteLength), stride: bv.byteStride || 0 };
    }
    views.set(i, bytes);
    return bytes;
  }
  // Returns Float64Array of count*n values, normalised ints mapped to floats.
  return function accessor(ai) {
    const a = json.accessors[ai], n = NCOMP[a.type], C = COMP[a.componentType];
    const out = new Float64Array(a.count * n);
    if (a.bufferView !== undefined) readInto(a, out, n, C);
    if (a.sparse) { // glTF sparse accessor: base (or zeros) + listed overrides
      const sp = a.sparse, ic = COMP[sp.indices.componentType];
      const idx = readRaw({ bufferView: sp.indices.bufferView, byteOffset: sp.indices.byteOffset, componentType: sp.indices.componentType, count: sp.count, type: 'SCALAR' }, 1, ic);
      const val = readRaw({ bufferView: sp.values.bufferView, byteOffset: sp.values.byteOffset, componentType: a.componentType, normalized: a.normalized, count: sp.count, type: a.type }, n, C);
      for (let i = 0; i < sp.count; i++) for (let k = 0; k < n; k++) out[idx[i] * n + k] = val[i * n + k];
    }
    return out;
  };
  function readRaw(a, n, C) { const o = new Float64Array(a.count * n); readInto(a, o, n, C); return o; }
  function readInto(a, out, n, C) {
    const v = view(a.bufferView), es = C.BYTES_PER_ELEMENT;
    const stride = v.stride || n * es;
    const dv = new DataView(v.u8.buffer, v.u8.byteOffset, v.u8.byteLength);
    const base = a.byteOffset || 0;
    const get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
    for (let i = 0; i < a.count; i++) for (let k = 0; k < n; k++) {
      let x = dv[get](base + i * stride + k * es, true);
      if (a.normalized) x = Math.max(x / NORM[a.componentType], -1);
      out[i * n + k] = x;
    }
  }
}

await MeshoptDecoder.ready;
for (const M of MODELS) {
const FILE = new URL(M.file, import.meta.url);
const buf = readFileSync(FILE);
const { json, bin } = parseGlb(buf);
const acc = makeReader(json, bin);

// Node world matrices from TRS (bind pose = authored node transforms).
const parent = new Array(json.nodes.length).fill(-1);
json.nodes.forEach((n, i) => (n.children || []).forEach(c => { parent[c] = i; }));
const world = [];
function nodeWorld(i) {
  if (world[i]) return world[i];
  const n = json.nodes[i], m = new THREE.Matrix4();
  if (n.matrix) m.fromArray(n.matrix);
  else m.compose(new THREE.Vector3(...(n.translation || [0, 0, 0])), new THREE.Quaternion(...(n.rotation || [0, 0, 0, 1])), new THREE.Vector3(...(n.scale || [1, 1, 1])));
  world[i] = parent[i] >= 0 ? nodeWorld(parent[i]).clone().multiply(m) : m;
  return world[i];
}
const byName = {};
json.nodes.forEach((n, i) => { byName[n.name] = i; });

test(M.label + ': fits the Cloudflare Pages per-file cap', () => {
  assert.ok(statSync(FILE).size < PAGES_CAP, 'size ' + statSync(FILE).size);
});

test(M.label + ': Daz morph targets survive (face/tongue mapping contract)', () => {
  const names = new Set();
  json.meshes.forEach(m => ((m.extras && m.extras.targetNames) || []).forEach(t => names.add(t)));
  assert.equal(names.size, M.morphs);
  for (const t of ['ZMouth Open Vertical', 'ZTongue Length']) assert.ok(names.has(t), t);
});

test(M.label + ': every skin is bind-consistent (K = JW x IBM constant across weighted joints)', () => {
  let skinsChecked = 0;
  json.skins.forEach((s, si) => {
    const ibm = acc(s.inverseBindMatrices);
    let K0 = null, worst = 0;
    s.joints.forEach((j, k) => {
      const K = nodeWorld(j).clone().multiply(new THREE.Matrix4().fromArray(Array.from(ibm.subarray(k * 16, k * 16 + 16))));
      if (!K0) { K0 = K; return; }
      for (let e = 0; e < 16; e++) worst = Math.max(worst, Math.abs(K.elements[e] - K0.elements[e]));
    });
    assert.ok(worst < 1e-3, `skin ${si}: K varies by ${worst}`);
    skinsChecked++;
  });
  assert.ok(skinsChecked >= 1);
});

test(M.label + ': bind-pose body spans the skeleton (no unit-box collapse) and stands over its feet', () => {
  const hips = nodeWorld(byName.Hips).elements, head = nodeWorld(byName.Head).elements;
  const lf = nodeWorld(byName.LeftFoot).elements;
  const skelTop = head[13], skelFoot = lf[13];
  let best = null; // union bbox
  json.nodes.forEach((n, ni) => {
    if (n.mesh === undefined || n.skin === undefined) return;
    const s = json.skins[n.skin], ibm = acc(s.inverseBindMatrices);
    const K = nodeWorld(s.joints[0]).clone().multiply(new THREE.Matrix4().fromArray(Array.from(ibm.subarray(0, 16))));
    const v = new THREE.Vector3(); let minY = Infinity, maxY = -Infinity, cnt = 0;
    const mesh = json.meshes[n.mesh];
    mesh.primitives.forEach(p => {
      // Positions at the file's DEFAULT morph weights (what the viewer shows first):
      // the Angel build's body/height lives in the AngelBody target (default weight 1).
      const P = acc(p.attributes.POSITION);
      (p.targets || []).forEach((t, ti) => {
        const w = (mesh.weights || [])[ti] || 0;
        if (!w || t.POSITION === undefined) return;
        const D = acc(t.POSITION);
        for (let i = 0; i < P.length; i++) P[i] += w * D[i];
      });
      for (let i = 0; i < P.length; i += 3) { v.set(P[i], P[i + 1], P[i + 2]).applyMatrix4(K); minY = Math.min(minY, v.y); maxY = Math.max(maxY, v.y); cnt++; }
    });
    if (!best) best = { name: 'all skinned meshes', cnt: 0, minY: Infinity, maxY: -Infinity };
    best.cnt += cnt; best.minY = Math.min(best.minY, minY); best.maxY = Math.max(best.maxY, maxY);
  });
  // Union of every skinned mesh in bind pose: must reach from the floor to
  // just above the head (hair/goggles), never a [-1,1] box around the origin.
  assert.ok(best.minY < skelFoot + 0.05 && best.minY > -0.1, `${best.name} minY ${best.minY} vs foot ${skelFoot}`);
  assert.ok(best.maxY > skelTop && best.maxY < skelTop + 0.4, `${best.name} maxY ${best.maxY} vs head ${skelTop}`);
  assert.ok(hips[13] > best.minY && hips[13] < best.maxY);
});

test(M.label + ': default morph weights (face hold / registered body)', () => {
  for (const [nm, want] of Object.entries(M.defaults)) {
    let seen = 0;
    json.meshes.forEach(m => {
      const t = (m.extras && m.extras.targetNames) || [], i = t.indexOf(nm);
      if (i < 0) return;
      seen++;
      assert.equal((m.weights || [])[i] || 0, want, `${m.name}:${nm}`);
    });
    assert.ok(seen > 0, nm + ' target missing');
  }
});

test(M.label + ': shipped look (bare default drops outfit pieces; variant untouched)', () => {
  const names = new Set(json.nodes.map(n => n.name));
  for (const n of M.absentNodes) assert.ok(!names.has(n), n + ' should not ship');
  for (const n of M.presentNodes) assert.ok(names.has(n), n + ' missing');
});

function trackMoves(chName, path, clip) {
  const ch = clip.channels.find(c => json.nodes[c.target.node].name === chName && c.target.path === path);
  if (!ch) return false;
  const out = acc(clip.samplers[ch.sampler].output), n = path === 'rotation' ? 4 : 3;
  const eps = path === 'rotation' ? 0.02 : 0.002;
  for (let c = 0; c < n; c++) {
    let mn = Infinity, mx = -Infinity;
    for (let i = c; i < out.length; i += n) { mn = Math.min(mn, out[i]); mx = Math.max(mx, out[i]); }
    if (mx - mn > eps) return true;
  }
  return false;
}

test(M.label + ': MegamiIdle + MegamiWalk are real clips that move arms, knees and hips', () => {
  const clips = Object.fromEntries((json.animations || []).map(a => [a.name, a]));
  for (const nm of ['MegamiIdle', 'MegamiWalk']) {
    const c = clips[nm];
    assert.ok(c, nm + ' missing');
    for (const b of ['LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg']) assert.ok(trackMoves(b, 'rotation', c), `${nm}: ${b} flat`);
  }
  // MHX deform helpers parented to the UPPER limb must be keyed, or the knee
  // and elbow never bend in the skin.
  for (const b of ['shin.bend.L', 'shin.bend.R']) assert.ok(trackMoves(b, 'rotation', clips.MegamiWalk), b + ' flat in walk');
});

// Grounding: evaluate the real clips on the real node graph (THREE.AnimationMixer,
// keyframes decoded from the shipped bytes) and measure the deform foot/toe
// joints against their bind height. Catches a foot axis flip (measured
// 2026-11-10 before the delta-foot fix: toe joint +4.0 cm off the floor in idle).
function buildRig() {
  const objs = json.nodes.map(n => {
    const o = new THREE.Object3D(); o.name = n.name;
    if (n.matrix) new THREE.Matrix4().fromArray(n.matrix).decompose(o.position, o.quaternion, o.scale);
    else { o.position.fromArray(n.translation || [0, 0, 0]); o.quaternion.fromArray(n.rotation || [0, 0, 0, 1]); o.scale.fromArray(n.scale || [1, 1, 1]); }
    return o;
  });
  const root = new THREE.Object3D();
  json.nodes.forEach((n, i) => (n.children || []).forEach(c => objs[i].add(objs[c])));
  objs.forEach((o, i) => { if (parent[i] < 0) root.add(o); });
  return { root, objs };
}
function toClip(a) {
  const P = { rotation: 'quaternion', translation: 'position', scale: 'scale' };
  const tracks = [];
  a.channels.forEach(ch => {
    if (!P[ch.target.path]) return;
    const s = a.samplers[ch.sampler], times = Float32Array.from(acc(s.input)), vals = Float32Array.from(acc(s.output));
    const nm = json.nodes[ch.target.node].name + '.' + P[ch.target.path];
    tracks.push(ch.target.path === 'rotation' ? new THREE.QuaternionKeyframeTrack(nm, times, vals) : new THREE.VectorKeyframeTrack(nm, times, vals));
  });
  return new THREE.AnimationClip(a.name, -1, tracks);
}
test(M.label + ': clips keep the feet on the floor (deform foot/toe joints vs bind height)', () => {
  const { root, objs } = buildRig();
  root.updateMatrixWorld(true);
  const pick = nm => objs.find(o => o.name === nm);
  const bones = ['LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase'].map(pick);
  const y = o => new THREE.Vector3().setFromMatrixPosition(o.matrixWorld).y;
  const bindToe = Math.min(y(bones[2]), y(bones[3])), bindAnkle = Math.min(y(bones[0]), y(bones[1]));
  const mixer = new THREE.AnimationMixer(root);
  for (const a of json.animations) {
    mixer.stopAllAction();
    const clip = toClip(a), act = mixer.clipAction(clip); act.play();
    let minToe = Infinity, maxLowToe = -Infinity, minAnkle = Infinity;
    for (let i = 0; i <= 24; i++) {
      mixer.setTime(clip.duration * i / 24); root.updateMatrixWorld(true);
      const toe = Math.min(y(bones[2]), y(bones[3])), ankle = Math.min(y(bones[0]), y(bones[1]));
      minToe = Math.min(minToe, toe); maxLowToe = Math.max(maxLowToe, toe); minAnkle = Math.min(minAnkle, ankle);
    }
    // Never sinks more than 1.5 cm below bind; the planted foot never hovers.
    assert.ok(minToe > bindToe - 0.015, `${a.name}: toe sinks to ${minToe.toFixed(3)} (bind ${bindToe.toFixed(3)})`);
    assert.ok(minAnkle > bindAnkle - 0.015, `${a.name}: ankle sinks to ${minAnkle.toFixed(3)} (bind ${bindAnkle.toFixed(3)})`);
    if (/Idle/.test(a.name)) assert.ok(maxLowToe < bindToe + 0.015, `${a.name}: planted toe hovers at ${maxLowToe.toFixed(3)}`);
    else assert.ok(minToe < bindToe + 0.015, `${a.name}: no frame plants a foot (lowest toe ${minToe.toFixed(3)})`);
    act.stop(); mixer.uncacheAction(clip);
  }
});
}
