// cheek-tent-verlet.mjs — cheek-tent Verlet replay (CEILING W7, defect 1).
// Build-A-Bitch / physics-playground-pwa. Clean-room ORIGINAL code.
//
// What it is: the lightweight runtime half of the ZivaRT pattern — an expensive
// offline FEM bake (FEBio, MIT) produces force->displacement pull curves for
// Adri's cheek; this module replays them in real time in three.js as a
// per-vertex spring layer. No blendshape produces tenting; this is contact
// physics, not a 53rd blendshape.
//
// Recipe (sources, methods only — no code copied):
//  - lane-10b §4b (Vaillant zero-length spring + neighbour blur + volume
//    compensation + raised rim ring; cheeks k=0.70, damping ratio 0.30,
//    mass 0.6, wave 2.5 m/s, amp cap 0.15x zone depth; fixed dt 1/120 s).
//  - VaM / Naturalis flesh rules, as clean-room own-build in original code:
//      * mesh pressure — an internal pressure term that resists volume loss
//        when the cheek is grabbed (prevents the tent collapsing flat);
//      * local distortion — the fat spring stiffens as the skin compresses;
//      * depth physics — stiffness rises as the skin is pushed in.
//  - FACS coding (R8, CMU FACS table FETCH-VERIFIED): the tent is AU 13
//    (cheek puffer, levator anguli oris) + AU 14 (dimpler, buccinator)
//    territory. The corrective layer below is NAMED by those codes so the
//    W2 ARKit->557 mapping table can pick it up; the mapping table itself
//    is W2's job, not this module's.
//
// State design (this is what keeps it stable): the simulated state is the
// DYNAMIC displacement field `dyn` (Verlet-integrated, spring-to-zero +
// neighbour blur). The rim ring and the volume/mesh-pressure terms are
// ANALYTIC fields, recomputed from the current contact every substep —
// never accumulated into positions, so they cannot run away. Total
// displacement = dyn + rim + vol. The finger contact is a positional
// constraint on the total field; stick is a grab (the skin is glued
// to the finger at its contact offset and pulled toward tip + offset).
//
// Friction decision (from the source hook frames — a DECISION, not a
// measurement): STICK at the hook point while pulling — the source skin
// travels with the finger and the corner drag tracks it — with slip allowed
// as the finger rides up the cheek (f351-390). Implemented as a stick
// fraction: on first contact the skin is glued to the finger at its
// contact offset; while grabbed it is pulled toward tip + offset at the
// `stick` rate per substep (0..1). A velocity kick cannot drag skin
// 15 mm — the spring balances it at a fraction of a millimetre — so the
// grab is positional (verified by the self-test: drag gate).
//
// Calibration: spring/damping/rim parameters are FITTED from the FEBio bake
// (see fitVerletParams + febio-pull-curves.json). Starting values below are
// lane-10b cheeks-row values; they are REPLACED by the fitted values in the
// preset (docs/build-a-bitch/squishyfx/presets/adri.json, face/cheek zone).
// Status of every number is carried in the preset, not hidden here.
//
// Units: metres, seconds. Positions are the SKINNED (posed) cheek-vertex
// positions each frame — the module displaces them, it does not skin.
// Only masked vertices (mask > 0) are simulated; the rest pass through.
// The patch rim is pinned (mask forced to 0 at boundary verts), matching
// the FEBio model's fixed rim.
//
// Perf budget (lane-10b gate): < 2 ms/frame for a 20k-vertex character;
// the cheek patch is ~600-1100 verts, so this zone is a small fraction of it.

export const CHEEK_TENT_DEFAULTS = {
  stiffness: 0.70,        // lane-10b cheeks row (k, unitless spring gain)
  dampingRatio: 0.30,     // lane-10b cheeks row (zeta; 2-4 overshoots)
  mass: 0.6,              // lane-10b cheeks row
  maxDispMm: 15,          // amp cap 0.15x zone depth (~100 mm cheek depth scale) — see preset
  neighbourBlur: 1,       // Jacobi blur iterations per substep (tension propagation)
  volumeCompensation: 1.0,// 1 = full mean-normal-displacement subtraction
  meshPressure: 0.35,     // Naturalis mesh pressure gain (0..1)
  localDistortion: 0.8,   // Naturalis local-distortion gain: fat spring rise per mm compression
  depthStiffness: 0.6,    // Naturalis depth-physics gain: stiffness rise per mm push-in
  rimAmp: 0.35,           // raised rim ring amplitude, fraction of contact depth
  rimWidthMm: 6,          // rim ring Gaussian width
  stick: 0.85,            // finger-stick fraction at the hook point (decision, see header)
  fingerRadiusMm: 7,      // index fingertip radius
  fixedDt: 1 / 120,       // fixed timestep; accumulator caps at 4 substeps/frame
};

