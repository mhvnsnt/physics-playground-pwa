# Teardown Collection — five games, patterns only, wired into Physique Lab

Date: 2026-11-03. Order: Jay 2026-11-03 ~08:47 CST — use teardown /
reverse-engineering research and collection, and wire it into the pipeline
so it keeps being used for what we are building.

## The rule, plain

Teardown = study how a system works, then rebuild it in our own code.
It is NOT copying a commercial game's files, code, art, meshes, textures,
animations, or save data into Physique Lab. Nothing in this collection was
extracted from a game file. No leaked, ROM, or repack material was used.
No paid item was bought. Private use only.

Lyra is different from the other four, and that difference is kept:
Lyra is Epic's starter sample, handed out to build a game on, under a
UE-Only licence. Lyra work stays in the Unreal lane (mhvnsnt/Lyra fork,
UE 5.3). The phone app (Physique Lab PWA) gets only own-code pattern
equivalents — no Lyra Content goes into the PWA.

## Clean UI rule (2026-11-03)

Main views stay clean and professional, like actual industry standards.
Technical / debug detail goes in ONE collapsed section, closed by
default, never as the main view. Nothing in this collection ships a
terminal-looking main screen.

## The five games, one line each

1. **Fortnite / Lyra** — menus, mode select, lobby, HUD, pause stack,
   blended camera. Doc: `docs/teardown-fortnite-lyra.md`
2. **The Sims 4** — life-sim: needs, clock, action queue, relationships,
   skills, inventory/funds, house, studio. Doc: `docs/teardown-sims4.md`
3. **Skyrim Special Edition** — open world: inventory, skills, quests,
   map, compass HUD, first/third-person camera.
   Doc: `docs/teardown-skyrim-se.md`
4. **GTA V (story mode)** — sandbox: character switch, minimap, wanted
   heat, in-game phone, weapon wheel, missions.
   Doc: `docs/teardown-gta-v.md`
5. **Koikatsu Party** — Maker sliders + Studio pose/camera/lights/props/
   timeline/save. Doc: `docs/teardown-koikatsu-party.md`

## What was learned, per game

### Fortnite / Lyra (pattern-only)
Boot → front-end menu → mode/experience cards (not levels) →
ready-gated lobby → async experience load (play starts only on the
loaded event) → in-play HUD → pause stack (pause → settings →
resume/quit, restoring the exact lab/character/pose/camera).
HUD discipline: health/shield, hotbar slots, minimap/compass,
in-range-only prompts, fading event feed, centre reticle only when
aiming. Camera: third-person follow with shoulder offset, smooth lag,
pull-in collision, blended 0.25–0.5 s switches to showcase/inspect —
never jump-cuts.
Rebuild specs F1–F8, each with an acceptance test, no dead stubs:
Experience Card Select; Ready-Gated Lobby; Fixed-Corner HUD Layout;
Blended Camera Mode (follow, showcase-orbit, inspect-orbit,
face-closeup); Activatable Panel Stack; Persisted Settings Profile;
Fading Event Feed (5 lines, 4 s fade); PWA/Unreal split guard.
Not verified, not claimed: current Fortnite button order, season
names, shop/locker items, matchmaking details, exact Lyra widget
internals. The doc covers the stable pattern, not a current-season
walkthrough.

### Sims 4 (pattern-only)
Three modes in order: Create-a-Character (morph sliders, aspiration,
traits, relationships) → Live Mode (cancellable action queue, needs,
mood/moodlets, clock) → Build/Buy Mode (lot record, catalogue by
room/function, wall-cutaway camera). Plus phone/travel, career
schedule, skills, inventory/funds, house/world.
Needs (own-design starting values, not claimed game tuning): Bladder,
Fun, Hunger, Hygiene, Energy, Social, 0–100, warn at 25, critical at
10. Relationships are separate Friendship and Romance bars per pair.
Skills are discovered by doing, with level + progress. The clock is a
single service (pause/1×/2×/3×) that all systems subscribe to.
Rebuild specs S1–S9: Needs Component + derived mood; Single Clock
Service + schedule prompts (Go/Skip, never auto-teleport); Cancellable
Action Queue; Pair Relationship Record (−100–100, decay only after a
~3 sim-day grace period); Skill Progression Record (major 1–10, minor
1–5, data-driven unlocks); Two-Bag Inventory + Funds Ledger (buy/sell/
bills, reversible consequences only); Lot Record + Catalogue (start
with one small working lot, not a stub catalogue); Studio Record +
Capture Record (pose/expression/lights/outfit saved together,
"Recreate this shot"); Collapsed Technical Section (one per panel,
closed by default).
Gap vs Physique Lab: no needs/mood simulation, no single clock, no
relationship records, no skill progression, no inventory/funds ledger,
no house/build mode, no photo-studio capture loop, no action queue.
Morph/face/rig/mocap/collection/save/showcase already cover the
character-side pieces; the missing layer is the simulation over time.

