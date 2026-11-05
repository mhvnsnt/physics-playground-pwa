# Island Game — Group 1 Manifest (life-sim / maker / world / NPC AI)
Date: 2026-11-04. Root: `~/workspace/island-wiring/`. Status: STAGED (nothing landed in the repo yet).
Sibling Group 2 (adult systems / animation / audio / production) works in parallel — no Group 2 files touched.

## Per-system counts (WIRED = wired in our staged code incl. honest pattern rebuilds; BLOCKED = exact blocker recorded)
| System | Wired | Blocked | Tests | Module | Proof |
|---|---|---|---|---|---|
| Life-sim core | 8 / 10 | 2 | 11 passed | `systems/life-sim/src/needs.mjs` | `node systems/life-sim/tests/needs.test.mjs` |
| Character maker | 6 / 10 | 4 | 9 passed | `systems/maker/src/maker.mjs` | `node systems/maker/tests/maker.test.mjs` |
| Open-world island | 7 / 10 | 3 | 9 passed | `systems/world/src/island.mjs` | `node systems/world/tests/island.test.mjs` |
| NPC AI / behavior | 8 / 10 | 2 | 12 passed | `systems/npc-ai/src/brain.mjs` | `node systems/npc-ai/tests/brain.test.mjs` |
| Shared stages | — | — | (covered) | `systems/shared/stages.mjs` | imported by life-sim + npc-ai tests |
| **TOTAL** | **29 / 40** | **11** | **41 passed, 0 failed** | | |

## Blocked list (all 11, with blockers)
- Life-sim: Unreal engine swap (web game, Unreal not installed); Sims commercial files (reference only, never copied).
- Maker: VRoid (anime style mismatch); MetaHuman (Unreal-only); Daz Genesis shipping (needs per-product Interactive Licence — private use only); Koikatsu/HS2 commercial files (reference only). Plus OWED morph-name lists: Adri Body Shape body names, Kiriko 406 unnamed keys, Qhala target names (exact files in `maker/src/maker.mjs` OWED).
- World: real-island reference map not picked; environment art (houses/trees — no real files on disk, no block placeholders invented); Unreal engine.
- NPC AI: LLM brain runtime (no paid API approved; LLM must never replace the tree); HS2 commercial files.

## What is wired (one line each)
- Needs engine: 9 needs (8 Sims + Lust), decay hours from published Sims timings, urgency curves, smart-object ads, mood + collapse, relationships, daily events, per-character schedules.
- Maker: verified morph catalogues (Adri 557/135 face, Kiriko 415/9 face, Qhala 36/primitive), measured bodies, chara + coordinate cards, 8 own personalities, 17-expression set, phone-GLB morph-drive gates.
- Island: 5 areas (village/lake/forest/beach/caves), area graph + BFS routes, walk 1.4 / run 2.8 m/s, seeded wander, schedule-based NPC placement, shops with hours, quest triggers, fast travel with lock reasons; village coordinates shared with integrated-rebuild (no duplication).
- NPC AI: Selector-ordered brain tick, personality-weighted idle, stage-shaped reactions (own lines), dialogue trees (own lines, gated choices), affection/lust math with stage caps, fast-track acts (consent + trust + stage + memory flags), D/s consent + aftercare, leaning discovery (never assumed), rough/CNC gates with always-working safeword.
- Research base: Sims utility AI, HS2 maker, MGI island/quests, behaviour trees, Basson responsive desire, Bivona/Critelli + Lehmiller + de Neef + NCSF + Richters + Bowling (fantasy vs behaviour gap; Jay's "most are into it secretly" labelled anecdote matching fantasy ~60%, not behaviour).

## Out of scope for Group 1 (for Group 2 / later)
- Deep D/s + kink research, act catalogue, free-play scene builder (Group 2).
- Live Blender re-export for phone-GLB morphs; live maker-on-model render proof.
- Real environment files (houses/trees); engine port (Godot/Unreal).
