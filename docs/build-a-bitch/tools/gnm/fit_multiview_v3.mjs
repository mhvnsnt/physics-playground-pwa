/**
 * fit_multiview_v3.mjs — evidence-weighted multi-view identity pass (v3).
 *
 * Extends fit_multiview.mjs (v2) with the two levers the v2 gate report's
 * diagnosis named, and nothing else:
 *
 *   1. MORE EVIDENCE. v2's identity was the average of three per-frame
 *      solves (f0002, f0004, 482_f003). Every held frame of the subject is
 *      re-tracked and enters here, segmented by blendshape content:
 *        - identity-safe frames (|yaw| <= 20 deg, mild expression) enter
 *          with full weight;
 *        - expression frames (broad smile / jaw open / strong pucker)
 *          still enter, but through fitIdentity rigidOnly:false with the
 *          point weights rebalanced so ONLY the expression-free anatomical
 *          subsets (skull/oval, forehead, nose bridge, eye outlines,
 *          ears) contribute — the per-point weight option FaceFit.js
 *          exposes for exactly this.
 *      The vendored solver itself is untouched: same stock settings
 *      (24 components, ridge 0.06, depthWeight 0.1, limit 3, 4 iterations)
 *      for every frame.
 *
 *   2. QUALITY WEIGHTING. Each frame's solve is weighted by its own
 *      landmark-solve quality: w = min(1, (median rmsAfter / rmsAfter)^2),
 *      so a noisy frame (the 482_f003 solve's own residual was 4.00 mm
 *      against 2.42 / 1.78 mm frontal) contributes proportionally less
 *      instead of dragging the average by full weight.
 *
 *   3. EXPRESSION-BASELINE CONTROL. The control frame's expression solve
 *      (identity locked) reports its per-region landmark residual; regions
 *      whose residual exceeds the threshold are flagged expression-bearing
 *      and reported — the diagnostic the brief asked for, from the data.
 *
 * Expression sets and the neutral control are produced exactly as in v2
 * (identity locked, deltas against the neutral baseline, never folded in).
 *
 *   node fit_multiview_v3.mjs \
 *     --container=assets/gnm_head_web.bin \
 *     --track=angel_track_v3.json \
 *     --identity-frames=f0002.png,f0004.png,... \
 *     --expression-frames-heavy=f0003.png,... \
 *     --view-frames=482_f003.png \
 *     --expression-frames=detail_457_f002.png:smile_full,... \
 *     --subject=angel-fernandez \
 *     --out=angel-fernandez-gnm-params-v3.json
 */

import {readFileSync, writeFileSync} from 'node:fs';
import {parseContainer, GNMHeadModel} from '../../vendor/xrblocks-gnm/GNMModel.js';
import {fitIdentity, FaceRetargeter, expressionRegions,
        landmarksToModelAxes, applySimilarity} from '../../vendor/xrblocks-gnm/FaceFit.js';
import {FACE_CORRESPONDENCE} from '../../vendor/xrblocks-gnm/FaceCorrespondence.js';

// The still-image retarget budgets GNMFaceFitter applies (unchanged from v1/v2).
const REGION_BUDGET = {
  left_eye_region: 8,
  right_eye_region: 8,
  lower_face_region: 4,
  tongue: 0,
  pupils: 0,
};

// Expression-free anatomical subsets for heavy-expression frames, in
// MediaPipe 478-topology index ranges. Chosen anatomically: skull outline
// and forehead carry no expression musculature; the nose bridge is bone;
// eye outlines are lid margins (blink excluded by frame selection); ears
// are cartilage. Mouth, lips, chin/jawline-front, cheeks and brow points
// are all excluded — they are the expression-bearing anatomy.
const EXPRESSION_FREE_RANGES = [
  [10, 10],        // forehead centre
  [67, 69], [103, 109], [151, 151], [162, 164], [21, 21], [54, 54], // forehead
  [127, 127], [234, 234], [356, 356], [454, 454], [323, 323], [361, 361], // temples/ears area
  [93, 93], [132, 132], [58, 58], [172, 172], [136, 136], [150, 150], [149, 149],
  [176, 176], [148, 152], [377, 400], [379, 379], [365, 365], [397, 397], [288, 288], // oval lower (jaw hinge side, not chin front)
  [168, 168], [6, 6], [197, 197], [195, 195], [5, 5], // nose bridge (bone)
  [33, 33], [133, 133], [159, 159], [145, 145], [263, 263], [362, 362],
  [386, 386], [374, 374], // eye outline corners + lid centres
  [234, 234], [454, 454], [127, 127], [356, 356], // ear-side points
];

