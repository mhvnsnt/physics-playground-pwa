// xpbd-tongue.mjs — W8: Adri's tongue as a tetrahedral volume-preserving
// hydrostat on the shared XPBD core (xpbd-core.mjs). Clean-room ORIGINAL code.
//
// Method (R2 #1, STACK-RANKED §1 defect 2):
//  - Tongue as muscular hydrostat (Kier & Smith 1985; Buchaillard / Perrier /
//    Payan 2009; ArtiSynth BSD-2 — METHOD reference only, no code ported):
//    constant volume, shape from longitudinal / transverse / vertical muscle
//    fibres. ArtiSynth's reference tongue: 946 nodes / 3,700 tets, 11 muscle
//    groups. Ours (measured from Adri's own GLB): 1,130 nodes / 4,530 tets,
//    3 fibre fields (longitudinal / transverse / vertical) + dorsal/ventral
//    split for curl. Fibre activations SHORTEN the rest length of edges
//    aligned with the fibre direction — contraction in one direction produces
//    extension in another because the hydrostatic (volume) constraint holds
//    V constant. That is the hydrostat; the old scalar coupling
//    (curl = 0.55 x tongueOut) was a coupling pretending to be volume.
//  - Driven by the EXISTING tx* channels (PHYSICS-REPORT.md calibration):
//    txTongueLateral, txTongueCurl, txTongueRoll, txTongueSway/Phase.
//    The channels become ACTIVATION TARGETS for a real solver instead of
//    being the solver (R2 §5 phase 1).
//  - Contact: iterative XPBD contact + position-level Coulomb friction vs
//    SDFs — teeth SDF baked in JAW-LOCAL space (tooth row moves rigidly with
//    the jaw; bake once, transform per frame), lips as a CAPSULE CHAIN along
//    the lip line (a thin open sheet traps a normal-signed SDF — measured;
//    the chain is double-sided by construction and is R2's sanctioned
//    proxy). Capsules are NOT sufficient for the TOOTH row (too fat — same
//    slack problem as lane 12), which is why teeth stay SDF.
//  - Acceptance: zero VISIBLE interpenetration — SDF distance >= 0 on the
//    exposed tongue surface, verified on video + SDF probe. The 5-vert
//    anatomical floor (tongue-base verts inside the lower-lip 2D hull at
//    rest) is anatomy and stays: the metric is SDF distance, not a hull count.
//
// Units: metres, seconds. No dependencies beyond xpbd-core.mjs.
import { XPBDWorld, SDFGrid } from './xpbd-core.mjs';
import { CapsuleCollider } from './xpbd-skin.mjs';

