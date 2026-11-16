# Control passes — body, face/expression, gesture

Machine-readable definition: [`control-passes.json`](control-passes.json)
(format `physique-lab.control-passes/1`).

All three passes run on **every** video that enters the pipeline —
owner-sent footage and Stage-2 generated footage alike. Per the repo
mocap rule, tracking covers body, face, eyes, lips and hands; a pass
that produces no measured data on a given video is recorded as a
**named gap** on that clip. It is never synthesized, borrowed from
another video, or interpolated from another pass.

| Pass | Covers | Extractor | Feeds AnimStack layer |
|---|---|---|---|
| `body` | body, posture, locomotion, head orientation | MediaPipe Pose Landmarker 1.1.0; DWPose (MMPose / comfyui_controlnet_aux) | base candidate |
| `face_expression` | face, expression, eyes, lips, jaw, brows, talk cycle | MediaPipe Face Landmarker 1.1.0 (478 landmarks + ARKit-52 blendshapes + head matrix) | masked layer (face channels only) |
| `gesture` | hands, fingers, arms, gestures | MediaPipe Hand Landmarker 1.1.0 + arm chain from the body pass | masked layer (arm/hand chain) |

How the passes are used:

- **Bake input** — the CSV outputs (pose / blendshape / hand) are the
  exact formats the mocap index builder and the retarget bake already
  consume.
- **Generation conditioning** — the body pass's DWPose skeleton
  sequence is the ControlNet control sequence the generation stage
  holds poses against (see `../PIPELINE.md` Stage 2).
- **Runtime layering** — each pass's bake lands on the AnimStack layer
  named in the JSON's `animstack` block, with the gate stated there
  (arm-motion gate for body/gesture, unflattened-channels rule for
  face). See `../usage/IN-GAME-USAGE.md`.

Quality gates are per-video measurements (`pose_detect_rate`,
`face_detect_rate`, `hands_any_rate`) carried in the per-video summary
JSON and onto the clip entry — tiers and failure handling are defined
in the JSON, not in prose, so the index builder and this doc can't
drift apart.
