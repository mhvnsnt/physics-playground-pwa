// Tongue sliding pass for the W10 FSMP port.
//
// Owner defect (d): the tongue phases/clips through teeth and lips —
// it needs real collision so it SLIDES over teeth/lips, realistic and
// human-like. This is the FSMP bone-chain layer of that fix: the tongue
// bones (tongue01-04) are dynamic FSMP bones (adri-fsmp.xml) and this
// pass collides them against the W8W9 teeth SDF
// (docs/build-a-bitch/ceiling/w8w9/adri-teeth-sdf-probes.json, 120
// probes on a 5x6x4 grid, bind/mesh-local, Blender Z-up space).
// The XPBD tongue tet mesh (W8W9, adri-tongue-tet.json) is the skin
// layer — FSMP is the bone-chain layer, one system, don't duplicate.
//
// How it works: each tongue bone is a sphere of radius r (the local
// flesh thickness around the bone, measured from the W8W9 tongue surface
// in gen-tongue.mjs) against the teeth SDF. If sdf(centre) < r, the bone
// is pushed out along the SDF gradient by (r - sdf) — a positional
// correction via setRigTransform (all three stores, same as CBPC) — and
// its inward normal velocity is removed (restitution 0). The tangential
// velocity is preserved, damped only by Coulomb friction — the tangential
// loss is at most mu * (the normal velocity removed), so a bone resting
// against the teeth slides freely while a bone driven into them is
// dragged: the bone SLIDES along the teeth instead of sticking or
// clipping through.
//
// Frames: the SDF probes are Blender Z-up; the port is three.js Y-up.
//   three (x, y, z) = blender (x, z, -y)
//   blender (x, y, z) = three (x, -z, y)
// (Verified: DEF-spine.007 head in Blender [-0.0001, 0.0188, 1.6245] is
// the W10 head anchor in three.js [-0.0001, 1.6245, -0.0188].)
//
// Sampling: trilinear interpolation over the probe grid, clamped to the
// box outside it (tongue01 sits 3.9 mm outside the box in y — clamping
// reads the box edge, a reasonable approximation since the teeth are in
// front of the tongue root). Gradient by central finite differences at
// the grid spacing; one-sided at the box boundary.
//
// LIMITS (recorded, not hidden): the SDF is BIND-POSE only — the lower
// teeth move with the jaw, but this field does not. The proof runs the
// jaw static (idle), where bind == current. A jaw-open animation needs
// the lower-teeth SDF re-sampled per jaw pose (a follow-up, not this
// lane). The grid is coarse (10 mm in x/y, ~7.3 mm in z), so the
// gradient is noisy — the push-out direction is right, the exact
// contact point is approximate. Lips are not in this SDF (teeth only);
// lip collision is a follow-up once a lip SDF exists.

import { setRigTransform } from './fsmp.mjs';

export const TONGUE_VERSION = '1.0.0';

// three.js Y-up <-> Blender Z-up (see the module header for the proof).
export function threeToBlender(p) { return [p[0], -p[2], p[1]]; }
export function blenderToThree(p) { return [p[0], p[2], -p[1]]; }

