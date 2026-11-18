// xpbd-rectum.mjs — Adri's rectal tube as a tetrahedral volume-preserving
// hydrostat on the shared XPBD core (xpbd-core.mjs). Clean-room ORIGINAL code,
// mirroring xpbd-tongue.mjs (W8W9) function for function.
//
// Method: same as the tongue (Macklin & Muller 2021 Stable Neo-Hookean +
// Ten Minute Physics soft-body construction; fibre activations SHORTEN the
// rest length of edges aligned with the fibre direction — contraction in one
// direction produces extension in another because the hydrostatic (volume)
// constraint holds V constant).
//
// Differences from the tongue, all measured or labelled [DESIGN]:
//  - Geometry: the rectal tube (544 surface verts / 1,020 tris, s = 9..100 mm
//    along the spot->Rectum axis, 137.4 mm spot->Rectum) instead of the tongue
//    patch. Tet: 1,224 nodes / 4,698 tets, 3 mm voxels, 6-tet Kuhn split
//    (adri-rectum-tet.json; 1,203 nodes after the isolated-node filter --
//    21 voxel nodes in no tet dropped, tets unchanged at 4,698). The tube hangs
//    from its DEEP end: root pin =
//    nodes within 6 mm of the max-s plane (s ~ 100 mm, the open back), mirroring
//    the tongue's root pin (nodes within 6 mm of the most-posterior plane).
//  - Drive channels: txAnusOpen / txAnusStretch / txAnusSway (see
//    CONTROL-txAnusOpen.md). OPEN MECHANISM — TWO DOCUMENTED DEVIATIONS from
//    the mouth-study spec section 4e, both measured:
//    (a) The spec says "circumferential fibre shortening -> the ring dilates".
//    That is backwards for a hydrostat: shortening circumferential fibres
//    CONSTRICTS the tube (smaller radius) and the volume constraint turns
//    the constriction into AXIAL ELONGATION. Dilation comes from LONGITUDINAL
//    fibre shortening near the rim: the tube shortens axially -> the volume
//    constraint forces the cross-section to EXPAND -> the slit opens. This is
//    the same hydrostat physics as the tongue's lateral mechanism (unilateral
//    longitudinal shortening bends the beam).
//    (b) Fibre activation ALONE does not open the slit -- measured: 60 frames
//    of drive-only open=1 left the front-station spread frozen at 0.42 mm
//    (diag_rectum.mjs). The slit opening is a BOUNDARY motion, not a bulk
//    hydrostat deformation: the slit surface verts sit near the axis and their
//    snapped-node means barely move in x. The mouth's analog: the mouth opens
//    by the JAW + LIP BONES (kinematic), never by the tongue tet. So the tet's
//    rim nodes get a KINEMATIC ANCHOR DRIVE (shape-memory anchors toward
//    open-adjusted rest positions, radial scale 1 + open*0.75, slewed
//    0.05/frame) — the anchor IS the opening, the fibre activation is the
//    soft-tissue follow-through (bulge). GAIN 0.20, SLEW 0.02/frame, scale
//    clamp [0.55, 1.15] — the tongue's numbers, verbatim.
//  - Contact: the cleft SDF (buildCleftSDFs, from adri-cleft-patch.json --
//    Torso-3 + ring tris within 60 mm of the spot) with the REST-BASELINE
//    rule (buildCleftContact, spec 4g-1 / fsmp-tongue.mjs pattern): each node
//    stores its rest closest-distance to the cleft surface, and only
//    penetration BEYOND rest is corrected (pen = max(0, dRest - d), push along
//    (p - closest)). The plain absolute SDF contact (world.addSDF 'closest')
//    must NOT be used here: the tube rests INSIDE the shell (axis probes s0
//    +4.6 mm down to s100 -30.6 mm), so an absolute contact shoves it off at
//    rest -- the baseline is mandatory, not optional. CORRECTION TO THE
//    EARLIER DIAGNOSIS: the escape measured in diag_escape.mjs (node 889
//    walking out at 9.2 mm/frame) was NOT a fold-wall ping-pong -- diag_node889
//    proved node 889 has ZERO edges (it is an isolated voxel node, in no tet
//    and no complete 2x2x2 cell), so one contact push gave it ~0.5 m/s and,
//    with zero gravity / no damping, it coasted ballistically. The rest-
//    baseline contact is kept (spec-mandated, and it bounds every correction
//    by the rest deficit), but the actual escape fix is the extract filter:
//    isolated nodes are DROPPED (21 of 1,224 -- see adri-rectum-tet.json
//    isolated_nodes_dropped; the shipped tongue tet carries the same latent
//    defect, 13 of 1,130, and passes only because none of them gets pushed).
//    Friction is the core's Macklin correction form (mu = 0.15, penScale =
//    first-call pen of the substep) with world.prev as reference.
//    Plus the 4-capsule RING LOOP (buildCleftCapsules, radius 2.5 mm, mu 0.15 -- the
//    task's "ring capsule chain", mirroring buildLipCapsules): Top->Right->
//    Bottom->Left->Top around the rim circle, endpoints at the measured
//    sphincter bone heads, expanded with txAnusOpen by updateRingCapsules
//    (the live harness drives them from the sphincter bone heads per frame).
//    DEVIATION from spec section 4g-2 (recorded, measured): the spec's chain
//    runs "along the cleft floor line" — but the floor line passes THROUGH
//    the tube lumen (capsule points y 0.154-0.159 = the tube axis at s=13 mm),
//    so at REST tube nodes already sat ~0.5 mm from the capsule axes (rest
//    clearance -3.51 mm, below the -1.5 mm floor an SDF-only clearance can
//    reach) and the first solve flung node 682 ballistically at a constant
//    24.6 mm/frame (diag_rectum.mjs: 240 mm @f10 -> 1,472 mm @f60; a ~4 mm
//    near-axis capsule shove becomes ~1.9 m/s under Verlet, and with zero
//    gravity / no damping it coasts forever). A chain that pierces the body
//    it is meant to contain cannot be its collider. The ring loop contains
//    the rim instead of piercing the lumen. The floor-line points stay in
//    adri-cleft-patch.json as the fold description for the FSMP/CBPC layer.
//  - REST-BASELINE RULE (spec 4g-1, fsmp-tongue.mjs pattern): the tube rests
//    INSIDE the body shell — the axis probes read s0 +4.6 mm at the opening
//    down to s100 -30.6 mm deep (raycast parity). An absolute SDF contact
//    would shove the tube off at rest. The FSMP sliding pass MUST subtract
//    the rest baseline (only penetration BEYOND rest is corrected). The XPBD
//    contact here is absolute 'closest'-mode (push away from the nearest
//    surface, from either side — it cannot trap), and the test reports the
//    rest clearance honestly so the live harness knows the baseline.
//
// Units: metres, seconds. No dependencies beyond xpbd-core.mjs / xpbd-skin.mjs.
// Space: bind/mesh-local (Blender Z-up) — same space as adri-tongue-tet.json.
import { XPBDWorld, SDFGrid } from './xpbd-core.mjs';
import { CapsuleCollider } from './xpbd-skin.mjs';

