'use strict';
/**
 * mediapipe-pose-map.js — MediaPipe Pose landmarks -> Physique Lab bones.
 * Pure mapping, no camera, no model download, no WASM in this file.
 * Real capture (tasks-vision PoseLandmarker + FaceLandmarker, VIDEO mode)
 * runs in the browser/phone lab — see tools-wiring.md, MediaPipe row, for
 * what was and was not tested here. This file only answers: "if I have
 * 33 pose landmarks, which bone does each one drive?"
 *
 * MediaPipe Pose indices used (the standard 33-point set):
 * 11/12 shoulders, 13/14 elbows, 15/16 wrists, 23/24 hips,
 * 25/26 knees, 27/28 ankles, 0 nose, 7/8 ears. Face detail (eyes, mouth)
 * goes to the FaceLandmarker (468 points), not to this map.
 */
const POSE_TO_BONE = {
  0: 'head', 11: 'shoulder_L', 12: 'shoulder_R',
  13: 'upperArm_L', 14: 'upperArm_R', 15: 'hand_L', 16: 'hand_R',
  23: 'upperLeg_L', 24: 'upperLeg_R', 25: 'lowerLeg_L', 26: 'lowerLeg_R',
  27: 'foot_L', 28: 'foot_R',
};
const HIP_MID_BONE = 'hips';

function mapPoseToBones(landmarks, minVisibility = 0.5) {
  if (!Array.isArray(landmarks) || landmarks.length !== 33) {
    throw new Error(`Expected 33 pose landmarks, got ${Array.isArray(landmarks) ? landmarks.length : typeof landmarks}`);
  }
  const out = {};
  for (const [index, bone] of Object.entries(POSE_TO_BONE)) {
    const lm = landmarks[Number(index)];
    out[bone] = (lm && (lm.visibility === undefined || lm.visibility >= minVisibility))
      ? { x: lm.x, y: lm.y, z: lm.z || 0 } : null;
  }
  const lh = landmarks[23]; const rh = landmarks[24];
  out[HIP_MID_BONE] = (lh && rh) ? {
    x: (lh.x + rh.x) / 2, y: (lh.y + rh.y) / 2, z: ((lh.z || 0) + (rh.z || 0)) / 2,
  } : null;
  return out;
}

module.exports = { POSE_TO_BONE, mapPoseToBones };
