# Teardown — The Elder Scrolls V: Skyrim Special Edition (pattern-only, lawful route)

> **Scope and limits — read first.**
> This is a behaviour-pattern teardown written from the public user manual and public
> guides, not from game files. No commercial game file, code, art, audio, script, or
> leaked/ROM material was copied, extracted, or reproduced here. No Skyrim asset,
> name of a quest file, internal ID, or proprietary data structure is claimed.
> Everything below describes *what a player sees and does* in ordinary language,
> plus a generic pattern name and an own-code rebuild spec for Physique Lab.
> If a detail below cannot be checked from a public manual/guide, it is marked
> **UNVERIFIED** — do not treat it as a fact about Skyrim.
>
> **Private project, no purchase, no sign-in.** This doc is for a private,
> non-published Physique Lab rebuild of *patterns* (menus, bars, compass, camera),
> not a clone of Skyrim's world, story, characters, or art.
>
> **Physique Lab baseline used here (as supplied in the task):** a PWA with
> 24 labs including inspect / jiggle / softbody / face / morph / rig / mocap /
> moveset / fight / collection / touch / save / biomech / showcase /
> originalviewer / videodownloader; a main-menu lab with boot / main menu /
> character select / HUD / settings / save-load / pause; favourites Adri,
> original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi,
> Chun-li Summer; a Lyra UE 5.3 fork under a UE-Only licence, Unreal lane only.
> Nothing in this doc changes that baseline — it maps new patterns onto it.

## 1. Plain-language summary

Skyrim Special Edition is a first-person / third-person open-world fantasy game.
In plain words: you wake up as a prisoner, you make a character, you walk around
a big world, you pick things up, you fight, you get better at skills by using
them, you follow quest markers, and you open a map to travel to places you have
already found. The screen stays mostly clean while you play, and the menus do
the heavy lifting when you stop to manage things.

## 2. How the system works, step by step

### 2.1 Main menu — screens in order

1. **Title / main menu.** Options in the public manual's shape: Continue
   (resume the most recent save), New (start a new game), Load (pick a saved
   game from a list). Settings and quit sit alongside these on the same menu
   level — the exact ordering varies by platform and is **UNVERIFIED** here
   beyond Continue / New / Load, which the manual states.
2. **New game → opening scene.** The player starts bound in a cart, then is
   led to an execution scene. Character creation interrupts that scene before
   play opens up. This is a *gated tutorial*: movement, inventory, spells and
   menus are restricted until the opening sequence finishes.
3. **Load game → straight into the world** at the saved position, with the
   HUD restored.

*Data flow (generic):* `MenuState { Continue | New | Load } → SaveSlot list →
load CharacterState + WorldState + QuestState → spawn in world → HUD on.`
No save-file format is described or used here.

### 2.2 Character creation

In plain words: pick what your character looks like and what kind of person
they are, then play.

- **Steps, in order:** choose race → choose sex/gender presentation →
  adjust body (height/weight sliders in public guides) → adjust face
  (shape sliders) → name the character → confirm.
- **What a choice changes (pattern level):** starting skill bonuses, a
  starting special power, and how some NPC dialogue refers to you. Public
  guides say the race choice changes an opening NPC line. Long-term, skills
  can all be raised by use regardless of race — that is a *use-to-improve*
  pattern, not a locked class.
- **What it does NOT do in this pattern:** it does not lock you into one
  weapon or one play style forever. That flexibility is the pattern to copy.

### 2.3 In-world HUD — every element, what it tells you

From the public manual (PC manual, mirrored on public wiki/manual sites):

| HUD element | Plain meaning | Technical pattern |
|---|---|---|
| Compass (top centre) | A strip showing which way you face, nearby places, and quest markers | Heading strip: yaw → strip offset; markers projected by bearing |
| Target name + health bar | Who you are looking at, and how hurt they are | Raycast/aim target → name + normalised HP bar, shown only while targeted |
| Crosshair (centre) | What you can interact with / aim at | Centre-screen reticle; changes state on interactable vs enemy vs nothing |
| Left hand / right hand icons | What weapon or spell is in each hand | Two equip slots, independently assigned |
| Favourites list | Quick-pick items you tagged | Tagged subset of inventory, bound to quick keys |
| Arrow count | How many arrows you have with a bow equipped | Ammo counter, visible only when the relevant weapon is equipped |
| Enchantment charge | How much magic is left in an enchanted weapon | Depleting resource bar per equipped item, refilled by a consumable/action |
| Magicka bar | Magic energy; casting spends it, it refills slowly | Resource pool: `current / max`, regen per second, spend on cast |
| Health bar | How much damage you can take before falling | Resource pool; restored by rest, food, potions, spells |
| Stamina bar | Energy for sprinting, power attacks, bashes; refills over time | Resource pool; spend on burst actions, regen when idle |
| Shout meter | Cooldown/readiness for a shout power | Cooldown timer shown as a filling meter |
| Sneak indicator, messages, subtitles, location text | Context feedback (hidden/detected, pickups, place names) | Event-driven transient UI; fade in/out, never persistent clutter |

