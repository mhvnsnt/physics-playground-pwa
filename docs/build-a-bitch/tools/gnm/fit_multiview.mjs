/**
 * fit_multiview.mjs — multi-view identity pass for the vendored XR Blocks
 * GNM fitter (docs/build-a-bitch/vendor/xrblocks-gnm/).
 *
 * Extends fit_from_landmarks.mjs (the v1 entry point) with the fix the v1
 * gate report prescribed: the v1 identity was solved from two near-frontal
 * frames only, and its 3/4 gate failed (4.04% vs the template's 3.30%)
 * because nothing constrained the profile-side silhouette. Here the 482
 * three-quarter frame enters the identity solve as a second view.
 *
 * Method — wiring, not new math, and no solver settings tuned:
 *   1. fitIdentity() (vendored, unmodified, stock still-image settings)
 *      runs per identity frame exactly as in v1; fitIdentity absorbs each
 *      frame's head pose with its own similarity alignment, so a turned
 *      frame is a legal identity observation.
 *   2. The subject identity is the equal-weight average of the per-frame
 *      identity vectors — the same combination rule v1 used for its two
 *      frontal frames, extended across views.
 *   3. Expression is solved afterwards with identity locked (FaceRetargeter,
 *      same budgets as v1) and stored as separate sets + deltas against
 *      the neutral control, never folded into identity.
 *
 * Cross-checks shipped in the output:
 *   - frontal landmark-mean-frame check (v1's stability check, frontal
 *     frames only — a landmark average across poses is meaningless);
 *   - frontal-only average vs combined average (what the added view moved);
 *   - per-view solve agreement (each single-view vector vs the combined).
 *
 *   node fit_multiview.mjs \
 *     --container=assets/gnm_head_web.bin \
 *     --track=angel_track.json \
 *     --front-frames=f0002.png,f0004.png \
 *     --view-frames=482_f003.png \
 *     --expression-frames=detail_457_f002.png:smile_full,f0012.png:smile_upper_lip,482_f003.png:three_quarter \
 *     --subject=angel-fernandez --out=angel-fernandez-gnm-params-v2.json
 */

import {readFileSync, writeFileSync} from 'node:fs';
import {parseContainer, GNMHeadModel} from '../../vendor/xrblocks-gnm/GNMModel.js';
import {fitIdentity, FaceRetargeter, expressionRegions} from '../../vendor/xrblocks-gnm/FaceFit.js';

// The still-image retarget budgets GNMFaceFitter applies (unchanged from v1).
const REGION_BUDGET = {
  left_eye_region: 8,
  right_eye_region: 8,
  lower_face_region: 4,
  tongue: 0,
  pupils: 0,
};

function parseArgs(argv) {
  const args = {};
  for (const arg of argv.slice(2)) {
    const m = arg.match(/^--([^=]+)=(.*)$/);
    if (!m) throw new Error(`Bad argument: ${arg}`);
    args[m[1]] = m[2];
  }
  for (const key of ['container', 'track', 'front-frames', 'out']) {
    if (!args[key]) throw new Error(`Missing --${key}`);
  }
  return args;
}

function loadModel(path) {
  const bin = readFileSync(path);
  const buffer = bin.buffer.slice(bin.byteOffset, bin.byteOffset + bin.byteLength);
  const {meta, sections} = parseContainer(buffer);
  return new GNMHeadModel(meta, sections);
}

function frameLandmarks(track, name) {
  const frame = track[name];
  if (!frame) throw new Error(`Frame ${name} not in track file.`);
  if (!frame.landmarks || frame.landmarks.length < 478) {
    throw new Error(`Frame ${name} has ${frame.landmarks?.length} landmarks, need 478.`);
  }
  const landmarks = frame.landmarks.map((p) =>
    Array.isArray(p) ? {x: p[0], y: p[1], z: p[2]} : p);
  const [w, h] = frame.img_wh;
  return {landmarks, aspect: w / h};
}

function topComponents(model, names, vector, n = 8) {
  const regions = expressionRegions(names);
  const regionOf = new Array(vector.length).fill('');
  for (const [region, {start, count}] of Object.entries(regions)) {
    for (let i = start; i < start + count; ++i) regionOf[i] = region;
  }
  return [...vector.entries()]
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
    .slice(0, n)
    .map(([index, value]) => ({
      index,
      name: names[index],
      region: regionOf[index] || names[index],
      value: Math.round(value * 10000) / 10000,
    }));
}

