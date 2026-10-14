/* Physics Playground — LAB: Face / Visemes.
 * Port of the facial systems of the two React sims (FACS morph-target
 * drivers + formant-to-viseme mapping of funnel-and-rod; the ARKit-52
 * facial-morph expression stage of physics-sandbox-playground),
 * reimplemented natively: if the model has morph targets we expose one
 * slider per target; otherwise we pose facial bones directly and offer
 * viseme presets (A E I O U M Rest) built from jaw/mouth bone poses.
 * (Our GLB exports strip morphs, so bone posing is the live path.) */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var model = null, _ctx = null;
var morphMeshes = [];   // [{mesh, names[], sliders[]}]
var faceBones = [];     // [{bone, label, sx, sy}]
var sliders = [];       // all slider handles for presets/reset

var FACE_RES = [
  { id: 'jaw',   label: 'Jaw',    re: /jaw/i },
  { id: 'eyeL',  label: 'Eye L',  re: /eye[^a-z]*\.?l/i, not: /lid/i },
  { id: 'eyeR',  label: 'Eye R',  re: /eye[^a-z]*\.?r/i, not: /lid/i },
  { id: 'lidL',  label: 'Lid L',  re: /lid[^a-z]*\.?l|eyelid[^a-z]*\.?l/i },
  { id: 'lidR',  label: 'Lid R',  re: /lid[^a-z]*\.?r|eyelid[^a-z]*\.?r/i },
  { id: 'browL', label: 'Brow L', re: /brow[^a-z]*\.?l/i },
  { id: 'browR', label: 'Brow R', re: /brow[^a-z]*\.?r/i },
  { id: 'mouth', label: 'Mouth',  re: /mouth|lip/i },
  { id: 'cheek', label: 'Cheek',  re: /cheek/i },
  { id: 'tongue',label: 'Tongue', re: /tongue/i }
];

/* viseme presets as {faceBoneId: [rotX, rotY]} */
var VISEMES = {
  'A':    { jaw: [0.48, 0], mouth: [0.1, 0] },
  'E':    { jaw: [0.20, 0], mouth: [0.05, 0] },
  'I':    { jaw: [0.13, 0], mouth: [0.03, 0] },
  'O':    { jaw: [0.36, 0], mouth: [0.12, 0] },
  'U':    { jaw: [0.24, 0], mouth: [0.08, 0] },
  'M':    { jaw: [0.0, 0],  mouth: [0, 0] },
  'Rest': {}
};

function collectBones(root) {
  var out = [];
  root.traverse(function (o) { if (o.isBone) out.push(o); });
  return out;
}
function findFaceBone(bones, def) {
  var c = bones.filter(function (b) {
    if (!def.re.test(b.name)) return false;
    if (def.not && def.not.test(b.name)) return false;
    return !/pole|target|_ik|ik_/i.test(b.name);
  });
  if (!c.length) return null;
  /* prefer DEF- bones, then shortest name */
  c.sort(function (a, b) {
    var ad = a.name.indexOf('DEF-') === 0 ? 0 : 1;
    var bd = b.name.indexOf('DEF-') === 0 ? 0 : 1;
    return ad - bd || a.name.length - b.name.length;
  });
  return c[0];
}

var lab = {
  title: 'Face / Visemes',
  hint: 'Pose facial bones directly. Viseme buttons shape the mouth — say the vowels.',

  enter: function (ctx) {
    _ctx = ctx;
    model = ctx.model;
    morphMeshes = []; faceBones = []; sliders = [];
    if (!model) { ctx.toast('Load a model first'); return; }
    model.updateMatrixWorld(true);
    /* 1) morph targets, if the export kept any */
    model.traverse(function (o) {
      if (o.isMesh && o.morphTargetInfluences && o.morphTargetInfluences.length) {
        var names = [];
        if (o.morphTargetDictionary) {
          Object.keys(o.morphTargetDictionary).forEach(function (n) {
            names[o.morphTargetDictionary[n]] = n;
          });
        }
        morphMeshes.push({ mesh: o, names: names });
      }
    });
    /* 2) facial bones */
    var bones = collectBones(model);
    FACE_RES.forEach(function (def) {
      var b = findFaceBone(bones, def);
      if (b) faceBones.push({ id: def.id, label: def.label + ' (' + b.name + ')', bone: b });
    });
    if (!morphMeshes.length && !faceBones.length) ctx.toast('No face rig found');
    else ctx.frameObject(model);
  },

  exit: function () {
    morphMeshes = []; faceBones = []; sliders = [];
    model = null; _ctx = null;
  },

  buildControls: function (el, ctx) {
    var ui = UI, self = this;
    if (!model) { ui.note(el, 'Pick a model above first.'); return; }
    if (!morphMeshes.length) {
      ui.note(el, 'No morph targets in this export — bone posing only.');
    } else {
      morphMeshes.forEach(function (mm, mi) {
        for (var t = 0; t < mm.mesh.morphTargetInfluences.length; t++) {
          (function (mesh, ti) {
            var nm = mm.names[ti] || ('target_' + ti);
            var s = ui.slider(el, 'Morph: ' + nm, 0, 1, 0.01, 0, function (v) {
              mesh.morphTargetInfluences[ti] = v;
            });
            sliders.push({ set: function (v) { s.set(v); mesh.morphTargetInfluences[ti] = v; } });
          })(mm.mesh, t);
        }
      });
    }
    faceBones.forEach(function (fb) {
      var sx = ui.slider(el, fb.label + ' X', -0.7, 0.7, 0.01, 0, function (v) {
        fb.bone.rotation.x = v;
      });
      var sy = ui.slider(el, fb.label + ' Y', -0.7, 0.7, 0.01, 0, function (v) {
        fb.bone.rotation.y = v;
      });
      fb.sx = sx; fb.sy = sy;
    });
    /* viseme presets */
    var r = ui.row(el, 'chip-row');
    Object.keys(VISEMES).forEach(function (v) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'model-chip';
      b.innerHTML = '<span class="mc-name"></span>';
      b.querySelector('.mc-name').textContent = v;
      b.addEventListener('click', function () { applyViseme(v); });
      r.appendChild(b);
    });
    var r2 = ui.row(el);
    ui.button(r2, 'Reset face', function () {
      sliders.forEach(function (s) { s.set(0); });
      faceBones.forEach(function (fb) {
        fb.bone.rotation.x = 0; fb.bone.rotation.y = 0;
        if (fb.sx) fb.sx.set(0);
        if (fb.sy) fb.sy.set(0);
      });
    });

    function applyViseme(v) {
      var preset = VISEMES[v] || {};
      faceBones.forEach(function (fb) {
        var p = preset[fb.id];
        var x = p ? p[0] : 0, y = p ? p[1] : 0;
        fb.bone.rotation.x = x; fb.bone.rotation.y = y;
        if (fb.sx) fb.sx.set(x);
        if (fb.sy) fb.sy.set(y);
      });
    }
  },

  update: function () { /* pose-on-demand; nothing per-frame */ }
};

Lab.labs.face = lab;
})();