// Build a trilinear SDF sampler from the W8W9 probes file.
// Returns { xs, ys, zs, values (Float64Array, index ix*ny*nz + iy*nz + iz),
//           spacing, sample(pBlender), gradient(pBlender) }.
export function loadTeethSdf(probesJson) {
  const probes = probesJson.probes;
  const xs = [...new Set(probes.map((p) => p.p[0]))].sort((a, b) => a - b);
  const ys = [...new Set(probes.map((p) => p.p[1]))].sort((a, b) => a - b);
  const zs = [...new Set(probes.map((p) => p.p[2]))].sort((a, b) => a - b);
  const nx = xs.length, ny = ys.length, nz = zs.length;
  const values = new Float64Array(nx * ny * nz);
  const ixOf = (v, axis) => axis.indexOf(v);
  for (const p of probes) {
    const ix = ixOf(p.p[0], xs), iy = ixOf(p.p[1], ys), iz = ixOf(p.p[2], zs);
    values[ix * ny * nz + iy * nz + iz] = p.sdf_m;
  }
  const spacing = [
    (xs[nx - 1] - xs[0]) / (nx - 1),
    (ys[ny - 1] - ys[0]) / (ny - 1),
    (zs[nz - 1] - zs[0]) / (nz - 1),
  ];
  function cell(p, axis, n) {
    // Bracketing pair by SEARCHING the axis values, not a linear map:
    // the z axis is unevenly spaced (1.6, 1.608, 1.615, 1.622 — the
    // first step is 8 mm, the rest 7 mm). A linear map misplaces z=1.608
    // at index 1.09 instead of 1.0 and returns the wrong value.
    const a = axis[0], b = axis[n - 1];
    const c = Math.min(Math.max(p, a), b);
    let i = 0;
    while (i < n - 2 && c > axis[i + 1]) i++;
    const span = axis[i + 1] - axis[i];
    return [i, span > 1e-12 ? (c - axis[i]) / span : 0];
  }
  function at(ix, iy, iz) { return values[ix * ny * nz + iy * nz + iz]; }
  function sample(p) {
    const [ix, fx] = cell(p[0], xs, nx);
    const [iy, fy] = cell(p[1], ys, ny);
    const [iz, fz] = cell(p[2], zs, nz);
    // Trilinear interpolation.
    const c00 = at(ix, iy, iz) * (1 - fx) + at(ix + 1, iy, iz) * fx;
    const c01 = at(ix, iy, iz + 1) * (1 - fx) + at(ix + 1, iy, iz + 1) * fx;
    const c10 = at(ix, iy + 1, iz) * (1 - fx) + at(ix + 1, iy + 1, iz) * fx;
    const c11 = at(ix, iy + 1, iz + 1) * (1 - fx) + at(ix + 1, iy + 1, iz + 1) * fx;
    const c0 = c00 * (1 - fy) + c10 * fy;
    const c1 = c01 * (1 - fy) + c11 * fy;
    return c0 * (1 - fz) + c1 * fz;
  }
  function gradient(p) {
    // Finite difference across the grid cell containing p on each axis
    // (the z axis is uneven — see cell()). First-order on this coarse
    // grid, but the direction is right, which is what the push-out needs.
    const g = [0, 0, 0];
    const axes = [xs, ys, zs];
    for (let a = 0; a < 3; a++) {
      const [i] = cell(p[a], axes[a], axes[a].length);
      const pp = [...p], pm = [...p];
      pp[a] = axes[a][i + 1]; pm[a] = axes[a][i];
      const dh = pp[a] - pm[a];
      g[a] = dh > 1e-9 ? (sample(pp) - sample(pm)) / dh : 0;
    }
    return g;
  }
  return { xs, ys, zs, values, spacing, sample, gradient };
}

