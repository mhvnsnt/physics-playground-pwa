// Physique Lab — Extra-3 C: MediaPipe Pose/Face + VRM mapping SKELETON.
// Plain version: your phone camera watches you (on the phone itself,
// nothing sent anywhere), turns your body into bone directions, turns
// your face into 52 face sliders, and turns VRM spring settings into
// starting jiggle numbers. This file is the MATH ONLY — it does not
// open a camera, download a MediaPipe model, or touch a real face.
// A later host step wires a real camera + MediaPipe .task files into
// these pure functions (see C-mediapipe-vrm-mapping.md, "Host wiring").
//
// Privacy rules baked in, not optional:
//   - On-device only: MediaPipe Pose Landmarker + Face Landmarker run
//     locally (WASM, @mediapipe/tasks-vision). No cloud, no upload.
//   - No third-party face service, no face recognition, no identity:
//     only landmarks + blendshape scores are used, never stored as a
//     face template, never sent anywhere.
//   - No .task model file is bundled here and none was downloaded
//     in this task.
//
// Coordinate note: MediaPipe gives normalised image coords (x right,
// y DOWN, z out of the screen). Canonical Physique Lab space is Y-up,
// metres, facing +Z. This skeleton returns segment directions in
// MediaPipe space AND a Y-up converted copy (y flipped). It does NOT
// claim a final joint rotation: turning directions into joint
// quaternions is the retarget step (same world-delta rule as A), and
// segment lengths here are normalised units, NOT metres — scale them
// to the model at retarget time, never use them as metres directly.
// MediaPipe left/right labels are the PERSON's left/right, not the
// image's. Do not mirror-flip inside this mapping; if the host uses a
// selfie camera, the host handles mirroring once, before calling here.

export const POSE = {
  nose: 0, leftEyeInner: 1, leftEye: 2, leftEyeOuter: 3, rightEyeInner: 4,
  rightEye: 5, rightEyeOuter: 6, leftEar: 7, rightEar: 8, mouthLeft: 9,
  mouthRight: 10, leftShoulder: 11, rightShoulder: 12, leftElbow: 13,
  rightElbow: 14, leftWrist: 15, rightWrist: 16, leftPinky: 17,
  rightPinky: 18, leftIndex: 19, rightIndex: 20, leftThumb: 21,
  rightThumb: 22, leftHip: 23, rightHip: 24, leftKnee: 25, rightKnee: 26,
  leftAnkle: 27, rightAnkle: 28, leftHeel: 29, rightHeel: 30,
  leftFootIndex: 31, rightFootIndex: 32,
};

// The 52 ARKit blendshape categories MediaPipe Face Landmarker reports.
// Order follows the ARKit list; the mapping to Physique Lab face
// sliders is 1:1 BY NAME — no renamed or invented sliders.
export const ARKIT_52 = [
  'browDownLeft', 'browDownRight', 'browInnerUp',
  'browOuterUpLeft', 'browOuterUpRight', 'cheekPuff', 'cheekSquintLeft',
  'cheekSquintRight', 'eyeBlinkLeft', 'eyeBlinkRight', 'eyeLookDownLeft',
  'eyeLookDownRight', 'eyeLookInLeft', 'eyeLookInRight', 'eyeLookOutLeft',
  'eyeLookOutRight', 'eyeLookUpLeft', 'eyeLookUpRight', 'eyeSquintLeft',
  'eyeSquintRight', 'eyeWideLeft', 'eyeWideRight', 'jawForward', 'jawLeft',
  'jawOpen', 'jawRight', 'mouthClose', 'mouthDimpleLeft', 'mouthDimpleRight',
  'mouthFrownLeft', 'mouthFrownRight', 'mouthFunnel', 'mouthLeft',
  'mouthLowerDownLeft', 'mouthLowerDownRight', 'mouthPressLeft',
  'mouthPressRight', 'mouthPucker', 'mouthRight', 'mouthRollLower',
  'mouthRollUpper', 'mouthShrugLower', 'mouthShrugUpper', 'mouthSmileLeft',
  'mouthSmileRight', 'mouthStretchLeft', 'mouthStretchRight',
  'mouthUpperUpLeft', 'mouthUpperUpRight', 'noseSneerLeft', 'noseSneerRight',
  'tongueOut',
];