**Key HUD rule to copy:** bars are *hidden or dimmed when full and out of
combat* in many modern HUD designs, and appear when they change. The manual
itself lists the bars; the fade-when-idle behaviour is a generic HUD pattern,
marked as a design choice for the rebuild, not a verified Skyrim setting.

### 2.4 Character menu — the four tabs

Pressing the menu key (Tab on PC per the manual) opens a directional menu.
Public manual wording: there are four main sections — **Magic, Skills, Items,
Map** — selected by tapping a direction key, or holding a direction to snap
straight into a menu.

- **Magic:** list of learned spells/powers/shouts, grouped by type; equip
  one to left hand, one to right hand.
- **Skills:** a star/constellation view. 18 skills (manual count). Under each
  skill a progress bar to the next skill level. Character name, level and race
  shown. Level progress bar shown. On level-up, pick one of Health / Magicka /
  Stamina to raise, and gain one Perk point to spend in a skill tree.
- **Items (inventory):** list grouped by type (weapons, apparel, potions,
  food, ingredients, books, misc, quest items in the generic pattern).
  Equip, use, drop, favourite. Weight/carry limit is the constraint pattern.
- **Map:** a top-down world map with discovered locations, quest markers,
  and a custom marker you place yourself. Selecting a discovered location
  fast-travels there (with a time-pass cost in the generic pattern).

*Data flow:* `InventoryItem { id, name, type, weight, value, equipSlot,
effects[] } → EquipState { left, right, armour[] } → derived stats →
HUD bars + damage/defence numbers.` All IDs here are invented for the
rebuild, not Skyrim's.

### 2.5 Quests — journal pattern

- A quest has: a title, a journal paragraph, and a list of objectives.
  Only one objective is "current" at a time in the simple pattern; completing
  it advances to the next stage and updates the journal text.
- The active quest's marker appears on the compass and on the map.
  The player can switch the active quest in the journal, which re-points
  compass and map markers.
- **Opening-quest shape (public guides):** Unbound is the tutorial quest:
  create character → make your way to the keep → choose a companion route →
  loot basic equipment → escape. After it, the world opens fully. Copy the
  *shape* (gated tutorial → open world), not the story, dialogue, or places.

### 2.6 Camera — first / third person

