# Branching directions map — Chimera / Physique Lab

Plain simple language. Private, adults only, consensual, personal use only.
Nothing here was pushed to GitHub by this job — the parent pushes.

## The rule that sits over every branch

**Rebuilt systems only. Never game files.**

- No commercial game file, code, model, animation, map, texture, or script
  is copied into Chimera — owned or not, disc or digital, Skyrim or any
  other game. Ownership of a game does not transfer its files into a new
  project, and rebranding them does not change that.
- No leaked / gigaleak material. No ROMs. No emulator game-loading.
- No teardown file, decompiled code, or reverse-engineered model is read,
  copied, or downloaded in this job.
- What we DO take from other games is the *shape* of a system, in our own
  words and our own numbers: a move is timing + effect; a quest is a flag
  + a task; a town is places + a schedule + needs. Then we build that
  shape from our own templates.
- Graphic violent detail and clinically explicit detail are out, in every
  branch. Combat here means push, knockback, a body going loose and
  getting back up, health going down and back up — no gore description,
  no injury detail.

## The big idea, in one paragraph

Chimera is not one game mode, and it is not a copy of any one game.
It is one sandbox you can walk around in, and you can turn systems on
and off as you play. One minute you are in town talking and living a day,
the next you are in the arena fighting, then you are in the studio posing
a character, then you are out in the open world roaming free. The systems
stay live underneath — your friendships, your skills, your items, your
rival history — so a fight can change a friendship, a gift can change a
fight, and a thing you made in the studio can show up in town. That is
the whole point of branching: directions, not locked modes.

## The spectrum: from "real simulation" to "free and creative"

Think of a slider, not a switch:

- **Real-simulation end:** needs drain, the clock runs, actions have
  costs, a hit has weight and recovery, a broken promise lowers standing.
  Things feel heavy and have consequences.
- **Free / creative end (the GTA-like freedom):** go anywhere, try
  anything, pick up and use things, make up your own goals, ignore the
  clock, turn consequences down, play in the studio with no stakes.
- **Where Chimera sits:** anywhere on that slider, chosen by the player,
  in the same sandbox. Settings change the numbers (day length, need
  drain, damage, respawn speed) — they do not swap the game for a
  different game. A "hard day" and a "free play day" are the same world
  with different dials.

A player is never locked out of a direction because they picked another
one first. Combat skill can grow in town training; town friendships can
be built after an arena match; studio creations can be worn into a fight
as a look (not as a copied asset).

## The branches

### Branch A — Combat: fight, kick, strike, weapons, items, Lyra guns

What it is: hand-to-hand and weapon play, in the arena and out in the
world. Punch, kick, strike, block, dodge/dash, knockback, a body going
loose (ragdoll) on a big hit and getting back up, health and heal,
picking up and using items, and Lyra's guns in Unreal.

What it is NOT: a copy of any fighting game's moves, frame data, or
characters. Every move here is our own timing numbers + our own animation
template + our own effect, from `combat-moveset-template.json`.

Pieces, in plain words:
- **Moves as data.** Each move = wind-up + hit moment + settle time +
  effect + which animation template it uses. Change one number or one
  pose and it is a new move. That is how we get a big moveset without
  copying anyone's.
- **Kick / strike family.** Same data shape as a punch, with a leg
  swing template instead of an arm swing, longer wind-up, bigger
  knockback. A takedown is the one move type that turns ragdoll on.
- **Weapons and items as pickups.** A weapon is an item you pick up,
  carry in a quick bar, use, and drop — Lyra's shape for this is its
  inventory + quick bar + weapon spawner (see the inventory file).
  Melee weapons reuse the strike data shape; thrown items reuse the
  throw / physics shape from the lab.
- **Lyra guns (Unreal only).** Pistol, rifle, shotgun, grenade, plus
  fire / reload / ammo-counter / reticle objects, all listed by exact
  path in `lyra-objects-inventory.md`. They stay in Unreal — Lyra
  content is UE-Only and is never copied into the phone lab. In the
  phone lab, a gun is a *pattern only*: tap to fire, a hit marker, a
  cooldown, an ammo number — built in our own lab code, with no Lyra
  asset in it.
