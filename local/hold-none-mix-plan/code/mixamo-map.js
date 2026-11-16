// Mixamo -> universal skeleton map. MAP ONLY: no Mixamo clip was downloaded
// here, no Adobe sign-in was done here. Humanoids only; tail/ears/hair and
// jiggle chains have NO Mixamo equivalent and are jiggle-driven, never
// retargeted (same rule as tools/retarget-maps.json).
'use strict';
const MIXAMO_TO_UNIVERSAL = {
  Hips: 'hips', Spine: 'spine', Spine1: 'chest', Neck: 'neck', Head: 'head',
  LeftShoulder: 'shoulder.L', LeftArm: 'upperArm.L', LeftForeArm: 'forearm.L', LeftHand: 'hand.L',
  RightShoulder: 'shoulder.R', RightArm: 'upperArm.R', RightForeArm: 'forearm.R', RightHand: 'hand.R',
  LeftUpLeg: 'thigh.L', LeftLeg: 'shin.L', LeftFoot: 'foot.L',
  RightUpLeg: 'thigh.R', RightLeg: 'shin.R', RightFoot: 'foot.R',
};
const MANNY_TO_UNIVERSAL = {
  pelvis: 'hips', spine_01: 'spine', spine_03: 'chest', neck_01: 'neck', head: 'head',
  clavicle_l: 'shoulder.L', upperarm_l: 'upperArm.L', lowerarm_l: 'forearm.L', hand_l: 'hand.L',
  clavicle_r: 'shoulder.R', upperarm_r: 'upperArm.R', lowerarm_r: 'forearm.R', hand_r: 'hand.R',
  thigh_l: 'thigh.L', calf_l: 'shin.L', foot_l: 'foot.L',
  thigh_r: 'thigh.R', calf_r: 'shin.R', foot_r: 'foot.R',
};
function mapBones(source, map) {
  const out = {}; const missing = [];
  for (const [from, to] of Object.entries(map)) {
    if (source && Object.prototype.hasOwnProperty.call(source, from)) out[to] = source[from];
    else missing.push(from);
  }
  return { mapped: out, missing, coverage: Object.keys(out).length / Object.keys(map).length };
}
module.exports = { MIXAMO_TO_UNIVERSAL, MANNY_TO_UNIVERSAL, mapBones };
