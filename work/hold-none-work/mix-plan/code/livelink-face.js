// Live Link Face wiring (data shape only, tested in Node).
// Live Link Face is Epic's free iOS app: an iPhone with TrueDepth/ARKit
// streams blendshape values 0-1 over the local network into Unreal's Live
// Link plugin. Real streaming needs: iPhone 12 or newer, a Windows PC running
// Unreal, and both on the same network. NONE of that was tested here (no
// iPhone, no Editor on this VM) -- this file validates the DATA that would
// arrive, and maps common ARKit blendshapes onto Physique Lab face morphs.
// A value outside 0-1 is rejected, not clamped silently, so a bad stream
// shows up instead of warping a face.
'use strict';
const BLENDSHAPE_TO_MORPH = {
  eyeBlinkLeft: 'blink.L', eyeBlinkRight: 'blink.R',
  jawOpen: 'jawOpen', mouthSmileLeft: 'smile.L', mouthSmileRight: 'smile.R',
  mouthFrownLeft: 'frown.L', mouthFrownRight: 'frown.R',
  browInnerUp: 'browInnerUp', browOuterUpLeft: 'browOuterUp.L', browOuterUpRight: 'browOuterUp.R',
  cheekPuff: 'cheekPuff', tongueOut: 'tongueOut',
};
function validateFrame(frame) {
  if (!frame || typeof frame !== 'object') return { ok: false, error: 'frame must be an object' };
  const bad = [];
  for (const [name, value] of Object.entries(frame)) {
    if (!Number.isFinite(value) || value < 0 || value > 1) bad.push(name);
  }
  if (bad.length) return { ok: false, error: 'blendshapes out of 0-1 range: ' + bad.join(', ') };
  return { ok: true, count: Object.keys(frame).length };
}
function toMorphs(frame) {
  const v = validateFrame(frame);
  if (!v.ok) return v;
  const morphs = {};
  for (const [name, morph] of Object.entries(BLENDSHAPE_TO_MORPH)) {
    if (Object.prototype.hasOwnProperty.call(frame, name)) morphs[morph] = frame[name];
  }
  const unknown = Object.keys(frame).filter((k) => !(k in BLENDSHAPE_TO_MORPH));
  return { ok: true, morphs, unknownBlendshapesIgnored: unknown };
}
module.exports = { BLENDSHAPE_TO_MORPH, validateFrame, toMorphs };