- **Rivals remember.** Win/loss history gives a tag (heated,
  respected-rival, dominant) that changes later dialogue and match
  set-up. That is our own rival-memory system, not a copied system.
- **Safety dials.** Damage numbers, ragdoll-on-hit on/off, respawn
  speed, and friendly-fire on/off are settings, so a player can spar
  lightly or fight for real stakes in the same arena.

Template map: `hold-none-work/audit/templates/combat-moveset-template.json`
+ `animation-key-templates.json` + `lyra/templates/animation-fight-attack.json`
+ `lyra/templates/physics-mod-patterns.md` (ragdoll / spring feel).

### Branch B — Life-sim: town, days, needs, friends

What it is: living a day. A clock runs, characters keep schedules, needs
(energy, hunger, fun, affection) drain and refill, you talk, give gifts,
eat, sleep, work, train, and friendships rank up and unlock new lines.

Pieces:
- **Clock + schedule.** One day = 20 real minutes to start (one number,
  changeable). Each hour has a place + an activity: bedroom in the
  morning, kitchen to eat, gym/workshop to train, town square to meet,
  cafe to talk, bedroom to sleep.
- **Needs.** Each need is 0–100 and drains per hour. Low energy = slow
  walk; low hunger = weaker moves; low fun = flat mood. Eating, sleeping,
  playing, and talking refill them.
- **Friendship as flags.** Talk +2, gift +5, ignoring for a full day −1
  (starting numbers, ours). Flags — met, friend, close, partner — decide
  which dialogue lines appear. Lines are Jay's own words, never copied.
- **Places with uses.** A chair is a sit spot, a table is an eat spot,
  a stage is a perform spot, a gym is a train spot. Lyra's Explorer
  pattern for this is a sit/collect interaction on a chair/rock/tree
  (see inventory) — we rebuild the *idea* (walk up, press, sit) in our
  own code, not the Lyra chair asset in the phone lab.

Template map: `hold-none-work/audit/templates/life-sim-template.json`
+ `dialogue-template.json` + `system-templates.md` (town / life-sim part).

### Branch C — Creator / Studio: make it, pose it, save it

What it is: the maker and the photo studio. Sliders build a body from
parts, you pick a look, pose a character, set a camera, save the scene,
and bring that character back into town, the arena, or the open world.

Pieces:
- **Maker sliders.** Body, limbs, tail, ears, bulk, and similar — each
  clamped 0–100. A slider set is a character card, and a card needs a
  name + an adults-only flag or it is rejected.
- **Creature creator.** Same slider idea, extended to non-human parts.
  Nothing here copies another game's creator; the parts and the slider
  ranges are ours.
- **Studio.** Pose from animation templates (idle, walk, wave, dance),
  camera orbit/zoom, scene save. This is the "photo / creator mode"
  direction, rebuilt as our own posing + camera + save flow.
- **Phone as the tool.** Tap = poke/select, drag = orbit, pinch = zoom,
  two-finger turn = rotate the model. Every new feature gets a gesture
  first, a button only if no gesture fits. This interaction shape is
  built from public patterns only — never another app's code.

Template map: `lyra/templates/character-creation-template.json`
+ `lyra/templates/animation-idle.json`, `animation-walk.json`,
`animation-wave.json`, `animation-dance.json`
+ `lyra/templates/animation-how-to-build.md`
+ `lyra/templates/skin-shader-template.md` (look only, no copied shader).

### Branch D — Open world, GTA-style free direction

What it is: the freest direction. Roam a town and the wilds around it
with no quest forcing you onward, pick up things, get in and out of
play (on foot, and later in vehicles as our own simple driving shape),
cause a scene or avoid one, and make up your own goals. The world keeps
living around you — characters on schedules, places open and used —
whether or not you follow any story.

Pieces:
- **One connected world, not separate levels.** Town + wilds + arena +
  studio + lab are places in the same sandbox, reached by walking, not
  by picking a mode from a menu and losing everything else.
- **Free interaction everywhere.** The same walk-up-and-press interaction
  works on a chair, a pickup, a shop counter, a training dummy, and a
  rival. The *object* changes; the gesture does not.
