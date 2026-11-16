// xpbd-core.mjs — ONE shared XPBD core for CEILING W8 (tongue) + W9 (body skin).
// Build-A-Bitch / physics-playground-pwa. Clean-room ORIGINAL code (no code copied).
//
// Method (papers, free to implement — no code pulled):
//  - XPBD, Macklin, Muller & Chentanez 2016 (http://mmacklin.com/xpbd.pdf):
//    compliant constraints, substeps, contact as C = n.x - r >= 0 plus a
//    POSITION-LEVEL Coulomb friction constraint on tangential displacement,
//    capped by the normal multiplier (Macklin et al. 2016). That friction
//    constraint is what makes contact SLIDE instead of pop.
//  - Stable Neo-Hookean, Macklin & Muller 2021 (MIG'21): per-tet deviatoric
//    (shape) + hydrostatic (volume, det F - gamma) constraints; incompressible
//    (Poisson 0.5) = a muscular hydrostat. Implemented here in the
//    Ten Minute Physics soft-body construction (MIT demos, method reference):
//    hydrostatic as a scalar per-tet VOLUME constraint (V/V0 = det F, so
//    V = V0 is exactly det F = 1) with analytic face-normal gradients, and
//    deviatoric as distance constraints on the tet's 6 edges. Same split,
//    cheaper gradients, no 3x3 inverse per tet per iteration.
//  - Small Steps, Macklin et al. 2019: many substeps x 1 iteration beats
//    1 step x many iterations. Default 10 substeps @ 60 Hz (dt = 1/600 s).
//  - Vellum-style self-collision (method reference, SideFX docs): collision
//    passes INTERLEAVED between constraint iterations, per-point thickness
//    (vertex-ball radii from local edge length, Blender soft-body rule),
//    per-region collision filtering by pair mask.
//  - SDF contact (Newton / PhysX 5 / Bullet deformable / Vega FEM 3.0,
//    convergent representation): O(1) distance + analytic normal. Teeth are
//    NOT a closed solid (a tooth row), so the teeth SDF is a NORMAL-SIGNED
//    surface field: sign = dot(p - closest, triNormal). Documented, not hidden.
//
// Units: metres, seconds, kilograms (mass is implicit: invMass per particle).
// No dependencies. Runs in Node (tests) and in the browser (three.js harness).

// ---------------------------------------------------------------------------
// Small 3x3 / vector helpers on flat arrays (no allocation in the hot loop).
// ---------------------------------------------------------------------------
export function sub3(a, b, out) { out[0] = a[0] - b[0]; out[1] = a[1] - b[1]; out[2] = a[2] - b[2]; return out; }
export function cross3(a, b, out) {
  out[0] = a[1] * b[2] - a[2] * b[1];
  out[1] = a[2] * b[0] - a[0] * b[2];
  out[2] = a[0] * b[1] - a[1] * b[0];
  return out;
}
export function dot3(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
export function len3(a) { return Math.sqrt(dot3(a, a)); }

// Closest point on triangle (Ericson, Real-Time Collision Detection §5.1.5).
// Returns squared distance; writes closest point into `out`.
export function closestPointTriangle(p, a, b, c, out) {
  const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const ac = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
  const ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]];
  const d1 = dot3(ab, ap), d2 = dot3(ac, ap);
  if (d1 <= 0 && d2 <= 0) { out[0] = a[0]; out[1] = a[1]; out[2] = a[2]; return dot3(ap, ap); }
  const bp = [p[0] - b[0], p[1] - b[1], p[2] - b[2]];
  const d3 = dot3(ab, bp), d4 = dot3(ac, bp);
  if (d3 >= 0 && d4 <= d3) { out[0] = b[0]; out[1] = b[1]; out[2] = b[2]; return dot3(bp, bp); }
  const vc = d1 * d4 - d3 * d2;
  if (vc <= 0 && d1 >= 0 && d3 <= 0) {
    const v = d1 / (d1 - d3);
    out[0] = a[0] + ab[0] * v; out[1] = a[1] + ab[1] * v; out[2] = a[2] + ab[2] * v;
    const d = [p[0] - out[0], p[1] - out[1], p[2] - out[2]]; return dot3(d, d);
  }
  const cp = [p[0] - c[0], p[1] - c[1], p[2] - c[2]];
  const d5 = dot3(ab, cp), d6 = dot3(ac, cp);
  if (d6 >= 0 && d5 <= d6) { out[0] = c[0]; out[1] = c[1]; out[2] = c[2]; return dot3(cp, cp); }
  const vb = d5 * d2 - d1 * d6;
  if (vb <= 0 && d2 >= 0 && d6 <= 0) {
    const w = d2 / (d2 - d6);
    out[0] = a[0] + ac[0] * w; out[1] = a[1] + ac[1] * w; out[2] = a[2] + ac[2] * w;
    const d = [p[0] - out[0], p[1] - out[1], p[2] - out[2]]; return dot3(d, d);
  }
  const va = d3 * d6 - d5 * d4;
  if (va <= 0 && (d4 - d3) >= 0 && (d5 - d6) >= 0) {
    const w = (d4 - d3) / ((d4 - d3) + (d5 - d6));
    out[0] = b[0] + (c[0] - b[0]) * w; out[1] = b[1] + (c[1] - b[1]) * w; out[2] = b[2] + (c[2] - b[2]) * w;
    const d = [p[0] - out[0], p[1] - out[1], p[2] - out[2]]; return dot3(d, d);
  }
  const denom = 1 / (va + vb + vc);
  const v = vb * denom, w = vc * denom;
  out[0] = a[0] + ab[0] * v + ac[0] * w;
  out[1] = a[1] + ab[1] * v + ac[1] * w;
  out[2] = a[2] + ab[2] * v + ac[2] * w;
  const d = [p[0] - out[0], p[1] - out[1], p[2] - out[2]]; return dot3(d, d);
}

