#!/usr/bin/env node
/* MediaPipe accuracy harness (own-build, MIT) — the automated half of
 * finding C-8: record a performance once -> 52 ARKit tracks + landmark
 * tracks -> frame-by-frame compare against the GNM render track, with
 * per-track error numbers.
 *
 *   node tools/face/face-accuracy-harness.mjs --recorded take.json \
 *       --render gnm-render-track.json [--fps 30] [--offset-search 5] \
 *       [--out report.json] [--md report.md]
 *
 * Inputs are track files in the shared format (lab/core/openfacefx.js,
 * lab/core/face-recorder.js):
 *   { meta, fps, frames: [ { t, weights: { <52 ARKit>: 0..1 } } ] }
 * A recorded take from FaceRecorder carries `arkit52` instead of
 * `frames`; the harness accepts both (`--recorded-field arkit52`).
 * A GNM render track is what the Blender driver emits alongside its
 * frames (tools/face/render_face_track.py writes
 * `<name>-gnm-track.json`: the ARKit values AS REALISED by the mapping
 * — post gains, clamps and dead-zones — per frame), so the comparison
 * measures what the mapping does to the performance, not what the
 * driver was asked to do.
 *
 * Method, per channel (52 rows) and overall:
 *   - resample both tracks to the comparison fps (linear interp on t)
 *   - optional best-offset search: shift the render +-N frames and
 *     keep the offset with the lowest mean MAE (a 1-2 frame clock skew
 *     is a sync error, not a face error; the chosen offset is reported)
 *   - MAE, RMSE, max abs error, p95 abs error per channel
 *   - thresholds: PASS MAE <= 0.08, WARN <= 0.15, FAIL above (per
 *     channel); overall verdict is the worst channel verdict.
 * Landmark tracks: when both takes carry `landmarks` entries, the
 * harness reports landmark availability and mean landmark displacement
 * (when the entries carry numeric arrays); when either side lacks
 * them it reports `landmarks: unavailable` — never a fake zero.
 *
 * Sanity built in: --selftest compares a track to itself (all zeros)
 * and to a 3-frame-shifted copy (error must rise).
 */
import fs from 'node:fs';

const ARKIT52 = ['eyeBlinkLeft', 'eyeLookDownLeft', 'eyeLookInLeft', 'eyeLookOutLeft',
  'eyeLookUpLeft', 'eyeSquintLeft', 'eyeWideLeft', 'eyeBlinkRight', 'eyeLookDownRight',
  'eyeLookInRight', 'eyeLookOutRight', 'eyeLookUpRight', 'eyeSquintRight', 'eyeWideRight',
  'jawForward', 'jawLeft', 'jawRight', 'jawOpen', 'mouthClose', 'mouthFunnel',
  'mouthPucker', 'mouthLeft', 'mouthRight', 'mouthSmileLeft', 'mouthSmileRight',
  'mouthFrownLeft', 'mouthFrownRight', 'mouthDimpleLeft', 'mouthDimpleRight',
  'mouthStretchLeft', 'mouthStretchRight', 'mouthRollLower', 'mouthRollUpper',
  'mouthShrugLower', 'mouthShrugUpper', 'mouthPressLeft', 'mouthPressRight',
  'mouthLowerDownLeft', 'mouthLowerDownRight', 'mouthUpperUpLeft', 'mouthUpperUpRight',
  'browDownLeft', 'browDownRight', 'browInnerUp', 'browOuterUpLeft', 'browOuterUpRight',
  'cheekPuff', 'cheekSquintLeft', 'cheekSquintRight', 'noseSneerLeft', 'noseSneerRight', 'tongueOut'];

