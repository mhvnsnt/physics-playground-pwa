// xpbd-skin.mjs — W9: full-body skin projection on the shared XPBD core.
// Clean-room ORIGINAL code. Builds on the LANDED Rapier + BVH stack
// (lane 12, PR #198) — it does not replace it:
//
//   Rapier 0.21.0 per-bone capsules (locked-dynamic, teleported from bones)
//     -> broad + bounce: contact EVENTS + restitution/friction, 0.4-1.1 ms/step.
//   three-mesh-bvh 0.7.8 (directionDepth FIXED on main, run 9: BVH depth
//     26.45 mm at press, 73 frames > 0) -> narrow + TRUTH: real mesh depth.
//   THIS module -> skin RESPONSE: XPBD skin projection (Macklin XPBD,
//     Vellum-style interleaved collision passes, vertex-ball radii from
//     local edge length — the Blender soft-body vertex-ball rule).
//     It turns "capsule says contact" into "skin touches, deforms and
//     bounces off" instead of rigid pop-out or phasing through.
//
// Architecture (R3 §4): two systems, one shared contract — the per-model
// collision asset in preset schema v1 (docs/build-a-bitch/squishyfx/
// presets/<model>.json, extended by this lane: `collision` block).
//
//  - Capsule contact is solved ANALYTICALLY per frame (segment distance),
//    because the arm moves every frame and rebuilding an SDF grid per frame
//    is unaffordable; the SDF path stays for static colliders (teeth, W8).
//    Position-level Coulomb friction mirrors the core's SDF friction.
//  - Link-pair collision filtering (Vellum `collisionignore` / Unreal
//    collision profiles): parent/child and same-limb neighbour pairs never
//    collide — the arm must not collide with its own shoulder at rest.
//  - Self-collision excludes 1-ring neighbours (mesh-connected verts are
//    held by edges, not by collision).
//  - Hair is EXCLUDED from every collision representation (Megami v25:
//    484,099 verts, 79% hair — the rule; Adri has no such hair mass).
//  - Native topology is the floor: the skin IS the shipped mesh, never
//    decimated; only the simulated particle set is a contact-zone subset.
import { XPBDWorld } from './xpbd-core.mjs';

// Per-model link-pair filter (Adri, from the measured capsule table):
// pairs that must NEVER generate a contact, even when their capsules touch.
// Parent/child (shoulder-elbow-wrist chain) + same-limb neighbours.
export const ADRI_FILTER_PAIRS = new Set([
  'chest:uarmL', 'uarmL:farmL', 'farmL:handL',
  'chest:uarmR', 'uarmR:farmR', 'farmR:handR',
  'hips:thighL', 'thighL:shinL', 'shinL:footL',
  'hips:thighR', 'thighR:shinR', 'shinR:footR',
  'hips:spine', 'spine:chest', 'chest:neck', 'neck:head',
  'uarmL:uarmR', // arms never collide across the chest at rest pose
]);

// Vertex-ball radius from local edge length (Blender soft-body rule:
// Ball Size = fraction of attached edge length). Returns Float32Array.
export function vertexBallRadii(positions, tris, fraction = 0.5) {
  const n = positions.length / 3;
  const sum = new Float32Array(n);
  const cnt = new Float32Array(n);
  for (const [a, b, c] of tris) {
    for (const [i, j] of [[a, b], [b, c], [c, a]]) {
      const dx = positions[j * 3] - positions[i * 3];
      const dy = positions[j * 3 + 1] - positions[i * 3 + 1];
      const dz = positions[j * 3 + 2] - positions[i * 3 + 2];
      const len = Math.sqrt(dx * dx + dy * dy + dz * dz);
      sum[i] += len; cnt[i]++;
      sum[j] += len; cnt[j]++;
    }
  }
  const r = new Float32Array(n);
  for (let i = 0; i < n; i++) r[i] = cnt[i] > 0 ? (sum[i] / cnt[i]) * fraction : 0.002;
  return r;
}

