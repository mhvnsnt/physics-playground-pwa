/* ============================================================
   WESTERN HEART — Strand-level hair simulation (browser / Node)

   WHY THIS EXISTS (owner collision order 2026-11-09, Phase B2):
   the first Phase B proof was VACUOUS — measured in
   docs/proof/2026-11-09/megami-collision-strands/README.md §v1:
   the spring-bone driver (hair-spring.js) moves 19 guide BONES,
   but the visible hair is 174,406 vertices on 3,208 independent
   strand CARDS that no solver touched, and the bone chains were
   held to their animated pose by a 0.55 stiffness spring, so the
   tips never came within ~68 mm of the body. Collision was
   "proven" on trajectories that could not make contact.

   THIS MODULE fixes the structure, following the industry
   guide-strand model exactly as shipped in AMD TressFX
   (Hodes/Engel, "Hair in Tomb Raider", GDC): a modest number of
   GUIDE strands are simulated; every rendered vertex FOLLOWS a
   guide by a baked relative-frame binding. Here:

   - GUIDES come from the hair part itself: tools/collision/
     bake-strands.mjs extracts card centrelines from the actual
     GLB, picks ~200 guide centrelines by whole-path proximity,
     and binds all 174k card verts to guides with per-vertex
     relative frames (A = G^T C, offset in the vert's own card
     frame). The bake's bind round-trip gate reproduces every
     source vertex to 0.000 mm through THIS deform formula.
   - SIMULATION is Verlet + position-based dynamics (Jakobsen;
     Müller et al. 2007 "Position Based Dynamics"; XPBD,
     Macklin et al. 2016): gravity integrates freely, DISTANCE
     constraints preserve segment LENGTH ONLY — direction is
     never constrained, so strands DRAPE. There is deliberately
     NO stiffness-to-animated-pose term (that term is what made
     the v1 proof vacuous). A weak bend constraint (PBD bending,
     Müller et al. 2007 §3.5) at low stiffness keeps cards from
     folding into kinks; it resists curvature, not direction.
   - COLLISION is the shared core (game/js/collision.js):
     collideSphere / collideCapsule on posed analytic colliders
     + BodySDF.project for the torso volume, with
     applyContactFriction so strands REST and DRAG. The posed
     collision set has the same shape as hair-spring's
     collisionSetFromData() output, posed to plain arrays:
       { spheres: [{c:[x,y,z], r, friction}],
         capsules: [{a:[x,y,z], b:[x,y,z], r, friction}],
         sdf: { body: BodySDF, fromWorld: Float32Array(16)
                column-major, margin, friction } | null }
     r already includes the strand margin.
   - Roots are pinned to caller-supplied ANCHORS: per frame the
     caller passes the head-follow transform as a 4x4
     (column-major) mapping SIM space -> current anchor space is
     NOT used; instead the anchor is expressed directly: root
     world positions are computed as anchorM * bindRoot (bind
     roots are in part space; the caller folds the part's bind
     root matrix, the sunk-skin compensation, and the animated
     head motion into anchorM). Root FRAMES come from anchorM's
     rotation applied to the baked bind root frames, then RMFs
     are parallel-transported along each live polyline — the
     rotation-minimising frame propagation of the bake.

   Frames: everything simulates in ONE frame ("sim frame" = the
   stage/world frame the colliders are posed in). Bind data is
   in part space; setAnchor() takes bindToSim (the part root
   matrix at bind, incl. any presentation shift) once, and
   setHeadPose() takes the head's CURRENT matrix each frame;
   root targets = headPose * headBindInv * bindToSim * bindRoot.
   A static head therefore keeps roots exactly at bind.

   Three-free like collision.js: plain typed arrays, unit-tested
   in Node (hair-strands.test.mjs). The stage adapter converts
   three.js matrices to column-major Float32Arrays.
   ============================================================ */

import { collideSphere, collideCapsule, applyContactFriction, SelfCollider } from '/home/hatch/workspace/_collision-20261109/build/game/js/collision.js';

/* ---------- tiny mat helpers (column-major 4x4 / 3x3) ---------- */
function m4MulV(m, x, y, z) {
  return [
    m[0] * x + m[4] * y + m[8] * z + m[12],
    m[1] * x + m[5] * y + m[9] * z + m[13],
    m[2] * x + m[6] * y + m[10] * z + m[14],
  ];
}
function m4RotV(m, x, y, z) {
  return [
    m[0] * x + m[4] * y + m[8] * z,
    m[1] * x + m[5] * y + m[9] * z,
    m[2] * x + m[6] * y + m[10] * z,
  ];
}
function m4Mul(a, b) { // a*b, column-major
  const o = new Float64Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
  }
  return o;
}
function m4Invert(m) { // affine inverse (rotation orthonormal-ish)
  const o = new Float64Array(16);
  // transpose of the 3x3 (assumes orthonormal rotation part)
  o[0] = m[0]; o[1] = m[4]; o[2] = m[8];
  o[4] = m[1]; o[5] = m[5]; o[6] = m[9];
  o[8] = m[2]; o[9] = m[6]; o[10] = m[10];
  const tx = m[12], ty = m[13], tz = m[14];
  o[12] = -(o[0] * tx + o[4] * ty + o[8] * tz);
  o[13] = -(o[1] * tx + o[5] * ty + o[9] * tz);
  o[14] = -(o[2] * tx + o[6] * ty + o[10] * tz);
  o[15] = 1;
  return o;
}
const IDENTITY16 = () => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };

