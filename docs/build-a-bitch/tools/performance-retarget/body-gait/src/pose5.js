// pose5.js — full-body retarget pose application, WADDLE V5.
// Solver lineage: pose3 == pose4 (diff-verified) — the analytic
// two-bone IK + frame-delta retarget that HELD the audited drive in
// v3. V4's breakage was upstream (fitted drive scalars), not here.
// V5 changes in THIS file are bug fixes + physics parameters only:
//  (a) LEG IK AIM BUG (v<=4): the shin was aimed at the UNCLAMPED
//      ankle target while the knee was solved for the reach-clamped
//      target — arms used the clamped point, legs did not. On
//      over-reach frames the shin direction disagreed with the knee
//      geometry (ankle miss + twist). Fixed: legs aim at Areach,
//      exactly like arms.
//  (b) POLE SINGULARITY GUARD: when a limb is near-straight the
//      two-bone bend height -> 0 and the pole-perpendicular is
//      numerically unstable frame-to-frame (knee/elbow side can
//      flip between frames = visible twist pop). Guard: below
//      2 cm bend height, reuse the previous frame's pole direction.
//  (c) CHEEK CARRIER SHARES PER SIDE: v<=4 measured both cheeks'
//      skin-weight shares but applied the LEFT side's shares to
//      both — the skinned R surface then cannot equal the R point
//      offset. Fixed: per-side shares (algebra exact per side).
//  (d) TISSUE: tissue5.js + tissue5.json — cheeks at the frozen
//      DERIVED envelope fit; breasts at PUBLISHED Cai 2018 constants
//      with MEASURED per-side masses (no fitted parameters).
//  (e) WARM-UP x2 passes: the Cai breast pair (zeta ~0.07) rings
//      for ~3 s; two pre-passes settle it before the render pass.
//
// Same solve input (anim2.json) and stage space as v2. Two systems
// change, both driven by the v3 diagnosis (see V3-REPORT.md):
//   arms        — v2 aimed each segment along the tracked DIRECTIONS,
//                 which embeds the track's own (L/R-inconsistent)
//                 segment proportions: wrist RMS missed by 26.0/10.8 cm.
//                 v3 uses target-based two-bone IK (the standard
//                 retarget): wrist target = the tracked wrist position,
//                 elbow pole = the tracked upper-arm direction, segment
//                 lengths = ADRI's. Wrist lands on target by
//                 construction except over-reach frames (reported).
//   soft tissue — v2's ported spring tips have no resonance and lag
//                 the driver by ~438 ms at 0.94 Hz (bode_v2.js). v3
//                 uses tissue3.js point masses: cheeks on the pelvis
//                 (DEF-spine) frame with (fn, zeta) FIT to the study
//                 spec, breasts on the chest (DEF-spine.003) frame
//                 anchored to the Cai 2018 constants, carried by her
//                 own lBreast/rBreast bones. Offsets compose onto
//                 DEF-spine / DEF-thigh by the measured cheek weight
//                 shares, applied BEFORE the leg IK (feet stay planted).
'use strict';
const M = require('./math3.js');
const { v3, vadd, vsub, vscale, vdot, vcross, vlen, vnorm, vlerp, qmul, qinv, qaxis, qrot, qFromUnitVectors, qslerp, mcompose, mmul, mpoint, minv, mdecompose } = M;
const { FatPair } = require('./tissue5.js');
const fs = require('fs'), path = require('path');
const T3 = JSON.parse(fs.readFileSync(path.join(__dirname, 'tissue5.json'), 'utf8'));
// Mass-model wiring (PR #158 consumer note): the breast carrier
// masses + Cai springs are READ from the character's mass-model
// record (biology-runtime/mass-models.json) via tissue_mass_model.js
// — the record is the single source; tissue5.json mirrors its values
// for the guards + cheek set (asserted equal by
// tissue5.massmodel.test.js). Throws loudly if the record is absent.
const MM = require('./tissue_mass_model.js');
const ADRI_MM = MM.loadMassModelRecord('adri');
const BREAST_MEAS = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'breast_measure.json'), 'utf8'));
const AX = [1, 0, 0], AY = [0, 1, 0], AZ = [0, 0, 1];
const clampN = (x, a, b) => Math.max(a, Math.min(b, x));

