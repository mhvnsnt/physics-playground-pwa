# AI Animation Pipeline — how motion is made here

The rule this pipeline exists to enforce: **animation in Physique Lab is
generated or captured as footage, tracked into data, baked onto the
character's own rig, and measured before it counts.** Nothing is
hand-posed into existence, and no stage's output is trusted until the
next stage has measured it. A failure at any stage is recorded as a
named gap on the clip — never filled with invented data.

```
                        ┌──────────────────────────────────────────┐
                        │  STAGE 2 — GENERATION (optional branch)  │
                        │  Wan 2.1 I2V on ComfyUI (Kaggle T4)      │
                        │  conditioned on Stage-1 control data     │
                        └──────────────────┬───────────────────────┘
                                           │ generated footage
                                           ▼ (re-enters Stage 1)
 video ─► STAGE 0 ─► STAGE 1 ─► STAGE 3 ─► STAGE 4 ─► STAGE 5 ─► STAGE 6
 ingest   control    retarget   measure    export     runtime
          passes     bake                  to library  (AnimStack)
```

## Stage 0 — Ingest and archive

Every video (owner-sent footage or pipeline-generated footage) is
indexed before anything else happens to it, per the repo mocap rule:
verbatim URL + canonical URL, file hash, size, duration, and the
pipeline version that processed it. Raw video bytes stay on disk —
they do not go into git. Any video can be re-fetched from its URL and
re-run through a better pipeline later; that is why the index exists.

## Stage 1 — Control passes (the tracking stage)

Three passes run on **every** video, defined machine-readably in
[`control-passes/control-passes.json`](control-passes/control-passes.json):

| Pass | Extractor (pinned) | Output |
|---|---|---|
| Body pose | MediaPipe Pose Landmarker 1.1.0; DWPose via comfyui_controlnet_aux | pose CSV (one row per frame) + OpenPose-format skeleton control sequence |
| Face / expression | MediaPipe Face Landmarker 1.1.0 | per-frame ARKit-52 blendshape CSV + head matrix; per-video summary JSON |
| Gesture / hands | MediaPipe Hand Landmarker 1.1.0 + arm chain from the body pass | per-frame hand CSV (21 landmarks × 2 hands) |

The face pass speaks the **ARKit-52 vocabulary** because that is what
the characters' 52 bone-driven face channels are (ARCHITECTURE.md §6).
Expression channels are preserved unflattened end to end — identity
fitting stays expression-separated, and the expression/motion
signature is data, never baked into a neutral face.

Quality is measured per video (`pose_detect_rate`, `face_detect_rate`,
`hands_any_rate`) and carried onto the clip entry. Below tier B the
bake is flagged, not hidden. A pass that detects nothing is a named
gap on that clip.

## Stage 2 — Generation (video-gen branch)

Where no footage exists for a motion, the generation stage produces
footage — and that footage is then treated exactly like camera
footage: it re-enters Stage 1 and gets tracked, baked and measured
the same way. Generation never writes animation data directly.

- **Engine:** ComfyUI (GPL-3.0, run externally — never vendored)
  serving the **Wan 2.1 14B image-to-video** GGUF workflow in
  [`workflows/`](workflows/wan21-14b-i2v-t4.json), on a Kaggle/Colab
  T4 (16 GB) per [`workflows/comfyui-t4-runbook.md`](workflows/comfyui-t4-runbook.md).
  Model loading via city96/ComfyUI-GGUF (Apache-2.0, pinned commit in
  [LICENSES.md](LICENSES.md)); Wan 2.1 weights are Apache-2.0.
- **Conditioning:** the DWPose skeleton control sequence from Stage 1
  (ControlNet) plus a text prompt and a start frame. This is how a
  real performance can be re-rendered as new footage, or a described
  motion generated in a pose the library already trusts.
- **Alternate engine:** HunyuanVideo (Tencent) is the documented
  second option. It is **not wired**: no workflow is landed for it and
  its weights sit under the Tencent Hunyuan Community Licence (not
  OSI open source), so it needs a licence decision before any pull.
  See [LICENSES.md](LICENSES.md).
- **Honesty label:** a clip whose motion originates here is exported
  with the library's `GENERATED` label (defined by the exporter). The
  label says where the motion came from; the bake and measurement
  rules are identical to `RETARGETED`. Generation alone never makes a
  counted clip.

## Stage 3 — Retarget bake