// ---------------------------------------------------------------------------
// SDFGrid — signed distance field sampled on a regular grid, built from a
// triangle soup. Sign is normal-signed (see header): the teeth row is not a
// closed solid, so sign comes from the closest triangle's geometric normal.
// query(p) -> { d, nx, ny, nz } with trilinear distance + central-difference
// gradient (the contact normal). Grid built once per static collider
// (teeth in jaw-local space); lip grids are rebuilt per frame from posed
// lip triangles by the caller (same builder, small mouth-local box).
// ---------------------------------------------------------------------------
export class SDFGrid {
  // verts: Float32Array/Array of xyz; tris: Array of [i0,i1,i2].
  // spacing in metres; padding in metres around the triangle bbox.
  constructor(verts, tris, spacing = 0.003, padding = 0.006) {
    this.spacing = spacing;
    let mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < verts.length; i += 3) {
      for (let a = 0; a < 3; a++) {
        mn[a] = Math.min(mn[a], verts[i + a]); mx[a] = Math.max(mx[a], verts[i + a]);
      }
    }
    this.origin = [mn[0] - padding, mn[1] - padding, mn[2] - padding];
    this.n = [
      Math.max(2, Math.ceil((mx[0] - mn[0] + 2 * padding) / spacing) + 1),
      Math.max(2, Math.ceil((mx[1] - mn[1] + 2 * padding) / spacing) + 1),
      Math.max(2, Math.ceil((mx[2] - mn[2] + 2 * padding) / spacing) + 1),
    ];
    const N = this.n[0] * this.n[1] * this.n[2];
    this.dist = new Float32Array(N);
    // Triangle bucket grid (cell = 2 * spacing) so each SDF node only tests
    // nearby triangles instead of the whole soup.
    const cell = spacing * 2;
    const buckets = new Map();
    const key = (ix, iy, iz) => ix + ',' + iy + ',' + iz;
    const triMin = [], triMax = [], triNrm = [];
    for (let t = 0; t < tris.length; t++) {
      const [i0, i1, i2] = tris[t];
      const a = [verts[i0 * 3], verts[i0 * 3 + 1], verts[i0 * 3 + 2]];
      const b = [verts[i1 * 3], verts[i1 * 3 + 1], verts[i1 * 3 + 2]];
      const c = [verts[i2 * 3], verts[i2 * 3 + 1], verts[i2 * 3 + 2]];
      const lo = [Math.min(a[0], b[0], c[0]), Math.min(a[1], b[1], c[1]), Math.min(a[2], b[2], c[2])];
      const hi = [Math.max(a[0], b[0], c[0]), Math.max(a[1], b[1], c[1]), Math.max(a[2], b[2], c[2])];
      triMin.push(lo); triMax.push(hi);
      const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
      const e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      const n = [0, 0, 0]; cross3(e1, e2, n);
      const l = len3(n) || 1; triNrm.push([n[0] / l, n[1] / l, n[2] / l]);
      for (let ix = Math.floor(lo[0] / cell); ix <= Math.floor(hi[0] / cell); ix++)
        for (let iy = Math.floor(lo[1] / cell); iy <= Math.floor(hi[1] / cell); iy++)
          for (let iz = Math.floor(lo[2] / cell); iz <= Math.floor(hi[2] / cell); iz++) {
            const k = key(ix, iy, iz);
            if (!buckets.has(k)) buckets.set(k, []);
            buckets.get(k).push(t);
          }
    }
    this.triCount = tris.length;
    // Kept for exact closest-point queries (mode 'closest'): the teeth row
    // is a surface, not a solid — see SDFGrid.closestPoint.
    this.verts = verts;
    this.tris = tris;
    this.buckets = buckets;
    this.bucketCell = cell;
    this.triNrm = triNrm;
    const cp = [0, 0, 0];
    const p = [0, 0, 0];
    let idx = 0;
    for (let iz = 0; iz < this.n[2]; iz++) {
      for (let iy = 0; iy < this.n[1]; iy++) {
        for (let ix = 0; ix < this.n[0]; ix++, idx++) {
          p[0] = this.origin[0] + ix * spacing;
          p[1] = this.origin[1] + iy * spacing;
          p[2] = this.origin[2] + iz * spacing;
          let best = Infinity, bestTri = -1;
          // Nearby buckets first; expand if nothing found (sparse soup).
          for (let ring = 0; ring <= 2 && bestTri < 0; ring++) {
            for (let dx = -ring; dx <= ring; dx++)
              for (let dy = -ring; dy <= ring; dy++)
                for (let dz = -ring; dz <= ring; dz++) {
                  const list = buckets.get(key(
                    Math.floor(p[0] / cell) + dx, Math.floor(p[1] / cell) + dy, Math.floor(p[2] / cell) + dz));
                  if (!list) continue;
                  for (const t of list) {
                    const [i0, i1, i2] = tris[t];
                    const d2 = closestPointTriangle(p,
                      [verts[i0 * 3], verts[i0 * 3 + 1], verts[i0 * 3 + 2]],
                      [verts[i1 * 3], verts[i1 * 3 + 1], verts[i1 * 3 + 2]],
                      [verts[i2 * 3], verts[i2 * 3 + 1], verts[i2 * 3 + 2]], cp);
                    if (d2 < best) { best = d2; bestTri = t; }
                  }
                }
          }
          if (bestTri < 0) { this.dist[idx] = 1e3; continue; } // far outside soup
          // Recompute closest point on the winning triangle for the sign.
          const [i0, i1, i2] = tris[bestTri];
          closestPointTriangle(p,
            [verts[i0 * 3], verts[i0 * 3 + 1], verts[i0 * 3 + 2]],
            [verts[i1 * 3], verts[i1 * 3 + 1], verts[i1 * 3 + 2]],
            [verts[i2 * 3], verts[i2 * 3 + 1], verts[i2 * 3 + 2]], cp);
          const n = triNrm[bestTri];
          const s = (p[0] - cp[0]) * n[0] + (p[1] - cp[1]) * n[1] + (p[2] - cp[2]) * n[2];
          this.dist[idx] = (s >= 0 ? 1 : -1) * Math.sqrt(best);
        }
      }
    }
  }
  // Exact closest point on the triangle soup (mode 'closest').
  // A tooth row is a SURFACE, not a solid: a normal-signed SDF calls the
  // region below/behind the lower row "inside" (raycast parity agrees —
  // the Blender probes show the same sign there), so an SDF-gradient
  // contact pushes tongue nodes that merely sit below the row the WRONG
  // way and traps them (measured: node stuck at d = -8 mm, volume +62%).
  // The exact closest point cannot trap: the push direction is always
  // (p - closest) / |p - closest|, away from the nearest surface, from
  // either side. The grid sample is the broadphase; this is the narrowphase.
  // out: { x, y, z (closest point), d (distance), nx, ny, nz (unit normal
  // from the surface toward p) }. Returns null if no triangle is near.
  closestPoint(px, py, pz, out) {
    const cell = this.bucketCell;
    const key = (ix, iy, iz) => ix + ',' + iy + ',' + iz;
    const p = [px, py, pz];
    const cp = [0, 0, 0];
    let best = Infinity, bestTri = -1;
    for (let ring = 0; ring <= 2 && bestTri < 0; ring++) {
      for (let dx = -ring; dx <= ring; dx++)
        for (let dy = -ring; dy <= ring; dy++)
          for (let dz = -ring; dz <= ring; dz++) {
            const list = this.buckets.get(key(
              Math.floor(px / cell) + dx, Math.floor(py / cell) + dy, Math.floor(pz / cell) + dz));
            if (!list) continue;
            for (const t of list) {
              const [i0, i1, i2] = this.tris[t];
              const d2 = closestPointTriangle(p,
                [this.verts[i0 * 3], this.verts[i0 * 3 + 1], this.verts[i0 * 3 + 2]],
                [this.verts[i1 * 3], this.verts[i1 * 3 + 1], this.verts[i1 * 3 + 2]],
                [this.verts[i2 * 3], this.verts[i2 * 3 + 1], this.verts[i2 * 3 + 2]], cp);
              if (d2 < best) { best = d2; bestTri = t; out.x = cp[0]; out.y = cp[1]; out.z = cp[2]; }
            }
          }
    }
    if (bestTri < 0) return null;
    const d = Math.sqrt(best);
    out.d = d;
    // Normal: the winning triangle's geometric normal, oriented to face p.
    let nx = this.triNrm[bestTri][0], ny = this.triNrm[bestTri][1], nz = this.triNrm[bestTri][2];
    if ((px - out.x) * nx + (py - out.y) * ny + (pz - out.z) * nz < 0) { nx = -nx; ny = -ny; nz = -nz; }
    if (d > 1e-9) { out.nx = (px - out.x) / d; out.ny = (py - out.y) / d; out.nz = (pz - out.z) / d; }
    else { out.nx = nx; out.ny = ny; out.nz = nz; }
    return out;
  }
  _at(ix, iy, iz) {
    ix = Math.max(0, Math.min(this.n[0] - 1, ix));
    iy = Math.max(0, Math.min(this.n[1] - 1, iy));
    iz = Math.max(0, Math.min(this.n[2] - 1, iz));
    return this.dist[(iz * this.n[1] + iy) * this.n[0] + ix];
  }
  // Trilinear distance + central-difference gradient. Returns null outside.
  sample(px, py, pz, out) {
    const gx = (px - this.origin[0]) / this.spacing;
    const gy = (py - this.origin[1]) / this.spacing;
    const gz = (pz - this.origin[2]) / this.spacing;
    if (gx < 0 || gy < 0 || gz < 0 || gx > this.n[0] - 1 || gy > this.n[1] - 1 || gz > this.n[2] - 1) return null;
    const ix = Math.floor(gx), iy = Math.floor(gy), iz = Math.floor(gz);
    const fx = gx - ix, fy = gy - iy, fz = gz - iz;
    const ix1 = Math.min(ix + 1, this.n[0] - 1), iy1 = Math.min(iy + 1, this.n[1] - 1), iz1 = Math.min(iz + 1, this.n[2] - 1);
    const c000 = this._at(ix, iy, iz), c100 = this._at(ix1, iy, iz), c010 = this._at(ix, iy1, iz), c110 = this._at(ix1, iy1, iz);
    const c001 = this._at(ix, iy, iz1), c101 = this._at(ix1, iy, iz1), c011 = this._at(ix, iy1, iz1), c111 = this._at(ix1, iy1, iz1);
    const d =
      c000 * (1 - fx) * (1 - fy) * (1 - fz) + c100 * fx * (1 - fy) * (1 - fz) +
      c010 * (1 - fx) * fy * (1 - fz) + c110 * fx * fy * (1 - fz) +
      c001 * (1 - fx) * (1 - fy) * fz + c101 * fx * (1 - fy) * fz +
      c011 * (1 - fx) * fy * fz + c111 * fx * fy * fz;
    const h = this.spacing;
    let nx = (this._at(ix1, iy, iz) - this._at(Math.max(ix - 1, 0), iy, iz)) / (2 * h);
    let ny = (this._at(ix, iy1, iz) - this._at(ix, Math.max(iy - 1, 0), iz)) / (2 * h);
    let nz = (this._at(ix, iy, iz1) - this._at(ix, iy, Math.max(iz - 1, 0))) / (2 * h);
    const l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
    out.d = d; out.nx = nx / l; out.ny = ny / l; out.nz = nz / l;
    return out;
  }
}