### Skyrim SE (pattern-only, from the public PC manual and guides)
Main menu: Continue / New / Load. A New game runs a gated opening
(cart → execution scene → character creation) before the world opens.
Character creation: race → appearance sliders → confirm, with
use-to-improve skills afterwards. HUD: top-centre compass strip,
target name/health, crosshair, left/right hand slots, favourites,
arrow count, enchantment charge, magicka/health/stamina bars.
Character menu, four directional tabs: Magic, Skills, Items, Map.
Skills: 18 skills with progress bars, a level bar, and a level-up
choice of one pool + one perk point. Map: discovered locations, quest
markers, player-placed custom marker, fast travel to discovered
places. Camera toggles first/third person.
Rebuild specs S1–S8 (each ships only with data + screen + test):
three-pool HUD; compass strip; directional four-tab menu; categorised
inventory + favourites + dual hand slots; use-to-improve skills +
level-up choice; staged quest journal + world map + fast travel;
toggleable eye/orbit camera with collision push-in (the shared rig);
gated tutorial → open world. Mapped to Physique Lab's main-menu HUD,
collection, inspect, morph, rig, biomech, fight, moveset, save,
showcase, originalviewer, and touch labs.
Not verified: exact menu ordering beyond Continue/New/Load, exact
per-platform bindings, exact camera distances, regen rates, carry
weight, fast-travel time costs. All numbers are our own tunable
defaults.

### GTA V story mode (pattern-only, from public guides)
Three protagonists share one world with a switch selector,
per-protagonist HUD accent, money, contacts, and a distinct special
ability (slow-time aiming, slow-time driving, damage-boost rage — as
generic templates). HUD: rotating circular minimap bottom-left with
health (regenerates only back to 50%), armour, and special-ability
bars below it, money, 0–5 wanted stars, weapon/ammo, vehicle/speed.
Wanted system: observed crime raises heat; leaving the search area
and staying unseen moves Searching → Cooldown → Clear; health empty
while wanted gives a wasted/busted respawn with a fee. Missions are
found via map markers, phone messages, phone calls, and pause-menu
replay. In-game phone: Contacts, Messages (unread dot), Email,
in-world-only web browser, Camera. Weapon wheel: hold-to-open radial
pick with world-slow. Camera: third-person default, first-person
available, vehicle chase camera. GTA Online is out of scope.
Rebuild specs G1–G8: protagonist-switch pointer with ambient
off-screen state; rotating minimap + big map + GPS route;
observed-crime heat state machine; diegetic in-game phone; radial
weapon wheel; objective-chain missions with checkpoint retry +
replay; partial-regen health + armour + skill-charged ability meter;
foot/vehicle context camera reusing the Skyrim shared rig (not a
second camera). S6 (Skyrim quests) and G6 (GTA missions) share one
quest/mission data shape.
Not verified: exact pause-menu tab order, full phone app list, exact
per-star responder composition, exact search/cooldown durations,
fees, skill lists. All numbers are our own tunable defaults.