export class StrandHairSystem {
  /* header: parsed megami-strands.json; bin: ArrayBuffer of the
     .bin (blocks: guideIdx u16 | s f32 | off 3xf32 | relA 9xf32).
     opts: { gravity [0,-9.8,0], damping 0..1 (velocity kept per
     substep ~0.98 typ), substeps (default 3), iterations (PBD
     constraint iterations per substep, default 6), bendStiffness
     0..1 (default 0.15), selfCollide: metres or 0 (default 0),
     collision: bool (default true) } */
  constructor(header, bin, opts = {}) {
    this.header = header;
    this.guides = header.guides;
    this.G = this.guides.length;
    const NV = header.counts.verts;
    this.NV = NV;
    // AFRO LANE COPY: alignment-safe loads (NV odd -> NV*2 not a
    // multiple of 4; identical values, copied instead of viewed).
    const _u8 = new Uint8Array(bin);
    const _cpy = (off, bytes) => _u8.slice(off, off + bytes).buffer;
    const u16 = new Uint16Array(_cpy(0, NV * 2));
    const f32s = new Float32Array(_cpy(NV * 2, NV * 4));
    const f32o = new Float32Array(_cpy(NV * 2 + NV * 4, NV * 12));
    const f32a = new Float32Array(_cpy(NV * 2 + NV * 4 + NV * 12, NV * 36));
    this.bGuide = u16; this.bS = f32s; this.bOff = f32o; this.bA = f32a;

    // particle layout: guides concatenated
    this.gStart = new Int32Array(this.G);
    this.gCount = new Int32Array(this.G);
    let P = 0;
    this.bindPts = [];   // per guide: Float64Array points (part space)
    this.restLen = [];   // per guide: Float64Array segment lengths
    this.rootFrameBind = []; // per guide {T,N,B} arrays (part space)
    for (let g = 0; g < this.G; g++) {
      const pts = this.guides[g].points;
      this.gStart[g] = P; this.gCount[g] = pts.length;
      const bp = new Float64Array(pts.length * 3);
      pts.forEach((p, i) => { bp[i * 3] = p[0]; bp[i * 3 + 1] = p[1]; bp[i * 3 + 2] = p[2]; });
      this.bindPts.push(bp);
      const rl = new Float64Array(pts.length - 1);
      for (let i = 0; i < rl.length; i++) {
        rl[i] = Math.hypot(bp[(i + 1) * 3] - bp[i * 3], bp[(i + 1) * 3 + 1] - bp[i * 3 + 1], bp[(i + 1) * 3 + 2] - bp[i * 3 + 2]);
      }
      this.restLen.push(rl);
      const rf = this.guides[g].rootFrame;
      this.rootFrameBind.push({ T: rf.T, N: rf.N, B: rf.B });
      P += pts.length;
    }
    this.P = P;
    this.pos = new Float64Array(P * 3);
    this.prev = new Float64Array(P * 3);
    this.invMass = new Float64Array(P).fill(1);
    for (let g = 0; g < this.G; g++) this.invMass[this.gStart[g]] = 0; // roots pinned
    // FRINGE RULE: guides with <=3 particles are bang wisps / cap
    // fringe — at 15-30 mm segment scale they have no meaningful
    // drape, and a single free particle inside a collider volume
    // gets teleported to the collider surface, stretching every
    // bound card (measured on the real bake: 155 mm snap on a
    // 2-particle guide). Pin them fully to the head anchor: they
    // move rigidly with the head, exactly like production fringe.
    this.fringeGuides = 0;
    for (let g = 0; g < this.G; g++) {
      if (this.gCount[g] <= 3) {
        this.fringeGuides++;
        for (let k = 0; k < this.gCount[g]; k++) this.invMass[this.gStart[g] + k] = 0;
      }
    }
    // SCALP-ATTACH RULE: when the bake ships header.bindSdf (bind
    // signed distance of every particle against the body SDF), a
    // particle authored within scalpAttachDist of the body surface
    // is ATTACHED along the scalp — cap/weave anchoring (the
    // HAIR-FIT STANDARD's attachment model; TressFX follow-strand
    // attach points). Endpoint-only guides cannot represent
    // up-swept strands that lie ON the head: unattached, they
    // swing off the scalp and drag their bound cards through the
    // body (measured: guide 65's verts 86 mm inside after settle
    // with every particle outside the SDF). Attached particles
    // are pinned to the head anchor like roots.
    this.attachDist = opts.scalpAttachDist ?? 0.012;
    this.attachedParticles = 0;
    this.pinned = new Uint8Array(P);
    for (let i = 0; i < P; i++) if (this.invMass[i] === 0) this.pinned[i] = 1;
    if (Array.isArray(header.bindSdf) && header.bindSdf.length === P) {
      for (let i = 0; i < P; i++) {
        if (this.invMass[i] !== 0 && header.bindSdf[i] < this.attachDist) {
          this.invMass[i] = 0; this.pinned[i] = 1; this.attachedParticles++;
        }
      }
    }

    this.gravity = opts.gravity || [0, -9.8, 0];
    this.damping = opts.damping ?? 0.985;
    this.substeps = opts.substeps ?? 3;
    this.iterations = opts.iterations ?? 6;
    this.bendStiffness = opts.bendStiffness ?? 0.15;
    // V2 (afro-refit lane, 2026-11-10): PER-GUIDE BEND FACTOR. v1
    // applied the one global bendStiffness to every guide, so the
    // whole shell resisted bending uniformly — the owner's "stiff
    // helmet" read. Production strand systems (TressFX-class) vary
    // stiffness per strand; here the factor is by guide length:
    // f = clamp(L_ref / L_g, 0.7, 1.5) with L_ref the median guide
    // length — short guides (fringe/crown) stiffer, long guides
    // (sides/back hanging to the shoulders) softer, freer to swing
    // and lag. opts.perGuideBend === false disables (factor 1,
    // bit-identical bend behaviour to the v1 copy).
    this.bendFactor = new Float64Array(this.G).fill(1);
    if (opts.perGuideBend !== false) {
      const lens = this.restLen.map(rl => { let s2 = 0; for (const v of rl) s2 += v; return s2; });
      const sorted = [...lens].sort((a, b) => a - b);
      const ref = sorted[Math.floor(sorted.length / 2)] || 0.05;
      for (let g = 0; g < this.G; g++) this.bendFactor[g] = Math.min(1.5, Math.max(0.7, ref / Math.max(lens[g], 1e-6)));
    }
    this.collisionEnabled = opts.collision !== false;
    this.collision = null; // posed set, set via setCollision()
    this.selfCollideDist = opts.selfCollide || 0;
    this.selfCollider = this.selfCollideDist > 0 ? new SelfCollider(this.selfCollideDist) : null;
    this.selfSkip = null;
    if (this.selfCollider) {
      this.selfSkip = new Set();
      for (let g = 0; g < this.G; g++) {
        const st = this.gStart[g], cn = this.gCount[g];
        for (let k = 0; k < cn - 1; k++) this.selfSkip.add((st + k) + '_' + (st + k + 1));
        for (let k = 0; k < cn - 2; k++) this.selfSkip.add((st + k) + '_' + (st + k + 2));
      }
    }

    // frame buffers (per particle T and N; B = T x N on the fly)
    this.frT = new Float64Array(P * 3);
    this.frN = new Float64Array(P * 3);
    // anchor transforms
    this.bindToSim = IDENTITY16();
    this.headBind = IDENTITY16();     // head matrix at bind (sim frame)
    this.headPose = IDENTITY16();     // head matrix now (sim frame)
    this._rootM = IDENTITY16();       // headPose * inv(headBind) * bindToSim
    this.time = 0;
    this.initialized = false;
  }