- **Consequence dials, not a wanted system copied from a game.** Our own
  standing system: how the town and its groups feel about you (hostile /
  wary / neutral / friendly / allied) changes what doors, lines, and
  matches are open. Turn it down for pure free play; turn it up for a
  world that pushes back.
- **Ragdoll fall feel.** Falling, being knocked over, and getting back
  up use the lab's ragdoll shape — a body goes loose, physics takes
  over briefly, then it returns to idle. That feel is what makes free
  play feel physical, without copying any game's fall animation.

Template map: `lyra/templates/menu-structure.json` (places as a tree, not
modes) + `hold-none-work/audit/templates/system-templates.md` (phone-as-tool
+ touch/poke) + `lyra/templates/physics-mod-patterns.md`.

### Branch E — Skyrim-style open world / quest / skill / crafting patterns

What it is: the long-game direction. A big open world, quests as tasks
you can pick up and put down, skills that grow by doing, factions with
standing, and crafting: gather parts, combine them at a place, get an
item you can use or wear.

**Ownership note, kept honest:** Skyrim Special Edition is the 1 of the
10 named games verified in one Steam library check (the others are
disc-owned or in another library, per Jay). That ownership is about
playing Skyrim. It does NOT give us Skyrim files, and no Skyrim file,
quest, line, map, model, or script is used here. Everything below is a
pattern, rebuilt in our own data.

Pieces:
- **Quest = flag + task + reward.** A quest in our data is: a starting
  flag, a simple task (go to a place, talk to a character, bring an
  item, win a match), and a reward (standing, an item, a new line).
  No copied quest text, no copied quest chain.
- **Skills grow by doing.** Use a strike a lot, your strike skill ticks
  up; talk a lot, your talk skill ticks up. A skill is a number + a
  small effect (a little faster, a little stronger), not a copied perk
  tree.
- **Factions + standing.** Same five-band standing as Branch D, per
  group. Quests and gifts move standing; standing opens or closes
  places, lines, and matches.
- **Crafting = parts + place + recipe.** A recipe is our own list:
  two or three gathered parts + a crafting place (workshop, kitchen,
  gym bench) = one item. Gathered parts come from our own world objects
  (rocks, trees, pickups in the Explorer pattern sense), never from
  another game's items.
- **World as places + chunks.** The world is a list of places with uses
  and a list of wild spots, so it can grow one place at a time without
  rebuilding the whole map.

Template map: `hold-none-work/audit/templates/life-sim-template.json`
(places + schedule, extended with quests) + `dialogue-template.json`
(quest lines as dialogue) + `hold-none-work/chimera/chimera-lab.js`
factions shape (standing bands) — see the systems sketch for Branch E.

### Branch F — GRE / teardown research patterns

What it is: the research direction — studying how other games' systems
are *shaped*, then rebuilding only the shape in original code.

**Plain limit, stated twice because it matters:**
1. No GRE file and no teardown file was read, copied, or downloaded in
   this job. The files stay out, full stop.
2. There is a conflict in earlier notes about what "GRE" even is: one
   audit found **no repo named GRE** in Jay's account, while a later
   scope note identifies GRE as a private repo called
   `game-reverse-engineering` described as reverse-engineering teardowns.
   This job does **not** resolve that conflict and does **not** open
   either source. Until the parent confirms the exact GRE source with
   Jay, GRE is a *direction name only* — fight/wrestling/arena research
   as an idea — and nothing is wired from it.

Teardown pattern families named in earlier Chimera work (names only,
no files used here):
- Fighting systems as frame-data thinking: startup / active / recover
  numbers for every move (already our combat template).
- Wrestling as data: a wrestler built from style + stats + moveset
  parts, an arena as data (place + spots + crowd feel as numbers).
- Living rivals: results change how a rival acts next time (already our
  rival-memory system).
- Calendar + social bonds (already Branch B).
- Living city: people on schedules, places with uses (already Branch B/D).
- Honour / faction / quest flags (already Branch E).
- Creature creator as sliders from parts (already Branch C).
- Transfer-map idea: a small map that says how a thing from world A
  becomes a thing in world B (our retarget / mix map, not a file move).

