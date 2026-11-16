# Pattern list — Skyrim SE + GTA V (pattern-only)

Short index for the two full teardowns in `docs/`. No game files, code,
art, or data are copied here — only generic pattern names, parameters,
and where each pattern maps in Physique Lab. Full specs, step-by-step
screens, and unverified-item lists live in the per-game docs.

- `docs/teardown-skyrim-se.md` — Skyrim Special Edition
- `docs/teardown-gta-v.md` — GTA V story mode

## Skyrim patterns

| # | Pattern | Core parameters | Maps to in Physique Lab |
|---|---|---|---|
| S1 | Regenerating resource pools with modifier tint | 3 pools (100 each default), regen/s, red/green modifier tint | Main-menu HUD + biomech + fight |
| S2 | Bearing-projected heading strip (compass) | 120° visible strip, markers {place, quest, custom} | Main-menu HUD + showcase |
| S3 | Directional tab menu | Tabs [Magic, Skills, Items, Map], tap-to-preview / hold-to-snap | Main-menu lab + collection |
| S4 | Categorised inventory + favourites + dual slots | Categories ×5, carry limit 100, favourites cap 8, slots {left, right, armour} | Collection + inspect + touch |
| S5 | Use-to-improve skills + level-up choice | Own skill count (suggested 12), `xpNext = 100 × level^1.5`, +10 max pool + 1 perk point per level | Biomech + morph + save |
| S6 | Staged quest journal + world map + fast travel | Quest {stages[]}, one active quest, discovered-only fast travel | Main-menu map + save + showcase |
| S7 | Toggleable eye / orbit camera with collision push-in | Eye height, distance 3.5, pitch clamp −80°/+80°, blend 0.2 s | Originalviewer + rig + touch (shared rig) |
| S8 | Restricted opening → open world | `tutorialComplete` flag, restricted set {inventory, map, skills} | Main-menu boot + moveset + save |

## GTA V patterns

| # | Pattern | Core parameters | Maps to in Physique Lab |
|---|---|---|---|
| G1 | Active-protagonist pointer with ambient off-screen state | 3 slots, accent colour, ability, money, position, status per protagonist | Character select + save + touch |
| G2 | Rotating local map with blips + GPS route | Minimap radius 150 m, zoom [1×, 2×, 4×], blip legend | Main-menu HUD + showcase |
| G3 | Observed-crime heat with search + cooldown | Levels 0–5, search radius per level, cooldown 20 s + 15 s × level | Fight + main-menu HUD + save |
| G4 | Diegetic phone (phone as in-world device UI) | Apps [Contacts, Messages, Email, InWorldWeb, Camera], unread badges | Touch + collection + save |
| G5 | Hold-to-open radial picker with world-slow | Hold 0.25 s, world 0.25×, selection by angle | Fight + touch |
| G6 | Objective-chain missions with fail/retry + replay | Objectives[], checkpoint per objective, rewards {money, unlocks} | Moveset/fight + save + main-menu |
| G7 | Partial-regen pool + absorb pool + skill-charged meter | Health floor 50, regen 2/s after 5 s, armour 100 no regen, ability 0–100 | Fight + biomech + main-menu HUD |
| G8 | Context camera (foot vs vehicle) + vehicle HUD | Chase 6 units / 2 units high, FOV +10° at top speed | Originalviewer shared rig (S7) + moveset |

## Shared / cross-game notes

- **One camera rig, not two:** S7 is the shared rig; G8 reuses it and only
  adds the vehicle context (distance, FOV, HUD). Never build a second
  camera system for GTA.
- **One HUD shell:** S1/S2 bars + compass and G2/G3/G7 minimap + stars +
  ability bar all live in the main-menu lab HUD. One layout, two game
  modes — the active mode picks which widgets are visible.
- **One quest/mission model:** S6 (journal stages) and G6 (objective
  chains) are the same data shape. Implement once, use for both.
- **Clean UI rule (2026-11-03):** player view is clean and professional,
  never terminal-like. All debug/state logs go in one collapsed section,
  closed by default.
- **No dead stubs:** every pattern above ships only with its data, its
  screen, and a passing end-to-end test (named in the per-game docs), or
  it is not listed as done.
