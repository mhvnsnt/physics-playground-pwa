# Extra-3 C — MediaPipe Pose/Face + VRM mapping

Plain version: the phone camera watches you, on the phone itself, and
turns that into movement for a Physique Lab character — body from
Pose, face from Face, jiggle starting numbers from VRM spring bones.
Nothing leaves the phone. No website gets your face. No face-recognition
service is involved at any point.

## Privacy and scope — read first

- **On-device only.** MediaPipe Pose Landmarker and Face Landmarker
  run locally via `@mediapipe/tasks-vision` (WASM, GPU delegate where
  available). Camera frames are processed on the device and discarded.
- **No third-party face service.** No face upload, no cloud face API,
  no face template stored, no identity or recognition. Landmarks and
  blendshape scores are movement numbers, not an ID.
- **No model files bundled or downloaded here.** The MediaPipe
  `.task` files (pose landmarker, face landmarker) are a later host
  setup step, fetched by the user from MediaPipe's own distribution.
  This task wrote mapping math only and tested it on synthetic
  landmarks — no camera was opened, no real face was processed.
- **No VRM model was imported here.** VRM mapping below uses the
  VRM 1.0 humanoid bone names already in the universal skeleton map.
  A real VRM file still needs its own import + licence check.

## C1 — Pose landmarks -> the 21 canonical bone jobs

MediaPipe Pose gives 33 landmarks. Index map (person's left/right,
not image left/right):

| Index | Landmark | Index | Landmark |
|-------|----------|-------|----------|
| 0 | nose | 17 / 18 | left / right pinky |
| 1–3 | left eye inner / eye / outer | 19 / 20 | left / right index |
| 4–6 | right eye inner / eye / outer | 21 / 22 | left / right thumb |
| 7 / 8 | left / right ear | 23 / 24 | left / right hip |
| 9 / 10 | mouth left / right | 25 / 26 | left / right knee |
| 11 / 12 | left / right shoulder | 27 / 28 | left / right ankle |
| 13 / 14 | left / right elbow | 29 / 30 | left / right heel |
| 15 / 16 | left / right wrist | 31 / 32 | left / right foot index |

Each canonical job becomes one segment (from -> to). `mid(a,b)` is
the midpoint. The code in `C-mediapipe-skeleton.js`
(`poseLandmarksToBoneSegments`) implements exactly this table:

| Job | From | To | Note |
|-----|------|----|------|
| hips | mid(hip_L, hip_R) | mid(hipsMid, shouldersMid) | trunk base |
| spine | mid(hipsMid, shouldersMid) | mid(shoulder_L, shoulder_R) | lower trunk |
| chest | mid(shoulder_L, shoulder_R) | mid(ear_L, ear_R) | upper trunk |
| neck | mid(shouldersMid, earsMid) | mid(ear_L, ear_R) | PROXY — see below |
| head | mid(ear_L, ear_R) | nose | head axis |
| shoulder_L | earsMid | shoulder_L | collarbone proxy |
| upperArm_L | shoulder_L | elbow_L | |
| lowerArm_L | elbow_L | wrist_L | |
| hand_L | wrist_L | mid(index_L, pinky_L) | fingers follow Hand, as in A |
| shoulder_R | earsMid | shoulder_R | collarbone proxy |
| upperArm_R | shoulder_R | elbow_R | |
| lowerArm_R | elbow_R | wrist_R | |
| hand_R | wrist_R | mid(index_R, pinky_R) | fingers follow Hand, as in A |
| upperLeg_L | hip_L | knee_L | |
| lowerLeg_L | knee_L | ankle_L | |
| foot_L | ankle_L | footIndex_L | |
| toes_L | heel_L | footIndex_L | toe direction proxy |
| upperLeg_R | hip_R | knee_R | |
| lowerLeg_R | knee_R | ankle_R | |
| foot_R | ankle_R | footIndex_R | |
| toes_R | heel_R | footIndex_R | toe direction proxy |

Neck proxy warning: Pose has no neck landmark. The neck segment is
the upper half of the shoulder->ear axis. It is good enough to aim the
head, not good enough to call a measured neck joint. The retarget step
must refine it per model (neck length and pivot from the model's own
rig), and must not scale the whole head from this proxy.

