# Mocap Lab wiring (2026-11-03)

Wires the finished mocap / video-study work into the PWA as three labs.
Cache: `physics-playground-v24`.

## Mocap Lab (`lab/lab-mocap.js`, picker: "Mocap Lab")

- Data: `content/mocap/flip.bvh` (the owner's flip mocap — MediaPipe Pose
  study, 19 joints, 513 frames @ 30 fps, cm, ZXY eulers),
  `content/mocap/events.json` (takeoff f222, inversion f247, landing f288,
  settle f339), `content/mocap/spring-fit-v1.json` (landmark fit),
  `content/mocap/spring-fit-v2.json` (deep-study surface fit).
- Retarget: BVH joints map onto HumanoidCore canonical bones
  (`MocapCore.JOINT2CANON` — a BVH joint carries the orientation of the
  segment to its child, so `LeftShoulder` drives `leftUpperArm`, etc.).
  World-space quaternion deltas from each skeleton's frame-0 rest pose,
  applied parents-first. The export is hip-centred (root position channels
  ≈ 0 — rotation only), so characters flip in place; root translation uses
  whatever delta the clip does carry, scaled by hips height.
- Playback: play/pause, frame scrub, speed 0.1–2×, loop, event-marker
  jumps. A BVH skeleton overlay (line skeleton beside the character)
  proves the parser independently of the retarget.
- Spring presets: "Fit v1 / Fit v2" chips apply the measured stiffness,
  damping and region sizes to the **Jiggle Bones** lab through its own
  `applyProfile()`. v2 notes kept honest in the readout: breast size 1.86
  is an upper bound (includes recovery swing), thigh is split L 1.65 /
  R 1.47 (the jiggle sim consumes the 1.56 mean).
- Tests: `tests/mocap.test.mjs` — parser shape (19 joints / 513 frames /
  60 channels) + FK arc validated against the source study's landmarks
  (torso up-vector +0.94 → −0.94 at f247).

## Face Parameters (`lab/lab-faceparams.js`, picker: "Face Parameters")

- Live2D Cubism-style parameter panel. The parameter set is grounded in
  the video study: V1's extraction recovered `l2d_angle_x/y/z`,
  `l2d_eye_open_l/r`, `l2d_mouth_open`, `l2d_mouth_form`, `l2d_brow_y`
  (data/video-study/v1/face_params.json); V6 is a Cubism eye-shape
  authoring close-up.
- Parameters drive FaceCore ARKit channels resolved onto morph targets,
  plus a supplementary resolver (`FaceParamsCore.resolveExtra`) for the
  custom morph naming the collected models ship (`Mouth.Open.Main`,
  `Eye.Close.L.001`, `Smile.001`, `Brow.Worry.R`, … — Essi resolves 20+
  channels). Angle / eyeball / jaw parameters drive HumanoidCore bones.
- Fallbacks are explicit: morphs+bones → bones-only note → "no face rig"
  state with no dead sliders. Shipped Lestya GLB kept only 2 morph
  targets (both filtered as explicit); the Blender face pipeline's ARKit
  shapes (tools/blender5/face) were not in that export, so Lestya is
  bone-driven here until a morph-bearing re-export lands.
- Expression presets (Smile / Surprise / Angry / Sad / Blink / Aah) are
  expressed as parameter values, Cubism-style. Breath animates the chest
  bone subtly while the lab is open.
- Tests: `tests/faceparams.test.mjs`.

## Video Study showcase (`lab/lab-showcase.js`, picker: "Video Study")

- Cards for all six studied videos from `data/video-study/index.json`
  plus per-video pose coverage (`pose.json`), transcript summary and OCR
  volume. V5's card replays the skeleton overlay live from the study's
  extracted landmark data (`content/mocap/overlay-2d.json`, 513 frames,
  gaps held) on a canvas, with event labels and a button into the Mocap
  Lab. Source videos are the owner's uploads: the repo `.gitignore`
  bans video files, so no clip is committed or hotlinked — data only,
  the same pattern the study viewer itself uses.

## Proof

Headless screenshots (Playwright Chromium, swiftshader) in
`~/workspace/agent-ops/proofs/mocap-lab-wiring/` — see the lane checkpoint
`~/workspace/agent-ops/checkpoints/mocap-lab-wiring.json` for the file
list and any gaps.
