/* Physics Playground — LAB: Build-A-Bitch identity panel.
 * The manual-customization layer of the Build-A-Bitch face/body creation
 * system (docs/build-a-bitch/). Where the Face Parameters panel drives
 * EXPRESSION (ARKit channels), this panel drives IDENTITY: every face
 * region from the face-params/v1 measurement schema, plus the body
 * parameter set, as named sliders.
 *
 * Contract (same honesty rule as lab-faceparams): a slider drives the
 * loaded model only where the model actually carries a matching morph
 * target or a deformable bone chain. Models with neither get an honest
 * "no identity rig" state instead of dead sliders.
 *
 * Proportion law (MODEL-TWEAKING-PRINCIPLES #4): height is carried by
 * leg length through bone deformation. This panel never Y-scales a
 * whole model.
 *
 * A face-params/v1 file (tools/build-a-bitch/engine/params.py) loads
 * straight into the face sliders via loadFaceParams().
 */
(function () {
'use strict';

/* ---------- pure core (testable without DOM) ---------- */

/* Face identity sliders. `param` is the face-params/v1 measurement the
 * slider corresponds to; `ref` is a neutral reference value in
 * inter-ocular units (population-typical, from the schema docs) used
 * only to convert a measured params file into slider offsets. Slider
 * values are fractional offsets: 0 = the model's own face, +0.2 = 20%
 * toward wider/larger on that measurement. */
var FACE_PARAMS = [
  { id: 'faceWidthCheek',  group: 'Face',  label: 'Face width (cheek)',   param: 'global.face_width_cheek',  ref: 2.02 },
  { id: 'faceWidthTemple', group: 'Face',  label: 'Face width (temple)',  param: 'global.face_width_temple', ref: 2.04 },
  { id: 'faceHeight',      group: 'Face',  label: 'Face height',          param: 'global.face_height',       ref: 2.72 },
  { id: 'foreheadHeight',  group: 'Face',  label: 'Forehead height',      param: 'global.forehead_height',   ref: 0.78 },
  { id: 'lowerFaceHeight', group: 'Face',  label: 'Lower face height',    param: 'global.lower_face_height', ref: 1.10 },
  { id: 'browSpan',        group: 'Brows', label: 'Brow outer span',      param: 'brows.brow_outer_span',    ref: 1.80 },
  { id: 'browEyeGap',      group: 'Brows', label: 'Brow–eye gap',         param: 'brows.brow_eye_gap',       ref: 0.25 },
  { id: 'eyeWidth',        group: 'Eyes',  label: 'Eye width',            param: 'eyes.eye_width_r',         ref: 0.47 },
  { id: 'eyeGapInner',     group: 'Eyes',  label: 'Eye gap (inner)',      param: 'eyes.eye_gap_inner',       ref: 0.52 },
  { id: 'eyeFissure',      group: 'Eyes',  label: 'Eye fissure (openness)', param: 'eyes.eye_fissure',       ref: 0.20 },
  { id: 'noseLength',      group: 'Nose',  label: 'Nose length',          param: 'global.nose_length',       ref: 0.84 },
  { id: 'noseWidth',       group: 'Nose',  label: 'Nose width (alar)',    param: 'nose.alar_width',          ref: 0.56 },
  { id: 'mouthWidth',      group: 'Lips',  label: 'Mouth width',          param: 'lips.mouth_width',         ref: 0.83 },
  { id: 'upperLip',        group: 'Lips',  label: 'Upper lip thickness',  param: 'lips.upper_thickness',     ref: 0.10 },
  { id: 'lowerLip',        group: 'Lips',  label: 'Lower lip thickness',  param: 'lips.lower_thickness',     ref: 0.19 },
  { id: 'philtrum',        group: 'Lips',  label: 'Philtrum length',      param: 'lips.philtrum',            ref: 0.25 },
  { id: 'jawWidth',        group: 'Jaw',   label: 'Jaw width',            param: 'jaw.jaw_width',            ref: 1.67 },
  { id: 'chinWidth',       group: 'Jaw',   label: 'Chin width',           param: 'jaw.chin_width',           ref: 0.39 },
  { id: 'chinHeight',      group: 'Jaw',   label: 'Chin height',          param: 'jaw.chin_height',          ref: 0.45 },
  { id: 'cheekProminence', group: 'Cheeks', label: 'Cheek prominence',    param: 'cheeks.cheek_prominence',  ref: 0.90 }
];

/* Body identity sliders. legLength is the height carrier (principle
 * #4); bust/hips are ordinary sliders here — a character's signature
 * proportions are protected by the principles, not by removing the
 * control. Ranges are fractional offsets like the face set. */
var BODY_PARAMS = [
  { id: 'legLength',     group: 'Body', label: 'Leg length (height carrier)', min: -0.15, max: 0.25 },
  { id: 'torsoLength',   group: 'Body', label: 'Torso length',                min: -0.15, max: 0.15 },
  { id: 'shoulderWidth', group: 'Body', label: 'Shoulder width',              min: -0.25, max: 0.25 },
  { id: 'hipWidth',      group: 'Body', label: 'Hip width',                   min: -0.25, max: 0.35 },
  { id: 'waistWidth',    group: 'Body', label: 'Waist width',                 min: -0.30, max: 0.25 },
  { id: 'bustVolume',    group: 'Body', label: 'Bust volume',                 min: -0.40, max: 0.40 },
  { id: 'gluteVolume',   group: 'Body', label: 'Glute volume',                min: -0.40, max: 0.40 },
  { id: 'muscleMass',    group: 'Body', label: 'Muscle mass',                 min: -0.30, max: 0.40 },
  { id: 'bodyMass',      group: 'Body', label: 'Body mass',                   min: -0.30, max: 0.40 }
];

var ALL_PARAMS = FACE_PARAMS.concat(BODY_PARAMS);
var PARAM_BY_ID = {};
ALL_PARAMS.forEach(function (p) { PARAM_BY_ID[p.id] = p; });

function defaultParams() {
  var o = {};
  ALL_PARAMS.forEach(function (p) { o[p.id] = 0; });
  return o;
}

function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

/* face-params/v1 JSON -> face slider offsets. Offset = measured/ref - 1,
 * clamped to the slider range. Measurements with no slider (nose tip
 * projection, cheek level) are returned in `unmapped`, never dropped
 * silently. */
function loadFaceParams(json) {
  if (!json || json.schema !== 'face-params/v1' || !json.params) {
    throw new Error('not a face-params/v1 file');
  }
  var out = defaultParams();
  var mapped = {};
  FACE_PARAMS.forEach(function (p) {
    if (typeof json.params[p.param] === 'number') {
      out[p.id] = clamp(json.params[p.param] / p.ref - 1, -0.5, 0.5);
      mapped[p.param] = p.id;
    }
  });
  var unmapped = Object.keys(json.params).filter(function (k) { return !mapped[k]; });
  return { values: out, unmapped: unmapped, framesUsed: json.frames_used || [] };
}

/* Slider values -> morph-target weights. A target matches when its name,
 * lowercased with separators stripped, contains the slider id or one of
 * its param-name fragments (e.g. "jawwidth", "jaw_width"). Positive and
 * negative offsets use the same target with signed influence where the
 * runtime allows it; targets are only listed, the caller applies them —
 * this function stays pure. */
function resolveMorphTargets(values, targetNames) {
  var norm = function (s) { return String(s).toLowerCase().replace(/[^a-z0-9]/g, ''); };
  var names = (targetNames || []).map(function (n) { return { raw: n, key: norm(n) }; });
  var hits = [];
  ALL_PARAMS.forEach(function (p) {
    var v = values[p.id] || 0;
    if (Math.abs(v) < 0.001) return;
    var keys = [norm(p.id)];
    if (p.param) keys.push(norm(p.param.split('.').pop()));
    names.forEach(function (n) {
      if (keys.some(function (k) { return n.key.indexOf(k) !== -1; })) {
        hits.push({ target: n.raw, param: p.id, weight: v });
      }
    });
  });
  return hits;
}

/* ---------- DOM layer ---------- */

function initPanel(root, hooks) {
  hooks = hooks || {};
  var values = defaultParams();
  root.innerHTML = '';
  var state = document.createElement('div');
  state.className = 'bab-state';
  state.textContent = 'No model loaded.';
  root.appendChild(state);

  var groups = {};
  ALL_PARAMS.forEach(function (p) {
    if (!groups[p.group]) {
      var h = document.createElement('h4');
      h.textContent = p.group;
      root.appendChild(h);
      groups[p.group] = true;
    }
    var row = document.createElement('label');
    row.className = 'bab-row';
    var span = document.createElement('span');
    span.textContent = p.label;
    var input = document.createElement('input');
    input.type = 'range';
    input.min = (typeof p.min === 'number' ? p.min : -0.5);
    input.max = (typeof p.max === 'number' ? p.max : 0.5);
    input.step = 0.01;
    input.value = 0;
    input.addEventListener('input', function () {
      values[p.id] = parseFloat(input.value);
      if (hooks.onChange) hooks.onChange(values);
    });
    row.appendChild(span);
    row.appendChild(input);
    root.appendChild(row);
  });

  var fileRow = document.createElement('div');
  fileRow.className = 'bab-filerow';
  var fileLabel = document.createElement('span');
  fileLabel.textContent = 'Load face-params/v1: ';
  var file = document.createElement('input');
  file.type = 'file';
  file.accept = 'application/json';
  file.addEventListener('change', function () {
    if (!file.files || !file.files[0]) return;
    file.files[0].text().then(function (text) {
      try {
        var res = loadFaceParams(JSON.parse(text));
        values = res.values;
        if (hooks.onChange) hooks.onChange(values);
        state.textContent = 'Loaded params from ' + res.framesUsed.length +
          ' frame(s).' + (res.unmapped.length ? ' Unmapped (kept for the fitter): ' + res.unmapped.join(', ') : '');
      } catch (e) {
        state.textContent = 'Params load failed: ' + e.message;
      }
    });
  });
  fileRow.appendChild(fileLabel);
  fileRow.appendChild(file);
  root.appendChild(fileRow);

  return {
    getValues: function () { return values; },
    setState: function (text) { state.textContent = text; }
  };
}

var api = {
  FACE_PARAMS: FACE_PARAMS,
  BODY_PARAMS: BODY_PARAMS,
  ALL_PARAMS: ALL_PARAMS,
  defaultParams: defaultParams,
  loadFaceParams: loadFaceParams,
  resolveMorphTargets: resolveMorphTargets,
  initPanel: initPanel
};
if (typeof module !== 'undefined' && module.exports) module.exports = api;
if (typeof window !== 'undefined') window.LabBuildABitch = api;
})();
