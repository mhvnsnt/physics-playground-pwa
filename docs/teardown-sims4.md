# Teardown — The Sims 4 (Life-Sim) — Lawful, Pattern-Only

**Scope and lawful route — read first.**
This is research + patterns + an own-code rebuild. It does NOT copy, extract,
reproduce, or claim to reproduce any commercial Sims 4 file, code, art,
script, tuning file, or character. No game file was opened, extracted, or
copied for this doc. No paid purchase, no sign-in, and no live browser
session was used — only public web search snippets and general, publicly
described life-sim patterns.

**Plain-language summary:** The Sims 4 is a dollhouse life game: you make a
person, give them a home, and then guide their day. Underneath the cuteness
it is a very clean system — a handful of “how are you feeling” bars that go
up and down, a clock you can pause and speed up, friendships that grow or
fade, skills that level up when you practise, and a house you build room by
room. Physique Lab does not need Sims characters or houses; it needs that
*same clean system* so a character can have a day, a mood, friends, skills,
and a place — all driven by numbers the player can see and change.

Clean-UI note (standing user rule): the main view stays clean and
professional, like a real game — never a terminal-style dump. Any technical
detail lives in ONE collapsed section, closed by default, never as the main
view.

---

## 1. How the system works, step by step

### 1A. The three big modes, in order

1. **Create-a-Character (Create-a-Sim).** Before any life starts, you make a
   person: name, age stage, body shape, face, hair, clothes, voice, walk
   style, one long-term goal (Aspiration), a few personality Traits, and
   starting relationships with other household members.
   *Technical:* a Character Record
   `{ name, ageStage, body: { morphs }, face: { morphs }, outfitIds[],
   voiceId, walkStyleId, aspirationId, traitIds[], relationshipSeeds[] }`.
   Body/face changes are morph sliders (numbers), not new models — the same
   base figure with different slider values. That is exactly the morph
   pattern Physique Lab already uses.
2. **Live Mode (the dollhouse day).** This is the main game. You watch the
   character in their house/world, click them or an object, pick an action
   (“Eat”, “Sleep”, “Chat”, “Practise”), and the action goes into a queue.
   You can cancel queued actions. Time passes on a clock you control.
   *Technical:* an Action Queue `[{ actionId, targetId, priority,
   cancellable: true }]` processed in order; each action has
   `durationSeconds`, `effects: { needDeltas, skillGains, relationshipDeltas }`,
   and a completion event. The UI never runs an action directly — it queues
   it, and the simulation runs it. That separation is what makes pause,
   speed-up, and cancel possible.
3. **Build / Buy Mode (the house).** You pause life, switch to building, and
   place walls, rooms, floors, doors, furniture, and decorations from a
   catalogue sorted by room (Kitchen, Bedroom…) and by function (Comfort,
   Activities, Lighting…). You can save a lot/room to a library and reuse it.
   *Technical:* a Lot Record `{ dimensions, rooms[], objects[] }` where each
   object is `{ catalogId, position, rotation, roomId }`. Build mode edits
   the Lot Record; Live Mode only *reads* it (plus object-use effects).
   Keeping edit and play separate prevents “building broke my save” bugs.

A fourth, smaller mode sits on top of Live Mode: **the phone / travel menu**
— pay bills, call or text a friend, invite someone over, travel to another
lot/venue (bar, gym, library, museum). Travel unloads the current lot and
loads the destination lot with the same household record.

### 1B. Screens in order for a new player

```
Main menu → New household → Create-a-Character → Pick / build a lot
  → Live Mode (house) → [Build Mode when you want to change the house]
  → [Phone → Travel to a venue] → back to Live Mode
  → Pause menu → Save / Load / Settings / Quit to main menu
```

Every step keeps the same household record. Nothing in Create-a-Character
is thrown away when you enter Live Mode, and nothing in Build Mode is
thrown away when you return to Live Mode.

### 1C. Needs bars (the heart of the life-sim)

Publicly described Sims 4 needs (motives) are: **Bladder, Fun, Hunger,
Hygiene, Energy, Social**. In plain words: need the toilet, need fun, need
food, need a wash, need sleep, need company.

- Each need is a number, 0–100. Low numbers are bad; the bar colour and the
  character's mood warn you before it hits zero.
- Needs decay over time (Energy falls while awake, Hunger falls all day,
  Fun falls while doing boring tasks) and rise when you do the matching
  action (eat → Hunger up, sleep → Energy up, chat → Social up).