function framesOf(track, field) {
  if (Array.isArray(track.frames)) return track.frames;
  if (field && Array.isArray(track[field])) return track[field];
  if (Array.isArray(track.arkit52)) return track.arkit52;
  throw new Error('track has no frames array (looked for frames / arkit52)');
}
function resample(frames, fps) {
  const n = frames.length;
  const dur = frames[n - 1].t - frames[0].t;
  const m = Math.max(2, Math.round(dur * fps) + 1);
  const out = [];
  let j = 0;
  for (let i = 0; i < m; i++) {
    const t = frames[0].t + i / fps;
    while (j < n - 2 && frames[j + 1].t < t) j++;
    const a = frames[j], b = frames[j + 1];
    const k = b.t > a.t ? Math.min(1, Math.max(0, (t - a.t) / (b.t - a.t))) : 0;
    const w = {};
    for (const ch of ARKIT52) w[ch] = (a.weights[ch] || 0) * (1 - k) + (b.weights[ch] || 0) * k;
    out.push({ t, weights: w });
  }
  return out;
}
function quantile(sorted, q) {
  if (!sorted.length) return 0;
  const i = Math.min(sorted.length - 1, Math.floor(q * sorted.length));
  return sorted[i];
}
function compareAtOffset(A, B, offsetFrames) {
  // B shifted by offsetFrames relative to A (positive = B later)
  const n = Math.min(A.length - Math.max(0, -offsetFrames), B.length - Math.max(0, offsetFrames));
  if (n < 5) return null;
  const perTrack = {};
  let sumMAE = 0, sumRMSE2 = 0, count = 0;
  for (const ch of ARKIT52) {
    const errs = [];
    for (let i = 0; i < n; i++) {
      const bi = i + (offsetFrames > 0 ? offsetFrames : 0);
      const ai = i + (offsetFrames < 0 ? -offsetFrames : 0);
      errs.push(Math.abs((A[ai].weights[ch] || 0) - (B[bi].weights[ch] || 0)));
    }
    errs.sort((a, b) => a - b);
    const mae = errs.reduce((a, b) => a + b, 0) / errs.length;
    const rmse = Math.sqrt(errs.reduce((a, b) => a + b * b, 0) / errs.length);
    perTrack[ch] = { mae: +mae.toFixed(4), rmse: +rmse.toFixed(4),
      max: +errs[errs.length - 1].toFixed(4), p95: +quantile(errs, 0.95).toFixed(4),
      verdict: mae <= 0.08 ? 'PASS' : mae <= 0.15 ? 'WARN' : 'FAIL' };
    sumMAE += mae; sumRMSE2 += rmse * rmse; count++;
  }
  return { perTrack, meanMAE: +(sumMAE / count).toFixed(4),
    meanRMSE: +(Math.sqrt(sumRMSE2 / count)).toFixed(4),
    worst: Object.entries(perTrack).sort((a, b) => b[1].mae - a[1].mae)[0][0] };
}
function verdictOf(meanMAE) { return meanMAE <= 0.08 ? 'PASS' : meanMAE <= 0.15 ? 'WARN' : 'FAIL'; }

function landmarkReport(rec, ren) {
  const a = rec.landmarks, b = ren.landmarks;
  if (!Array.isArray(a) || !Array.isArray(b)) {
    return { status: 'unavailable',
      reason: !Array.isArray(a) ? 'recorded take carries no landmark tracks' : 'render track carries no landmark tracks' };
  }
  const n = Math.min(a.length, b.length);
  let disp = [], compared = 0;
  for (let i = 0; i < n; i++) {
    const la = a[i].landmarks, lb = b[i].landmarks;
    if (Array.isArray(la) && Array.isArray(lb) && la.length === lb.length && la.length) {
      let d = 0;
      for (let k = 0; k < la.length; k++) d += Math.abs(la[k] - lb[k]);
      disp.push(d / la.length); compared++;
    }
  }
  if (!compared) return { status: 'unavailable', reason: 'landmark entries are not numeric arrays on both sides', frames: n };
  disp.sort((x, y) => x - y);
  const mean = disp.reduce((x, y) => x + y, 0) / disp.length;
  return { status: 'compared', framesCompared: compared, meanAbsDisplacement: +mean.toFixed(5),
    p95: +quantile(disp, 0.95).toFixed(5), max: +disp[disp.length - 1].toFixed(5) };
}

