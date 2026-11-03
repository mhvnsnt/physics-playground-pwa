# Teardown Pattern Catalogue — reusable patterns, own code only

Merged from `patterns-fortnite-sims.md`, `patterns-skyrim-gta.md`, and
`patterns-studio.md`. Nothing here copies a commercial game file,
asset, or code. Full specs and acceptance tests live in the per-game
docs under `docs/teardown-*.md`. Clean UI rule: main views stay clean
and professional; technical detail goes in ONE collapsed section,
closed by default, never as the main view. No dead stubs: a pattern
ships only with its data, its screen, and a passing test, or it is
not listed as done.

## Fortnite / Lyra patterns

| Pattern | Parameters | Physique Lab mapping |
|---|---|---|
| Experience Card Select (F1) | id, title, description, labId, sessionType solo/practice/showcase, characterIds[], tags[] | Main-menu lab: mode-select cards → lobby |
| Ready-Gated Lobby (F2) | modeId, characterId, ready, cameraMode showcase-orbit | Character select + showcase labs |
| Fixed-Corner HUD Layout (F3) | status top-left, pause top-right, slots bottom-centre, feed top-right-below-pause, prompt in-range-only | Every lab's HUD, owned by main-menu lab |
| Blended Camera Mode (F4) | distance, heightOffset, shoulderOffset, fov, lagSpeed, blend 0.25–0.5 s, collision pull-in; modes follow, showcase-orbit, inspect-orbit, face-closeup | Inspect, showcase, originalviewer, fight, moveset |
| Activatable Panel Stack (F5) | stack[], suspendGameplayInput, restoreOnResume | Main-menu lab pause + settings |
| Persisted Settings Profile (F6) | video.quality, audio.masterVolume/muted, input.touchRotate/tapToInteract, accessibility.largeText/reducedMotion | Settings in main-menu lab, applied by all labs |
| Fading Event Feed (F7) | maxLines 5, fadeAfter 4 s, newestFirst | Save, touch, fight, moveset labs |
| PWA / Unreal Split (F8, licence guard) | PWA = own web code only; Unreal = own Experience/Game Feature content only, UE-Only | Main-menu lab (PWA) vs mhvnsnt/Lyra fork (Unreal only) |

## Sims 4 patterns

| Pattern | Parameters | Physique Lab mapping |
|---|---|---|
| Needs Component (S1) | 6 needs 0–100, decayPerSimMinute, warn 25, critical 10; moodlets label/moodEffect/expiresAt | HUD life panel in main-menu lab, fed by touch/inspect/face |
| Single Clock Service (S2) | simMinutes, speed 0/1/2/3, paused; schedule activity/start/end/days | Main-menu lab HUD clock; all labs read it, none owns a second clock |
| Cancellable Action Queue (S3) | actionId, targetId, durationSimMinutes, effects needs/skills/relationships, cancellable | Touch, fight/moveset, face labs |
| Pair Relationship Record (S4) | per pair friendship −100–100, romance −100–100, lastInteraction, met; decay grace ~3 sim-days | Character select + collection (relationship panel) |
| Skill Progression Record (S5) | skillId, level, progressToNext 0–100, xpPerAction, dailyCap; major 1–10, minor 1–5 | Moveset, fight, face, morph labs |
| Two-Bag Inventory + Ledger (S6) | personal + household bag itemIds[]; funds balance; ledger buy/sell/bill/earn | Collection lab + save lab |
| Lot Record + Catalogue (S7) | lot dimensions/rooms/objects; object catalogId/position/rotation/roomId; catalogue id/name/roomTags/functionTags/price/actions[] | New "House" tab in main-menu lab; showcase camera for dollhouse view |
| Studio Record + Capture Record (S8) | studio backdrop/lights key-fill-rim/pose/expression/character/outfit; capture studio/timestamp/fileRef/still-or-clip | Face/morph/rig (pose source), collection (gallery), showcase (framing) |
| Collapsed Technical Section (S9) | technicalSection default closed, maxCount 1 | Every new panel; main view stays clean/professional |

Shared rule: state is the source of truth; the HUD only displays it.

## Skyrim SE patterns

| Pattern | Core parameters | Maps to |
|---|---|---|
| S1 Regenerating resource pools | 3 pools (100 default), regen/s, red/green modifier tint | Main-menu HUD + biomech + fight |
| S2 Bearing-projected heading strip | 120° visible strip, markers place/quest/custom | Main-menu HUD + showcase |
| S3 Directional tab menu | Tabs Magic/Skills/Items/Map, tap-to-preview / hold-to-snap | Main-menu lab + collection |
| S4 Categorised inventory + favourites + dual slots | Categories ×5, carry limit 100, favourites cap 8, slots left/right/armour | Collection + inspect + touch |
| S5 Use-to-improve skills + level-up choice | Own skill count (suggested 12), xpNext = 100 × level^1.5, +10 max pool + 1 perk point per level | Biomech + morph + save |
| S6 Staged quest journal + world map + fast travel | Quest stages[], one active quest, discovered-only fast travel | Main-menu map + save + showcase |
| S7 Toggleable eye / orbit camera with collision push-in | Eye height, distance 3.5, pitch clamp −80°/+80°, blend 0.2 s | Originalviewer + rig + touch (shared rig) |
| S8 Restricted opening → open world | tutorialComplete flag, restricted set inventory/map/skills | Main-menu boot + moveset + save |

