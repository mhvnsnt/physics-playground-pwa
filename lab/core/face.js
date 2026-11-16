/* Physics Playground — face core: ARKit-52 channels, viseme recipes, morph
 * name resolution (ARKit / VRM / Genesis / Oculus names), and a formant-band
 * audio -> viseme estimator. Pure JS, no DOM; UMD (window.FaceCore). */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.FaceCore = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';
var ARKIT = ['eyeBlinkLeft','eyeLookDownLeft','eyeLookInLeft','eyeLookOutLeft','eyeLookUpLeft','eyeSquintLeft','eyeWideLeft',
  'eyeBlinkRight','eyeLookDownRight','eyeLookInRight','eyeLookOutRight','eyeLookUpRight','eyeSquintRight','eyeWideRight',
  'jawForward','jawLeft','jawRight','jawOpen','mouthClose','mouthFunnel','mouthPucker','mouthLeft','mouthRight',
  'mouthSmileLeft','mouthSmileRight','mouthFrownLeft','mouthFrownRight','mouthDimpleLeft','mouthDimpleRight',
  'mouthStretchLeft','mouthStretchRight','mouthRollLower','mouthRollUpper','mouthShrugLower','mouthShrugUpper',
  'mouthPressLeft','mouthPressRight','mouthLowerDownLeft','mouthLowerDownRight','mouthUpperUpLeft','mouthUpperUpRight',
  'browDownLeft','browDownRight','browInnerUp','browOuterUpLeft','browOuterUpRight','cheekPuff','cheekSquintLeft',
  'cheekSquintRight','noseSneerLeft','noseSneerRight','tongueOut'];
/* common alternative names per ARKit channel */
var ALIASES = {
  jawOpen: ['mouthopen', 'jaw_open', 'a', 'aa', 'vrc_v_aa', 'fcl_mth_a', 'viseme_aa'],
  eyeBlinkLeft: ['blink_l', 'eyeblink_l', 'blinkleft', 'fcl_eye_close_l', 'eyes_closed_l', 'eyeclosedl'],
  eyeBlinkRight: ['blink_r', 'eyeblink_r', 'blinkright', 'fcl_eye_close_r', 'eyes_closed_r', 'eyeclosedr'],
  mouthSmileLeft: ['smile_l', 'mouthsmile_l', 'fcl_mth_joy'], mouthSmileRight: ['smile_r', 'mouthsmile_r', 'fcl_mth_joy'],
  mouthFunnel: ['o', 'oh', 'viseme_o', 'fcl_mth_o'], mouthPucker: ['u', 'ou', 'viseme_u', 'fcl_mth_u'],
  mouthStretchLeft: ['e', 'viseme_e', 'fcl_mth_e'], mouthStretchRight: ['e', 'viseme_e', 'fcl_mth_e'],
  browInnerUp: ['brows_up', 'browup', 'surprised'], tongueOut: ['tongue_out']
};
/* names never exposed as controls (explicit/anatomical morphs are out of scope) */
var EXPLICIT = /puss|anus|anal|vagin|genital|penis|nipple|areola|clit|labia|erect|arous|squirt/i;
function isExplicit(name) { return EXPLICIT.test(String(name)); }
function norm(n) { return String(n).toLowerCase().replace(/^(blendshape\d*\.|shapekey_|morph_)/, '').replace(/[^a-z0-9]/g, '_').replace(/_+/g, '_').replace(/^_|_$/g, ''); }
/* morphNames: array (index -> name). Returns { channel: index } */
function resolve(morphNames) {
  var byNorm = {}, out = {};
  morphNames.forEach(function (n, i) { if (n != null && !isExplicit(n)) byNorm[norm(n)] = i; });
  ARKIT.forEach(function (ch) {
    var cands = [norm(ch)].concat(ALIASES[ch] || []);
    for (var k = 0; k < cands.length; k++) if (byNorm[cands[k]] !== undefined) { out[ch] = byNorm[cands[k]]; break; }
  });
  return out;
}
/* Oculus-style visemes -> ARKit weights */
var VISEMES = {
  sil: {}, PP: { mouthClose: 0.6, mouthPressLeft: 0.4, mouthPressRight: 0.4 },
  FF: { mouthRollLower: 0.5, jawOpen: 0.08 }, TH: { jawOpen: 0.15, tongueOut: 0.3 },
  DD: { jawOpen: 0.2 }, kk: { jawOpen: 0.25, mouthStretchLeft: 0.2, mouthStretchRight: 0.2 },
  CH: { jawOpen: 0.15, mouthFunnel: 0.4 }, SS: { jawOpen: 0.08, mouthStretchLeft: 0.4, mouthStretchRight: 0.4 },
  nn: { jawOpen: 0.15 }, RR: { jawOpen: 0.2, mouthPucker: 0.3 },
  aa: { jawOpen: 0.7 }, E: { jawOpen: 0.35, mouthStretchLeft: 0.5, mouthStretchRight: 0.5 },
  ih: { jawOpen: 0.25, mouthSmileLeft: 0.3, mouthSmileRight: 0.3 }, oh: { jawOpen: 0.5, mouthFunnel: 0.7 },
  ou: { jawOpen: 0.25, mouthPucker: 0.9 }
};
var EXPRESSIONS = {
  Neutral: {},
  Smile: { mouthSmileLeft: 0.9, mouthSmileRight: 0.9, cheekSquintLeft: 0.5, cheekSquintRight: 0.5, eyeSquintLeft: 0.3, eyeSquintRight: 0.3 },
  Surprise: { browInnerUp: 1, browOuterUpLeft: 0.8, browOuterUpRight: 0.8, eyeWideLeft: 0.8, eyeWideRight: 0.8, jawOpen: 0.45 },
  Angry: { browDownLeft: 1, browDownRight: 1, noseSneerLeft: 0.6, noseSneerRight: 0.6, mouthFrownLeft: 0.5, mouthFrownRight: 0.5, jawOpen: 0.1 },
  Sad: { browInnerUp: 0.7, mouthFrownLeft: 0.8, mouthFrownRight: 0.8, eyeSquintLeft: 0.2, eyeSquintRight: 0.2 },
  Blink: { eyeBlinkLeft: 1, eyeBlinkRight: 1 },
  Pain: { browDownLeft: 0.6, browDownRight: 0.6, browInnerUp: 0.6, eyeSquintLeft: 0.9, eyeSquintRight: 0.9, mouthStretchLeft: 0.7, mouthStretchRight: 0.7, jawOpen: 0.3 }
};
/* Formant-band estimator: mags = linear magnitude spectrum (0..sampleRate/2).
 * Returns { viseme, level, weights: {aa,E,ih,oh,ou} } using F1/F2 band energy. */