### Koikatsu Party (pattern-only, Maker + Studio creative tools only)
Maker, in user order: start from a full default character (never from
nothing) → identity/profile → face (head shape, then eyes/eyebrows,
nose, mouth, ears, skin/makeup — each with shape + size + position,
not just presets) → hair in separate slots (front / back / side /
ahoge, each with its own colour/gradient) → body (general silhouette
first, then specific bust/waist/hip/limb sliders) → clothes as layered
outfit "coordinates" with per-item colour/material/transparency and
accessories parented to bones → personality as 1 of 30 archetypes +
voice type (a behaviour preset, not a look slider) → preview from all
sides, then save.
Studio, in user order: empty viewport + Workspace list → Add
characters (they arrive in a default pose) → pose in three layers:
preset first, then FK joint-by-joint, then IK by dragging hands/feet,
with gaze as its own control (front / follow camera / avert /
look-at-target / freeze) → face independently of pose (blend-shape
vector, not just a preset name) → map/stage + props, with
attach-to-bone ("hold this") → lights (key first, then fill, then
rim) → two cameras: free orbit camera for working, plus saved camera
slots (1–10 pattern) and parented object cameras for moving shots →
timeline (per-property keyframe tracks, linear/smooth/stepped curves
— stepped = hard cut, essential for camera cuts) → three separate
saves: scene, pose, face, plus screenshot from the active camera and
a replace-character operation (same place, same pose, new person).
Core lesson: character recipe, scene list, pose, and face must stay
separate. A scene references a character recipe plus its own pose
override; editing a scene pose must never rewrite the saved
character. Saves are numbers + asset IDs only (recipes, not blobs),
with a version field, atomic writes, and a named missing-asset report
instead of silent drops.
Rebuild specs, 11 modules, each with an acceptance check requiring
screenshot/video proof of moving models: (1) Maker screen built from
a slider data table so a slider without a morph cannot ship;
(2) Studio with a real Workspace scene-graph panel; (3) pose engine
(FK + IK + gaze, pose-preserving FK↔IK switch, pose library with
bone-map check); (4) face-in-Studio as a saveable blend-shape vector;
(5) camera system (free orbit + 10 saved slots + parented object
cameras + timeline camera tracks); (6) stages/props with
attach/detach; (7) three-light rig; (8) timeline with three curves +
bake-preset-to-timeline; (9) personality as JSON data tables;
(10) extended save system (character/pose/face/scene, atomic,
versioned); (11) UI-hidden screenshot/video capture. Phone mapping
throughout: tap = select, drag = orbit, pinch = dolly, two-finger
drag = pan, double-tap = frame object, with on-screen buttons for
gizmo mode, duplicate, undo, camera slots, and play — no
keyboard-only feature. Stack: Physique Lab PWA first (phone build),
Blender (most recent) for authoring/verification, Unreal Engine
(most recent, not Unity) as the long-term target reusing the same
JSON recipes. Adult interaction mechanics are out of scope; only the
Maker/Studio creative tools are covered.
Not verified: exact Maker tab order, complete slider names/ranges,
full list of 30 personalities (public sources agree on areas and
counts only); Studio internal save structure (deliberately not
researched beyond the pattern); which edition/patch includes which
Studio features; timeline audio sync (not frame-locked in the
original's plugin pattern, so no sample-accurate lip-sync promised).
The rebuild must derive its real slider table from its own models'
morphs.

## Pattern catalogue — where each pattern lands in Physique Lab

Full catalogue: `docs/teardown-pattern-catalogue.md` (merged from
`patterns-fortnite-sims.md`, `patterns-skyrim-gta.md`, and
`patterns-studio.md`, 32 studio patterns P-M/P-H/P-C/P-L/P-F/P-S plus
cross-cutting rules P-X1–X4: recipe-not-blob, copy-don't-share, named
gap, no dead stubs).

Already wired (own code, in the repo's main-menu lab):
boot screen, main menu (Play, Character Select, Studio/Maker,
Settings, Save/Load), character select favorites-first (Adri, original
Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi,
Chun-li Summer), HUD (name + energy + Pause + Models/Lab/Menu
buttons), working settings (quality, sound, subtitles, hints, saved
to localStorage), working save/load, pause (Resume, Settings, Quit
to Main Menu, Quit to Boot). Camera in the viewer: OrbitControls
(drag rotate, pinch zoom, 2-finger pan) — the shared camera rig
these specs extend, not replace.

Not wired yet (pattern-only, labelled as such, never presented as
done): mode-select cards + ready-gated lobby; needs/clock/action
queue/relationships/skills/inventory-funds/house; quest/mission
journal + map + fast travel + GPS route; wanted-heat state machine;
in-game phone; weapon wheel; protagonist switch; Maker slider table;
Studio Workspace panel, FK/IK pose engine, face vector, saved
camera slots, three-light rig, timeline, extended save system.
Each of those ships only with data + screen + acceptance test.

## What remains not done (Muse-side workaround, no homework list)

- No live-browser tap video, no real-phone test — screenshots and
  stitched walkthrough video from the main-menu job only; a live
  390×844 check is parent-side if wanted.
- No served model render in this collection — device-only favorites
  cannot render without their GLBs loaded in the full app.
- Acceptance tests F1–F8, S1–S9 (Sims), S1–S8 (Skyrim), G1–G8,
  and the 11 Koikatsu modules have not yet been run against the real
  build in this job — run them before marking any gap closed.
- Physique Lab "already has" entries in the per-game docs were taken
  from the task brief, not independently re-verified this session.
- Private only, no paid purchases, no CAPTCHA solver/bypass, no
  public repo for model files, no commercial game files/binaries,
  no leaked material.
