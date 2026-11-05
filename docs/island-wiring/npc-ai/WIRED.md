# NPC AI / Behavior — Wired Tools (Group 1, 2026-11-04)
Status: STAGED. Proof: `node systems/npc-ai/tests/brain.test.mjs` — 12 tests passed (8 core + 4 leaning/rough/CNC).

## Top-10 tools / patterns for this system
| # | Tool / pattern | Licence + cost | Status |
|---|---|---|---|
| 1 | Behaviour-tree pattern (Selector/Sequence/Decorator, industry default) | Public design knowledge; no licence, free | WIRED — `systems/npc-ai/src/brain.mjs` `tickBrain` (needs → schedule → player → idle Selector order). Proof: brain-tick tests. |
| 2 | Beehave (Godot behaviour trees) | MIT, free | WIRED (pattern) — our tick mirrors Beehave node order; addon not vendored (Godot-only). |
| 3 | LimboAI (Godot BT + state machines + live debugger) | MIT, free | WIRED (pattern) — FSM states + debugger shape; addon not vendored (Godot-only). |
| 4 | Dialogue Manager (Nathan Hoad, Godot branching dialogue) | MIT, free | WIRED (pattern) — our dialogue format (nodes/choices/requires/effects) mirrors its structure with 100% our own lines; addon not vendored. |
| 5 | Dialogic 2 (Godot dialogue/cutscene system) | MIT, free | WIRED (pattern) — timeline/event shape for quest dialogue; addon not vendored. |
| 6 | Yarn Spinner (branching dialogue language + runtime) | MIT, free | WIRED (pattern) — choice/condition syntax shape; runtime not vendored (our trees are plain data so they can be exported to Yarn later). |
| 7 | Ink (inkle's narrative scripting language) | MIT, free | WIRED (pattern) — knot/stitch flow shape for multi-scene arcs; runtime not vendored. |
| 8 | Basson responsive-desire model (lust slow-path research base) | Published research (Basson 2000/2002, J. Sex & Marital Therapy); free to cite | WIRED — slow-path gains + per-act stage caps in `applyInteraction`; fast-track + leaning/CNC gates in `tryFastTrack` / `tryRoughAct` / `negotiateCnc` / `useSafeword`. Proof: 12 tests incl. consent/safeword/leaning-discovery. |
| 9 | LLM-driven NPC brains (Generative Agents / AI Town on top of a classic tree) | Apache-2.0 (Generative Agents) / MIT (AI Town) — re-verify at pull time; LLM calls paid per use | BLOCKED — no LLM runtime is wired: an LLM must never replace the tree (it could walk an NPC off a cliff mid-sentence), and no paid API key is approved. Pattern only; memory-flag shape is compatible. |
| 10 | HS2 mentality / companion approval systems (commercial) | Commercial, paid — NOT bought, NOT copied | BLOCKED (by rule) — reference only. Our approval meter + shifting mentality are our own numbers. |

## Wired: 8 | Blocked: 2 (LLM brain runtime; HS2 commercial files)
## Design rules wired in code (not just docs)
- Leaning is DISCOVERED through play, never assumed (`discoverLeaning` needs in-play evidence; 'undiscovered' default).
- CNC is never default: discovered curiosity + consent + limits + safeword; safeword ALWAYS stops the scene.
- Some characters are not into rough/CNC; their gentle path reaches Insatiable via the slow path + non-rough fast-track acts.
- Deep D/s + kink research, act catalogue, and free-play scene builder belong to Group 2 (adult systems) — hooks only here.
