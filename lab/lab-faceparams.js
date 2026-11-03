/* Physics Playground — LAB: Face Parameters (Live2D-style).
 * A Live2D Cubism-style parameter panel, grounded in the owner's video
 * study: V1's extraction recovered the actual parameter set a VTuber rig
 * exposes (l2d_angle_x/y/z, l2d_eye_open_l/r, l2d_mouth_open,
 * l2d_mouth_form, l2d_brow_y — data/video-study/v1/face_params.json) and
 * V6 is a Cubism editor close-up of eye blend-shape authoring.
 * Each parameter drives the character live, the way Cubism drives
 * deformers: through FaceCore ARKit channels resolved onto the model's
 * morph targets (plus a supplementary resolver for the custom morph
 * naming the collected models ship — Mouth.Open.Main, Eye.Close.L,
 * Brow.Up.R, Smile/Frown...), and through HumanoidCore bones for the
 * angle / eyeball / jaw parameters. Models with no face morphs fall back
 * to bone-only driving; models with neither get an honest "no face rig"
 * state instead of dead sliders.
 * The Face / Visemes lab (lab-face.js) is the expression + audio layer;
 * this panel is the parameter layer underneath it. */
(function () {
'use strict';

/* ---------- pure core (testable without DOM) ---------- */
/* Live2D parameter set: id, label, min, max, default. Angles in degrees
 * (Cubism convention), everything else unit ranges. */
var PARAMS = [
  { id: 'angleX', label: 'Angle X (head yaw)', min: -30, max: 30, def: 0 },
  { id: 'angleY', label: 'Angle Y (head pitch)', min: -30, max: 30, def: 0 },
  { id: 'angleZ', label: 'Angle Z (head roll)', min: -30, max: 30, def: 0 },
  { id: 'bodyAngleX', label: 'Body Angle X', min: -10, max: 10, def: 0 },
  { id: 'eyeLOpen', label: 'Eye L Open', min: 0, max: 1, def: 1, step: 0.01 },
  { id: 'eyeROpen', label: 'Eye R Open', min: 0, max: 1, def: 1, step: 0.01 },
  { id: 'eyeLSmile', label: 'Eye L Smile', min: 0, max: 1, def: 0, step: 0.01 },
  { id: 'eyeRSmile', label: 'Eye R Smile', min: 0, max: 1, def: 0, step: 0.01 },
  { id: 'eyeBallX', label: 'Eyeball X', min: -1, max: 1, def: 0, step: 0.01 },
  { id: 'eyeBallY', label: 'Eyeball Y', min: -1, max: 1, def: 0, step: 0.01 },
  { id: 'browLY', label: 'Brow L Y', min: -1, max: 1, def: 0, step: 0.01 },
  { id: 'browRY', label: 'Brow R Y', min: -1, max: 1, def: 0, step: 0.01 },
  { id: 'browLForm', label: 'Brow L Form', min: -1, max: 1, def: 0, step: 0.01 },
  { id: 'browRForm', label: 'Brow R Form', min: -1, max: 1, def: 0, step: 0.01 },
  { id: 'mouthForm', label: 'Mouth Form', min: -1, max: 1, def: 0, step: 0.01 },
  { id: 'mouthOpenY', label: 'Mouth Open Y', min: 0, max: 1, def: 0, step: 0.01 },
  { id: 'cheek', label: 'Cheek', min: 0, max: 1, def: 0, step: 0.01 },
  { id: 'breath', label: 'Breath', min: 0, max: 1, def: 0, step: 0.01 }
];
var PARAM_BY_ID = {};
PARAMS.forEach(function (p) { PARAM_BY_ID[p.id] = p; });
function defaultParams() {
  var o = {};
  PARAMS.forEach(function (p) { o[p.id] = p.def; });
  return o;
}
/* params -> ARKit channel weights (FaceCore channel names). */
function paramsToChannels(p) {
  var w = {};
  function add(ch, v) { if (v > 0.001) w[ch] = Math.min(1, (w[ch] || 0) + v); }
  add('eyeBlinkLeft', 1 - p.eyeLOpen);
  add('eyeBlinkRight', 1 - p.eyeROpen);
  add('eyeSquintLeft', p.eyeLSmile * 0.8);
  add('eyeSquintRight', p.eyeRSmile * 0.8);
  add('cheekSquintLeft', p.eyeLSmile * 0.45 + p.cheek * 0.4);
  add('cheekSquintRight', p.eyeRSmile * 0.45 + p.cheek * 0.4);
  if (p.eyeBallX > 0) { add('eyeLookOutLeft', p.eyeBallX); add('eyeLookInRight', p.eyeBallX); }
  if (p.eyeBallX < 0) { add('eyeLookInLeft', -p.eyeBallX); add('eyeLookOutRight', -p.eyeBallX); }
  if (p.eyeBallY > 0) { add('eyeLookUpLeft', p.eyeBallY); add('eyeLookUpRight', p.eyeBallY); }
  if (p.eyeBallY < 0) { add('eyeLookDownLeft', -p.eyeBallY); add('eyeLookDownRight', -p.eyeBallY); }
  add('browInnerUp', Math.max(0, p.browLY + p.browRY) * 0.5 + Math.max(0, p.browLForm + p.browRForm) * 0.2);
  add('browDownLeft', Math.max(0, -p.browLY) + Math.max(0, -p.browLForm) * 0.8);
  add('browDownRight', Math.max(0, -p.browRY) + Math.max(0, -p.browRForm) * 0.8);
  add('browOuterUpLeft', Math.max(0, p.browLForm) * 0.6);
  add('browOuterUpRight', Math.max(0, p.browRForm) * 0.6);
  if (p.mouthForm > 0) { add('mouthSmileLeft', p.mouthForm); add('mouthSmileRight', p.mouthForm); }
  if (p.mouthForm < 0) { add('mouthFrownLeft', -p.mouthForm); add('mouthFrownRight', -p.mouthForm); }
  add('jawOpen', p.mouthOpenY);
  add('cheekPuff', p.cheek * 0.6);
  return w;
}
/* Expression presets expressed as parameter values (Cubism-style). */
var PRESETS = {
  Neutral: {},
  Smile: { mouthForm: 0.9, eyeLSmile: 0.55, eyeRSmile: 0.55, cheek: 0.45, browLY: 0.15, browRY: 0.15 },
  Surprise: { browLY: 0.9, browRY: 0.9, browLForm: 0.5, browRForm: 0.5, mouthOpenY: 0.5, eyeLOpen: 1, eyeROpen: 1 },
  Angry: { browLY: -0.7, browRY: -0.7, browLForm: -0.9, browRForm: -0.9, mouthForm: -0.55, mouthOpenY: 0.12 },
  Sad: { browLY: 0.55, browRY: 0.55, browLForm: 0.35, browRForm: 0.35, mouthForm: -0.8, eyeLSmile: 0.1, eyeRSmile: 0.1 },
  Blink: { eyeLOpen: 0, eyeROpen: 0 },
  'Aah': { mouthOpenY: 0.95, browLY: 0.3, browRY: 0.3 }
};
/* Supplementary morph-name resolver for the naming schemes the collected
 * models actually ship (FaceCore.resolve covers ARKit/VRM/Genesis names;
 * this adds the custom sets: Mouth.Open.Main, Eye.Close.L.001, Smile.001,
 * Brow.Worry.R...). Input/output mirror FaceCore: names[] -> {channel:
 * [{i, w}]} with per-morph weights, explicit names always excluded. */
function normName(n) {
  return String(n).toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '').replace(/(_001|_01)$/, '');
}
var EXTRA_PATTERNS = [
  [/^mouth_open_main$/, 'jawOpen', 1], [/^mouth_open_wide$/, 'jawOpen', 0.8],
  [/^mouth_open_ex$/, 'jawOpen', 0.9], [/^mouth_open_teeth$/, 'jawOpen', 0.45],
  [/^mouth_open_o$/, 'mouthFunnel', 1],
  [/^smile$/, 'mouthSmileLeft', 1], [/^smile$/, 'mouthSmileRight', 1],
  [/^smirk_l$/, 'mouthSmileLeft', 0.8], [/^smirk_r$/, 'mouthSmileRight', 0.8],
  [/^frown$/, 'mouthFrownLeft', 1], [/^frown$/, 'mouthFrownRight', 1],
  [/^eye_close_l$/, 'eyeBlinkLeft', 1], [/^eye_close_r$/, 'eyeBlinkRight', 1],
  [/^eye_top_close_l$/, 'eyeBlinkLeft', 0.7], [/^eye_top_close_r$/, 'eyeBlinkRight', 0.7],
  [/^eye_bot_close_l$/, 'eyeBlinkLeft', 0.5], [/^eye_bot_close_r$/, 'eyeBlinkRight', 0.5],
  [/^eye_wide_l$/, 'eyeWideLeft', 1], [/^eye_wide_r$/, 'eyeWideRight', 1],
  [/^brow_down_l$/, 'browDownLeft', 1], [/^brow_down_r$/, 'browDownRight', 1],
  [/^brow_angry_l$/, 'browDownLeft', 0.8], [/^brow_angry_r$/, 'browDownRight', 0.8],
  [/^brow_angry_l$/, 'browInnerUp', 0.3], [/^brow_angry_r$/, 'browInnerUp', 0.3],
  [/^brow_up_l$/, 'browInnerUp', 0.7], [/^brow_up_r$/, 'browInnerUp', 0.7],
  [/^brow_up_l$/, 'browOuterUpLeft', 1], [/^brow_up_r$/, 'browOuterUpRight', 1],
  [/^brow_worry_l$/, 'browInnerUp', 1], [/^brow_worry_r$/, 'browInnerUp', 1],
  [/^cheek_inflate$/, 'cheekPuff', 1],
  [/^nostril_expand$/, 'noseSneerLeft', 0.8], [/^nostril_expand$/, 'noseSneerRight', 0.8],
  [/^mouth_stretch$/, 'mouthStretchLeft', 0.8], [/^mouth_stretch$/, 'mouthStretchRight', 0.8],
  [/^mouth_contract$/, 'mouthClose', 0.9],
  [/^mouth_up$/, 'mouthUpperUpLeft', 0.7], [/^mouth_up$/, 'mouthUpperUpRight', 0.7],
  [/^mouth_down$/, 'mouthLowerDownLeft', 0.7], [/^mouth_down$/, 'mouthLowerDownRight', 0.7]
];
function resolveExtra(names, isExplicit) {
  var out = {};
  names.forEach(function (n, i) {
    if (n == null || (isExplicit && isExplicit(n))) return;
    var nn = normName(n);
    EXTRA_PATTERNS.forEach(function (pat) {
      if (pat[0].test(nn)) {
        (out[pat[1]] = out[pat[1]] || []).push({ i: i, w: pat[2] });
      }
    });
  });
  return out;
}

var FaceParamsCore = {
  PARAMS: PARAMS, PRESETS: PRESETS, defaultParams: defaultParams,
  paramsToChannels: paramsToChannels, resolveExtra: resolveExtra, normName: normName
};
if (typeof module === 'object' && module.exports) module.exports = FaceParamsCore;
if (typeof window !== 'undefined') window.FaceParamsCore = FaceParamsCore;
if (typeof window === 'undefined' || !window.PhysicsLab || !window.FaceCore) return;

var Lab = window.PhysicsLab;
var F = window.FaceCore;
var HC = window.HumanoidCore || null;
var UI = Lab.ui;
var D2R = Math.PI / 180;

var model = null, ctxRef = null, controlsEl = null;
var params = defaultParams();
var morphDrivers = [];   // {mesh, channelMap: {ch: [{i,w}]}} merged FaceCore+extra
var snapshot = [];        // {mesh, index, value}
var bones = {};           // head/neck/chest/spine/jaw/eyeL/eyeR -> {bone, rest: Euler}
var elapsed = 0;
var sliders = {};         // param id -> slider handle
var statusNote = null;

function collectMorphs() {
  morphDrivers = []; snapshot = [];
  if (!model) return;
  model.traverse(function (o) {
    if (!o.isMesh || !o.morphTargetInfluences || !o.morphTargetInfluences.length) return;
    var names = [];
    if (o.morphTargetDictionary) Object.keys(o.morphTargetDictionary).forEach(function (n) { names[o.morphTargetDictionary[n]] = n; });
    var map = {};
    var std = F.resolve(names);
    Object.keys(std).forEach(function (ch) { map[ch] = [{ i: std[ch], w: 1 }]; });
    var extra = resolveExtra(names, F.isExplicit);
    Object.keys(extra).forEach(function (ch) {
      map[ch] = (map[ch] || []).concat(extra[ch]);
    });
    if (!Object.keys(map).length) return;
    morphDrivers.push({ mesh: o, map: map });
    var seen = {};
    Object.keys(map).forEach(function (ch) {
      map[ch].forEach(function (e) {
        if (seen[e.i]) return;
        seen[e.i] = 1;
        snapshot.push({ mesh: o, index: e.i, value: o.morphTargetInfluences[e.i] });
      });
    });
  });
}
function channelCount() {
  var s = {};
  morphDrivers.forEach(function (md) { Object.keys(md.map).forEach(function (ch) { s[ch] = 1; }); });
  return Object.keys(s).length;
}
function collectBones() {
  bones = {};
  if (!model) return;
  var humanoid = HC ? HC.resolve(model) : {};
  ['head', 'neck', 'chest', 'spine', 'jaw', 'leftEye', 'rightEye'].forEach(function (k) {
    if (humanoid[k]) bones[k] = { bone: humanoid[k], rest: humanoid[k].rotation.clone() };
  });
  /* eyeball bones under custom names (Eye.L / Eye.R on Essi-style rigs) */
  if (!bones.leftEye || !bones.rightEye) {
    model.traverse(function (o) {
      if (!o.isBone) return;
      var n = o.name;
      if (/^(eye|eyeball)[._ ]?l$/i.test(n) && !bones.leftEye) bones.leftEye = { bone: o, rest: o.rotation.clone() };
      if (/^(eye|eyeball)[._ ]?r$/i.test(n) && !bones.rightEye) bones.rightEye = { bone: o, rest: o.rotation.clone() };
    });
  }
}
function applyParams() {
  var w = paramsToChannels(params);
  morphDrivers.forEach(function (md) {
    Object.keys(md.map).forEach(function (ch) {
      var v = w[ch] || 0;
      md.map[ch].forEach(function (e) { md.mesh.morphTargetInfluences[e.i] = Math.min(1.5, v * e.w); });
    });
  });
  /* bones: Live2D angles are head-led, neck follows at 40%, body at chest */
  function rot(key, x, y, z) {
    var b = bones[key];
    if (!b) return;
    b.bone.rotation.set(b.rest.x + x, b.rest.y + y, b.rest.z + z);
  }
  var hx = -params.angleY * D2R, hy = -params.angleX * D2R, hz = -params.angleZ * D2R;
  rot('head', hx * 0.7, hy * 0.7, hz * 0.7);
  rot('neck', hx * 0.3, hy * 0.3, hz * 0.3);
  rot('chest', 0, -params.bodyAngleX * D2R * 0.6, 0);
  rot('spine', 0, -params.bodyAngleX * D2R * 0.4, 0);
  if (bones.jaw) rot('jaw', params.mouthOpenY * 0.5, 0, 0);
  var ex = -params.eyeBallX * 0.45, ey = -params.eyeBallY * 0.3;
  if (bones.leftEye) rot('leftEye', ey, ex, 0);
  if (bones.rightEye) rot('rightEye', ey, ex, 0);
}
function breathTick(dt) {
  if (!bones.chest || params.breath <= 0) return;
  var b = bones.chest;
  var s = Math.sin(elapsed * 1.6) * 0.02 * params.breath;
  b.bone.rotation.x = b.rest.x + s;
}
function setParam(id, v) {
  params[id] = v;
  if (sliders[id]) sliders[id].set(v);
  applyParams();
}
function applyPreset(name) {
  params = defaultParams();
  var p = PRESETS[name] || {};
  Object.keys(p).forEach(function (k) { params[k] = p[k]; });
  Object.keys(sliders).forEach(function (id) { sliders[id].set(params[id]); });
  applyParams();
}

function buildUI(el) {
  el.innerHTML = '';
  sliders = {};
  if (!model) { UI.note(el, 'Loading model…'); return; }
  var nCh = channelCount(), boneKeys = Object.keys(bones);
  if (statusNote) statusNote.textContent = '';
  if (!nCh && !boneKeys.length) {
    UI.note(el, 'No face rig on this model — no ARKit/custom face morphs and no head, jaw or eye bones were found. The parameter panel has nothing to drive here; try Essi (253 morphs) or a Rigify/BlenRig character.');
    return;
  }
  UI.note(el, nCh
    ? 'Driving ' + nCh + ' face channels on morph targets' + (boneKeys.length ? ' + bones: ' + boneKeys.join(', ') : '') + '. Parameters follow the Live2D set recovered in the V1 study (angle / eye open / mouth form / brow).'
    : 'No face morphs on this export — driving bones only: ' + boneKeys.join(', ') + '. (The shipped GLB kept just 2 filtered morph targets; the Blender face pipeline shapes were not in this export.)');
  var pr = UI.row(el, 'chip-row');
  Object.keys(PRESETS).forEach(function (name) {
    UI.chip(pr, name, name === 'Neutral', function () { applyPreset(name); });
  });
  PARAMS.forEach(function (p) {
    sliders[p.id] = UI.slider(el, p.label, p.min, p.max, p.step || 1, params[p.id], function (v) {
      params[p.id] = v; applyParams();
    });
  });
  var r = UI.row(el);
  UI.button(r, 'Reset parameters', function () { applyPreset('Neutral'); });
}

var lab = {
  title: 'Face Parameters',
  hint: '<b>Live2D-style parameters</b> — angles turn the head, <b>Mouth Form / Open</b> and <b>Eye Open / Smile</b> drive the face morphs live.',
  enter: function (ctx) {
    ctxRef = ctx; model = ctx.model; elapsed = 0;
    params = defaultParams();
    if (!model) { ctx.toast('Load a model first'); return; }
    collectMorphs();
    collectBones();
    applyParams();
    if (controlsEl) buildUI(controlsEl);
    /* frame the head like the Face lab does */
    if (window.RigCore && Lab.boxOf) {
      model.updateMatrixWorld(true);
      var bb = Lab.boxOf(model);
      var h = bb.max.y - bb.min.y, c = bb.getCenter(new ctx.THREE.Vector3());
      var head = bones.head ? bones.head.bone : null;
      var hp = head ? head.getWorldPosition(new ctx.THREE.Vector3()) : null;
      var ty = hp && hp.y > bb.min.y + h * 0.6 ? hp.y + h * 0.03 : bb.max.y - h * 0.1;
      var tx = hp && Math.abs(hp.x - c.x) < h * 0.2 ? hp.x : c.x;
      var tz = hp && Math.abs(hp.z - c.z) < h * 0.2 ? hp.z : c.z;
      ctx.controls.target.set(tx, ty, tz);
      ctx.camera.position.set(tx + h * 0.06, ty + h * 0.02, tz + h * 0.42);
      ctx.controls.update();
    }
    ctx.toast(channelCount() ? channelCount() + ' face channels' : 'Face: bone-driven only');
  },
  exit: function () {
    snapshot.forEach(function (s) { s.mesh.morphTargetInfluences[s.index] = s.value; });
    Object.keys(bones).forEach(function (k) { bones[k].bone.rotation.copy(bones[k].rest); });
    morphDrivers = []; snapshot = []; bones = {};
    model = null; ctxRef = null;
  },
  buildControls: function (el) { controlsEl = el; buildUI(el); },
  update: function (dt) { elapsed += dt; breathTick(dt); }
};
lab._state = function () {
  return {
    channels: channelCount(), meshes: morphDrivers.length,
    bones: Object.keys(bones), params: Object.assign({}, params),
    noFaceRig: channelCount() === 0 && !Object.keys(bones).length
  };
};
lab.setParam = setParam;
lab.applyPreset = applyPreset;
Lab.labs.faceparams = lab;
})();