// Per-key clipping notes, as data so a host can apply them, not just
// read about them. `deadzone` = scores below this read as 0 (kills
// jitter on near-neutral faces). `cap` = hard ceiling below 1 where a
// full score would over-drive the model (jaw/mouth keys). Keys not
// listed here: clip to 0..1, no deadzone, no cap. `smooth` is the
// default exponential smoothing factor; blink keys use less smoothing
// so blinks stay snappy, everything else is smoother.
export const FACE_CLIP_NOTES = {
  eyeBlinkLeft: { deadzone: 0.08, smooth: 0.35, note: 'Fast: low smoothing, or blinks smear into half-closed eyes.' },
  eyeBlinkRight: { deadzone: 0.08, smooth: 0.35, note: 'Fast: low smoothing, or blinks smear into half-closed eyes.' },
  eyeWideLeft: { deadzone: 0.05, smooth: 0.6, note: 'Small deadzone kills resting-eye jitter.' },
  eyeWideRight: { deadzone: 0.05, smooth: 0.6, note: 'Small deadzone kills resting-eye jitter.' },
  jawOpen: { cap: 0.9, smooth: 0.6, note: 'Cap 0.9: a full 1.0 jaw-open over-opens most models.' },
  mouthPucker: { cap: 0.9, smooth: 0.6, note: 'Cap 0.9: same over-drive reason as jawOpen.' },
  mouthFunnel: { cap: 0.9, smooth: 0.6, note: 'Cap 0.9: same over-drive reason as jawOpen.' },
  tongueOut: { deadzone: 0.15, smooth: 0.5, note: 'Higher deadzone: tongue flicker at rest must not show.' },
  // No _neutral slider: the 52 ARKit keys have no neutral entry.
  // Neutral is simply all scores near 0 — never drive a pose from a
  // neutral value, because there is not one to drive from.
};

export const clip01 = (v) => Math.max(0, Math.min(1, v));
export const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

function mid(a, b) { return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, z: (a.z + b.z) / 2 }; }
function sub(a, b) { return { x: a.x - b.x, y: a.y - b.y, z: a.z - b.z }; }
function len(v) { return Math.hypot(v.x, v.y, v.z); }
function unit(v) { const l = len(v) || 1; return { x: v.x / l, y: v.y / l, z: v.z / l }; }
// Y-up copy: flip image-y (down) to world-y (up). z is left as-is in
// the direction vector; the host's retarget basis owns the final
// forward-axis decision (see mapping doc, "What this does NOT solve").
function toYUp(v) { return { x: v.x, y: -v.y, z: v.z }; }

// Landmark index -> { from, to } landmark pairs per canonical job.
// See C-mediapipe-vrm-mapping.md for the matching table. A segment is
// flagged lowConfidence when either endpoint's visibility (when the
// host supplies it) is below 0.5; the segment is still returned, so
// the host can hold the last good pose instead of silently dropping a
// bone for a frame.
const SEGMENTS = {
  hips: (L, P) => [mid(L[P.leftHip], L[P.rightHip]), mid(mid(L[P.leftHip], L[P.rightHip]), mid(L[P.leftShoulder], L[P.rightShoulder]))],
  spine: (L, P) => [mid(mid(L[P.leftHip], L[P.rightHip]), mid(L[P.leftShoulder], L[P.rightShoulder])), mid(L[P.leftShoulder], L[P.rightShoulder])],
  chest: (L, P) => [mid(L[P.leftShoulder], L[P.rightShoulder]), mid(L[P.leftEar], L[P.rightEar])],
  // Neck is the upper half of the shoulder->ear axis: Pose has no
  // dedicated neck landmark, so this is a starting proxy, not a
  // measured neck joint. The retarget step refines it per model.
  neck: (L, P) => [mid(mid(L[P.leftShoulder], L[P.rightShoulder]), mid(L[P.leftEar], L[P.rightEar])), mid(L[P.leftEar], L[P.rightEar])],
  head: (L, P) => [mid(L[P.leftEar], L[P.rightEar]), L[P.nose]],
  shoulder_L: (L, P) => [mid(L[P.leftEar], L[P.rightEar]), L[P.leftShoulder]],
  upperArm_L: (L, P) => [L[P.leftShoulder], L[P.leftElbow]],
  lowerArm_L: (L, P) => [L[P.leftElbow], L[P.leftWrist]],
  hand_L: (L, P) => [L[P.leftWrist], mid(L[P.leftIndex], L[P.leftPinky])],
  shoulder_R: (L, P) => [mid(L[P.leftEar], L[P.rightEar]), L[P.rightShoulder]],
  upperArm_R: (L, P) => [L[P.rightShoulder], L[P.rightElbow]],
  lowerArm_R: (L, P) => [L[P.rightElbow], L[P.rightWrist]],
  hand_R: (L, P) => [L[P.rightWrist], mid(L[P.rightIndex], L[P.rightPinky])],
  upperLeg_L: (L, P) => [L[P.leftHip], L[P.leftKnee]],
  lowerLeg_L: (L, P) => [L[P.leftKnee], L[P.leftAnkle]],
  foot_L: (L, P) => [L[P.leftAnkle], L[P.leftFootIndex]],
  toes_L: (L, P) => [L[P.leftHeel], L[P.leftFootIndex]],
  upperLeg_R: (L, P) => [L[P.rightHip], L[P.rightKnee]],
  lowerLeg_R: (L, P) => [L[P.rightKnee], L[P.rightAnkle]],
  foot_R: (L, P) => [L[P.rightAnkle], L[P.rightFootIndex]],
  toes_R: (L, P) => [L[P.rightHeel], L[P.rightFootIndex]],
};

