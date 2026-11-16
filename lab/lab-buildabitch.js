/* Physics Playground — LAB: Build-A-Bitch identity panel.
 *
 * WHAT THIS IS FOR (read this first): this lab reshapes WHO the loaded
 * character is — her face proportions and body proportions — as opposed
 * to the Face Parameters lab, which drives how she EXPRESSES. Use it to
 * build a character's identity by hand (sliders), or to load a measured
 * face-params/v1 file (from a photo/video, made by the measurement
 * engine in docs/build-a-bitch/prototype/) and see those measurements
 * as slider positions.
 *
 * HOW IT DRIVES THE MODEL: each slider looks for morph targets on the
 * loaded model whose names match that measurement (e.g. JawWidth,
 * bust_volume), and drives them. Leg length and torso length also drive
 * the matching bones directly — height is carried by the legs through
 * bone deformation, never by scaling the whole model (standing
 * principle #4, docs/build-a-bitch/MODEL-TWEAKING-PRINCIPLES.md).
 *
 * HONESTY RULE (same as Face Parameters): a slider that matches nothing
 * on the loaded model is shown DISABLED and listed in the panel note —
 * never a dead slider pretending to work. A model with no matching
 * morphs and no leg/torso bones gets a plain "nothing to drive" note.
 */
(function () {
'use strict';

/* ---------- pure core (testable without DOM) ---------- */

/* Face identity sliders. `param` is the face-params/v1 measurement the
 * slider corresponds to; `ref` is a neutral reference value in
 * inter-ocular units used only to convert a measured params file into
 * slider offsets. Slider values are fractional offsets: 0 = the model's
 * own face, +0.2 = 20% toward larger on that measurement. */
var FACE_PARAMS = [
  { id: 'faceWidthCheek',  group: 'Face — overall', label: 'Face width (cheek)',    param: 'global.face_width_cheek',  ref: 2.02 },
  { id: 'faceWidthTemple', group: 'Face — overall', label: 'Face width (temple)',   param: 'global.face_width_temple', ref: 2.04 },
  { id: 'faceHeight',      group: 'Face — overall', label: 'Face height',           param: 'global.face_height',       ref: 2.72 },
  { id: 'foreheadHeight',  group: 'Face — overall', label: 'Forehead height',       param: 'global.forehead_height',   ref: 0.78 },
  { id: 'lowerFaceHeight', group: 'Face — overall', label: 'Lower face height',     param: 'global.lower_face_height', ref: 1.10 },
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
  { id: 'jawWidth',        group: 'Jaw + chin', label: 'Jaw width',            param: 'jaw.jaw_width',       ref: 1.67 },
  { id: 'chinWidth',       group: 'Jaw + chin', label: 'Chin width',           param: 'jaw.chin_width',      ref: 0.39 },
  { id: 'chinHeight',      group: 'Jaw + chin', label: 'Chin height',          param: 'jaw.chin_height',     ref: 0.45 },
  { id: 'cheekProminence', group: 'Cheeks', label: 'Cheek prominence',    param: 'cheeks.cheek_prominence',  ref: 0.90 }
];

/* Body identity sliders. legLength is the height carrier (principle
 * #4); a character's signature proportions are protected by the
 * principles, not by removing controls. */
var BODY_PARAMS = [
  { id: 'legLength',     group: 'Body', label: 'Leg length — carries height', min: -0.15, max: 0.25, bones: 'legs' },
  { id: 'torsoLength',   group: 'Body', label: 'Torso length',                min: -0.15, max: 0.15, bones: 'spine' },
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

/* face-params/v1 JSON -> face slider offsets. Measurements with no
 * slider are returned in `unmapped`, never dropped silently. */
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

/* Slider values -> morph-target hits, matched by name. A target matches
 * when its normalized name contains the slider id or its measurement
 * fragment (e.g. "jawwidth", "jaw_width"). Pure: returns the hits, the
 * caller applies them. */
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

/* Which params can drive a model with these morph names + bone kinds.
 * Returns {active: [ids], inactive: [ids]} — the panel shows inactive
 * sliders disabled and names them. */
function drivability(targetNames, boneKinds) {
  var norm = function (s) { return String(s).toLowerCase().replace(/[^a-z0-9]/g, ''); };
  var keys = (targetNames || []).map(norm);
  var active = [], inactive = [];
  ALL_PARAMS.forEach(function (p) {
    var hit = keys.some(function (k) {
      return k.indexOf(norm(p.id)) !== -1 || (p.param && k.indexOf(norm(p.param.split('.').pop())) !== -1);
    });
    if (!hit && p.bones && boneKinds && boneKinds[p.bones]) hit = true;
    (hit ? active : inactive).push(p.id);
  });
  return { active: active, inactive: inactive };
}

var api = {
  FACE_PARAMS: FACE_PARAMS, BODY_PARAMS: BODY_PARAMS, ALL_PARAMS: ALL_PARAMS,
  defaultParams: defaultParams, loadFaceParams: loadFaceParams,
  resolveMorphTargets: resolveMorphTargets, drivability: drivability
};
if (typeof module !== 'undefined' && module.exports) module.exports = api;
if (typeof window !== 'undefined') window.LabBuildABitch = api;

/* ---------- Lab registration (browser only) ---------- */
if (typeof window === 'undefined' || typeof Lab === 'undefined') return;
var UI = Lab.ui;
var model = null, ctxRef = null, controlsEl = null;
var values = defaultParams();
var morphMap = [];        // [{mesh, index, param}]
var snapshot = [];        // [{mesh, index, value}]
var legBones = [], spineBones = [];
var boneSnapshot = [];    // [{bone, y}]
var activeSet = {};
var sliders = {};

function collect() {
  morphMap = []; snapshot = []; legBones = []; spineBones = []; boneSnapshot = [];
  if (!model) return;
  var allNames = [];
  var perMesh = [];
  model.traverse(function (o) {
    if (o.isMesh && o.morphTargetInfluences && o.morphTargetInfluences.length && o.morphTargetDictionary) {
      var names = [];
      Object.keys(o.morphTargetDictionary).forEach(function (n) { names[o.morphTargetDictionary[n]] = n; });
      perMesh.push({ mesh: o, names: names });
      names.forEach(function (n) { if (allNames.indexOf(n) === -1) allNames.push(n); });
    }
    if (o.isBone) {
      var bn = String(o.name || '').toLowerCase();
      if (/thigh|shin|calf|upleg|lowleg/.test(bn)) legBones.push(o);
      else if (/spine|chest|abdomen/.test(bn)) spineBones.push(o);
    }
  });
  var boneKinds = { legs: legBones.length > 0, spine: spineBones.length > 0 };
  var d = drivability(allNames, boneKinds);
  activeSet = {};
  d.active.forEach(function (id) { activeSet[id] = true; });
  legBones.concat(spineBones).forEach(function (b) { boneSnapshot.push({ bone: b, y: b.scale.y }); });
  // Resolve at zero first to build the map of every drivable target,
  // regardless of current slider values.
  var probe = {};
  ALL_PARAMS.forEach(function (p) { probe[p.id] = 1; });
  var hits = resolveMorphTargets(probe, allNames);
  var seenSnap = {};
  perMesh.forEach(function (pm) {
    hits.forEach(function (h) {
      var idx = pm.names.indexOf(h.target);
      if (idx === -1) return;
      morphMap.push({ mesh: pm.mesh, index: idx, param: h.param });
      var key = pm.names[idx] + '@' + idx;
      if (!seenSnap[key + pm.mesh.uuid]) {
        seenSnap[key + pm.mesh.uuid] = 1;
        snapshot.push({ mesh: pm.mesh, index: idx, value: pm.mesh.morphTargetInfluences[idx] });
      }
    });
  });
  return d;
}

function apply() {
  morphMap.forEach(function (m) {
    m.mesh.morphTargetInfluences[m.index] = clamp(values[m.param] || 0, -1, 1);
  });
  var lv = 1 + (values.legLength || 0);
  legBones.forEach(function (b) { b.scale.y = lv; });
  var tv = 1 + (values.torsoLength || 0);
  spineBones.forEach(function (b) { b.scale.y = tv; });
}

function buildUI(el, d) {
  el.innerHTML = '';
  sliders = {};
  if (!model) { UI.note(el, 'Loading model…'); return; }
  if (!d) d = collect();
  var inactive = ALL_PARAMS.filter(function (p) { return !activeSet[p.id]; }).map(function (p) { return p.label; });
  if (!morphMap.length && !legBones.length && !spineBones.length) {
    UI.note(el, 'Nothing to drive on this model: no morph targets matching the identity measurements, and no leg/spine bones. The identity panel needs a model with named face/body morphs (the GNM/MPFB2-built characters) — try a morph-bearing model, or use Face Parameters for expression on this one.');
    return;
  }
  UI.note(el, 'Reshaping identity on ' + morphMap.length + ' morph target(s)' +
    (legBones.length ? ' + leg bones (height)' : '') + (spineBones.length ? ' + spine bones' : '') + '.' +
    (inactive.length ? ' No match on this model (sliders disabled): ' + inactive.join(', ') + '.' : ''));
  var lastGroup = null;
  ALL_PARAMS.forEach(function (p) {
    if (p.group !== lastGroup) {
      lastGroup = p.group;
      var h = document.createElement('h4');
      h.textContent = p.group;
      el.appendChild(h);
    }
    var s = UI.slider(el, p.label, (typeof p.min === 'number' ? p.min : -0.5), (typeof p.max === 'number' ? p.max : 0.5), 0.01, values[p.id], function (v) {
      values[p.id] = v; apply();
    });
    sliders[p.id] = s;
    if (!activeSet[p.id] && s && s.el) { s.el.style.opacity = '0.45'; }
    if (!activeSet[p.id] && s && s.input) { s.input.disabled = true; }
  });
  var r = UI.row(el);
  UI.button(r, 'Reset identity', function () {
    values = defaultParams();
    Object.keys(sliders).forEach(function (id) { if (sliders[id].set) sliders[id].set(0); });
    apply();
  });
  var fr = UI.row(el);
  var lab2 = document.createElement('span');
  lab2.textContent = 'Load measured face (face-params/v1): ';
  fr.appendChild(lab2);
  var file = document.createElement('input');
  file.type = 'file'; file.accept = 'application/json';
  file.addEventListener('change', function () {
    if (!file.files || !file.files[0]) return;
    file.files[0].text().then(function (text) {
      try {
        var res = loadFaceParams(JSON.parse(text));
        values = res.values;
        Object.keys(sliders).forEach(function (id) { if (sliders[id].set) sliders[id].set(values[id]); });
        apply();
        if (ctxRef) ctxRef.toast('Loaded face from ' + res.framesUsed.length + ' measured frame(s)' + (res.unmapped.length ? ' — unmapped kept for the fitter: ' + res.unmapped.join(', ') : ''));
      } catch (e) {
        if (ctxRef) ctxRef.toast('Params load failed: ' + e.message);
      }
    });
  });
  fr.appendChild(file);
}

var lab = {
  title: 'Build-A-Bitch — Identity',
  hint: '<b>Identity, not expression</b> — reshape <b>who she is</b>: face proportions + body proportions as named sliders, or load a <b>measured face</b> (face-params/v1) from a photo/video. Height rides the <b>legs</b>, never a whole-model stretch.',
  enter: function (ctx) {
    ctxRef = ctx; model = ctx.model;
    values = defaultParams();
    if (!model) { ctx.toast('Load a model first'); return; }
    var d = collect();
    apply();
    if (controlsEl) buildUI(controlsEl, d);
    if (window.RigCore && Lab.boxOf) {
      model.updateMatrixWorld(true);
      var bb = Lab.boxOf(model);
      var h = bb.max.y - bb.min.y, c = bb.getCenter(new ctx.THREE.Vector3());
      ctx.controls.target.set(c.x, bb.max.y - h * 0.12, c.z);
      ctx.camera.position.set(c.x + h * 0.05, bb.max.y - h * 0.1, c.z + h * 0.5);
      ctx.controls.update();
    }
    ctx.toast(morphMap.length ? 'Identity: ' + morphMap.length + ' morphs driven' : 'Identity: bones only / no match');
  },
  exit: function () {
    snapshot.forEach(function (s) { s.mesh.morphTargetInfluences[s.index] = s.value; });
    boneSnapshot.forEach(function (s) { s.bone.scale.y = s.y; });
    morphMap = []; snapshot = []; boneSnapshot = []; legBones = []; spineBones = [];
    model = null; ctxRef = null;
  },
  buildControls: function (el) { controlsEl = el; if (model) buildUI(el); else UI.note(el, 'Load a model, then open this lab.'); },
  update: function () {}
};
lab._state = function () {
  return { morphs: morphMap.length, legBones: legBones.length, spineBones: spineBones.length,
    active: Object.keys(activeSet), values: Object.assign({}, values) };
};
Lab.labs.buildabitch = lab;
})();