  /* bindToSim: part-space -> sim frame at bind (part root
     matrixWorld incl. presentation shifts). headBindM: the head
     anchor's matrix at bind IN SIM FRAME. Call once. */
  setAnchor(bindToSim, headBindM) {
    this.bindToSim = Float64Array.from(bindToSim);
    this.headBind = Float64Array.from(headBindM);
    this.headPose = Float64Array.from(headBindM);
    this._updateRootM();
    this.resetToBind();
  }
  setHeadPose(headPoseM) {
    this.headPose = Float64Array.from(headPoseM);
    this._updateRootM();
  }
  _updateRootM() {
    this._rootM = m4Mul(m4Mul(this.headPose, m4Invert(this.headBind)), this.bindToSim);
  }

  /* Place all particles at their bind positions mapped to sim
     frame (pos = prev, zero velocity). */
  resetToBind() {
    const m = this.bindToSim;
    for (let g = 0; g < this.G; g++) {
      const bp = this.bindPts[g], st = this.gStart[g], cn = this.gCount[g];
      for (let k = 0; k < cn; k++) {
        const r = m4MulV(m, bp[k * 3], bp[k * 3 + 1], bp[k * 3 + 2]);
        const gi = (st + k) * 3;
        this.pos[gi] = r[0]; this.pos[gi + 1] = r[1]; this.pos[gi + 2] = r[2];
        this.prev[gi] = r[0]; this.prev[gi + 1] = r[1]; this.prev[gi + 2] = r[2];
      }
    }
    this.initialized = true;
  }

  setCollision(posedSet) { this.collision = posedSet; }

  _pinRoots() {
    const m = this._rootM;
    for (let g = 0; g < this.G; g++) {
      const bp = this.bindPts[g], st = this.gStart[g], cn = this.gCount[g];
      // every PINNED particle (roots, fringe guides, scalp-attached)
      // is placed by the head-follow root matrix: pos = rootM*bind.
      for (let k = 0; k < cn; k++) {
        if (!this.pinned[st + k]) continue;
        const r = m4MulV(m, bp[k * 3], bp[k * 3 + 1], bp[k * 3 + 2]);
        const gi = (st + k) * 3;
        this.pos[gi] = r[0]; this.pos[gi + 1] = r[1]; this.pos[gi + 2] = r[2];
        this.prev[gi] = r[0]; this.prev[gi + 1] = r[1]; this.prev[gi + 2] = r[2];
      }
    }
  }

  /* Advance the simulation by dt seconds (frame dt; split into
     substeps internally). Deterministic for fixed dt. */
  step(dt) {
    if (!this.initialized) this.resetToBind();
    const sub = Math.max(1, this.substeps | 0);
    const h = dt / sub;
    const [gx, gy, gz] = this.gravity;
    const damp = Math.pow(this.damping, 1 / sub);
    const pos = this.pos, prev = this.prev, invM = this.invMass;
    const p3 = [0, 0, 0], pr3 = [0, 0, 0], n3 = [0, 0, 0];
    for (let s = 0; s < sub; s++) {
      this._pinRoots();
      // verlet integrate (roots have invMass 0 but are pinned anyway)
      for (let i = 0; i < this.P; i++) {
        if (invM[i] === 0) continue;
        const i3 = i * 3;
        const vx = (pos[i3] - prev[i3]) * damp, vy = (pos[i3 + 1] - prev[i3 + 1]) * damp, vz = (pos[i3 + 2] - prev[i3 + 2]) * damp;
        prev[i3] = pos[i3]; prev[i3 + 1] = pos[i3 + 1]; prev[i3 + 2] = pos[i3 + 2];
        pos[i3] += vx + gx * h * h; pos[i3 + 1] += vy + gy * h * h; pos[i3 + 2] += vz + gz * h * h;
      }
      // constraint iterations: distance (length only) + bend + collision
      for (let it = 0; it < this.iterations; it++) {
        this._pinRoots();
        this._solveDistance();
        if (this.bendStiffness > 0) this._solveBend();
        if (this.collisionEnabled && this.collision) this._collideAll(p3, pr3, n3);
        if (this.selfCollider && it === this.iterations - 1) {
          const posF = Float32Array.from(pos);
          this.selfCollider.collide(posF, Float32Array.from(invM), this.selfSkip, 1);
          pos.set(posF);
        }
      }
      this._pinRoots();
    }
    this.time += dt;
  }

  _solveDistance() {
    const pos = this.pos, invM = this.invMass;
    for (let g = 0; g < this.G; g++) {
      const st = this.gStart[g], cn = this.gCount[g], rl = this.restLen[g];
      for (let k = 0; k < cn - 1; k++) {
        const i = st + k, j = i + 1, i3 = i * 3, j3 = j * 3;
        const wi = invM[i], wj = invM[j], w = wi + wj;
        if (w === 0) continue;
        let dx = pos[j3] - pos[i3], dy = pos[j3 + 1] - pos[i3 + 1], dz = pos[j3 + 2] - pos[i3 + 2];
        const d = Math.hypot(dx, dy, dz);
        if (d < 1e-12) continue;
        const diff = (d - rl[k]) / d / w;
        dx *= diff; dy *= diff; dz *= diff;
        pos[i3] += dx * wi; pos[i3 + 1] += dy * wi; pos[i3 + 2] += dz * wi;
        pos[j3] -= dx * wj; pos[j3 + 1] -= dy * wj; pos[j3 + 2] -= dz * wj;
      }
    }
  }