// Tube long axis is the spot->Rectum direction (Blender): axis = (0, -0.9866,
// -0.1629), s = distance along it from the approved spot (rim plane s = 0).
// Radial = perpendicular to the axis. The slit's short axis is Blender X
// (rest slit rx 0.5 mm); the long axis is Blender Z (height, rz 6 mm).
export function buildRectumWorld(tetData, opts = {}) {
  const nodes = tetData.nodes;
  const n = nodes.length;
  const pos = new Float32Array(n * 3);
  nodes.forEach((p, i) => { pos[i * 3] = p[0]; pos[i * 3 + 1] = p[1]; pos[i * 3 + 2] = p[2]; });
  const invMass = new Float32Array(n).fill(1);
  const axis = tetData.axis.axis_blender;
  const spot = tetData.axis.spot_blender;
  const sOf = (p) => (p[0] - spot[0]) * axis[0] + (p[1] - spot[1]) * axis[1] + (p[2] - spot[2]) * axis[2];
  // Pin the deep end: nodes within 6 mm of the max-s plane. The tube hangs
  // from its deep (open-back) end; the rim end is free to open.
  const maxS = Math.max(...nodes.map((p) => sOf(p)));
  const rootPinMm = opts.rootPinMm ?? 6;
  let pinned = 0;
  const sArr = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    sArr[i] = sOf(nodes[i]);
    if (sArr[i] > maxS - rootPinMm / 1000) { invMass[i] = 0; pinned++; }
  }
  const world = new XPBDWorld(pos, invMass, new Float32Array(n).fill(0.0015));
  world.gravity = [0, 0, 0]; // muscle-driven; gravity is negligible at this scale and fights the pose
  const edgeSet = new Set();
  const edgeList = []; // [i, j, dir, rest, wLong, sMid]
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
      const dir = [dx / len, dy / len, dz / len];
      const wLong = (dir[0] * axis[0] + dir[1] * axis[1] + dir[2] * axis[2]) ** 2;
      edgeList.push({ i, j, dir, rest: len, wLong, sMid: (sArr[i] + sArr[j]) / 2 });
    }
  }
  world.selfCollide = true;
  world.selfExclude = new Set(edgeSet);
  // Rim-region nodes (s < 15 mm): the free end that opens. Exposed for the
  // validation measurements (rim radius, open diameter). Each rim node gets
  // a shape-memory anchor (k = 0.02, the skin world's default) toward its
  // OPEN-ADJUSTED rest position: the anchor drive is what opens the slit
  // (see the header note) — the rest radial vector is stored per node so
  // driveRectum can scale it with txAnusOpen.
  const rimNodes = [];
  const rimDrive = [];
  for (let i = 0; i < n; i++) {
    if (sArr[i] >= 0.015 || invMass[i] === 0) continue;
    rimNodes.push(i);
    const px = spot[0] + axis[0] * sArr[i], py = spot[1] + axis[1] * sArr[i], pz = spot[2] + axis[2] * sArr[i];
    rimDrive.push({ i, s: sArr[i], radial0: [pos[i * 3] - px, pos[i * 3 + 1] - py, pos[i * 3 + 2] - pz] });
    world.setAnchor(i, 0.02);
  }
  // Skinning fallback: the front rim of the tube is a ~1 mm slit, thinner
  // than the 3 mm voxel, so the voxel cells there are incomplete and the
  // nodes that used to carry the front skinning were isolated (dropped by
  // the extract filter — 78 of 544 surface verts have no snapped node).
  // Each surface vert therefore also records its NEAREST node by rest
  // distance; skinRectum copies that node's live position for verts with
  // no snapped node, so the front rim follows the nearest rim node instead
  // of collapsing to the origin.
  const surfVerts = tetData.tube_surface.verts;
  const skinFallback = new Int32Array(surfVerts.length);
  const skinFallbackOffset = new Float32Array(surfVerts.length * 3);
  for (let v = 0; v < surfVerts.length; v++) {
    let best = -1, bd = Infinity;
    for (let i = 0; i < n; i++) {
      const dx = pos[i * 3] - surfVerts[v][0], dy = pos[i * 3 + 1] - surfVerts[v][1], dz = pos[i * 3 + 2] - surfVerts[v][2];
      const d = dx * dx + dy * dy + dz * dz;
      if (d < bd) { bd = d; best = i; }
    }
    skinFallback[v] = best;
    // Rest offset from the fallback node to the surface vert: the skinned
    // vert follows its node PLUS this offset, so the surface shape (the
    // 1 mm slit) survives even where no node snaps to the vert. Without the
    // offset, 19 front verts collapse onto one node's position and the
    // front-station spread reads 0.00.
    skinFallbackOffset[v * 3] = surfVerts[v][0] - pos[best * 3];
    skinFallbackOffset[v * 3 + 1] = surfVerts[v][1] - pos[best * 3 + 1];
    skinFallbackOffset[v * 3 + 2] = surfVerts[v][2] - pos[best * 3 + 2];
  }
  return {
    world, edgeList, pinned, sArr, rimDrive,
    axis, spot, maxS, rimNodes, rimOpen: 0, skinFallback, skinFallbackOffset,
    tipNode: nodes.reduce((best, p, i) => (sArr[i] < sArr[best] ? i : best), 0),
    edgeCount: edgeList.length,
    scales: new Float32Array(edgeList.length).fill(1),
  };
}

