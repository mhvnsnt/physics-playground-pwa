/* Physique Lab — MediaPipe pose adapter (2026-12-05).
 * MediaPipe PoseLandmarker (Google, Apache-2.0) reports 33 body
 * landmarks per camera frame. The lab's mocap step — the FIRST slot in
 * body-physics.js's fixed step order ("mocap pose (caller)") — is fed
 * today by BVH clips (lab/lab-mocap.js). This adapter is a second,
 * optional pose SOURCE for that same slot: it converts one frame of
 * MediaPipe landmarks into the lab's canonical joint space (the
 * HumanoidCore names lab-mocap's JOINT2CANON maps to: hips, spine,
 * chest, neck, head, leftUpperArm, ...), as joint positions plus bone
 * directions a retarget step can aim a rig with.
 *
 * It does NOT load MediaPipe or open a camera — the caller runs
 * PoseLandmarker (tasks-vision, lazy like Rapier) and hands frames in:
 *   var pose = MediaPipePose.frameFromLandmarks(result.landmarks[0],
 *                                               result.worldLandmarks[0]);
 * Prefer worldLandmarks (metres, hip-centred); image landmarks are
 * accepted and treated as metres after the same axis conversion.
 *
 * Axis conversion: MediaPipe x right / y DOWN / z toward the viewer ->
 * lab three.js space x right / y UP / z toward the viewer is wrong for
 * a character facing +Z, so z is negated too: [x, -y, -z]. Documented
 * here because every mocap source in this repo states its conversion.
 * Pure math, no DOM. UMD: window.MediaPipePose / module.exports. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MediaPipePose = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

/* MediaPipe landmark index -> canonical joint (HumanoidCore names). */
var LANDMARK2CANON = {
  11: 'leftUpperArm', 12: 'rightUpperArm',
  13: 'leftLowerArm', 14: 'rightLowerArm',
  15: 'leftHand', 16: 'rightHand',
  23: 'leftUpperLeg', 24: 'rightUpperLeg',
  25: 'leftLowerLeg', 26: 'rightLowerLeg',
  27: 'leftFoot', 28: 'rightFoot',
  29: 'leftToes', 30: 'rightToes'
};
/* Bone segments as [fromCanon, toCanon] for direction output. */
var SEGMENTS = [
  ['hips', 'spine'], ['spine', 'chest'], ['chest', 'neck'], ['neck', 'head'],
  ['chest', 'leftUpperArm'], ['leftUpperArm', 'leftLowerArm'], ['leftLowerArm', 'leftHand'],
  ['chest', 'rightUpperArm'], ['rightUpperArm', 'rightLowerArm'], ['rightLowerArm', 'rightHand'],
  ['hips', 'leftUpperLeg'], ['leftUpperLeg', 'leftLowerLeg'], ['leftLowerLeg', 'leftFoot'], ['leftFoot', 'leftToes'],
  ['hips', 'rightUpperLeg'], ['rightUpperLeg', 'rightLowerLeg'], ['rightLowerLeg', 'rightFoot'], ['rightFoot', 'rightToes']
];

function mid(a, b) { return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]; }
function conv(p) { return [p.x, -p.y, -(p.z || 0)]; }

function frameFromLandmarks(landmarks) {
  if (!Array.isArray(landmarks) || landmarks.length < 31) return null;
  var lm = landmarks.map(conv);
  var joints = {};
  for (var idx in LANDMARK2CANON) joints[LANDMARK2CANON[idx]] = lm[Number(idx)];
  joints.hips = mid(lm[23], lm[24]);
  joints.spine = mid(joints.hips, mid(lm[11], lm[12]));
  joints.chest = mid(lm[11], lm[12]);
  joints.neck = joints.chest;
  joints.head = lm[0];
  var bones = [];
  SEGMENTS.forEach(function (seg) {
    var a = joints[seg[0]], b = joints[seg[1]];
    if (!a || !b) return;
    var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (len < 1e-9) return;
    bones.push({ from: seg[0], to: seg[1], dir: [dx / len, dy / len, dz / len], length: len });
  });
  return { joints: joints, bones: bones, source: 'mediapipe-pose' };
}

return {
  LANDMARK2CANON: LANDMARK2CANON, SEGMENTS: SEGMENTS,
  frameFromLandmarks: frameFromLandmarks
};
}));