Other Pose limits, stated plainly:

- **Directions, not rotations.** The skeleton returns segment
  directions (`dir` + Y-up `dirYUp`) and normalised lengths. Turning
  those into joint rotations is the retarget step, under the same
  world-delta rule as A (Mixamo T-pose warning applies here too).
- **Lengths are NOT metres.** Pose lengths are in normalised image
  units. Scale to the model at retarget time. Using them as metres
  will shrink or stretch the character with camera distance.
- **Low confidence is flagged, not hidden.** A segment whose endpoint
  visibility is under 0.5 gets `lowConfidence: true` and is still
  returned, so the host can hold the last good pose for a frame
  instead of snapping a bone to a bad guess. Dropping the bone
  silently would be worse.
- **Selfie mirroring belongs to the host.** MediaPipe labels are the
  person's left/right. If the preview is mirrored for the user, mirror
  the preview — do not flip the mapping, or left and right arms swap.
- **Occlusion is real.** Hands behind the back, feet out of frame,
  and side-on poses degrade Pose fast. The host must show a
  "move into frame" state instead of driving a character from garbage
  landmarks. That UI state is future work, not in this skeleton.

## C2 — Face landmarks -> ARKit-52 sliders

Face Landmarker reports 478 face landmarks AND a set of 52 blendshape
scores that match Apple's ARKit blendshapes. Physique Lab face sliders
use those same 52 names, 1:1 — no renamed sliders, no invented ones.
The full list lives in code as `ARKIT_52` in
`C-mediapipe-skeleton.js` and is not repeated here to avoid the list
drifting out of sync with the code. Groups, for reading:

- Brows: browDownLeft/Right, browInnerUp, browOuterUpLeft/Right
- Eyes: eyeBlink, eyeSquint, eyeWide, eyeLook (up/down/in/out), per side
- Cheeks/nose: cheekPuff, cheekSquint, noseSneer, per side where applicable
- Jaw: jawForward, jawLeft, jawRight, jawOpen
- Mouth: close, dimple, frown, funnel, left/right, lowerDown, press,
  pucker, roll (lower/upper), shrug (lower/upper), smile, stretch,
  upperUp, per side where applicable
- Tongue: tongueOut
- No neutral slider: the 52 keys contain no neutral entry. Neutral is
  simply all scores near 0.

### Per-key clipping notes (implemented in code, not just prose)

Every slider is clipped to 0..1 first — a blendshape score outside
that range is a sensor/model artefact, never a real face pose, and
must not reach the model. On top of that:

| Key(s) | Extra rule | Why |
|--------|-----------|-----|
| eyeBlinkLeft / Right | deadzone 0.08, smoothing 0.35 (fast) | Kills resting jitter; fast smoothing keeps blinks snappy instead of smeared half-closed |
| eyeWideLeft / Right | deadzone 0.05, smoothing 0.6 | Small deadzone kills resting-eye jitter |
| jawOpen | cap 0.9, smoothing 0.6 | Full 1.0 over-opens most models |
| mouthPucker, mouthFunnel | cap 0.9, smoothing 0.6 | Same over-drive reason |
| tongueOut | deadzone 0.15, smoothing 0.5 | Tongue flicker at rest must not show |
| All other keys | clip 0..1, smoothing 0.6 | Default: smooth, no deadzone, no cap |

Smoothing is exponential: `new = prev + smooth * (target - prev)`.
Smoothing values above are STARTING values — if a face feels laggy,
lower them; if it jitters, raise them. Measure on a real face before
calling any of them tuned. Two sliders that fight (for example
mouthSmile vs mouthFrown on the same side) are both passed through;
resolving the fight belongs to the face rig's own rules, not to this
mapping, which must not silently delete one side's expression.

Face landmarks (the 478 points) are NOT mapped to sliders here. They
are the raw input Face Landmarker already turns into blendshapes. A
future step could use them for head pose or eye gaze refinement, but
inventing a second face mapping from raw points now would duplicate
what the blendshapes already do, worse.

