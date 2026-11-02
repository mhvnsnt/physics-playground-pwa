/* Physics Playground — humanoid core: the VRM humanoid standard adopted as
 * DATA (canonical bone names + expression presets) with a resolver that maps
 * real rigs (MPFB 48-bone template, Rigify/BlenRig DEF- bones, Mixamo,
 * VRM J_Bip_*) onto the canonical set. The VRM spec itself is royalty-free
 * (UniVRM / VRM Consortium); @pixiv/three-vrm implements it as ESM, but this
 * PWA is UMD vanilla, so the standard is wired here as a name table +
 * resolver that every studio lab shares. Pure JS except resolve(), which
 * walks a three.js object tree. UMD: window.HumanoidCore. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(root.RigCore);
  else root.HumanoidCore = factory(root.RigCore);
}(typeof self !== 'undefined' ? self : this, function (RigCore) {
'use strict';

/* ---------- the VRM humanoid bone set (canonical names) ---------- */
var FINGERS = ['Thumb', 'Index', 'Middle', 'Ring', 'Little'];
var FINGER_PARTS = {
  Thumb: ['Metacarpal', 'Proximal', 'Distal'],
  Index: ['Metacarpal', 'Proximal', 'Intermediate', 'Distal'],
  Middle: ['Metacarpal', 'Proximal', 'Intermediate', 'Distal'],
  Ring: ['Metacarpal', 'Proximal', 'Intermediate', 'Distal'],
  Little: ['Metacarpal', 'Proximal', 'Intermediate', 'Distal']
};
var BONES = ['hips', 'spine', 'chest', 'upperChest', 'neck', 'head', 'jaw', 'leftEye', 'rightEye'];
['left', 'right'].forEach(function (s) {
  var S = s === 'left' ? 'left' : 'right';
  BONES.push(S + 'Shoulder', S + 'UpperArm', S + 'LowerArm', S + 'Hand');
  BONES.push(S + 'UpperLeg', S + 'LowerLeg', S + 'Foot', S + 'Toes');
  FINGERS.forEach(function (f) {
    FINGER_PARTS[f].forEach(function (p) { BONES.push(S + f + p); });
  });
});

/* RigCore.classify() role -> canonical (spine chain handled separately) */
var ROLE2CANON = {
  hips: 'hips', neck: 'neck', head: 'head',
  leftUpperArm: 'leftUpperArm', rightUpperArm: 'rightUpperArm',
  leftLowerArm: 'leftLowerArm', rightLowerArm: 'rightLowerArm',
  leftHand: 'leftHand', rightHand: 'rightHand',
  leftUpperLeg: 'leftUpperLeg', rightUpperLeg: 'rightUpperLeg',
  leftLowerLeg: 'leftLowerLeg', rightLowerLeg: 'rightLowerLeg',
  leftFoot: 'leftFoot', rightFoot: 'rightFoot',
  leftShoulder: 'leftShoulder', rightShoulder: 'rightShoulder'
};

/* control / mechanism bones are only used when no deform bone matches */
function boneScore(name) {
  if (/^DEF-/i.test(name)) return 0;
  if (/^(MCH-|ORG-|VIS_|c_|tweak|.*(_ik|_fk|_parent|_tweak|_track|_ref|_bend|_stretch|_twist)\b)/i.test(name)) return 3;
  if (/^ORG-/i.test(name)) return 2;
  return 1;
}
/* Single-name classification -> canonical name or null.
 * Uses RigCore (side/base normalization + roles) plus VRM extras the role
 * table doesn't cover: toes, jaw, eyes, fingers, spine levels. */
function classifyCanonical(name) {
  if (!RigCore) return null;
  var nm = RigCore.normalize(name);
  var role = RigCore.classify(name);
  if (role && ROLE2CANON[role]) return ROLE2CANON[role];
  var base = nm.base, side = nm.side;
  if (base === 'jaw' || base === 'jawbone') return 'jaw';
  if (side && (base === 'eye' || base === 'eye_ball' || base === 'eyeball')) return side + 'Eye';
  if (side && /^(toe|toes|ball|foot_toes)$/.test(base)) return side + 'Toes';
  if (base === 'chest') return 'chest';
  if (base === 'upper_chest') return 'upperChest';
  if (/^spine/.test(base)) return '__spine__'; // assigned by chain depth in resolve()
  if (side) {
    var fm = base.match(/^(?:f_)?(thumb|index|middle|ring|little|pinky)[._]?0?([1-4])$/);
    if (fm) {
      var finger = fm[1] === 'pinky' ? 'Little' : fm[1][0].toUpperCase() + fm[1].slice(1);
      var idx = parseInt(fm[2], 10);
      var parts = finger === 'Thumb'
        ? ['Metacarpal', 'Proximal', 'Distal', 'Distal']
        : ['Proximal', 'Intermediate', 'Distal', 'Distal'];
      return side + finger + parts[Math.min(idx, parts.length) - 1];
    }
  }
  return null;
}