- **First person (default in the manual's control list):** camera at the
  character's eye height; mouse/look stick turns the view; body is mostly
  unseen except hands/weapons.
- **Third person (toggle key):** camera behind and above the character,
  orbitable with look input; character model visible; same movement, same
  HUD. Toggle is instant in the generic pattern; a short blend (0.15–0.25 s)
  is a rebuild polish choice.
- **Camera behaviour rules to copy:** collision push-in (camera moves closer
  rather than clipping through walls), pitch clamp (cannot flip upside down),
  and a slight raise/offset when aiming or sneaking. No Skyrim camera
  distances are quoted here — they are **UNVERIFIED** and not needed.

### 2.7 Buttons / controls (PC, public manual shape)

Movement WASD/arrows, jump, sprint (hold), crouch/sneak toggle, ready/sheath
weapon, shout, left/right hand action (mouse buttons), activate/interact,
wait, inventory, spells, skills, map, quest journal, favourites/quick keys,
pause, camera toggle. Exact key per action varies by platform; the rebuild
must use its own binding table, with phone equivalents (see §5).

## 3. What Physique Lab already has

Mapped from the supplied baseline only — not re-verified against a live
build in this task:

- **Already has:** a main-menu lab (boot, main menu, character select, HUD,
  settings, save-load, pause); character models and a character-select
  pattern (favourites list above); inspect / morph / rig / face labs that
  cover the *look* side of character creation; a collection lab that covers
  the *owning a set of characters/items* side of inventory; a save lab for
  save/load; a touch lab for phone interaction; mocap / moveset / fight labs
  for movement and combat actions; showcase for presenting a character.
- **Already has, in pattern terms:** a HUD concept, a pause concept, and
  settings — so the Skyrim patterns below are extensions, not a from-scratch
  UI.

## 4. What is missing (for a Skyrim-like open-world layer)

1. **No three-pool resource HUD** (health / stamina / magicka-style bars
   with regen, spend, and modifier colouring) wired to gameplay actions.
2. **No compass strip** (heading + place/quest markers by bearing).
3. **No quest journal** (quest → objectives → stages → active-marker
   switching) and no world map with discovered locations + fast travel.
4. **No four-tab character menu** (Magic / Skills / Items / Map in one
   directional menu) and no favourites quick-pick tied to inventory.
5. **No skill constellation / perk-tree view** with use-to-improve progress
   bars and a level-up choice (raise one pool + spend one perk point).
6. **No first/third-person camera toggle** with collision push-in and
   pitch clamp as a shared camera rig.
7. **No gated-tutorial flow** (restricted opening → open world) and no
   two-hand equip model (left slot + right slot, independently assigned).
8. **No carry-weight / equip-slot constraint system** in inventory.

## 5. Own-code rebuild spec — no dead stubs

Rule for every item below: implement it fully in one lab, with its data,
its screen, and its test, or do not list it as done. A screen with no data
behind it, or a bar that never moves, counts as a stub and must not ship.

### Pattern S1 — Three-Pool Resource HUD
- **Pattern name:** Regenerating resource pools with modifier tint.
- **Parameters:** `maxHealth, maxStamina, maxMagicka` (default 100 each);
  `regenHealth/s/m` per second (default health 0 out of combat, stamina
  5/s idle, magicka 3/s); `modifier` in {−1, 0, +1} tinting the number
  red / normal / green. Bars show `current/max` and flash on change.
- **Behaviour:** sprint/power attack spends stamina; cast spends magicka;
  damage spends health; at 0 health → fall state → respawn at last save
  (own respawn point, not a Skyrim location). Regen pauses while the
  corresponding action is held.
- **Maps to:** main-menu lab HUD + biomech lab (stamina cost of moves) +
  fight lab (damage in/out). Phone: bars pinned bottom-left, large touch
  targets, no hover needed.

### Pattern S2 — Compass Strip
- **Pattern name:** Bearing-projected heading strip.
- **Parameters:** strip width in degrees (default 120° visible of 360°);
  marker types {place, quest, custom} with distinct icons; fade distance
  for place markers (default 500 m in-world units, tunable).
- **Behaviour:** player yaw → strip scrolls; each marker's bearing offset
  = shortest angular difference to yaw; markers outside the strip are
  hidden, not wrapped. Custom marker: tap map → place → compass updates.
- **Maps to:** main-menu lab HUD + showcase (world view). Test: rotate
  360°, every marker crosses the strip exactly once.

### Pattern S3 — Four-Tab Directional Menu
- **Pattern name:** Directional tab menu (up/down/left/right → tab).
- **Parameters:** tabs in fixed order [Magic, Skills, Items, Map]; tap a
  direction to preview that tab, tap again (or tap the tab) to enter;
  hold direction = snap straight in. Back button returns to world.
- **Behaviour:** opening the menu pauses the world (single-player pattern);
  closing returns to the exact prior camera and HUD state.
- **Maps to:** main-menu lab (pause/menu shell) + collection lab (items tab
  data) + morph/rig labs (skills tab can show body/skill stats).
  Phone: four large edge buttons replace direction taps.

### Pattern S4 — Inventory + Favourites + Two-Hand Equip
- **Pattern name:** Categorised inventory with favourites and dual slots.
- **Parameters:** categories [Weapon, Apparel, Consumable, Material,
  Quest]; carry limit (default 100 weight units); favourites cap (default
  8); equip slots {left, right, head, body, hands, feet} — left/right
  independently assignable, armour slots single-assign.
- **Behaviour:** equip → stats recompute → HUD hand icons update;
  favourite → appears in quick-pick wheel/list; use consumable → pool
  restores + item count −1; overweight → movement speed × 0.75 and a
  warning banner (no hard lock-out of movement).
- **Maps to:** collection lab (ownership list) + inspect lab (item detail)
  + touch lab (tap to equip/favourite on phone).

### Pattern S5 — Skills, Level-Up, and Perk Points
- **Pattern name:** Use-to-improve skills + level-up choice.
- **Parameters:** 18 skills is Skyrim's count — the rebuild uses its own
  count (suggested 12: 4 body, 4 movement, 4 interaction, tunable);
  skill XP per use (default 1–5 by action difficulty); level threshold
  curve `xpNext = 100 × level^1.5` (rounded); on level-up: +1 pool choice
  (health/stamina/magicka +10 max) and +1 perk point.
- **Behaviour:** using a skill fills its bar; bar full → skill +1, bar
  resets; enough skill gains → level-up prompt (not auto-applied — the
  player chooses the pool and, if they open the tree, the perk).
  Perk = a named passive bonus (e.g. "sprint costs 10% less"), stored as
  data, applied in the stamina/damage formulas — never text-only.
- **Maps to:** biomech lab (skill definitions) + morph lab (body skills
  affecting the model) + save lab (skill/level persistence).

### Pattern S6 — Quest Journal + World Map + Fast Travel
- **Pattern name:** Staged quest journal with active-marker routing.
- **Parameters:** quest = {title, journalText, stages[]}; stage =
  {objectiveText, condition, nextStage}; only one active quest at a time;
  map locations = {name, position, discovered: bool, cleared: bool}.
- **Behaviour:** completing a stage's condition advances the journal text
  and moves the compass/map marker; switching active quest re-points
  markers immediately; fast travel allowed only to discovered locations,
  costs in-world time (a tunable number of hours, shown before confirm),
  and is blocked while in combat or in the gated tutorial.
- **Maps to:** main-menu lab (map screen) + save lab (quest/map state) +
  showcase (location presentation). Test: a two-stage test quest that can
  be completed end-to-end in the lab without any other content.

### Pattern S7 — First/Third-Person Camera Rig
- **Pattern name:** Toggleable eye / orbit camera with collision push-in.
- **Parameters:** eye height (from rig root, tunable); third-person
  distance (default 3.5 units), height offset (default 0.5), pitch clamp
  (−80° to +80°), blend time on toggle (0.2 s), collision radius (0.3).
- **Behaviour:** toggle switches rig mode, keeping yaw/pitch; orbit input
  rotates around the character in third person, rotates the view in first
  person; on wall hit, distance shrinks smoothly to the hit distance minus
  the radius — camera never goes through geometry.
- **Maps to:** originalviewer lab (camera rig) + rig lab (character root)
  + touch lab (phone: one-finger drag = orbit/look, pinch = distance in
  third person). This is the shared rig — every other lab's camera should
  use it, not its own copy.

### Pattern S8 — Gated Tutorial → Open World
- **Pattern name:** Restricted opening, then open world.
- **Parameters:** tutorial flag `tutorialComplete: bool`; restricted set
  = {inventory, spells, map fast travel, sprint-cost? no — sprint allowed};
  in the rebuild the restricted set is exactly {inventory, map, skills
  menu} until the tutorial quest's final stage completes.
- **Behaviour:** opening scene → character creation (Pattern: morph/face
  labs) → short guided quest (move, look, pick up, equip, use) → on
  completion, restrictions lift, world map unlocks, save becomes available.
  Skipping is not offered — the tutorial is short by design (under
  3 minutes of guided actions).
- **Maps to:** main-menu lab (boot flow) + moveset lab (guided actions) +
  save lab (first save only after tutorial completes).

## 6. What was NOT verified — do not invent

- Exact Skyrim Special Edition main-menu ordering beyond Continue / New /
  Load; exact platform key bindings beyond the PC manual's general list;
  exact camera distances, regen rates, carry-weight number, or fast-travel
  time costs in Skyrim. The rebuild numbers in §5 are **our own tunable
  defaults**, not Skyrim's.
- Skyrim's internal quest/stage data, save format, or scripting system —
  deliberately not researched and not used.
- Whether any specific Skyrim feature exists in a given platform edition
  (PC vs console) beyond the PC manual cited. Platform differences are
  out of scope for the rebuild.

## Sources (public, text only)

- Bethesda Skyrim Special Edition PC user manual (public manual mirrors):
  HUD elements, four-section character menu, 18 skills, level-up choice.
  Example mirror: https://www.manua.ls/bethesda/the-elder-scrolls-v-skyrim-special-edition-pc/manual?p=4
- UESP Wiki, "Skyrim:Unbound" (public guide): opening quest shape.
  https://en.uesp.net/wiki/Skyrim:Unbound
- Public guides for character creation (race/face sliders, opening NPC
  line varying by race) — pattern-level only, no game text reproduced.
