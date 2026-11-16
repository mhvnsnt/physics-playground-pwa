# Games Like This — What to Pull From So Nothing Is Hand-Tooled

**What this answers:** Jay's question, 2026-11-05 ~08:15 — "What games are
like this that we can pull stuff from to build this so we aren't hand
tooling, and apps and softwares?" The "this" is the main-menu / god-mode
design in `~/workspace/main-menu-god-mode/MAIN-MENU-GOD-MODE-DESIGN.md`:
a live world behind the main menu, models living their lives with
auto-rotation, start as omniscient god by default / embodied character /
invisible god (Tomodachi-style) / build-a-bod maker, GTA-style character
swap, plus first-person experience, physics, and VR-style interaction.

**Status:** RESEARCH ONLY. Nothing in this file is built, wired, pushed, or
live. Researched 2026-11-05 from public sources only (official sites, docs,
store pages, open-source repos, public footage descriptions).

**Rules this doc follows (standing):** commercial games are PATTERNS ONLY —
measure how they work and rebuild the behaviour in our own code; no
commercial game code, models, art, audio, logos, or dialogue is copied into
Physique Lab even privately. Open-licensed material is used only with its
licence noted, and the licence is re-checked at pull time. A fact marked
**unverified** was not confirmed by a source the researcher could check —
do not build on it without a follow-up check. Prices are as reported by
secondary sources at search time, not live-verified.

**Jay's framing, kept as his:** Sims, Tomodachi Life, Honey Select, open
world — and Honey Select 2 is mostly animations, NOT fun / physics /
first-person like VR-style stuff, physics, character swapping, and other
high-level things. He suspects he is forgetting another one — candidates are
in "The forgotten one" below; CONFIRMED 2026-11-05 via Grokbot (relayed by Jay): Black & White (with Townsmen VR).

---

## TOP 5 TO PULL FROM (headline)

1. **Stanford Generative Agents + a16z AI Town (Apache-2.0 / MIT)** — the
   ONLY open code in this whole list. The memory-stream / retrieval /
   reflection / hierarchical-planning architecture is the autonomy engine:
   how models get a social life instead of a looping idle clip. Use the
   architecture with cheap rules on-device, not live LLM calls per agent.
2. **Stardew Valley schedule tables** — the most directly implementable
   schedule system: a small time-keyed table per model (date > rain >
   weekday > season > default), hearts-gated variants, shared routines
   (everyone at the Saloon on Friday). Build per-model schedules this way
   first.
3. **Tomodachi Life: Living the Dream** — the invisible-god reference:
   pick-up-and-drop-a-person as the god gesture, Island Builder as the
   world editor, daily MiiNews digest as the "what happened while you were
   away" screen, happiness-gauge level-ups, 15–30 minute daily sessions.
4. **GTA 5 character swap** — hold-button radial wheel + slow-mo + camera
   fly across the map + drop-in mid-activity, off-screen characters keep
   living (hundreds of switch-in vignettes), lock rules (no swap mid-mission
   / wanted / phone call).
5. **Townsmen VR + Black & White hand** — the touch god gestures:
   pick-up-a-person-to-assign-a-job, hand-as-physics-object (grab/throw/
   tickle), and Townsmen's shrink-to-eye-level, which bridges god mode and
   first-person in one gesture with no menu.

Plus the first-person/physics answer, which no single game supplies: the
**grab/flick/throw grammar** from Half-Life: Alyx (gravity gloves) +
Boneworks/Bonelab (full-body physics, weight/momentum) + Garry's Mod
(physics gun) + Blade & Sorcery (momentum damage) — rebuilt as one phone
grammar: tap = touch/poke, drag = grab/move, flick = throw/pull-to-hand,
hold = freeze/pose.

---

## THE FORGOTTEN ONE — CONFIRMED: Black & White (with Townsmen VR)

Jay said he was "probably forgetting" another one. **CONFIRMED 2026-11-05
via Grokbot (relayed by Jay): the one that most rings the bell is Black &
White (with Townsmen VR).** The mechanic: pick someone up, play with them,
then shrink down to their eyes — that is the missing bridge from invisible
god to first-person. Grokbot confirms our top five is right, and Honey
Select still only fills the maker and scene posing.

- **Black & White (Lionhead, 2001) — CONFIRMED, the forgotten one.** The
  god-game candidate. One floating hand does everything (grab/throw/tap/
  gesture-miracles), a Creature raised by reinforcement (pet = reward,
  slap = punish) on BDI AI (beliefs/desires/intentions), miracles cost
  prayer power, alignment shown on the hand itself. Fits omniscient god +
  touch + training a favourite. Patterns only.
- **Townsmen VR (HandyGames, 2018; PS VR2 / PC VR) — the VR companion to
  the confirmed pick.** God-hands: pick-up-to-assign; shrink-to-eye-level,
  which bridges god mode and first-person — the same bridge as Black &
  White's shrink-down, in VR. Patterns only.
- **Second Life (Linden Lab, 2003) — the persistent-world cousin.** An
  open world where residents build avatars and objects in-world, script
  them (LSL), and keep copyright on what they make; a god-mode admin bar
  exists. OpenSimulator is a BSD-licensed clean-room re-implementation of
  the server. Fits "open world like" + building + avatars + god tools.
- **VRChat (2014)** — overlaps the Unreal + mocap + social VE lane
  already pointed at. Avatar embodiment, user-made worlds, lip-sync,
  eye tracking, blinking, gesture-triggered expressions; Udon node-graph
  scripting; OSC external-device input. Patterns only (proprietary SDK).
- **inZOI (Krafton, Early Access 28 Mar 2025, Unreal Engine 5)** —
  overlaps the same Unreal + mocap + social VE lane. Player is a god-like
  "Creator" over a neighbourhood of Zois; 8 needs; switch seamlessly
  between direct character control and god-like editor; real-time facial
  tracking and full-body motion capture. Patterns only (commercial).
- **AI Town / Stanford Generative Agents** — already on the tools list.
  That is how people remember and plan instead of looping the idle we
  already wired: 25 agents with memory, reflection, and day plans threw
  a Valentine's party with no script. Open-licensed (MIT / Apache-2.0) —
  the only pullable code on this list.

**What this confirms for the build:** first-person physics is one grammar
from four — Half-Life: Alyx gravity gloves, Boneworks weight, Garry's Mod
physics gun, Blade & Sorcery — tap to touch, drag to grab, flick to throw
or pull, hold to freeze and pose. **GTA's hold-button wheel and flying
camera are still owed**; we have the in-world Switch bar, not the full
swap. **Stardew's time-keyed schedule table is the most buildable next
system** (one time-keyed table per model: priority date > rain > weekday >
season > default).

---

## HONEY SELECT 2 IS NOT ENOUGH (what it gives vs what it lacks)

**What HS2 gives (verified in sources):** the deepest character maker in
this set — hundreds of sliders (face/bone structure, eyebrow curve, skin
gloss, hip/breast, finger joints, voice, 11 personalities per one source),
Coordinate (body vs wardrobe) system, auto-scaling clothing,
non-destructive edits; character "cards" as PNGs with embedded
slider/coordinate/mod data (shareable, importable); Studio Neo V2 to pose
and direct scenes with props, lighting, free-form camera, tempo/expression/
clothing toggles mid-scene; ~140 positions claimed in one source
(unverified count); BepInEx + Sideloader modding; small collapsible menus
(measured in the HS2 teardown: talk UI max 23 words, dialogue box 60% W ×
13–15% H ≈ 8% of screen, action buttons 14.5% W × 3.9% H top-left, max 5,
largest font 3.6% H, model/world focus ~92% in dialogue).

