# tools/ai-animation — the hybrid AI animation pipeline

How Physique Lab makes motion without hand-posing it: footage
(owner-sent or AI-generated) is **tracked into data** by three control
passes, **baked onto each character's own rig**, **measured** from the
GLB, and only then **counted** in the game animation library and
layered in game by AnimStack. Every stage's failure is a named gap on
the clip — nothing is faked, borrowed, or silently filled.

## Layout

| Path | What |
|---|---|
| [`PIPELINE.md`](PIPELINE.md) | The six stages end to end: ingest → control passes → generation → retarget bake → measure → export → runtime, plus the procedural/physics layers |
| [`LICENSES.md`](LICENSES.md) | Licence ledger: every component pulled, referenced, or deliberately not pulled, with pins |
| [`rokoko/`](rokoko/) | Rokoko Vision Spec A (rank 1 of 6 AI-mocap systems): runbook (`SPEC-A.md`), machine config (`rokoko.json`), step-5 Blender driver (`retarget_vision_fbx.py`), follow-up proof spec (`PROOF.md`), verify evidence + manifest (`evidence/`) |
| [`control-passes/`](control-passes/) | Body / face-expression / gesture pass definitions (`physique-lab.control-passes/1`) — extractors, outputs, AnimStack layer roles, quality gates |
| [`workflows/`](workflows/) | ComfyUI workflow JSONs for the generation stage (Wan 2.1 I2V on a T4) + the T4 runbook |
| [`export/`](export/) | `export_to_library.py` (pipeline index → game-library delta, `physique-lab.animation-library/1`) and `validate_workflow.py`, with the recorded smoke run |
| [`usage/IN-GAME-USAGE.md`](usage/IN-GAME-USAGE.md) | How the runtime picks and layers pipeline clips: base-layer selection, masked face/gesture layers, the arm-motion and loop gates |

## What it can do now (2026-11-09)

- **Track** any video on three passes with pinned, Apache-2.0
  extractors (MediaPipe 1.1.0 pose/face/hand + DWPose), in the exact
  CSV/summary formats the mocap index builder and retarget bake
  already consume — face in the ARKit-52 vocabulary the characters'
  face channels speak.
- **Export** the mocap index (205 held retarget entries) into
  game-library format: smoke-verified — 204 entries converted, 1
  correctly skipped as already in the library, 0 rejected, 0
  validation errors, every unmeasured field named as a gap instead of
  invented. See `export/SMOKE-REPORT-2026-11-09.md`.
- **Queue-ready generation**: the Wan 2.1 14B I2V workflow is
  structurally validated (11 nodes, 14 links, all classes verified)
  and the T4 runbook's model URLs are checked. Generated footage
  re-enters the same tracking/bake/measure path as camera footage and
  earns a `GENERATED` library label only by passing the same
  measurement rules.

## What it can do now — Rokoko Vision (2026-11-22)

- **Retarget a Vision FBX onto Adri/Kiriko** through the vendored
  Rokoko addon: the runbook, machine config, and step-5 driver are
  wired in [`rokoko/`](rokoko/) and the Stage-3 alternate path is
  documented in [`PIPELINE.md`](PIPELINE.md). Wiring validated without
  a Blender run (driver syntax clean, config parses, operator ids
  cross-checked against the vendored addon source on main, mirroring
  the proven PR #245 verify script). The end-to-end run on a real
  Vision FBX is the named gap below — see
  [`rokoko/PROOF.md`](rokoko/PROOF.md) for the exact follow-up command.

## Named gaps

1. **No GPU run yet.** The Wan workflow has never been executed from
   this tree — output quality, runtime VRAM fit and generation time
   are unmeasured. It needs a Kaggle/Colab T4 session run per
   `workflows/comfyui-t4-runbook.md`. (The workflow's structure and
   node classes were verified in Oct 2026; that is not a run.)
2. **No GENERATED clip exists.** The generate → track → bake →
   measure → count loop has not been run end to end once.
3. **Delta gaps stay open until Stage 4.** The 204 exported entries
   carry named measurement gaps (bones / fps / duration_s / loopable /
   moving_channels) that close only by measuring each GLB; merging
   the delta into the canonical library is a library-lane step under
   the exporter's `merge_rule`.
4. **No ControlNet-conditioned workflow landed.** The body pass
   defines the DWPose control sequence; the workflow JSON that
   conditions Wan generation on it is not in `workflows/` yet.
5. ~~HunyuanVideo not wired~~ **Wired 2026-11-09** as alternate engine via fetch-at-pin (see `hunyuan/README.md`); a GPU run of it is still unexecuted — same status as the Wan workflow's first run.
6. **No end-to-end Rokoko Vision run yet (2026-11-22).** Steps 1–4
   need a Rokoko account + the two phone takes + Create/Studio, and
   step 5 needs the driver run on the real Vision FBX in a lane with
   disk-write ability. Exact command: [`rokoko/PROOF.md`](rokoko/PROOF.md).

## Neighbours

- [`tools/performance-retarget`](../performance-retarget/) — the bake
  side (incl. the body-gait tissue layer).
- [`tools/reaction`](../reaction/) — the involuntary-reaction layer
  that composes under pipeline clips at runtime; never baked in.
- `docs/animation-library.md` — the library itself: what's counted,
  what isn't, and the counting rules this pipeline feeds.
