// Node XPBD run v2: landed W8 tongue solver as a PER-FRAME PROJECTOR on the
// hook clip's kinematic (v3) pose.
// Per frame: (1) seed tet nodes from the v3 pose (nearest-bone skinning from
// bone_matrices.json); (2) set world.rest = seeded pose + anchors (k=0.3) so
// the solver HOLDS the kinematic pose (without anchors the edge/tet rest
// lengths, which are bind lengths, retract the tongue 34mm back to bind —
// measured in v1); (3) driveTongue(clip tx*) reshapes edge rest lengths
// toward the channel pose; (4) step with jaw-angle-matched teeth SDF
// (buildMouthSDFs, J(theta)) + lip capsules (lower jaw-rotated per frame).
// Metrics use the W8 test's own acceptance metric: EXACT closest-point
// clearance (teethGrid.closestPoint - particle radius) + lip-capsule
// clearance. Signed-SDF distance is NOT used (test comment: sign artifact).
// Pinned root nodes are re-based to their jaw-rotated rest positions each
// frame (the root rides the jaw; pinning at bind would fight the jaw by 30deg).
// REBUILT 2026-11-18 after the ~01:37 UTC VM reboot wiped /tmp (original lost).
// Canonical copy lives in the lane workdir; /tmp holds a symlink to it.
// Includes the 20-frame checkpoint writes (a killed run leaves a resumable partial).
import { readFileSync, writeFileSync } from 'node:fs';
import { buildTongueWorld, driveTongue, buildMouthSDFs, buildLipCapsules, skinTongue } from './w8w9/xpbd-tongue.mjs';
import { createHydrostatDriver } from './honeybebou-tongue-drive.mjs';

// RUN #5 (Lane B, 2026-11-18) — fixes A + B vs run #4:
//   (A) volume-preserving seed: per-station hydrostat narrowing of the
//       seeded nodes (s = 1/sqrt(λ), λ = measured bone-chain stretch).
//   (B) hydrostat-consistent activation: the old protrusion driver (transverse
//       shortening only, longitudinal rests at bind) is REPLACED by the
//       hydrostat driver — per-edge λ from the bone chain, rests set to the
//       exact volume-preserving lengths. The old driver is NOT called here.
//   Everything else (anchors k=0.3, SDF teeth, lip capsules, 2-step frames,
//   20-frame checkpoints) is identical to run #4, so run #5 is a clean
//   A/B comparison against run #4's recorded numbers.

const W = '/tmp/honey-tongue/';
const tet = JSON.parse(readFileSync(W + 'w8w9/adri-tongue-tet.json', 'utf8'));
const mouth = JSON.parse(readFileSync(W + 'w8w9/adri-mouth.json', 'utf8'));
const clip = JSON.parse(readFileSync('/home/hatch/workspace/_honeybebou-face-20261117/render/hook-www/clip.json', 'utf8'));
const boneMats = JSON.parse(readFileSync(W + 'bone_matrices_honey.json', 'utf8'));
const raw = JSON.parse(readFileSync(W + 'tongue_eval_honey.json', 'utf8'));
const ANCHOR_K = +(process.env.ANCHOR_K || 0.3);

const BONES = ['tongue01', 'tongue02', 'tongue03', 'tongue04'];
// SEEDING FIX (Lane 3, 2026-11-17): the ik chain is EXCLUDED. The ik bones
// weight ZERO of the 143 surface verts (JOINTS_0/WEIGHTS_0: tongue01-04,
// lowerTeeth, lowerJaw, DEF-spine.007 only) and they DIVERGE from the tongue
// chain under jaw rotation (measured f0: ik_tongue04 disp 70.8 mm vs
// tongue04 120.9 mm — the ik chain does not ride the jaw). Including them
// made the tip node skin to ik_tongue04/ik_tongue03 and seeded the tip
// 68-71 mm short of the kinematic pose (seedTipErrMax 70.7 mm on the first
// run). With the ik chain out, the tip skins to tongue04/tongue03 — the
// chain that actually drives the mesh. The hook lane's runner had the same
// flaw (their smoke seedTipErrMax was 22.1 mm); this corrects it here.
const ALLB = [...BONES, 'lowerJaw', 'lowerTeeth'];
const rest = boneMats.rest;

