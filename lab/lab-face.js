/* Physics Playground — LAB: Face / Visemes.
 * FACS/ARKit-52 expression layer + audio-driven visemes (lab/core/face.js),
 * ported from the facial systems of the owner's React sims (FACS morph
 * drivers, formant-to-viseme mapping, ARKit-52 expression stage).
 * Drives morph targets when the export has them (ARKit / VRM / alias names)
 * and falls back to facial bones (jaw / mouth, lids, brows, eyes) otherwise.
 * Explicit/anatomical morphs are never exposed. */
(function () {
'use strict';
if (!window.PhysicsLab || !window.FaceCore) return;
var Lab = window.PhysicsLab, F = window.FaceCore, THREE = window.THREE;

var model = null, _ctx = null, controlsEl = null;
var morphMeshes = [];   // {mesh, names[], map{channel:index}}
var faceBones = {};     // id -> {bone, label, rest:Euler}
var manual = {};        // channel -> weight from sliders
var current = {};       // smoothed applied weights
var expression = 'Neutral', viseme = 'sil', vLevel = 0;
var audio = null;       // {ctx, analyser, src, stop(), kind}
var mags = null;
var cam = null;         // {video, stream} while MediaPipe tracking runs
var camWeights = null;  // latest ARKit weights from the face landmarker
var ui = {};

var FACE_RES = [
  { id: 'jaw',   re: /jaw/i, not: /c_|ret|track|lowerteeth/i },
  { id: 'mouth', re: /^mouth$|mouth/i, not: /corner|c_/i },
  { id: 'eyeL',  re: /eye.*(l$|_l\b|left)|(^|_)l_?.*eye|eyel/i, not: /lid|brow|track|ref|master/i },
  { id: 'eyeR',  re: /eye.*(r$|_r\b|right)|(^|_)r_?.*eye|eyer/i, not: /lid|brow|track|ref|master/i },
  { id: 'lidL',  re: /lid.*(l$|left)/i }, { id: 'lidR', re: /lid.*(r$|right)/i },
  { id: 'browL', re: /brow.*(l$|left)/i }, { id: 'browR', re: /brow.*(r$|right)/i },
  { id: 'brow',  re: /eyebrow_?control|^brow/i }
];
function findBone(bones, def) {
  var c = bones.filter(function (b) { return def.re.test(b.name) && !(def.not && def.not.test(b.name)) && !/pole|target|_ik|ik_|^MCH|^ORG|^VIS/i.test(b.name); });
  c.sort(function (a, b) { return (a.name.indexOf('DEF-') === 0 ? 0 : 1) - (b.name.indexOf('DEF-') === 0 ? 0 : 1) || a.name.length - b.name.length; });
  return c[0] || null;
}
/* bone fallback: ARKit weights -> local rotation offsets (radians) */
function boneTargets(w) {
  var jaw = Math.max(w.jawOpen || 0, (w.mouthFunnel || 0) * 0.3);
  return {
    jaw: [jaw * 0.45, 0], mouth: [jaw * 0.35, 0],
    lidL: [(w.eyeBlinkLeft || 0) * 0.6 - (w.eyeWideLeft || 0) * 0.15, 0],
    lidR: [(w.eyeBlinkRight || 0) * 0.6 - (w.eyeWideRight || 0) * 0.15, 0],
    browL: [((w.browDownLeft || 0) - (w.browInnerUp || 0) - (w.browOuterUpLeft || 0)) * 0.15, 0],
    browR: [((w.browDownRight || 0) - (w.browInnerUp || 0) - (w.browOuterUpRight || 0)) * 0.15, 0],
    brow: [((w.browDownLeft || 0) - (w.browInnerUp || 0)) * 0.15, 0],
    eyeL: [((w.eyeLookDownLeft || 0) - (w.eyeLookUpLeft || 0)) * 0.35, ((w.eyeLookInLeft || 0) - (w.eyeLookOutLeft || 0)) * 0.35],
    eyeR: [((w.eyeLookDownRight || 0) - (w.eyeLookUpRight || 0)) * 0.35, ((w.eyeLookOutRight || 0) - (w.eyeLookInRight || 0)) * 0.35]
  };
}
function targetWeights() {
  var k;
  /* Top-50 wiring: while MediaPipe camera tracking is live, its ARKit
   * blendshapes drive the face directly (manual channels still layer). */
  if (camWeights) {
    var w = {};
    for (k in camWeights) w[k] = camWeights[k];
    for (k in manual) if (manual[k]) w[k] = Math.min(1, (w[k] || 0) + manual[k]);
    return w;
  }
  var w2 = F.mix(expression, viseme, vLevel);
  for (k in manual) if (manual[k]) w2[k] = Math.min(1, (w2[k] || 0) + manual[k]);
  return w2;
}
function apply(dt) {
  var w = targetWeights(), a = Math.min(1, dt * 18), k;
  F.ARKIT.forEach(function (ch) { current[ch] = (current[ch] || 0) + ((w[ch] || 0) - (current[ch] || 0)) * a; });
  morphMeshes.forEach(function (mm) { for (k in mm.map) mm.mesh.morphTargetInfluences[mm.map[k]] = current[k] || 0; });
  var bt = boneTargets(current);
  Object.keys(faceBones).forEach(function (id) {
    var fb = faceBones[id], t = bt[id] || [0, 0];
    fb.bone.rotation.set(fb.rest.x + t[0], fb.rest.y + t[1], fb.rest.z);
  });
}
function coverage() {
  var morph = {}, bones = Object.keys(faceBones);
  morphMeshes.forEach(function (mm) { Object.keys(mm.map).forEach(function (k) { morph[k] = 1; }); });
  return { morph: Object.keys(morph).length, bones: bones };
}

/* ---------- audio ---------- */
function stopAudio() {
  if (!audio) return;
  try { audio.stop(); } catch (e) {}
  try { audio.ctx.close(); } catch (e) {}
  audio = null; viseme = 'sil'; vLevel = 0;
  if (ui.src) Array.prototype.forEach.call(ui.src.querySelectorAll('button'), function (b) { b.classList.remove('is-active'); });
}
function newAudio(kind) {
  stopAudio();
  var AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) { _ctx && _ctx.toast('Web Audio not supported'); return null; }
  var ac = new AC(), an = ac.createAnalyser();
  an.fftSize = 2048; an.smoothingTimeConstant = 0.5;
  mags = new Float32Array(an.frequencyBinCount);
  audio = { ctx: ac, analyser: an, kind: kind, stop: function () {} };
  return audio;
}
/* Demo voice: glottal sawtooth through two formant band-passes, cycling
 * vowels — works without a mic, so visemes can be tested anywhere. */
function demoVoice() {
  var A = newAudio('demo'); if (!A) return;
  var ac = A.ctx, src = ac.createOscillator(); src.type = 'sawtooth'; src.frequency.value = 165;
  var f1 = ac.createBiquadFilter(), f2 = ac.createBiquadFilter(); f1.type = f2.type = 'bandpass'; f1.Q.value = 8; f2.Q.value = 10;
  var g = ac.createGain(), out = ac.createGain(); out.gain.value = 0.25;
  src.connect(f1); src.connect(f2); f1.connect(g); f2.connect(g); g.connect(A.analyser); g.connect(out); out.connect(ac.destination);
  var seq = ['aa', 'E', 'ih', 'oh', 'ou', 'sil'], t = ac.currentTime + 0.05;
  for (var rep = 0; rep < 40; rep++) seq.forEach(function (v) {
    var fm = F.FORMANTS[v];
    if (fm) { f1.frequency.setValueAtTime(fm[0], t); f2.frequency.setValueAtTime(fm[1], t); g.gain.setValueAtTime(1, t); }
    else g.gain.setValueAtTime(0, t);
    src.frequency.setValueAtTime(150 + Math.random() * 40, t);
    t += 0.32;
  });
  src.start(); A.stop = function () { src.stop(); };
}
function micInput() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { _ctx.toast('Mic not available'); return; }
  navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
    var A = newAudio('mic'); if (!A) return;
    var s = A.ctx.createMediaStreamSource(stream); s.connect(A.analyser);
    A.stop = function () { stream.getTracks().forEach(function (t) { t.stop(); }); };
    markSrc('mic');
  }).catch(function () { _ctx.toast('Mic permission denied'); markSrc(null); });
}
function fileInput(file) {
  var A = newAudio('file'); if (!A) return;
  file.arrayBuffer().then(function (buf) { return A.ctx.decodeAudioData(buf); }).then(function (ab) {
    if (audio !== A) return;
    var s = A.ctx.createBufferSource(); s.buffer = ab; s.connect(A.analyser); A.analyser.connect(A.ctx.destination);
    s.onended = function () { if (audio === A) stopAudio(); };
    s.start(); A.stop = function () { s.stop(); };
    markSrc('file');
  }).catch(function () { _ctx.toast('Could not decode audio'); stopAudio(); });
}
/* ---------- camera tracking (MediaPipe Face Landmarker, vendored) ---------- */
function stopCam() {
  if (window.FaceLandmarkerPipe) FaceLandmarkerPipe.stop();
  if (cam) { cam.stream.getTracks().forEach(function (t) { t.stop(); }); cam = null; }
  camWeights = null;
  if (ui.camRow) Array.prototype.forEach.call(ui.camRow.querySelectorAll('button'), function (b) { b.classList.remove('is-active'); });
}
function startCam() {
  if (!window.FaceLandmarkerPipe) { _ctx && _ctx.toast('MediaPipe module not loaded'); return; }
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { _ctx && _ctx.toast('Camera not available'); return; }
  navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' }, audio: false }).then(function (stream) {
    var video = document.createElement('video');
    video.playsInline = true; video.muted = true; video.srcObject = stream;
    video.play();
    cam = { video: video, stream: stream };
    window.FaceLandmarkerPipe.start().catch(function () { _ctx && _ctx.toast('Face landmarker failed to load'); stopCam(); });
  }).catch(function () { _ctx && _ctx.toast('Camera permission denied'); stopCam(); });
}
function markSrc(kind) {
  if (!ui.src) return;
  Array.prototype.forEach.call(ui.src.querySelectorAll('button'), function (b) { b.classList.toggle('is-active', b.dataset.src === kind); });
}
function readAudio() {
  if (!audio) return;
  var db = new Float32Array(mags.length);
  audio.analyser.getFloatFrequencyData(db);
  for (var i = 0; i < db.length; i++) mags[i] = isFinite(db[i]) ? Math.pow(10, db[i] / 20) * 4 : 0;
  var r = F.estimate(mags, audio.ctx.sampleRate, 0.02);
  viseme = r.viseme; vLevel = Math.min(1, r.level * 20);
}

