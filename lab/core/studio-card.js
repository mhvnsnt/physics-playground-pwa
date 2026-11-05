/* Physique Lab — character-card-as-data + pose / expression helpers (browser).
 * Original Physique Lab card format (physique-lab-card-v1). Patterns only from
 * HS2/Koikatsu "card as data" and studio pose libraries — no game files.
 * Own code. UMD: window.StudioCard. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.StudioCard = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var CARD_VERSION = 'physique-lab-card-v1';
var DEG2RAD = Math.PI / 180;

function clamp(v, min, max) { return Math.min(max, Math.max(min, Number(v) || 0)); }

function allSliders(schema) {
  return [].concat(schema.bodySliders || [], schema.faceSliders || [], schema.morphs || []);
}

function createCharacter(schema, input) {
  input = input || {};
  var sliders = {};
  var clamped = [];
  allSliders(schema).forEach(function (s) {
    var raw = input.sliders && input.sliders[s.id] !== undefined ? input.sliders[s.id] : s.default;
    var value = clamp(raw, s.min, s.max);
    if (value !== Number(raw) && raw !== undefined) clamped.push({ id: s.id, raw: raw, clampedTo: value });
    sliders[s.id] = value;
  });
  return { sliders: sliders, clamped: clamped, morphs: input.morphs || {}, clothing: input.clothing || {} };
}

function toCard(character) {
  return {
    cardVersion: CARD_VERSION,
    name: character.name || 'Unnamed',
    sliders: character.sliders || {},
    morphs: character.morphs || {},
    clothing: character.clothing || {},
    unlockedItems: character.unlockedItems || [],
    expression: character.expression || null,
    pose: character.pose || null,
    createdWith: 'Physique Lab Adult Studio v1'
  };
}

function fromCard(card) {
  if (!card || card.cardVersion !== CARD_VERSION) {
    throw new Error('Not a Physique Lab card (expected ' + CARD_VERSION + ')');
  }
  return {
    name: card.name,
    sliders: card.sliders || {},
    morphs: card.morphs || {},
    clothing: card.clothing || {},
    unlockedItems: card.unlockedItems || [],
    expression: card.expression || null,
    pose: card.pose || null
  };
}

/* Map maker slider ids → likely morph / shape-key name fragments on a mesh.
 * Applied as soft weights (0–1) when a matching morph exists; ignored when not. */
var SLIDER_MORPH_HINTS = {
  bust: [/breast/i, /chest/i, /bust/i],
  hips: [/hip/i],
  build: [/bodypositive/i, /thicc/i, /thick/i, /build/i],
  waist: [/waist/i],
  smile: [/smile/i],
  muscle: [/muscle/i],
  eyeSize: [/eye.?size/i]
};

function collectMorphDials(root) {
  var dials = [];
  if (!root) return dials;
  root.traverse(function (o) {
    if (!o.isMesh || !o.morphTargetInfluences || !o.morphTargetInfluences.length) return;
    var names = {};
    if (o.morphTargetDictionary) {
      Object.keys(o.morphTargetDictionary).forEach(function (n) {
        names[o.morphTargetDictionary[n]] = n;
      });
    }
    for (var i = 0; i < o.morphTargetInfluences.length; i++) {
      dials.push({ mesh: o, index: i, name: names[i] || ('morph_' + i), value: o.morphTargetInfluences[i] });
    }
  });
  return dials;
}

function applySliderToMorphs(dials, sliderId, unit01) {
  var hints = SLIDER_MORPH_HINTS[sliderId];
  if (!hints || !dials) return 0;
  var n = 0;
  dials.forEach(function (d) {
    for (var i = 0; i < hints.length; i++) {
      if (hints[i].test(d.name)) {
        d.mesh.morphTargetInfluences[d.index] = unit01;
        d.value = unit01;
        n++;
        break;
      }
    }
  });
  return n;
}

function applyNamedMorph(dials, name, value) {
  var n = 0;
  dials.forEach(function (d) {
    if (d.name === name) {
      d.mesh.morphTargetInfluences[d.index] = value;
      d.value = value;
      n++;
    }
  });
  return n;
}

/* Apply FACS-ish expression weights onto morphs whose names match channel keys
 * or common aliases (Eye Blink L, mouthSmile, etc.). */
function applyExpression(dials, weights) {
  if (!weights) return 0;
  var n = 0;
  Object.keys(weights).forEach(function (ch) {
    var w = weights[ch];
    var re = new RegExp(ch.replace(/([A-Z])/g, '.*$1').replace(/^\.\*/, ''), 'i');
    dials.forEach(function (d) {
      if (re.test(d.name) || d.name.toLowerCase() === ch.toLowerCase()) {
        d.mesh.morphTargetInfluences[d.index] = w;
        d.value = w;
        n++;
      }
    });
  });
  return n;
}

/* Pose: joints are { canonicalBoneName: { x, y, z } degrees } or a scalar
 * degrees on a simple axis for the hold-none template shape. */
function applyPoseJoints(map, joints, THREE) {
  if (!map || !joints || !THREE) return 0;
  var n = 0;
  Object.keys(joints).forEach(function (key) {
    var bone = map[key];
    if (!bone) {
      /* hold-none aliases → canonical pairs */
      var alias = {
        leftArm: 'leftUpperArm', rightArm: 'rightUpperArm',
        leftLeg: 'leftUpperLeg', rightLeg: 'rightUpperLeg',
        spine: 'spine'
      }[key];
      bone = alias ? map[alias] : null;
    }
    if (!bone) return;
    var j = joints[key];
    if (typeof j === 'number') {
      /* Single number = degrees around local Z (arm raise / sit bend). */
      bone.rotation.z = j * DEG2RAD;
      n++;
    } else if (j && typeof j === 'object') {
      if (typeof j.x === 'number') bone.rotation.x = j.x * DEG2RAD;
      if (typeof j.y === 'number') bone.rotation.y = j.y * DEG2RAD;
      if (typeof j.z === 'number') bone.rotation.z = j.z * DEG2RAD;
      n++;
    }
  });
  return n;
}

/* Simple pose blend: store rest quats, slerp toward target over blendSec. */
function createPoseBlender(THREE) {
  var active = null;
  return {
    start: function (bones, targetQuats, blendSec) {
      var from = [];
      bones.forEach(function (b) { from.push(b.quaternion.clone()); });
      active = { bones: bones, from: from, to: targetQuats, t: 0, dur: Math.max(0.05, blendSec || 0.35) };
    },
    step: function (dt) {
      if (!active) return false;
      active.t += dt;
      var u = Math.min(1, active.t / active.dur);
      /* Smoothstep inertialization (no full AnimationRuntime port yet). */
      var s = u * u * (3 - 2 * u);
      for (var i = 0; i < active.bones.length; i++) {
        active.bones[i].quaternion.copy(active.from[i]).slerp(active.to[i], s);
      }
      if (u >= 1) { active = null; return false; }
      return true;
    },
    busy: function () { return !!active; }
  };
}

return {
  CARD_VERSION: CARD_VERSION,
  createCharacter: createCharacter,
  toCard: toCard,
  fromCard: fromCard,
  allSliders: allSliders,
  collectMorphDials: collectMorphDials,
  applySliderToMorphs: applySliderToMorphs,
  applyNamedMorph: applyNamedMorph,
  applyExpression: applyExpression,
  applyPoseJoints: applyPoseJoints,
  createPoseBlender: createPoseBlender,
  SLIDER_MORPH_HINTS: SLIDER_MORPH_HINTS
};
}));