## GTA V patterns

| Pattern | Core parameters | Maps to |
|---|---|---|
| G1 Active-protagonist pointer | 3 slots, accent colour, ability, money, position, status per protagonist | Character select + save + touch |
| G2 Rotating local map with blips + GPS route | Minimap radius 150 m, zoom 1×/2×/4×, blip legend | Main-menu HUD + showcase |
| G3 Observed-crime heat with search + cooldown | Levels 0–5, search radius per level, cooldown 20 s + 15 s × level | Fight + main-menu HUD + save |
| G4 Diegetic phone | Apps Contacts/Messages/Email/InWorldWeb/Camera, unread badges | Touch + collection + save |
| G5 Hold-to-open radial picker with world-slow | Hold 0.25 s, world 0.25×, selection by angle | Fight + touch |
| G6 Objective-chain missions with fail/retry + replay | Objectives[], checkpoint per objective, rewards money/unlocks | Moveset/fight + save + main-menu |
| G7 Partial-regen pool + absorb pool + skill-charged meter | Health floor 50, regen 2/s after 5 s, armour 100 no regen, ability 0–100 | Fight + biomech + main-menu HUD |
| G8 Context camera (foot vs vehicle) + vehicle HUD | Chase 6 units / 2 units high, FOV +10° at top speed | Originalviewer shared rig (S7) + moveset |

Cross-game notes: one camera rig (S7, G8 reuses it); one HUD shell
(S1/S2 bars + compass, G2/G3/G7 minimap + stars + ability bar);
one quest/mission model (S6 = G6 data shape).

## Studio patterns (Koikatsu pattern catalogue, P-M/P-H/P-C/P-L/P-F/P-S/P-X)

- Menu: P-M1 Boot → Main Menu → Character Select; P-M2 Settings
  (grouped, not dumped); P-M3 Pause (freeze + resume exactly);
  P-M4 Save/Load browser (thumbnail + name + date); P-M5 Character
  Select card (look + key facts, one tap).
- HUD: P-H1 Minimal HUD (only what the moment needs); P-H2 Gizmo
  mode switch (Move/Rotate/Scale); P-H3 Context readout (what is
  selected, in plain words); P-H4 Undo/Redo (every edit, in order).
- Camera: P-C1 Orbit camera (free); P-C2 Frame-selected; P-C3 Saved
  camera slots; P-C4 Object camera (rides along); P-C5 Camera track
  + cut (timeline camera).
- Life-sim: P-L1 Personality as data; P-L2 Relationship/affinity
  meter; P-L3 Daily schedule/location; P-L4 Gift/favour (give →
  reaction → memory).
- Fight (staged action, pattern-only): P-F1 Pose-vs-pose; P-F2 Hit
  reaction (flinch as face + pose + camera shake); P-F3 Action
  timeline (attack → impact → recover).
- Studio: P-S1 Workspace scene graph (the list IS the scene);
  P-S2 Pose library (save a pose, reuse it on anyone); P-S3 FK then
  IK (two ways to bend the same joints); P-S4 Face channel (face is
  not pose); P-S5 Three-light rig (key/fill/rim); P-S6 Stage + prop +
  attach (room, furniture, hold this); P-S7 Timeline (values over
  time, with cuts); P-S8 Replace character (same place, same pose,
  new person); P-S9 Capture (still + clip, UI hidden).
- Cross-cutting: P-X1 Recipe, not blob (data is numbers + ids);
  P-X2 Copy, don't share (editing a copy never touches the original);
  P-X3 Named gap, never silent drop; P-X4 No dead stubs.

## Wiring status

Wired already (main-menu lab): boot, main menu, character select
favorites-first, HUD, working settings, working save/load, pause.
Viewer camera: OrbitControls (drag rotate, pinch zoom, 2-finger pan)
— the shared rig these specs extend.
Not wired yet (pattern-only): mode cards + lobby, needs/clock/
queue/relationships/skills/inventory/house, quest/mission journal +
map + fast travel + GPS, wanted heat, in-game phone, weapon wheel,
protagonist switch, Maker slider table, Studio Workspace/FK-IK/
face vector/saved cameras/three-light/timeline/extended saves.
Each ships only with data + screen + acceptance test.