// ---------------------------------------------------------------------------
// XPBDWorld — particles + distance constraints + tet volume constraints +
// SDF contact (with position-level Coulomb friction) + vertex-ball
// self-collision. One world per simulated body (tongue world, skin zone
// world); the SDF colliders are shared, read-only.
// ---------------------------------------------------------------------------
export class XPBDWorld {
  // positions: Float32Array xyz (n*3). invMass: Float32Array (n). radius: per-particle collision radius (m).
  constructor(positions, invMass, radius) {
    this.n = positions.length / 3;
    this.pos = Float32Array.from(positions);
    this.prev = Float32Array.from(positions);
    this.vel = new Float32Array(this.n * 3);
    this.rest = Float32Array.from(positions);
    this.invMass = Float32Array.from(invMass);
    this.radius = radius ? Float32Array.from(radius) : new Float32Array(this.n).fill(0.002);
    this.edges = [];   // {i, j, rest, alpha}  alpha = compliance / dt^2 (XPBD)
    this.tets = [];    // {v:[i0,i1,i2,i3], restVol, alpha}
    this.anchors = new Float32Array(this.n).fill(-1); // shape-memory stiffness per particle, -1 = none
    this.sdfs = [];    // {grid, mu, radius} contact colliders
    this.customSolvers = []; // fn(world, h) called interleaved in the loop (e.g. analytic capsule contacts in xpbd-skin.mjs)
    this.selfCollide = false;
    this.selfRadiusScale = 1.0;
    this.selfExclude = null; // Set of "i:j" (i<j) pairs to skip in self-collision (1-ring neighbours, link-pair filtering)
    this.gravity = [0, 0, 0];
    // (SDF friction is prev-based — no persistent anchor state. See
    // _solveSDFContacts. The capsule collider in xpbd-skin.mjs keeps its
    // own advected anchor because a capsule's surface moves.)
    this.contacts = 0; // contacts solved this step (diagnostic)
    this.maxPenetration = 0; // deepest penetration seen this step (diagnostic, m)
    // Per-substep friction scale: the pen resolved at the FIRST contact
    // call of a substep (the substep's normal load). Later calls in the
    // same substep see only the residual pen (~0) and would clamp the
    // tangential motion to ~0, freezing the particle — the scale must be
    // the substep's load, not the residual. See _solveSDFContacts.
    this._substepId = 0;
    this._fricPen = new Float32Array(this.n);
    this._fricStep = new Int32Array(this.n).fill(-1);
  }
  addEdge(i, j, stiffness = 1.0) {
    const dx = this.pos[j * 3] - this.pos[i * 3];
    const dy = this.pos[j * 3 + 1] - this.pos[i * 3 + 1];
    const dz = this.pos[j * 3 + 2] - this.pos[i * 3 + 2];
    this.edges.push({ i, j, rest: Math.sqrt(dx * dx + dy * dy + dz * dz), stiffness });
  }
  addTet(v0, v1, v2, v3, stiffness = 1.0) {
    const a = [this.pos[v0 * 3], this.pos[v0 * 3 + 1], this.pos[v0 * 3 + 2]];
    const b = [this.pos[v1 * 3], this.pos[v1 * 3 + 1], this.pos[v1 * 3 + 2]];
    const c = [this.pos[v2 * 3], this.pos[v2 * 3 + 1], this.pos[v2 * 3 + 2]];
    const d = [this.pos[v3 * 3], this.pos[v3 * 3 + 1], this.pos[v3 * 3 + 2]];
    const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    const e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const e3 = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
    const cr = [0, 0, 0]; cross3(e2, e3, cr);
    const vol = dot3(e1, cr) / 6;
    // SIGNED rest volume: the Kuhn-split tets have mixed orientation, so
    // storing |V| would make the constraint fight the edges (it would try
    // to flip half the tets). Each tet preserves its own signed volume.
    this.tets.push({ v: [v0, v1, v2, v3], restVol: vol, stiffness });
  }
  // mode 'signed': contact against the signed distance field (solids).
  // mode 'closest': exact closest-point contact (surfaces such as a tooth
  // row — see SDFGrid.closestPoint). Both use the grid sample as broadphase.
  addSDF(grid, mu = 0.3, radius = 0.0, mode = 'signed') { this.sdfs.push({ grid, mu, radius, mode }); }
  // Shape memory: particle pulled toward its rest position with stiffness k (0..1 per substep).
  setAnchor(i, k) { this.anchors[i] = k; }