- *Technical pattern:* a Needs component
  `{ bladder, fun, hunger, hygiene, energy, social }`, each
  `{ value: 0–100, decayPerSimMinute, lowWarningAt: 25, criticalAt: 10 }`.
  The simulation ticks needs once per sim-minute, not once per frame —
  ticking per frame makes values jitter and saves unreadable.
- Mood is derived, not stored as a free number: the lowest needs, plus
  active Moodlets (short-term feelings such as “Had a great chat” or
  “Tired”), combine into a displayed Mood. Moodlets have
  `{ label, moodEffect, expiresAtSimTime }` and expire on their own.
- Whims (small temporary goals, up to three, e.g. “Have a friendly chat”)
  are generated from Mood + Traits; completing one gives Satisfaction
  Points, a currency spent in a Rewards Store. Whims are *suggestions*, not
  orders — ignoring one must never block play.

### 1D. Schedule and clock

- **Clock:** an in-game day/time display (day + hour:minute). Time only
  moves in Live Mode.
- **Controls:** Pause, Play (1×), Fast (2×), Faster (3×/ultra). Pause stops
  the simulation but not the camera or menus. Speed changes only the tick
  rate — it never skips actions or teleports the character.
- **Schedule:** work/school has a start time, an end time, and daily tasks.
  A career record is `{ careerId, rank, workStart, workEnd, workDays[],
  performance: 0–100, dailyTasks[] }`. When the clock hits `workStart` on a
  work day, the character leaves (or the player is offered “Go to work”);
  performance rises when daily tasks are done and falls when they are missed.
- *Technical:* a Clock service `{ simMinutes, speed: 0|1|2|3, paused }`.
  Every system (needs decay, schedule triggers, moodlet expiry) subscribes
  to sim-minute ticks from this one service. Two clocks = two truths, and
  the game will desync — so there is exactly one.

### 1E. Relationships

- Two separate bars per pair of characters: **Friendship** and **Romance**.
  They are independent — a best friend is not automatically a romantic
  partner, and romance does not replace friendship.
- Relationships grow through positive interaction, shrink when neglected
  or after negative interaction, and decay slowly over time if characters
  never meet. Phone calls/texts help less than meeting in person — distance
  matters.
- *Technical pattern:* a Relationship Record per pair
  `{ aId, bId, friendship: -100–100, romance: -100–100,
  lastInteractionSimTime, met: boolean }`. Interactions apply deltas
  (e.g. friendly chat +5 friendship, flirt +4 romance if mood is good,
  +0 or negative if mood is bad). Decay applies only after a grace period
  (e.g. no interaction for several sim-days), not every minute, so a
  player is not punished for playing in another lab for a while.
- The relationship panel lists acquaintances by portrait, with both bars
  visible. Tapping a portrait offers interaction choices for that person.

### 1F. Inventory, household funds, and objects

- **Personal inventory:** items a character carries (phone, book, collected
  objects). **Household inventory / family inventory:** items owned by the
  household but not placed, e.g. furniture in storage.
- **Household funds:** one money number per household (Simoleons in Sims
  terms; in Physique Lab, call it plainly “household funds” or credits).
  Buying in Build/Buy mode subtracts; selling adds back a fraction; bills
  arrive on a schedule and are paid via phone, computer, or mailbox.
  Unpaid bills have a consequence (in Sims terms, power shut-off) — in a
  rebuild, the consequence must be visible and reversible, never a
  soft-lock: e.g. “studio lights off until bills are paid”, with a clear
  Pay button.
- **Object interaction:** clicking an object offers only the actions that
  object supports (bed → Sleep/Nap, fridge → Eat, mirror → Practise
  expression, instrument → Practise skill). The catalogue record carries
  its action list; the UI never hard-codes “bed does X” in ten places.

### 1G. Skills

- Skills are discovered by doing: first time you cook, you gain Cooking.
  Each skill has levels (public descriptions commonly use 1–10 for major
  skills, 1–5 for minor ones) and a progress bar to the next level.
- Levelling unlocks new actions, better outcomes, and sometimes new
  interactions. Skill gain is per action, with diminishing returns per
  sim-day so grinding one action all day is not the only path.
- *Technical:* a Skill Record `{ skillId, level, progressToNext: 0–100,
  xpPerAction, dailyCap }`. The skills panel lists discovered skills only —
  undiscovered skills are not spoiled in the list.

### 1H. House / world and camera

- **World:** a neighbourhood of lots (houses + venues). The player picks a
  lot to live on or visit. Lots have traits (e.g. a trait that makes
  visitors more likely, or that changes moods on that lot).