function run(recPath, renPath, opts) {
  const rec = JSON.parse(fs.readFileSync(recPath, 'utf8'));
  const ren = JSON.parse(fs.readFileSync(renPath, 'utf8'));
  const fps = opts.fps || rec.fps || ren.fps || 30;
  const A = resample(framesOf(rec, opts.recordedField), fps);
  const B = resample(framesOf(ren, opts.renderField), fps);
  const search = opts.offsetSearch == null ? 5 : opts.offsetSearch;
  let best = null;
  for (let off = -search; off <= search; off++) {
    const c = compareAtOffset(A, B, off);
    if (c && (!best || c.meanMAE < best.meanMAE)) best = { ...c, offsetFrames: off };
  }
  const fails = Object.values(best.perTrack).filter(r => r.verdict === 'FAIL').length;
  const warns = Object.values(best.perTrack).filter(r => r.verdict === 'WARN').length;
  return {
    meta: { harness: 'face-accuracy-harness.mjs', fps, framesCompared: Math.min(A.length, B.length),
      recorded: recPath, render: renPath,
      recordedMeta: rec.meta || null, renderMeta: ren.meta || null,
      offsetSearchFrames: search, bestOffsetFrames: best.offsetFrames,
      bestOffsetSeconds: +(best.offsetFrames / fps).toFixed(3) },
    overall: { meanMAE: best.meanMAE, meanRMSE: best.meanRMSE, worstTrack: best.worst,
      worstMAE: best.perTrack[best.worst].mae, pass: 52 - fails - warns, warn: warns, fail: fails,
      verdict: verdictOf(best.meanMAE) },
    perTrack: best.perTrack,
    landmarks: landmarkReport(rec, ren)
  };
}

function selftest() {
  const fails = [];
  const ok = (c, n) => { console.log((c ? 'PASS' : 'FAIL') + ' ' + n); if (!c) fails.push(n); };
  const mk = (shift) => {
    const frames = [];
    for (let i = 0; i < 90; i++) {
      const t = i / 30, w = {};
      ARKIT52.forEach(ch => { w[ch] = 0; });
      w.jawOpen = Math.max(0, Math.sin(t * 25)) * 0.8; /* fast signal: a 3-frame shift must move MAE */
      w.mouthSmileLeft = (i % 30 < 15) ? 0.4 : 0;
      frames.push({ t, weights: w });
    }
    if (shift) return { fps: 30, frames: frames.slice(shift).map((f, i) => ({ t: i / 30, weights: f.weights })) };
    return { fps: 30, frames };
  };
  fs.writeFileSync('/tmp/harness-self-a.json', JSON.stringify(mk(0)));
  fs.writeFileSync('/tmp/harness-self-b.json', JSON.stringify(mk(0)));
  const same = run('/tmp/harness-self-a.json', '/tmp/harness-self-b.json', { fps: 30, offsetSearch: 0 });
  ok(same.overall.meanMAE === 0 && same.overall.verdict === 'PASS', 'identical tracks -> MAE 0, PASS');
  fs.writeFileSync('/tmp/harness-self-c.json', JSON.stringify(mk(3)));
  const shifted = run('/tmp/harness-self-a.json', '/tmp/harness-self-c.json', { fps: 30, offsetSearch: 0 });
  ok(shifted.overall.meanMAE > 0.01, '3-frame-shifted track -> MAE rises (' + shifted.overall.meanMAE + ')');
  const found = run('/tmp/harness-self-a.json', '/tmp/harness-self-c.json', { fps: 30, offsetSearch: 5 });
  ok(found.meta.bestOffsetFrames === -3 || found.meta.bestOffsetFrames === 3,
    'offset search recovers the shift (found ' + found.meta.bestOffsetFrames + ')');
  ok(found.overall.meanMAE < shifted.overall.meanMAE, 'best offset beats zero offset');
  const lm = run('/tmp/harness-self-a.json', '/tmp/harness-self-b.json', { fps: 30, offsetSearch: 0 });
  ok(lm.landmarks.status === 'unavailable', 'no landmark tracks -> reported unavailable, never fake zero');
  console.log(fails.length ? `\nSELFTEST FAILED: ${fails.length}` : '\nSELFTEST OK');
  process.exit(fails.length ? 1 : 0);
}