// Note on neck: Pose has no dedicated neck landmark. The neck segment
// here is the upper half of the shoulder-mid -> ear-mid axis — a
// starting proxy, not a measured neck joint. See the doc.
export function poseLandmarksToBoneSegments(landmarks) {
  if (!Array.isArray(landmarks) || landmarks.length < 33) {
    throw new Error('MediaPipe skeleton: need all 33 pose landmarks');
  }
  const out = {};
  for (const [job, fn] of Object.entries(SEGMENTS)) {
    const [from, to] = fn(landmarks, POSE);
    const d = sub(to, from);
    const vis = [from, to].map((p) => (p.visibility ?? 1));
    out[job] = {
      from: { x: from.x, y: from.y, z: from.z },
      to: { x: to.x, y: to.y, z: to.z },
      dir: unit(d),
      dirYUp: toYUp(unit(d)),
      // Normalised units, NOT metres. Scale at retarget time.
      length: len(d),
      lowConfidence: Math.min(...vis) < 0.5,
    };
  }
  return out;
}

// Blendshapes in: [{ categoryName, score }] (MediaPipe format).
// Out: { name: value } for the 52 ARKit keys only, clipped per
// FACE_CLIP_NOTES, smoothed against `prev` when given:
//   value = prev + smooth * (target - prev), default smooth 0.6.
// Unknown category names are dropped (not invented into sliders) and
// returned in `dropped` so the host can see what was ignored.
export function faceBlendshapesToSliders(blendshapes, prev = {}) {
  const sliders = {};
  const dropped = [];
  for (const b of blendshapes ?? []) {
    if (!ARKIT_52.includes(b.categoryName)) { dropped.push(b.categoryName); continue; }
    const notes = FACE_CLIP_NOTES[b.categoryName] ?? {};
    let target = clip01(b.score);
    if (notes.deadzone && target < notes.deadzone) target = 0;
    if (notes.cap !== undefined) target = Math.min(target, notes.cap);
    const smooth = notes.smooth ?? 0.6;
    sliders[b.categoryName] = prev[b.categoryName] === undefined
      ? target
      : prev[b.categoryName] + smooth * (target - prev[b.categoryName]);
    sliders[b.categoryName] = clip01(sliders[b.categoryName]);
  }
  for (const name of ARKIT_52) if (sliders[name] === undefined) sliders[name] = prev[name] ?? 0;
  return { sliders, dropped };
}

// VRM 1.0 spring bone -> Physique Lab jiggle chain STARTING values.
// VRM inputs (per spring joint): stiffness, dragForce, gravityPower,
// gravityDir {x,y,z}, hitRadius. Outputs are starting values ONLY:
// they must be measured (bounce frequency, damping, overshoot, settle
// to +/-5%, per the universal skeleton pipeline) before any chain is
// called tuned. Clipping is deliberately conservative: a VRM value
// outside its usual range is clamped, never passed through raw.
// Mapping rationale (starting point, not physics proof):
//   stiffness  -> springFrequencyHz: stiffer spring = faster bounce.
//   dragForce  -> dampingRatio: more drag = less overshoot.
//   gravityPower -> gravityScale: how much the chain sags.
//   hitRadius  -> collisionRadius: kept as-is (metres in VRM), clamped
//     to a sane range so a bad value cannot swallow the body.
export function vrmSpringToJiggleStartingValues(spring = {}) {
  const stiffness = clamp(spring.stiffness ?? 0.5, 0, 1);
  const drag = clamp(spring.dragForce ?? 0.5, 0, 1);
  const gravityPower = clamp(spring.gravityPower ?? 0, 0, 2);
  const gravityDir = spring.gravityDir ?? { x: 0, y: -1, z: 0 };
  const gl = Math.hypot(gravityDir.x, gravityDir.y, gravityDir.z) || 1;
  return {
    springFrequencyHz: 1 + stiffness * 4, // 1..5 Hz starting range
    dampingRatio: 0.15 + drag * 0.65, // 0.15 (bouncy) .. 0.80 (dead)
    gravityScale: gravityPower,
    gravityDir: { x: gravityDir.x / gl, y: gravityDir.y / gl, z: gravityDir.z / gl },
    collisionRadius: clamp(spring.hitRadius ?? 0.05, 0.01, 0.3),
    _startingValuesOnly: true,
  };
}

// Which Physique Lab jiggle chains a VRM spring joint can seed.
// VRM spring joints are named by the creator (e.g. "breast_L"); this
// table is a NAME HINT for the host to confirm per model, not an
// automatic match — a misnamed VRM joint must not silently drive the
// wrong chain. Chains come from the universal skeleton extra_chains.
export const VRM_SPRING_TO_JIGGLE_CHAINS = {
  breast: ['breast_L', 'breast_R'],
  butt: ['butt_L', 'butt_R'],
  thigh: ['thigh_L', 'thigh_R'],
  belly: ['belly'],
  hair: ['hair'],
  tail: ['tail'],
  ear: ['ears_L', 'ears_R'],
};
