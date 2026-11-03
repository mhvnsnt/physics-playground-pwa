# Gameplay flow integration — v47

## Scope

This integration makes the browser PWA's bright menu the actual game entry and connects the selected, served character to Live World v6. It does **not** run Unreal Engine Lyra inside the browser. Lyra is used as an architecture reference; the PWA remains a Three.js/vanilla-JavaScript runtime.

## Source patterns mapped to this runtime

| Source / inspiration | Useful pattern | PWA consumer |
|---|---|---|
| Unreal Lyra Experience Manager | Async experience loading, explicit readiness, fail visibly rather than declaring ready on request start | `lab/game-flow.js` waits for the menu feature group, the actual model load, world registration, player binding, and rendered world frames |
| Lyra Hero / Enhanced Input | Bind input only after the pawn/controller/input context is ready | `lab/lab.js` runtime contract plus v6 held pointer/keyboard input; the selected GLB is bound before movement is accepted |
| Lyra / CommonUI | One active widget per UI layer, predictable screen transitions | Existing v6 single-window rule and bright-menu screen states |
| Fortnite | Clear boot, character selection, selected-character readiness | `lab/lab-mainmenu-v2.js` |
| The Sims | World clock, needs, money, schedules, lot visits | Existing v6 life-sim state |
| GTA V | In-world interaction panel, minimap/lot navigation, camera handoff | Existing v6 windows plus the new player-follow camera |
| Cyberpunk 2077 | Readable HUD and minimap while the world remains active | Existing v6 HUD/minimap |
| Gang Beasts / Euphoria-style physics | Physical response and recoverable character motion | Existing ragdoll/soft-body labs are reusable; active-ragdoll locomotion is a separate follow-up, not claimed by this flow |
| Western Heart input resolver V2 | Distinguish press, hold, direction change, and release; test deterministic transitions | v6 D-pad uses pointer-down/up/cancel and keyboard down/up rather than one-shot click movement |
| Western Heart world-generation research | Seeded layout and terrain generation, mobile-friendly FastNoiseLite | Source reviewed; not yet ported into this PWA's town generator |
| Game reverse-engineering / Chimera teardown standard | Inventory every source, name its consumer or flag it, require independent verification and automated gates | This integration's acceptance matrix and CI browser test; no commercial assets or code copied |

## Acceptance flow and evidence contract

1. **Bright menu entry:** boot's primary and alternate entry buttons both open the bright main menu. The menu no longer offers a path that silently dismisses into the old prototype shell.
2. **Character selection:** Qhala is selected from the served roster entry in `content/models.json`.
3. **Play:** the menu calls the PWA Lab runtime, which loads `examples/qhala/Qhala.glb`. It shows Retry on failure and does not report ready until the loaded object is the selected model.
4. **Open Lab world:** the menu enters the registered `menusv6` lab. The handoff waits for the world state to be ready, the Qhala model to be attached to the player anchor, at least one rendered frame, and town figures to exist.
5. **Town and figures:** the town currently has seven authored lots and scheduled procedural NPC figures. Qhala is the actual selected GLB bound to the player anchor; the other NPCs are procedural placeholder figures, not claimed as full roster GLBs.
6. **D-pad:** pointer-down holds a direction, pointer-up/cancel releases it; keyboard arrows/WASD use the same movement state. Movement is time-based, normalized, collision-clamped, and followed by a third-person camera.
7. **Lab discovery:** after lazy feature scripts register, the Lab picker is refreshed. Live World v6 must appear as a real registered entry, not a hard-coded label.

## Known follow-up gaps — deliberately not called complete

- NPCs are procedural figures. Loading and animating multiple real roster GLBs needs a memory-budgeted asset policy and rig-by-rig validation.
- Qhala's catalog entry describes a non-humanoid serpentine rig. The current D-pad moves the attached model's root through the world; it does not yet provide a validated Qhala-specific gait, retargeted walk cycle, or long-chain secondary motion in this world.
- The town remains a fixed seven-lot layout with simple obstacle circles. Western Heart's WFC/FastNoiseLite pipeline is researched and wired in that repository, but it is not yet connected to this PWA's town. A town ruleset and mobile performance budget are required before claiming procedural world generation.
- The current world has no navmesh/pathfinding. NPC movement follows simple authored lot-to-lot schedules.
- A save/load contract for player location, selected character, needs, relationships, and world state remains a separate persistence task.
- Browser CI is necessary but not sufficient: the production alias and a real phone still must verify the complete sequence and visible world behavior.

## Safety and provenance

The PWA consumes its own local `Qhala.glb` catalog entry. Device-only models remain device-only. The game reverse-engineering and Western Heart repositories are used for research methods and system patterns; commercial game code, art, audio, logos, or extracted assets are not copied into this app. The deploy workflow's explicit static-site allowlist remains in place.
