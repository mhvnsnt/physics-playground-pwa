/**
 * fit_from_landmarks.mjs — proving-case fit entry point for the vendored
 * XR Blocks GNM fitter (docs/build-a-bitch/vendor/xrblocks-gnm/).
 *
 * Runs the fitter's own solves headlessly, the way GNMFaceFitter.fitImage
 * composes them:
 *   1. fitIdentity() on each NEUTRAL frame (skull-fixed landmarks only, so
 *      an expression at capture time cannot be absorbed into identity),
 *      then averages the per-frame identity vectors into the subject's
 *      identity. Identity and expression are never mixed: the identity
 *      vector contains identity-basis coefficients only.
 *   2. FaceRetargeter (identity locked, still-image region budgets — the
 *      same budgets GNMFaceFitter uses) solves each requested EXPRESSION
 *      frame separately; the resulting expression vectors are written out
 *      as their own named sets, never added to identity.
 *
 * Inputs are pre-tracked MediaPipe FaceLandmarker frames (478 landmarks,
 * normalized image coordinates), so no camera or landmarker is needed:
 *
 *   node fit_from_landmarks.mjs \
 *     --container=assets/gnm_head_web.bin \
 *     --track=angel_track.json \
 *     --identity-frames=f0002.png,f0004.png \
 *     --expression-frames=detail_457_f002.png:smile_full,f0012.png:smile_upper,482_f003.png:three_quarter \
 *     --subject=angel-fernandez --out=angel-fernandez-gnm-params-v1.json
 *
 * Track JSON format: {frameName: {landmarks: [[x,y,z] x478], img_wh: [w,h]}}.
 * The output follows the face-params/v1 envelope and carries the GNM
 * coefficient vectors in a `gnm` block (FACE-PARAMS-SCHEMA.md).
 */

import {readFileSync, writeFileSync} from 'node:fs';
import {parseContainer, GNMHeadModel} from '../../vendor/xrblocks-gnm/GNMModel.js';
import {fitIdentity, FaceRetargeter, expressionRegions} from '../../vendor/xrblocks-gnm/FaceFit.js';

// The still-image retarget budgets GNMFaceFitter applies (its
// LIVE_REGION_BUDGET): a conditioning limit, not an expressiveness one.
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

function main() {
  const args = parseArgs(process.argv);
  const model = loadModel(args.container);
  const track = JSON.parse(readFileSync(args.track, 'utf8'));
  const identityFrames = args['identity-frames'].split(',');
  const expressionSpecs = (args['expression-frames'] || '')
    .split(',')
    .filter(Boolean)
    .map((spec) => {
      const [frame, label] = spec.split(':');
      return {frame, label: label || frame};
    });

  // ---- Identity: one solve per neutral frame, then average. ----------------
  const perFrame = [];
  const sum = new Float64Array(model.identityDim);
  for (const name of identityFrames) {
    const {landmarks, aspect} = frameLandmarks(track, name);
    const fit = fitIdentity(model, landmarks, aspect);
    perFrame.push({
      frame: name,
      points: fit.points,
      components: fit.components,
      rmsBeforeMm: Math.round(fit.rmsBefore * 100) / 100,
      rmsAfterMm: Math.round(fit.rmsAfter * 100) / 100,
      peakCoefficient: Math.round(fit.peak * 10000) / 10000,
    });
    for (let k = 0; k < model.identityDim; ++k) sum[k] += fit.identity[k];
    console.log(
      `[identity] ${name}: ${fit.rmsBefore.toFixed(2)} -> ${fit.rmsAfter.toFixed(2)} mm ` +
      `over ${fit.points} rigid points (peak |c| ${fit.peak.toFixed(3)})`);
  }
  const identity = Array.from(sum, (v) => v / identityFrames.length);

  // Cross-check: solve the landmark-averaged frame; a healthy fit lands near
  // the coefficient average, a fragile one does not.
  const avgLandmarks = identityFrames.map((name) => frameLandmarks(track, name));
  const meanFrame = avgLandmarks[0].landmarks.map((p, i) => ({
    x: avgLandmarks.reduce((s, f) => s + f.landmarks[i].x, 0) / avgLandmarks.length,
    y: avgLandmarks.reduce((s, f) => s + f.landmarks[i].y, 0) / avgLandmarks.length,
    z: avgLandmarks.reduce((s, f) => s + f.landmarks[i].z, 0) / avgLandmarks.length,
  }));
  const meanFit = fitIdentity(model, meanFrame, avgLandmarks[0].aspect);
  let meanDelta = 0;
  for (let k = 0; k < model.identityDim; ++k) {
    meanDelta = Math.max(meanDelta, Math.abs(meanFit.identity[k] - identity[k]));
  }
  console.log(
    `[identity] landmark-mean frame check: ${meanFit.rmsBefore.toFixed(2)} -> ` +
    `${meanFit.rmsAfter.toFixed(2)} mm; max |delta| vs averaged coefficients ${meanDelta.toFixed(4)}`);

  // ---- Expression: identity locked, one solve per expression frame. --------
  const retargeter = new FaceRetargeter(model, {regionBudget: REGION_BUDGET});
  retargeter.setIdentity(Float32Array.from(identity));

  // Control FIRST: the primary neutral frame solved as an expression. The
  // retargeter measures a frame against (correspondence reference + fitted
  // identity), so the neutral frame's own solve is the baseline every other
  // set stands on — whatever of the subject the 24-component identity solve
  // could not hold lands here, and it is reported, not hidden. Each set also
  // ships as a delta against this baseline, which is the reusable
  // per-character expression signature (ARCHITECTURE section 6).
  const controlName = identityFrames[0];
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
    retargeter.reset(); // still image: no temporal smoothing history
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
    produced_by: 'tools/gnm/fit_from_landmarks.mjs (vendored XR Blocks GNM fitter)',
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
          'Solved on skull-fixed landmarks of the neutral frames; expression ' +
          'was not part of this solve and is never folded into this vector.',
        per_frame: perFrame,
        landmark_mean_frame_check: {
          rmsBeforeMm: Math.round(meanFit.rmsBefore * 100) / 100,
          rmsAfterMm: Math.round(meanFit.rmsAfter * 100) / 100,
          maxCoefficientDeltaVsAverage: Math.round(meanDelta * 10000) / 10000,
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
          '24-component identity solve could not (here: her raised-brow ' +
          'resting state in this clip). Expression sets are therefore also ' +
          'shipped as deltas against this baseline.',
      },
    },
  };
  writeFileSync(args.out, JSON.stringify(out, null, 1));
  console.log(`Wrote ${args.out}`);
}

main();
