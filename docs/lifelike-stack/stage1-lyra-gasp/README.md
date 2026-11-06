# Stage 1 — Lyra + GASP Motion Matching (UE lane, PREPARE)

**Status: STAGED — prepared, not built or tested in an Editor.**
There is no Unreal Editor on this VM, no GASP download here, and no Lyra
Content in the 5.8 skeleton. Nothing in this package claims an Editor run.
Every claim below is labelled STAGED (written to be checked in the Editor)
or VERIFIED ON DISK (checked on this machine).

**Plain words:** this is the walking system. Instead of hand-wiring every
walk → turn → stop change, the game searches a library of real movement
every frame and picks the pose that best fits where she is going. That is
motion matching. On weaker phones the same clips fall back to a simpler
switchboard (state machine). Same clips, two ways of picking them.

**Licence, on every file:** GASP and Lyra Content are Epic free sample
content, **UE-Only** — licensed for use only with Unreal Engine-based
products. They stay inside Unreal. They are NEVER copied into the Physique
Lab web lab / PWA. Our own models (Adri, Kiriko, Pond) are ours; GASP
animations are Epic's, used under that licence.

**Version rule (do not break it):** the engine fork is release/5.8 and the
5.8 skeleton says `EngineAssociation: "5.8"`. Use the **GASP 5.8** build.
`mhvnsnt/Lyra` Content is UE **5.3** — do NOT mix 5.3 Lyra Content with a
5.8 engine and call it working. That choice (use 5.3 Lyra as-is, or upgrade
to 5.8) is still Jay's, per `~/workspace/lyra-linux-fix.md`.

## Files in this package

| File | What it is |
|---|---|
| `README.md` (this file) | Index + status + what is checkable vs owed |
| `01-gasp-acquisition.md` | How to get GASP free from Epic, exact steps, licence |
| `02-plugin-enablement.md` | Every plugin to enable, what each does, exact `.uproject` entries |
| `03-pose-search-schema.md` | Pose Search schema for OUR female heroine skeleton |
| `04-retarget-plan.md` | IK Rig + IK Retargeter plan, GASP mannequin → heroine, tracked mocap → database |
| `05-quality-switch-and-warping.md` | High/low quality switch + warping order + Foot Placement |
| `06-editor-checklist.md` | Step-by-step Editor runbook on the Windows/UE machine |
| `STAGE1-STATUS.md` | Checkable vs owed, stage 2 handoff notes |
| `plugin-enablement.json` | Machine-checkable: exact plugin entries to add (STAGED) |
| `pose-search-schema.json` | Machine-checkable: schema design draft (STAGED) |
| `female-locomotion-dataset.csv` | Machine-checkable: which tracked clips feed the database |
| `retarget-map-heroine.json` | Machine-checkable: IK chain map draft, heroine skeletons (STAGED) |

## What was already true before this stage (verified on disk)

- `~/workspace/lyra-5.8-skeleton/Lyra.uproject` already enables
  `AnimationLocomotionLibrary` and `AnimationWarping`. It does NOT enable
  PoseSearch, Chooser, MotionTrajectory, MotionWarping, Mover, or
  NetworkPrediction — those are added by this stage (see `02-`).
  Its `EngineAssociation` is `"5.8"` and was NOT touched.
- `~/workspace/lyra-pattern/IK-Retarget-Map.md` + `finish-everything/unreal/ik-retarget-map.json`
  already set the rule: one IK Rig + IK Retargeter per SOURCE RIG TYPE
  (Rigify, Genesis, Mixamo, VRM), extra chains hand-mapped per character,
  never forced onto Manny bones. This stage follows it, it does not redo it.
- `~/workspace/models-do-top15/STATUS.md` — 15 tracked clips exist as CSVs
  (pose 33, face mesh + 52 blendshapes, hands, body params). Two are fully
  rendered so far (295 Pond, 151 Kiriko). No retarget GLB exists for the
  other 13 yet. This stage plans how those clips feed the Pose Search
  database; it does not bake them (Blender is held by the v151 anus-fix
  agent — BLENDER-LOCK — do not start Blender work here).

## What is checkable here, without an Editor

- All four JSON/CSV files parse (`python3 -m json.tool` / csv read).
- The plugin list in `02-` matches the GASP 5.6 plugin list published in
  the Epic forums + the AAMS integration guide (see sources in `02-`).
- The `.uproject` edit in `~/workspace/lyra-5.8-skeleton/` is valid JSON
  after the edit, with `EngineAssociation` still `"5.8"`.
- Every clip in `female-locomotion-dataset.csv` exists in
  `~/workspace/models-do-top15/STATUS.md` with the same frame counts.

## What needs the Windows / UE 5.8 machine (owed, not done)

1. Jay's Epic sign-in + GASP 5.8 download from Fab (see `01-`).
2. Open the project in the UE 5.8 Editor; confirm every plugin in `02-`
   is really present on disk (a plugin named in a `.uproject` that is not
   on disk makes the Editor abort at startup).
3. Create the IK Rig, IK Retargeter, Pose Search Schema/Database, Chooser
   tables and AnimBP in the Editor (`06-` is the runbook).
4. First motion-matching run on screen + video proof. A still is not proof.
5. Phone cost measured ON A PHONE. The 0.25 ms vs 0.008 ms numbers are
   PC-measured (UE 5.7, Unreal Insights) — see `05-`. They are not
   phone numbers.

## Sources

- Epic, GASP 5.8 update: https://www.unrealengine.com/tech-blog/download-the-latest-game-animation-sample-project-now-updated-for-ue-5-8
- Epic, GASP 5.7 update: https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7
- Fab listing (free, $0, UE 5.4–5.8, 500+ animations): https://www.fab.com/listings/880e319a-a59e-4ed2-b268-b32dac7fa016
- Epic forums, GASP migration plugin list (5.6): https://forums.unrealengine.com/t/gasp-migration-bug/2690323
- AAMS integration guide (plugin enable order): https://travistygames.com/docs/aams-integration/
- Research report this stage follows: `~/workspace/research_notes/lifelike-character-animation-industry-st-20261106-0741/report.md` §1 + §5 + 7-week build order (week 1–2).
