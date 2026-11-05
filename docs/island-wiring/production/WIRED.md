# Production — WIRED.md (island game, Group 2)

Staged only. All paths under `~/workspace/island-wiring/systems/production/`
unless a REUSED path is given. No Blender was run in this job.

## Wired (staged module/data + passing test)

| Tool / piece | What it does | Licence / cost | Status + proof |
|---|---|---|---|
| Quest/narrative format + 4 slice-1 quests (`quests.json`) | Node/choice/condition/effect format mirroring ink/Yarn Spinner (own JSON, no code vendored); quests Q-ADRI-01, Q-ADRI-02, Q-KIRIKO-01, Q-QHALA-01 with stage gates, objectives, rewards, gotos. All draft. | Own data; free | **WIRED** — `quests.json`. Validated by test (every textKey exists, every goto resolves, gates are known stages). |
| Localization-ready string table (`strings.en.json`) | English source table: every quest/UI/stage string as a key with text + translator context + placeholder rules (`{name}`/`{area}`/`{count}`). | Own text (original, no copied dialogue); free | **WIRED** — `strings.en.json`. Validated by test (every key has text + context; placeholders documented). |
| Performance budgets (`budgets.md`) | Per-asset budgets: hero GLB ≤ 8 MB target / 15 MB ceiling, prop ≤ 3 MB, ≤ 16 images / ≤ 20 meshes per hero, textures ≤ 2048², scene ≤ 30 MB, draw calls < 100, DPR ≤ 2, plus measured status. | Own doc; free | **WIRED** — `budgets.md`. Numbers enforced by `budget_check.mjs`. |
| Budget checker (`budget_check.mjs`) | Validates budgets against the measured GLB inventory; per-asset pass/fail + slice-1 scene report; texture resolution reported as unchecked, never passed. | Own code; free | **WIRED** — `budget_check.mjs` + `budget_check.test.mjs`. **6/6 tests pass** (`node --test budget_check.test.mjs`, 2026-11-04). |

## Reused (already built elsewhere — recorded, never re-claimed as new)

| Piece | Path |
|---|---|
| GLB optimizer (meshopt default for animated, Draco for static props only, exits 2 if gltfpack missing — never fakes a file) | `~/workspace/optimization-wiring/scripts/glb_optimize.py` |
| Split/push tooling for oversize files (split pieces + reassembly hash) | `~/workspace/optimization-wiring/scripts/split_piece.py`, `push_chunk.sh` |
| One-Blender-at-a-time queue | `~/workspace/optimization-wiring/scripts/blender_queue.sh` |
| Toolchain record (Blender 5.2.0, ffmpeg 8.1.2, Node v24, Wiggle Bones present) | `~/workspace/toolchain-wireup/TOOLCHAIN.md` |
| Measured GLB inventory the checker reads | `~/workspace/gameplay-build/stage/characters.json` (52 chars, 2026-11-04) |
| Existing test suites (pattern followed: node --test, same folder) | `~/workspace/gameplay-build/tests/gameplay.test.cjs`, `~/workspace/toolchain-wireup/tests/studio-v1.test.mjs`, `~/workspace/facs-wiring/tests/test_facs_map.py` |
| Direction doc (slice 1 = village/lake/forest + Adri, Kiriko, Qhala) | `~/workspace/island-wiring/stage/docs/island-game-direction.md` §6 |

## Blocked

| Item | Exact blocker |
|---|---|
| (none in this system) | — |

## Owed (exact missing piece)

| Item | What is missing |
|---|---|
| GLB slimming (all 30 failing files) | No file has been re-optimized in this job. Slice-1 scene is 110.6 MB vs a 30 MB target; Adri alone is 81.4 MB. Route: `glb_optimize.py` (meshopt + KTX2) per file, re-check with `budget_check.mjs` after each batch. |
| Texture-resolution verification | The inventory has no per-texture sizes, so resolution is unchecked. Needs a per-texture audit (sizes from the GLBs) before any file can claim its texture budget. |
| Translation files | Only `strings.en.json` exists. `strings.fr.json` / `strings.ja.json` / others are owed; each must carry the same keys, with missing keys falling back to English and reported. |
| Quest content confirmation | All 4 quests are draft: quest text, rewards, and stage gates are PROPOSED (design doc has not confirmed them). Quests for Daldri onward (favorites order) are not written yet. |
| CI wiring for the new tests | The four Group-2 test files run locally with `node --test`; adding them to the repo CI run is a landing-step job, not done here. |