- **Build camera:** top-down / angled dollhouse view, with wall cutaway
  (walls facing the camera hide or go transparent) so you can see inside.
  **Live camera:** follows the active character, orbit/zoom with mouse or
  touch; “centre on lot” and “centre on character” buttons reset it.
- *Technical pattern:* one Camera Mode per mode (build vs. live), as in the
  Fortnite/Lyra doc's Blended Camera Mode, with wall-cutaway as a build-
  camera parameter (`wallMode: "auto-hide-facing"`).

### 1I. Photo studio (own rebuild of a Sims-style studio object/room)

The brief asks for a photo studio. Public Sims descriptions do not settle
a single canonical “photo studio” implementation, so this section is an
**own design inspired by the pattern** (a room + objects + poses), not a
claim about Sims internals.

- Plain words: a small room with a backdrop, lights, and a camera spot.
  The character stands on a mark, you pick a pose/expression, you adjust
  lights, and you capture a still (and, in Physique Lab, a short movement
  clip). Captures go to the collection, with the character, pose, outfit,
  and lighting saved alongside — so the same shot can be recreated later.
- *Technical:* a Studio Record `{ backdropId, lightRig: { key, fill, rim },
  poseId, expressionId, characterId, outfitId, captureType: "still|clip" }`
  and a Capture Record `{ studioRecord, timestamp, fileRef }` stored in
  the collection lab. The studio reuses the face/morph/rig labs for pose
  and expression — it does not invent a second pose system.

---

## 2. What Physique Lab already has

From the task brief (taken as given, not re-verified here):

- A Physique Lab PWA with 24 labs, including: inspect, jiggle, softbody,
  face, morph, rig, mocap, moveset, fight, collection, touch, save, biomech,
  showcase, originalviewer, videodownloader, and others in the 24.
- A main-menu lab with boot, main menu, character select, HUD, settings,
  save-load, and pause.
- Favourites: Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie,
  Jessy, Kasumi, Chun-li Summer.

Mapping that already exists: morph = Create-a-Character body/face sliders;
face = expression/moodlets; rig/mocap/moveset = actions and animations;
collection = library/inventory; save = household/save-load; showcase =
lobby/studio camera; touch = object interaction. What is *new* in this doc
is the simulation layer that ties them together over time — needs, clock,
schedule, relationships, skills, funds, and a house/studio — not another
viewer.

---

## 3. What is missing (gaps, not blame)

1. **No needs/mood simulation.** A character can be posed and moved, but
   there is no stated set of 0–100 needs that decay, warn, and recover, and
   no derived mood from them.
2. **No single clock.** No pause/1×/2×/3× sim clock that every system
   subscribes to, and no schedule (work/practice times) driven by it.
3. **No relationship records.** No per-pair friendship/romance values,
   decay grace period, or relationship panel across favourites.
4. **No skill progression.** Moveset/fight actions do not, on the brief's
   evidence, grant persistent skill levels with progress to the next level.
5. **No inventory + funds economy.** Collection holds items, but there is
   no personal vs. household inventory split and no household-funds
   ledger with buy/sell/bill entries.
6. **No house/world or build mode.** No lot record, catalogue by room/
   function, or wall-cutaway build camera — only individual labs.
7. **No photo studio capture loop.** No studio record + capture record
   that saves pose/expression/lighting/outfit together for recreation.
8. **No action queue.** Actions happen immediately or not at all; there is
   no cancellable queue, which is what makes a life-sim feel alive rather
   than a button panel.

---

## 4. Own-code rebuild spec — no dead stubs

Every item must ship with: (a) working code, (b) a visible UI element,
(c) persistence, and (d) a runnable test. If any is missing, mark it
“in progress”, never “done”. Main view stays clean and professional;
technical detail goes in ONE collapsed section, closed by default.

### Spec S1 — Needs + Mood (pattern: Needs Component)

- **Pattern name:** Needs Component.
- **Parameters:** six needs (bladder, fun, hunger, hygiene, energy,
  social), each `{ value: 0–100, decayPerSimMinute, lowWarningAt: 25,
  criticalAt: 10 }`; moodlets `{ label, moodEffect, expiresAtSimTime }`.
- **Maps to:** a new “life” panel in the main-menu lab HUD, fed by actions
  from touch/inspect/face labs. Do NOT create a separate 25th lab for
  needs alone — needs are a HUD panel + simulation, visible everywhere.
- **Behaviour:** needs tick once per sim-minute from the S2 clock; bars
  show in the HUD (collapsed to icons until tapped, to keep the view clean);
  low needs tint the bar and show a plain-words hint (“Hungry — eat
  something”); mood is derived and shown as one word + icon, with moodlets
  listed underneath.
