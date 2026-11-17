// Naturalis flesh rules for the W10 FSMP port — clean-room own-build in
// original code, from the PUBLIC SPEC only (VaM/Naturalis docs,
// methods-only; the plugin was never pulled, its solver internals were
// never verified — see STACK-RANKED.md R5 #3). Three rules, layered on
// the cheek lattice:
//
// 1. Mesh Pressure — internal pressure prevents volume loss when the
//    cheek is grabbed/collided with: the patch volume deficit drives an
//    outward force on every lattice bone.
// 2. Local Distortion Physics — the fat spring rises as skin compresses:
//    a lattice spring's stiffness scales up with its compression.
// 3. Depth Physics — stiffness rises as skin is pushed in: a cheek
//    bone's 6DoF linear stiffness scales up with its inward displacement.
//
// All three are DERIVED-AND-LABELLED (gains chosen from the bench, not
// measured from VaM — no VaM numbers were available). Each rule is
// independently measurable: see the tests in fsmp.test.mjs.

const CHEEK_PREFIX = 'fsmp_cheek_';

export function isCheekBone(bone) {
  return bone.name.toLowerCase().startsWith(CHEEK_PREFIX);
}

// --- pure helpers ---------------------------------------------------------

// Tetra volume from a reference point (signed; sum over a closed patch
// triangulation gives the patch volume).
export function tetraVolume(ref, a, b, c) {
  const ab = [a[0] - ref[0], a[1] - ref[1], a[2] - ref[2]];
  const ac = [b[0] - ref[0], b[1] - ref[1], b[2] - ref[2]];
  const ad = [c[0] - ref[0], c[1] - ref[1], c[2] - ref[2]];
  const cross = [
    ac[1] * ad[2] - ac[2] * ad[1],
    ac[2] * ad[0] - ac[0] * ad[2],
    ac[0] * ad[1] - ac[1] * ad[0],
  ];
  return (ab[0] * cross[0] + ab[1] * cross[1] + ab[2] * cross[2]) / 6;
}

// Patch volume from a lattice triangulation: quads (r,c)-(r,c+1)-(r+1,c+1)/
// (r+1,c) split into two triangles, tetra volume from `ref`.
// ref MUST be a FIXED point (the rest centroid) when measuring volume
// change: a reference recomputed from the current positions moves with
// the deformation and cancels the signal (a flat surface patch has ~0
// volume from its own moving centroid). When ref is omitted it defaults
// to the positions' centroid (fine for a single static measurement).
export function patchVolume(positions, rows, cols, ref) {
  if (!positions.length) return 0;
  const centroid = ref || (() => {
    const c = [0, 0, 0];
    for (const p of positions) { c[0] += p.pos[0]; c[1] += p.pos[1]; c[2] += p.pos[2]; }
    c[0] /= positions.length; c[1] /= positions.length; c[2] /= positions.length;
    return c;
  })();
  const at = (r, c) => positions.find((p) => p.row === r && p.col === c);
  let v = 0;
  for (let r = 0; r < rows - 1; r++) {
    for (let c = 0; c < cols - 1; c++) {
      const a = at(r, c), b = at(r, c + 1), d = at(r + 1, c + 1), e = at(r + 1, c);
      if (!a || !b || !d || !e) continue;
      v += tetraVolume(centroid, a.pos, b.pos, d.pos);
      v += tetraVolume(centroid, a.pos, d.pos, e.pos);
    }
  }
  return Math.abs(v);
}

// Local Distortion: stiffness scale for a spring under compression.
// compression = max(0, (restLen - len) / restLen); scale = 1 + gain * compression.
export function distortionScale(restLen, len, gain = 2) {
  const compression = Math.max(0, (restLen - len) / restLen);
  return 1 + gain * compression;
}

// Depth Physics: stiffness scale for a bone pushed inward.
// inward = displacement toward the head (m), limit = the 6DoF linear
// limit (m); scale = 1 + gain * (inward / limit), clamped to [1, 1+gain].
export function depthScale(inward, limit, gain = 3) {
  const t = Math.min(1, Math.max(0, inward / limit));
  return 1 + gain * t;
}

// --- attach ---------------------------------------------------------------

