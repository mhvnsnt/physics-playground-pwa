// Build 3 (first half): MediaPipe capture -> universal skeleton.
// MediaPipe Tasks Vision is Apache-2.0; PoseLandmarker returns 33 landmarks.
// Only the landmarks this file names are mapped; low-visibility points drop
// out (same rule as tools/mediapipe-pose-map.js). Camera, WASM download and
// a phone camera loop were NOT tested here (no camera, no live browser).
'use strict';
// MediaPipe pose landmark indices used here (standard 0-32 layout).
const LANDMARK_TO_BONE = { 0: 'head', 11: 'shoulder.L', 12: 'shoulder.R', 13: 'forearm.L', 14: 'forearm.R', 15: 'hand.L', 16: 'hand.R', 23: 'thigh.L', 24: 'thigh.R', 25: 'shin.L', 26: 'shin.R', 27: 'foot.L', 28: 'foot.R' };
function mapLandmarks(landmarks, minVisibility = 0.5) {
  if (!Array.isArray(landmarks) || landmarks.length !== 33) return { ok: false, error: 'expected exactly 33 pose landmarks' };
  const bones = {}; const dropped = [];
  for (const [index, bone] of Object.entries(LANDMARK_TO_BONE)) {
    const lm = landmarks[Number(index)];
    if (!lm || !Number.isFinite(lm.x) || !Number.isFinite(lm.y) || (lm.visibility !== undefined && lm.visibility < minVisibility)) { dropped.push(bone); continue; }
    bones[bone] = { x: lm.x, y: lm.y, z: lm.z ?? 0 };
  }
  return { ok: true, bones, dropped };
}
module.exports = { LANDMARK_TO_BONE, mapLandmarks };