  _solveBend() {
    // PBD bending constraint (Müller et al. 2007 §3.5 form):
    // rest = straight continuation; pull particle k+2 toward the
    // point at rest distance from k projected — implemented as a
    // weak distance constraint between k and k+2 with rest length
    // rl[k]+rl[k+1] scaled by bendStiffness application factor.
    const pos = this.pos, invM = this.invMass, stf = this.bendStiffness;
    for (let g = 0; g < this.G; g++) {
      const st = this.gStart[g], cn = this.gCount[g], rl = this.restLen[g];
      for (let k = 0; k < cn - 2; k++) {
        const i = st + k, j = i + 2, i3 = i * 3, j3 = j * 3;
        const wi = invM[i], wj = invM[j], w = wi + wj;
        if (w === 0) continue;
        const rest = rl[k] + rl[k + 1];
        let dx = pos[j3] - pos[i3], dy = pos[j3 + 1] - pos[i3 + 1], dz = pos[j3 + 2] - pos[i3 + 2];
        const d = Math.hypot(dx, dy, dz);
        if (d < 1e-12 || d >= rest) continue; // only resist folding, never straighten past rest
        const diff = (d - rest) / d / w * stf * this.bendFactor[g];
        dx *= diff; dy *= diff; dz *= diff;
        pos[i3] += dx * wi; pos[i3 + 1] += dy * wi; pos[i3 + 2] += dz * wi;
        pos[j3] -= dx * wj; pos[j3 + 1] -= dy * wj; pos[j3 + 2] -= dz * wj;
      }
    }
  }

  /* Collision resolution per particle: DEEPEST-PROJECTION-WINS.
     Every collider is evaluated against the particle's ORIGINAL
     position; only the single deepest penetration is projected,
     with friction applied once using that collider's normal.
     Sequential projection against OVERLAPPING colliders ping-pongs
     a trapped particle between facing surfaces and the distance
     constraints convert the ping-pong into a slingshot (measured:
     13 m/s with the fitted r=0.2434 Spine2->Neck capsule overlapping
     Neck->Head at a guide root particle). Deepest-wins is the
     production cloth/hair practice for coincident colliders and is
     order-independent. The SDF competes by its penetration depth
     (margin - sample). */
  _collideAll(p3, pr3, n3) {
    const set = this.collision;
    const pos = this.pos, prev = this.prev;
    const spheres = set.spheres || [], capsules = set.capsules || [];
    const cand = [0, 0, 0], cn = [0, 0, 0], tn = [0, 0, 0];
    for (let i = 0; i < this.P; i++) {
      if (this.invMass[i] === 0) continue;
      const i3 = i * 3;
      const ox = pos[i3], oy = pos[i3 + 1], oz = pos[i3 + 2];
      let bestDepth = 0, bestFriction = 0.35, hasBest = false;
      p3[0] = ox; p3[1] = oy; p3[2] = oz;
      for (const sp of spheres) {
        p3[0] = ox; p3[1] = oy; p3[2] = oz;
        const d = collideSphere(p3, sp.c, sp.r, tn);
        if (d > bestDepth) {
          bestDepth = d; bestFriction = sp.friction ?? 0.35; hasBest = true;
          cand[0] = p3[0]; cand[1] = p3[1]; cand[2] = p3[2];
          cn[0] = tn[0]; cn[1] = tn[1]; cn[2] = tn[2];
        }
      }
      for (const cp of capsules) {
        p3[0] = ox; p3[1] = oy; p3[2] = oz;
        const d = collideCapsule(p3, cp.a, cp.b, cp.r, tn);
        if (d > bestDepth) {
          bestDepth = d; bestFriction = cp.friction ?? 0.35; hasBest = true;
          cand[0] = p3[0]; cand[1] = p3[1]; cand[2] = p3[2];
          cn[0] = tn[0]; cn[1] = tn[1]; cn[2] = tn[2];
        }
      }
      if (set.sdf) {
        const m = set.sdf.fromWorld;
        const lx = m[0] * ox + m[4] * oy + m[8] * oz + m[12];
        const ly = m[1] * ox + m[5] * oy + m[9] * oz + m[13];
        const lz = m[2] * ox + m[6] * oy + m[10] * oz + m[14];
        const margin = set.sdf.margin || 0;
        const sd = set.sdf.body.sample(lx, ly, lz);
        const pen = margin - sd;
        if (pen > bestDepth) {
          p3[0] = lx; p3[1] = ly; p3[2] = lz;
          const resolved = set.sdf.body.project(p3, margin);
          if (resolved > 0) {
            const w = set.sdf.toWorld;
            cand[0] = w[0] * p3[0] + w[4] * p3[1] + w[8] * p3[2] + w[12];
            cand[1] = w[1] * p3[0] + w[5] * p3[1] + w[9] * p3[2] + w[13];
            cand[2] = w[2] * p3[0] + w[6] * p3[1] + w[10] * p3[2] + w[14];
            const g = [0, 0, 0];
            set.sdf.body.gradient(lx, ly, lz, g);
            const gw = [
              w[0] * g[0] + w[4] * g[1] + w[8] * g[2],
              w[1] * g[0] + w[5] * g[1] + w[9] * g[2],
              w[2] * g[0] + w[6] * g[1] + w[10] * g[2],
            ];
            const gl = Math.hypot(gw[0], gw[1], gw[2]);
            if (gl > 1e-9) { cn[0] = gw[0] / gl; cn[1] = gw[1] / gl; cn[2] = gw[2] / gl; }
            else { cn[0] = cand[0] - ox; cn[1] = cand[1] - oy; cn[2] = cand[2] - oz; const cl = Math.hypot(cn[0], cn[1], cn[2]) || 1; cn[0] /= cl; cn[1] /= cl; cn[2] /= cl; }
            bestDepth = pen; bestFriction = set.sdf.friction ?? 0.35; hasBest = true;
          }
        }
      }
      if (hasBest) {
        p3[0] = cand[0]; p3[1] = cand[1]; p3[2] = cand[2];
        pr3[0] = prev[i3]; pr3[1] = prev[i3 + 1]; pr3[2] = prev[i3 + 2];
        n3[0] = cn[0]; n3[1] = cn[1]; n3[2] = cn[2];
        applyContactFriction(p3, pr3, n3, bestFriction);
        pos[i3] = p3[0]; pos[i3 + 1] = p3[1]; pos[i3 + 2] = p3[2];
        prev[i3] = pr3[0]; prev[i3 + 1] = pr3[1]; prev[i3 + 2] = pr3[2];
      }
    }
  }