// Drive the rectum from the tx* channels (see CONTROL-txAnusOpen.md):
//   open:    txAnusOpen (0..1) — PRIMARY: the rim anchor drive (kinematic,
//            see header note b). The rim nodes' shape-memory rest positions
//            scale radially by (1 + open*0.75), slewed 0.05/frame; the
//            anchors (k = 0.02, the skin world's default) pull the rim open.
//            SECONDARY: longitudinal fibre shortening near the rim (hydrostat
//            bulge follow-through — the mechanism of header note a).
//   stretch: txAnusStretch (0..1) — circumferential lengthening near the rim
//            -> the ring circumference grows -> radial stretch.
//   sway:    peristaltic idle wave 0.2 @ 0.36 Hz travelling along the tube.
// Each channel becomes a fibre activation; edge rest lengths are updated
// BEFORE the step. GAIN 0.20, SLEW 0.02/frame, clamp [0.55, 1.15] (tongue).
export function driveRectum(rectum, ch) {
  const { world, edgeList } = rectum;
  const open = ch.open ?? 0;
  const stretch = ch.stretch ?? 0;
  const sway = ch.sway ?? 0;
  const phase = ch.phase ?? 0;
  const GAIN = 0.20;
  const SLEW = 0.02;
  // Rim anchor drive: slew the opening (0.05/frame) and move the rim nodes'
  // shape-memory rest positions radially outward from the tube axis. The
  // radial vector is the node's rest offset from its axis projection, so a
  // node on the rim circle (r ~ 10 mm) moves +7.5 mm at open = 1 while a
  // node near the centreline stays put — the slit parts around a fixed centre.
  const target = Math.max(0, Math.min(1, open));
  rectum.rimOpen += Math.max(-0.05, Math.min(0.05, target - rectum.rimOpen));
  const rScale = 1 + rectum.rimOpen * 0.75;
  for (const rd of rectum.rimDrive) {
    const i = rd.i;
    const px = rectum.spot[0] + rectum.axis[0] * rd.s;
    const py = rectum.spot[1] + rectum.axis[1] * rd.s;
    const pz = rectum.spot[2] + rectum.axis[2] * rd.s;
    world.rest[i * 3] = px + rd.radial0[0] * rScale;
    world.rest[i * 3 + 1] = py + rd.radial0[1] * rScale;
    world.rest[i * 3 + 2] = pz + rd.radial0[2] * rScale;
  }
  // Rim falloff: full effect at the rim plane (s <= 15 mm), fading to zero
  // at s = 45 mm. The deep tube (s > 45 mm) is carried by the Rectum/Colon
  // bones, not by the sphincter drive.
  const rimW = (s) => (s <= 0.015 ? 1 : s >= 0.045 ? 0 : 1 - (s - 0.015) / 0.03);
  for (let e = 0; e < edgeList.length; e++) {
    const ed = edgeList[e];
    const w = rimW(ed.sMid);
    if (w === 0 && sway === 0) continue;
    const wCirc = 1 - ed.wLong;
    // Open: longitudinal fibres shorten near the rim (hydrostat dilation).
    const openAct = open * w * ed.wLong;
    // Stretch: circumferential fibres lengthen near the rim (circumference grows).
    // Lengthening = negative shortening: target scale > 1.
    const stretchAct = -stretch * w * wCirc;
    // Sway: travelling wave along the tube (one wavelength over the 100 mm run).
    const wave = sway * Math.sin(phase + ed.sMid * 60);
    const shorten = (openAct + stretchAct + wave * ed.wLong) * GAIN;
    const target = Math.max(0.55, Math.min(1.15, 1 - shorten));
    const cur = rectum.scales[e];
    const next = cur + Math.max(-SLEW, Math.min(SLEW, target - cur));
    rectum.scales[e] = next;
    world.edges[e].rest = ed.rest * next;
  }
}