export const CHEEK_TENT_FACS = {
  // Corrective-layer names for the W2 mapping table. AU13 = cheek puffer
  // (the tent's lateral bulge), AU14 = dimpler / buccinator (the rim +
  // corner hold). Values are the preset's per-zone corrective weights.
  au13_cheekPuffer: 'cheekTentAU13',
  au14_dimpler: 'cheekTentAU14',
};

// Build the edge list from triangles once (neighbour coupling substrate).
export function buildEdges(triangles, vertexCount) {
  const seen = new Set();
  const edges = [];
  for (let t = 0; t < triangles.length; t += 3) {
    const tri = [triangles[t], triangles[t + 1], triangles[t + 2]];
    for (let e = 0; e < 3; e++) {
      const a = tri[e], b = tri[(e + 1) % 3];
      const key = a < b ? a * vertexCount + b : b * vertexCount + a;
      if (!seen.has(key)) { seen.add(key); edges.push([a, b]); }
    }
  }
  return edges;
}

// Rim set: verts on the patch boundary (edge used by exactly one triangle).
export function buildRimSet(triangles, vertexCount) {
  const counts = new Map();
  for (let t = 0; t < triangles.length; t += 3) {
    const tri = [triangles[t], triangles[t + 1], triangles[t + 2]];
    for (let e = 0; e < 3; e++) {
      const a = tri[e], b = tri[(e + 1) % 3];
      const key = a < b ? `${a},${b}` : `${b},${a}`;
      counts.set(key, (counts.get(key) || 0) + 1);
    }
  }
  const rim = new Set();
  for (const [key, c] of counts) {
    if (c === 1) { const [a, b] = key.split(',').map(Number); rim.add(a); rim.add(b); }
  }
  return rim;
}

export function createCheekTent({ positions, triangles, normals, mask, params = {} }) {
  const p = { ...CHEEK_TENT_DEFAULTS, ...params };
  const n = positions.length / 3;
  const edges = buildEdges(triangles, n);
  const rim = buildRimSet(triangles, n);
  const state = {
    params: p,
    count: n,
    base: new Float32Array(positions),       // skinned goal, refreshed per frame
    pos: new Float32Array(positions),        // total displaced positions (output)
    dyn: new Float32Array(n * 3),           // Verlet dynamic displacement field
    dynPrev: new Float32Array(n * 3),       // previous dynamic displacement
    contactW: new Float32Array(n),          // per-vertex contact weight 0..1 (kinematic drive)
    grab: new Float32Array(n * 3),          // grab offset (vert pos - tip at first contact)
    grabOn: new Uint8Array(n),              // 1 while the vert is grabbed by the finger
    disp: new Float32Array(n * 3),          // pos - base (total tent field)
    pushIn: new Float32Array(n),            // per-vertex push-in 0..1 (depth physics)
    normals: new Float32Array(normals),
    mask: new Float32Array(mask),
    edges,
    rim,
    acc: 0,                                  // fixed-step accumulator
  };
  // Boundary condition (matches the FEBio model): the patch rim is anchored
  // to the rest of the face — rim verts are pinned (mask forced to 0).
  for (const i of rim) state.mask[i] = 0;
  let sum = 0;
  for (const [a, b] of edges) {
    sum += Math.hypot(
      positions[a * 3] - positions[b * 3],
      positions[a * 3 + 1] - positions[b * 3 + 1],
      positions[a * 3 + 2] - positions[b * 3 + 2]);
  }
  state.meanEdgeLen = edges.length ? sum / edges.length : 0.007;
  return state;
}

// Recompose total positions from the fields: pos = base + dyn + rim + vol.
// `rimField` and `volField` are per-vertex analytic fields (Float32Array or
// null), recomputed by the caller each substep.
function recompose(state, rimField, volField) {
  const { count: n, base, pos, dyn, disp, normals, mask } = state;
  for (let i = 0; i < n; i++) {
    const i3 = i * 3;
    const r = rimField ? rimField[i] : 0;
    const v = volField ? volField[i] : 0;
    pos[i3] = base[i3] + dyn[i3] + normals[i3] * (r + v);
    pos[i3 + 1] = base[i3 + 1] + dyn[i3 + 1] + normals[i3 + 1] * (r + v);
    pos[i3 + 2] = base[i3 + 2] + dyn[i3 + 2] + normals[i3 + 2] * (r + v);
    disp[i3] = pos[i3] - base[i3];
    disp[i3 + 1] = pos[i3 + 1] - base[i3 + 1];
    disp[i3 + 2] = pos[i3 + 2] - base[i3 + 2];
  }
}

