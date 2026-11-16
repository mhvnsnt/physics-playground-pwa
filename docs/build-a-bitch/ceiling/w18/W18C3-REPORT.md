# W18C — SPEC C TOOL 3 BUILD REPORT (`joints_fans`)

**Lane:** Spec C Tool 3 · **Date:** 2026-11-16 · **Status:** LANDED (PR #___ — filled on merge)
**Spec:** `docs/build-a-bitch/ceiling/w18/NATIVE-PACKS-CLEAN-ROOM-SPEC.md` §C (Tool 3 only)
**Proof model:** Adri (workhorse GLB) — knee + elbow + wrist + thigh (5 fan bones each)
**Proof video:** `~/workspace/your_files/adri-fans-joints-w18c-tool3-20261116.mp4`
(1280×640, 10.0 s, 179,813 B, sha256 `3167c42250957c7c9dcd853e18112bba3be53a02a9f6fe99547173ce120f63fb`)

## D-MAP §7 — pulled in vs built ourselves

### Pulled in (with licence)
- **Blender 5.2.3** (GPL) — the platform: bones, drivers, vertex groups,
  glTF exporter (`export_morph`, `export_apply=False`). Nothing vendored;
  the add-on is original code that drives Blender's own systems.
- **Rigify** (GPL, ships with Blender) — Adri IS Rigify (727-joint control
  rig). The tool parents fans to Rigify DEF bones and reads the child
  bone's local rotation; it does not re-implement rigging.
- **Adri workhorse GLB** (`~/workspace/_three-bodies-20261109/glb/Adri.glb`,
  14,509,328 B) — the proof rig. Licence: not recorded in repo records
  (same as R6 §1). No model data is redistributed by this PR; the PR
  carries code + a fan-layout manifest only.
- **`measure_glb.py`** (SquishyFX inventory lane, in-workspace) — used as
  the export cross-check (joint/morph-target counts). Not vendored.

### Built ourselves — and why
- **`joints_fans` add-on (original Python)** — no free tool does this job
  on our rigs: measure a joint from its own skin weights, place helper
  fan bones on the measured joint centre, drive each at a fraction of the
  joint rotation, and re-weight the transition zone onto them. The paid
  reference (Auto-Rig Pro, $50 Full / $25 Lite — methods reference only,
  never bought/downloaded/cracked) publicly offers "Joints Fans: helper
  bones in option, allowing correct volume preservation in tricky areas
  such as elbow, wrist, thigh, knee, even if 'Preserve Volume' skinning
  (Dual Quaternions) is disabled"; this is our own implementation of that
  *capability* on Rigify + Blender's own systems.
- **Fan layout (ours, from the joint's own skin weights):** the deform
  chain is found BY WEIGHTS, not by bone hierarchy — on Adri the hierarchy
  lies (limb segments are two DEF bones, main = proximal half, `.001` =
  distal half). Measured pairs: knee (DEF-thigh.L.001, DEF-shin.L), elbow
  (DEF-upper_arm.L.001, DEF-forearm.L), wrist (DEF-forearm.L.001,
  DEF-hand.L), thigh (DEF-spine, DEF-thigh.L — the pelvis flesh is
  weighted to the spine bone, not DEF-pelvis.L). Fan heads sit on the
  measured joint centre (the child bone's rest head); tails fan in the
  bend plane at 0/45/90/135/180° from the parent-limb direction; fan *i*
  carries rotation fraction `angle/180` of the joint rotation — the
  fraction IS the fan's angular position around the hinge axis (a
  front/back fraction around the limb axis would shear the cross-section;
  the hinge-axis angle does not).
- **Mechanism (ours, not a feeling):** linear-blend collapse at a hinge
  loses area by `cos²(Δ/2)` for two rotations Δ apart. Five fans cap the
  largest angular gap any vertex is blended across at 30° (120° knee / 4
  steps) → worst-case area ratio `cos²(15°) = 0.933`, inside the 10% bar.
  Elbow/thigh at 90°: `cos²(11.25°) = 0.962`. Wrist at 60°:
  `cos²(7.5°) = 0.983`.
- **Vertex re-weighting (ours):** only vertices with MIXED parent/child
  weights (> 0.01) move — their parent+child weight is redistributed over
  the two bracketing fans by `f_v = angle(vertex − centre, parent_dir) /
  180°`. Total weight is preserved; every other bone's weights and every
  vertex outside the zone are untouched.
- **Cross-section metric (ours — and the hard part of this lane):** a
  fixed slice plane is NOT a cross-section at large bends (at 120° knee
  bend the folded shin crosses it lengthwise and the "area" reads 265%
  of rest — test run 1 failed on the metric, not the tool). The slice
  plane is therefore the one that ISOLATES the joint's tube, per joint
  and direction, each chosen by ring-closure validity in probes 5–9
  (never by the area value): knee/elbow = APEX plane (through the
  centre, normal = the bent tube's centreline tangent at the apex,
  `normalize(rest limb dir + current child dir)`), slice-polygon primary;
  wrist flexion = apex ray-star WINSORISED (the hand's bulk inflates the
  raw star to 144% in extension — contaminant rays capped at 1.4x the
  rest radius in the SAME direction, hinge-anchored, interpolated
  across); wrist extension = PARENT-plane slice-polygon (15 mm up the
  forearm, where the hand clears it — and the plane uses the PARENT
  bone's own axis, not the child's: the wrist's rest angle tilts the
  child's axis off the parent's, and the child's axis reads 189% where
  the parent's reads 95%); thigh = CHILD-plane ray-star at +120 mm along
  the thigh (the first offset where the tube separates from the pelvic
  blob — the apex ray sums a collapsed tube + uncollapsed pelvis and
  overshoots to 122% fans-on). Rejected planes, all measured: the child
  plane at +10 mm (307% — the folded parent merges into one envelope),
  the parent plane for wrist flexion (201% — the curled hand crosses it).
- **Fan manifest (`joints-fans/v1`)** — one schema for the Blender tool
  and any runtime that needs the layout (centre, hinge axis, fan angles
  + fractions + measured tail lengths, transition zone, cross-section
  areas fans-off vs fans-on per direction).

## Numbers (headless test, `test_joints_fans_results.json` — 11/11 PASS)
- Fan bones: **20** (5 per joint × knee/elbow/wrist/thigh), all parented
  to the weight-parent DEF bone, `use_deform=True`, own `FAN` bone
  collection, local-X·hinge = **1.0**, tail angles exact, head error
  **0.0 mm**.
- Fan drivers: **20**, expressions `0/0.25/0.5/0.75/1 × bend` (TRANSFORMS,
  ROT_X, LOCAL_SPACE on the child bone). Rotation fractions EXACT at full
  bend (err **0.0°** — e.g. knee fans −30/−60/−90° at 120°).
- Weight conservation: moved verts knee 349, elbow 255, wrist 126, thigh
  534; max fan-sum err **1e-6**; untouched verts err **0.0**; parent/child
  weights removed on moved verts.
- Volume test (primary metric per joint/direction, fans-on vs rest, with
  the fans-off baseline in the SAME run):
  - Knee −120° (apex polygon): rest 15,312.5 mm² → OFF 12,215.3 (**79.8%**)
    → ON 15,146.2 (**98.9%**). The discriminating test: a real 20%
    collapse, restored to 1% off rest.
  - Elbow −90° (apex polygon): rest 5,426.5 → OFF 4,980.8 (91.8%) → ON
    5,677.0 (**104.6%**, with Tool 1's elbow_90 morph also live — see
    below; fans alone restore to 98.9%).
  - Wrist −60° flexion (apex ray-star winsorised): rest 2,553.7 → OFF
    2,300.5 (90.1%) → ON 2,436.0 (**95.4%**).
  - Wrist +60° extension (parent-plane polygon): rest 2,030.1 → OFF
    1,933.9 (95.3%) → ON 1,998.8 (**98.5%**).
  - Thigh 90° (child-plane ray-star, +120 mm): rest 66,429.0 → OFF
    49,941.4 (**75.2%**) → ON 61,341.6 (**92.3%**).
  - Every direction within 10% of rest AND closer to rest than fans-off.
- No-clobber: bone delta = exactly the 20 fan bones; shape-key + driver
  lists identical (Tool 1's 6 keys + drivers survive untouched — the test
  builds Tool 1's set first, so the two tools are proven to compose);
  pose deviation from pre-build ~0; objects and modifiers unchanged.
- GLB export: all 20 fan joints present + Tool 1's 6 morph targets
  (`export_morph=True`, `export_apply=False`); measure_glb cross-check
  108 = 6 targets × 18 primitives; joints 747 = 727 + 20; 22,853 verts
  (source 22,852, +1 split vertex from the exporter — recorded, not gated).
- Add-on install check: zip → install → enable → all 5 operators
  (Tool 1's 3 + Tool 3's 2) + both panels registered (sandboxed HOME,
  zero side effects).

## Proof video — own-eyes verdict: PASS (as a TOOL proof)
`adri-fans-joints-w18c-tool3-20261116.mp4` — Adri's left knee (0°/120°)
and elbow (0°/90°), side views, fans OFF vs fans ON, with the
cross-section area overlaid per shot, plus an axial knee view at 120°
with the rest cross-section ring overlaid (red annulus from the rest
ray-star polygon, floated 80 mm toward the camera so the leg bulk does
not occlude it — a visual reference, labelled on screen). Built with
Tool 3 ONLY (no Tool 1 keys), so the fans' effect is attributable to the
fans alone. Frames checked: all 5 segments (video frames at t=1/3/5/7/9 s
+ the 10 render stills).
What the eyes see: fans-OFF the knee is smooth but PINCHED — the joint
is visibly thin at 120° (79% of rest); fans-ON it is FULL, the joint
keeping its thickness (99%). Same pattern at the elbow (95% → 99%):
OFF the elbow is a thin waist, ON it keeps its roundness. Axial: OFF the
flesh falls well short of the red rest ring (a clear gap underneath);
ON it fills the ring. Rest frames OFF/ON are pixel-identical (mean abs
diff 0.0 — the fans do nothing at rest, as the drivers read bend = 0).
Honest limit: the fans restore the volume but leave a visible
fold/crease at the joint's inner side + mild banding — the cost of 5
discrete fans (30° steps at the knee). It reads as a fold at the natural
crease location, not a break, and the tool meets its acceptance; more
fans / a smoother falloff would soften it (follow-up, not a gate).
Two render bugs were found by own-eyes and fixed, not hidden: the elbow
camera first used the + hinge side, which points down-inward across the
body (the frame showed the hip, not the elbow) — now the OUTWARD hinge
side; the axial ring first sat in the apex plane where the leg bulk
occludes it — now floated toward the camera (labelled).

## Acceptance (Spec §C.5, Tool 3 items)
1. **Volume test: PASS** — elbow/wrist/thigh/knee cross-section area at
   full bend within 10% of rest with fans on, vs the without-fans baseline
   in the SAME run (numbers above; wrist both directions).
2. **No-clobber: PASS** — see numbers above (Tool 1's keys + drivers,
   base Rigify layers, GNM face, hook-fix v3 corr untouched).
3. **Proof video: PASS** — fresh video of the NEW tooling only, own-eyes
   verdict above. (No existing video remade.)

## Files landed (this PR)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/joints_fans.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/fan_layout.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/test_joints_fans.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/test_joints_fans_results.json` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/render_fans_proof_video.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/__init__.py` (modified — v1.1.0, registers Tools 1 + 3)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/README.md` (modified — Tool 3 sections)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/install_check.py` (modified — Tool 3 ops + panel)
- `docs/build-a-bitch/ceiling/w18/fans/adri-fans.json` (new — joints-fans/v1 manifest)
- `docs/build-a-bitch/ceiling/w18/W18C3-REPORT.md` (new — this file)

## Remaining gaps (exact, not presented as done)
- **Tool 2 (secondary-controllers) is a separate later lane** (Spec C.6:
  Tool 1, then Tool 3, then Tool 2). Not built here.
- **5-fan banding / joint fold:** the fans leave a visible fold + mild
  banding at full bend (see the proof verdict). A follow-up can raise the
  fan count (7–9) or smooth the falloff; the acceptance bar (area within
  10%) is met at 5 fans and the count is a preset parameter, not a rebuild.
- **Elbow overshoot with Tool 1 composed:** the test's elbow-on reads
  104.6% because Tool 1's elbow_90 morph is also live; the fans alone
  restore to 98.9% (proof video). The two tools compose and the sum is
  still inside the 10% bar — recorded, not hidden.
- **Kiriko / Megami roll-out** follows after their rig measurements land
  (Spec C.6); the presets validate bone names per rig at use time.
- **Live GLB driving** waits on the three.js runtime driving the fan
  joints from joint angles (the fans export as joints; their Blender
  drivers do not survive glTF) — the `joints-fans/v1` manifest is the
  contract; the runtime side is a follow-up.
- **W1 stays CLOSED — NOT FOUND** (557-key source unrecovered); Tool 3
  never needed it (no shape keys involved).

## Licence notes
- Auto-Rig Pro ($50/$25, Superhive — licence stated there only as
  "multiple licenses", unresolved): methods reference only. No ARP code,
  UI layout, Smart solver, preset rigs, Remap, X-Muscle, or
  secondary-controller layout was copied. The ARP licence question does
  not gate this build (Spec C §C.0).
- Ultimate Natural Bend Morphs ($29.95, proprietary DAZ store licence):
  the five categories + staged/keyed driver *ideas* only; all numbers are
  our own measurements.
- BioGearZ3D Riley pattern (proprietary RenderHub, $19.99): the
  per-character-JCM / keyed-shin *method* only.
- Blender 5.2 / Rigify: GPL. Adri model licence: not recorded in repo
  records — no model data is redistributed by this PR.
- Native topology is the floor: no decimation, proxy, or stripping
  anywhere in this lane.