// Smooth 2-bone LBS skinning: nearest-bone rigid assignment TEARS the tet
// (seed volume +73% vs bind in v1) because adjacent nodes ride bones that
// rotate up to 0.4 rad apart. Each node blends its 2 nearest bones by
// inverse distance, so the deformation is smooth across bone boundaries.
const nodeRest = tet.nodes;
const nodeSkin = []; // per node: [[boneIdx, w], [boneIdx, w]]
for (let i = 0; i < nodeRest.length; i++) {
  const ds = ALLB.map((b, bi) => {
    const p = rest[b].pBlender;
    return [bi, Math.hypot(nodeRest[i][0] - p[0], nodeRest[i][1] - p[1], nodeRest[i][2] - p[2])];
  }).sort((a, b) => a[1] - b[1]);
  const w0 = 1 / Math.max(ds[0][1], 0.002), w1 = 1 / Math.max(ds[1][1], 0.002);
  nodeSkin.push([[ds[0][0], w0 / (w0 + w1)], [ds[1][0], w1 / (w0 + w1)]]);
}
const nodeBone = new Int32Array(tet.nodes.length);
for (let i = 0; i < nodeRest.length; i++) nodeBone[i] = nodeSkin[i][0][0];
const tongue = buildTongueWorld(tet, {});
const { world, edgeList } = tongue;
const { drive: hydrostat } = createHydrostatDriver(tongue);
// FIX (A) — bind-space chain axes (positions only, no rotation
// conventions): per bone, the direction to its neighbour(s) along the
// chain. A node's rest offset from its primary bone's rest position is
// decomposed along this axis; the transverse part is scaled by
// s = 1/sqrt(λ_station) before skinning, so the seeded tet is
// volume-preserving instead of +132% fat.
const BONE_AXIS = {};
{
  const rp = (b) => rest[b].pBlender;
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const norm = (v) => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
  BONE_AXIS.tongue01 = norm(sub(rp('tongue02'), rp('tongue01')));
  BONE_AXIS.tongue02 = norm(sub(rp('tongue03'), rp('tongue01')));
  BONE_AXIS.tongue03 = norm(sub(rp('tongue04'), rp('tongue02')));
  BONE_AXIS.tongue04 = norm(sub(rp('tongue04'), rp('tongue03')));
  BONE_AXIS.lowerJaw = BONE_AXIS.tongue01;
  BONE_AXIS.lowerTeeth = BONE_AXIS.tongue01;
}
// Per-frame station λ: segment stretch starting at each bone
// (inter-bone distance in the frame / at bind). tongue04 rides the
// tongue03->04 segment; jaw/teeth are un-stretched (λ = 1).
function stationLambda(bm) {
  const d = (a, b) => Math.hypot(bm[a].pBlender[0] - bm[b].pBlender[0], bm[a].pBlender[1] - bm[b].pBlender[1], bm[a].pBlender[2] - bm[b].pBlender[2]);
  const d0 = (a, b) => Math.hypot(rest[a].pBlender[0] - rest[b].pBlender[0], rest[a].pBlender[1] - rest[b].pBlender[1], rest[a].pBlender[2] - rest[b].pBlender[2]);
  const l12 = d('tongue02', 'tongue01') / d0('tongue02', 'tongue01');
  const l23 = d('tongue03', 'tongue02') / d0('tongue03', 'tongue02');
  const l34 = d('tongue04', 'tongue03') / d0('tongue04', 'tongue03');
  return { tongue01: l12, tongue02: l23, tongue03: l34, tongue04: l34, lowerJaw: 1, lowerTeeth: 1 };
}
// root-pin nodes ride the jaw: force their skin to lowerJaw only
for (let i = 0; i < world.n; i++) if (world.invMass[i] === 0) nodeSkin[i] = [[ALLB.indexOf('lowerJaw'), 1]];
for (let i = 0; i < world.n; i++) if (world.invMass[i] !== 0) world.setAnchor(i, ANCHOR_K);

const lipCaps = buildLipCapsules(mouth);
for (const c of lipCaps) world.customSolvers.push((w, h) => c.solve(w, h));
const lowerCaps = lipCaps.filter((c) => c.zone === 'lower_lip');
const lowerBind = lowerCaps.map((c) => ({ a: [...c.a], b: [...c.b] }));

const Jrest = mouth.lowerJaw_matrix_local;
const sdfCache = new Map();
function teethGridFor(jawAngle, R, t) {
  const bucket = Math.round(jawAngle / 0.05) * 0.05;
  if (sdfCache.has(bucket)) return sdfCache.get(bucket);
  const Jt = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1]];
  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 4; c++) {
      let s = 0;
      for (let k = 0; k < 3; k++) s += R[r][k] * Jrest[k][c];
      if (c === 3) s += t[r];
      Jt[r][c] = s;
    }
  }
  const t0 = Date.now();
  const { teethGrid } = buildMouthSDFs({ ...mouth, lowerJaw_matrix_local: Jt }, { spacing: 0.003 });
  console.log(`  SDF bucket ${bucket.toFixed(2)} rad: grid ${teethGrid.n.join('x')} built in ${Date.now() - t0} ms`);
  sdfCache.set(bucket, teethGrid);
  return teethGrid;
}