// One fixed-dt Verlet substep. `tip` = fingertip world position (metres) or
// null when the finger is not engaged.
export function cheekTentSubstep(state, dt, tip) {
  const { params: p, count: n, base, dyn, dynPrev, normals, mask, edges } = state;
  const dampF = Math.max(0, Math.min(1, 1 - p.dampingRatio * 0.9));
  // push-in decays when the finger leaves (depth stiffness relaxes).
  for (let i = 0; i < n; i++) { state.pushIn[i] *= 0.9; state.contactW[i] *= 0.9; }

  // 1) Verlet spring-to-zero on the dynamic field + damping.
  //    Vaillant form (lane-10b §4b): p' = p + v; p_next = p' + (target - p') * k.
  //    The spring gain is a direct per-substep fraction (fixed dt = 1/120 s),
  //    NOT scaled by dt^2/m — that scaling makes the spring ~10^4x too weak
  //    to settle inside a second (verified by the self-test: settle gate).
  //    Depth physics (Naturalis): stiffness rises as the skin is pushed in —
  //    per-vertex spring gain scales with the push-in recorded last substep.
  //    Contact verts are KINEMATICALLY driven by the finger (the stick
  //    decision): the spring is switched off under the contact so it cannot
  //    fight the finger — the spring acts on the free cheek and the neighbour
  //    blur propagates the drag outward as the tent gradient.
  for (let i = 0; i < n; i++) {
    if (mask[i] <= 0) continue;
    const i3 = i * 3;
    const gain = p.stiffness * (1 + p.depthStiffness * state.pushIn[i])
      * (1 - 0.95 * state.contactW[i]);
    for (let a = 0; a < 3; a++) {
      const x = dyn[i3 + a];
      const v = (x - dynPrev[i3 + a]) * dampF;
      const g = -x * gain;
      dynPrev[i3 + a] = x;
      dyn[i3 + a] = x + v + g;
    }
  }

  // 2) Neighbour coupling on the dynamic field: each vertex relaxes toward
  //    the average dynamic displacement of its edge-neighbours (1 Jacobi
  //    blur iteration). This is what makes it flesh, not independent
  //    springs — tension propagates through the cheek instead of staying
  //    under the finger.
  for (let it = 0; it < p.neighbourBlur; it++) {
    const acc = new Float32Array(n * 3);
    const cnt = new Float32Array(n);
    for (const [a, b] of edges) {
      for (let c = 0; c < 3; c++) { acc[a * 3 + c] += dyn[b * 3 + c]; acc[b * 3 + c] += dyn[a * 3 + c]; }
      cnt[a]++; cnt[b]++;
    }
    for (let i = 0; i < n; i++) {
      if (mask[i] <= 0 || cnt[i] === 0) continue;
      const i3 = i * 3;
      const w = 0.5 * mask[i];
      for (let c = 0; c < 3; c++) {
        const mean = acc[i3 + c] / cnt[i];
        dyn[i3 + c] += (mean - dyn[i3 + c]) * w;
      }
    }
  }

  // 3) Contact (analytic fields, recomputed — never accumulated).
  //    Recompose with zero rim/vol first so contact sees the dynamic field.
  recompose(state, null, null);
  const rimField = new Float32Array(n);
  const volField = new Float32Array(n);
  if (tip) {
    const r = p.fingerRadiusMm / 1000;
    const { pos } = state;
    for (let i = 0; i < n; i++) {
      if (mask[i] <= 0) continue;
      const i3 = i * 3;
      const dx = pos[i3] - tip[0], dy = pos[i3 + 1] - tip[1], dz = pos[i3 + 2] - tip[2];
      const d = Math.hypot(dx, dy, dz);
      if (d >= r || d < 1e-9) { state.grabOn[i] = 0; continue; }
      const pen = r - d; // penetration depth (m)
      // GRAB (Naturalis-style): on first contact the skin is glued to the
      // finger at its contact offset; while grabbed, the vert is pulled
      // toward tip + offset at the `stick` rate per substep (soft positional
      // constraint — this is what lets the finger DRAG the skin 15 mm
      // instead of the spring balancing the stick at a fraction of a mm).
      if (!state.grabOn[i]) {
        state.grabOn[i] = 1;
        state.grab[i3] = dx; state.grab[i3 + 1] = dy; state.grab[i3 + 2] = dz;
      }
      const tx = tip[0] + state.grab[i3] - base[i3];
      const ty = tip[1] + state.grab[i3 + 1] - base[i3 + 1];
      const tz = tip[2] + state.grab[i3 + 2] - base[i3 + 2];
      const s = p.stick * mask[i];
      dyn[i3] += (tx - dyn[i3]) * s;
      dyn[i3 + 1] += (ty - dyn[i3 + 1]) * s;
      dyn[i3 + 2] += (tz - dyn[i3 + 2]) * s;
      // push-out (belt + braces): if the grab target still leaves the vert
      // inside the sphere, push it out along the contact normal.
      const nx = dx / d, ny = dy / d, nz = dz / d;
      const px = base[i3] + dyn[i3], py = base[i3 + 1] + dyn[i3 + 1], pz = base[i3 + 2] + dyn[i3 + 2];
      const ddx = px - tip[0], ddy = py - tip[1], ddz = pz - tip[2];
      const dd = Math.hypot(ddx, ddy, ddz);
      if (dd < r && dd > 1e-9) {
        const pen2 = r - dd;
        dyn[i3] += (ddx / dd) * pen2; dyn[i3 + 1] += (ddy / dd) * pen2; dyn[i3 + 2] += (ddz / dd) * pen2;
      }
      void nx; void ny; void nz;
      state.pushIn[i] = Math.max(state.pushIn[i], pen / r);
      state.contactW[i] = Math.max(state.contactW[i], pen / r);
    }
    // Raised rim ring around the contact (Squish-Organic-style rim,
    // lane-10b §4a step 4): a blurred inverse of the contact dent, as an
    // analytic field from the CURRENT contact geometry.
    recompose(state, null, null);
    const rimW = p.rimWidthMm / 1000;
    for (let i = 0; i < n; i++) {
      if (mask[i] <= 0) continue;
      const i3 = i * 3;
      const d = Math.hypot(state.pos[i3] - tip[0], state.pos[i3 + 1] - tip[1], state.pos[i3 + 2] - tip[2]);
      const band = Math.exp(-(((d - r) / rimW) ** 2));
      rimField[i] = band * p.rimAmp * r * mask[i];
    }
  }

  // 4) Volume compensation + mesh pressure (Naturalis): the cheek keeps its
  //    volume — subtract the mean normal displacement, then add an internal
  //    pressure bulge proportional to the remaining deficit so a grab cannot
  //    collapse the patch flat. Local distortion: fat spring rises as skin
  //    compresses — verts pushed IN get extra outward pressure.
  //    The compensation bulge lives in the FREE cheek, not under the finger:
  //    it is weighted by (1 - contactW), so it cannot cancel the contact dent.
  recompose(state, rimField, null);
  let meanN = 0, cntM = 0;
  for (let i = 0; i < n; i++) {
    if (mask[i] <= 0) continue;
    const i3 = i * 3;
    meanN += state.disp[i3] * normals[i3]
      + state.disp[i3 + 1] * normals[i3 + 1]
      + state.disp[i3 + 2] * normals[i3 + 2];
    cntM++;
  }
  if (cntM > 0) {
    meanN /= cntM;
    const pressure = -meanN * p.meshPressure; // resists volume loss
    let meanComp = 0;
    for (let i = 0; i < n; i++) {
      if (mask[i] <= 0) continue;
      const i3 = i * 3;
      meanComp += Math.max(0, -(state.disp[i3] * normals[i3]
        + state.disp[i3 + 1] * normals[i3 + 1]
        + state.disp[i3 + 2] * normals[i3 + 2]));
    }
    meanComp /= cntM;
    const volScalar = -meanN * p.volumeCompensation + pressure + p.localDistortion * meanComp;
    for (let i = 0; i < n; i++) {
      volField[i] = volScalar * mask[i] * (1 - state.contactW[i]);
    }
  }

  // 5) Clamp the dynamic field (never explodes on a bad frame), then final recompose.
  const maxD = p.maxDispMm / 1000;
  for (let i = 0; i < n; i++) {
    if (mask[i] <= 0) continue;
    const i3 = i * 3;
    for (let c = 0; c < 3; c++) {
      if (dyn[i3 + c] > maxD) dyn[i3 + c] = maxD;
      else if (dyn[i3 + c] < -maxD) dyn[i3 + c] = -maxD;
    }
  }
  recompose(state, rimField, volField);
}