// 1-ring neighbour pairs (share a vertex or an edge) — excluded from
// self-collision. Returns a Set of "i:j" (i<j).
export function neighbourPairs(tris) {
  const adj = new Map();
  const add = (a, b) => {
    if (!adj.has(a)) adj.set(a, new Set());
    adj.get(a).add(b);
  };
  for (const [a, b, c] of tris) {
    add(a, b); add(b, a); add(b, c); add(c, b); add(c, a); add(a, c);
  }
  const out = new Set();
  for (const [a, nb] of adj) for (const b of nb) if (a < b) out.add(a + ':' + b);
  return out;
}

// Build a skin world for one contact zone (e.g. Adri torso patch).
// positions: Float32Array xyz (rest pose, bind space). tris: [[i,j,k]].
// opts: { edgeStiffness, anchorStiffness, ballFraction, selfCollide }
export function buildSkinWorld(positions, tris, opts = {}) {
  const n = positions.length / 3;
  const radii = vertexBallRadii(positions, tris, opts.ballFraction ?? 0.5);
  const world = new XPBDWorld(positions, new Float32Array(n).fill(1), radii);
  world.gravity = [0, 0, 0]; // skin follows the bones; gravity is the jiggle lane's job
  const edgeSet = new Set();
  for (const [a, b, c] of tris) {
    for (const [i, j] of [[a, b], [b, c], [c, a]]) {
      const k = Math.min(i, j) + ':' + Math.max(i, j);
      if (edgeSet.has(k)) continue;
      edgeSet.add(k);
      world.addEdge(i, j, opts.edgeStiffness ?? 0.6);
    }
  }
  // Shape memory: skin remembers its rest shape but yields under contact.
  const anchorK = opts.anchorStiffness ?? 0.02;
  for (let i = 0; i < n; i++) world.setAnchor(i, anchorK);
  world.selfCollide = opts.selfCollide ?? true;
  world.selfExclude = neighbourPairs(tris);
  return { world, radii, edgeCount: edgeSet.size };
}