**What HS2 lacks (Jay's judgement + source-supported limits):** Jay's
judgement is that HS2 is animation-first — mostly animations, not fun,
physics, or first-person. Sources support the structural limits: room-based,
not open world (pick a themed room — chapel, subway, night park — room
changes mood/camera/animations); "no real story, progression, or goals
beyond creating and directing scenes" (source4game); no NPC schedules, no
free-roam world, no god mode. VR first-person is claimed for DX in one
secondary source (PC VR) — **unverified as a core loop**, and not the
flat-screen game.

**Tension, stated plainly:** the tools researcher flags that Jay's "weak
physics / weak first-person" is his assessment, not a source-verified fact —
sources do claim HS2 breast/clothing physics and a free-form camera, and DX
VR first-person in one secondary source. The doc keeps Jay's judgement as
Jay's and does not present it as a measured fact. What is NOT in dispute:
HS2 has no open world, no schedules, no god mode, no progression loop, and
no first-person as its core — those gaps are real, and the games below fill
them.

**Which games fill each gap:**
- Open world + living NPCs → GTA 5, The Witcher 3, Second Life/OpenSim.
- Schedules + needs + autonomy → Sims 4, Stardew Valley, RimWorld, AI Town.
- God mode + touch → Black & White, WorldBox, Townsmen VR, Deisim.
- First-person + physics → Alyx, Boneworks/Bonelab, Garry's Mod, Skyrim,
  Blade & Sorcery, Job Simulator.
- Presence + touch at close range → VR Kanojo, VR Paradise.
- Maker depth (HS2's strength, kept) → Koikatsu Party, Sims Create-a-Sim,
  MPFB + Google GNM Head, VRoid/VRM (reference only).
- Island life-sim (our setting) → Monster Girl Island, Tomodachi Living the
  Dream, Animal Crossing.

---

## GAMES — LIFE-SIM AND GOD GAMES

### The Sims 4 (Maxis / EA, 2014; base game free-to-play per sources)
- **Best system:** 6 needs (Hunger, Energy, Bladder, Hygiene, Social, Fun),
  colour-coded green→red; only Hunger kills, the rest block actions and
  stack negative moodlets; clicking a need offers auto-solve with nearby
  objects. Autonomy: Sims self-serve needs when on (unselected Sims too);
  hierarchy evaluates commodities first, most critical first. Live Mode
  time: Pause / Speed 1/2/3; Switch Sim Space/N; F1 Live, F2 Buy, F3 Build.
  Build/Buy: room/wall/foundation/stairs/roof tools, objects by room or
  function, styled pre-furnished rooms, lot traits (up to 3 per lot).
  Create-a-Sim: direct sculpting — click-drag jaw, waist, cheekbones —
  instead of sliders; weight + muscle sliders; ~100 body/face/detail
  settings per one guide (unverified count); 3 personality traits + 1
  lifelong Aspiration with a bonus trait; walk style, voice (3 tones +
  pitch slider), outfits by occasion.
- **Pull:** patterns only — no open licence found. Pull the numbers-as-design:
  6 needs, 1 lethal, rest mood-gating; autonomy = commodity-first,
  critical-first priority scan; CAS = drag-to-sculpt + 3 traits + 1 aspiration.
- **Feeds:** life-sim needs/schedules (direct template), NPC autonomy,
  character maker (closest model to Jay's build-a-bod maker), menu design
  (F1/F2/F3 mode switch, left-side small panels, needs panel — live world
  stays visible).
- Sources: gameappsplus.com (Sims 4 needs), blog.thesimsresource.com (TSR
  Academy), carls-sims-4-guide.com, playnews.gg (CAS guide),
  tutorialtactic.com (shortcuts).

### Tomodachi Life (3DS, 2013/2014 — Nintendo)
- **Best system:** invisible god, literally — "You're equal parts god and
  surveillance camera… an aquarium filled with people, and you are an
  observer with occasional input." You do NOT control Miis; you watch them
  in apartments, hand out food/gifts, answer when they ask. Apartment
  dollhouse: up to 100 Miis in one block; more Miis unlock shops, café,
  amusement park. Real-time clock — morning market 9am–noon, daily scheduled
  events (barbecues, magic shows). Request icons: black scribbles = basic
  need, orange person = social, green person = play, heart = romance.
  Personality sliders (speed, politeness/directness); voice (robotic TTS,
  lyrics you write can be sung); tap a sleeping Mii to see its dream.
  Emergent relationships: friendships, fights, love, marriage, children.
- **Pull:** patterns only (Nintendo). The invisible-god loop: watch →
  request icon → small intervention (gift/advice/mini-game) → happiness/
  money → unlock. And the no-stats lesson: Miis have no visible stats
  explaining likes — personality is felt, not spreadsheeted.
- **Feeds:** invisible god (core — the single best reference for Jay's
  Tomodachi-style mode), menu design (request icons over apartments; tiny
  interventions, world always visible), NPC autonomy, life-sim (real-time
  daily events + happiness gauge instead of 6 hard needs — lighter than
  Sims, better for phone check-ins).
- Sources: gamesradar.com (review), gameinformer.com, radiosega.net.

### Tomodachi Life: Living the Dream (Switch / Switch 2, released 16 April 2026 — Nintendo)
- **Best system (publicly known):** official page: "Become the caretaker
  of an island full of silliness, drama, love, and other surprises!" Create
  Miis, design the island, watch them come to life. **MiiNews** reports once
  per day + breaking-news updates for big events. Care loop (official): take
  care of a Mii (food/clothes/treasures — they tell you what they like/
  dislike) → happiness gauge maxes → Mii levels up → reward with
  quirks/expressions. Friendships can become best friends, living together,
  fights/grudges, romance. **Island Builder:** terraform, place
  homes/stores/restaurants; facilities unlock as you progress (Wishing
  Fountain: donations → buy stuff → give to Miis → repeat daily). Create
  pets/food/clothing/items; exchange creations via local wireless.
- **New vs 3DS (secondary sources, treat as reported not official):** Miis
  roam a fully customisable island (no longer confined to an apartment
  block); pick a Mii up, move and drop it; up to 8 roommates per house; more
  control over interactions; enhanced Mii creation; 15–30 minute daily
  sessions; shops freeze 24h if you skip the system clock.
- **Conflicting / unverified:** max Miis reported as 100 by one secondary
  source and 70 by another — do not use either number as fact. Personality
  "5 sliders" and "7+ relationship types" and same-gender romance are
  secondary-source claims only. Price $59.99 reported by one review site —
  unverified against Nintendo's store page.
- **Pull:** patterns only (Nintendo). Daily MiiNews digest (perfect for a
  phone "what happened while you were away" screen), happiness-gauge
  level-up, pick-up-and-drop-a-person as the god gesture, Island Builder as
  the menu/world editor.
- **Feeds:** invisible god + god mode (pick-up/drop + Island Builder are the
  two god gestures to copy), menu design (MiiNews = daily digest UI;
  happiness gauge = the one-bar need display), character maker (fast,
  phone-friendly maker benchmark), life-sim (15–30 min daily session —
  the session length Physique Lab's daily loop should target).
- Sources: nintendo.com (store page), videogameschronicle.com, eneba.com,
  techsngames.com (secondary — use with caution).

### Stanford Generative Agents ("Smallville") + a16z AI Town — the ONLY open-code pull in the life-sim slice
- **Best system:** Smallville (Park et al., UIST 2023, Best Paper): 25
  GPT-3.5 agents in a 2D town, each given a one-paragraph identity (job,
  relationships). No script: Isabella Rodriguez decides to throw a
  Valentine's Day party Feb 14, 5–7pm; over 2 days she invites people,
  decorates on the 13th, and **5 agents show up at 5pm sharp** (12 invited).
  Party info spread 4% → 52% of agents; relationship-network density 0.167
  → 0.74. Architecture — observe → retrieve → reflect → plan → act:
  memory stream (every perception/action as timestamped natural-language
  records); retrieval score = recency + importance + relevance; reflection
  when summed importance of recent events crosses **threshold 150** (agents
  reflected ~2–3 times/day); hierarchical planning (day plan → hour/minute
  actions, revised as events happen). Ablation: full architecture TrueSkill
  μ **29.89** vs 21.21 fully ablated, 22.95 crowdworker baseline. AI Town
  (a16z-infra): a TypeScript/Convex re-implementation as a deployable
  starter kit — 2D town, agents live/chat/socialise in real time, React
  front end, local Docker or Fly.io deploy. Explicitly "a platform to fork
  and extend, not a finished game."
- **Pull — OPEN-LICENSED, usable:** Generative Agents repo
  (github.com/joonspk-research/generative_agents) — **Apache-2.0** (confirmed
  via third-party notices + paper summaries; verify the LICENSE file at pull
  time). Port the algorithms: memory stream, recency/importance/relevance
  retrieval, reflection threshold, hierarchical planning. AI Town repo
  (github.com/a16z-infra/ai-town) — **MIT** (confirmed in its README and
  multiple sources). Forkable TypeScript: tick loop, A* movement,
  memory/embeddings cache, Convex backend. Keep its copyright/licence notices.
- **Caveat (paper itself):** the 25-agent run cost "thousands of dollars" in
  tokens and took multi-day runs; LLM overhead is "impractical for
  resource-constrained environments" / real-time mobile. For Physique Lab:
  use the architecture with cheap/local rules + small on-device models, not
  live GPT calls per agent per minute. AI Town needs a Convex account + LLM
  key — not a drop-in phone game.
- **Feeds:** NPC autonomy (highest value — the only researched, measured
  autonomy architecture here), life-sim needs/schedules (day-plan → timed
  actions is the schedule system; reflection is how relationships persist
  between sessions), god mode / invisible god (player watches emergent social
  life and nudges it — exactly Jay's menu vision, with a real engine behind
  it instead of scripted loops).
- Sources: arxiv.org/abs/2304.03442 (paper), github.com/joonspk-research/
  generative_agents, github.com/a16z-infra/ai-town, hysenlabs.com,
  github.com/stevenwang-cy/township (licence cross-check).

### Black & White (Lionhead, 2001) — god-game benchmark
- **Best system:** The Hand of God — no cursor, almost no HUD; one floating
  hand does everything: drag land to pan, grab villagers/trees/rocks, throw,
  tap houses to wake occupants, draw gesture-miracles (spiral, zig-zag) on
  the ground. The hand is a physics object. Hand/temple/Creature visibly
  change with good/evil alignment. The Creature: a giant animal (ape/cow/
  tiger first) raised as avatar/helper, trained by **reinforcement** (pet =
  reward, slap = punish) and leashes (Learning, Compassion, Aggression),
  built on Belief-Desire-Intention (BDI) AI: beliefs (decision-tree
  learning), weighted desires (hunger, fun, compassion — perceptron-like),
  intentions = plans. It grows bigger/fatter, learns miracles, can act
  outside your area of influence. Miracles cost prayer power from
  worshippers (Food, Wood, Water, Heal, Shield, Fireball, Lightning Storm,
  Flock, Teleport); power only inside your area of influence. Angel/devil
  advisors argue good vs evil.
- **Pull:** patterns only (commercial). Hand-as-physics-object
  (grab/throw/tickle/slap), gesture-cast powers, BDI desire-weights as the
  simplified autonomy model (cheaper than LLM agents: desires with weights +
  reward/punish), alignment shown on the god's hand itself.
- **Feeds:** god mode (core — the hand is the god-mode interaction model,
  directly maps to phone touch: tap/drag/pick-up/throw a model or prop), NPC
  autonomy (Creature training = teach-by-example + pet/slap), menu design
  (near-zero HUD; the world IS the UI — supports Jay's "small glass menus,
  world always visible" rule), physics play (hand throws with real physics).
- Sources: vectree.io (paper), diabolicalplots.com, en-academic.com.

### RimWorld (Ludeon, 2018) — story generator
- **Best system:** AI Storyteller — a director with a personality (Randy
  Random chaotic, Cassandra Classic rising tension, Phoebe Chillax relaxed);
  every raid, storm, trader is a "card dealt into your story." No win
  condition; death is permanent. Needs per pawn, each decaying on its own
  curve: Food (starvation → death), Rest (exhaustion → falls asleep on the
  spot), Recreation/Joy (unfulfilled −5 / deprived −10 / starved −20 mood),
  Beauty (environment aesthetics), Comfort (chairs/beds), plus Outdoor and
  others (full list beyond these five unverified). Needs feed mood →
  thoughts → mental breaks (tantrums, etc.). Schedules: per-pawn daily
  timetable (work / recreation / sleep / anything); Work tab = priority 1–4
  per work type, strict ladder. Pawns: traits, backstories, skills,
  relationships, ideologies, wounds/illnesses/addictions; scenario editor.
  Modding: built-in mod support + Steam Workshop; Harmony is the shared
  patch library many mods depend on.
- **Pull:** patterns only (commercial). Mods are per-mod licences — check
  each before reusing. Storyteller-as-difficulty (three named directors),
  needs→mood→break chain with visible "where this settles" markers,
  priority-ladder work tab, schedule grid as a visual (rows = pawns, columns
  = hours).
- **Feeds:** life-sim needs/schedules (richest needs→mood system here;
  Beauty/Comfort are the two needs Sims lacks and Physique Lab's world —
  rooms, lighting, props — can actually serve), NPC autonomy
  (priority-ladder job AI — cheap, deterministic, phone-friendly), god mode
  (storyteller directors = god-mode difficulty/personality settings),
  menu design (Needs tab with settling-markers; Schedule tab grid).
- Sources: store.steampowered.com (RimWorld), rimworldwiki.com (Needs,
  Colonists).

### WorldBox — God Simulator (Maxim Karpenko, 2012; mobile/PC)
- **Best system:** god powers in 6 groups (World Creation, Civilizations,
  Creatures, Nature and Disasters, Destruction Powers, Other Powers). No
  mana/resources — powers are free tools. Paint terrain (ocean, sand, soil,
  forest, mountain), spawn life, trigger lightning/tornado/acid rain/meteor/
  volcano/nuke, Thanos-snap half of all life. Civilisations run themselves:
  humans, orcs, elves, dwarves (+ humanoid animals) found villages →
  kingdoms, build houses/roads, expand, sail to new continents, declare war,
  ally, rebel; kings/leaders form clans; kingdom banners customisable.
  No goal, no win condition — watch or intervene. Time controls to speed up
  years; worlds pass through ages; follow one creature through its whole
  life. Diplomacy powers: Spite, Inspiration, Discord, Friendship, Whisper
  of War. Phone-native: free on Google Play, offline, pixel-art, touch-brush
  tools — the most phone-shaped god game in this list.
- **Pull:** patterns only (commercial). The 6-group power palette as the
  god-mode toolbar; brush/paint terrain; free (no-mana) powers; time-speed
  control; "follow one creature" camera.
- **Feeds:** god mode (core, phone-first — toolbar layout and brush tools
  are the direct model for a phone god-mode UI), menu design (power palette
  grouped by intent — create / life / nature / destroy — small,
  thumb-reachable), NPC autonomy (civilisations as self-running systems the
  god nudges), life-sim (ages/time-speed = how a world visibly lives while
  the menu is open).
- Sources: en.wikipedia.org/wiki/WorldBox, play.google.com (WorldBox).

### The Universim (Crytivo; Unity) — planet god game
- **Best system:** one planet, one species: guide the Nuggets (each a unique
  individual) from Stone Age → modern → intergalactic colonisation. Buildings
  grow dynamically around an "Epicenter" — AI places them, you don't. Organic
  ecosystem: every tree cut, resource mined, animal hunted affects the planet;
  deforestation + pollution raise global temperature; over-hunting/fishing can
  extinct species. Four-season cycle — brutal winters need preparation. God
  powers: 15+ (secondary source) — protect or destroy, launch creatures into
  orbit; disasters: tornadoes, earthquakes. Research: 200+ perks (secondary
  source).
- **Pull:** patterns only (commercial). Ecosystem consequence (actions change
  temperature/species), Epicenter growth (world builds itself around a heart),
  seasons as a schedule driver.
- **Feeds:** god mode (planet-scale powers + ecosystem consequences),
  life-sim needs/schedules (seasons + resource cycles as the world's clock),
  NPC autonomy (Nuggets build by AI around the Epicenter — autonomy at
  settlement scale).
- Sources: yuplay.com, theuniversim.fandom.com, mobygames.com.

### Deisim (Myron Software, 2022) — VR god sim
- **Best system:** tile-by-tile world building in room-scale VR: grab and
  place land tiles with VR controllers (plains, forest, mountain, water,
  snow, desert, volcano); throw spells onto the ground; guide humans Stone
  Age → modern era and beyond. Latest version also supports mouse + keyboard
  (per Steam guide — secondary). Autonomous humans: NPCs move independently;
  villages form where there's water/food/trees/mines (fishing, mining,
  wood-hoarding emerge from terrain, not from player orders). Heretics/UFO
  abductions as maintenance problems; cardinals spread religion; red-stained
  villages attack others. God verbs: create / maintain / destroy — erase a
  tile, tornado/fire/thunderstorm, blessings, faith points. Limitation
  reported by players: lighter on systems than Black & White / WorldBox.
- **Pull:** patterns only (commercial). Tile-placement as a world-building
  gesture; overhead scale (tiny people below a giant god); "terrain causes
  behaviour" — put water down and fishing appears.
- **Feeds:** god mode (overhead, tile-placing god view — closest to a phone
  pinch-zoom god view), NPC autonomy (behaviour emerging from terrain
  placement, not orders), menu design (radial/menu of terrains — a phone
  equivalent is a bottom-sheet terrain picker).
- Sources: steamcommunity.com (guide), store.playstation.com,
  store.steampowered.com (bundle).

### Townsmen VR (HandyGames, 2018; PS VR2 / PC VR)
- **Best system:** god-hands in VR — a giant pair of floating gauntleted
  hands hovering over an island. Pick up a villager and drop him on a tree →
  he becomes a lumberjack; on a pond → fisherman; on ruins → builder. Carry
  workers/resources directly to speed up building. Grab clouds, wave them
  away, combine them into thunderstorms; swish a hand under water to stir
  fish; snatch a hawk from the sky; blow (real breath) to spin a windmill.
  Scale play: grip-and-drag to move, swish to zoom — shrink the island to
  micro size or scale yourself down to eye level with your townspeople and
  walk among them. Town sim underneath: 13-island voiced campaign + sandbox
  mode; 20+ buildings, 20 raw materials, supply chains/economy, jobs/tasks,
  soldiers + catapults vs Black Knights. Advisor "Sir Clunk-a-lot" (who you
  can smack around). Haptics: PS VR2 Sense haptics + headset vibration.
- **Pull:** patterns only (commercial). Pick-up-a-person-to-assign-a-job
  (the single best god gesture for touch), scale-to-eye-level (god ↔
  first-person in one gesture), hand-as-tool for clouds/water/wind.
- **Feeds:** god mode + first-person (core — pick-up-to-assign +
  shrink-to-eye-level is the exact bridge between Jay's omniscient god and
  embodied/first-person modes, one gesture, no menu), menu design (almost no
  menus — the hands ARE the UI; advisor as a floating helper, not a panel),
  physics play (throwing/carrying people and resources with hands).
- Sources: gamingnexus.com, psu.com (review), mobygames.com.

### Stardew Valley (ConcernedApe, 2016)
- **Best system:** schedules as data — each NPC has a schedule file
  (`Content/Characters/schedules/*.xnb`, one per character): a list of time
  → place → behaviour entries, chosen by key: season, day-of-week,
  day-of-month, weather (rain), festival, friendship hearts, marriage status.
  First matching key wins; marriage schedules override everything. Example:
  Leah wakes 10am, sculpts in cottage; 12pm walks to pond/forest/beach; rainy
  spring 4pm → Saloon; Spring 16 → clinic all morning. Friendship (0–2500
  pts, 10 hearts × 250): talk daily, give loved gifts (limited gifts/week;
  birthday ×8), unlock heart events/rewards. Dating at ≥8 hearts (bouquet),
  engagement at 10 (Mermaid's Pendant), marriage 3 days later. Married NPCs
  get new schedules + farm duties. Shared routines make the town feel alive:
  most villagers leave home 8–10am; Friday evenings most adults gather at the
  Stardrop Saloon (noon–midnight); rain redirects everyone indoors; seasons
  shift routines. Blocking an NPC's path: they pause, show a frustration
  bubble, then walk through at high speed.
- **Pull:** patterns only for the game itself (commercial). BUT the schedule
  format is publicly documented on the official modding wiki, and the pattern
  (time-keyed schedule table + priority of keys) is freely rebuildable in our
  own code. Do not copy schedule files or game data. Pull: the schedule-key
  priority table (date > rain > weekday > season > default), the hearts-gated
  schedule variant, the Saloon-Friday anchor event.
- **Feeds:** life-sim needs/schedules (core — the most directly implementable
  schedule system in this whole list, a small table per model, not an LLM),
  NPC autonomy (NPCs follow schedules, walk paths, react to
  weather/season/relationship — models living their lives on the menu screen),
  menu design (friendship hearts as the one-number relationship display;
  daily routine as the reason to check in).
- Sources: stardewvalleywiki.com (Modding: Schedule data), deepwiki.com,
  stardewhub.com.

### Animal Crossing: New Horizons (Nintendo, 2020)
- **Best system:** the real-time clock IS the game — in-game time = system
  clock. Shops open/close, fish/bugs appear/disappear by hour/month,
  villagers wake/sleep, lighting + one hourly music loop per hour. No
  time-skip: a bridge/store/villager takes real days. Resources reset daily.
  Catch-up, not background sim: the town does NOT run while the console is
  off — on load it compares last-played time vs now and applies the
  difference at once (fossils, weeds, mail). Same impression as a living
  world, for the cost of a few seconds at the title screen. Daily loop
  (player routine, ~15–30 min): check mail → talk to all villagers →
  birthdays/errands → 3 fossils → money rock → shop's daily stock + hot item
  → Nook Miles daily achievements → fish/bugs/seasonal events. No win
  condition, no fail state; museum/house/island as long goals. Ordinances
  let you shift shop hours to fit your schedule.
- **Pull:** patterns only (Nintendo). Catch-up-on-load (not a live background
  sim) — the honest, cheap way to make a phone world feel alive between
  sessions; hourly music/lighting as a time signal; daily-reset loop with 3–5
  fixed chores + randomised Nook-Miles-style tasks.
- **Feeds:** life-sim needs/schedules (real-time clock + catch-up is the
  phone-correct design — a phone game can't run a sim in the background all
  day), menu design (daily digest on open — mail + what changed — is the
  first screen Jay's menu should show; hourly lighting/music tells time
  without a clock widget), invisible god (villagers live on their own clock;
  you visit, you don't drive them).
- Sources: cheatcc.com, thecozygamers.dev, minenest.com.

### Dwarf Fortress (Bay 12, 2006; Steam 2022) — deep sim
- **Best system:** no direct control — you design everything; dwarves
  implement it themselves. Fortress mode starts with 7 dwarves; survival ends
  if the last dwarf dies. Needs (measured): drink every ~18 days, eat every
  ~35 days, sleep every ~40 days (wiki, current version). Alcohol-dependent:
  no alcohol → slower work + lower happiness; same booze repeatedly → unhappy
  thought; favourite booze + variety → happy thoughts. Thoughts/stress system:
  every dwarf has a generated personality (likes, dislikes, values, fears,
  preferences, traditions) + emotional needs (acquire objects, good meals,
  relationships, hone skills, enjoy performances). Positive thoughts
  (blue/green) lower stress; negative (red/yellow) raise it. High stress →
  tantrums (overturn furniture, injure others), depression, insanity. Stress
  is invisible until the dwarf starts flashing unhappy and cancelling jobs to
  space out. Environment matters: own bedroom + admired furniture = good
  thoughts; taverns = happy thoughts for idle dwarves; corpses/unburied dead
  → ghosts + negative thoughts; sun exposure after long underground → negative
  thoughts + vomiting. World generation: whole histories generated before play
  (Legends mode) — the fortress inherits a living world.
- **Pull:** patterns only (commercial). Personality facets → emotional needs
  (not just hunger/sleep); thoughts as a log ("drank favourite booze",
  "caught in rain") that explains mood; stress invisible until it bites;
  unburied-dead/ghost-style consequence chains.
- **Feeds:** life-sim needs/schedules (deepest needs model — personality-
  driven emotional needs, not just body meters; the "thoughts log" is the
  debug/readout UI for why a model is unhappy), NPC autonomy (design-the-
  world, dwarves-do-the-work — the purest invisible-god statement), god mode
  (indirect god — you shape conditions, they live in them).
- Sources: dwarffortresswiki.org (Dwarf Fortress Mode, Dorf, Thoughts and
  preferences).

### inZOI (Krafton / inZOI Studio, Early Access 28 Mar 2025, Unreal Engine 5) — highest-priority extra
- **Best system:** player is a god-like "Creator" (intern at AR Company
  managing a neighbourhood of Zois; karma system). 8 needs: hunger, hygiene,
  bathroom, fun, social, energy, sleep, recognition. Character creator ("Zoi
  Creator") with 250+ customisation options (hair, skin, physique, outfits,
  nail art). City Edit mode: reshape city, weather, time of day, lighting at
  any time; switch seamlessly between direct character control and god-like
  editor; camera system to record cinematic shots. Open worlds Dowon
  (Seoul-inspired), Bliss Bay (Santa Monica), Kucingku (Bali, free DLC).
  **Supports real-time facial tracking and full-body motion capture** (per
  Wikipedia) and official mod support (May 2025). UE5 — same engine family
  Jay chose.
- **Pull:** patterns only (commercial). The god↔embodied switch, the 8-need
  set (note: it splits Energy/Sleep and adds Recognition — worth comparing
  with Sims' 6), and the mocap-support precedent.
- **Feeds:** god mode, character maker, first-person/direct control,
  physics/mocap — the closest modern analogue to what Physique Lab is trying
  to be.
- Source: en.wikipedia.org/wiki/InZOI.

### Open-source god sims (MIT, browser-based, 2026) — usable code, small scope
- **The Human Box** (1homsi/thehumanbox, MIT): Rust/WASM civilisation
  sandbox in the browser; tribes invent languages/cultures/wars across 45
  eras; ~160 god tools in 5 categories (life, nature, resources, deadly,
  world); runs entirely on-device, saves locally.
  Source: github.com/1homsi/thehumanbox.
- **Dawnfolk / Ashfolk** (imsvidskiy, MIT code): browser god game, floating
  island, tribes Stone Age → Iron Age, shape land, call rain/fire/lightning;
  sim in a Web Worker, renderer reads frames. Ashfolk note: code MIT, but
  sounds/music in `src/audio/sounds` are rights-reserved (ElevenLabs) — do
  not reuse those. Sources: github.com/imsvidskiy/dawnfolk,
  github.com/imsvidskiy/ashfolk.
- These are the cheapest runnable god-sim code to study — Web Worker sim +
  frame-reading HUD is a pattern Physique Lab's PWA could copy directly.
  Verify each LICENSE file at pull time; both are recent (2026) and small.
- **Feeds:** god mode, menus (Web Worker sim pattern for a PWA).

## GAMES — VR, FIRST-PERSON AND PHYSICS

### VRChat — avatar embodiment, user worlds
- **Best system:** online virtual-world platform (VRChat Inc., Unity engine).
  Users interact in thousands of community-made worlds through user-created
  3D avatars. Avatars mimic head/hand motion, support lip-sync, eye tracking,
  blinking; finger tracking/gesture on Index/Oculus Touch, hand poses can
  trigger linked animations/expressions. Full-body tracking supported for
  legs/torso. Desktop mode is limited — cannot freely move avatar limbs or do
  two-handed interactions. Udon (2020) is a node-graph visual programming
  language for worlds. OSC support added 2022 for external software/devices.
  Avatar cloning via Quick Menu / avatar pedestals in avatar worlds.
- **Pull:** open-licensed: **none verified** — VRChat and its Unity SDK are
  proprietary; SDK licence not confirmed in sources searched. Do not lift SDK
  code. Patterns-only: avatar-as-identity (clone/favourite/pedestal preview),
  lip-sync + blink + gaze as always-on aliveness, gesture→expression triggers,
  Udon-style node graph as the idea for in-world scripting, OSC as the idea
  for external-device input.
- **Feeds:** embodied character; live-world rotation (pedestal/preview = our
  live minis); touch/poke (gesture→expression); menus (Quick Menu = small,
  in-world, barely obstructing — matches the left-glass rule).
- Sources: wiki.vrchat.com, en.wikipedia.org/wiki/VRChat.

### Resonite / Neos VR — user-built worlds, visual scripting
- **Best system:** Resonite (Yellow Dog Man Studios, designer Tomáš
  "Frooxius" Mariančík) is the successor to Neos VR. Users build avatars,
  interactive objects and whole worlds inside the world, in real time,
  collaboratively; almost all content is inspectable/remixable live. ProtoFlux
  is its node-based visual scripting language — gadgets, toys, game mechanics,
  websockets/async flows, external API integrations. Custom locomotion by
  default: fly, noclip, zero-gravity, or build your own. Runs on custom
  FrooxEngine (~500k lines, since ~2015) + Unity only as renderer, via IPC
  layer Renderite. Windows + Linux, SteamVR/OpenVR/Oculus.
- **Pull:** open-licensed: **MIT — only Renderite (IPC interface),
  Unity.Renderer and UnityShaders**, per Resonite Wiki FAQ. Core/FrooxEngine
  is NOT open source. Patterns-only: in-world building/remix, ProtoFlux
  node-graph logic, permission-per-user session control, custom locomotion
  modes.
- **Feeds:** physics/interaction (in-world inspect-and-remix = our Live Dev
  Mode idea); menus (in-world tools, not full-screen); god modes (fly/noclip
  god camera is literally a Resonite default locomotion).
- Sources: wiki.Resonite.com (FAQ), en.wikipedia.org/wiki/Resonite.

### Half-Life: Alyx (Valve, 2020, Source 2, SteamVR)
- **Best system:** Gravity Gloves ("Russells"): point at a distant object,
  flick wrist while holding trigger, it flies to the hand — core loot/puzzle/
  combat interaction. Direct hand grab, manual weapon reload (eject mag,
  insert, rack slide), one-handed guns so the other hand stays free. Multi-Tool
  3D hacking puzzles (rewire circuits behind walls, trip mines, upgrade
  stations). Health/ammo on the left glove; wrist slots / over-shoulder
  backpack for inventory. Physics puzzles, rummaging drawers/cupboards,
  throwing objects to distract the blind monster Jeff, covering mouth to
  suppress cough.
- **Pull:** open-licensed: **none** — Source 2 / Alyx proprietary. Workshop
  tools are usable, not open-licensed. Usable as reference (not pullable code):
  Source 2 tools ship with the game — Hammer level editor (updated with VR
  gameplay tools/components), Material Editor, ModelDoc, AnimGraph, Particle
  Editor, Subrect Editor, Source Filmmaker — plus Steam Workshop distribution
  (tools released 15 May 2020). Study them as a reference for a toolset,
  rebuild equivalents in our own code. Patterns-only: flick-to-retrieve
  (perfect phone analogue: tap-and-flick to pull a prop/model to hand),
  wrist-mounted inventory, diegetic HUD on the body, hand-over-mouth /
  gesture-as-input.
- **Feeds:** first-person; VR-style interaction (grab/throw/flick); physics
  puzzles; touch/poke; menus (wrist/glove HUD, not screen UI).
- Sources: en.wikipedia.org/wiki/Half-Life:_Alyx, store.steampowered.com
  (app 546560), roadtovr.com (modding tools).

### Boneworks & Bonelab (Stress Level Zero, 2019 / Sep 2022)
- **Best system:** Boneworks is entirely physics-based with a **fully
  simulated body**: IK from head+hands, body obstructed by the world,
  analogue-stick locomotion with sprint/jump/crouch (real or controller), no
  teleport default. Every object has size/weight/material — cups one-handed,
  crates/barrels take effort; railings/fences climbable; stack boxes to climb
  a wall instead of finding the key. Damage by mass/momentum; enemies
  punch/trip/headbutt, broken leg inhibits walking. Bonelab keeps Marrow1,
  adds official mod support (Unity SDK), **BodyLog avatar morphing** — larger/
  heavier avatars smash but move slowly, small ones fit tight spaces/leap,
  tiny ones crawl ducts — plus body remapping to match real proportions.
  Force-grab from distance, on-body inventory, slow-motion on tap. July 2025
  update adds Marrow 2 (unverified detail beyond the name).
- **Pull:** open-licensed: **none verified** — Unity + Marrow proprietary.
  Patterns-only: full-body IK presence, weight/momentum damage,
  climb-anything, BodyLog size→ability mapping (direct model for our swap:
  each roster model keeps her own reach/weight/feel), on-body inventory,
  force-grab.
- **Feeds:** physics (the reference implementation for weight/momentum);
  first-person + VR-style interaction; character swap (BodyLog = GTA swap
  with physical consequences); touch/poke (grab/climb, not button-press).
- Sources: en.wikipedia.org/wiki/Boneworks, androidcentral.com (Bonelab
  review).

### Garry's Mod (Facepunch / Valve, 2006, Source + Havok)
- **Best system:** sandbox, no set objectives in base Sandbox mode. Spawn NPCs,
  ragdolls, props from a spawn menu; **Physics Gun**: pick up, rotate, freeze
  any prop/ragdoll, manipulate individual ragdoll limbs; **Tool Gun**:
  weld/rope/constrain props together, change ragdoll facial expressions/poses.
  Lua (GLua, Lua 5.1) scripting — community modes (TTT, Prop Hunt, DarkRP,
  Wiremod) all player-written, distributed via Steam Workshop. 20M+ copies
  sold as of Sep 2021.
- **Pull:** open-licensed: **none** — Source/Havok proprietary; Lua itself is
  MIT but GLua/Source bindings are not open-licensed for reuse here.
  Patterns-only: physics gun (grab/rotate/freeze = our god-mode
  direct-manipulation tool, phone version: tap-drag to grab, pinch to rotate,
  tap to freeze), tool gun (weld/constrain = our prop-attachment system),
  spawn menu (our Toybox/prop spawner), ragdoll limb posing + face posing (our
  pose/expression tools), Lua-style user scripting as the idea for user-made
  modes.
- **Feeds:** physics (the sandbox archetype); god modes (physics gun IS
  omniscient-god manipulation); menus (spawn menu as a small panel over the
  live world); touch/poke (direct grab/pose).
- Sources: en.wikipedia.org/wiki/Garry%27s_Mod, dev.to (GMod/Source/Lua).

### Skyrim Special Edition (Bethesda, Creation Engine + Havok) + Proteus mod
- **Best system:** freely roamable first- or third-person (zoomable
  third-person camera); vanilla grab is Z-key drag of loose objects (plates/
  clutter fly on cell load — Havok settling is a known quirk, mod Hearthsettle
  caps it). **Followers (vanilla):** recruit NPCs (e.g. Lydia on becoming
  Thane), 1 humanoid + 1 animal at a time, command mode (wait/follow/pick
  up/carry), they equip traded gear. **Character switching is NOT vanilla**
  — it is the Proteus mod (Nexus, SE/AE + SEVR): save multiple player
  characters in one world/save, swap in <30 s (mod's claim), summon past
  characters as permanent followers, temporarily control any NPC. Mods also
  add first-person body (Improved Camera / Body In First Person: see own
  body/arms from eye camera), HDT-SMP/CBPC body/hair/cloth physics, HIGGS VR
  grab.
- **Pull:** open-licensed: **none verified** for Skyrim itself or Proteus
  (Proteus licence unverified — do not reuse its code). Patterns-only:
  first/third-person toggle with visible body, follower command + carry,
  Proteus swap flow (save-per-character, swap, ex-characters persist as
  followers — exactly our design rule: no despawn, outgoing character's AI
  takes over), compass strip / three-pool HUD / tabbed menus (already in the
  god-mode design doc §3).
- **Feeds:** first-person (with body — fixes floating-hands); character swap
  (Proteus is the closest existing implementation of GTA swap in a living
  world); physics (Havok clutter grab/throw); menus (compass, favourites,
  journal/map).
- Sources: elderscrolls.fandom.com (Skyrim), nexusmods.com (Proteus 62934,
  Body In First Person 193931).

### VR Kanojo (Illusion; original 2017, remake 31 Jul 2025, SteamVR)
- **Best system:** first-person VR romance sim, "zero-distance": heroine
  Sakura Yuuhi in your room, gaze/words/reactions at nose-tip range, real-time
  full-light lighting + shaders for skin translucency / eye moisture.
  **PC hand tracking (v1.2.0):** put controllers down, finger movements go
  straight in — touch cheek, stroke hair; picking controllers up
  auto-switches back to conventional controls. Verified headsets Quest 2/3S +
  PICO 4 via Steam Link/PICO Connect. **VRM avatar support: drop .vrm files
  in to replace heroine or boyfriend model, no conversion tools; model greets
  you on the title screen.** Outfit customisation; nod/shake to answer; voice
  Japanese only; 8 languages in remake. Already measured in the god-mode
  design doc: 5 words (YES/NO + bubble), 0 dialogue words in-game, focus 100%.
- **Pull:** open-licensed: **none verified** for the game. VRM is an open
  avatar format — its licence/spec terms were **not verified** in the VR
  researcher's pass (the tools researcher reports spec open, MIT per secondary
  summaries — verify at pull time); treat VRM drop-in as a pattern
  (user-supplied avatar files), not as code to lift. Patterns-only:
  zero-distance presence (correct scale + eye contact + gaze reaction at close
  range), bare-hands touch, controller/hand-tracking auto-switch, VRM-style
  user avatar swap on the title screen, voice-led with almost no words on
  screen.
- **Feeds:** first-person presence (the benchmark for "she feels present");
  touch/poke (bare-hand cheek/hair touch = our poke system, phone version:
  tap/drag on the model); menus (5-word, voice-led, model never covered);
  embodied character (VRM swap = build-a-bod on the title screen).
- Sources: store.steampowered.com (app 2954880), en.wikipedia.org/wiki/
  VR_Kanojo, polygon.com (2018). Price $54.99 reported by gg.deals
  (secondary, not live-verified).

### VR Paradise (Totem Entertainment, Steam, Dec 2018) — thin evidence, flag this
- **Best system (secondary listings only):** virtual strip club for VR headset
  owners, Steam Edition AppID 896890. Full head tracking, 360°/spatial audio,
  first-person + third-person view switching, scene-based (13 scenes cited in
  one listing — unverified), outfit/position customisation per scene. Already
  measured in the god-mode design doc: 7 words, 0 dialogue box, buttons 30% W
  × 14–15% H ×2, focus 100% (no UI in 4 of 7 moments). **Steam store page
  itself was age-gated (sign-in wall) on fetch 2026-11-05, so no Steam-page
  fact is verified here.** Price $19.99 reported by SteamDB/AppAgg
  (secondary, not live-verified); 84% positive / 1,341 reviews reported by
  kinkygames.io (secondary).
- **Pull:** patterns-only — big-button minimal choice UI; head-tracking-first
  presence; first/third-person camera switch (useful for our god↔embodied
  toggle). Nothing open-licensed; developer/licence unverified beyond the
  listings above.
- **Feeds:** menus (big-button minimal pattern); first-person presence; camera
  switching.
- Sources: steamdb.info, gamegrin.com, kinkygames.io — all secondary; Steam
  page itself unverified (age gate).

### Second Life & OpenSim — open world, user creation, avatars
- **Best system:** Second Life (Linden Lab, launched 23 Jun 2003): residents
  create avatars, build objects with an in-world 3D tool (simple geometric
  prims), script interactivity with Linden Scripting Language (LSL), import
  sculpted prims/mesh/textures/animations/gestures; users retain copyright for
  content they create (per ToS as reported). In-world "god mode" exists as an
  admin bar/menu. **Server code was never open-sourced** (Linden Lab only
  open-sourced the viewer).
- **Pull:** open-licensed: **Second Life Viewer — GPL v2** (ZDNet, 2007
  release). Copyleft: using viewer code would require sharing source — flag
  before any use, do not silently adopt. **OpenSimulator — BSD Licence**
  (opensimulator.org, full BSD text on site): "open source, and commercially
  friendly to embed in products." C#, runs on Mono/.NET, current release
  0.9.3.0 (8 Nov 2024), still self-described alpha. OpenSim is a clean-room
  re-implementation of the SL server, supports SL messaging protocol, Hypergrid
  teleport between grids, in-world building, custom avatars, LSL-style
  scripting. Patterns-only (from SL itself): prim-based in-world building, LSL
  event scripting, avatar shape sliders, land/permission system, god-mode
  admin tools.
- **Feeds:** live world + user creation (OpenSim is the only fully
  open-licensed world-server in this slice — study its region/avatar/inventory
  model); god modes (SL god bar is a direct precedent); build-a-bod (shape
  sliders); menus (in-world build tools).
- Sources: opensimulator.org (BSD Licence, Download), zdnet.com (SL goes open
  source), webarchive (Wikipedia Second Life).

### Blade & Sorcery (WarpFrog, Unity, full release 17 Jun 2024)
- **Best system:** physics-based melee/magic sandbox. Damage/pierce by
  **momentum**; enemies are ragdolls you can grab/hit; props (pots, chairs)
  fracture under force; hanging lanterns you grab and swing from; telekinesis
  picks up/launches objects at distance; 5 magic types, Sandbox + Crystal
  Hunt modes. Pattern-only (proprietary).
- **Feeds:** physics (momentum damage is the rule our poke/throw/jiggle should
  follow — force in, reaction out), VR-style grab/throw, first-person.
- Sources: en.wikipedia.org/wiki/Blade_%26_Sorcery, uploadvr.com.

### Gorilla Tag (Another Axiom, 2022)
- **Best system:** arm-powered locomotion — **no thumbsticks, no teleport, no
  jump button**: push hands against ground to run, push down to jump, alternate
  hand grips to climb walls/trees, grip button to hold. Legless gorilla
  avatars; hand velocity = movement. Pattern-only (proprietary).
- **Feeds:** locomotion (phone analogue: drag/swipe velocity drives movement,
  not buttons), climbing, touch (hands are the controller). The most
  transferable locomotion idea for a phone: movement from hand motion, not a
  joystick.
- Sources: en.wikipedia.org/wiki/Gorilla_Tag, allvirtualreality.com.

### Job Simulator (Owlchemy Labs, Unity, 2016)
- **Best system:** first-person VR, 1:1 tracked hands, **everything within
  reach is grabbable/stackable/throwable/smashable/eatable**; fixed objects have
  buttons/levers/dials; physics comedy is the game (throw stapler at boss,
  juggle mug). Optimised to 90 fps on PS4 for physics; liquid simulation
  (coffee pours, cools, lightens with sugar) took ~850 hrs per UploadVR
  report. Hand tracking added on Quest May 2024. "Tomato presence": hands
  disappear when holding an object — presence transfers to the held object.
  Pattern-only (proprietary).
- **Feeds:** touch/poke + physics (everyday-object play is exactly our
  Toybox/prop system), first-person, menus (diegetic levers/buttons, no screen
  UI).
- Sources: en.wikipedia.org/wiki/Job_Simulator, blog.playstation.com,
  roadtovr.com.

## GAMES — OPEN WORLD, SWAP AND MAKER

### GTA 5 (Rockstar, 2013) — character swap benchmark
- **Best system:** hold-button character wheel (hold Left Alt + mouse on PC,
  or F5–F8 for a direct jump): wheel appears while slow-mo runs, camera
  flies up ("Google Earth" effect), pans across the map, drops into the other
  character mid-activity. **Off-screen characters keep living** — hundreds of
  "switch-in" vignettes: Michael arguing with his wife, Trevor asleep naked
  in a car, Franklin at a drive-thru. Swap is locked during missions, while
  wanted, and while the phone is open. Camera fly takes ~0.8 s / fade ~0.3 s
  (timings from the god-mode design doc's GTA analysis — measured there).
- **Pull:** patterns only (Rockstar proprietary). Rebuild in our code, phone-
  adapted: tap-hold radial (not D-pad), slow-mo while selecting, camera
  fly-to + drop-in mid-activity, outgoing character's AI takes over (no
  despawn, no freeze, no teleport), lock rules (no swap mid-scene).
- **Feeds:** character swap (core — the only proven swap at this quality),
  NPC autonomy (off-screen characters live on schedules), god mode
  (wheel = the god-mode character picker), menus (radial wheel + slow-mo).
- Sources: gamepur.com (how-to-switch guide); god-mode design doc §3.

### Honey Select 2: Libido DX (Illusion, 2020) — maker benchmark + limits
- **Best system:** see "HS2 is not enough" above for the full picture. Maker:
  hundreds of sliders (face/bone structure, eyebrow curve, skin gloss,
  hip/breast, finger joints, voice, 11 personalities per one source),
  Coordinate (body vs wardrobe) system, auto-scaling clothing,
  non-destructive edits; character cards = PNGs with embedded
  slider/coordinate/mod data; Studio Neo V2 director camera with props,
  lighting, free-form camera, tempo/expression/clothing toggles mid-scene;
  ~140 positions claimed in one source (unverified count); BepInEx +
  Sideloader modding; small collapsible menus (measured: talk UI max 23
  words, dialogue box 60% W × 13–15% H, action buttons 14.5% W × 3.9% H,
  max 5, largest font 3.6% H, model/world focus ~92%).
- **Limits (structural, source-supported):** room-based, not open world;
  "no real story, progression, or goals beyond creating and directing scenes";
  no NPC schedules, no free-roam, no god mode. VR first-person claimed for
  DX in one secondary source — unverified as a core loop.
- **Pull:** patterns only (commercial). Pull: slider-depth maker + card
  format (PNG + embedded data) + Studio director camera + the small-menu
  geometry (already measured in the HS2 teardown and rebuilt as the v2 UI).
- **Feeds:** character maker (core), menus (the measured small-menu standard
  our v2 UI already follows), animation system (as a reference for what a
  clip library looks like — our clips are real mocap, not authored).
- Sources: source4game.com (HS2 overview), HS2-UI-TEARDOWN.md in
  `~/workspace/island-game-design/`.

### Koikatsu Party (Illusion, 2018; Steam 2019, censored)
- **Best system:** maker depth (300+ settings per one source — unverified
  count): free-form sculpting (grab and drag vertices), sliders for every body
  part, face paint, hair, accessories, clothing, voice, expressions. 30+
  personality archetypes driving speech and behaviour (per one source).
  Character cards (PNG + embedded data, same format as HS2). CharaStudio as
  a separate executable for posing/lighting/animation and GIF/video capture.
  1–4 NPCs simultaneously, all user-built; no player avatar in scenes.
- **Limits:** school dating-sim + Studio; no open world, no first-person, no
  living world. Patterns only (commercial).
- **Feeds:** character maker (free-form sculpt + archetype→behaviour is the
  model for our maker: personality drives speech/behaviour, not just looks),
  animation system (CharaStudio as the reference for our Studio tab),
  menus (HS2-measured small-menu language applies here too).
- Sources: repacklab.com (Koikatsu overview), HS2-TEARDOWN-OTHERS.md.

### Monster Girl Island: Prologue (PixelFade Studio; Steam 19 Jun 2019)
- **Best system:** free prologue, fully 3D, ~95% positive / ~17k reviews
  (store figures, not live-verified). Explore an island, talk to monster
  girls, light life-sim loop. Short/thin per reviews; Windows-only; no
  maker/swap/schedules verified; development/abandonment concerns noted in
  reviews.
- **Pull:** patterns only (commercial). The island-roster structure:
  explore → talk → unlock, on an island, with a roster of girls — the
  closest existing match to Physique Lab's setting + roster shape. Do not
  copy any art, dialogue, or characters.
- **Feeds:** life-sim (island loop), menus (explore/talk loop as the daily
  loop), god mode (island setting, not mechanics).
- Sources: steambase.io (MGI info page); god-mode design doc §2.

### The Witcher 3: Wild Hunt (CD Projekt Red, 2015)
- **Best system:** living-world NPC schedules — villagers wake early, work by
  trade, town in the afternoon, home for supper; merchants close after hours,
  taverns late; NPCs shelter from rain; "spots of interest" not rigid paths —
  Novigrad harbour 50 sailors choosing from 200 interaction spots (per
  gamerant). Patterns only (commercial).
- **Pull:** the spot-pool model (NPCs choose from interaction spots instead
  of following rigid paths) + weather/time reactions + trade-based daily
  routines. Cheaper and more alive-looking than fixed paths.
- **Feeds:** NPC autonomy (spot-pool + schedules), life-sim (daily routines
  by trade), god mode (world that lives while you watch).
- Sources: gamerant.com (best open-world RPGs with living worlds).

### Fortnite (Epic Games) — live events + UEFN swap workarounds
- **Best system:** live events — Zero Hour drew 10.5M live in-game players
  (PC Gamer). Creative/UEFN: Class Selector `ChangeClass(player)` swaps a
  player's class (and class-bound appearance) by team/class ID; community
  Skin Changer Verse systems swap an NPC's mesh by calling `Fort.Hide()` on
  the old one and spawning a prop/mesh copy. **No native GTA-style swap
  verified** — only class/skin/prop workarounds.
- **Lobby (Grokbot's reference map, 2026-11-05 — added, not independently
  web-researched in this pass):** the live character on the lobby menu IS the
  same character you play — lobby idle, same model into play, no reload. This
  is the living-lobby pattern: menu and play share one model and one rig, so
  the move from menu to game is a camera move, not a load.
- **Pull:** patterns only (Epic proprietary; UEFN/Verse snippet licences
  unverified). Live-event timing (scheduled world events as the reason to
  check in), class-swap as a workaround pattern.
- **Feeds:** life-sim (live events as scheduled world beats), character swap
  (workarounds only — not a proven swap), god mode (Creative/UEFN is a
  god-mode editor precedent on Unreal).
- Sources: pcgamer.com (live event), gist.github.com/WahlbeckUEFN
  (custom character snippet).

### The Sims 4 — Create-a-Sim (maker detail; see also Sims 4 above)
- **Best system:** direct-manipulation maker — click-drag sculpt (jaw, waist,
  cheekbones), Detail Edit Mode, traits + aspiration + walk styles + voice
  (3 tones + pitch slider), outfits by occasion, genetics (child inherits
  parents' features). Patterns only (EA).
- **Pull:** drag-to-sculpt (not sliders) + Detail Edit Mode + traits/aspiration
  as the maker interaction model. Feeds: character maker.
- Sources: craveu.ai (Sims character maker), playnews.gg (CAS guide).

---

### Cyberpunk 2077 (CD Projekt Red, 2020) — first-person body, HUD at the edges
- **Best system:** first-person body — you see your own arms, torso, legs;
  HUD at the edges (health/stamina, minimap corner, weapon/info at edges)
  so the world stays readable while you are inside it.
- **Pull:** patterns only (commercial). First-person body presence + edge-HUD
  layout (already the v6 HUD direction: HUD at the edges only, world in
  focus).
- **Feeds:** first-person, menus (edge HUD), god mode (HUD minimalism).
- Sources: Grokbot reference map, PR #50 branch
  `docs/conversation-and-reference-log-2026-11-05.md` (relayed by Jay
  2026-11-05 ~08:51) — not independently web-researched in this pass;
  verify at pull time.

### Virt-A-Mate (Meshed VR — systems study only)
- **Best system:** physics sandbox + scene + look-at + grab — adult physics
  interaction as the core toy, not an animation viewer.
- **Pull:** interaction design only — NOT their code or scenes. Look-at,
  grab, and physics-as-play patterns feed our own Jolt / Verlet / XPBD
  rebuild.
- **Feeds:** physics, first-person presence, touch/poke.
- Sources: Grokbot reference map (as above).

### House Party (Eek! Games)
- **Best system:** 3D adult social space — walk up, talk, poke, physics on
  bodies and props; interaction is the game, not a cutscene.
- **Pull:** patterns only (commercial). Walk-up-and-interact flow +
  poke / physics-as-play.
- **Feeds:** touch/poke, physics, life-sim (social space).
- Sources: Grokbot reference map (as above).

### Genshin Impact (HoYoverse) — character screen, live model beside the menus
- **Best system:** character screen with the live model standing beside the
  menus — per-screen idle clips; menus never replace the character; the model
  on screen is the one you play.
- **Pull:** patterns only (commercial). Live-model-beside-menus layout +
  per-screen idle clips (feeds the left glass rail + live model rule).
- **Feeds:** menus, live minis, embodied character.
- Sources: Grokbot reference map (as above).

### Tekken 8 / Street Fighter 6 — living idle on select
- **Best system:** live fighter on the character-select screen — stance idle,
  breath/sway, on the same rig that goes into the fight. Select is never a
  still portrait.
- **Pull:** patterns only (commercial). Select-screen idle = a real clip on
  the real rig (the rule our select already follows: real clips, never purple
  ghosts or CSS silhouettes).
- **Feeds:** menus (select), live minis, embodied character.
- Sources: Grokbot reference map (as above).

### Yakuza / Like a Dragon (Ryu Ga Gotoku Studio / Sega) — city that keeps playing
- **Best system:** a city you walk, plus side activities around a main story
  — open-city fun (karaoke, arcade, substories) as the reason to stay in the
  world.
- **Pull:** patterns only (commercial). Town lots + side activities as the
  daily loop around the island (cafe / house / park / beach / ring / stage).
- **Feeds:** life-sim, god mode (town setting), menus.
- Sources: Grokbot reference map (as above).

### Mass Effect Legendary Edition (BioWare / EA) — creator first, then you ARE them
- **Best system:** deep character creator into a squad fantasy — creator
  first, then you *are* that person.
- **Pull:** patterns only (commercial). Maker-first flow: build the
  character, then start as them (feeds the build-a-bod → start-as-them
  start mode).
- **Feeds:** character maker, embodied character, god mode (start modes).
- Sources: Grokbot reference map (as above).

### Kingdom Come: Deliverance (Warhorse Studios) — third-person open-world presence
- **Best system:** third-person open-world presence — camera follow, world
  density, traversal; a world that feels inhabited without a god camera.
- **Pull:** patterns only (commercial). Follow-camera mode + world density
  as the third-person alternative to the god camera.
- **Feeds:** first-person/third-person camera, god mode (camera modes),
  life-sim.
- Sources: Grokbot reference map (as above).

### WWE / wrestling games — body swap and showmanship
- **Best system:** entrance, swap, crowd-facing presentation — the character
  IS the show; swapping bodies is a presentation beat, not a menu.
- **Pull:** patterns only (commercial). Swap + showcase framing (an
  entrance-style presentation when a new model takes the stage on the menu
  rotation).
- **Feeds:** character swap, menus (rotation presentation), live minis.
- Sources: Grokbot reference map (as above).

## TOOLS, APPS AND SOFTWARE — licence + cost per tool

Free tiers and open material come first (standing rule). Nothing paid is
bought without Jay. Licence re-check at pull time for every item.

| Tool | Licence | Cost | What it does for us |
|---|---|---|---|
| Blender 5.2 LTS | GNU GPL | Free ($0) | Model shaping/rigging/physics/animation; 5.2 adds node-based XPBD physics for cloth/hair, remote asset libraries, Cycles texture cache (up to ~80% VRAM saving claimed). Our primary DCC. |
| Unreal Engine + Lyra | Epic EULA (NOT open source) | Free under $1M gross revenue, 5% royalty after $1M | Jay's engine. Lyra UE 5.0–5.8, 2 modes (Expanse, Convolution), cross-platform/mobile→PC, EOS cross-play, Manny/Quinn mannequins. Shooter-first — life-sim/physics layer is custom on top. |
| Godot Engine | MIT | Free ($0) | Open-licensed engine alternative / reference. Latest stable cited 4.7.2 (Aug 2026). Jolt as default physics version disagrees across sources (4.4 opt-in vs 4.6 default) — verify at pull time. |
| Jolt Physics | MIT | Free ($0) | C++ physics (Horizon Forbidden West, Death Stranding 2); soft bodies (XPBD), strand hair, deterministic sim, WASM port. Our physics engine for the web build. |
| XPBD | Algorithm, no licence (Macklin et al. 2016) | Free | The algorithm behind Jolt soft bodies + Blender 5.2 cloth/hair. Use via Jolt / Blender, not as a product. |
| Wiggle Bones 1.1.2 | GPLv3 (Blender Extensions) | Free ($0) | Springy bones in Blender; bake jiggle to keyframes. Already in our repo (landed). |
| MediaPipe Tasks | Apache 2.0 (code; docs CC BY 4.0) | Free ($0) | Our mocap tracker (pose/face/hands). `.task` weights Apache 2.0 per model cards — re-check before redistribution. |
| OpenCV | Apache 2.0 (4.5.0+); 3-clause BSD (≤4.4.0) | Free ($0) | Video/image processing in the mocap pipeline. Contrib modules may contain non-free/patented algorithms — avoid contrib. |
| ffmpeg | LGPL 2.1+ by default; GPL 2+ if built with `--enable-gpl` | Free ($0) | Video encode/decode. Pick an LGPL build if bundling. |
| yt-dlp | The Unlicense | Free ($0) | Our video downloader. Tool licence ≠ content rights — downloaded content stays Jay's private use only. |
| PySceneDetect | BSD-3-Clause (v0.7.2, Oct 2026) | Free ($0) | Shot/cut detection — every cut = its own motion (Jay's rule). |
| glTF-Transform | MIT | Free ($0) | `gltf-transform optimize` is the one-command phone GLB pipeline. |
| meshopt (gltfpack) | MIT | Free ($0) | Best for animated characters — Draco leaves animation/morphs untouched. |
| Draco (Google) | Apache 2.0 | Free ($0) | Smallest geometry bytes, slower decode, geometry only (no animation/morphs). |
| KTX2 / Basis Universal | Apache 2.0 | Free ($0) | GPU-compressed textures, 4–8× less VRAM. Only KTX2 fixes GPU memory (Draco does not). |
| Mixamo (Adobe) | Royalty-free for personal/commercial/non-profit incl. games/films, with Adobe ID | Free ($0) | Bipedal mocap/animation fallback only. Do NOT resell/share raw files. Only the last character is stored. |
| MetaHuman | Standard UE licence (free under $1M, standard UE terms) | Free under $1M | Characters/animation are Non-Engine Products usable in Unity/Godot/Blender with no UE royalty. >$1M + rendering outside UE needs a UE seat licence; seat price $1,850/seat/yr in one secondary source — unverified. |
| Live Link Face | Free ($0, App Store) | Free ($0) | iPhone 12+ / iOS 16+. Streams ARKit face data to Unreal/Blender. |
| Apple ARKit 52 blendshapes | Apple framework, no separate licence/cost | Free ($0) | Exactly 52 coefficients 0.0–1.0, up to 60 fps, ~1,220-pt face mesh. De-facto interchange standard for our face vocabulary. Needs TrueDepth (iPhone X+). |
| MPFB (MakeHuman for Blender) | Code GPL-3.0-or-later; core assets/base mesh CC0; asset packs mix CC0/CC-BY — check per asset | Free ($0) | Parametric humans in Blender, 13,380-vert fixed topology, 4 rigs or Rigify. Body side of our maker (GNM = head). |
| Google GNM Head | Apache 2.0 | Free ($0) | Parametric statistical head from 3D scans (skin + eyes + teeth + tongue in one space; 17,821-vert topology; identity/expression/pose disentangled; semantic sampler). Repo github.com/google/GNM, created Mar 2026, tech report Jul 2026. 170 head + 80 teeth + 383 expression components per 80.lv (secondary). No brow basis, no skin texture/hair. |
| GNM Studio (Saganaki22) | **Licence unverified** — third-party app, not Google | Free (reported) | Local-first desktop (Tauri/Rust) + web studio combining Google GNM Head v3 + MIT FaceCap 52 avatar + MediaPipe Face Landmarker + Three.js; webcam tracking, record, export animated GLB / Blender, MP4/WebM. Do NOT merge with Google GNM — different thing. |
| FaceCap | **Ambiguity — three different things share the name, do not merge:** (1) FaceCap iPhone app (~$15, unverified); (2) FaceCap Pro/Basic Blender add-ons (Superhive) — AI video→52 ARKit blendshapes, Pro $49, Basic demo free with coupon; (3) FaceCap academic code (diegothomas, 2021) — Kinect-based. Plus the MIT FaceCap 52 avatar (a model used inside GNM Studio). | See per-item | Face capture to ARKit 52. The MIT FaceCap 52 avatar is the only open-licensed piece here. |
| VRoid Studio | Custom pixiv licence, NOT CC0/open | Free ($0) | Character maker app. May NOT build a character-creator app from VRoid meshes/textures without a separate pixiv licence (may be refused). Exported VRM avatars usable per-item licence. Reference only — never VRoid meshes inside our own maker app. |
| VRM format | Spec open, MIT per VIVERSE/Code27 summaries (VR researcher did NOT verify in its pass — verify at pull time) | Free ($0) | Avatar format built on glTF 2.0; VRM 1.0 Sep 2022; licence metadata embedded per file — check per file. |
| Daz Studio | App free (freeware, proprietary, not open) | Free app; figures/outfits mostly paid | Genesis figures/outfits. Game use / 3D-printing needs extra licences (forum advice). Some rigs are Jay's legally owned Daz rigs (private only). |
| Diffeomorphic (DAZ Importer) | FreeBSD licence | Free ($0) | Imports Daz figures into Blender. |
| Rokoko | (not re-verified in this pass — licence/cost owed at pull time) | — | Motion-capture hardware/software suite. Listed in the roster; do not buy without Jay. |
| Kaggle (free GPU) | Free tier, no card | Free ($0) | ~30 GPU hrs/week published quota, P100 or 2×T4, 12 h GPU sessions (9 h TPU per one guide — 9 h vs 12 h session discrepancy across sources; use 12 h GPU / 9 h TPU as the docs-summary figure, re-check at job time), ~20 TPU hrs/week. Already verified as Mars FMMG, T4 x2, torch CUDA True. |
| Google Colab (free GPU) | Free tier, no card | Free ($0); Pro $9.99/mo / Pro+ $49.99/mo per secondary sources — **Colab Pro NOT approved (Jay)** | No published quota, "heavily restricted", T4 typical, max 12 h/session, ~90 min idle disconnect. Second choice after Kaggle. |
| Rokoko / Quaternius | (Quaternius: not re-verified in this pass) | — | Animation/mocap assets. Licence/cost owed at pull time. |
| FDown (fdown.vn) | Third-party downloader service | Free (public link box, no login) | Jay authorised FDown browser use for all struggling videos. Quality labels misstate pixels both ways — always ffprobe-verify. |

### The mocap pipeline (all free/open, in order)
yt-dlp (Unlicense) → ffmpeg (LGPL) → PySceneDetect (BSD-3, cut split) →
MediaPipe Tasks (Apache 2.0) + OpenCV (Apache 2.0) → Mixamo (royalty-free,
bipedal fallback) → Blender 5.2 (GPL) → glTF-Transform + meshopt + KTX2
(MIT/Apache) → phone GLB. Heavy jobs on Kaggle (30 h/wk) first, Colab free
second. No paid GPU, no paid tool, no paid model without Jay.

### GNM ambiguity — do not merge the two referents
(a) **Google GNM Head** — free, Apache 2.0, repo github.com/google/GNM,
Mar 2026, parametric statistical head, 17,821-vert topology, no brow basis,
no skin texture/hair. (b) **GNM Studio (Saganaki22)** — licence unverified,
third-party Tauri/Rust app combining Google GNM Head v3 + MIT FaceCap 52
avatar + MediaPipe Face Landmarker + Three.js. Same name, different things.
The maker face side must not be built until Jay confirms which GNM he meant
and how MPFB+GNM combine (god-mode design doc, open question Q3).

---

## COMPARISON TABLE

| Game / tool | Best system | What we pull | Licence / status | Feeds our systems |
|---|---|---|---|---|
| Generative Agents / AI Town | Agents with memory, reflection, day plans; emergent social life | Architecture: memory stream, recency/importance/relevance retrieval, reflection threshold 150, hierarchical planning | **Apache-2.0 / MIT — open code, usable** | NPC autonomy, life-sim, invisible god |
| Stardew Valley | Schedules as time-keyed data tables; hearts-gated variants | Schedule-key priority (date > rain > weekday > season > default); Saloon-Friday anchor | Patterns only (commercial) | Life-sim schedules, NPC autonomy, menus (hearts) |
| Tomodachi: Living the Dream | Invisible god; pick-up/drop; MiiNews daily digest; happiness level-up | Daily digest UI; pick-up/drop god gesture; Island Builder; 15–30 min sessions | Patterns only (Nintendo) | Invisible god, god mode, menus, maker |
| GTA 5 | Character swap: hold-wheel + slow-mo + fly-to + drop-in mid-activity | Wheel + fly-to + living vignettes + lock rules, phone-adapted | Patterns only (Rockstar) | Character swap, NPC autonomy, god mode |
| Townsmen VR | God-hands: pick-up-to-assign; shrink-to-eye-level | Pick-up-to-assign gesture; scale bridge god↔first-person | Patterns only (commercial) | God mode + first-person, menus, physics |
| Black & White | Hand of God; Creature trained by reinforcement; BDI desires | Hand-as-physics-object; gesture-cast; BDI desire weights; alignment on the hand | Patterns only (commercial) | God mode, NPC autonomy, menus (near-zero HUD) |
| The Sims 4 | 6 needs (1 lethal); autonomy priority scan; drag-sculpt CAS | 6-need set; commodity-first/critical-first autonomy; CAS drag-sculpt + 3 traits + 1 aspiration | Patterns only (EA) | Life-sim, NPC autonomy, maker, menus |
| Tomodachi Life (3DS) | Invisible god; request icons; real-time clock events | Watch → request → small intervention loop; no visible stats | Patterns only (Nintendo) | Invisible god, menus, life-sim |
| RimWorld | AI Storyteller directors; needs→mood→break; priority-ladder work | Storyteller difficulty; needs→mood→break chain; schedule grid | Patterns only (commercial) | Life-sim, NPC autonomy, god mode, menus |
| WorldBox | 6-group power palette; free powers; civilisations run themselves | Power palette toolbar; brush tools; time-speed; follow-one-creature | Patterns only (commercial) | God mode, menus, NPC autonomy, life-sim |
| The Universim | Planet god game; ecosystem consequences; Epicenter growth | Ecosystem consequence; seasons as schedule driver | Patterns only (commercial) | God mode, life-sim |
| Deisim | VR tile-by-tile world building; terrain causes behaviour | Tile placement gesture; overhead god scale | Patterns only (commercial) | God mode, NPC autonomy, menus |
| Animal Crossing: NH | Real-time clock IS the game; catch-up-on-load | Catch-up-on-load (cheap living world); hourly music/lighting; daily loop | Patterns only (Nintendo) | Life-sim, menus (daily digest), invisible god |
| Dwarf Fortress | Personality-driven emotional needs; thoughts log; stress | Thoughts log as mood readout; personality → emotional needs; invisible stress | Patterns only (commercial) | Life-sim, NPC autonomy, invisible god |
| inZOI | UE5 god-Creator; 8 needs; god↔direct-control switch; mocap support | God↔embodied switch; 8-need set; Zoi Creator depth | Patterns only (commercial) | God mode, maker, first-person, mocap |
| The Human Box / Dawnfolk / Ashfolk | Browser god sims, on-device | Web Worker sim + frame-reading HUD pattern | **MIT code — usable** (Ashfolk audio rights-reserved, do not reuse) | God mode, menus (PWA sim pattern) |
| VRChat | Avatar embodiment; lip-sync/blink/gaze always-on; Udon node graph | Avatar-as-identity; gesture→expression; Quick Menu | Patterns only; **no open licence verified** | Embodied character, live minis, menus |
| Resonite / Neos | In-world building/remix; ProtoFlux node scripting; fly/noclip god camera | In-world inspect/remix; node-graph logic idea | **MIT — Renderite/Unity.Renderer/UnityShaders only**; core NOT open | Physics/interaction, menus, god modes |
| Half-Life: Alyx | Gravity Gloves flick-to-retrieve; wrist inventory; diegetic HUD | Flick-to-retrieve (phone: tap-and-flick); wrist HUD; gesture-as-input | Patterns only; Source 2 tools reference only | First-person, VR interaction, physics, menus |
| Boneworks / Bonelab | Full-body physics; weight/momentum; BodyLog size→ability | BodyLog swap (size→ability); climb-anything; force-grab | Patterns only; **no open licence verified** | Physics, first-person, character swap |
| Garry's Mod | Physics gun; tool gun; spawn menu; ragdoll posing | Grab/rotate/freeze god tool; weld/constrain props; spawn menu | Patterns only; **none open** | Physics, god modes, menus, touch/poke |
| Skyrim (+Proteus) | First/third-person with body; followers; Proteus swap | Proteus swap flow (save-per-character, ex-characters persist as followers) | Patterns only; **Proteus licence unverified** | First-person, character swap, physics, menus |
| VR Kanojo | Zero-distance presence; bare-hands touch; VRM avatar swap | Bare-hand touch; voice-led 5-word UI; VRM drop-in pattern | Patterns only; **VRM licence not verified in VR pass** (MIT per secondary summaries — verify at pull time) | First-person presence, touch/poke, menus, embodied character |
| VR Paradise | Big-button minimal UI; first/third-person switch | Big-button choice pattern; camera switch | Patterns only; **Steam page age-gated, facts secondary** | Menus, first-person presence |
| Second Life / OpenSim | Open world + user creation + avatars + god bar | OpenSim region/avatar/inventory model; prim building; LSL scripting idea | **OpenSim BSD — usable**; SL Viewer GPL v2 (copyleft — flag before use) | Live world, god modes, maker |
| Blade & Sorcery | Momentum damage; ragdoll grab; telekinesis | Momentum = damage rule; grab/throw physics | Patterns only (commercial) | Physics, first-person |
| Gorilla Tag | Arm-powered locomotion (no joystick, no teleport) | Hand-velocity movement; climbing | Patterns only (commercial) | Locomotion, touch |
| Job Simulator | Everything grabbable; tomato presence; diegetic levers | Everyday-object play; presence transfers to held object | Patterns only (commercial) | Touch/poke, physics, first-person |
| Honey Select 2 | Deepest maker; character cards; Studio director; small menus | Slider-depth maker; card format; small-menu geometry (already rebuilt as v2 UI) | Patterns only (commercial) | Maker, menus, animation reference |
| Koikatsu Party | Free-form sculpt maker; 30+ archetypes; CharaStudio | Drag-sculpt + archetype→behaviour; Studio tab model | Patterns only (commercial) | Maker, animation, menus |
| Monster Girl Island | Island explore/talk loop; roster of girls | Island-roster structure (explore → talk → unlock) | Patterns only (commercial) | Life-sim, menus, god mode (setting) |
| The Witcher 3 | Living-world NPC schedules; spot pools; weather reactions | Spot-pool model; trade-based routines | Patterns only (commercial) | NPC autonomy, life-sim, god mode |
| Fortnite | Live events (10.5M live); UEFN class/skin swap workarounds | Live-event timing; class-swap workaround pattern | Patterns only; **UEFN/Verse licences unverified** | Life-sim (events), swap (workarounds), god mode (editor) |
| Sims 4 CAS | Direct-manipulation maker; traits + aspiration + walk style | Drag-sculpt; Detail Edit Mode; traits/aspiration | Patterns only (EA) | Maker |
| Cyberpunk 2077 | First-person body; HUD at the edges | First-person body presence; edge-HUD layout | Patterns only (commercial) | First-person, menus, god mode |
| Virt-A-Mate | Physics sandbox + scene + look-at + grab | Interaction design only (no code/scenes) | Patterns only; systems study only | Physics, first-person, touch/poke |
| House Party | 3D adult social space; walk-up talk/poke; physics on bodies/props | Walk-up-and-interact flow; poke/physics-as-play | Patterns only (commercial) | Touch/poke, physics, life-sim |
| Genshin Impact | Character screen: live model beside menus; per-screen idle clips | Live-model-beside-menus; per-screen idle clips | Patterns only (commercial) | Menus, live minis, embodied character |
| Tekken 8 / Street Fighter 6 | Living idle on select (stance, breath/sway, same rig into play) | Select idle = real clip on the real rig | Patterns only (commercial) | Menus (select), live minis, embodied character |
| Yakuza / Like a Dragon | Walkable city + side activities around a main story | Town lots + side activities as the daily loop | Patterns only (commercial) | Life-sim, god mode (town), menus |
| Mass Effect Legendary Edition | Deep creator into a squad fantasy — creator first, then you ARE them | Maker-first flow: build, then start as them | Patterns only (commercial) | Maker, embodied character, god mode |
| Kingdom Come: Deliverance | Third-person open-world presence; camera follow; world density | Follow-camera mode; world density | Patterns only (commercial) | Camera modes, god mode, life-sim |
| WWE / wrestling games | Entrance, swap, crowd-facing presentation | Swap + showcase framing for menu rotation | Patterns only (commercial) | Character swap, menus, live minis |

---

## PRIORITY PULL ORDER (what to wire first)

1. **AI Town / Generative Agents (MIT / Apache-2.0)** — the only open code;
   the autonomy engine. Start here: memory stream + retrieval + reflection +
   day-plan architecture, with cheap rules on-device.
2. **Stardew schedule tables** — the first schedule system: one time-keyed
   table per model, hearts-gated variants, a shared anchor event.
3. **Tomodachi Living the Dream** — invisible god + MiiNews digest + pick-up/
   drop gesture + 15–30 min daily session shape.
4. **GTA 5 swap** — hold-wheel + slow-mo + fly-to + living vignettes.
5. **Townsmen VR / Black & White hand** — touch god gestures; shrink-to-eye-
   level bridges god ↔ first-person.
6. **Grab/flick/throw grammar** (Alyx + Boneworks + GMod + Blade & Sorcery)
   — one phone grammar: tap = touch/poke, drag = grab/move, flick = throw/
   pull-to-hand, hold = freeze/pose.
7. **Maker stack** — MPFB (body, CC0/GPL) + Google GNM Head (head,
   Apache 2.0) + Sims CAS drag-sculpt + HS2/Koikatsu slider depth. VRoid/VRM
   as reference only — never VRoid meshes inside our own maker app.
8. **Physics stack** — Jolt (MIT) + XPBD + Wiggle Bones (GPLv3) + Blender 5.2
   (GPL); ARKit 52 as the single face vocabulary across MediaPipe / Live Link
   Face / FaceCap.
9. **OpenSim (BSD) + Human Box / Dawnfolk (MIT)** — study the world-server
   and PWA sim patterns when the live world needs a server model.
10. **WorldBox power palette + Animal Crossing catch-up-on-load** — the god
    toolbar layout and the cheap phone-correct living-world trick.

## GAPS / UNVERIFIED — do not build on these without a follow-up check
- HS2/Koikatsu "weak physics / weak first-person" — Jay's assessment;
  sources claim HS2 breast/clothing physics and a free-form camera, and DX VR
  first-person in one secondary source. Tension flagged, not resolved.
- Fortnite native GTA-style swap — not found; only class/skin/prop
  workarounds verified.
- Monster Girl Island first/third-person — one low-quality source only.
- FaceCap iPhone price (~$15), MetaHuman seat price (~$1,850/yr), Colab
  Pro/Pro+ prices — secondary sources only.
- GNM Studio licence; FaceCap Pro/Basic licence terms beyond price; each VRM
  file's embedded licence (check per file).
- Kaggle 9 h vs 12 h session discrepancy across sources (9 h in one guide,
  12 h in Kaggle docs summary) — use 12 h GPU / 9 h TPU as the docs-summary
  figure, re-check at job time.
- VR Paradise Steam page age-gated on fetch 2026-11-05 — all facts secondary.
- VRChat/Bonelab/Proteus/Alyx Workshop licences unverified; VRM licence
  unverified in the VR pass (MIT per secondary summaries — verify at pull
  time); Jolt-as-default Godot version (4.4 opt-in vs 4.6 default) sources
  disagree; S&box release status unverified.
- The 9 Grokbot-map entries (Cyberpunk 2077, Virt-A-Mate, House Party,
  Genshin Impact, Tekken 8 / Street Fighter 6, Yakuza / Like a Dragon, Mass
  Effect Legendary Edition, Kingdom Come: Deliverance, WWE) come from
  Grokbot's reference map (PR #50 branch
  `docs/conversation-and-reference-log-2026-11-05.md`, relayed by Jay
  2026-11-05 ~08:51) — they were NOT independently web-researched by our
  researchers in this pass. Treat their specifics as unverified until
  checked at pull time. Same for the Fortnite lobby angle added above.
- Tomodachi Living the Dream: max Miis 100 vs 70 conflicting; "5 sliders",
  "7+ relationship types", same-gender romance, $59.99 — secondary only.

## Sources (full)
- Life-sim / god games: gamesradar.com, gameinformer.com, radiosega.net,
  nintendo.com, videogameschronicle.com, eneba.com, techsngames.com,
  arxiv.org/abs/2304.03442, github.com/joonspk-research/generative_agents,
  github.com/a16z-infra/ai-town, hysenlabs.com, github.com/stevenwang-cy/
  township, vectree.io, diabolicalplots.com, en-academic.com,
  store.steampowered.com (RimWorld), rimworldwiki.com,
  en.wikipedia.org/wiki/WorldBox, play.google.com (WorldBox), yuplay.com,
  theuniversim.fandom.com, mobygames.com, steamcommunity.com (Deisim guide),
  store.playstation.com, gamingnexus.com, psu.com, stardewvalleywiki.com
  (Modding: Schedule data), deepwiki.com, stardewhub.com, cheatcc.com,
  thecozygamers.dev, minenest.com, dwarffortresswiki.org,
  en.wikipedia.org/wiki/InZOI, github.com/1homsi/thehumanbox,
  github.com/imsvidskiy/dawnfolk, github.com/imsvidskiy/ashfolk,
  gameappsplus.com, blog.thesimsresource.com, carls-sims-4-guide.com,
  playnews.gg, tutorialtactic.com, github.com/tmhsdigital/
  free-game-dev-assets, github.com/donmccurdy/gltf-transform,
  en.wikipedia.org/wiki/MediaPipe.
- VR / first-person / physics: wiki.vrchat.com, en.wikipedia.org/wiki/VRChat,
  wiki.Resonite.com, en.wikipedia.org/wiki/Resonite,
  en.wikipedia.org/wiki/Half-Life:_Alyx, store.steampowered.com (app 546560),
  roadtovr.com, en.wikipedia.org/wiki/Boneworks, androidcentral.com,
  en.wikipedia.org/wiki/Garry%27s_Mod, dev.to, elderscrolls.fandom.com,
  nexusmods.com (Proteus 62934, Body In First Person 193931),
  store.steampowered.com (app 2954880), en.wikipedia.org/wiki/VR_Kanojo,
  polygon.com, steamdb.info, gamegrin.com, kinkygames.io,
  opensimulator.org, zdnet.com, webarchive (Wikipedia Second Life),
  en.wikipedia.org/wiki/Blade_%26_Sorcery, uploadvr.com,
  en.wikipedia.org/wiki/Gorilla_Tag, allvirtualreality.com,
  en.wikipedia.org/wiki/Job_Simulator, blog.playstation.com.
- Open-world / swap / maker / tools: gamepur.com (GTA switch guide),
  source4game.com (HS2), repacklab.com (Koikatsu), steambase.io (MGI),
  gamerant.com (living worlds), pcgamer.com (Fortnite live event),
  gist.github.com/WahlbeckUEFN, craveu.ai (Sims CAS), github.com/
  tmhsdigital/free-game-dev-assets (VRoid/VRM), daz3d.com forums,
  creativebloq.com (Blender 5.2), unrealengine.com, docs.godotengine.org,
  github.com/jrouwe/JoltPhysics, gittrend.io, clintwang.com (XPBD),
  extensions.blender.org (Wiggle Bones, MPFB), helpx.adobe.com (Mixamo FAQ),
  metahuman.com, apps.apple.com (Live Link Face), arkit.miniface.org,
  github.com/google/GNM, theresanaiforthat.com (GNM Studio), opencv.org,
  ffmpeg.org, en.wikipedia.org/wiki/Yt-dlp, llms.blog (free GPU),
  github.com/Breakthrough/PySceneDetect, wordpress.org/plugins/explorexr
  (Draco/meshopt/Basis licences).
- Related docs in this workspace: `~/workspace/main-menu-god-mode/
  MAIN-MENU-GOD-MODE-DESIGN.md`, `~/workspace/island-game-design/
  HS2-UI-TEARDOWN.md`, `HS2-TEARDOWN-HS2.md`, `HS2-TEARDOWN-OTHERS.md`.

## Research provenance
Three research passes ran 2026-11-05 (life-sim/god games; VR/first-person/
physics; open-world/swap/maker + tools). Their working reports are in
`/tmp/research_lifesim.md`, `/tmp/research_vr.md`, `/tmp/research_tools.md`
(ephemeral — this file is the durable record). Every game/tool above is
traceable to one of those three passes; where the passes disagreed on
verification depth (VRM licence; HS2 physics strength), this file says so
instead of picking a side.