/* ---------- UI ---------- */
function buildControls(el) {
  var U = Lab.ui;
  el.innerHTML = '';
  ui = {};
  if (!model) { U.note(el, 'Loading model…'); return; }
  var cov = coverage();
  U.note(el, 'ARKit-52: ' + cov.morph + ' channels on morph targets' + (cov.bones.length ? ' · bone fallback: ' + cov.bones.join(', ') : '') + '.');
  /* expressions */
  var h1 = document.createElement('div'); h1.className = 'lab-sub'; h1.textContent = 'Expression'; el.appendChild(h1);
  var er = U.row(el, 'chip-row');
  ui.expr = {};
  Object.keys(F.EXPRESSIONS).forEach(function (n) {
    ui.expr[n] = U.chip(er, n, n === expression, function () {
      expression = n;
      Object.keys(ui.expr).forEach(function (k) { ui.expr[k].classList.toggle('is-active', k === n); });
    });
    ui.expr[n].dataset.expr = n;
  });
  /* visemes */
  var h2 = document.createElement('div'); h2.className = 'lab-sub'; h2.textContent = 'Lip-sync (visemes)'; el.appendChild(h2);
  ui.src = U.row(el, 'chip-row');
  [['demo', 'Demo voice'], ['mic', 'Mic'], ['file', 'Audio file']].forEach(function (s) {
    var b = U.chip(ui.src, s[1], false, function () {
      if (audio && audio.kind === s[0]) { stopAudio(); return; }
      if (s[0] === 'demo') { demoVoice(); markSrc('demo'); }
      else if (s[0] === 'mic') micInput();
      else ui.file.click();
    });
    b.dataset.src = s[0];
  });
  ui.file = document.createElement('input'); ui.file.type = 'file'; ui.file.accept = 'audio/*'; ui.file.hidden = true;
  ui.file.addEventListener('change', function () { if (ui.file.files[0]) fileInput(ui.file.files[0]); ui.file.value = ''; });
  el.appendChild(ui.file);
  /* face tracking source: camera -> MediaPipe ARKit blendshapes */
  var h2b = document.createElement('div'); h2b.className = 'lab-sub'; h2b.textContent = 'Face tracking (MediaPipe)'; el.appendChild(h2b);
  ui.camRow = U.row(el, 'chip-row');
  var camChip = U.chip(ui.camRow, 'Camera tracking', !!cam, function (on) {
    if (on) startCam(); else stopCam();
  });
  camChip.dataset.src = 'camera';
  var meter = document.createElement('div'); meter.className = 'vis-meter';
  meter.innerHTML = '<span class="vis-name">sil</span><span class="vis-bar"><i></i></span>';
  el.appendChild(meter); ui.vName = meter.querySelector('.vis-name'); ui.vBar = meter.querySelector('i');
  var vr = U.row(el, 'chip-row');
  Object.keys(F.VISEMES).forEach(function (v) {
    U.chip(vr, v, false, function (on, b) {
      stopAudio(); viseme = v; vLevel = 1;
      setTimeout(function () { b.classList.remove('is-active'); }, 350);
      setTimeout(function () { if (!audio && viseme === v) viseme = 'sil'; }, 600);
    }).dataset.vis = v;
  });
  /* manual channels */
  var h3 = document.createElement('div'); h3.className = 'lab-sub'; h3.textContent = 'Channels'; el.appendChild(h3);
  ['jawOpen', 'eyeBlinkLeft', 'eyeBlinkRight', 'browInnerUp', 'mouthSmileLeft', 'mouthSmileRight', 'mouthFunnel', 'eyeLookUpLeft', 'eyeLookInLeft'].forEach(function (ch) {
    U.slider(el, ch, 0, 1, 0.01, manual[ch] || 0, function (v) { manual[ch] = v; });
  });
  /* other (non-ARKit, non-explicit) morphs from the export */
  var extra = [];
  morphMeshes.forEach(function (mm) {
    var used = {}; Object.keys(mm.map).forEach(function (k) { used[mm.map[k]] = 1; });
    mm.names.forEach(function (n, i) { if (!used[i] && n && !F.isExplicit(n)) extra.push({ mesh: mm.mesh, i: i, n: n }); });
  });
  if (extra.length) {
    var h4 = document.createElement('div'); h4.className = 'lab-sub'; h4.textContent = 'Other shape keys'; el.appendChild(h4);
    extra.forEach(function (x) { U.slider(el, x.n, 0, 1, 0.01, x.mesh.morphTargetInfluences[x.i], function (v) { x.mesh.morphTargetInfluences[x.i] = v; }); });
  }
  var r = U.row(el);
  U.button(r, 'Reset face', function () {
    stopAudio(); manual = {}; expression = 'Neutral'; viseme = 'sil';
    extra.forEach(function (x) { x.mesh.morphTargetInfluences[x.i] = 0; });
    buildControls(el);
  });
}