// Build the cleft SDF from the extracted cleft patch (adri-cleft-patch.json):
// Torso-3 + ring tris within 60 mm of the spot. 3 mm spacing, 6 mm padding
// (the teeth numbers). The grid is the broadphase; contact uses 'closest'.
export function buildCleftSDFs(patch, opts = {}) {
  const spacing = opts.spacing ?? 0.003;
  const surf = patch.cleft_surface;
  const verts = new Float32Array(surf.verts.flat());
  const cleftGrid = new SDFGrid(verts, surf.tris, spacing, 0.006);
  return { cleftGrid };
}

// Cleft contact: a CAPSULE LOOP around the sphincter ring, NOT an SDF.
//
// Why (same measurement as the lips, xpbd-tongue.mjs): the cleft is a THIN
// OPEN FOLD. A normal-signed SDF flips sign across it and traps particles
// (measured lip trap: min lip SDF -11.66 mm, volume drift +61.9%). A capsule
// chain is double-sided by construction and cannot trap. The loop is built
// from the real sphincter bone heads (patch.bones_blender): Top->Right->
// Bottom->Left->Top around the rim circle, radius 2.5 mm, mu 0.15 (spec 4g-2
// numbers, the task's "ring capsule chain"). The loop CONTAINS the tube's rim
// end: the tube can dilate up to the ring, not past it.
// The loop MUST expand with txAnusOpen (updateRingCapsules, below) — at rest
// it sits on the rim circle (r = 10 mm); the live harness drives the endpoints
// from the sphincter bone heads per frame, exactly as the lip chain's endpoints
// are driven from the lip bone heads. A static loop would fight the opening.
// Rest-baseline cleft contact (spec 4g-1, fsmp-tongue.mjs pattern).
//
// Returns a custom solver fn(world, h) for world.customSolvers. At build time
// each node's REST closest-distance to the cleft surface is recorded
// (dRest[i], via grid.closestPoint on the rest position; Infinity when no
// surface is near at rest). Per call, a node is corrected ONLY when it is
// closer to the surface than at rest: pen = max(0, dRest[i] - d), pushed
// along (p - closest). The correction is therefore bounded by the rest
// deficit and stops entirely once the node is back at rest distance — the
// absolute SDF contact's fold-wall ping-pong (measured: node 889 walking out
// at 9.2 mm/frame) cannot accumulate. Broadphase: the grid's signed sample
// (|s.d| is the distance to the nearest surface up to trilinear error);
// the exact closestPoint narrowphase runs only when |s.d| < dRest[i].
// Friction mirrors the core's _solveSDFContacts exactly (Macklin correction
// form, mu = 0.15, penScale = first-call pen of the substep, world.prev as
// reference, using the world's own _fricPen/_fricStep/_substepId bookkeeping
// so the scale semantics match the core's SDF contacts).
// The solver does NOT move a node that is at or beyond its rest distance —
// a node resting against the cleft wall by anatomy stays there (the FSMP
// sliding pass applies the same rule at bone level).
export function buildCleftContact(rectum, cleftGrid, opts = {}) {
  const world = rectum.world;
  const mu = opts.mu ?? 0.15;
  const n = world.n;
  const dRest = new Float32Array(n).fill(Infinity);
  const cp = { x: 0, y: 0, z: 0, d: 0, nx: 0, ny: 0, nz: 0 };
  const s = { d: 0, nx: 0, ny: 0, nz: 0 };
  let baselined = 0;
  for (let i = 0; i < n; i++) {
    if (world.invMass[i] === 0) continue;
    const px = world.rest[i * 3], py = world.rest[i * 3 + 1], pz = world.rest[i * 3 + 2];
    if (cleftGrid.sample(px, py, pz, s) && Math.abs(s.d) < 0.05) {
      if (cleftGrid.closestPoint(px, py, pz, cp)) {
        dRest[i] = cp.d;
        baselined++;
      }
    }
  }
  const solve = (w, h) => {
    for (let i = 0; i < n; i++) {
      if (w.invMass[i] === 0 || !Number.isFinite(dRest[i])) continue;
      const px = w.pos[i * 3], py = w.pos[i * 3 + 1], pz = w.pos[i * 3 + 2];
      // Broadphase: the signed sample's magnitude is the distance to the
      // nearest surface; at/above rest distance there is nothing to correct.
      if (!cleftGrid.sample(px, py, pz, s)) continue;
      if (Math.abs(s.d) >= dRest[i]) continue;
      if (!cleftGrid.closestPoint(px, py, pz, cp)) continue;
      const pen = dRest[i] - cp.d;
      if (pen <= 0) continue;
      const nx = cp.nx, ny = cp.ny, nz = cp.nz;
      w.contacts++;
      if (pen > w.maxPenetration) w.maxPenetration = pen;
      if (w._fricStep[i] !== w._substepId) {
        w._fricStep[i] = w._substepId;
        w._fricPen[i] = pen;
      }
      const penScale = Math.max(pen, w._fricPen[i]);
      w.pos[i * 3] += nx * pen;
      w.pos[i * 3 + 1] += ny * pen;
      w.pos[i * 3 + 2] += nz * pen;
      if (mu > 0) {
        let ox = w.pos[i * 3] - w.prev[i * 3];
        let oy = w.pos[i * 3 + 1] - w.prev[i * 3 + 1];
        let oz = w.pos[i * 3 + 2] - w.prev[i * 3 + 2];
        const dn = ox * nx + oy * ny + oz * nz;
        ox -= nx * dn; oy -= ny * dn; oz -= nz * dn;
        const tl = Math.sqrt(ox * ox + oy * oy + oz * oz);
        const limit = mu * penScale;
        if (tl > limit && tl > 1e-12) {
          const f = limit / tl;
          w.pos[i * 3] -= ox * f;
          w.pos[i * 3 + 1] -= oy * f;
          w.pos[i * 3 + 2] -= oz * f;
        }
      }
    }
  };
  solve.baselined = baselined;
  solve.dRest = dRest;
  return solve;
}