const deltaStats = (a, b) => {
  let max = 0, sum = 0;
  for (let k = 0; k < a.length; ++k) {
    const d = Math.abs(a[k] - b[k]);
    max = Math.max(max, d);
    sum += d * d;
  }
  return {
    maxAbsDelta: Math.round(max * 10000) / 10000,
    rmsDelta: Math.round(Math.sqrt(sum / a.length) * 10000) / 10000,
  };
};

function main() {
  const args = parseArgs(process.argv);
  const model = loadModel(args.container);
  const track = JSON.parse(readFileSync(args.track, 'utf8'));
  const frontFrames = args['front-frames'].split(',');
  const viewFrames = (args['view-frames'] || '').split(',').filter(Boolean);
  const identityFrames = [...frontFrames, ...viewFrames];
  const expressionSpecs = (args['expression-frames'] || '')
    .split(',')
    .filter(Boolean)
    .map((spec) => {
      const [frame, label] = spec.split(':');
      return {frame, label: label || frame};
    });

  // ---- Identity: one vendored solve per frame (any view), then average. ---
  const solves = new Map();
  const perFrame = [];
  for (const name of identityFrames) {
    const {landmarks, aspect} = frameLandmarks(track, name);
    const fit = fitIdentity(model, landmarks, aspect);
    solves.set(name, Array.from(fit.identity));
    perFrame.push({
      frame: name,
      view: frontFrames.includes(name) ? 'front' : 'three_quarter',
      points: fit.points,
      components: fit.components,
      rmsBeforeMm: Math.round(fit.rmsBefore * 100) / 100,
      rmsAfterMm: Math.round(fit.rmsAfter * 100) / 100,
      peakCoefficient: Math.round(fit.peak * 10000) / 10000,
    });
    console.log(
      `[identity] ${name}: ${fit.rmsBefore.toFixed(2)} -> ${fit.rmsAfter.toFixed(2)} mm ` +
      `over ${fit.points} rigid points (peak |c| ${fit.peak.toFixed(3)})`);
  }
  const averageOf = (names) => {
    const acc = new Float64Array(model.identityDim);
    for (const n of names) {
      const v = solves.get(n);
      for (let k = 0; k < model.identityDim; ++k) acc[k] += v[k];
    }
    return Array.from(acc, (v) => v / names.length);
  };
  const identity = averageOf(identityFrames);
  const frontalIdentity = averageOf(frontFrames);

  // Cross-check A: v1's landmark-mean-frame stability check, frontal only.
  const avgLandmarks = frontFrames.map((name) => frameLandmarks(track, name));
  const meanFrame = avgLandmarks[0].landmarks.map((p, i) => ({
    x: avgLandmarks.reduce((s, f) => s + f.landmarks[i].x, 0) / avgLandmarks.length,
    y: avgLandmarks.reduce((s, f) => s + f.landmarks[i].y, 0) / avgLandmarks.length,
    z: avgLandmarks.reduce((s, f) => s + f.landmarks[i].z, 0) / avgLandmarks.length,
  }));
  const meanFit = fitIdentity(model, meanFrame, avgLandmarks[0].aspect);
  const meanCheck = deltaStats(Array.from(meanFit.identity), frontalIdentity);
  console.log(
    `[check] frontal landmark-mean frame: ${meanFit.rmsBefore.toFixed(2)} -> ` +
    `${meanFit.rmsAfter.toFixed(2)} mm; vs frontal average max |dc| ${meanCheck.maxAbsDelta}`);

  // Cross-check B: what the added view(s) moved, and per-view agreement.
  const viewShift = deltaStats(identity, frontalIdentity);
  const perViewAgreement = identityFrames.map((name) => ({
    frame: name,
    ...deltaStats(solves.get(name), identity),
  }));
  console.log(
    `[check] combined vs frontal-only identity: max |dc| ${viewShift.maxAbsDelta}, ` +
    `rms dc ${viewShift.rmsDelta}`);
  for (const a of perViewAgreement) {
    console.log(
      `[check] solve ${a.frame} vs combined: max |dc| ${a.maxAbsDelta}, rms dc ${a.rmsDelta}`);
  }

  // ---- Expression: identity locked, one solve per expression frame. -------
  const retargeter = new FaceRetargeter(model, {regionBudget: REGION_BUDGET});
  retargeter.setIdentity(Float32Array.from(identity));

  const controlName = frontFrames[0];
  const control = frameLandmarks(track, controlName);
  retargeter.reset();
  const controlSolution = retargeter.solve(control.landmarks, control.aspect);
  const controlExpression = Array.from(controlSolution.expression);
  const controlNorm = Math.sqrt(
    controlExpression.reduce((s, v) => s + v * v, 0));
  console.log(
    `[control] neutral frame ${controlName} as expression: |c| ${controlNorm.toFixed(3)}, ` +
    `rms ${controlSolution.rms.toFixed(2)} mm`);

  const expressionSets = [];
  for (const {frame, label} of expressionSpecs) {
    const {landmarks, aspect} = frameLandmarks(track, frame);
    retargeter.reset();
    const solution = retargeter.solve(landmarks, aspect);
    const expression = Array.from(solution.expression);
    const norm = Math.sqrt(expression.reduce((s, v) => s + v * v, 0));
    const delta = expression.map((v, i) => v - controlExpression[i]);
    const deltaNorm = Math.sqrt(delta.reduce((s, v) => s + v * v, 0));
    expressionSets.push({
      label,
      source_frame: frame,
      retarget_rms_mm: Math.round(solution.rms * 100) / 100,
      vector_norm: Math.round(norm * 10000) / 10000,
      head_rotation_rad: Array.from(solution.headRotation, (v) =>
        Math.round(v * 10000) / 10000),
      top_components: topComponents(model, model.meta.expressionNames, expression),
      expression,
      delta_vs_neutral: delta,
      delta_norm: Math.round(deltaNorm * 10000) / 10000,
      delta_top_components: topComponents(model, model.meta.expressionNames,
        Float32Array.from(delta)),
    });
    console.log(
      `[expression] ${label} (${frame}): rms ${solution.rms.toFixed(2)} mm, ` +
      `|c| ${norm.toFixed(3)} (delta vs neutral ${deltaNorm.toFixed(3)}), head rotation ` +
      `[${[...solution.headRotation].map((v) => v.toFixed(3)).join(', ')}] rad`);
  }

  const out = {
    schema: 'face-params/v1',
    subject: args.subject || 'unknown',
    produced_by: 'tools/gnm/fit_multiview.mjs (vendored XR Blocks GNM fitter, multi-view identity pass)',
    supersedes: 'angel-fernandez-gnm-params-v1.json (frontal-only identity)',
    frames_used: identityFrames,
    gnm: {
      model: {
        gnmVersion: model.meta.gnmVersion,
        variant: model.meta.variant,
        numVertices: model.numVertices,
        identityDim: model.identityDim,
        expressionDim: model.expressionDim,
        container: 'gnm_head_web.bin (see tools/gnm/README.md for regeneration + hashes)',
      },
      identity: {
        coefficients: identity.map((v) => Math.round(v * 100000) / 100000),
        solved_components: perFrame[0].components,
        note:
          'Identity-basis coefficients ONLY (setIdentityVector units). ' +
          'Multi-view pass: one vendored fitIdentity solve per frame ' +
          '(skull-fixed landmarks; each frame\'s head pose absorbed by the ' +
          'solve\'s own similarity alignment), combined by equal-weight ' +
          'average — v1\'s combination rule extended across views. ' +
          'Expression was not part of this solve and is never folded in.',
        views: {
          front: frontFrames,
          three_quarter: viewFrames,
        },
        per_frame: perFrame,
        frontal_only_coefficients: frontalIdentity.map((v) =>
          Math.round(v * 100000) / 100000),
        combined_vs_frontal_only: viewShift,
        per_view_agreement: perViewAgreement,
        landmark_mean_frame_check: {
          scope: 'frontal frames only (a landmark average across poses is meaningless)',
          rmsBeforeMm: Math.round(meanFit.rmsBefore * 100) / 100,
          rmsAfterMm: Math.round(meanFit.rmsAfter * 100) / 100,
          ...meanCheck,
        },
        top_components: topComponents(model, model.meta.identityNames,
          Float32Array.from(identity)),
      },
      expression_sets: expressionSets.map(
        ({expression, delta_vs_neutral, ...rest}) => ({
          ...rest,
          coefficients: expression.map((v) => Math.round(v * 100000) / 100000),
          delta_vs_neutral_coefficients: delta_vs_neutral.map((v) =>
            Math.round(v * 100000) / 100000),
        })),
      neutral_control: {
        frame: controlName,
        vector_norm: Math.round(controlNorm * 10000) / 10000,
        retarget_rms_mm: Math.round(controlSolution.rms * 100) / 100,
        coefficients: controlExpression.map((v) =>
          Math.round(v * 100000) / 100000),
        note:
          'The neutral frame solved as an expression against the fitted ' +
          'identity. Non-zero by construction: it holds whatever the ' +
          '24-component identity solve could not. Expression sets are ' +
          'therefore also shipped as deltas against this baseline.',
      },
    },
  };
  writeFileSync(args.out, JSON.stringify(out, null, 1));
  console.log(`Wrote ${args.out}`);
}

main();
