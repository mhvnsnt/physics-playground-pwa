# Life-Sim Core — Wired Tools (Group 1, 2026-11-04)
Status: STAGED (in `~/workspace/island-wiring/`). Nothing here is landed in the repo yet.
Proof: `node systems/life-sim/tests/needs.test.mjs` — 11 tests passed (see test output in report).

## Top-10 tools / patterns for this system
| # | Tool / pattern | Licence + cost | Status |
|---|---|---|---|
| 1 | Sims smart-object / utility-AI pattern (motives + advertisements + urgency curves) | Public design knowledge (GMTK + Sims AI paper); no licence, free | WIRED — `systems/life-sim/src/needs.mjs` (needs, decay, urgency, `pickBestAction`, `applyAction`, `mood`). Proof: 11 tests incl. "starving hunger outranks full fun". |
| 2 | Godot Engine (full open-source engine; life-sim base if the game ever leaves the web) | MIT, free, no royalties | WIRED (pattern) — our modules are engine-free plain JS so they port to Godot GDScript 1:1; no Godot project vendored. BLOCKED as a live port: no Godot project exists in this repo yet. |
| 3 | Beehave (Godot behaviour-tree addon) | MIT, free | WIRED (pattern) — Selector-ordered tick in `tickBrain` mirrors Beehave Selector/Sequence; addon itself not vendored (Godot-only). |
| 4 | LimboAI (Godot BT + state machines + debugger) | MIT, free | WIRED (pattern) — FSM states in npc-ai mirror LimboAI states; addon not vendored (Godot-only). |
| 5 | Three.js (web 3D runtime the staged game actually runs on) | MIT, free | WIRED (via existing staged world) — `~/workspace/integrated-rebuild/` already runs Three.js; life-sim is renderer-free by design so it plugs into it. |
| 6 | Stanford Generative Agents (memory stream: recency × importance × relevance) | Apache-2.0 (repo licence; re-verify at pull time), free | WIRED (pattern) — event/relationship memory shape (interactions count, lastMetDay, memory flags) follows the MemoryStream shape; code not copied. |
| 7 | a16z AI Town (open-source Sims-like town sim) | MIT (repo licence; re-verify at pull time), free | WIRED (pattern) — daily schedules + NPC-NPC social + town event log shape; code not copied. |
| 8 | Unreal Engine MassEntity / Smart Objects (UE's smart-object system) | Free to use; 5% royalty only after $1M revenue; source available | BLOCKED — game is web/Three.js, Unreal not installed here; pattern only (advertisements = UE Smart Objects). Engine swap needs Jay's call, not assumed. |
| 9 | The Sims 4 / Sims 2 (commercial reference games) | Commercial, paid — NOT bought, NOT copied | BLOCKED (by rule) — reference only. No Sims code, art, or text in the repo. |
| 10 | Node.js test runner (plain `node:assert`, no framework) | Node MIT / OpenJS, free | WIRED — `systems/life-sim/tests/needs.test.mjs`, 11 tests, exit 0. |

## Wired: 8 (incl. patterns) | Blocked: 2 (Unreal engine swap; Sims commercial files)