// gridJson: cheek-grid.json (virtualBones with side/row/col/world +
// anchorsWorld.head). options: { pressureGain, distortGain, depthGain,
// linearLimit }.
export function attachNaturalis(sys, gridJson, options = {}) {
  const opts = {
    pressureGain: options.pressureGain ?? 20, // m/s^2 per unit volume deficit
    distortGain: options.distortGain ?? 2,
    depthGain: options.depthGain ?? 3,
    linearLimit: options.linearLimit ?? 0.01,
  };
  const headRest = gridJson.anchorsWorld.head;
  const sides = {};
  for (const side of ['L', 'R']) {
    const bones = gridJson.virtualBones.filter((b) => b.side === side);
    const positions = bones.map((b) => ({ row: b.row, col: b.col, pos: b.world }));
    // Fixed reference: the HEAD anchor (inside the skull, ~9 cm from the
    // cheek surface). The rest centroid sits IN the nearly-flat patch
    // surface, so the rest volume from it is ~0 and the deficit ratio is
    // 0/0. The head anchor gives a substantial, well-defined wedge volume
    // between the cheek surface and the skull. (The current head position
    // is used per frame so head motion does not register as volume change.)
    const restVolume = patchVolume(positions, 4, 5, headRest);
    const outward = {};
    for (const b of bones) {
      const d = [b.world[0] - headRest[0], b.world[1] - headRest[1], b.world[2] - headRest[2]];
      const l = Math.hypot(d[0], d[1], d[2]) || 1;
      outward[b.name] = [d[0] / l, d[1] / l, d[2] / l];
    }
    sides[side] = { bones, restVolume, outward };
  }
  // Base linear stiffness per cheek bone (from the built 6DoF constraint).
  const baseStiff = new Map();
  for (const con of sys.constraints) {
    if (con.type !== 'generic-6dof') continue;
    if (isCheekBone(con.boneA)) baseStiff.set(con.boneA.name.toLowerCase(), con.params.linStiff.x);
  }
  const handle = { sys, gridJson, opts, sides, baseStiff, lastVolumeDeficit: { L: 0, R: 0 } };

  sys.hooks.beforeSubsteps.push(() => applyNaturalis(handle));
  sys.naturalis = handle;
  return handle;
}

function boneWorldPos(bone) {
  const p = bone.rig.getWorldTransform().getOrigin();
  return [p.x(), p.y(), p.z()];
}

function applyNaturalis(handle) {
  const { sys, opts, sides, baseStiff } = handle;
  const { Ammo } = sys;
  for (const side of ['L', 'R']) {
    const s = sides[side];
    // Current lattice positions (world).
    const positions = [];
    const bonesByName = new Map();
    for (const b of s.bones) {
      const bone = sys.bones.get(b.name.toLowerCase());
      if (!bone) continue;
      const pos = boneWorldPos(bone);
      positions.push({ row: b.row, col: b.col, pos });
      bonesByName.set(b.name, { bone, rest: b.world, outward: s.outward[b.name] });
    }
    // 1. Mesh Pressure: volume deficit -> outward force on every bone.
    // Measured against the CURRENT head position (so head motion does not
    // register as volume change); rest volume was measured from the rest
    // head position at attach.
    const headBone = sys.bones.get('head');
    const headCur = headBone ? boneWorldPos(headBone) : handle.gridJson.anchorsWorld.head;
    const vol = patchVolume(positions, 4, 5, headCur);
    const deficit = s.restVolume > 0 ? Math.max(0, (s.restVolume - vol) / s.restVolume) : 0;
    handle.lastVolumeDeficit[side] = deficit;
    // 3. Depth Physics: per-bone inward displacement -> stiffness scale.
    for (const [name, { bone, rest, outward }] of bonesByName) {
      const cur = boneWorldPos(bone);
      const disp = [cur[0] - rest[0], cur[1] - rest[1], cur[2] - rest[2]];
      // Inward = displacement opposing the outward normal.
      const inward = -(disp[0] * outward[0] + disp[1] * outward[1] + disp[2] * outward[2]);
      const k0 = baseStiff.get(name.toLowerCase()) ?? 20;
      const k = k0 * depthScale(inward, opts.linearLimit, opts.depthGain);
      const con = sys.constraints.find((c) => c.type === 'generic-6dof' && c.boneA === bone);
      if (con) {
        for (let i = 0; i < 3; i++) con.ammo.setStiffness(i, k, true);
      }
      // 1 (cont.): pressure force along the outward normal.
      if (deficit > 0) {
        const a = opts.pressureGain * deficit;
        const f = bone.mass * a;
        bone.rig.applyCentralForce(new Ammo.btVector3(outward[0] * f, outward[1] * f, outward[2] * f));
      }
    }
  }
}