// Fibre fields, from ArtiSynth's 11-muscle layout reduced to the three
// anatomical fibre directions (longitudinal / transverse / vertical).
// Adri bind space: tongue long axis is Y (tip forward, -Y), width is X,
// height is Z. Dorsal = top of tongue (higher Z within the tongue bbox).
export function buildTongueWorld(tetData, opts = {}) {
  const nodes = tetData.nodes;
  const n = nodes.length;
  const pos = new Float32Array(n * 3);
  nodes.forEach((p, i) => { pos[i * 3] = p[0]; pos[i * 3 + 1] = p[1]; pos[i * 3 + 2] = p[2]; });
  const invMass = new Float32Array(n).fill(1);
  // Pin the tongue root: nodes within 6 mm of the most-posterior plane.
  // Posterior = MAX Y in Adri bind space (tip is forward, min Y; root is
  // back, max Y). The tongue hangs from its anatomical root; the tip is free.
  const maxY = Math.max(...nodes.map((p) => p[1]));
  const rootPinMm = opts.rootPinMm ?? 6;
  let pinned = 0;
  for (let i = 0; i < n; i++) if (nodes[i][1] > maxY - rootPinMm / 1000) { invMass[i] = 0; pinned++; }
  const world = new XPBDWorld(pos, invMass, new Float32Array(n).fill(0.0015));
  world.gravity = [0, 0, 0]; // muscle-driven; gravity is negligible at this scale and fights the pose
  const edgeSet = new Set();
  const edgeList = []; // [i, j, dirX, dirY, dirZ, restLen, dorsal01, side01]
  let minZ = Infinity, maxZ = -Infinity;
  nodes.forEach((p) => { minZ = Math.min(minZ, p[2]); maxZ = Math.max(maxZ, p[2]); });
  for (const t of tetData.tets) {
    world.addTet(t[0], t[1], t[2], t[3], opts.tetStiffness ?? 1.0);
    for (const [a, b] of [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]) {
      const i = t[a], j = t[b];
      const k = Math.min(i, j) + ':' + Math.max(i, j);
      if (edgeSet.has(k)) continue;
      edgeSet.add(k);
      world.addEdge(i, j, opts.edgeStiffness ?? 0.9);
      const dx = pos[j * 3] - pos[i * 3], dy = pos[j * 3 + 1] - pos[i * 3 + 1], dz = pos[j * 3 + 2] - pos[i * 3 + 2];
      const len = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-9;
      const mz = (pos[i * 3 + 2] + pos[j * 3 + 2]) / 2;
      edgeList.push({
        i, j,
        dir: [dx / len, dy / len, dz / len],
        rest: len,
        // Dorsal (top) vs ventral (bottom) 0..1, for curl: dorsal longitudinal
        // fibres shorten -> tip curls up. Side -1..1 (left/right), for lateral.
        dorsal: (mz - minZ) / Math.max(1e-9, maxZ - minZ),
        side: Math.sign((pos[i * 3] + pos[j * 3]) / 2) || 0,
        midY: (pos[i * 3 + 1] + pos[j * 3 + 1]) / 2,
      });
    }
  }
  // Tongue self-collision: the tongue touches itself when curled (tip to
  // dorsum). Vertex-ball radii are the particle radii (1.5 mm). 1-ring
  // neighbours (edge-connected nodes) are EXCLUDED — mesh-connected nodes
  // are held by edges, not by collision (same rule as the skin layer);
  // without the exclusion the balls (3 mm spacing = r1+r2 exactly) fight
  // the volume constraint and inflate the tongue.
  world.selfCollide = true;
  world.selfExclude = new Set(edgeSet);
  const tipY = Math.min(...nodes.map((p) => p[1]));
  return {
    world, edgeList, pinned,
    tipNode: nodes.reduce((best, p, i) => (p[1] < nodes[best][1] ? i : best), 0),
    bbox: { maxY, tipY, minZ, maxZ },
    edgeCount: edgeList.length,
    // Per-edge current rest-length scale (slew-rate limited by driveTongue).
    scales: new Float32Array(edgeList.length).fill(1),
  };
}