export function buildCleftCapsules(patch, opts = {}) {
  const radius = opts.capsuleRadius ?? 0.0025;
  const mu = opts.mu ?? 0.15;
  const b = patch.bones_blender;
  const heads = ['sphincterTop', 'sphincterRight', 'sphincterBottom', 'sphincterLeft'].map((n) => b[n].head);
  const caps = [];
  for (let k = 0; k < 4; k++) {
    const cap = new CapsuleCollider(heads[k], heads[(k + 1) % 4], radius, mu, `ring_${k}`);
    cap.restA = [...heads[k]];
    cap.restB = [...heads[(k + 1) % 4]];
    caps.push(cap);
  }
  return caps;
}

// Expand the ring loop with txAnusOpen (0..1): each endpoint scales radially
// from the spot by (1 + open*0.75) IN THE CLEFT PLANE (Blender x/z only — the
// rim bones move radially outward from the centreline in the cleft plane, not
// along the wavy fold depth). At open = 1 the loop sits at r = 17.5 mm, the
// same factor as the tet's rim anchor drive and the bone channel
// (CONTROL-txAnusOpen.md). The live harness calls this per frame from the
// sphincter bone heads; the test calls it with the ramped channel.
export function updateRingCapsules(caps, open01, spotBlender) {
  const f = 1 + Math.max(0, Math.min(1, open01)) * 0.75;
  for (const c of caps) {
    const scale = (p) => [
      spotBlender[0] + (p[0] - spotBlender[0]) * f,
      p[1],
      spotBlender[2] + (p[2] - spotBlender[2]) * f,
    ];
    c.update(scale(c.restA), scale(c.restB));
  }
}