  /* Frames per particle. POINT frames, matching the bake exactly:
     T at particle k uses the CENTRED difference (segments k-1,k)
     — the bake's rmfFrames; then N is parallel-transported along
     those tangents (Rodrigues form, same as the bake). Root frame:
     the baked bind root frame carried by the root matrix — at
     bind this reproduces the bake's frames to float precision
     (gated in the unit tests against the real bake + GLB). */
  _computeFrames() {
    const pos = this.pos;
    const m = this._rootM;
    for (let g = 0; g < this.G; g++) {
      const st = this.gStart[g], cn = this.gCount[g];
      const rf = this.rootFrameBind[g];
      let Tx = 0, Ty = 0, Tz = 0, Nx = 0, Ny = 0, Nz = 0;
      let pTx = 0, pTy = 0, pTz = 0; // previous tangent (transport)
      for (let k = 0; k < cn; k++) {
        const gi = st + k, g3 = gi * 3;
        // centred-difference tangent at this particle
        const ia = (st + Math.max(0, k - 1)) * 3, ib = (st + Math.min(cn - 1, k + 1)) * 3;
        let ux = pos[ib] - pos[ia], uy = pos[ib + 1] - pos[ia + 1], uz = pos[ib + 2] - pos[ia + 2];
        const ul = Math.hypot(ux, uy, uz);
        if (ul > 1e-12) { ux /= ul; uy /= ul; uz /= ul; } else { ux = pTx; uy = pTy; uz = pTz; }
        if (k === 0) {
          // seed N from the baked root frame rotated by rootM
          const nB = m4RotV(m, rf.N[0], rf.N[1], rf.N[2]);
          Nx = nB[0]; Ny = nB[1]; Nz = nB[2];
          const d = Nx * ux + Ny * uy + Nz * uz;
          Nx -= d * ux; Ny -= d * uy; Nz -= d * uz;
          const nl = Math.hypot(Nx, Ny, Nz);
          if (nl > 1e-9) { Nx /= nl; Ny /= nl; Nz /= nl; } else { Nx = 1; Ny = 0; Nz = 0; }
        } else {
          // parallel transport N by the rotation prevT -> T (bake form)
          let ax = pTy * uz - pTz * uy, ay = pTz * ux - pTx * uz, az = pTx * uy - pTy * ux;
          const s = Math.hypot(ax, ay, az), co = pTx * ux + pTy * uy + pTz * uz;
          if (s >= 1e-9) {
            ax /= s; ay /= s; az /= s;
            const ang = Math.atan2(s, co), sn = Math.sin(ang), cs = Math.cos(ang);
            const kd = ax * Nx + ay * Ny + az * Nz;
            const kx = ay * Nz - az * Ny, ky = az * Nx - ax * Nz, kz = ax * Ny - ay * Nx;
            Nx += kx * sn + ax * kd * (1 - cs);
            Ny += ky * sn + ay * kd * (1 - cs);
            Nz += kz * sn + az * kd * (1 - cs);
          }
          const d = Nx * ux + Ny * uy + Nz * uz;
          Nx -= d * ux; Ny -= d * uy; Nz -= d * uz;
          const nl = Math.hypot(Nx, Ny, Nz) || 1e-12;
          Nx /= nl; Ny /= nl; Nz /= nl;
        }
        Tx = ux; Ty = uy; Tz = uz;
        pTx = Tx; pTy = Ty; pTz = Tz;
        this.frT[g3] = Tx; this.frT[g3 + 1] = Ty; this.frT[g3 + 2] = Tz;
        this.frN[g3] = Nx; this.frN[g3 + 1] = Ny; this.frN[g3 + 2] = Nz;
      }
    }
  }

  /* Write deformed strand vertex positions (SIM frame) into
     out (Float32Array, NV*3, bake vert order). The stage converts
     sim -> geometry space with the inverse part-root matrix.
     Formula identical to the bake's deformVert:
       pos = P_g(s) + Frame_g(s) * (relA * off). */
  deform(out) {
    this._computeFrames();
    const pos = this.pos, frT = this.frT, frN = this.frN;
    const { bGuide, bS, bOff, bA } = this;
    for (let v = 0; v < this.NV; v++) {
      const g = bGuide[v];
      const st = this.gStart[g], cn = this.gCount[g];
      const s = Math.min(bS[v], cn - 1);
      const i = Math.min(Math.floor(s), Math.max(0, cn - 2));
      const f = Math.min(1, Math.max(0, s - i));
      const gi = st + i, gj = gi + 1, g3 = gi * 3, h3 = gj * 3;
      const Px = pos[g3] + (pos[h3] - pos[g3]) * f;
      const Py = pos[g3 + 1] + (pos[h3 + 1] - pos[g3 + 1]) * f;
      const Pz = pos[g3 + 2] + (pos[h3 + 2] - pos[g3 + 2]) * f;
      // frame lerp (T,N), B = T x N after orthonormalization
      let Tx = frT[g3] + (frT[h3] - frT[g3]) * f, Ty = frT[g3 + 1] + (frT[h3 + 1] - frT[g3 + 1]) * f, Tz = frT[g3 + 2] + (frT[h3 + 2] - frT[g3 + 2]) * f;
      let tl = Math.hypot(Tx, Ty, Tz) || 1e-12; Tx /= tl; Ty /= tl; Tz /= tl;
      let Nx = frN[g3] + (frN[h3] - frN[g3]) * f, Ny = frN[g3 + 1] + (frN[h3 + 1] - frN[g3 + 1]) * f, Nz = frN[g3 + 2] + (frN[h3 + 2] - frN[g3 + 2]) * f;
      const dn = Nx * Tx + Ny * Ty + Nz * Tz;
      Nx -= dn * Tx; Ny -= dn * Ty; Nz -= dn * Tz;
      const nl = Math.hypot(Nx, Ny, Nz) || 1e-12; Nx /= nl; Ny /= nl; Nz /= nl;
      const Bx = Ty * Nz - Tz * Ny, By = Tz * Nx - Tx * Nz, Bz = Tx * Ny - Ty * Nx;
      const o3 = v * 3, a9 = v * 9;
      const ox = bOff[o3], oy = bOff[o3 + 1], oz = bOff[o3 + 2];
      const gx = bA[a9] * ox + bA[a9 + 1] * oy + bA[a9 + 2] * oz;
      const gy = bA[a9 + 3] * ox + bA[a9 + 4] * oy + bA[a9 + 5] * oz;
      const gz = bA[a9 + 6] * ox + bA[a9 + 7] * oy + bA[a9 + 8] * oz;
      out[o3] = Px + Tx * gx + Nx * gy + Bx * gz;
      out[o3 + 1] = Py + Ty * gx + Ny * gy + By * gz;
      out[o3 + 2] = Pz + Tz * gx + Nz * gy + Bz * gz;
    }
  }