/* Formants (Hz) per vowel viseme (estimator templates + demo voice synth) */
var FORMANTS = { aa: [800, 1200], E: [500, 1900], ih: [300, 2300], oh: [500, 850], ou: [320, 800] };
function band(mags, sr, lo, hi) {
  var n = mags.length, hz = sr / 2 / n, a = Math.max(0, Math.floor(lo / hz)), b = Math.min(n - 1, Math.ceil(hi / hz)), s = 0;
  for (var i = a; i <= b; i++) s += mags[i];
  return s / Math.max(1, b - a + 1);
}
function estimate(mags, sr, gate) {
  var total = band(mags, sr, 80, 4000), level = Math.min(1, total * 8);
  if (level < (gate == null ? 0.05 : gate)) return { viseme: 'sil', level: level, weights: {} };
  /* template match: energy at each vowel's F1 and F2 (narrow bands) */
  var sc = {};
  Object.keys(FORMANTS).forEach(function (k) {
    var f = FORMANTS[k];
    sc[k] = Math.sqrt(band(mags, sr, f[0] - 90, f[0] + 90) * band(mags, sr, f[1] - 150, f[1] + 150));
  });
  var best = 'aa', bv = -1e9, sum = 0, k;
  for (k in sc) { sc[k] = Math.max(0, sc[k]); sum += sc[k]; if (sc[k] > bv) { bv = sc[k]; best = k; } }
  var w = {}; for (k in sc) w[k] = sum ? sc[k] / sum : 0;
  return { viseme: best, level: level, weights: w };
}
/* Mix viseme + expression into ARKit weights (clamped). */
function mix(expression, viseme, level) {
  var out = {}, k, e = EXPRESSIONS[expression] || {}, v = VISEMES[viseme] || {};
  for (k in e) out[k] = e[k];
  for (k in v) out[k] = Math.min(1, (out[k] || 0) + v[k] * (level == null ? 1 : level));
  return out;
}
return { ARKIT: ARKIT, VISEMES: VISEMES, EXPRESSIONS: EXPRESSIONS, FORMANTS: FORMANTS, resolve: resolve, isExplicit: isExplicit, estimate: estimate, mix: mix };
}));