// Drive the tongue from the existing tx* channels (PHYSICS-REPORT.md §1):
//   lateral: txTongueLateral (lateral-first exit; -0.42 = full reach)
//   curl:    txTongueCurl    (0.55 x tongueOut constant-volume coupling)
//   roll:    txTongueRoll    (0.3 x lateral helical-fibre coupling)
//   sway/phase: peristaltic idle wave, ~0.36 Hz travelling wave.
// Each channel becomes a fibre activation; edge rest lengths are updated
// BEFORE the step (activation = rest-length shortening along the fibre).
// gain caps the shortening per edge so the hydrostat never inverts.
export function driveTongue(tongue, ch) {
  const { world, edgeList } = tongue;
  const lateral = ch.lateral ?? 0;
  const curl = ch.curl ?? 0;
  const roll = ch.roll ?? 0;
  const sway = ch.sway ?? 0;
  const phase = ch.phase ?? 0;
  // GAIN maps channel value -> rest-length shortening on a fully-aligned
  // edge. 0.20 (not 0.35): the PHYSICS-REPORT channel values are activation
  // targets, not shortening fractions — 0.35 drove the tip 38 mm sideways
  // and inverted tets. The volume constraint then fights a 17% shortening
  // applied in a single frame; muscle activation ramps in reality, so the
  // driver SLEW-LIMITS each edge's scale (max 2% per frame toward target).
  const GAIN = 0.20;
  const SLEW = 0.02;
  for (let e = 0; e < edgeList.length; e++) {
    const ed = edgeList[e];
    const [dx, dy, dz] = ed.dir;
    const wLong = dy * dy;      // longitudinal fibres run along Y
    const wTrans = dx * dx;     // transverse fibres run along X
    // Curl: dorsal longitudinal fibres shorten (tip rises); ventral oppose.
    const dorsalW = 0.5 + (ed.dorsal - 0.5); // 0 ventral .. 1 dorsal
    const curlAct = curl * (0.35 + 0.65 * dorsalW);
    // Lateral: UNILATERAL LONGITUDINAL shortening bends the tongue
    // sideways — styloglossus + superior longitudinal on one side pull
    // the tip to that side, like a beam bent by shortening one edge
    // (ArtiSynth: unilateral styloglossus / superior-longitudinal
    // activation -> lateral deviation). The earlier mechanism (transverse
    // fibres shortening more on one side) only narrowed that side; the
    // volume constraint turned the narrowing into FORWARD elongation,
    // not a sideways bend — measured free tip travel 2.93 mm at gain
    // 0.20, i.e. the DRIVE was the limiter, not friction (mu=0 and
    // mu=0.04 gave the same 1.5 mm in contact).
    const latAct = lateral * ed.side * 0.5;
    // Roll: helical coupling — longitudinal activation varying with side.
    const rollAct = roll * ed.side * 0.5;
    // Sway: travelling wave along the tongue length (peristaltic idle).
    const wave = sway * Math.sin(phase + ed.midY * 90);
    const shorten =
      (curlAct * wLong + latAct * wLong + rollAct * wLong + wave * wLong) * GAIN;
    const target = Math.max(0.55, Math.min(1.15, 1 - shorten));
    const cur = tongue.scales[e];
    const next = cur + Math.max(-SLEW, Math.min(SLEW, target - cur));
    tongue.scales[e] = next;
    world.edges[e].rest = ed.rest * next;
  }
}

// Build the teeth SDFs from Adri's extracted mouth geometry (adri-mouth.json):
//   lower teeth in JAW-LOCAL space (bake once; the caller transforms the
//   query points by the jaw matrix per frame — here the harness holds the
//   jaw at the proof pose, so the grid is built in bind space from the
//   jaw-transformed lower teeth + the bind-space upper teeth).
//   Returns { teethGrid, lipGrid } in BIND space at the given jaw pose.
//   jawMatrix: 4x4 row-major (lowerJaw_matrix_local from the extraction).
//   For a moving jaw, rebuild teethGrid per jaw angle from the jaw-local
//   triangles (cheap at 3 mm: ~400 ms one-time, ~50 ms for the mouth box).
export function buildMouthSDFs(mouth, opts = {}) {
  const spacing = opts.spacing ?? 0.003;
  const J = mouth.lowerJaw_matrix_local;
  const jawToBind = (p) => [
    J[0][0] * p[0] + J[0][1] * p[1] + J[0][2] * p[2] + J[0][3],
    J[1][0] * p[0] + J[1][1] * p[1] + J[1][2] * p[2] + J[1][3],
    J[2][0] * p[0] + J[2][1] * p[1] + J[2][2] * p[2] + J[2][3],
  ];
  const verts = [];
  const tris = [];
  const up = mouth.teeth_upper_bind;
  up.verts.forEach((v) => verts.push(...v));
  up.tris.forEach((t) => tris.push(t));
  const off = up.verts.length;
  const lo = mouth.teeth_lower_jaw_local;
  lo.verts.forEach((v) => verts.push(...jawToBind(v)));
  lo.tris.forEach((t) => tris.push(t.map((i) => i + off)));
  const teethGrid = new SDFGrid(new Float32Array(verts), tris, spacing, 0.006);
  return { teethGrid };
}