// Attach the tongue sliding pass to a loaded FSMP system.
// sdf: from loadTeethSdf. tongueJson: tongue-anchors.json (bones with
// `three` rest positions and `radius`). options: { friction = 0.3 }.
// Returns a handle { sys, sdf, radii, friction, lastCollisions,
// lastMaxPenetration, lastSdf (per bone), detach }.
export function attachTongue(sys, sdf, tongueJson, options = {}) {
  if (!sys.hooks || !Array.isArray(sys.hooks.beforeSubsteps)) {
    throw new Error('attachTongue: sys.hooks.beforeSubsteps missing — load a system built by fsmp.mjs');
  }
  const friction = options.friction !== undefined ? options.friction : 0.3;
  const radii = {};
  for (const [name, rec] of Object.entries(tongueJson.bones)) {
    if (name.startsWith('tongue0') && rec.radius) radii[name] = rec.radius;
  }
  // Rest baseline: the tongue rests NEAR the teeth in the source model,
  // and the SDF is coarse (10 mm) — a bone's rest sdf is the reference
  // for "how deep is it, relative to rest". Only penetration BEYOND the
  // rest contact is corrected: penetration = max(0, sdf_rest - sdf).
  // Measured on Adri: tongue03 rest sdf 16.39 mm vs radius 9.9 mm (a
  // 6.5 mm clearance at rest — no rest overlap on this model). The
  // baseline is a safety net for models/poses where the tongue does
  // rest in contact, so the pass never shoves the tongue off the teeth
  // at rest to "fix" a contact that is the anatomy.
  const restSdf = {};
  for (const name of Object.keys(radii)) {
    const bone = sys.bones.get(name.toLowerCase());
    if (!bone) continue;
    const p = bone.rig.getWorldTransform().getOrigin();
    restSdf[name] = sdf.sample(threeToBlender([p.x(), p.y(), p.z()]));
  }
  const handle = {
    sys, sdf, radii, friction, restSdf,
    lastCollisions: 0,
    lastMaxPenetration: 0,
    lastSdf: {},
    detach: null,
  };

  function applyTongue() {
    const { Ammo } = sys;
    let collisions = 0;
    let maxPen = 0;
    const lastSdf = {};
    for (const [name, radius] of Object.entries(radii)) {
      const bone = sys.bones.get(name.toLowerCase());
      if (!bone || bone.mass === 0) continue;
      const t = bone.rig.getWorldTransform();
      const p = t.getOrigin();
      const posThree = [p.x(), p.y(), p.z()];
      const posBlender = threeToBlender(posThree);
      const s = sdf.sample(posBlender);
      lastSdf[name] = s;
      // Only penetration beyond the rest contact is corrected (see the
      // rest-baseline note at attach).
      const pen = Math.max(0, (restSdf[name] !== undefined ? restSdf[name] : radius) - s);
      if (pen <= 0) continue;
      // Gradient in Blender space -> three.js space (a direction, so the
      // same component map as a position: (gx, gy, gz)_b -> (gx, gz, -gy)).
      const gB = sdf.gradient(posBlender);
      const gl = Math.hypot(gB[0], gB[1], gB[2]);
      const nB = gl > 1e-9 ? [gB[0] / gl, gB[1] / gl, gB[2] / gl] : [0, 0, 1];
      const n = [nB[0], nB[2], -nB[1]];
      // Positional correction: push out along the gradient by the
      // penetration depth.
      const newPos = [posThree[0] + n[0] * pen, posThree[1] + n[1] * pen, posThree[2] + n[2] * pen];
      const nt = new Ammo.btTransform();
      nt.setIdentity();
      nt.setOrigin(new Ammo.btVector3(newPos[0], newPos[1], newPos[2]));
      nt.setRotation(t.getRotation());
      setRigTransform(bone, nt);
      // Velocity: remove the inward normal component (restitution 0),
      // then Coulomb friction on the tangential part: the tangential
      // velocity loss is at most mu * (the normal velocity removed) —
      // a bone merely resting against the teeth (vn ~ 0) slides freely,
      // while a bone driven INTO the teeth is dragged. A flat per-frame
      // (1-mu) scale would kill a slide in a few frames (0.7^30 ~ 0).
      const v = bone.rig.getLinearVelocity();
      const vn = v.x() * n[0] + v.y() * n[1] + v.z() * n[2];
      let vx = v.x(), vy = v.y(), vz = v.z();
      let vnRemoved = 0;
      if (vn < 0) { vx -= vn * n[0]; vy -= vn * n[1]; vz -= vn * n[2]; vnRemoved = -vn; }
      const vt = Math.hypot(vx, vy, vz);
      if (vt > 1e-9 && vnRemoved > 0) {
        const loss = Math.min(friction * vnRemoved, vt);
        const s = (vt - loss) / vt;
        vx *= s; vy *= s; vz *= s;
      }
      bone.rig.setLinearVelocity(new Ammo.btVector3(vx, vy, vz));
      collisions++;
      if (pen > maxPen) maxPen = pen;
    }
    handle.lastCollisions = collisions;
    handle.lastMaxPenetration = maxPen;
    handle.lastSdf = lastSdf;
  }

  sys.hooks.beforeSubsteps.push(applyTongue);
  handle.detach = () => {
    const i = sys.hooks.beforeSubsteps.indexOf(applyTongue);
    if (i >= 0) sys.hooks.beforeSubsteps.splice(i, 1);
  };
  return handle;
}
