# Stage 1 — STATUS (STAGED, 2026-11-06)

## What this stage delivered

Complete setup package in `~/workspace/lifelike-stack/stage1-lyra-gasp/`:
README + 6 docs (`01-` GASP acquisition, `02-` plugins, `03-` Pose Search
schema, `04-` retarget plan + female dataset, `05-` quality switch +
warping, `06-` Editor checklist) + 4 machine-checkable files
(`plugin-enablement.json`, `pose-search-schema.json`,
`female-locomotion-dataset.csv`, `retarget-map-heroine.json`).

Skeleton update (only config/text, as tasked):
- `~/workspace/lyra-5.8-skeleton/Lyra.uproject` — added PoseSearch,
  Chooser, MotionTrajectory, MotionWarping, Mover, NetworkPrediction to
  the Plugins array. `EngineAssociation` untouched (`"5.8"`).
  Valid JSON after the edit (checked with `python3 -m json.tool`).
- `~/workspace/lyra-5.8-skeleton/Config/DefaultEngine.ini.changes.txt`
  — appended a Stage 1 section (plugin enables + DefaultEngine /
  DefaultGame notes). No other skeleton file touched. No Lyra Content
  copied, no `.uasset` created, no Editor run claimed.

## Checkable here (verified on disk)

- [x] All 4 JSON/CSV files parse; CSV has 22 rows (15 top-15 clips +
      2 backups + 5 gaps), frame counts match `models-do-top15/STATUS.md`.
- [x] Plugin list matches the published GASP 5.6 list (Epic forums) +
      AAMS enable order; Mover/Simple Spring + Smooth Walking and the
      5.8 Chooser Pose Match Column match Epic's 5.8 blog.
- [x] GASP 5.8 exists and is free on Fab (Epic 5.8 blog + Fab listing,
      $0, UE 5.4–5.8, 500+ animations, +400 in 5.7). No download
      attempted here — needs Jay's Epic sign-in.
- [x] `.uproject` edit is valid JSON; `EngineAssociation` still `"5.8"`.
- [x] No Blender started; BLENDER-LOCK respected; Qhala / live site /
      v151 blend untouched.

## Owed — needs the Windows / UE 5.8 machine

1. Jay's Epic sign-in + GASP 5.8 claim/download from Fab + Create
   Project (see `01-`). Legendary CLI is NOT verified for Fab sample
   projects — Launcher is the route.
2. Lyra version decision (Jay's): use `mhvnsnt/Lyra` 5.3 as-is, or
   upgrade to 5.8. Do NOT mix 5.3 Content with a 5.8 engine.
3. Editor pass per `06-editor-checklist.md`: confirm plugins on disk
   (esp. `BlendStack` — exact name unverified, see `02-`), migrate
   GASP locomotion, build IK Rig/Retargeter, Schema/Database/Chooser,
   AnimBP in the warping order in `05-`.
4. First video proof: walk / stop / 180° turn / slope, High + Low.
5. Phone cost measured ON A PHONE. The 0.25 ms (motion matching) vs
   0.008 ms (state machine) numbers are PC-measured (UE 5.7, Unreal
   Insights) — not phone numbers.

## Owed — needs Blender / tracking (queued behind BLENDER-LOCK)

6. Adri limb-axis probe (unmeasured) before any Adri bake.
7. Bakes for the 13 not-yet-rendered top-15 clips (295 + 151 done).
8. New capture: female straight walk/run cycles, turn-in-place
   45/90/180, start/stop set, stairs/slopes, sit/stand/lie — the
   top 15 does NOT cover these (named as GAP-01..05 in the CSV).

## Honest limits carried into this stage (not hidden)

- The 2D-proxy bake has no yaw channel: turns are lean-split proxies.
- Fingers are not keyed; face axis is per-model; Kiriko needs 258
  override constraints muted, Pond needs IK muted, or bakes cancel.
- GASP's dataset is male-presenting: the heroine database must be
  re-built with female retargets weighted above GASP defaults, or the
  search keeps picking male-gait poses.
- Slope Warping is not trusted (still in development) — ship Foot
  Placement + Leg IK.

## Stage 2 handoff notes (procedural life layer)

- Stage 1's AnimGraph ends at Output Pose with the warping chain
  (see `05-`). Stage 2 layers go AFTER Leg IK and BEFORE Output Pose:
  idle → locomotion → reach/grab → gaze → breathing → saccades →
  blink → head (research report §2 controller-stack order).
- Stage 2 needs from stage 1: the heroine AnimBP asset name + the
  skeleton it is bound to (decided in the Editor pass), and the idle
  clips in the database (301/070/386/034/333 are the idle/sway set).
- Stage 2 is PWA-lab led (proof can land here with video); its UE
  design should reuse the same layer order and the same blink/saccade
  numbers (blink 15–20/min, 100–400 ms, close fast/open slow;
  saccades 2–5/sec, 20–50 ms; eye-contact lock ~3.3 s) so the two
  lanes do not drift apart.
- Do not start stage 2's Blender work until BLENDER-LOCK frees; its
  PWA-lab work needs no Blender.