var lab = {
  title: 'Face / Visemes',
  hint: '<b>Pick an expression</b>, tap a <b>viseme</b>, or play the <b>Demo voice</b> / mic / audio file for live lip-sync.',
  enter: function (ctx) {
    _ctx = ctx; model = ctx.model; morphMeshes = []; faceBones = {}; current = {};
    if (!model) { ctx.toast('Load a model first'); return; }
    model.traverse(function (o) {
      if (o.isMesh && o.morphTargetInfluences && o.morphTargetInfluences.length) {
        var names = [];
        if (o.morphTargetDictionary) Object.keys(o.morphTargetDictionary).forEach(function (n) { names[o.morphTargetDictionary[n]] = n; });
        morphMeshes.push({ mesh: o, names: names, map: F.resolve(names) });
      }
    });
    var bones = []; model.traverse(function (o) { if (o.isBone) bones.push(o); });
    var used = {};
    FACE_RES.forEach(function (d) {
      var b = findBone(bones, d);
      if (b && !used[b.uuid]) { used[b.uuid] = 1; faceBones[d.id] = { bone: b, rest: b.rotation.clone() }; }
    });
    if (faceBones.mouth && faceBones.jaw) delete faceBones.mouth;
    /* frame the head: top of the body box (robust to flattened rigs) */
    model.updateMatrixWorld(true);
    var bb = Lab.boxOf ? Lab.boxOf(model) : new THREE.Box3().setFromObject(model);
    var h = bb.max.y - bb.min.y, c = bb.getCenter(new THREE.Vector3());
    var head = bones.filter(function (b) { return window.RigCore && window.RigCore.classify(b.name) === 'head'; })[0];
    var hp = head ? head.getWorldPosition(new THREE.Vector3()) : null;
    var ty = (hp && hp.y > bb.min.y + h * 0.6 && hp.y < bb.max.y) ? hp.y + h * 0.03 : bb.max.y - h * 0.1;
    var tx = hp && Math.abs(hp.x - c.x) < h * 0.2 ? hp.x : c.x, tz = hp && Math.abs(hp.z - c.z) < h * 0.2 ? hp.z : c.z;
    ctx.controls.target.set(tx, ty, tz);
    ctx.camera.position.set(tx + h * 0.08, ty + h * 0.02, tz + h * 0.5);
    ctx.controls.update();
    if (controlsEl) buildControls(controlsEl);
  },
  exit: function () {
    stopAudio(); stopCam();
    Object.keys(faceBones).forEach(function (id) { var fb = faceBones[id]; fb.bone.rotation.copy(fb.rest); });
    morphMeshes.forEach(function (mm) { Object.keys(mm.map).forEach(function (k) { mm.mesh.morphTargetInfluences[mm.map[k]] = 0; }); });
    morphMeshes = []; faceBones = {}; model = null; _ctx = null; controlsEl = null;
  },
  buildControls: function (el) { controlsEl = el; buildControls(el); },
  update: function (dt) {
    if (!model) return;
    if (cam && window.FaceLandmarkerPipe) {
      var w = window.FaceLandmarkerPipe.poll(cam.video);
      if (w) camWeights = w;
    }
    readAudio();
    apply(dt);
    if (ui.vName) { ui.vName.textContent = viseme; ui.vBar.style.width = Math.round(vLevel * 100) + '%'; }
  }
};
lab._state = function () {
  var c = coverage();
  return { expression: expression, viseme: viseme, level: vLevel, audio: audio ? audio.kind : null, camera: !!cam, camChannels: camWeights ? Object.keys(camWeights).length : 0, morphChannels: c.morph, bones: c.bones,
    jaw: current.jawOpen || 0, brow: current.browInnerUp || 0 };
};
Lab.labs.face = lab;
})();