  step(dt, substeps = 10, iterations = 1) {
    const h = dt / substeps;
    this.contacts = 0; this.maxPenetration = 0;
    const frameStart = Float32Array.from(this.pos);
    for (let s = 0; s < substeps; s++) this._substep(h, iterations);
    // Velocities from corrected positions over the whole frame (XPBD
    // velocity update): prev here is the frame-start position, NOT the
    // last substep position (that would under-report velocity by substeps).
    for (let i = 0; i < this.n * 3; i++) this.vel[i] = (this.pos[i] - frameStart[i]) / dt;
  }
  _substep(h, iterations) {
    this._substepId++;
    const { pos, prev, invMass } = this;
    // Predict: Verlet integration (prev = position at start of substep).
    for (let i = 0; i < this.n; i++) {
      const w = invMass[i];
      if (w === 0) continue;
      for (let a = 0; a < 3; a++) {
        const p = pos[i * 3 + a];
        const v = (p - prev[i * 3 + a]) / h;
        prev[i * 3 + a] = p;
        pos[i * 3 + a] = p + v * h + this.gravity[a] * h * h;
      }
    }
    for (let it = 0; it < iterations; it++) {
      this._solveEdges(h);
      this._solveTets(h);
      this._solveAnchors();
      this._solveSDFContacts(h); // interleaved, Vellum-style: contact inside the loop
      for (const fn of this.customSolvers) fn(this, h);
      if (this.selfCollide) this._solveSelfCollision();
    }
    // Final passes, run TWICE: self-collision and custom solvers FIRST,
    // SDF contacts LAST — contacts are the acceptance criterion for both
    // defects, so no substep ends with a particle pushed back into a
    // collider by a neighbouring particle or a capsule solve (measured:
    // self-collision after the contact pass re-drove tongue nodes 2-3 mm
    // into the teeth on alternating frames). Two rounds because the
    // colliders fight each other: a node wedged between a tooth (SDF) and
    // the lip (capsule) is pushed into the lip by the tooth solve and
    // into the tooth by the lip solve — one round leaves ~1.5 mm residual
    // on the loser; the second round converges both (measured worst
    // during -1.50 mm -> see tongue test).
    for (let r = 0; r < 2; r++) {
      if (this.selfCollide) this._solveSelfCollision();
      for (const fn of this.customSolvers) fn(this, h);
      this._solveSDFContacts(h);
    }
  }
  _solveEdges(h) {
    for (const e of this.edges) {
      const { i, j, rest, stiffness } = e;
      const wi = this.invMass[i], wj = this.invMass[j];
      const wsum = wi + wj;
      if (wsum === 0) continue;
      let dx = this.pos[j * 3] - this.pos[i * 3];
      let dy = this.pos[j * 3 + 1] - this.pos[i * 3 + 1];
      let dz = this.pos[j * 3 + 2] - this.pos[i * 3 + 2];
      const len = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-9;
      const C = len - rest;
      dx /= len; dy /= len; dz /= len;
      // Gauss-Seidel relaxation: stiffness 1 = fully rigid, < 1 = compliant.
      // (XPBD compliance form would need a correctly-scaled alpha; the
      // relaxation form is the stable equivalent at our constraint scales.)
      const dl = -C / wsum * stiffness;
      const ci = dl * wi, cj = dl * wj;
      this.pos[i * 3] -= dx * ci; this.pos[i * 3 + 1] -= dy * ci; this.pos[i * 3 + 2] -= dz * ci;
      this.pos[j * 3] += dx * cj; this.pos[j * 3 + 1] += dy * cj; this.pos[j * 3 + 2] += dz * cj;
    }
  }
  _solveTets(h) {
    // Hydrostatic volume constraint C = V - V0 (V/V0 = det F).
    // Gradients are face area vectors / 6 (analytic, no matrix inverse).
    // Zero-allocation: all temporaries are scalars (this is the hot loop:
    // 4,530 tets x 10 substeps x 2 iterations per frame for Adri's tongue).
    const p = this.pos, w = this.invMass;
    for (const t of this.tets) {
      const i0 = t.v[0], i1 = t.v[1], i2 = t.v[2], i3 = t.v[3];
      const wsum = w[i0] + w[i1] + w[i2] + w[i3];
      if (wsum === 0) continue;
      const x0x = p[i0 * 3], x0y = p[i0 * 3 + 1], x0z = p[i0 * 3 + 2];
      const x1x = p[i1 * 3], x1y = p[i1 * 3 + 1], x1z = p[i1 * 3 + 2];
      const x2x = p[i2 * 3], x2y = p[i2 * 3 + 1], x2z = p[i2 * 3 + 2];
      const x3x = p[i3 * 3], x3y = p[i3 * 3 + 1], x3z = p[i3 * 3 + 2];
      const e1x = x1x - x0x, e1y = x1y - x0y, e1z = x1z - x0z;
      const e2x = x2x - x0x, e2y = x2y - x0y, e2z = x2z - x0z;
      const e3x = x3x - x0x, e3y = x3y - x0y, e3z = x3z - x0z;
      // cr = e2 x e3; det = e1 . cr; V = det / 6.
      const crx = e2y * e3z - e2z * e3y, cry = e2z * e3x - e2x * e3z, crz = e2x * e3y - e2y * e3x;
      const V = (e1x * crx + e1y * cry + e1z * crz) / 6;
      // Clamp the correction: a tet that inverts (or collapses) under a
      // fast drive would otherwise get a correction proportional to twice
      // its rest volume and explode. Stable Neo-Hookean "recovers from
      // inverted states" (Macklin & Muller 2021); the clamp is the cheap
      // discrete equivalent — the tet recovers over several iterations
      // instead of in one violent jump.
      const C0 = V - t.restVol;
      const clim = 0.5 * Math.abs(t.restVol);
      const C = Math.max(-clim, Math.min(clim, C0));
      if (C > -1e-12 && C < 1e-12) continue;
      // dV/dx1 = (x2-x0)x(x3-x0)/6, dV/dx2 = (x3-x0)x(x1-x0)/6,
      // dV/dx3 = (x1-x0)x(x2-x0)/6, dV/dx0 = -(sum).
      const g1x = crx / 6, g1y = cry / 6, g1z = crz / 6;
      const g2x = (e3y * e1z - e3z * e1y) / 6, g2y = (e3z * e1x - e3x * e1z) / 6, g2z = (e3x * e1y - e3y * e1x) / 6;
      const g3x = (e1y * e2z - e1z * e2y) / 6, g3y = (e1z * e2x - e1x * e2z) / 6, g3z = (e1x * e2y - e1y * e2x) / 6;
      const g0x = -(g1x + g2x + g3x), g0y = -(g1y + g2y + g3y), g0z = -(g1z + g2z + g3z);
      const denom =
        w[i0] * (g0x * g0x + g0y * g0y + g0z * g0z) +
        w[i1] * (g1x * g1x + g1y * g1y + g1z * g1z) +
        w[i2] * (g2x * g2x + g2y * g2y + g2z * g2z) +
        w[i3] * (g3x * g3x + g3y * g3y + g3z * g3z);
      if (denom < 1e-18) continue;
      const dl = -C / denom * t.stiffness;
      const s0 = dl * w[i0], s1 = dl * w[i1], s2 = dl * w[i2], s3 = dl * w[i3];
      p[i0 * 3] += g0x * s0; p[i0 * 3 + 1] += g0y * s0; p[i0 * 3 + 2] += g0z * s0;
      p[i1 * 3] += g1x * s1; p[i1 * 3 + 1] += g1y * s1; p[i1 * 3 + 2] += g1z * s1;
      p[i2 * 3] += g2x * s2; p[i2 * 3 + 1] += g2y * s2; p[i2 * 3 + 2] += g2z * s2;
      p[i3 * 3] += g3x * s3; p[i3 * 3 + 1] += g3y * s3; p[i3 * 3 + 2] += g3z * s3;
    }
  }
  _solveAnchors() {
    for (let i = 0; i < this.n; i++) {
      const k = this.anchors[i];
      if (k < 0 || this.invMass[i] === 0) continue;
      for (let a = 0; a < 3; a++) {
        this.pos[i * 3 + a] += (this.rest[i * 3 + a] - this.pos[i * 3 + a]) * k;
      }
    }
  }
  // SDF contact: iterative XPBD contact (Macklin & Müller 2021 §6) with
  // position-level Coulomb friction.
  // Signed mode: pen = r - d along the SDF gradient (solids).
  // Closest mode: pen = r - |p - closest| along (p - closest) (surfaces
  // such as a tooth row — the signed field traps nodes below the row).
  _solveSDFContacts(h) {
    const s = { d: 0, nx: 0, ny: 0, nz: 0 };
    const cp = { x: 0, y: 0, z: 0, d: 0, nx: 0, ny: 0, nz: 0 };
    for (const sdf of this.sdfs) {
      for (let i = 0; i < this.n; i++) {
        if (this.invMass[i] === 0) continue;
        const px = this.pos[i * 3], py = this.pos[i * 3 + 1], pz = this.pos[i * 3 + 2];
        if (!sdf.grid.sample(px, py, pz, s)) continue;
        const r = this.radius[i] + sdf.radius;
        let nx, ny, nz, pen;
        if (sdf.mode === 'closest') {
          if (Math.abs(s.d) > r + 0.002) continue; // broadphase: far from surface
          if (!sdf.grid.closestPoint(px, py, pz, cp)) continue;
          pen = r - cp.d;
          if (pen <= 0) continue;
          nx = cp.nx; ny = cp.ny; nz = cp.nz;
        } else {
          pen = r - s.d;
          if (pen <= 0) continue;
          nx = s.nx; ny = s.ny; nz = s.nz;
        }
        this.contacts++;
        if (pen > this.maxPenetration) this.maxPenetration = pen;
        // Friction scale for this substep: the pen at the FIRST contact
        // call of the substep is the substep's normal load (the position-
        // level analogue of lambda_n). Later calls see only the residual
        // pen and must NOT shrink the limit to ~0, or the particle
        // freezes mid-substep.
        if (this._fricStep[i] !== this._substepId) {
          this._fricStep[i] = this._substepId;
          this._fricPen[i] = pen;
        }
        const penScale = Math.max(pen, this._fricPen[i]);
        // Normal projection: push out along the contact normal.
        this.pos[i * 3] += nx * pen;
        this.pos[i * 3 + 1] += ny * pen;
        this.pos[i * 3 + 2] += nz * pen;
        // Position-level Coulomb friction (Macklin et al. 2016/2019): the
        // tangential displacement DURING THIS SUBSTEP is reduced by at
        // most mu * penScale, where penScale is the substep's normal
        // load (the position-level analogue of the normal Lagrange
        // multiplier lambda_n, which bounds the FRICTION CORRECTION,
        // not the displacement). The reference is world.prev — the
        // position at the START of this substep — NOT a persistent
        // anchor. A persistent anchor limits the TOTAL displacement
        // from first contact to mu*pen and GLUES the body to the surface
        // (measured: tongue tip -0.19 mm in 60 frames). Clamping the
        // total displacement to mu*pen is the same error in the other
        // direction (it caps sliding at mu * (total normal travel) and
        // the tip still only moved 1.25 mm). The correction form is the
        // physical one: a slider decelerates at mu*g and stops in
        // v^2/(2*mu*g) (box test: 0.5 m/s, mu=0.8 stops in ~16-30 mm),
        // while a driven body slides at the drive rate minus mu * (the
        // normal load per step). mu = 0 -> no correction (free slide).
        const mu = sdf.mu;
        if (mu > 0) {
          let ox = this.pos[i * 3] - this.prev[i * 3];
          let oy = this.pos[i * 3 + 1] - this.prev[i * 3 + 1];
          let oz = this.pos[i * 3 + 2] - this.prev[i * 3 + 2];
          const dn = ox * nx + oy * ny + oz * nz;
          ox -= nx * dn; oy -= ny * dn; oz -= nz * dn;
          const tl = Math.sqrt(ox * ox + oy * oy + oz * oz);
          const limit = mu * penScale;
          if (tl > limit && tl > 1e-12) {
            // Remove AT MOST `limit` of tangential displacement: the
            // particle keeps (tl - limit) of its slide. (NOT f = 1 -
            // limit/tl, which would cap the TOTAL slide at `limit`.)
            const f = limit / tl;
            this.pos[i * 3] -= ox * f;
            this.pos[i * 3 + 1] -= oy * f;
            this.pos[i * 3 + 2] -= oz * f;
          }
        }
      }
    }
  }
  _solveSelfCollision() {
    // Vertex-ball self-collision (Blender soft-body rule: ball radius from
    // local edge length). Spatial hash broadphase, one pass per iteration.
    const cell = 0.01; // 10 mm cells; radii are <= ~5 mm, pairs span <= 2 cells
    const map = new Map();
    const key = (ix, iy, iz) => ix + ',' + iy + ',' + iz;
    for (let i = 0; i < this.n; i++) {
      const k = key(Math.floor(this.pos[i * 3] / cell), Math.floor(this.pos[i * 3 + 1] / cell), Math.floor(this.pos[i * 3 + 2] / cell));
      if (!map.has(k)) map.set(k, []);
      map.get(k).push(i);
    }
    for (let i = 0; i < this.n; i++) {
      const cx = Math.floor(this.pos[i * 3] / cell);
      const cy = Math.floor(this.pos[i * 3 + 1] / cell);
      const cz = Math.floor(this.pos[i * 3 + 2] / cell);
      for (let dx = -1; dx <= 1; dx++)
        for (let dy = -1; dy <= 1; dy++)
          for (let dz = -1; dz <= 1; dz++) {
            const list = map.get(key(cx + dx, cy + dy, cz + dz));
            if (!list) continue;
            for (const j of list) {
              if (j <= i) continue;
              if (this.selfExclude && this.selfExclude.has(i + ':' + j)) continue;
              const wi = this.invMass[i], wj = this.invMass[j];
              const wsum = wi + wj;
              if (wsum === 0) continue;
              const rr = (this.radius[i] + this.radius[j]) * this.selfRadiusScale;
              let ddx = this.pos[j * 3] - this.pos[i * 3];
              let ddy = this.pos[j * 3 + 1] - this.pos[i * 3 + 1];
              let ddz = this.pos[j * 3 + 2] - this.pos[i * 3 + 2];
              const d2 = ddx * ddx + ddy * ddy + ddz * ddz;
              if (d2 >= rr * rr || d2 < 1e-12) continue;
              const d = Math.sqrt(d2);
              ddx /= d; ddy /= d; ddz /= d;
              const push = (rr - d) / wsum;
              this.pos[i * 3] -= ddx * push * wi; this.pos[i * 3 + 1] -= ddy * push * wi; this.pos[i * 3 + 2] -= ddz * push * wi;
              this.pos[j * 3] += ddx * push * wj; this.pos[j * 3 + 1] += ddy * push * wj; this.pos[j * 3 + 2] += ddz * push * wj;
            }
          }
    }
  }
  // Diagnostics: current total tet volume vs rest (hydrostat check).
  totalVolume() {
    let v = 0;
    const p = this.pos;
    for (const t of this.tets) {
      const [i0, i1, i2, i3] = t.v;
      const e1 = [p[i1 * 3] - p[i0 * 3], p[i1 * 3 + 1] - p[i0 * 3 + 1], p[i1 * 3 + 2] - p[i0 * 3 + 2]];
      const e2 = [p[i2 * 3] - p[i0 * 3], p[i2 * 3 + 1] - p[i0 * 3 + 1], p[i2 * 3 + 2] - p[i0 * 3 + 2]];
      const e3 = [p[i3 * 3] - p[i0 * 3], p[i3 * 3 + 1] - p[i0 * 3 + 1], p[i3 * 3 + 2] - p[i0 * 3 + 2]];
      const cr = [0, 0, 0]; cross3(e2, e3, cr);
      v += Math.abs(dot3(e1, cr)) / 6;
    }
    return v;
  }
  restVolume() { return this.tets.reduce((a, t) => a + Math.abs(t.restVol), 0); }
  // Minimum SDF distance over all particles (acceptance probe: >= 0 = no visible interpenetration).
  minSDFDistance() {
    const s = { d: 0, nx: 0, ny: 0, nz: 0 };
    let m = Infinity;
    for (const sdf of this.sdfs) {
      for (let i = 0; i < this.n; i++) {
        if (sdf.grid.sample(this.pos[i * 3], this.pos[i * 3 + 1], this.pos[i * 3 + 2], s)) {
          if (s.d < m) m = s.d;
        }
      }
    }
    return m;
  }
}
