// Physique Lab solver contract — standalone, no Rapier binary needed here.
// PWA defaults (from the shipped labs, documented not re-derived):
//   jiggle (Verlet rope): stiffness 60, damping 1.4, gravity -9.8,
//     categories breast, butt, thigh, belly, hair, tail, skirt
//   softbody (XPBD proxy cage): stiffness 12, damping 0.12, pressure 0.8,
//     low-poly proxy cage with a volume target
// This module is the CONTRACT: any new model plugs in by giving it a
// chain (points + rest lengths) or a cage (particles + edges + rest
// volume) — no per-model code. Rapier itself is used in the PWA for
// rigid/ragdoll bodies; the softbody/jiggle math here is the Verlet/XPBD
// form the labs already ship, extracted so it can be tested in Node.
const JIGGLE = { stiffness: 60, damping: 1.4, gravity: -9.8 };
const SOFTBODY = { stiffness: 12, damping: 0.12, pressure: 0.8 };

// Verlet jiggle chain: points with rest lengths, root locked.
function jiggleStep(chain, dt, impulse) {
  // chain: { points: [{x,y,z, px,py,pz, locked}], rest: [lengths] }
  const pts = chain.points;
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i];
    if (p.locked) continue;
    const vx = (p.x - p.px) * (1 - JIGGLE.damping * dt);
    const vy = (p.y - p.py) * (1 - JIGGLE.damping * dt);
    const vz = (p.z - p.pz) * (1 - JIGGLE.damping * dt);
    p.px = p.x; p.py = p.y; p.pz = p.z;
    p.x += vx; p.y += vy + JIGGLE.gravity * dt * dt; p.z += vz;
    if (impulse && i === pts.length - 1) { p.x += impulse.x; p.y += impulse.y; p.z += impulse.z; }
  }
  // Distance constraints, stiffness-scaled, 3 iterations.
  for (let it = 0; it < 3; it++) {
    for (let i = 0; i < chain.rest.length; i++) {
      const a = pts[i], b = pts[i + 1];
      const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
      const d = Math.hypot(dx, dy, dz) || 1e-6;
      const diff = (d - chain.rest[i]) / d * 0.5 * (JIGGLE.stiffness / 60);
      if (!a.locked) { a.x += dx * diff; a.y += dy * diff; a.z += dz * diff; }
      if (!b.locked) { b.x -= dx * diff; b.y -= dy * diff; b.z -= dz * diff; }
    }
  }
}

// XPBD softbody blob: 8 particles on a cube, edges + volume target.
// Pressure pushes particles outward/inward toward rest volume.
function softbodyStep(blob, dt) {
  const pts = blob.particles;
  for (const p of pts) {
    const vx = (p.x - p.px) * (1 - SOFTBODY.damping);
    const vy = (p.y - p.py) * (1 - SOFTBODY.damping);
    const vz = (p.z - p.pz) * (1 - SOFTBODY.damping);
    p.px = p.x; p.py = p.y; p.pz = p.z;
    p.x += vx; p.y += vy - 9.8 * dt * dt; p.z += vz;
  }
  // Edge constraints.
  for (let it = 0; it < 2; it++) {
    for (const [i, j, rest] of blob.edges) {
      const a = pts[i], b = pts[j];
      const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
      const d = Math.hypot(dx, dy, dz) || 1e-6;
      const diff = (d - rest) / d * 0.5 * (SOFTBODY.stiffness / 12);
      a.x += dx * diff; a.y += dy * diff; a.z += dz * diff;
      b.x -= dx * diff; b.y -= dy * diff; b.z -= dz * diff;
    }
  }
  // Volume: cube side from centroid spread; pressure corrects toward rest.
  let cx = 0, cy = 0, cz = 0;
  for (const p of pts) { cx += p.x; cy += p.y; cz += p.z; }
  cx /= pts.length; cy /= pts.length; cz /= pts.length;
  let vol = 0;
  for (const p of pts) vol += Math.hypot(p.x - cx, p.y - cy, p.z - cz);
  vol /= pts.length;
  const err = (blob.restSpread - vol) / blob.restSpread * SOFTBODY.pressure;
  for (const p of pts) {
    const dx = p.x - cx, dy = p.y - cy, dz = p.z - cz;
    const d = Math.hypot(dx, dy, dz) || 1e-6;
    p.x += dx / d * err * 0.1; p.y += dy / d * err * 0.1; p.z += dz / d * err * 0.1;
  }
  return vol;
}

function makeChain(n, spacing) {
  const points = [];
  for (let i = 0; i < n; i++) points.push({ x: 0, y: -i * spacing, z: 0, px: 0, py: -i * spacing, pz: 0, locked: i === 0 });
  return { points, rest: Array(n - 1).fill(spacing) };
}
function makeBlob(side) {
  const particles = [];
  for (const x of [-side, side]) for (const y of [-side, side]) for (const z of [-side, side])
    particles.push({ x, y, z, px: x, py: y, pz: z });
  const edges = [];
  for (let i = 0; i < particles.length; i++) for (let j = i + 1; j < particles.length; j++) {
    const a = particles[i], b = particles[j];
    const d = Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
    if (d <= side * 2 + 1e-6) edges.push([i, j, d]);
  }
  let spread = 0; for (const p of particles) spread += Math.hypot(p.x, p.y, p.z); spread /= particles.length;
  return { particles, edges, restSpread: spread };
}
// v2 change only: browser-safe export (v1 threw on `module` in a browser).
// Node behaviour is unchanged.
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { JIGGLE, SOFTBODY, jiggleStep, softbodyStep, makeChain, makeBlob };
} else if (typeof window !== 'undefined') {
  window.PhysiqueRapier = { JIGGLE, SOFTBODY, jiggleStep, softbodyStep, makeChain, makeBlob };
}