Tracked data is baked onto the character's own rig by the existing
bake tooling (the video-mocap retarget and
[`tools/performance-retarget`](../performance-retarget/)), producing a
GLB whose animation moves that character's bones. The standing lesson
is baked into the gates: the v01 Kiriko bake drove spine/hips/legs
only because its pose data had no elbow/wrist drive — arms at rest are
recorded as a gap, not dressed up as a full-body clip.

### Alternate retarget path — Rokoko Vision (Spec A)

Rank 1 of the 6 AI-mocap systems surveyed 2026-11-16: video→motion
and text→motion in the browser, FBX export on the free Starter tier
with a Mixamo skeleton preset — the PP standard. It bypasses Stages
1–2: the motion arrives as a Mixamo FBX from Rokoko Studio, and only
the Blender leg (this stage) runs here. Full runbook:
[`rokoko/SPEC-A.md`](rokoko/SPEC-A.md); machine config
[`rokoko/rokoko.json`](rokoko/rokoko.json); step-5 driver
[`rokoko/retarget_vision_fbx.py`](rokoko/retarget_vision_fbx.py),
whose operator calls mirror the proven
`tools/blender/verify_rokoko_addon.py` (PR #245) exactly. Source
labels: Vision video→motion clips are `RETARGETED`; Create
text-to-motion clips are `GENERATED`. The vendored Rokoko addon lives
at `tools/blender/rokoko-studio-live-blender/` (v1.4.4, LGPL-3.0,
verified PR #245). Status 2026-11-22: wiring validated (driver syntax,
config parse, operator cross-check vs the vendored addon source); the
end-to-end run on a real Vision FBX is NOT yet run — the exact
follow-up command is in [`rokoko/PROOF.md`](rokoko/PROOF.md).

## Stage 4 — Measure (the library counting rules)

A clip counts only when it is a skinned, multi-keyframe animation
that actually moves the rig, measured from the GLB itself: animation
names, channel counts, keyframe counts, fps from the keyframe step,
skin joints, first-frame vs last-frame values on every channel, and
start/end velocity on moving channels. `loopable` is set from that
measurement, never from a guess. Pose CSVs, single-key poses, pose
libraries and unskinned files are tracking data or poses — not clips.
(Full rules: `docs/animation-library.md`, "How this was measured" /
"How to add a clip".)

## Stage 5 — Export to the game library

[`export/export_to_library.py`](export/export_to_library.py) converts
the mocap pipeline's index into game-library entries
(`physique-lab.animation-library/1`) and emits a **delta** against the
current library: existing (character, clip_name) pairs are skipped,
entries without provenance (sha256 + size) are rejected, and every
field the index did not measure is emitted as `null` **and** named in
the entry's `measurement_gaps`. The delta's `merge_rule` states how a
library update closes those gaps — only with values measured from the
GLB itself at Stage 4.

## Stage 6 — Runtime (where the game consumes it)

Clips reach the player through the **AnimStack** layered runtime —
see [`usage/IN-GAME-USAGE.md`](usage/IN-GAME-USAGE.md). In short: the
widest-coverage real clip is the base layer; performance, face and
gesture clips play as masked layers over it; the involuntary-reaction
system ([`tools/reaction`](../reaction/)) composes underneath at
runtime and is never baked into a clip.

## Procedural / physics layer

Two parts of the motion stack are procedural by design and live
**outside** the clip library, composing at runtime instead of baking:

- **Reaction / involuntary layer** (`tools/reaction`) — physiology
  curves (sample_curves.json, physiology.py) driving involuntary
  response under the voluntary performance.
- **Body-gait tissue layer** (`tools/performance-retarget/body-gait`)
 — measured gait/tissue parameters composed over a baked base clip.

Neither is ever presented as tracked or generated motion; they are
labelled layers with their own parameters and studies.

## What is proven vs unproven (2026-11-09)

Proven: the control-pass definitions against the installed MediaPipe
1.1.0 environment; the export step end-to-end (see
[`export/SMOKE-REPORT-2026-11-09.md`](export/SMOKE-REPORT-2026-11-09.md));
the Wan workflow's structure (validator, 11 nodes / 14 links, clean).

Unproven — named gaps, in [README.md](README.md#named-gaps): the first
GPU run of the Wan workflow from this tree, and the first end-to-end
GENERATED clip (generate → track → bake → measure → count).

Rokoko Vision (added 2026-11-22): the wiring is validated — the
step-5 driver mirrors the proven verify script's operator calls, the
config parses, and the operators exist in the vendored addon on main.
The end-to-end Vision run (account → phone takes → Create → Studio →
driver on a real Vision FBX) is unproven; see
[`rokoko/PROOF.md`](rokoko/PROOF.md) for the exact follow-up command.