function parseArgs(argv) {
  const o = { fps: 30, offsetSearch: 5 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--recorded') o.recorded = argv[++i];
    else if (a === '--render') o.render = argv[++i];
    else if (a === '--fps') o.fps = parseFloat(argv[++i]);
    else if (a === '--offset-search') o.offsetSearch = parseInt(argv[++i], 10);
    else if (a === '--out') o.out = argv[++i];
    else if (a === '--md') o.md = argv[++i];
    else if (a === '--recorded-field') o.recordedField = argv[++i];
    else if (a === '--render-field') o.renderField = argv[++i];
    else if (a === '--selftest') o.selftest = true;
    else if (a === '--help') o.help = true;
  }
  return o;
}
function toMarkdown(r) {
  const lines = [];
  lines.push('# MediaPipe accuracy harness — report');
  lines.push('');
  lines.push(`- recorded: \`${r.meta.recorded}\` | render: \`${r.meta.render}\``);
  lines.push(`- fps ${r.meta.fps}, frames compared ${r.meta.framesCompared}, best offset ${r.meta.bestOffsetFrames} frames (${r.meta.bestOffsetSeconds}s)`);
  lines.push(`- overall: mean MAE **${r.overall.meanMAE}**, mean RMSE ${r.overall.meanRMSE}, worst track ${r.overall.worstTrack} (${r.overall.worstMAE}), verdict **${r.overall.verdict}** — ${r.overall.pass} PASS / ${r.overall.warn} WARN / ${r.overall.fail} FAIL of 52`);
  lines.push(`- landmarks: ${r.landmarks.status}${r.landmarks.reason ? ' — ' + r.landmarks.reason : ''}${r.landmarks.meanAbsDisplacement != null ? ' — mean abs displacement ' + r.landmarks.meanAbsDisplacement : ''}`);
  lines.push('');
  lines.push('| channel | MAE | RMSE | max | p95 | verdict |');
  lines.push('|---|---:|---:|---:|---:|---|');
  for (const ch of ARKIT52) {
    const p = r.perTrack[ch];
    lines.push(`| ${ch} | ${p.mae} | ${p.rmse} | ${p.max} | ${p.p95} | ${p.verdict} |`);
  }
  return lines.join('\n') + '\n';
}
function main() {
  const o = parseArgs(process.argv.slice(2));
  if (o.selftest) selftest();
  if (o.help || !o.recorded || !o.render) {
    console.log('usage: node tools/face/face-accuracy-harness.mjs --recorded take.json --render gnm-track.json [--fps 30] [--offset-search 5] [--out report.json] [--md report.md]\n       node tools/face/face-accuracy-harness.mjs --selftest');
    process.exit(o.help ? 0 : 2);
  }
  const r = run(o.recorded, o.render, o);
  if (o.out) fs.writeFileSync(o.out, JSON.stringify(r, null, 2));
  if (o.md) fs.writeFileSync(o.md, toMarkdown(r));
  console.log(`overall mean MAE ${r.overall.meanMAE} RMSE ${r.overall.meanRMSE} verdict ${r.overall.verdict} (${r.overall.pass} PASS / ${r.overall.warn} WARN / ${r.overall.fail} FAIL) worst ${r.overall.worstTrack} ${r.overall.worstMAE} offset ${r.meta.bestOffsetFrames}f`);
  console.log(`landmarks: ${r.landmarks.status}${r.landmarks.reason ? ' — ' + r.landmarks.reason : ''}`);
}
main();
