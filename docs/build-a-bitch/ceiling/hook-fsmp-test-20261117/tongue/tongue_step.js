// tongue_step.js — HARNESS-READY per-frame tongue collision step for the
// HOOK-FSMP program (2026-11-17, tongue-collision lane).
//
// PICK (reconciled 2026-11-17, see TONGUE-REPORT.md): W8/W9 XPBD tet tongue
// (`xpbd-tongue.mjs`, landed on main in mhvnsnt/physics-playground-pwa,
// docs/build-a-bitch/ceiling/w8w9/). It projects the tongue SURFACE (1,130
// tet nodes, skinned back to the 143-vert tongue patch) out of the REAL
// teeth triangles + lip capsules, with position-level Coulomb friction so
// the tongue SLIDES over teeth/lips instead of clipping. The W10 FSMP
// bone-slide (`fsmp-tongue.mjs`, attachTongue) was NOT picked for this clip:
// its 120-probe teeth SDF is out-of-grid on all 158 tongue-out frames
// (box z 1.600-1.622 m; the tongue drops to z ~1.52 m), so its pen/collision
// reads are clamped edge values, and its bone-sphere correction (up to
// 12.26 mm) would retract the protrusion. The bone layer is a follow-up
// once its SDF is replaced by a per-jaw rebuild (see §5 below).
//
// CALL SEQUENCE (exact, landed API only — no vendored copies of the core):
//   import { buildTongueWorld, driveTongue, buildMouthSDFs,
//            buildLipCapsules, skinTongue } from '<W8W9_DIR>/xpbd-tongue.mjs';
//   const step = createTongueStep({ tetData, mouthData });   // once
//   per frame, AFTER posing the tongue from the clip channels, BEFORE render:
//   const out = step.frame({ ch, seedPositions, jawAngleRad, jawDelta, dt });
//   // out.skinned: Float32Array(143*3) tongue-surface positions (bind space)
//   //   -> write into the tongue mesh verts. out.diagnostics carries the
//   //   per-frame correction (tipCorrectionMm) and clearance numbers.
//
// ASSETS (fetch from main — do not vendor):
//   docs/build-a-bitch/ceiling/w8w9/adri-tongue-tet.json  (1,130 nodes / 4,530 tets)
//   docs/build-a-bitch/ceiling/w8w9/adri-mouth.json       (teeth + lips + tongue patch)
//
// FRAMES: everything here is in BLENDER BIND space (the tet/mouth assets'
// space: tongue long axis Y, tip forward -Y, up +Z). The head rotation is
// common-mode — the jaw chain hangs off DEF-spine.007 and the upper teeth
// are skinned to the DEF head bone — so the caller MUST supply the seed
// positions and the jaw delta in HEAD-LOCAL (bind) space: transform the
// tongue bone world positions by the inverse head world matrix before
// seeding. (W10's attachTongue has the same requirement and does not do it;
// the proof ran head-static. If the harness seeds in world space with the
// head turned, the SDF reads are wrong by up to ~25 mm.)
//
// SEEDING: the XPBD world's rest state is BIND. Seeding the v3 pose without
// anchors makes the edge/tet rest lengths (bind lengths) retract the tongue
// ~34 mm back to bind (measured). So the step holds the kinematic seed with
// shape-memory anchors (landed setAnchor + world.rest): world.rest = seed,
// setAnchor(i, 0.3) for free nodes. The pinned root nodes are re-based to
// their jaw-rotated rest positions each frame (the root rides the jaw).
// driveTongue() then reshapes edge rest lengths toward the channel pose and
// the SDF/capsule contacts (which run LAST in every substep) push
// penetrating nodes out. Measured on the hook clip (9 smoke frames):
// seeded node penetration -3.87 mm -> -0.49..-1.22 mm after solve,
// tip correction <= 5.04 mm, contacts resolved per frame.
//
// KNOWN GAPS (measured, reported to the parent — not patched here):
//   (1) driveTongue() has NO tongueOut/protrusion input: protrusion currently
//       comes ONLY from the kinematic seed. The v3 bone pose stretches the
//       tet volume +41% (early frames) to +178% (peak tongueOut) — a hydrostat
//       violation. A protrusion activation (transverse/vertical fibre
//       shortening -> longitudinal extension via the volume constraint) is
//       needed upstream for a seed-free drive.
//   (2) 'closest' SDF contact uses the SIGNED grid sample as its broadphase:
//       nodes beside the open tooth row whose grid sample reads far (sign
//       artifact) escape contact. Measured residual after solve: -0.49..-1.22 mm
//       (W8 acceptance is >= -0.2 mm). Upstream fix: unsigned/closestPoint
//       broadphase for open surfaces.
//   (3) buildMouthSDFs() hardcodes 6 mm grid padding — fine for XPBD particles
//       (r = 1.5 mm) but NOT for bone-sphere sampling (radii 8-15 mm). Do not
//       reuse the grid for bone spheres without a padding fix upstream.
//   (4) The rest pose itself overlaps the lower teeth (256 intersecting
//       tongue/teeth tri pairs at rest — source-model anatomy, cf. the W8
//       report's accepted 5-vert floor). The step projects the CLIP pose;
//       it does not (and must not) "fix" rest. Acceptance is: no MORE
//       intersection than rest, i.e. clipAddedIntersectPairs <= 0.