// Per-frame driver: refresh the skinned goal, run fixed-dt substeps
// (Gaffer-style accumulator, max 4 substeps, drop time rather than spiral).
// Returns the displaced positions (same Float32Array as state.pos).
export function cheekTentStep(state, skinnedPositions, dtReal, tip) {
  const p = state.params;
  state.base.set(skinnedPositions);
  state.acc += Math.min(dtReal, 0.1);
  let steps = 0;
  while (state.acc >= p.fixedDt && steps < 4) {
    cheekTentSubstep(state, p.fixedDt, tip);
    state.acc -= p.fixedDt;
    steps++;
  }
  if (steps === 4) state.acc = 0; // drop time rather than spiral
  if (steps === 0) recompose(state, null, null); // no substep: still output base+dyn
  return state.pos;
}

// Fit spring/damping/rim parameters from FEBio pull curves.
// curves: [{ pullMm, patchDragMm, tentPeakMm }] — patch mean drag and tent
// peak (max vert displacement) at each prescribed finger drag.
// Fit: (a) stiffness scale so the Verlet steady-state patch drag matches the
// FEBio patch drag at full pull (linear response assumed in the 0-15 mm
// range — checked by the fit residual); (b) rim amp so tent peak minus
// patch drag matches FEBio; (c) damping ratio fixed at the lane-10b
// cheeks value (0.30) unless the curve's settle data says otherwise.
// Returns { params, fit: { residualMm, r2 } } — never silently exact.
export function fitVerletParams(curves, baseParams = {}) {
  const p = { ...CHEEK_TENT_DEFAULTS, ...baseParams };
  if (!curves || curves.length < 2) {
    return { params: p, fit: { residualMm: null, r2: null, note: 'no curves: defaults kept' } };
  }
  const full = curves[curves.length - 1];
  // steady-state gain: patch drag per mm of pull at full pull
  const gain = full.patchDragMm / Math.max(full.pullMm, 1e-9);
  // Verlet steady state for a zero-length spring under a prescribed
  // contact displacement is gain-limited by the neighbour blur + stick;
  // calibrate the spring gain so the simulated gain matches FEBio's.
  // Reference (lane-10b cheeks row): stiffness 0.70 <-> gain ~0.73.
  const refGain = 0.73;
  p.stiffness = Math.max(0.1, Math.min(1.5, 0.70 * (gain / refGain)));
  // rim: tent peak above the patch mean, as a fraction of the contact depth
  const rimExcess = Math.max(0, full.tentPeakMm - full.patchDragMm);
  p.rimAmp = Math.max(0, Math.min(1, rimExcess / Math.max(full.pullMm, 1e-9)));
  // residual: linear-fit error of patch drag vs pull across the curve
  let ssRes = 0, ssTot = 0;
  const mean = curves.reduce((s, c) => s + c.patchDragMm, 0) / curves.length;
  for (const c of curves) {
    const pred = gain * c.pullMm;
    ssRes += (c.patchDragMm - pred) ** 2;
    ssTot += (c.patchDragMm - mean) ** 2;
  }
  const r2 = ssTot > 0 ? 1 - ssRes / ssTot : null;
  const residualMm = Math.sqrt(ssRes / curves.length);
  return { params: p, fit: { residualMm, r2, gain, note: 'fitted from FEBio pull curves' } };
}

// Proof measurement: patch drag + tent peak in the SAME metric the hook
// lane's calibrate() uses — mean hf-X displacement of the patch set vs
// the un-displaced base, and max single-vert displacement. Callers pass
// the head-frame X axis (world vector) and the patch vertex indices.
export function measurePatchDrag(state, patchIndices, headX) {
  let sum = 0;
  let peak = 0;
  for (const i of patchIndices) {
    const i3 = i * 3;
    const d = [state.disp[i3], state.disp[i3 + 1], state.disp[i3 + 2]];
    sum += d[0] * headX[0] + d[1] * headX[1] + d[2] * headX[2];
    peak = Math.max(peak, Math.hypot(d[0], d[1], d[2]));
  }
  return {
    patchDragMm: (sum / Math.max(patchIndices.length, 1)) * 1000,
    tentPeakMm: peak * 1000,
  };
}