- **Acceptance test:** set energy to 20 → wait sim-time (or use the clock's
  advance control) → energy falls; run a Sleep action → energy rises;
  reload → values persist. Mood changes when the lowest need changes.

### Spec S2 — Sim Clock + Schedule (pattern: Single Clock Service)

- **Pattern name:** Single Clock Service.
- **Parameters:** `{ simMinutes, speed: 0|1|2|3, paused: boolean }`;
  schedule `{ activityId, startMinute, endMinute, days[] }`.
- **Maps to:** main-menu lab HUD (clock display + pause/speed buttons);
  every other lab reads it, none owns a second clock.
- **Behaviour:** Pause stops sim ticks but not camera/menus; 1×/2×/3×
  change tick rate only; when a scheduled activity starts, show a
  plain-words prompt (“Practice starts now — go?”) with Go / Skip, never
  an auto-teleport without consent. Skipping lowers that activity's
  performance slightly and is shown honestly.
- **Acceptance test:** pause → sim time frozen after 10 real seconds;
  3× → sim time advances ~3× faster than 1×; reload → clock + schedule
  persist; only one clock object exists in code (search proves it).

### Spec S3 — Action Queue (pattern: Cancellable Action Queue)

- **Pattern name:** Cancellable Action Queue.
- **Parameters:** queue items `{ actionId, targetId, durationSimMinutes,
  effects: { needs, skills, relationships }, cancellable: true }`.
- **Maps to:** touch lab (click character/object → actions), fight/moveset
  labs (practise actions), face lab (expression practice).
- **Behaviour:** tapping an action queues it (shown as a small queue strip
  at the bottom, not a popup); tapping a queued item cancels it; completing
  an action applies its effects and posts one feed line (see Fortnite doc
  F7). Queued actions survive a lab switch within the same session.
- **Acceptance test:** queue Eat → Sleep → cancel Sleep → only Eat runs;
  its need effect applies; queue is visible and cancellable on touch.

### Spec S4 — Relationships (pattern: Pair Relationship Record)

- **Pattern name:** Pair Relationship Record.
- **Parameters:** per pair `{ friendship: -100–100, romance: -100–100,
  lastInteractionSimTime, met: boolean }`; decay grace period in
  sim-days (e.g. 3) before slow decay begins.
- **Maps to:** character select (pick a second favourite to meet) +
  collection (relationship panel, portraits + two bars per person).
- **Behaviour:** friendly actions raise friendship, flirt actions raise
  romance only when mood is not negative (otherwise no gain + a plain-
  words note, never a hidden penalty); meeting in person gains more than
  a message; decay only after the grace period.
- **Acceptance test:** chat twice → friendship rises and persists after
  reload; ignore for less than the grace period → no decay; after the
  grace period, slow decay appears.

### Spec S5 — Skills (pattern: Skill Progression Record)

- **Pattern name:** Skill Progression Record.
- **Parameters:** `{ skillId, level, progressToNext: 0–100, xpPerAction,
  dailyCap }`; major skills 1–10, minor skills 1–5.
- **Maps to:** moveset (combat/movement skills), fight (sparring skill),
  face (expression skill), morph (styling skill — own naming, not a Sims
  skill name).
- **Behaviour:** doing a skill action grants XP; the skills panel shows
  discovered skills only, with level + progress bar; levelling posts a
  feed line and unlocks the next action in that skill's list (data-driven:
  the skill record lists `unlocksAtLevel[]`, the UI does not hard-code it).
- **Acceptance test:** practise a moveset action 3× → progress rises,
  level-up at 100 → new action appears in that skill's list; reload keeps
  level + progress.

### Spec S6 — Inventory + Funds (pattern: Two-Bag Inventory + Ledger)

- **Pattern name:** Two-Bag Inventory + Ledger.
- **Parameters:** personal bag `itemIds[]` per character; household bag
  `itemIds[]`; funds `balance`; ledger entries
  `{ type: "buy|sell|bill|earn", amount, label, simTime }`.
- **Maps to:** collection lab (bags + ledger view), save lab (persistence).
- **Behaviour:** buying moves an item from catalogue to household bag and
  appends a ledger entry; selling reverses at a stated fraction (e.g. 50%,
  shown before confirming); bills arrive on schedule with a Pay button;
  unpaid bills disable studio lights (visible, reversible) and never lock
  the save.
- **Acceptance test:** buy → balance falls by the shown price, ledger has
  the entry, item is in the household bag; sell → balance rises by the
  shown fraction; reload → all three persist.