Rule for this branch going forward: a teardown can suggest a *question*
("how does this game pace a match?") and Chimera answers it with its
own numbers and its own code. If a future job needs a specific teardown
file, it needs a fresh, named decision from Jay first — this map does
not pre-approve it.

### Branch G — The lab underneath it all (physics, touch, video)

Not a separate game, but the layer every branch stands on: tap/poke/
orbit on the phone, spring jiggle points, softbody, ragdoll, morph,
bulge, exertion, GLB import/inspect/rig/save, and a video viewer that
plays a whole video continuously and takes motion notes from it.
Every branch's feel — a punch landing, a body going loose, a dance
looping — is tuned in the lab first, then used in the world.

Template map: `hold-none-work/audit/templates/lab-template-touch-jiggle.js`
+ `lyra/templates/physics-mod-patterns.md` + the PWA lab files already
in `physics-playground-pwa` (own code).

## How the branches combine (not locked modes)

This is the part that makes Chimera Chimera, instead of six small games
in one folder:

| Combination | What happens in plain words |
|---|---|
| Combat + life-sim | A rival you beat in the arena remembers it at the cafe. A friend you trained with fights beside you, not against you. Needs matter in a fight: low energy = slower moves. |
| Combat + creator | A character you made in the studio walks into the arena with that look. A moveset you tuned in the lab becomes that character's moveset. |
| Life-sim + creator | A character you made gets a schedule, a home place, needs, and lines. You meet them in town, not just in the studio. |
| Open world + quest/skill | You roam free, and quests are things you bump into (a character asks, a place shows a task) — never a wall that stops roaming. Skills grow from whatever you actually do out there. |
| Open world + combat | A fight can start anywhere a rival or a challenge is, and end with respawn back in the world — no loading into a separate "fight game." |
| Creator + open world | A place you built or a character you made shows up in the open world, with a use (sit, train, talk, trade). |
| Lab + everything | Every new feel is tuned in the lab first (poke it, watch it settle, change one number), then switched on in town, arena, studio, or wilds with the same numbers. |
| All together | The mix layer: pick town / arena / studio / lab / wilds, and the systems + spots combine with no duplicates. That mix layer already exists as tested code in `hold-none-work/chimera/chimera-lab.js` (`createMix()`), and this map is the plan for growing it. |

**The one-sentence test for any new feature:** if it only works in one
branch and breaks the others, it is not wired yet — it goes back to the
lab until it works in the mix.

## Build order (what to wire first)

1. **Lab + touch first.** Poke, orbit, jiggle, ragdoll — the feel layer.
   Without it, every branch feels dead.
2. **Combat data + arena.** Moveset template, one arena place, rival
   memory, Lyra guns in Unreal (kept as-is there), gun pattern in the
   phone lab.
3. **Town + life-sim.** Clock, needs, schedule, dialogue, friendship
   flags, one town with five places.
4. **Creator + studio.** Sliders, character card gate, posing, camera,
   scene save.
5. **Open world + quest/skill/crafting.** Connect town and wilds, add
   quests-as-flags, skills-by-doing, recipes at places.
6. **Free-play dials.** Consequence, damage, need-drain, and day-length
   settings, so the same world plays as a hard simulation or as free
   creative play.
7. **GRE/teardown questions, one at a time, patterns only.** Only after
   steps 1–6 work, and only with a fresh named decision for any specific
   source.

## What this map deliberately does not do

- It does not name, copy, or rebuild any specific commercial game's
  quest, move, character, map, line, or system in detail.
- It does not claim any Lyra object, Skyrim file, or teardown file that
  was not actually read. Lyra objects actually listed are in
  `lyra-objects-inventory.md`; Skyrim and teardown files are patterns
  only, listed as such above.
- It does not promise a phone Unreal build, a Blender run, or a live
  browser test — those need a machine this VM is not, and are listed
  as still to do in earlier Lyra reports.
- It does not push anything to GitHub. The parent pushes, to the
  private repo only, with no model files in it.