  /* V3 MASS COLLISION (afro-refit lane, 2026-11-10 — owner order:
     penetration is not supposed to happen AT ALL; collision means
     the hair detects the body and rests ON the surface). Guide-level
     collision cannot deliver that for the PRESENTED surface: every
     mass vert rides its guide at a baked offset (v2 bake: mean
     13.7 mm, p95 27.6, max 130 mm), so a guide resting exactly on
     the surface still leaves tube undersides inside the body — v2
     measured 40,803 mass verts inside at the turn peak and 37,336
     at the sway peak. This pass therefore collides the DEFORMED
     MASS itself against the same posed BodySDF the guides use:
       1. needed-displacement field: per vert, SDF projection to
          `standoff` (zero when already at/above it);
       2. temporal damping of the field (contact starting/stopping
          does not pop);
       3. spatial smoothing of the field over the mass mesh's own
          adjacency — a deep-dragged vert's displacement is shared
          with its tube neighbours, so the clump moves coherently
          (drapes) instead of spiking one vert off its neighbours;
       4. a final HARD projection over any vert still inside, with
          a guide-point bisection fallback for gradient-stalled
          verts (SDF pockets) — the presented surface resolves ON
          the body; penetration is removed, not "reduced".
     Deterministic for a fixed frame sequence; positions only (the
     guide sim state is untouched). opts: { standoff, damp,
     smoothIters, smoothLambda, index (mass index for adjacency) }.
     Returns per-frame stats. */
  _massAdjacency(index) {
    if (this._massAdj) return this._massAdj;
    const NV = this.NV;
    const deg = new Int32Array(NV);
    for (let t = 0; t < index.length; t += 3) { deg[index[t]] += 2; deg[index[t + 1]] += 2; deg[index[t + 2]] += 2; }
    const offsets = new Int32Array(NV + 1);
    let sum = 0;
    for (let i = 0; i < NV; i++) { offsets[i] = sum; sum += deg[i]; }
    offsets[NV] = sum;
    const nbrs = new Int32Array(sum);
    const cursor = Int32Array.from(offsets.subarray(0, NV));
    const edge = (a, b) => { nbrs[cursor[a]++] = b; };
    for (let t = 0; t < index.length; t += 3) {
      const a = index[t], b = index[t + 1], c = index[t + 2];
      edge(a, b); edge(a, c); edge(b, a); edge(b, c); edge(c, a); edge(c, b);
    }
    this._massAdj = { offsets, nbrs };
    return this._massAdj;
  }