### Spec S7 — House / Lot + Build Catalogue (pattern: Lot Record + Catalogue)

- **Pattern name:** Lot Record + Catalogue.
- **Parameters:** lot `{ dimensions, rooms[], objects[] }`; object
  `{ catalogId, position, rotation, roomId }`; catalogue entry
  `{ id, name, roomTags[], functionTags[], price, actions[] }`.
- **Maps to:** a new build view inside the main-menu lab (not a separate
  lab at first — a “House” tab), reusing showcase camera code for the
  dollhouse view.
- **Behaviour:** catalogue filters by room and by function; placing an
  object writes the lot record; entering Live Mode reads it; wall-cutaway
  hides camera-facing walls in build view. Start with ONE lot and a small
  catalogue (bed, table, chair, light, mirror, backdrop) — a small working
  lot beats a large stub catalogue.
- **Acceptance test:** place a bed → save → reload → bed is in the same
  place; Live Mode offers “Sleep” on that bed; removing it removes the
  action.

### Spec S8 — Photo Studio (pattern: Studio Record + Capture Record)

- **Pattern name:** Studio Record + Capture Record.
- **Parameters:** studio `{ backdropId, lights: { key, fill, rim },
  poseId, expressionId, characterId, outfitId }`; capture
  `{ studio, timestamp, fileRef, type: "still|clip" }`.
- **Maps to:** face + morph + rig labs (pose/expression source), collection
  lab (captures gallery), showcase lab (camera framing).
- **Behaviour:** the studio is a room in the lot (S7) with a mark on the
  floor; pick pose/expression/lights, preview live, capture; the capture
  saves the full studio record so “Recreate this shot” restores pose,
  expression, lights, and outfit exactly; captures are listed in the
  collection with character + date.
- **Acceptance test:** capture a still → it appears in the collection with
  the right character; Recreate → same pose/expression/lights return;
  a clip capture (if offered) is actual movement, not a still image.

### Spec S9 — Clean-UI guard (pattern: Collapsed Technical Section)

- **Pattern name:** Collapsed Technical Section.
- **Parameters:** `technicalSection: { default: "closed", maxCount: 1 }`.
- **Maps to:** every new panel in S1–S8.
- **Behaviour:** the main view shows only plain-words bars, buttons, and
  portraits. Numbers, decay rates, and tick details live in exactly one
  collapsed “Details” section per panel, closed by default. No terminal-
  style log is ever the main view.
- **Acceptance test:** open each new panel; the first thing visible is
  clean game UI, not numbers or logs; Details is closed until tapped.

---

## 5. What could NOT be verified — do not invent

- Exact Sims 4 numbers beyond the publicly described ranges were NOT
  verified here: skill level caps (1–10 / 1–5), relationship ranges
  (−100–100), and need names come from public guide/mod descriptions in
  search snippets, not from inspecting game files, and tuning values such
  as decay rates, XP amounts, and bill timing in this doc are *own-design
  starting values* for the rebuild, not claims about Sims tuning.
- Whether a canonical Sims 4 “photo studio” works as described in §1I was
  NOT verified — §1I is labelled an own design inspired by the studio
  pattern, not a Sims fact.
- Whether Physique Lab already implements any of S1–S8 in part was NOT
  verified in this session: the brief lists labs, not their internal
  simulation state. Run S1–S8 acceptance tests against the real build
  before marking a gap closed.
- No Sims 4 character, house, object, name, or artwork is reproduced here,
  and no Sims file was used. All names in the rebuild spec (needs, skills,
  studio) are generic pattern names or Physique Lab's own lab names.

## Sources consulted (public search only)

- Public Sims 4 guide: Live Mode HUD, needs/mood/whims, relationships,
  Build Mode catalogue, career/schedule panels:
  https://manuals.plus/m/8ebb36dcf7b2e76f981455d01045216ebc6b3e14f99ad89bd1e5381e7f59d291
- Public Sims 4 guide (second copy): Create-a-Sim personality panel,
  Build Mode tools, Live Mode panels:
  https://manuals.plus/m/df5d7abfa396bbe379b5ea8a760013f5bea594cb31f7c9c9cf59e540818de5ec
- Public descriptions of needs bars, skill bars, relationship bars, and
  clock interaction (via a third-party UI mod description — used only for
  the public pattern of bars/panels, not as a recommendation to use mods):
  https://thesimstree.com/en/blog/the-sims-tips/ui-cheats-extension-for-the-sims-4-installation,-features,-and-compatibility.html
