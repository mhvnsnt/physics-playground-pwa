# In-game usage — how pipeline clips are picked and layered

This is the contract between the AI animation pipeline (offline) and
the game runtime. It is **additive docs/config only**: the pipeline
ships data in the library format and this spec; it does not touch the
front-end, panel, or presentation files. The runtime side is the
existing **AnimStack** layered runtime (`window.AnimStack`, loaded by
the model viewer) — Unreal AnimGraph / Unity-layer semantics
reimplemented for Three.js, per the owner's FULL-BODY COVERAGE +
LAYERING LAW and the REAL-SOURCE-ONLY LAW.

## The data the runtime consumes

- The game animation library, format `physique-lab.animation-library/1`:
  per-character clip entries with measured fields (frames, fps,
  channels, moving channels, loopable + loop check) and a source
  label — `REAL`, `RETARGETED`, `AUTHORED`, or `GENERATED` (pipeline
  origin; see PIPELINE.md Stage 2). Labels are player-visible honesty:
  the library screen shows them as badges, and a clip is only in the
  library at all once Stage-4 measurement counted it.
- Per-clip `passes_present` from the bake: which control passes
  (body / face_expression / gesture) produced measured data for that
  clip. A missing pass is a named gap on the entry, and the runtime
  treats it as one (below).

## Picking: base layer first

`AnimStack.build(clips)` runs when a character's clips load:

1. **Base layer** — `pickBase()` scores every clip by measured MOVING
   coverage (`analyze()` counts bones whose tracks actually change
   value, per path, above the variance thresholds), preferring
   idle/stance names and duration ≥ 0.8 s. The widest real full-body
   clip becomes the base. A partial clip can never be the base just
   because it was picked first.
2. **Player/performance pick** — the clip the player (or a performance
   trigger) selects plays as the top layer, never raw: see layering.

## Layering: masked composition, no dead bones

`composeLayered(base, top)` resolves the pick into one clip of real
keyframe tracks:

- Per bone+path, the top clip's tracks win **only where they MOVE**
  (measured variance). 
- Every bone+path the top clip leaves flat or untracked is filled
  from the base layer's real tracks for that bone+path.
- Result: after layering, per-bone MOVING coverage equals the base
  layer's full coverage. A leg-only step, a face pass, or an
  upper-body gesture layered over the base leaves **no bone sitting
  at bind pose** — the no-flat-T-pose law is enforced by construction,
  not by inspection.

Control-pass outputs map onto layers as defined in
[`../control-passes/control-passes.json`](../control-passes/control-passes.json):

| Pass output | Layer role | Mask |
|---|---|---|
| Body bake | base candidate | root, spine, neck/head, full arm+leg chains (joint level) |
| Face / expression bake | masked layer | face bones / ARKit-52 morph channels only, via `maskedClip()` |
| Gesture bake | masked layer | clavicle/shoulder → upper arm → forearm → hand/finger chain |

So an expression performance (e.g. a tracked talk/laugh take) plays as
a face-masked layer over whatever body clip is current, and a gesture
plays over both — the mix-and-match performance-layer pattern: capture
once, layer over any body base.

## The gates the runtime enforces

- **Arm-motion gate** — `anyArmMotion(clips)`: if no real clip moves
  a character's arm chain, the character is **not** presented as
  alive. That state surfaces as the named gap it is (per the anim
  audit), never as a T-pose with a breathing shader over it.
- **Face gate** — a clip whose face pass moved nothing carries face
  as a named gap; the runtime does not synthesize expression.
- **Loop rule** — `loopable` comes from Stage-4 first/last-frame
  measurement. Non-loopable clips clamp at the last frame and stop,
  even when loop playback is on (looping them would visibly jump).
- **Labelled additive only** — `ModelPrep.IdlePose` remains available
  as a clearly labelled additive component for labs that opt in. It is
  never the base layer and never presented as a model's animation.

## Underneath: the involuntary layer

The reaction system ([`tools/reaction`](../../reaction/)) composes
**under** the voluntary performance at runtime — physiology-driven,
parameterized per character, and never baked into any clip. Pipeline
clips therefore never need to (and must not) contain involuntary
motion baked in; the layers stay separate so either can be re-driven
independently.

## What a new pipeline clip must carry to be playable

1. A counted library entry (Stage-4 measured; no open `measurement_gaps`
   on the fields the runtime reads: fps, frames, loopable).
2. `passes_present` from its bake, with gaps named.
3. Its source label — `GENERATED` clips are indistinguishable in
   handling from `RETARGETED` ones once counted; the label exists so
   provenance is never hidden, not to gate playback.