// Skin the sim back onto the rendered tube mesh: each of the 544 surface
// verts takes the mean position of the sim nodes that snap to it
// (surface_snap in the tet asset). Returns Float32Array positions (n*3)
// in the same (bind) space as the tet nodes.
export function skinRectum(rectum, tetData) {
  const nSurf = tetData.tube_surface_vert_ids.length;
  const acc = new Float32Array(nSurf * 3);
  const cnt = new Float32Array(nSurf);
  const idToSlot = new Map(tetData.tube_surface_vert_ids.map((id, s) => [id, s]));
  const pos = rectum.world.pos;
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
    } else {
      // No snapped node (front rim, thinner than the voxel): follow the
      // nearest node's live position PLUS the rest offset to the surface
      // vert, so the surface shape (the 1 mm slit) survives instead of
      // collapsing 19 front verts onto one node.
      const nb = rectum.skinFallback[s];
      acc[s * 3] = pos[nb * 3] + rectum.skinFallbackOffset[s * 3];
      acc[s * 3 + 1] = pos[nb * 3 + 1] + rectum.skinFallbackOffset[s * 3 + 1];
      acc[s * 3 + 2] = pos[nb * 3 + 2] + rectum.skinFallbackOffset[s * 3 + 2];
    }
  }
  return acc;
}

// Open diameter from skinned tube surface verts: the front stations
// (s < 15 mm) form the slit; the short axis is Blender X (rest rx 0.5 mm).
// Returns the short-axis spread in metres (rest ~1 mm + transition flare).
// The GEOMETRIC open diameter (rim bones) is 1 mm at txAnusOpen=0 growing to
// ~16 mm at 1 — see CONTROL-txAnusOpen.md. This measures the tet's
// soft-tissue follow-through, not the bone drive.
export function frontStationSpread(skinned, tetData) {
  const sMm = tetData.tube_surface.s_mm;
  let mn = Infinity, mx = -Infinity;
  for (let i = 0; i < sMm.length; i++) {
    if (sMm[i] > 15) continue;
    const x = skinned[i * 3];
    if (x < mn) mn = x;
    if (x > mx) mx = x;
  }
  return mx - mn;
}