const FINGERS = [];
for (const side of ['L', 'R']) {
  for (const fg of ['f_index', 'f_middle', 'f_ring', 'f_pinky']) {
    for (const seg of ['01', '02', '03']) FINGERS.push(`DEF-${fg}.${seg}.${side}`);
  }
  for (const seg of ['01', '02', '03']) FINGERS.push(`DEF-thumb.${seg}.${side}`);
}
const DRIVEN = ['DEF-spine', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003', 'DEF-spine.004', 'DEF-spine.005', 'DEF-spine.006',
  'torso', 'spine_fk.003', 'lBreast', 'rBreast',
  'DEF-thigh.L', 'DEF-thigh.R', 'DEF-shin.L', 'DEF-shin.R', 'DEF-foot.L', 'DEF-foot.R',
  'DEF-upper_arm.L', 'DEF-upper_arm.R', 'DEF-forearm.L', 'DEF-forearm.R', 'DEF-hand.L', 'DEF-hand.R',
  ...FINGERS];

function createPose5(G, anim) {
  const bones = G.byName, wrap = G.wrap;
  const frames = anim.frames;

  const localMat = n => mcompose(n.p, n.q, n.s);
  function worldMat(n) {
    const chain = []; let c = n;
    while (c) { chain.push(c); c = c.parent; }
    let m = null;
    for (let i = chain.length - 1; i >= 0; i--) { const lm = localMat(chain[i]); m = m ? mmul(m, lm) : lm; }
    return m;
  }
  const getWP = n => { const m = worldMat(n); return [m[12], m[13], m[14]]; };
  const getWQ = n => mdecompose(worldMat(n)).q;
  function setWQ(n, qw) { const pq = qinv(getWQ(n.parent)); n.q = qmul(pq, qw); }
  function setWP(n, pw) { const inv = minv(worldMat(n.parent)); n.p = mpoint(inv, pw); }

  // ---- rest state ----
  const rest = {};
  for (const name of DRIVEN) {
    const b = bones[name];
    if (!b) throw new Error('missing bone ' + name);
    rest[name] = { p: b.p.slice(), q: b.q.slice(), wq: getWQ(b), wp: getWP(b) };
    rest[name].dirY = qrot(rest[name].wq, [0, 1, 0]);
  }
  const jp = n => getWP(bones[n]);
  const restJoint = {
    hipL: jp('DEF-thigh.L'), hipR: jp('DEF-thigh.R'),
    kneeL: jp('DEF-shin.L'), kneeR: jp('DEF-shin.R'),
    ankleL: jp('DEF-foot.L'), ankleR: jp('DEF-foot.R'),
    shL: jp('DEF-upper_arm.L'), shR: jp('DEF-upper_arm.R'),
    elbL: jp('DEF-forearm.L'), elbR: jp('DEF-forearm.R'),
    wrL: jp('DEF-hand.L'), wrR: jp('DEF-hand.R'),
  };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const segLen = {
    thighL: dist(restJoint.hipL, restJoint.kneeL), thighR: dist(restJoint.hipR, restJoint.kneeR),
    shinL: dist(restJoint.kneeL, restJoint.ankleL), shinR: dist(restJoint.kneeR, restJoint.ankleR),
    uaL: dist(restJoint.shL, restJoint.elbL), uaR: dist(restJoint.shR, restJoint.elbR),
    faL: dist(restJoint.elbL, restJoint.wrL), faR: dist(restJoint.elbR, restJoint.wrR),
  };
  // rest anatomical frames (from the skeleton's own geometry)
  function frameAxes(L, Uhint) {
    const Ln = vnorm(L);
    const F = vnorm(vcross(Ln, Uhint));
    const U = vcross(F, Ln);
    return { L: Ln, U, F };
  }
  const pelvisRest = frameAxes(vsub(restJoint.hipL, restJoint.hipR), AY);
  const chestRest = frameAxes(vsub(restJoint.shL, restJoint.shR), vsub(jp('DEF-spine.004'), jp('DEF-spine')));
  // head rest frame is ANATOMICAL (like pelvis/chest): left = +x at rest,
  // up from the neck->head joint direction. The delta rotates the head
  // region rigidly from this rest alignment to the tracked frame; the
  // driven bone (DEF-spine.006) follows regardless of its local axes.
  const headRest = frameAxes(AX, vsub(jp('DEF-spine.007'), jp('DEF-spine.006')));
  console.log('head rest frame: L', headRest.L.map(v => v.toFixed(2)).join(' '),
    '| U', headRest.U.map(v => v.toFixed(2)).join(' '), '| F', headRest.F.map(v => v.toFixed(2)).join(' '));
  function frameQuat(fr) {
    // basis matrix with columns L, U, F (column-major, like math3/GLB)
    const m = [fr.L[0], fr.L[1], fr.L[2], 0, fr.U[0], fr.U[1], fr.U[2], 0, fr.F[0], fr.F[1], fr.F[2], 0, 0, 0, 0, 1];
    return mdecompose(m).q;
  }
  function deltaQuat(target, restFr) {
    return qmul(frameQuat(target), qinv(frameQuat(restFr)));
  }
  // foot aim axis: whichever local axis of DEF-foot points at the toe at rest
  const footAxis = {};
  for (const side of ['L', 'R']) {
    const toeDir = vnorm(vsub(jp('DEF-toe.' + side), jp('DEF-foot.' + side)));
    const wq = rest['DEF-foot.' + side].wq;
    const axes = { x: qrot(wq, AX), y: qrot(wq, AY), z: qrot(wq, AZ) };
    let best = 'y', bd = -2;
    for (const k of ['x', 'y', 'z']) { const d = vdot(axes[k], toeDir); if (d > bd) { bd = d; best = k; } }
    footAxis[side] = { axis: best === 'x' ? AX : best === 'y' ? AY : AZ, restDir: axes[best] };
    console.log(`foot ${side}: aim axis ${best} (rest dir dot toe dir ${bd.toFixed(3)})`);
  }

  // ---- cheek centroids + weight shares (measured from this GLB) ----
  function cheekMeasure() {
    const jIdx = {};
    G.joints.forEach((j, i) => { jIdx[j.name] = i; });
    const spineI = jIdx['DEF-spine'];
    const hipC = rest['DEF-spine'].wp;
    const out = {};
    for (const side of ['L', 'R']) {
      const thI = jIdx['DEF-thigh.' + side], twI = jIdx['DEF-thigh.' + side + '.001'];
      let sw = 0, cx = 0, cy = 0, cz = 0, wS = 0, wT = 0;
      for (const pr of G.prims) {
        for (let v = 0; v < pr.pos.length / 3; v++) {
          const x = pr.pos[v * 3], y = pr.pos[v * 3 + 1], z = pr.pos[v * 3 + 2];
          if (Math.abs(y - hipC[1]) > 0.16 || z > hipC[2] - 0.02) continue;
          if (side === 'L' ? x < 0.01 : x > -0.01) continue;
          let ws = 0, wt = 0;
          for (let k = 0; k < 4; k++) {
            const j = pr.joints[v * 4 + k], w = pr.wgt[v * 4 + k];
            if (j === spineI) ws += w; else if (j === thI || j === twI) wt += w;
          }
          if (ws + wt < 0.35) continue;
          const wsum = ws + wt;
          sw += wsum; cx += x * wsum; cy += y * wsum; cz += z * wsum; wS += ws; wT += wt;
        }
      }
      out[side] = { centroid: [cx / sw, cy / sw, cz / sw], wS: wS / (wS + wT), wT: wT / (wS + wT) };
    }
    return out;
  }
  const cheek = cheekMeasure();
  console.log('cheek shares:', JSON.stringify(cheek, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v));
  // cheek rest-local in DEF-spine local space
  const spineInv = minv(worldMat(bones['DEF-spine']));
  const cheekLocal = {
    L: mpoint(spineInv, cheek.L.centroid), R: mpoint(spineInv, cheek.R.centroid),
  };
  const wS = { L: cheek.L.wS, R: cheek.R.wS }, wT = { L: cheek.L.wT, R: cheek.R.wT };

  // ---- tissue: point-mass FatPairs (tissue3.js engine + tissue4.json) ----
  // V4 WARM-UP: see warmUp() below — the pairs are pre-simulated over
  // one full pass of the clip before the render pass, so frame 0 starts
  // from the clip's own dynamic state instead of the rest pose. Without
  // it the first ~1.5 s carry a start-up transient (the breast point's
  // sag accumulator m g / k = 6.7 cm at the v4 constants rings to
  // +16 cm before settling — measured in the pre-fix solve_log4).
  function frameOf(node) {
    const m = worldMat(node);
    return {
      origin: [m[12], m[13], m[14]],
      basis: [0, 1, 2].map(c => vnorm([m[c * 4], m[c * 4 + 1], m[c * 4 + 2]])),
    };
  }
  const liftLocal = (boneName) => qrot(qinv(rest[boneName].wq), [0, 1, 0]); // body-up in anchor-local coords
  const cheekPair = new FatPair(cheekLocal.L, cheekLocal.R, {
    m: T3.cheek.m_kg_per_side, k: T3.cheek.k_N_m, c: T3.cheek.c_Ns_m,
    gravityScale: T3.cheek.gravityScale, maxOffset: T3.cheek.maxOffset_m,
  }, M, liftLocal('DEF-spine'));
  const breastParams = (s) => {
    const out = MM.breastPairParams(ADRI_MM, s, {
      gravityScale: T3.breast.gravityScale, maxOffset_m: T3.breast.maxOffset_m,
      contactGap_m: T3.breast.contactGap_m, contactAxisLocal: T3.breast.contactAxisLocal,
      sagCap_m: T3.breast.sagCap_m,
    });
    if (out.carriers_absent) throw new Error(`pose5: Adri mass-model record lost its breast ${s} carrier (${out.note})`);
    return out.params;
  };
  const breastLocal = {
    L: BREAST_MEAS.L.centroidSpine003Local, R: BREAST_MEAS.R.centroidSpine003Local,
  };
  const breastPair = new FatPair(breastLocal.L, breastLocal.R,
    { L: breastParams('L'), R: breastParams('R') }, M, liftLocal('DEF-spine.003'));
  const BREAST_SHARE = T3.breast.carrierShare;
  console.log('tissue5: cheek frozen DERIVED envelope fit; breast Cai 2018 PUBLISHED at MEASURED per-side masses, share', BREAST_SHARE);

  // ---- hands: rigid rest offset from forearm (v1 pattern) + finger curl ----
  // Finger curl is MEASURED per frame from the tracked wrist->tip distances
  // (solve.py tipDist): extended finger = long distance, fist = short. The
  // scalar range per channel is the clip's own p10..p90 (data-derived).
  // Middle/ring follow the pinky channel (no tips tracked for them).
  // Flexion axis per finger base is found empirically at init: the local
  // axis+sign whose rotation most shortens wrist->tip distance at rest.
  const handOff = {};
  for (const side of ['L', 'R']) {
    handOff[side] = qmul(qinv(rest['DEF-forearm.' + side].wq), rest['DEF-hand.' + side].wq);
  }
  const curlStats = {};
  for (const ch of ['idxL', 'pkyL', 'thbL', 'idxR', 'pkyR', 'thbR']) {
    const vals = frames.map(f => f.tipDist[ch]).sort((a, b) => a - b);
    curlStats[ch] = { lo: vals[Math.floor(0.10 * vals.length)], hi: vals[Math.floor(0.90 * vals.length)] };
  }
  console.log('curl channel ranges (m):', JSON.stringify(curlStats, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v));
  const curlOf = (ch, d) => {
    const s = curlStats[ch];
    return clampN((s.hi - d) / Math.max(s.hi - s.lo, 1e-6), 0, 1);
  };
  const fingerAxis = {}; // base bone name -> {axis:[x,y,z] local, }
  {
    // tip joint per finger chain (world pos at rest) + wrist pos
    for (const side of ['L', 'R']) {
      const wristP = rest['DEF-hand.' + side].wp;
      for (const fg of ['f_index', 'f_middle', 'f_ring', 'f_pinky', 'thumb']) {
        const base = `DEF-${fg}.01.${side}`, tipB = `DEF-${fg}.03.${side}`;
        if (!bones[base] || !bones[tipB]) continue;
        const tipP = rest[tipB].wp;
        const d0 = dist(wristP, tipP);
        let best = null;
        for (const ax of [AX, AY, AZ]) {
          for (const sgn of [1, -1]) {
            // rotate the base bone's world quat by 0.6 rad about the world
            // image of this local axis; measure tip travel toward wrist
            const wax = qrot(rest[base].wq, ax);
            const qw = qmul(qaxis(wax, 0.6 * sgn), rest[base].wq);
            // tip offset from base origin rotates with the bone
            const off = qrot(qmul(qw, qinv(rest[base].wq)), vsub(tipP, rest[base].wp));
            const newTip = vadd(rest[base].wp, off);
            const d1 = dist(wristP, newTip);
            if (!best || d1 < best.d1) best = { axis: ax, sgn, d1 };
          }
        }
        fingerAxis[base] = best;
      }
    }
    console.log('finger flexion axes found for', Object.keys(fingerAxis).length, 'chains');
  }
  const FLEX_DIST = [0.42, 0.36, 0.22], FLEX_TOTAL = 2.6, THUMB_TOTAL = 2.2;
  function applyCurl(side, fg, curl, total) {
    const info = fingerAxis[`DEF-${fg}.01.${side}`];
    if (!info || curl <= 0.001) return;
    for (let s = 0; s < 3; s++) {
      const b = bones[`DEF-${fg}.0${s + 1}.${side}`];
      if (!b) continue;
      const ang = curl * total * FLEX_DIST[s] * info.sgn;
      b.q = qmul(rest[`DEF-${fg}.0${s + 1}.${side}`].q, qaxis(info.axis, ang));
    }
  }

  const prevPerp = {}; // pole-direction continuity (fix b)
  function polePerp(key, perpRaw, bendH, fallback) {
    let perp = perpRaw;
    if (vdot(perp, perp) < 1e-6) perp = fallback.slice();
    perp = vnorm(perp);
    if (bendH < 0.02 && prevPerp[key]) perp = prevPerp[key];
    prevPerp[key] = perp;
    return perp;
  }
  function resetDriven() {
    for (const n of DRIVEN) { const b = bones[n]; b.p = rest[n].p.slice(); b.q = rest[n].q.slice(); }
  }
  function alignQuat(name, targetDir) {
    const qa = qFromUnitVectors(rest[name].dirY, vnorm(targetDir));
    return qmul(qa, rest[name].wq);
  }
  const log = [];
  // FIXED camera, framing-matched to the reel (see render2.js notes):
  // level camera, subject nose->ankle span = 0.349 of frame height,
  // hip line at 0.586 of frame height (source measurements, frontal window).
  // camera x offset +0.10: the reel's median hip screen position is 0.460
  // of frame width (measured), not 0.500 — she lives slightly left of
  // centre in her own framing.
  const cam = { pos: [0.10, 1.359, 6.22], tgt: [0.10, 1.359, 0] };

  function poseFrame(i) {
    const f = frames[i];
    resetDriven();
    wrap.p = f.root.slice();
    wrap.q = [0, 0, 0, 1];
    // ---- torso frames (orientation-delta retarget) ----
    const dP = deltaQuat(f.pelvis, pelvisRest);
    const dC = deltaQuat(f.chest, chestRest);
    const dH = deltaQuat(f.head, headRest);
    setWQ(bones['DEF-spine'], qmul(dP, rest['DEF-spine'].wq));
    setWQ(bones['torso'], qmul(dP, rest['torso'].wq));
    setWQ(bones['DEF-spine.001'], qmul(qslerp(dP, dC, 0.30), rest['DEF-spine.001'].wq));
    setWQ(bones['DEF-spine.002'], qmul(qslerp(dP, dC, 0.60), rest['DEF-spine.002'].wq));
    setWQ(bones['DEF-spine.003'], qmul(qslerp(dP, dC, 0.85), rest['DEF-spine.003'].wq));
    setWQ(bones['DEF-spine.004'], qmul(dC, rest['DEF-spine.004'].wq));
    setWQ(bones['spine_fk.003'], qmul(dC, rest['spine_fk.003'].wq));
    setWQ(bones['DEF-spine.005'], qmul(qslerp(dC, dH, 0.5), rest['DEF-spine.005'].wq));
    setWQ(bones['DEF-spine.006'], qmul(dH, rest['DEF-spine.006'].wq));
    // ---- soft tissue v3: point-mass FatPairs ----
    const spineWP = getWP(bones['DEF-spine']);
    const cheekOff = cheekPair.step(1 / 29.97, frameOf(bones['DEF-spine']), null);
    // compose onto bones by the measured shares (same algebra as v2:
    // surface offset per side == the cheek point's offset exactly)
    const spineOff = vscale(vadd(cheekOff.L, cheekOff.R), 0.5);
    const thighOff = {
      L: vscale(vsub(cheekOff.L, vscale(spineOff, wS.L)), 1 / wT.L),
      R: vscale(vsub(cheekOff.R, vscale(spineOff, wS.R)), 1 / wT.R),
    };
    setWP(bones['DEF-spine'], vadd(spineWP, spineOff));
    const surfL = cheekOff.L, surfR = cheekOff.R;
    // breasts: chest-anchored pair, carried by her own breast bones
    const chestFrame = frameOf(bones['DEF-spine.003']);
    const brOff = breastPair.step(1 / 29.97, chestFrame, null);
    const brRestW = {
      L: breastPair.toWorld(chestFrame, breastLocal.L),
      R: breastPair.toWorld(chestFrame, breastLocal.R),
    };
    setWP(bones['lBreast'], vadd(getWP(bones['lBreast']), brOff.L));
    setWP(bones['rBreast'], vadd(getWP(bones['rBreast']), brOff.R));
    // ---- arms: two-bone IK to the tracked wrist target (v3) ----
    // Pole = the position the tracked upper-arm DIRECTION implies for
    // the elbow at Adri's own upper-arm length — the track still
    // chooses the elbow plane; the lengths are hers.
    for (const side of ['L', 'R']) {
      const H = getWP(bones['DEF-upper_arm.' + side]);
      const A = f['refWrist' + side];
      const L1 = segLen['ua' + side], L2 = segLen['fa' + side];
      let d = vsub(A, H);
      const dlen = Math.min(vlen(d), (L1 + L2) * 0.999);
      d = vnorm(d);
      const a = (L1 * L1 - L2 * L2 + dlen * dlen) / (2 * dlen);
      const hh = Math.sqrt(Math.max(L1 * L1 - a * a, 0));
      const Kdir = vadd(H, vscale(f['ua' + side], L1));
      let perp = vsub(vsub(Kdir, H), vscale(d, vdot(vsub(Kdir, H), d)));
      perp = polePerp('arm' + side, perp, hh, f.pelvis.F);
      const K = vadd(vadd(H, vscale(d, a)), vscale(perp, hh));
      const Areach = vadd(H, vscale(d, dlen));
      setWQ(bones['DEF-upper_arm.' + side], alignQuat('DEF-upper_arm.' + side, vsub(K, H)));
      setWQ(bones['DEF-forearm.' + side], alignQuat('DEF-forearm.' + side, vsub(Areach, K)));
      const fq = getWQ(bones['DEF-forearm.' + side]);
      setWQ(bones['DEF-hand.' + side], qmul(fq, handOff[side]));
      const td = f.tipDist;
      applyCurl(side, 'f_index', curlOf('idx' + side, td['idx' + side]), FLEX_TOTAL);
      applyCurl(side, 'f_middle', curlOf('pky' + side, td['pky' + side]), FLEX_TOTAL);
      applyCurl(side, 'f_ring', curlOf('pky' + side, td['pky' + side]), FLEX_TOTAL);
      applyCurl(side, 'f_pinky', curlOf('pky' + side, td['pky' + side]), FLEX_TOTAL);
      applyCurl(side, 'thumb', curlOf('thb' + side, td['thb' + side]), THUMB_TOTAL);
    }
    // ---- legs (IK with tracked-knee pole; tissue offsets first) ----
    const fk = {};
    for (const side of ['L', 'R']) {
      const thB = bones['DEF-thigh.' + side];
      setWP(thB, vadd(getWP(thB), thighOff[side]));
      const H = getWP(thB);
      const A = f['ank' + side];
      const Kref = f['knee' + side];
      const L1 = segLen['thigh' + side], L2 = segLen['shin' + side];
      let d = vsub(A, H);
      let dlen = Math.min(vlen(d), (L1 + L2) * 0.999);
      d = vnorm(d);
      const a = (L1 * L1 - L2 * L2 + dlen * dlen) / (2 * dlen);
      const h = Math.sqrt(Math.max(L1 * L1 - a * a, 0));
      let perp = vsub(vsub(Kref, H), vscale(d, vdot(vsub(Kref, H), d)));
      perp = polePerp('leg' + side, perp, h, f.pelvis.F);
      const K = vadd(vadd(H, vscale(d, a)), vscale(perp, h));
      const Areach = vadd(H, vscale(d, dlen));
      setWQ(bones['DEF-thigh.' + side], alignQuat('DEF-thigh.' + side, vsub(K, H)));
      setWQ(bones['DEF-shin.' + side], alignQuat('DEF-shin.' + side, vsub(Areach, K)));
      // foot: planted -> flat along pelvis facing; swing -> tracked toe dir
      let footDir;
      if (f['plant' + side]) {
        footDir = vnorm([f.pelvis.F[0], 0, f.pelvis.F[2]]);
      } else {
        footDir = f['toeDir' + side];
      }
      const fa2 = footAxis[side];
      const qa = qFromUnitVectors(fa2.restDir, vnorm(footDir));
      setWQ(bones['DEF-foot.' + side], qmul(qa, rest['DEF-foot.' + side].wq));
      fk[side] = {
        wrist: getWP(bones['DEF-hand.' + side]),
        knee: getWP(bones['DEF-shin.' + side]),
        ankle: getWP(bones['DEF-foot.' + side]),
      };
    }
    const Lv = f.pelvis.L;
    log[i] = {
      rootX: +f.root[0].toFixed(4), rootY: +f.root[1].toFixed(4),
      surfLatL: +vdot(surfL, Lv).toFixed(4), surfLatR: +vdot(surfR, Lv).toFixed(4),
      surfDiffY: +(surfL[1] - surfR[1]).toFixed(4),
      surfLat: +vdot(vscale(vadd(surfL, surfR), 0.5), Lv).toFixed(4),
      surfVertL: +surfL[1].toFixed(4), surfVertR: +surfR[1].toFixed(4),
      surfFwdL: +vdot(surfL, f.pelvis.F).toFixed(4), surfFwdR: +vdot(surfR, f.pelvis.F).toFixed(4),
      breastOffYL: +brOff.L[1].toFixed(4), breastOffYR: +brOff.R[1].toFixed(4),
      breastSurfYL: +(brRestW.L[1] + BREAST_SHARE * brOff.L[1]).toFixed(4),
      breastSurfYR: +(brRestW.R[1] + BREAST_SHARE * brOff.R[1]).toFixed(4),
      fk,
      ref: { wristL: f.refWristL, wristR: f.refWristR, kneeL: f.refKneeL, kneeR: f.refKneeR, ankL: f.refAnkL, ankR: f.refAnkR },
      vis: f.vis, plantL: f.plantL, plantR: f.plantR,
    };
    return cam;
  }
  function resimTo(k) { for (let i = 0; i < k; i++) poseFrame(i); }
  /** Pre-simulate one full pass so the render pass starts from the
   *  clip's dynamic state. poseFrame's only persistent state is the
   *  two FatPairs (log[] is overwritten per index), so a pre-pass is
   *  exactly a warm-up; the caller renders 0..N-1 right after. */
  function warmUp() { for (let p = 0; p < 2; p++) for (let i = 0; i < frames.length; i++) poseFrame(i); }
  return { poseFrame, resimTo, warmUp, log, segLen, cam };
}
module.exports = { createPose5 };
