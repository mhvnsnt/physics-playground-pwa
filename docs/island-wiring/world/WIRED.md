# Open-World Island — Wired Tools (Group 1, 2026-11-04)
Status: STAGED. Proof: `node systems/world/tests/island.test.mjs` — 9 tests passed.

## Top-10 tools / patterns for this system
| # | Tool / pattern | Licence + cost | Status |
|---|---|---|---|
| 1 | MGI quest shape (resident problem + helper tracker + area fetch) | Commercial game, observed only — no code/art/text copied | WIRED — `systems/world/src/island.mjs` (`QUEST_TRIGGERS`, `triggersAvailable`, Crabdar-style tracker hook). Proof: trigger-gating tests. |
| 2 | Integrated-rebuild staged world (world.html + select-world.js + world-content.js + idle-life.js) | Own code (already staged), free | WIRED (coordination, not duplication) — island map REUSES its village-square coordinates (walk lines x=8/-8/0, z=8/-6; prop rows z=±3.5) and its 14 real prop GLBs; no second renderer built. |
| 3 | Three.js + OrbitControls (the staged world's renderer) | MIT, free | WIRED (via existing staged world) — this module is renderer-free data/logic designed to drive it. |
| 4 | Godot NavigationMesh + A* (area-graph pathfinding pattern) | MIT, free | WIRED (pattern) — `findRoute` BFS over the area graph; A* is the engine-side upgrade when areas get obstacles. No Godot project vendored. |
| 5 | Stardew Valley schedule/area pattern (villagers move between areas by hour) | Commercial game, observed only | WIRED (pattern) — `placeNPCs` + life-sim `SCHEDULES` put NPCs in the right area per hour; proof: "adri at lake 10:00" test. |
| 6 | Lyra Starter Game (Unreal sample: map, quests, NPC placement) | Unreal Lyra is free (Epic, UE licence; free tier) | WIRED (pattern) — area graph + quest-trigger shape follows Lyra's quest/map structure; Lyra itself NOT copied (Unreal-only, not installed here). |
| 7 | OpenStreetMap / real-island map data (for a believable island layout) | ODbL, free | BLOCKED — no real-island reference map has been picked; our areas are hand-laid data from the MGI pattern, not surveyed geography. Needs Jay's pick of a reference island before use. |
| 8 | Blender environment art (houses, trees, terrain) | Blender GPL-3.0, free | BLOCKED — no real environment files exist on disk (recorded as OWED in integrated-rebuild/world-content.js); no block houses/trees invented. Needs real environment files or an open-licensed pack (e.g. Kenney CC0 — but Kenney-style is banned by Jay's collection rule, so a realistic pack must be chosen). |
| 9 | Ren'Py (visual-novel engine; MGI is a 3D VN hybrid — dialogue/event structure) | MIT, free | WIRED (pattern) — event/quest triggers + dialogue-tree format mirror Ren'Py label/jump structure; engine not vendored (game is web/Three.js). |
| 10 | Unreal Engine (full open-world tooling: World Partition, MassEntity) | Free to use; 5% royalty after $1M | BLOCKED — web game, Unreal not installed; pattern only. Engine swap needs Jay's call. |

## Wired: 7 | Blocked: 3 (real-island map pick, environment art, Unreal engine)