function minClearance(teethGrid) {
  let m = Infinity, worst = '';
  const cp = { x: 0, y: 0, z: 0, d: 0, nx: 0, ny: 0, nz: 0 };
  const s = { d: 0, nx: 0, ny: 0, nz: 0 };
  for (let i = 0; i < world.n; i++) {
    const px = world.pos[i * 3], py = world.pos[i * 3 + 1], pz = world.pos[i * 3 + 2];
    if (teethGrid.sample(px, py, pz, s) && Math.abs(s.d) < 0.01 && teethGrid.closestPoint(px, py, pz, cp)) {
      const d = cp.d - world.radius[i];
      if (d < m) { m = d; worst = 'teeth'; }
    }
  }
  for (const c of lipCaps) {
    const abx = c.b[0] - c.a[0], aby = c.b[1] - c.a[1], abz = c.b[2] - c.a[2];
    const ab2 = abx * abx + aby * aby + abz * abz || 1e-12;
    for (let i = 0; i < world.n; i++) {
      const px = world.pos[i * 3], py = world.pos[i * 3 + 1], pz = world.pos[i * 3 + 2];
      let tt = ((px - c.a[0]) * abx + (py - c.a[1]) * aby + (pz - c.a[2]) * abz) / ab2;
      tt = Math.max(0, Math.min(1, tt));
      const qx = c.a[0] + abx * tt, qy = c.a[1] + aby * tt, qz = c.a[2] + abz * tt;
      const d = Math.hypot(px - qx, py - qy, pz - qz) - c.r - world.radius[i];
      if (d < m) { m = d; worst = 'lip:' + c.zone; }
    }
  }
  return { m, worst };
}

function applyMat(R, t, p) {
  return [
    R[0][0] * p[0] + R[0][1] * p[1] + R[0][2] * p[2] + t[0],
    R[1][0] * p[0] + R[1][1] * p[1] + R[1][2] * p[2] + t[1],
    R[2][0] * p[0] + R[2][1] * p[1] + R[2][2] * p[2] + t[2],
  ];
}

