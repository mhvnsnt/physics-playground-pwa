// Tests for Extra-3 C. Run: node C-mediapipe.test.mjs
// Pure-math tests only: synthetic landmarks, synthetic blendshapes,
// synthetic VRM spring values. No camera, no .task file, no real face.
import assert from 'node:assert';
import {
  ARKIT_52, FACE_CLIP_NOTES, POSE,
  poseLandmarksToBoneSegments, faceBlendshapesToSliders,
  vrmSpringToJiggleStartingValues,
} from './C-mediapipe-skeleton.js';

assert.strictEqual(ARKIT_52.length, 52, 'ARKit list must be exactly 52');
assert.strictEqual(new Set(ARKIT_52).size, 52, 'ARKit list must have no duplicates');
assert.ok(FACE_CLIP_NOTES.jawOpen.cap === 0.9);

// Synthetic T-ish pose: shoulders at y=0.5, hips at y=0.0, arms out,
// legs down. Landmark coords are normalised image coords (y down).
const L = Array.from({ length: 33 }, () => ({ x: 0.5, y: 0.5, z: 0, visibility: 1 }));
L[POSE.nose] = { x: 0.5, y: 0.1, z: 0, visibility: 1 };
L[POSE.leftEar] = { x: 0.4, y: 0.15, z: 0, visibility: 1 };
L[POSE.rightEar] = { x: 0.6, y: 0.15, z: 0, visibility: 1 };
L[POSE.leftShoulder] = { x: 0.3, y: 0.3, z: 0, visibility: 1 };
L[POSE.rightShoulder] = { x: 0.7, y: 0.3, z: 0, visibility: 1 };
L[POSE.leftElbow] = { x: 0.2, y: 0.5, z: 0, visibility: 1 };
L[POSE.rightElbow] = { x: 0.8, y: 0.5, z: 0, visibility: 1 };
L[POSE.leftWrist] = { x: 0.1, y: 0.5, z: 0, visibility: 1 };
L[POSE.rightWrist] = { x: 0.9, y: 0.5, z: 0, visibility: 1 };
L[POSE.leftHip] = { x: 0.4, y: 0.6, z: 0, visibility: 1 };
L[POSE.rightHip] = { x: 0.6, y: 0.6, z: 0, visibility: 1 };
L[POSE.leftKnee] = { x: 0.4, y: 0.8, z: 0, visibility: 1 };
L[POSE.rightKnee] = { x: 0.6, y: 0.8, z: 0, visibility: 1 };
L[POSE.leftAnkle] = { x: 0.4, y: 0.95, z: 0, visibility: 1 };
L[POSE.rightAnkle] = { x: 0.6, y: 0.95, z: 0, visibility: 1 };
L[POSE.leftHeel] = { x: 0.38, y: 0.97, z: 0, visibility: 1 };
L[POSE.rightHeel] = { x: 0.62, y: 0.97, z: 0, visibility: 1 };
L[POSE.leftFootIndex] = { x: 0.4, y: 0.99, z: 0, visibility: 1 };
L[POSE.rightFootIndex] = { x: 0.6, y: 0.99, z: 0, visibility: 1 };

const bones = poseLandmarksToBoneSegments(L);
// All 21 canonical jobs present, directions are unit length.
const jobs = ['hips', 'spine', 'chest', 'neck', 'head', 'shoulder_L', 'upperArm_L', 'lowerArm_L', 'hand_L', 'shoulder_R', 'upperArm_R', 'lowerArm_R', 'hand_R', 'upperLeg_L', 'lowerLeg_L', 'foot_L', 'toes_L', 'upperLeg_R', 'lowerLeg_R', 'foot_R', 'toes_R'];
assert.deepStrictEqual(Object.keys(bones).sort(), jobs.sort());
for (const job of jobs) {
  const m = Math.hypot(bones[job].dir.x, bones[job].dir.y, bones[job].dir.z);
  assert.ok(Math.abs(m - 1) < 1e-6, `${job} dir must be unit length, got ${m}`);
  assert.strictEqual(bones[job].lowConfidence, false);
}
// Left arm points left (-x), right arm points right (+x): no mirror swap.
assert.ok(bones.upperArm_L.dir.x < 0, 'left upper arm must point -x');
assert.ok(bones.upperArm_R.dir.x > 0, 'right upper arm must point +x');
// Legs point down in image space (+y) and up in Y-up space (-y flipped).
assert.ok(bones.upperLeg_L.dir.y > 0, 'leg dir in image space points down (+y)');
assert.ok(bones.upperLeg_L.dirYUp.y < 0, 'leg dir Y-up flips image y');
// Low visibility flags instead of hiding the segment.
L[POSE.leftWrist].visibility = 0.2;
assert.strictEqual(poseLandmarksToBoneSegments(L).lowerArm_L.lowConfidence, true);
assert.throws(() => poseLandmarksToBoneSegments(L.slice(0, 10)), /33 pose landmarks/);

// Face: clipping, deadzone, cap, smoothing, unknown-category drop.
const { sliders, dropped } = faceBlendshapesToSliders([
  { categoryName: 'jawOpen', score: 1.5 }, // clipped to 1, then capped to 0.9
  { categoryName: 'mouthSmileLeft', score: 0.7 },
  { categoryName: 'eyeBlinkLeft', score: 0.05 }, // below 0.08 deadzone -> 0
  { categoryName: 'tongueOut', score: 0.1 }, // below 0.15 deadzone -> 0
  { categoryName: 'notARealKey', score: 0.9 }, // dropped
]);
assert.strictEqual(sliders.jawOpen, 0.9);
assert.strictEqual(sliders.mouthSmileLeft, 0.7);
assert.strictEqual(sliders.eyeBlinkLeft, 0);
assert.strictEqual(sliders.tongueOut, 0);
assert.deepStrictEqual(dropped, ['notARealKey']);
assert.strictEqual(Object.keys(sliders).length, 52, 'all 52 sliders always present');
const smoothed = faceBlendshapesToSliders(
  [{ categoryName: 'mouthSmileLeft', score: 1 }],
  { mouthSmileLeft: 0 },
).sliders;
assert.ok(Math.abs(smoothed.mouthSmileLeft - 0.6) < 1e-9, 'default smoothing 0.6: 0 + 0.6*1');

// VRM spring -> jiggle starting values, incl. clamping of wild inputs.
const jiggle = vrmSpringToJiggleStartingValues({ stiffness: 0.5, dragForce: 0.5, gravityPower: 1, gravityDir: { x: 0, y: -2, z: 0 }, hitRadius: 0.05 });
assert.strictEqual(jiggle.springFrequencyHz, 3);
assert.ok(Math.abs(jiggle.dampingRatio - 0.475) < 1e-9);
assert.deepStrictEqual(jiggle.gravityDir, { x: 0, y: -1, z: 0 });
assert.strictEqual(jiggle._startingValuesOnly, true);
const wild = vrmSpringToJiggleStartingValues({ stiffness: 99, dragForce: -5, hitRadius: 99 });
assert.strictEqual(wild.springFrequencyHz, 5, 'stiffness clamped to 1 -> 5 Hz');
assert.strictEqual(wild.dampingRatio, 0.15, 'drag clamped to 0 -> 0.15');
assert.strictEqual(wild.collisionRadius, 0.3, 'hit radius clamped to 0.30');

console.log('extra3 C: ALL TESTS PASSED — 21 pose jobs + unit dirs + Y-up flip + low-confidence flag, 52 sliders + clipping/deadzone/cap/smoothing, VRM spring -> jiggle starting values + clamps');