import {
  buildTongueWorld,
  driveTongue,
  buildMouthSDFs,
  buildLipCapsules,
  skinTongue,
} from './w8w9/xpbd-tongue.mjs'; // <-- point at the landed w8w9 dir (adjust if the harness vendors it elsewhere)

// Saliva-lubricated contact (W8 test): wet mucosa on enamel mu ~0.02-0.05.
// 'closest' = exact closest-point contact: a tooth row is a surface, not a
// solid — the signed SDF traps nodes below the row.
const TEETH_MU = 0.04;
const SDF_SPACING = 0.003; // 3 mm, as in the W8 test
const JAW_BUCKET_RAD = 0.05; // teeth SDF rebuilt per 0.05 rad of jaw angle
const STEPS_PER_FRAME = 2; // world.step(1/30, 8, 2) x2, measured convergent
const SUBSTEPS = 8, ITERATIONS = 2;

export function createTongueStep({ tetData, mouthData, anchorK = 0.3 }) {
  const tongue = buildTongueWorld(tetData, {});
  const { world } = tongue;
  const lipCaps = buildLipCapsules(mouthData);
  for (const c of lipCaps) world.customSolvers.push((w, h) => c.solve(w, h));
  const lowerCaps = lipCaps.filter((c) => c.zone === 'lower_lip');
  const lowerBind = lowerCaps.map((c) => ({ a: [...c.a], b: [...c.b] }));
  const Jrest = mouthData.lowerJaw_matrix_local;
  const sdfCache = new Map(); // jaw bucket -> teethGrid
  const restVolume = world.restVolume();
  for (let i = 0; i < world.n; i++) {
    if (world.invMass[i] !== 0) world.setAnchor(i, anchorK);
  }

  function teethGridFor(jawAngleRad, jawR, jawT) {
    const bucket = Math.round(jawAngleRad / JAW_BUCKET_RAD) * JAW_BUCKET_RAD;
    if (sdfCache.has(bucket)) return sdfCache.get(bucket);
    // J(theta) = [R|t] @ Jrest — lower teeth (jaw-local) at this jaw angle.
    const Jt = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1]];
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 4; c++) {
        let s = 0;
        for (let k = 0; k < 3; k++) s += jawR[r][k] * Jrest[k][c];
        if (c === 3) s += jawT[r];
        Jt[r][c] = s;
      }
    }
    const { teethGrid } = buildMouthSDFs(
      { ...mouthData, lowerJaw_matrix_local: Jt },
      { spacing: SDF_SPACING },
    );
    sdfCache.set(bucket, teethGrid);
    return teethGrid;
  }

  function applyMat(R, t, p) {
    return [
      R[0][0] * p[0] + R[0][1] * p[1] + R[0][2] * p[2] + t[0],
      R[1][0] * p[0] + R[1][1] * p[1] + R[1][2] * p[2] + t[1],
      R[2][0] * p[0] + R[2][1] * p[1] + R[2][2] * p[2] + t[2],
    ];
  }

  // Exact clearance metric (W8 test's minClearance): closest-point teeth
  // clearance (teethGrid.closestPoint - particle radius) + lip-capsule
  // clearance. The SIGNED SDF distance is NOT used: below the tooth row it
  // reads negative for points merely beside the row (sign artifact).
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
    return { minClearMm: m * 1000, worst };
  }

  // Per-frame call. Inputs:
  //   ch: clip face channels { tongueOut (unused by drive — see gap 1),
  //         txTongueLateral, txTongueCurl, txTongueRoll, txTongueSway,
  //         txTonguePhase }
  //   seedPositions: Float32Array(n*3) tet-node positions in BLENDER BIND
  //     space for this frame, posed from the clip (nearest-bone LBS from the
  //     v3 bone matrices; see the lane's bone_matrices.json for the export).
  //     The harness MUST supply this — driveTongue alone cannot protrude.
  //   jawAngleRad: lowerJaw RX angle this frame (rad, for SDF bucketing).
  //   jawDelta: { R: 3x3, t: [3] } lowerJaw world-delta matrix in Blender
  //     bind space (frame vs rest) — rotates the lower teeth + lower lip.
  //   dt: frame dt in seconds (1/30 for the hook clip).
  // Returns { skinned, diagnostics }.
  function frame({ ch, seedPositions, jawAngleRad, jawDelta, dt = 1 / 30 }) {
    const tip = tongue.tipNode;
    const tipSeed = [seedPositions[tip * 3], seedPositions[tip * 3 + 1], seedPositions[tip * 3 + 2]];
    world.pos.set(seedPositions);
    world.prev.set(seedPositions);
    world.rest.set(seedPositions);
    for (let i = 0; i < world.n * 3; i++) world.vel[i] = 0;
    const teethGrid = teethGridFor(jawAngleRad, jawDelta.R, jawDelta.t);
    world.sdfs = [];
    world.addSDF(teethGrid, TEETH_MU, 0.0, 'closest');
    for (let k = 0; k < lowerCaps.length; k++) {
      const a = applyMat(jawDelta.R, jawDelta.t, lowerBind[k].a);
      const b = applyMat(jawDelta.R, jawDelta.t, lowerBind[k].b);
      lowerCaps[k].update(a, b);
    }
    const before = minClearance(teethGrid);
    driveTongue(tongue, {
      lateral: ch.txTongueLateral ?? 0,
      curl: ch.txTongueCurl ?? 0,
      roll: ch.txTongueRoll ?? 0,
      sway: ch.txTongueSway ?? 0,
      phase: ch.txTonguePhase ?? 0,
    });
    for (let s = 0; s < STEPS_PER_FRAME; s++) world.step(dt, SUBSTEPS, ITERATIONS);
    const after = minClearance(teethGrid);
    const tipAfter = [world.pos[tip * 3], world.pos[tip * 3 + 1], world.pos[tip * 3 + 2]];
    const tipCorrectionMm =
      Math.hypot(tipAfter[0] - tipSeed[0], tipAfter[1] - tipSeed[1], tipAfter[2] - tipSeed[2]) * 1000;
    const skinned = skinTongue(tongue, tetData); // Float32Array(143*3), bind space
    const v1 = world.totalVolume();
    return {
      skinned,
      diagnostics: {
        contacts: world.contacts,
        maxPenMm: world.maxPenetration * 1000,
        minClearBeforeMm: before.minClearMm,
        minClearAfterMm: after.minClearMm,
        worstAfter: after.worst,
        tipCorrectionMm,
        volDriftVsBindPct: (Math.abs(v1 - restVolume) / restVolume) * 100,
        teethGridCached: sdfCache.size,
      },
    };
  }

  return {
    frame,
    tongue,
    world,
    setAnchorK(k) {
      for (let i = 0; i < world.n; i++) {
        if (world.invMass[i] !== 0) world.setAnchor(i, k);
      }
    },
  };
}