// Analytic capsule collider (Rapier capsule twin, solved in the XPBD loop).
// a, b: segment endpoints (updated per frame from the bones); r: radius (m);
// mu: Coulomb friction (0 = free slide, 1 = stick); zone: collider zone id.
// The caller updates a/b/r every frame before stepping (teleport from bones,
// same pattern as lane 12's locked-dynamic bodies).
export class CapsuleCollider {
  constructor(a, b, r, mu = 0.3, zone = '') {
    this.a = [...a]; this.b = [...b]; this.r = r; this.mu = mu; this.zone = zone;
    this._anchor = null; this._active = null; // per-particle friction state
    this._prevMid = null; // capsule midpoint last solve (for anchor advection)
    this.contacts = 0; this.maxPen = 0;
  }
  update(a, b, r) { this.a = [...a]; this.b = [...b]; if (r !== undefined) this.r = r; }
  solve(world, h) {
    if (!this._anchor || this._anchor.length !== world.n * 3) {
      this._anchor = new Float32Array(world.n * 3);
      this._active = new Uint8Array(world.n);
    }
    // Advect friction anchors with the collider's own motion: the contact
    // point on the capsule surface moves with the capsule, so the anchor
    // (the material point of skin in contact) must be carried along —
    // otherwise friction can only clamp, never drag, and a sliding arm
    // would drag skin the wrong way (or not at all).
    const midX = (this.a[0] + this.b[0]) / 2, midY = (this.a[1] + this.b[1]) / 2, midZ = (this.a[2] + this.b[2]) / 2;
    let dMidX = 0, dMidY = 0, dMidZ = 0;
    if (this._prevMid) {
      dMidX = midX - this._prevMid[0]; dMidY = midY - this._prevMid[1]; dMidZ = midZ - this._prevMid[2];
    }
    this._prevMid = [midX, midY, midZ];
    const p = world.pos;
    const abx = this.b[0] - this.a[0], aby = this.b[1] - this.a[1], abz = this.b[2] - this.a[2];
    const ab2 = abx * abx + aby * aby + abz * abz || 1e-12;
    for (let i = 0; i < world.n; i++) {
      if (world.invMass[i] === 0) continue;
      const px = p[i * 3], py = p[i * 3 + 1], pz = p[i * 3 + 2];
      let t = ((px - this.a[0]) * abx + (py - this.a[1]) * aby + (pz - this.a[2]) * abz) / ab2;
      t = Math.max(0, Math.min(1, t));
      const qx = this.a[0] + abx * t, qy = this.a[1] + aby * t, qz = this.a[2] + abz * t;
      let dx = px - qx, dy = py - qy, dz = pz - qz;
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      const rr = this.r + world.radius[i];
      const pen = rr - d;
      // Out of contact: only drop the friction anchor when the particle is
      // genuinely clear of the capsule. If the anchor is dropped on every
      // zero-pen call, it is re-set to the current position on the next
      // call and can never accumulate displacement — the capsule cannot
      // drag the skin (measured: drag 16.03 mm -> 0.31 mm when the final
      // contact pass was added, because the second call per substep saw
      // pen <= 0 after the first call had pushed the particle out).
      if (pen <= 0 || d < 1e-9) {
        if (d > rr + 0.002) this._active[i] = 0;
        continue;
      }
      this.contacts++;
      if (pen > this.maxPen) this.maxPen = pen;
      dx /= d; dy /= d; dz /= d;
      p[i * 3] += dx * pen; p[i * 3 + 1] += dy * pen; p[i * 3 + 2] += dz * pen;
      // Position-level Coulomb friction (same construction as the core's
      // SDF friction): tangential displacement from the contact anchor is
      // limited to mu * pen; mu = 0 -> anchor follows (free slide).
      if (this.mu <= 0) {
        this._anchor[i * 3] = p[i * 3]; this._anchor[i * 3 + 1] = p[i * 3 + 1]; this._anchor[i * 3 + 2] = p[i * 3 + 2];
        this._active[i] = 1;
        continue;
      }
      if (!this._active[i]) {
        this._anchor[i * 3] = p[i * 3]; this._anchor[i * 3 + 1] = p[i * 3 + 1]; this._anchor[i * 3 + 2] = p[i * 3 + 2];
        this._active[i] = 1;
        continue;
      }
      // Carry the anchor with the capsule's motion since the last solve.
      this._anchor[i * 3] += dMidX; this._anchor[i * 3 + 1] += dMidY; this._anchor[i * 3 + 2] += dMidZ;
      let ox = p[i * 3] - this._anchor[i * 3];
      let oy = p[i * 3 + 1] - this._anchor[i * 3 + 1];
      let oz = p[i * 3 + 2] - this._anchor[i * 3 + 2];
      const dn = ox * dx + oy * dy + oz * dz;
      ox -= dx * dn; oy -= dy * dn; oz -= dz * dn;
      const tl = Math.sqrt(ox * ox + oy * oy + oz * oz);
      const limit = this.mu * pen;
      if (tl > limit && tl > 1e-12) {
        const f = limit / tl;
        p[i * 3] = this._anchor[i * 3] + dx * dn + ox * f;
        p[i * 3 + 1] = this._anchor[i * 3 + 1] + dy * dn + oy * f;
        p[i * 3 + 2] = this._anchor[i * 3 + 2] + dz * dn + oz * f;
      }
    }
  }
}

// Attach capsule colliders to a skin world with link-pair filtering:
// colliders whose zone pair is in `filterPairs` are skipped for particles
// whose zone matches. particleZones: Array<string> per particle (or null).
export function attachCapsules(skin, colliders, particleZones = null, filterPairs = ADRI_FILTER_PAIRS) {
  for (const col of colliders) {
    skin.world.customSolvers.push((world, h) => {
      if (!particleZones) { col.solve(world, h); return; }
      // Filtered per particle: temporarily zero the invMass of particles
      // whose zone pair is filtered, solve, restore. (Cheap: zones are few.)
      const saved = [];
      for (let i = 0; i < world.n; i++) {
        const z = particleZones[i];
        if (z && filterPairs.has([z, col.zone].sort().join(':'))) {
          saved.push([i, world.invMass[i]]);
          world.invMass[i] = 0;
        }
      }
      col.contacts = 0; col.maxPen = 0;
      col.solve(world, h);
      for (const [i, w] of saved) world.invMass[i] = w;
    });
  }
}
