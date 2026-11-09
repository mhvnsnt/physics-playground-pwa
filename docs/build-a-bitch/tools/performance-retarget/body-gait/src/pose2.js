// pose2.js — full-body retarget pose application for the waddle v2.
//
// Consumes solve.py's anim2.json (frames built from the tracked landmarks)
// and drives Adri's rig in STAGE space (= capture space: x right, y up,
// z toward the fixed camera; root rotation identity — her turn is in the
// solved bone frames, exactly as tracked). No per-channel gains anywhere:
//   pelvis/chest/head — orientation-delta retarget from tracked frames
//   arms              — aim solves from tracked joint directions
//   legs              — two-bone IK, pole = tracked knee, target = tracked
//                       ankle with plant-hold contact constraints
//   soft tissue       — tissue.js (Physics repo PR #12 port), offsets
//                       composed onto DEF-spine / DEF-thigh by the measured
//                       cheek weight shares, applied BEFORE the leg IK so
//                       the IK absorbs hip-pivot shift and feet stay planted
'use strict';
const M = require('./math3.js');
const { v3, vadd, vsub, vscale, vdot, vcross, vlen, vnorm, vlerp, qmul, qinv, qaxis, qrot, qFromUnitVectors, qslerp, mcompose, mmul, mpoint, minv, mdecompose } = M;
const { CheekSystem } = require('./tissue.js');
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
  'torso', 'spine_fk.003',
  'DEF-thigh.L', 'DEF-thigh.R', 'DEF-shin.L', 'DEF-shin.R', 'DEF-foot.L', 'DEF-foot.R',
  'DEF-upper_arm.L', 'DEF-upper_arm.R', 'DEF-forearm.L', 'DEF-forearm.R', 'DEF-hand.L', 'DEF-hand.R',
  ...FINGERS];

function createPose2(G, anim) {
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
  };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const segLen = {
    thighL: dist(restJoint.hipL, restJoint.kneeL), thighR: dist(restJoint.hipR, restJoint.kneeR),
    shinL: dist(restJoint.kneeL, restJoint.ankleL), shinR: dist(restJoint.kneeR, restJoint.ankleR),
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
  const cheeks = new CheekSystem(cheekLocal.L, cheekLocal.R, M);
  const wS = cheek.L.wS, wT = cheek.L.wT;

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
    // ---- soft tissue (Physics PR #12 port) ----
    const spineWP = getWP(bones['DEF-spine']);
    const spineWQ = getWQ(bones['DEF-spine']);
    const spineWM = worldMat(bones['DEF-spine']);
    const restTipL = mpoint(spineWM, cheekLocal.L);
    const restTipR = mpoint(spineWM, cheekLocal.R);
    const drive = {
      parentPos: spineWP, restL: restTipL, restR: restTipR,
      restDirWorldL: qrot(spineWQ, vnorm(cheekLocal.L)), restDirWorldR: qrot(spineWQ, vnorm(cheekLocal.R)),
    };
    cheeks.step(1 / 29.97, drive);
    const off = cheeks.offsets(drive);
    const spineOff = vscale(vadd(off.GL, off.GR), 0.5);
    const thighOff = {
      L: vscale(vsub(vadd(vscale(off.GL, wS), vscale(off.TL, wT)), vscale(spineOff, wS)), 1 / wT),
      R: vscale(vsub(vadd(vscale(off.GR, wS), vscale(off.TR, wT)), vscale(spineOff, wS)), 1 / wT),
    };
    setWP(bones['DEF-spine'], vadd(spineWP, spineOff));
    // surface offset per side (what the cheek skin actually receives)
    const surfL = vadd(vscale(spineOff, wS), vscale(thighOff.L, wT));
    const surfR = vadd(vscale(spineOff, wS), vscale(thighOff.R, wT));
    // ---- arms (aim solves from tracked directions) + hands ----
    for (const side of ['L', 'R']) {
      setWQ(bones['DEF-upper_arm.' + side], alignQuat('DEF-upper_arm.' + side, f['ua' + side]));
      setWQ(bones['DEF-forearm.' + side], alignQuat('DEF-forearm.' + side, f['fa' + side]));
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
      if (vdot(perp, perp) < 1e-6) perp = f.pelvis.F.slice();
      perp = vnorm(perp);
      const K = vadd(vadd(H, vscale(d, a)), vscale(perp, h));
      setWQ(bones['DEF-thigh.' + side], alignQuat('DEF-thigh.' + side, vsub(K, H)));
      setWQ(bones['DEF-shin.' + side], alignQuat('DEF-shin.' + side, vsub(A, K)));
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
      fk,
      ref: { wristL: f.refWristL, wristR: f.refWristR, kneeL: f.refKneeL, kneeR: f.refKneeR, ankL: f.refAnkL, ankR: f.refAnkR },
      vis: f.vis, plantL: f.plantL, plantR: f.plantR,
    };
    return cam;
  }
  function resimTo(k) { for (let i = 0; i < k; i++) poseFrame(i); }
  return { poseFrame, resimTo, log, segLen, cam };
}
module.exports = { createPose2 };
