// CBPC sphere collision pass for the W10 FSMP port.
//
// CBPC (methods-only — source NOT LOCATED, Nexus only; see STACK-RANKED.md
// R5 #2 and gen-cbpc.mjs): collision spheres fitted to the body per zone
// (centre + radius) so flesh zones collide with hands and other body
// parts. This is a clean-room own-build in original code.
//
// How it works: the asset (adri-cbpc.json) carries spheres on KINEMATIC
// bones (upper arm, forearm, spine, thigh — the body wall) with centres in
// bone-local space, plus a radius per DYNAMIC physics bone (the flesh
// zones: cheek lattice + breast chain) and an `excludes` map of pairs
// that never collide (a zone never collides with the body it is anchored
// to — the breast with the chest/belly spheres it sits on at rest).
//
// The pass registers on sys.hooks.beforeSubsteps (the same phase as the
// HDT custom collision in fsmp-collision.mjs: a pre-step positional
// correction on the current positions). Each frame, for each sphere and
// each dynamic bone: if the spheres overlap, the dynamic bone is pushed
// out along the normal by the penetration depth (positional correction
// via setRigTransform on all three stores) and its inward normal velocity
// is removed (restitution 0 — flesh does not bounce off the arm).
//
// The kinematic bones' current world transforms come from a pose
// provider supplied by the caller (the runtime reads them from the
// animated skeleton; the test reads them from a mock skeleton), because
// the CBPC sphere bones are NOT physics bones and the port does not own
// the skeleton:
//   poseProvider.getWorld(boneName) -> { pos: [x,y,z], quat: {x,y,z,w} } | null
//
// FSMP bones are registered with group/mask 0,0 so Bullet's broadphase
// skips bone-vs-bone collision (S4 §1) — this pass is the only
// bone-vs-body contact, through the custom substrate, not the dispatcher.

import { setRigTransform } from './fsmp.mjs';
import { quatRotate } from './fsmp.mjs';

export const CBPC_VERSION = '1.0.0';

// Attach the CBPC pass to a loaded FSMP system.
// Returns a handle { sys, spheres, dynamicRadii, excludes, lastCollisions,
// lastMaxPenetration, detach }.
export function attachCbpc(sys, cbpcJson, poseProvider) {
  if (!sys.hooks || !Array.isArray(sys.hooks.beforeSubsteps)) {
    throw new Error('attachCbpc: sys.hooks.beforeSubsteps missing — load a system built by fsmp.mjs');
  }
  if (!poseProvider || typeof poseProvider.getWorld !== 'function') {
    throw new Error('attachCbpc: poseProvider.getWorld(boneName) is required');
  }
  const spheres = cbpcJson.spheres.map((s) => ({
    bone: s.bone,
    center: [...s.center],
    radius: s.radius,
  }));
  const dynamicRadii = { ...cbpcJson.dynamicRadii };
  const excludes = cbpcJson.excludes || {};
  const handle = {
    sys,
    spheres,
    dynamicRadii,
    excludes,
    lastCollisions: 0,
    lastMaxPenetration: 0,
    detach: null,
  };

  function applyCbpc() {
    const { Ammo } = sys;
    let collisions = 0;
    let maxPen = 0;
    // World centres of the kinematic spheres, from the current pose.
    const worldSpheres = [];
    for (const s of spheres) {
      const pose = poseProvider.getWorld(s.bone);
      if (!pose) continue;
      const c = quatRotate(pose.quat, { x: s.center[0], y: s.center[1], z: s.center[2] });
      worldSpheres.push({
        bone: s.bone,
        center: [pose.pos[0] + c.x, pose.pos[1] + c.y, pose.pos[2] + c.z],
        radius: s.radius,
      });
    }
    for (const [name, radius] of Object.entries(dynamicRadii)) {
      const bone = sys.bones.get(name.toLowerCase());
      if (!bone || bone.mass === 0) continue; // kinematic anchors are not pushed
      const t = bone.rig.getWorldTransform();
      const p = t.getOrigin();
      const pos = [p.x(), p.y(), p.z()];
      const excluded = new Set(excludes[name] || []);
      for (const s of worldSpheres) {
        if (excluded.has(s.bone)) continue;
        const d = [pos[0] - s.center[0], pos[1] - s.center[1], pos[2] - s.center[2]];
        const dist = Math.hypot(d[0], d[1], d[2]);
        const minDist = radius + s.radius;
        if (dist >= minDist) continue;
        const pen = minDist - dist;
        // Normal: from the sphere centre to the bone (outward). Degenerate
        // (bone exactly at the sphere centre) -> +x fallback, same as the
        // HDT collision substrate.
        const n = dist > 1e-9 ? [d[0] / dist, d[1] / dist, d[2] / dist] : [1, 0, 0];
        // Positional correction: push the dynamic bone out by the full
        // penetration (the kinematic sphere does not move).
        const newPos = [pos[0] + n[0] * pen, pos[1] + n[1] * pen, pos[2] + n[2] * pen];
        const nt = new Ammo.btTransform();
        nt.setIdentity();
        nt.setOrigin(new Ammo.btVector3(newPos[0], newPos[1], newPos[2]));
        nt.setRotation(t.getRotation());
        setRigTransform(bone, nt);
        // Remove the inward normal velocity (restitution 0).
        const v = bone.rig.getLinearVelocity();
        const vn = v.x() * n[0] + v.y() * n[1] + v.z() * n[2];
        if (vn < 0) {
          bone.rig.setLinearVelocity(new Ammo.btVector3(
            v.x() - vn * n[0], v.y() - vn * n[1], v.z() - vn * n[2],
          ));
        }
        pos[0] = newPos[0]; pos[1] = newPos[1]; pos[2] = newPos[2];
        collisions++;
        if (pen > maxPen) maxPen = pen;
      }
    }
    handle.lastCollisions = collisions;
    handle.lastMaxPenetration = maxPen;
  }

  sys.hooks.beforeSubsteps.push(applyCbpc);
  handle.detach = () => {
    const i = sys.hooks.beforeSubsteps.indexOf(applyCbpc);
    if (i >= 0) sys.hooks.beforeSubsteps.splice(i, 1);
  };
  return handle;
}