  /* V4: triangle-interior lift. collideMass keeps every VERTEX
     outside the body, but a wide triangle's interior can still
     chord across a concavity (neck/shoulder/skull) and slice the
     surface the owner sees. Each round: scan the CURRENT deformed
     edges for wide tris (the worst offenders are small at bind and
     only become wide when the deform stretches them), find each
     one's worst interior sample, and vote a uniform corner lift
     along the SDF gradient there. A vertex keeps the STRONGEST
     vote it received (no averaging dilution, no cancellation),
     moves at most maxStep per round, and rounds re-measure — the
     small-step iteration is what keeps the mesh coherent (an
     earlier one-shot per-tri version tore a 7mm tube's verts
     193mm apart; an averaged-field version diluted the lift
     away). Vertex legality is re-projected for touched verts
     each round. Stateless per call, like collideMass; fringe
     tris sit far below the edge threshold and never enter. */
  liftTriInteriors(out, index, opts = {}) {
    const stats = { applied: false, tris: 0, liftedVerts: 0, worstPenM: 0, rounds: 0 };
    const set = this.collision;
    if (!this.collisionEnabled || !set || !set.sdf || !index) return stats;
    const body = set.sdf.body, fw = set.sdf.fromWorld, tw = set.sdf.toWorld;
    const target = opts.target ?? 0.0015;
    const rounds = opts.rounds ?? 12;
    const minEdge = opts.minEdge ?? 0.018;
    const maxStep = opts.maxStep ?? 0.008;
    const NV = this.NV;
    const F = this._liftF || (this._liftF = new Float32Array(NV * 3));
    const FM = this._liftFM || (this._liftFM = new Float32Array(NV));
    const lp = [0, 0, 0];
    const toLocal = (x, y, z) => {
      lp[0] = fw[0] * x + fw[4] * y + fw[8] * z + fw[12];
      lp[1] = fw[1] * x + fw[5] * y + fw[9] * z + fw[13];
      lp[2] = fw[2] * x + fw[6] * y + fw[10] * z + fw[14];
    };
    const sampleAt = (x, y, z) => { toLocal(x, y, z); return body.sample(lp[0], lp[1], lp[2]); };
    const g3 = [0, 0, 0];
    const touched = [];
    // candidate scan ONCE per call at a lower threshold (superset
    // of any round's set; positions move <=maxStep per round)
    const candTris = [];
    for (let t = 0; t < index.length; t += 3) {
      const a3 = index[t] * 3, b3 = index[t + 1] * 3, c3 = index[t + 2] * 3;
      const m = Math.max(
        Math.hypot(out[b3] - out[a3], out[b3 + 1] - out[a3 + 1], out[b3 + 2] - out[a3 + 2]),
        Math.hypot(out[c3] - out[b3], out[c3 + 1] - out[b3 + 1], out[c3 + 2] - out[b3 + 2]),
        Math.hypot(out[a3] - out[c3], out[a3 + 1] - out[c3 + 1], out[a3 + 2] - out[c3 + 2]));
      if (m > minEdge * 0.66) candTris.push(t);
    }
    stats.tris = candTris.length;
    for (let round = 0; round < rounds; round++) {
      stats.rounds = round + 1;
      F.fill(0); FM.fill(0); touched.length = 0;
      let worst = Infinity;
      for (let cti = 0; cti < candTris.length; cti++) {
        const t = candTris[cti];
        const a = index[t], b = index[t + 1], c = index[t + 2];
        const a3 = a * 3, b3 = b * 3, c3 = c * 3;
        const ax = out[a3], ay = out[a3 + 1], az = out[a3 + 2];
        const bx = out[b3], by = out[b3 + 1], bz = out[b3 + 2];
        const cx = out[c3], cy = out[c3 + 1], cz = out[c3 + 2];
        const maxEdge = Math.max(
          Math.hypot(bx - ax, by - ay, bz - az),
          Math.hypot(cx - bx, cy - by, cz - bz),
          Math.hypot(ax - cx, ay - cy, az - cz));
        if (maxEdge <= minEdge) continue;
        const n = maxEdge > 0.09 ? 6 : 4;
        let wD = Infinity, wx = 0, wy = 0, wz = 0;
        for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) {
          if (i === n || j === n || (n - i - j) === n) continue;
          const k = n - i - j, u = i / n, w = j / n, z = k / n;
          const px = ax * u + bx * w + cx * z, py = ay * u + by * w + cy * z, pz = az * u + bz * w + cz * z;
          const d = sampleAt(px, py, pz);
          if (d < wD) { wD = d; wx = px; wy = py; wz = pz; }
        }
        if (wD >= target) continue;
        if (wD < worst) worst = wD;
        const deficit = Math.min(0.04, target - wD);
        toLocal(wx, wy, wz);
        body.gradient(lp[0], lp[1], lp[2], g3);
        const gl = Math.hypot(g3[0], g3[1], g3[2]) || 1;
        const gx = g3[0] / gl, gy = g3[1] / gl, gz = g3[2] / gl;
        const dx = (tw[0] * gx + tw[4] * gy + tw[8] * gz) * deficit;
        const dy = (tw[1] * gx + tw[5] * gy + tw[9] * gz) * deficit;
        const dz = (tw[2] * gx + tw[6] * gy + tw[10] * gz) * deficit;
        for (const [v, o3] of [[a, a3], [b, b3], [c, c3]]) {
          if (deficit > FM[v]) {
            if (FM[v] === 0) touched.push(v);
            FM[v] = deficit;
            F[o3] = dx; F[o3 + 1] = dy; F[o3 + 2] = dz;
          }
        }
      }
      if (worst === Infinity) break;
      if (worst >= -0.0005) break; // nothing deeper than 0.5mm: inside the gate bar
      if (-worst > stats.worstPenM) stats.worstPenM = -worst;
      let lifted = 0;
      for (const v of touched) {
        const o3 = v * 3;
        let dx = F[o3], dy = F[o3 + 1], dz = F[o3 + 2];
        const dl = Math.hypot(dx, dy, dz);
        if (dl < 1e-7) continue;
        if (dl > maxStep) { const s = maxStep / dl; dx *= s; dy *= s; dz *= s; }
        out[o3] += dx; out[o3 + 1] += dy; out[o3 + 2] += dz;
        lifted++;
        if (sampleAt(out[o3], out[o3 + 1], out[o3 + 2]) < 0) {
          toLocal(out[o3], out[o3 + 1], out[o3 + 2]);
          body.project(lp, 0.003, 6);
          out[o3] = tw[0] * lp[0] + tw[4] * lp[1] + tw[8] * lp[2] + tw[12];
          out[o3 + 1] = tw[1] * lp[0] + tw[5] * lp[1] + tw[9] * lp[2] + tw[13];
          out[o3 + 2] = tw[2] * lp[0] + tw[6] * lp[1] + tw[10] * lp[2] + tw[14];
        }
      }
      stats.liftedVerts = lifted;
    }
    stats.applied = true;
    return stats;
  }

  collideMass(out, opts = {}) {
    const stats = { applied: false, touched: 0, hardResidual: 0, maxPenAfterM: 0, maxDispM: 0, smoothed: !!opts.index };
    const set = this.collision;
    if (!this.collisionEnabled || !set || !set.sdf) return stats;
    const body = set.sdf.body, fw = set.sdf.fromWorld, tw = set.sdf.toWorld;
    const standoff = opts.standoff ?? 0.003;
    const damp = Math.min(1, Math.max(0, opts.damp ?? 0.65));
    const smoothIters = opts.smoothIters ?? 2, smoothLambda = opts.smoothLambda ?? 0.5;
    const NV = this.NV;
    if (!this._massPrevDisp) this._massPrevDisp = new Float32Array(NV * 3);
    if (!this._massF) this._massF = new Float32Array(NV * 3);
    if (!this._massOrig) this._massOrig = new Float32Array(NV * 3);
    const prev = this._massPrevDisp, F = this._massF, orig = this._massOrig;
    orig.set(out);
    const lp = [0, 0, 0];
    const toLocal = (x, y, z) => {
      lp[0] = fw[0] * x + fw[4] * y + fw[8] * z + fw[12];
      lp[1] = fw[1] * x + fw[5] * y + fw[9] * z + fw[13];
      lp[2] = fw[2] * x + fw[6] * y + fw[10] * z + fw[14];
    };
    const sampleAt = (x, y, z) => { toLocal(x, y, z); return body.sample(lp[0], lp[1], lp[2]); };
    // 1. needed-displacement field
    F.fill(0);
    for (let v = 0; v < NV; v++) {
      const o3 = v * 3;
      const px = out[o3], py = out[o3 + 1], pz = out[o3 + 2];
      toLocal(px, py, pz);
      if (body.sample(lp[0], lp[1], lp[2]) >= standoff) continue;
      body.project(lp, standoff, 5);
      F[o3] = (tw[0] * lp[0] + tw[4] * lp[1] + tw[8] * lp[2] + tw[12]) - px;
      F[o3 + 1] = (tw[1] * lp[0] + tw[5] * lp[1] + tw[9] * lp[2] + tw[13]) - py;
      F[o3 + 2] = (tw[2] * lp[0] + tw[6] * lp[1] + tw[10] * lp[2] + tw[14]) - pz;
      stats.touched++;
    }
    // 2. temporal damping of the field
    if (damp < 1) for (let i = 0; i < NV * 3; i++) F[i] = prev[i] + (F[i] - prev[i]) * damp;
    // 3. spatial smoothing over mesh adjacency
    if (opts.index && smoothIters > 0) {
      const adj = this._massAdjacency(opts.index);
      const G = this._massG || (this._massG = new Float32Array(NV * 3));
      for (let it = 0; it < smoothIters; it++) {
        G.set(F);
        for (let v = 0; v < NV; v++) {
          const o3 = v * 3, a0 = adj.offsets[v], a1 = adj.offsets[v + 1], n = a1 - a0;
          if (!n) continue;
          let mx = 0, my = 0, mz = 0;
          for (let k = a0; k < a1; k++) { const n3 = adj.nbrs[k] * 3; mx += G[n3]; my += G[n3 + 1]; mz += G[n3 + 2]; }
          F[o3] += (mx / n - F[o3]) * smoothLambda;
          F[o3 + 1] += (my / n - F[o3 + 1]) * smoothLambda;
          F[o3 + 2] += (mz / n - F[o3 + 2]) * smoothLambda;
        }
      }
    }
    // 4. apply the field
    for (let v = 0; v < NV; v++) {
      const o3 = v * 3;
      out[o3] += F[o3]; out[o3 + 1] += F[o3 + 1]; out[o3 + 2] += F[o3 + 2];
    }
    // 5. hard pass: full scan; project whatever is still inside
    const stuck = [];
    for (let round = 0; round < 3; round++) {
      stuck.length = 0;
      for (let v = 0; v < NV; v++) {
        const o3 = v * 3;
        if (sampleAt(out[o3], out[o3 + 1], out[o3 + 2]) < 0) stuck.push(v);
      }
      if (!stuck.length) break;
      for (const v of stuck) {
        const o3 = v * 3;
        toLocal(out[o3], out[o3 + 1], out[o3 + 2]);
        body.project(lp, standoff, 6);
        out[o3] = tw[0] * lp[0] + tw[4] * lp[1] + tw[8] * lp[2] + tw[12];
        out[o3 + 1] = tw[1] * lp[0] + tw[5] * lp[1] + tw[9] * lp[2] + tw[13];
        out[o3 + 2] = tw[2] * lp[0] + tw[6] * lp[1] + tw[10] * lp[2] + tw[14];
      }
    }
    // 6. fallback: gradient-stalled verts (SDF pockets) walk toward
    // their own guide point by bisection — the guide polyline is the
    // hair's collision-resolved spine.
    for (const v of stuck) {
      const o3 = v * 3;
      if (sampleAt(out[o3], out[o3 + 1], out[o3 + 2]) >= 0) continue;
      const g = this.bGuide[v], st = this.gStart[g], cn = this.gCount[g];
      const s = Math.min(this.bS[v], cn - 1);
      const ii = Math.min(Math.floor(s), Math.max(0, cn - 2)), f = Math.min(1, Math.max(0, s - ii));
      const a3 = (st + ii) * 3, b3 = a3 + 3;
      const gx = this.pos[a3] + (this.pos[b3] - this.pos[a3]) * f;
      const gy = this.pos[a3 + 1] + (this.pos[b3 + 1] - this.pos[a3 + 1]) * f;
      const gz = this.pos[a3 + 2] + (this.pos[b3 + 2] - this.pos[a3 + 2]) * f;
      if (sampleAt(gx, gy, gz) < 0) continue; // guide inside too: stays in the residual count
      let lo = 0, hi = 1;
      for (let it = 0; it < 10; it++) {
        const mid = (lo + hi) / 2;
        const mx = out[o3] + (gx - out[o3]) * mid, my = out[o3 + 1] + (gy - out[o3 + 1]) * mid, mz = out[o3 + 2] + (gz - out[o3 + 2]) * mid;
        if (sampleAt(mx, my, mz) >= 0) hi = mid; else lo = mid;
      }
      out[o3] += (gx - out[o3]) * hi; out[o3 + 1] += (gy - out[o3 + 1]) * hi; out[o3 + 2] += (gz - out[o3 + 2]) * hi;
    }
    // 7. accounting: residual penetration over the stuck set; sync
    // the temporal buffer to the displacement actually applied
    for (const v of stuck) {
      const o3 = v * 3;
      const d = sampleAt(out[o3], out[o3 + 1], out[o3 + 2]);
      if (d < 0) { stats.hardResidual++; if (-d > stats.maxPenAfterM) stats.maxPenAfterM = -d; }
    }
    for (let v = 0; v < NV; v++) {
      const o3 = v * 3;
      const dx = out[o3] - orig[o3], dy = out[o3 + 1] - orig[o3 + 1], dz = out[o3 + 2] - orig[o3 + 2];
      prev[o3] = dx; prev[o3 + 1] = dy; prev[o3 + 2] = dz;
      const dl = Math.hypot(dx, dy, dz); if (dl > stats.maxDispM) stats.maxDispM = dl;
    }
    stats.maxDispM = +stats.maxDispM.toFixed(4);
    stats.maxPenAfterM = +stats.maxPenAfterM.toFixed(5);
    stats.applied = true;
    return stats;
  }

  resetMassCollision() { if (this._massPrevDisp) this._massPrevDisp.fill(0); if (this._massF) this._massF.fill(0); }

  /* Particle positions (Float64Array, P*3, sim frame) — the
     guide-level truth used by tests and stage diagnostics. */
  particlePositions() { return this.pos; }
  particleCount() { return this.P; }
  guideStart(g) { return this.gStart[g]; }
  guideCount(g) { return this.gCount[g]; }
  guideRestLengths(g) { return this.restLen[g]; }
}