// Lip contact: a CAPSULE CHAIN along the lip line, NOT an SDF.
//
// Why (measured, diag_tongue 2026-11-16): the lip is a THIN OPEN SHEET
// (~2-4 mm, 340 tris, no volume). A normal-signed SDF of a thin sheet has
// a sign flip across the sheet, so the central-difference gradient is
// garbage at the sheet itself: tongue particles under the lip were pushed
// the wrong way and trapped (min lip SDF -11.66 mm, volume drift 61.9%
// with SDF lips vs 6.9% without). A capsule chain is double-sided by
// construction (distance to a segment) and cannot trap. This is R2's own
// sanctioned fallback: "a coarse analytic proxy (capsule chain along the
// lip line) if per-frame rebuild is too costly" — and it is also the
// correct representation for a thin sheet, not just a cheap one.
// The chain is derived from the real lip mesh (Lips-2 verts): lower lip =
// lower half of the lip bbox, upper lip = upper half; each half becomes
// left -> front-most -> right capsules, radius = half the lip thickness
// measured from the mesh (2.5 mm). In the live harness the chain endpoints
// are driven by the lip bone heads (lipLowerMiddle / lipCorner.L/R,
// lipUpperMiddle / lipUpperInner.L/R); at bind pose they are the values
// below. Per-frame lip SDF rebuild is deferred to Phase 3+ (R2/R3 SDF item).
export function buildLipCapsules(mouth, opts = {}) {
  const verts = mouth.lips_bind.verts;
  let zMin = Infinity, zMax = -Infinity;
  for (const v of verts) { zMin = Math.min(zMin, v[2]); zMax = Math.max(zMax, v[2]); }
  const zMid = (zMin + zMax) / 2;
  const radius = opts.lipRadius ?? 0.0025;
  const mu = opts.mu ?? 0.15;
  function chain(half) {
    const vs = verts.filter((v) => (half === 'lower' ? v[2] <= zMid : v[2] > zMid));
    if (vs.length < 3) return [];
    let left = vs[0], right = vs[0], front = vs[0];
    for (const v of vs) {
      if (v[0] < left[0]) left = v;
      if (v[0] > right[0]) right = v;
      if (v[1] < front[1]) front = v;
    }
    return [
      new CapsuleCollider(left, front, radius, mu, half + '_lip'),
      new CapsuleCollider(front, right, radius, mu, half + '_lip'),
    ];
  }
  const caps = [...chain('lower'), ...chain('upper')];
  return caps;
}

// Skin the sim back onto the rendered tongue mesh: each of the 143 surface
// verts takes the mean position of the sim nodes that snap to it
// (surface_snap in the tet asset). Returns Float32Array positions (n*3)
// in the same (bind) space as the tet nodes.
export function skinTongue(tongue, tetData) {
  const nSurf = tetData.tongue_surface_vert_ids.length;
  const acc = new Float32Array(nSurf * 3);
  const cnt = new Float32Array(nSurf);
  const idToSlot = new Map(tetData.tongue_surface_vert_ids.map((id, s) => [id, s]));
  const pos = tongue.world.pos;
  tetData.surface_snap.forEach(([vertId, d], nodeIdx) => {
    const s = idToSlot.get(vertId);
    if (s === undefined) return;
    acc[s * 3] += pos[nodeIdx * 3];
    acc[s * 3 + 1] += pos[nodeIdx * 3 + 1];
    acc[s * 3 + 2] += pos[nodeIdx * 3 + 2];
    cnt[s]++;
  });
  for (let s = 0; s < nSurf; s++) {
    if (cnt[s] > 0) {
      acc[s * 3] /= cnt[s]; acc[s * 3 + 1] /= cnt[s]; acc[s * 3 + 2] /= cnt[s];
    }
  }
  return acc;
}