## C3 — VRM spring bones -> Physique Lab jiggle chains

VRM 1.0 humanoid bones map to the same 21 jobs (see the universal
skeleton `VRM_1.0_humanoid` map — e.g. `hips`, `spine`, `chest`,
`leftUpperArm`, `leftLowerArm`, `leftHand`, `leftUpperLeg`,
`leftLowerLeg`, `leftFoot`, `leftToes`, mirrored for the right side).
That bone map is reused, not re-derived here.

VRM *spring bones* are separate from the humanoid bones: they are the
soft parts (hair, chest, skirt, tail, ears) that bounce after the body
moves. Each VRM spring joint carries: `stiffness`, `dragForce`,
`gravityPower`, `gravityDir`, `hitRadius`, plus collider groups.
Physique Lab jiggle chains (universal skeleton `extra_chains`) are:
`tail, ears_L, ears_R, hair, breast_L, breast_R, butt_L, butt_R,
thigh_L, thigh_R, belly`.

Starting conversion (`vrmSpringToJiggleStartingValues` in code):

| VRM input (clamped) | Jiggle starting value | Range |
|---------------------|----------------------|-------|
| stiffness 0..1 | springFrequencyHz = 1 + stiffness * 4 | 1..5 Hz |
| dragForce 0..1 | dampingRatio = 0.15 + drag * 0.65 | 0.15 (bouncy) .. 0.80 (dead) |
| gravityPower 0..2 | gravityScale = gravityPower | 0..2 |
| gravityDir (normalised) | gravityDir (unit vector) | unit length |
| hitRadius | collisionRadius, clamped | 0.01..0.30 m |

These are STARTING values only. The universal pipeline requires
measured tests before a chain is called tuned: bounce frequency,
damping, overshoot, settle to +/-5%, squash, volume loss, and a
no-clipping pass/fail. A VRM spring value that looks right on a VRM
model can still be wrong on a Physique Lab model with different mass
and scale — re-measure per model, per chain.

Name-hint table for spring joints (host must confirm per model —
a misnamed VRM joint must NOT silently drive the wrong chain):

| VRM spring name hint | Physique Lab chain(s) |
|----------------------|----------------------|
| breast | breast_L, breast_R |
| butt | butt_L, butt_R |
| thigh | thigh_L, thigh_R |
| belly | belly |
| hair | hair |
| tail | tail |
| ear | ears_L, ears_R |

Rules that prevent the classic mistakes:

- **One jiggle system per chain, never stacked** (universal pipeline
  rule). A chain driven by both a VRM spring conversion AND a
  Physique Lab spring will double-bounce. Pick one driver per chain.
- **Jiggle is physics after animation**, never baked into a clip
  (same rule as A, step 10). A VRM spring value baked into an
  animation file is not a jiggle setting.
- **Hit radius is collision, not softness.** A large `hitRadius`
  does not make a chain softer; it makes its collision ball bigger.
  Do not tune softness with it.

## Host wiring (later step, listed so it is not lost)

1. User grants camera permission (user's step, in the app, not here).
2. Host loads the pose + face `.task` files from MediaPipe's
   distribution, on-device, and creates PoseLandmarker + FaceLandmarker.
3. Per video frame, host calls `poseLandmarksToBoneSegments(pose)`
   and `faceBlendshapesToSliders(blendshapes, prevSliders)`, holds
   the last good pose on `lowConfidence` segments, and feeds the
   results into the existing retarget step — it does not invent a
   new retargeter.
4. VRM import (later, per model) reads spring joints, runs
   `vrmSpringToJiggleStartingValues` per joint, confirms the chain
   name hint by hand, and logs the starting values as "starting,
   unmeasured" until the pipeline tests pass.

## What this does NOT solve

- Full joint rotations / IK from Pose directions (retarget step).
- Neck, finger, and toe joints beyond the proxies named above.
- Head pose from face landmarks (Face Landmarker also reports a
  facial transformation matrix; using it for head rotation is a
  future host decision, not assumed here).
- Any tuning claim: every frequency, damping, deadzone, cap, and
  smoothing number here is a starting value until measured on a
  real model with a real camera.
