// honeybebou-tongue-drive.mjs — Lane 3 (Honeybebou new-model program).
//
// PROTRUSION ACTIVATION for the W8/W9 XPBD tet tongue. Closes hook-report
// gap #1 (2026-11-17): driveTongue() has NO tongueOut/protrusion input —
// protrusion could only come from the kinematic seed, and the v3 bone pose
// stretches the tet volume +41% (early) to +178% (peak tongueOut), a
// hydrostat violation. This module adds the missing activation so the
// tongue can protrude from its own muscle action, seed-free.
//
// MECHANISM (muscular hydrostat, Kier & Smith 1985; ArtiSynth method
// reference, same as xpbd-tongue.mjs): the tongue is a constant-volume
// muscular hydrostat. Transverse + vertical muscle fibres run ACROSS the
// tongue (X = width, Z = height in Adri bind space; long axis Y). When
// they SHORTEN, the cross-section shrinks, and the tet VOLUME constraint
// (already in the XPBD world) converts that into LONGITUDINAL extension —
// the tongue gets longer AND thinner as it comes out, fatter/wider as it
// retracts. That is the fatten/thin/widen biology, not a kinematic scale.
//
// This function does NOT lengthen longitudinal edges itself: that would
// double-count the volume constraint and re-introduce the stretch. It
// only shortens transverse/vertical edges; the extension is the solver's
// answer to the volume constraint.
//
// MEASURED CALIBRATION (Honeybebou reel 2375345066557785):
//   - extension envelope: tip 704 px below the lip line max @f17
//     (0.1032 mm/px -> ~72.7 mm); clip tongueOut max 0.988 @f19,
//     0.911 @f142, 0.000 @f156+.
//   - width profile at full extension: tip ~13.8 mm, mid 22-26 mm,
//     max ~29.7 mm (taper ~1:2.1 tip:base).
//   - same-section thinning during sustained extension (ext ~660 px
//     constant, f0 -> f144): mid-band -32%, tip -42%.
//   - tet testbed (Adri): 1,130 nodes / 4,530 tets, 36 x 57 x 18 mm.
// See honeybebou-tongue-model.json for the full measured model.
//
// USE (alongside the landed driveTongue — do not modify xpbd-tongue.mjs):
//   import { driveTongueProtrusion, createProtrusionDriver } from './honeybebou-tongue-drive.mjs';
//   const protrude = createProtrusionDriver(tongue);   // once (holds slew state)
//   per frame, AFTER driveTongue(tongue, ch):
//   protrude({ ext: ch.tongueOut ?? 0 });               // ext 0..1
// The driver slew-limits each edge's scale (max 2%/frame toward target,
// same as driveTongue) so activation ramps like real muscle, and it
// composes multiplicatively with driveTongue's own edge scales — it
// re-applies every frame because driveTongue rewrites world.edges[].rest
// from its own scales each call.
//
// HONEST LIMIT (measured in the seed-free test, see the lane report):
// the activation alone (no kinematic seed) is reported with its measured
// tip travel vs ext. Where it does not reach the full envelope, the
// harness run stays in seeded-projector mode (kinematic seed + XPBD
// projection + volume correction) and the report says so. The activation
// is the live mechanism; the seed is the pose target, not the physics.

const GAIN = 0.20; // max rest-length shortening on a fully-aligned edge at ext=1
const SLEW = 0.02; // max scale change per frame toward target (muscle ramp)
const MIN_SCALE = 0.55; // same floor as driveTongue (never invert an edge)

export function createProtrusionDriver(tongue) {
  const { edgeList, world } = tongue;
  const scales = new Float32Array(edgeList.length).fill(1);
  // Precompute per-edge transverse + vertical alignment weights once.
  const wCross = new Float32Array(edgeList.length);
  for (let e = 0; e < edgeList.length; e++) {
    const [dx, , dz] = edgeList[e].dir;
    wCross[e] = dx * dx + dz * dz; // transverse (X) + vertical (Z) fibre share
  }

  // ext: 0..1 protrusion (clip tongueOut). Returns the mean applied scale
  // (diagnostic: 1 = no shortening, lower = stronger transverse squeeze).
  function drive({ ext = 0 }) {
    const e = Math.max(0, Math.min(1, ext));
    let sum = 0;
    for (let i = 0; i < edgeList.length; i++) {
      const target = Math.max(MIN_SCALE, 1 - GAIN * e * wCross[i]);
      const cur = scales[i];
      const next = cur + Math.max(-SLEW, Math.min(SLEW, target - cur));
      scales[i] = next;
      sum += next;
      // Compose with driveTongue's scale: driveTongue already set
      // world.edges[i].rest = ed.rest * tongue.scales[i]; multiply the
      // protrusion factor on top. Re-applied every frame by design.
      world.edges[i].rest = world.edges[i].rest * next;
    }
    return sum / edgeList.length;
  }

  return { drive, scales, GAIN, SLEW };
}

// One-shot convenience wrapper (no slew state — the caller owns the driver
// for ramped use; use createProtrusionDriver for per-frame runs).
export function driveTongueProtrusion(tongue, { ext = 0 }) {
  const { edgeList, world } = tongue;
  const e = Math.max(0, Math.min(1, ext));
  for (let i = 0; i < edgeList.length; i++) {
    const [dx, , dz] = edgeList[i].dir;
    const wCross = dx * dx + dz * dz;
    const f = Math.max(MIN_SCALE, 1 - GAIN * e * wCross);
    world.edges[i].rest = world.edges[i].rest * f;
  }
}