const v0 = world.restVolume();
const tip = tongue.tipNode;
const tipRest = [...nodeRest[tip]];
const rows = [];
const skins = [];
let seedTipErrMax = 0;
const tStart = Date.now();
const LIMIT = +(process.env.LIMIT || 0);
const OUT = process.env.OUT || (W + 'xpbd_eval_honey5.json');
const SKIN_OUT = process.env.SKIN_OUT || (W + 'skinned_honey5.json');
const ONLY = (process.env.FRAMES || '').split(',').filter(Boolean).map(Number);
const _frames = ONLY.length ? raw.frames.filter((f) => ONLY.includes(f.frame)) : raw.frames.slice(0, LIMIT || undefined);
for (const fr of _frames) {
  const fno = fr.frame;
  const ch = clip.frames[fno].ch;
  const bm = boneMats.frames[String(fno)];
  // FIX (A): per-node station λ (skin-weight mean of its two bones' λ),
  // then the volume-preserving narrowed rest nodes for this frame.
  const lamSt = stationLambda(bm);
  const nodeLam = new Float32Array(world.n);
  for (let i = 0; i < world.n; i++) {
    // skin-weight mean over ALL skin entries (pinned root nodes have a
    // single lowerJaw entry — nodeSkin[i][1] is undefined for them).
    let lam = 0;
    for (const [bi, w] of nodeSkin[i]) lam += w * lamSt[ALLB[bi]];
    nodeLam[i] = lam;
  }
  const narrowed = new Float32Array(world.n * 3);
  for (let i = 0; i < world.n; i++) {
    const bname = ALLB[nodeSkin[i][0][0]];
    const axis = BONE_AXIS[bname];
    const s = 1 / Math.sqrt(Math.max(1, nodeLam[i]));
    const ox = nodeRest[i][0] - rest[bname].pBlender[0];
    const oy = nodeRest[i][1] - rest[bname].pBlender[1];
    const oz = nodeRest[i][2] - rest[bname].pBlender[2];
    const along = ox * axis[0] + oy * axis[1] + oz * axis[2];
    const tx = ox - along * axis[0], ty = oy - along * axis[1], tz = oz - along * axis[2];
    narrowed[i * 3] = rest[bname].pBlender[0] + along * axis[0] + tx * s;
    narrowed[i * 3 + 1] = rest[bname].pBlender[1] + along * axis[1] + ty * s;
    narrowed[i * 3 + 2] = rest[bname].pBlender[2] + along * axis[2] + tz * s;
  }
  const seeded = new Float32Array(world.n * 3);
  for (let i = 0; i < world.n; i++) {
    let x = 0, y = 0, z = 0;
    const np = [narrowed[i * 3], narrowed[i * 3 + 1], narrowed[i * 3 + 2]];
    for (const [bi, w] of nodeSkin[i]) {
      const { R, t } = bm[ALLB[bi]];
      const p = applyMat(R, t, np);
      x += w * p[0]; y += w * p[1]; z += w * p[2];
    }
    seeded[i * 3] = x; seeded[i * 3 + 1] = y; seeded[i * 3 + 2] = z;
  }
  // Seeded width (free nodes, x-extent) — fix (A) check: the narrowed seed
  // should be THINNER than the fat run-#4 seed at the same extension.
  let sxMin = Infinity, sxMax = -Infinity;
  for (let i = 0; i < world.n; i++) {
    if (world.invMass[i] === 0) continue;
    const x = seeded[i * 3];
    if (x < sxMin) sxMin = x;
    if (x > sxMax) sxMax = x;
  }
  const widthSeedMm = (sxMax - sxMin) * 1000;
  // seeding validation: seeded tip DISPLACEMENT vs bone tip displacement
  const tipSeed = [seeded[tip * 3], seeded[tip * 3 + 1], seeded[tip * 3 + 2]];
  const dSeed = [tipSeed[0] - tipRest[0], tipSeed[1] - tipRest[1], tipSeed[2] - tipRest[2]];
  const boneRest = rest.tongue04.pBlender, boneFrame = bm.tongue04.pBlender;
  const dBone = [boneFrame[0] - boneRest[0], boneFrame[1] - boneRest[1], boneFrame[2] - boneRest[2]];
  const tipErr = Math.hypot(dSeed[0] - dBone[0], dSeed[1] - dBone[1], dSeed[2] - dBone[2]) * 1000;
  if (tipErr > seedTipErrMax) seedTipErrMax = tipErr;
  world.pos.set(seeded);
  world.prev.set(seeded);
  world.rest.set(seeded);
  for (let i = 0; i < world.n * 3; i++) world.vel[i] = 0;
  const volSeeded = world.totalVolume();
  const jawR = bm.lowerJaw.R, jawT = bm.lowerJaw.t;
  const teethGrid = teethGridFor(bm.jawAngleRad, jawR, jawT);
  world.sdfs = [];
  world.addSDF(teethGrid, 0.04, 0.0, 'closest');
  lowerCaps.forEach((c, k) => {
    const a = applyMat(jawR, jawT, lowerBind[k].a);
    const b = applyMat(jawR, jawT, lowerBind[k].b);
    c.update(a, b);
  });
  const before = minClearance(teethGrid);
  driveTongue(tongue, {
    lateral: ch.txTongueLateral ?? 0, curl: ch.txTongueCurl ?? 0,
    roll: ch.txTongueRoll ?? 0, sway: ch.txTongueSway ?? 0, phase: ch.txTonguePhase ?? 0,
  });
  // FIX (B): hydrostat activation — per-edge λ from the bone chain
  // (mean of the two endpoint nodes' station λ). Replaces the old
  // transverse-only protrusion driver; the old driver is not called.
  const lambdaEdge = new Float32Array(edgeList.length);
  for (let e = 0; e < edgeList.length; e++) {
    lambdaEdge[e] = (nodeLam[edgeList[e].i] + nodeLam[edgeList[e].j]) / 2;
  }
  const hydroScale = hydrostat({ lambda: lambdaEdge });
  world.step(1 / 30, 8, 2);
  world.step(1 / 30, 8, 2);
  const after = minClearance(teethGrid);
  const tipAfter = [world.pos[tip * 3], world.pos[tip * 3 + 1], world.pos[tip * 3 + 2]];
  const tipCorr = Math.hypot(tipAfter[0] - tipSeed[0], tipAfter[1] - tipSeed[1], tipAfter[2] - tipSeed[2]) * 1000;
  const v1 = world.totalVolume();
  const skinned = skinTongue(tongue, tet);
  // tip displacement vs rest (mm, Blender bind space) + free-node width (x-extent, mm)
  const tipAfter2 = [world.pos[tip * 3], world.pos[tip * 3 + 1], world.pos[tip * 3 + 2]];
  const tipDisp = [(tipAfter2[0] - tipRest[0]) * 1000, (tipAfter2[1] - tipRest[1]) * 1000, (tipAfter2[2] - tipRest[2]) * 1000];
  let xMin = Infinity, xMax = -Infinity;
  for (let i = 0; i < world.n; i++) {
    if (world.invMass[i] === 0) continue;
    const x = world.pos[i * 3];
    if (x < xMin) xMin = x;
    if (x > xMax) xMax = x;
  }
  const skinArr = Array.from(skinned, (v) => +v.toFixed(6));
  rows.push({
    frame: fno, tongueOut: fr.tongueOut, txTongueCurl: fr.txTongueCurl, jawOpen: fr.jawOpen,
    jawAngleRad: bm.jawAngleRad, seedTipErrMm: +tipErr.toFixed(3),
    minClearBeforeMm: +(before.m * 1000).toFixed(3), worstBefore: before.worst,
    contacts: world.contacts, maxPenMm: +(world.maxPenetration * 1000).toFixed(3),
    minClearAfterMm: +(after.m * 1000).toFixed(3), worstAfter: after.worst,
    tipCorrectionMm: +tipCorr.toFixed(3),
    volDriftVsBindPct: +((Math.abs(v1 - v0) / v0) * 100).toFixed(3),
    volDriftVsSeedPct: +((Math.abs(v1 - volSeeded) / volSeeded) * 100).toFixed(3),
    volSeedVsBindPct: +((Math.abs(volSeeded - v0) / v0) * 100).toFixed(3),
    widthSeedMm: +widthSeedMm.toFixed(2),
    hydroScaleMean: +hydroScale.toFixed(4),
    tipDispMm: tipDisp.map((v) => +v.toFixed(2)),
    tipDispMagMm: +Math.hypot(...tipDisp).toFixed(2),
    widthFreeMm: +((xMax - xMin) * 1000).toFixed(2),
  });
  skins.push({ frame: fno, skinned: skinArr });
  if (rows.length % 20 === 0) {
    console.log(`  frame ${fno}: ${rows.length} done, ${((Date.now() - tStart) / 1000).toFixed(0)}s`);
    // Checkpoint every 20 frames: a killed run leaves a resumable partial
    // (run #2 died with no trace and no output — never again).
    writeFileSync(OUT, JSON.stringify({ anchorK: ANCHOR_K, n: rows.length, partial: true, seedTipErrMaxMm: +seedTipErrMax.toFixed(3), rows }, null, 1));
    writeFileSync(SKIN_OUT, JSON.stringify({ partial: true, frames: skins }));
  }
}
writeFileSync(OUT, JSON.stringify({ anchorK: ANCHOR_K, n: rows.length, seedTipErrMaxMm: +seedTipErrMax.toFixed(3), rows }, null, 1));
writeFileSync(SKIN_OUT, JSON.stringify({ frames: skins }));
console.log(`\n== XPBD run done (anchorK=${ANCHOR_K}): ${rows.length} frames in ${((Date.now() - tStart) / 1000).toFixed(1)}s ==`);
console.log('seed tip displacement err max (mm):', seedTipErrMax.toFixed(3));
console.log('minClear BEFORE (seeded pose): min', Math.min(...rows.map((r) => r.minClearBeforeMm)).toFixed(2), 'mm; frames <0:', rows.filter((r) => r.minClearBeforeMm < 0).length);
console.log('minClear AFTER (solved): min', Math.min(...rows.map((r) => r.minClearAfterMm)).toFixed(2), 'mm; frames <0:', rows.filter((r) => r.minClearAfterMm < 0).length, '; frames <-0.2mm:', rows.filter((r) => r.minClearAfterMm < -0.2).length);
console.log('max contacts in a frame:', Math.max(...rows.map((r) => r.contacts)), '; max maxPen (2nd step):', Math.max(...rows.map((r) => r.maxPenMm)).toFixed(2), 'mm');
console.log('max tip correction (mm):', Math.max(...rows.map((r) => r.tipCorrectionMm)).toFixed(2), '; mean:', (rows.reduce((a, r) => a + r.tipCorrectionMm, 0) / rows.length).toFixed(2));
console.log('max vol drift vs bind (%):', Math.max(...rows.map((r) => r.volDriftVsBindPct)).toFixed(2), '; vs seed (%):', Math.max(...rows.map((r) => r.volDriftVsSeedPct)).toFixed(2), '; seed vs bind tip err max (mm):', seedTipErrMax.toFixed(3));
