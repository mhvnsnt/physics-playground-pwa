# GAME PULLS — INDEX (2026-12-05)

Total on disk: **79 MB** under `game-pulls/`. Every folder has a SOURCE.md (what, from where, license/route). Wiring lives in `wiring/` and names the exact Playground module each piece feeds. Wiring landed in the repo via PR #310 (docs/game-pulls/ + content/); vendor trees tracked by VENDOR-MANIFEST.md in this folder (landed 2026-12-12 local-hostage sweep).

## Pulled (real code/data on disk)
| Pull | Size | Head / proof | Feeds |
|---|---|---|---|
| Overgrowth source (sparse: Source/ + LICENSE) | 16 MB | git HEAD 245fe4828631c84c0023d29d1525f5716ccb6106, Apache-2.0 LICENSE sha256 c71d239d… | body-physics.js |
| three-vrm (incl. springbone + limit/extended-collider pkgs) | 59 MB | git HEAD 6282b176be7b1b7219c6567474dcac420915ecf8, MIT LICENSE sha256 279ec829… | jiggle-engine.js |
| rapier.js | 3.0 MB | git HEAD 9f638c5384c282a8abd22515973ac7c82ccfbc43, LICENSE sha256 4c055557… | body-physics.js |
| mmd-parser (PMX) | 1.2 MB | git HEAD f1b77f19d4e4021fa66009b42262600bd8cec6d9, MIT LICENSE sha256 23c93236… | fsmp.js |
| Toribash joint/replay spec data | docs | published spec, forum.toribash.com | drill slot |

## Wiring produced (in `wiring/`)
- `toribash-joint-map.json` — Toribash's 20 joints + 4 states + grips mapped to our canonical bones/chains → a Toribash drill mode (pose joint-by-joint, then play). sha256 f2326030…
- `measured-to-vrm-springbone.json` — our measured chains ⇄ VRMC_springBone field map (stiffness direct, damping→dragForce by damping-ratio formula, caps→limit extension, XPBD capsules→VRM colliders). sha256 45a8a9b3…
- `pmx-to-fsmp-adapter.md` — full PMX rigid-body/6DOF-joint → FSMP field map, incl. the inverted collision-mask trap; build spec for the wiring agent.
- `overgrowth-active-ragdoll-rules.md` — the 4 active-ragdoll rules taken from the pulled code's structure, each tied to our step order.
- `gang-beasts-grip-targets.json` — grip feel targets for the grab wiring (design targets, labelled).
- `moveset-taxonomy.json` — TEKKEN frame-data fields + Fire Pro logic/situation categories + 2K package shape, one taxonomy for fighter profiles. sha256 6d1735e9…

## Study-only (nothing extracted, design recorded in each SOURCE.md)
Gang Beasts · Fire Pro (suite structure) · Skyrim/Fallout (bhk/HKX format layers) · Spore/Creativerse (build-decides-movement rule) · Red Faction (stress-destruction → XPBD stress drill) · WWE 2K / TEKKEN / Wrestling Empire / Drunken Wrestlers 2 / Pro Wrestling X / TRAUMA (taxonomy + feel).

## Named follow-ups (need the signed-in live browser — parent to run)
1. Toribash Workshop/mods: list community .tbm mods as drill presets.
2. Fire Pro Workshop: list his subscribed created wrestlers/parts as creator-preset references.
3. Overgrowth Steam Workshop: list character/level mods available to his owned copy.