function depthOf(obj) { var d = 0; for (var p = obj && obj.parent; p; p = p.parent) d++; return d; }

/* resolve(root) -> { canonicalName: Bone } for every canonical bone found.
 * Best candidate wins (deform bones over control bones, shorter names on
 * ties). Spine levels come from chain depth: lowest spine-ish bone above
 * the hips is `spine`, next `chest`, next `upperChest` — explicit chest /
 * upper_chest names are respected first. */
function resolve(rootObj) {
  var out = {}, bestScore = {}, spineChain = [];
  if (!rootObj) return out;
  var bones = [];
  rootObj.traverse(function (o) { if (o.isBone) bones.push(o); });
  bones.forEach(function (b) {
    var canon = classifyCanonical(b.name);
    if (!canon) return;
    if (canon === '__spine__') { spineChain.push(b); return; }
    var sc = boneScore(b.name) * 100 + b.name.length;
    if (bestScore[canon] === undefined || sc < bestScore[canon]) {
      bestScore[canon] = sc; out[canon] = b;
    }
  });
  spineChain.sort(function (a, b) { return depthOf(a) - depthOf(b) || boneScore(a.name) - boneScore(b.name); });
  var levels = ['spine', 'chest', 'upperChest'];
  var li = 0;
  spineChain.forEach(function (b) {
    while (li < levels.length && out[levels[li]]) li++;
    if (li >= levels.length) return;
    /* don't let a duplicate low-score spine bone steal an assigned level */
    if (boneScore(b.name) <= 1 || !out[levels[li]]) { out[levels[li]] = b; li++; }
  });
  return out;
}

function mirrorName(canon) {
  if (/^left/.test(canon)) return 'right' + canon.slice(4);
  if (/^right/.test(canon)) return 'left' + canon.slice(5);
  return canon;
}

/* ---------- expression presets (FACS-ish, ARKit channel weights) ----------
 * Same channel names as lab/core/face.js (FaceCore), so the Face lab,
 * Morph Studio and any mocap retarget all speak one expression language.
 * This is the VRM expression-preset idea (happy/angry/sad/relaxed/blink +
 * the five Japanese vowel visemes aa/ih/ou/ee/oh) expanded to weights. */
var EXPRESSIONS = {
  happy:   { mouthSmileLeft: 0.85, mouthSmileRight: 0.85, cheekSquintLeft: 0.5, cheekSquintRight: 0.5, eyeSquintLeft: 0.25, eyeSquintRight: 0.25 },
  angry:   { browDownLeft: 1, browDownRight: 1, noseSneerLeft: 0.6, noseSneerRight: 0.6, mouthFrownLeft: 0.5, mouthFrownRight: 0.5, jawOpen: 0.1 },
  sad:     { browInnerUp: 0.7, mouthFrownLeft: 0.8, mouthFrownRight: 0.8, eyeSquintLeft: 0.2, eyeSquintRight: 0.2 },
  surprised: { browInnerUp: 1, browOuterUpLeft: 0.8, browOuterUpRight: 0.8, eyeWideLeft: 0.8, eyeWideRight: 0.8, jawOpen: 0.45 },
  relaxed: { eyeBlinkLeft: 0.18, eyeBlinkRight: 0.18, mouthSmileLeft: 0.2, mouthSmileRight: 0.2, browInnerUp: 0.1 },
  blink:   { eyeBlinkLeft: 1, eyeBlinkRight: 1 },
  aa: { jawOpen: 0.75 },
  ih: { jawOpen: 0.25, mouthSmileLeft: 0.35, mouthSmileRight: 0.35 },
  ou: { mouthPucker: 0.9, jawOpen: 0.2 },
  ee: { mouthStretchLeft: 0.6, mouthStretchRight: 0.6, jawOpen: 0.15 },
  oh: { mouthFunnel: 0.7, jawOpen: 0.5 }
};

return {
  BONES: BONES,
  FINGERS: FINGERS,
  FINGER_PARTS: FINGER_PARTS,
  EXPRESSIONS: EXPRESSIONS,
  resolve: resolve,
  classifyCanonical: classifyCanonical,
  mirrorName: mirrorName
};
}));
