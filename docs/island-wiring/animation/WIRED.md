# Animation — WIRED.md (island game, Group 2)

Staged only. All paths under `~/workspace/island-wiring/systems/animation/`
unless a REUSED path is given.

## Wired (new glue, staged module + passing test)

| Tool / piece | What it does | Licence / cost | Status + proof |
|---|---|---|---|
| Stage→expression map (`stage_expression_map.json`) | Per stage: ARKit blendshape targets (0–1), blink/min + breath/min, idle layer, jiggle level, face recipe + status. Derived from the K1/K2 recipes and G-entries in ACTS-CATALOG; values PROPOSED, not tracked. Dead channels (cheekPuff, noseSneer) are never driven. | Own data; free | **WIRED** — `stage_expression_map.json`. Validated by test (all 5 stages, Unaware neutral, no dead channels). |
| Idle selector (`idle_selector.mjs`) | Glue only: reads the existing retarget plans + measured inventory, picks the base idle per character by the fixed rule LIVE → UAL-retarget-owed → OWED, and returns the stage layers (idle + expression + breath + jiggle) for the game to play. | Own code; free | **WIRED** — `idle_selector.mjs` + `idle_selector.test.mjs`. **9/9 tests pass** (`node --test idle_selector.test.mjs`, 2026-11-04). |

## Reused (already built elsewhere — recorded, never re-claimed as new)

| Piece | Path |
|---|---|
| Mocap library: 376 entries (241 tracked, 135 failed), pipeline v1.0, rerun keys | `~/workspace/mocap-library/` (`MASTER-INDEX.json`, `pipeline/build_index.py`) |
| Retarget plans per favorite (UAL Idle_Loop via own bone maps; source clips UAL CC0, CMU 137_38, Kiriko spine stretch) | `~/workspace/gameplay-build/stage/retarget-plans.json` |
| Measured GLB inventory (52 characters, bytes/meshes/images/animations) | `~/workspace/gameplay-build/stage/characters.json` |
| FACS AU→ARKit map + builder + tests | `~/workspace/facs-wiring/facs_tables.json`, `facs_map.py`, `build_tables.py`, `tests/test_facs_map.py` |
| ARKit 52 names/indices, LiveLink UDP receiver, blink proof | `~/workspace/face-tongue-wiring/ark52.json`, `livelink_receiver.py`, `blink_proof.js`, `BLINK-MAP.md` |
| Runtime physics profiles (Verlet jiggle defaults, XPBD softbody, poke/dent params) | `~/workspace/gameplay-build/stage/physics-profiles.json` |
| Deformation pipeline (Blender 5.2: Collision prop + Cloth sim mesh + Surface Deform, falloff 4.0) + Kiriko belly build/video | `~/workspace/deformation-work/` |
| Wiggle Bones verified present in Blender 5.2 | `~/workspace/toolchain-wireup/TOOLCHAIN.md` |

## Blocked

| Item | Exact blocker |
|---|---|
| (none in this system — the glue has no external dependency) | — |

## Owed (exact missing piece)

| Item | What is missing |
|---|---|
| Qhala walk retarget | bip_ bone names must be measured first (retarget-plans.json). No walk retarget exists for Qhala yet. |
| Kiriko idle + walk retargets | UAL Idle_Loop via her Genesis/Rigify bone map (246 joints); walk from CMU 137_38. Both owed; 0 anims in both served GLBs. |
| Daldri idle retarget | UAL Idle_Loop via her 1,046-bone rig map. Verlet jiggle bake exists as a layer, not as the idle. |
| Jessy idle retarget + arms fix | UAL Idle_Loop via her Rigify map; walk v2 (CMU 137_38) baked but needs Wiggle bake; T-pose arms in motion need the arm-bones/IK fix. |
| Adri walk v2 Wiggle bake | Walk baked from CMU 137_38; still needs Wiggle bake + saved full blend. |
| Pond idle | After Pond landing: PondStep as motion layer + UAL idle retarget via the 224-bone tsuyu map. Game must use the 224-bone rig, not the old 52-bone mapping. |
| Melanie action verification | Melanie LBF RIGAction exists but content is unverified — verify before wiring it as life. |
| Breathing proxy (S6) | No direct channel; chest-scale / shoulder-raise proxy unbuilt and unvalidated. Breath rates in the stage map are authored starting points, not measured. |
| Cheek/nose mesh proxy | Unbuilt (same OWED item as adult system) — blocks G5/O6/O7 cheek parts and any cheek-driven expression. |
| Per-character stage-expression verification | No clip is verified as a clean per-stage expression ramp (K1 build ramp, K2 decay tail, G4 held half-lid all AUTHORABLE). Stage values are PROPOSED until a tracked clip confirms them. |
