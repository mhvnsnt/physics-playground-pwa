// Movement-lag experiment v2 — CORRECT API usage: setAnchor(bindToSim,
// headBind) ONCE, setHeadPose(pose) per frame (setAnchor resets to bind —
// calling it per frame, as the first version did, measures anchor placement,
// not dynamics; that run is discarded).
// Metric: per-tip azimuth change vs the tip's own bind azimuth, averaged
// (azimuth about the head axis; under R_y(theta) a rigidly-following tip's
// azimuth changes by -theta in three.js convention, so the drive signal is
// -yaw and the response ratio uses signed correlation).
// Drives: (1) slow sinusoid yaw 0.55 sin(2 pi t/120), 240f + 60f hold;
// (2) FAST TURN matching the stage choreography: yaw ramps 0 -> 0.55 over
// 20f, holds 20f, returns over 20f. Report per-drive: amplitude ratio,
// lag (frames, from signed cross-correlation), peak tip-vs-head deviation
// during the fast turn, post-turn oscillation decay.
// usage: node lag_experiment.mjs v1|v2
import { readFileSync, writeFileSync } from 'node:fs';
const WHICH = process.argv[2];
const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');
const colData = JSON.parse(readFileSync(CB + 'megami-collision.json', 'utf8'));
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));
let header, bin, Solver;
if (WHICH === 'v1') {
  ({ StrandHairSystem: Solver } = await import('/home/hatch/workspace/_collision-20261109/work-afro/hair-strands-afro.js'));
  header = JSON.parse(readFileSync(CB + 'megami-afro-strands.json', 'utf8'));
  const bb = readFileSync(CB + 'megami-afro-strands.bin');
  bin = bb.buffer.slice(bb.byteOffset, bb.byteOffset + bb.byteLength);
} else {
  ({ StrandHairSystem: Solver } = await import('/home/hatch/workspace/_afro-refit-20261110/scripts/hair-strands-v2.js'));
  const W = '/home/hatch/workspace/_afro-refit-20261110/work';
  header = JSON.parse(readFileSync(W + '/bake/megami-afro-v2-strands.json', 'utf8'));
  const bb = readFileSync(W + '/bake/megami-afro-v2-strands.bin');
  bin = bb.buffer.slice(bb.byteOffset, bb.byteOffset + bb.byteLength);
}
const HEAD = [0, 1.4802, -0.0025];
const IDENT = () => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };
const SPH = colData.spheres.map(s => ({ c: [HEAD[0] + s.offset[0], HEAD[1] + s.offset[1], HEAD[2] + s.offset[2]], r: s.radius + (s.margin || 0), friction: s.friction ?? 0.35 }));
function yawPose(yaw) {
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const m = new Float64Array(16);
  m[0] = c; m[1] = 0; m[2] = -s; m[4] = 0; m[5] = 1; m[6] = 0; m[8] = s; m[9] = 0; m[10] = c;
  m[12] = HEAD[0] - (c * HEAD[0] + s * HEAD[2]); m[13] = 0; m[14] = HEAD[2] - (-s * HEAD[0] + c * HEAD[2]); m[15] = 1;
  return m;
}
function makeSys() {
  const sys = new Solver(header, bin, { substeps: 3, iterations: 6, bendStiffness: 0.15, collision: true });
  sys.setAnchor(IDENT(), IDENT());
  sys.setCollision({ spheres: SPH, capsules: [], sdf: { body: sdf, fromWorld: IDENT(), toWorld: IDENT(), margin: 0, friction: 0.35 } });
  return sys;
}
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
function drive(sys, yawAt, frames) {
  const tips = [];
  for (let g = 0; g < sys.guides.length; g++) tips.push(sys.gStart[g] + sys.gCount[g] - 1);
  const pos0 = sys.particlePositions();
  const az0 = tips.map(i => Math.atan2(pos0[i * 3 + 2] - HEAD[2], pos0[i * 3] - HEAD[0]));
  const series = [];
  for (let t = 0; t < frames; t++) {
    const yaw = yawAt(t);
    sys.setHeadPose(yawPose(yaw));
    sys.step(1 / 60);
    const pos = sys.particlePositions();
    let sum = 0;
    for (let k = 0; k < tips.length; k++) {
      const i = tips[k];
      sum += wrap(Math.atan2(pos[i * 3 + 2] - HEAD[2], pos[i * 3] - HEAD[0]) - az0[k]);
    }
    series.push({ t, yaw: +yaw.toFixed(4), tipAzMean: +(sum / tips.length).toFixed(4) });
  }
  return series;
}
const rms = a => Math.sqrt(a.reduce((s, v) => s + v * v, 0) / a.length);
function corrAtLag(resp, drv, lag) {
  let num = 0, d1 = 0, d2 = 0;
  for (let i = 30; i < resp.length - 30; i++) {
    const a = resp[i], b = drv[i - lag];
    num += a * b; d1 += a * a; d2 += b * b;
  }
  return num / Math.sqrt(d1 * d2 || 1);
}
// --- drive 1: slow sinusoid
{
  const sys = makeSys();
  for (let f = 0; f < 200; f++) sys.step(1 / 60);
  const series = drive(sys, t => t < 240 ? 0.55 * Math.sin(2 * Math.PI * t / 120) : 0, 300);
  const cyc = series.slice(120, 240);
  const resp = cyc.map(r => r.tipAzMean), drv = cyc.map(r => -r.yaw);
  let bestLag = 0, bestCorr = -2;
  for (let lag = -30; lag <= 30; lag++) { const c = corrAtLag(resp, drv, lag); if (c > bestCorr) { bestCorr = c; bestLag = lag; } }
  const hold = series.slice(240);
  var slowResult = {
    amplitudeRatio: +(rms(resp) / rms(drv)).toFixed(3), bestLagFrames: bestLag, corr: +bestCorr.toFixed(3),
    atStop: hold[0].tipAzMean, peakAfterStop: +Math.max(...hold.map(r => Math.abs(r.tipAzMean))).toFixed(4),
    framesToSettle02: hold.findIndex(r => Math.abs(r.tipAzMean) < 0.02),
  };
  var slowSeries = series;
}
// --- drive 2: fast turn (stage-like): 20f ramp to 0.55, 20f hold, 20f back, 40f watch
{
  const sys = makeSys();
  for (let f = 0; f < 200; f++) sys.step(1 / 60);
  const yawAt = t => t < 20 ? 0.55 * t / 20 : t < 40 ? 0.55 : t < 60 ? 0.55 * (1 - (t - 40) / 20) : 0;
  const series = drive(sys, yawAt, 100);
  let peakDev = 0, peakDevT = 0;
  for (const r of series) { const dev = Math.abs(r.tipAzMean - (-r.yaw)); if (dev > peakDev) { peakDev = dev; peakDevT = r.t; } }
  const after = series.slice(60);
  var fastResult = {
    peakTipVsHeadDevRad: +peakDev.toFixed(4), atFrame: peakDevT,
    overshootAfterReturn: +Math.max(...after.map(r => Math.abs(r.tipAzMean))).toFixed(4),
    framesToSettle02AfterReturn: after.findIndex(r => Math.abs(r.tipAzMean) < 0.02),
    tipAzAtHoldEnd: series[39].tipAzMean, headAzAtHoldEnd: -0.55,
  };
  var fastSeries = series;
}
const result = { system: WHICH, slowSinusoid: slowResult, fastTurn: fastResult, slowSeries, fastSeries };
writeFileSync(`/home/hatch/workspace/_afro-refit-20261110/work/lag-${WHICH}.json`, JSON.stringify(result, null, 1));
console.log(WHICH, JSON.stringify({ slowSinusoid: slowResult, fastTurn: fastResult }));