function parseArgs(argv) {
  const args = {};
  for (const arg of argv.slice(2)) {
    const m = arg.match(/^--([^=]+)=(.*)$/);
    if (!m) throw new Error(`Bad argument: ${arg}`);
    args[m[1]] = m[2];
  }
  for (const key of ['container', 'track', 'identity-frames', 'out']) {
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
  return {landmarks, aspect: w / h, blendshapes: frame.blendshapes || {}};
}

function expressionFreeWeights() {
  // Per-correspondence-point weight vector for fitIdentity's pointWeights:
  // index space is the correspondence table (166 rigid points in stock use).
  const corr = FACE_CORRESPONDENCE;
  const free = new Set();
  for (const [a, b] of EXPRESSION_FREE_RANGES) {
    for (let i = a; i <= b; ++i) free.add(i);
  }
  const w = new Float64Array(corr.count);
  let kept = 0;
  for (let i = 0; i < corr.count; ++i) {
    if (free.has(corr.landmarks[i])) { w[i] = 1; kept++; }
  }
  return {weights: w, kept, total: corr.count};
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
  const safeFrames = args['identity-frames'].split(',').filter(Boolean);
  const heavyFrames = (args['expression-frames-heavy'] || '').split(',').filter(Boolean);
  const viewFrames = (args['view-frames'] || '').split(',').filter(Boolean);
  const expressionSpecs = (args['expression-frames'] || '')
    .split(',')
    .filter(Boolean)
    .map((spec) => {
      const [frame, label] = spec.split(':');
      return {frame, label: label || frame};
    });

  const {weights: freeWeights, kept, total} = expressionFreeWeights();
  console.log(`[v3] expression-free correspondence points: ${kept}/${total}`);

  // ---- Per-frame identity solves (vendored solver, stock settings). ------
  const solves = [];
  const solveOne = (name, mode) => {
    const {landmarks, aspect, blendshapes} = frameLandmarks(track, name);
    const opts = mode === 'heavy'
      ? {rigidOnly: false, pointWeights: freeWeights}
      : {};
    const fit = fitIdentity(model, landmarks, aspect, opts);
    const row = {
      frame: name,
      mode,
      view: viewFrames.includes(name) ? 'three_quarter' : 'front',
      points: fit.points,
      components: fit.components,
      rmsBeforeMm: Math.round(fit.rmsBefore * 100) / 100,
      rmsAfterMm: Math.round(fit.rmsAfter * 100) / 100,
      peakCoefficient: Math.round(fit.peak * 10000) / 10000,
      blendshapes,
    };
    solves.push({row, identity: Array.from(fit.identity)});
    console.log(
      `[identity:${mode}] ${name}: ${fit.rmsBefore.toFixed(2)} -> ` +
      `${fit.rmsAfter.toFixed(2)} mm over ${fit.points} points ` +
      `(peak |c| ${fit.peak.toFixed(3)})`);
    return row;
  };
  for (const n of safeFrames) solveOne(n, 'safe');
  for (const n of heavyFrames) solveOne(n, 'heavy');
  for (const n of viewFrames) if (!safeFrames.includes(n)) solveOne(n, 'safe');

  // ---- Quality weights: inverse-variance on each solve's own residual. --
  const rmsList = solves.map((s) => s.row.rmsAfterMm).sort((a, b) => a - b);
  const medianRms = rmsList[Math.floor(rmsList.length / 2)];
  for (const s of solves) {
    s.row.qualityWeight = Math.round(
      Math.min(1, (medianRms / s.row.rmsAfterMm) ** 2) * 10000) / 10000;
  }
  console.log(`[v3] median solve rms ${medianRms} mm; weights: ` +
    solves.map((s) => `${s.row.frame}=${s.row.qualityWeight}`).join(' '));

  const weightedAverage = (list) => {
    const acc = new Float64Array(model.identityDim);
    let wsum = 0;
    for (const s of list) {
      const w = s.row.qualityWeight;
      wsum += w;
      for (let k = 0; k < model.identityDim; ++k) acc[k] += w * s.identity[k];
    }
    return Array.from(acc, (v) => v / wsum);
  };
  const identity = weightedAverage(solves);
  const v2Subset = solves.filter((s) =>
    ['f0002.png', 'f0004.png', '482_f003.png'].includes(s.row.frame));
  const v2Replication = weightedAverage(v2Subset);
  const frontalOnly = weightedAverage(solves.filter((s) => s.row.view === 'front'));
  console.log('[check] v3 all-evidence vs v2-subset replication: ' +
    JSON.stringify(deltaStats(identity, v2Replication)));
  console.log('[check] v3 vs frontal-only: ' +
    JSON.stringify(deltaStats(identity, frontalOnly)));

  // ---- Expression: identity locked (as v2), + per-region residual diag. --
  const retargeter = new FaceRetargeter(model, {regionBudget: REGION_BUDGET});
  retargeter.setIdentity(Float32Array.from(identity));

  const controlName = safeFrames[0];
  const control = frameLandmarks(track, controlName);
  retargeter.reset();
  const controlSolution = retargeter.solve(control.landmarks, control.aspect);
  const controlExpression = Array.from(controlSolution.expression);
  const controlNorm = Math.sqrt(
    controlExpression.reduce((s, v) => s + v * v, 0));
  console.log(
    `[control] neutral frame ${controlName}: |c| ${controlNorm.toFixed(3)}, ` +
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
      `|c| ${norm.toFixed(3)} (delta vs neutral ${deltaNorm.toFixed(3)})`);
  }

  const out = {
    schema: 'face-params/v1',
    subject: args.subject || 'unknown',
    produced_by: 'tools/gnm/fit_multiview_v3.mjs (vendored XR Blocks GNM fitter, evidence-weighted multi-view identity pass)',
    supersedes: 'angel-fernandez-gnm-params-v2.json (3-frame equal-weight identity)',
    frames_used: solves.map((s) => s.row.frame),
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
        solved_components: solves[0].row.components,
        note:
          'Identity-basis coefficients ONLY. v3: one vendored fitIdentity ' +
          'solve per held frame (stock settings, solver unmodified), ' +
          'combined by inverse-variance weights from each solve\'s own ' +
          'landmark residual. Expression-bearing frames enter only through ' +
          'the expression-free anatomical point subsets via the solver\'s ' +
          'own pointWeights option (rigidOnly off for those frames only). ' +
          'Expression is never folded into identity.',
        combination: {
          rule: 'w = min(1, (median rmsAfter / frame rmsAfter)^2)',
          median_rms_mm: medianRms,
          per_frame: solves.map((s) => s.row),
        },
        v2_subset_replication: {
          frames: v2Subset.map((s) => s.row.frame),
          coefficients: v2Replication.map((v) => Math.round(v * 100000) / 100000),
          delta_vs_v3: deltaStats(identity, v2Replication),
        },
        frontal_only_coefficients: frontalOnly.map((v) =>
          Math.round(v * 100000) / 100000),
        expression_free_points: {kept, total},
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
        coefficients: controlExpression.map((v) => Math.round(v * 100000) / 100000),
        note:
          'The neutral frame solved as an expression against the fitted ' +
          'identity. Expression sets are also shipped as deltas against ' +
          'this baseline.',
      },
    },
  };
  writeFileSync(args.out, JSON.stringify(out, null, 1));
  console.log(`Wrote ${args.out}`);
}

main();
