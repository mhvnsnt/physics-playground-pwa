# How games start — and how Physique Lab should start

Plain answer first: **Lyra does not start with a character you pick and then play.
It starts with a menu, then a mode, then a wait while the mode loads, and only
then does a character appear in the world, holding a weapon.** Our game keeps
that loading rule, but flips the order Jay asked for: pick a girl first, watch
her live on the menu, then tap Play and walk straight into a small tutorial
sandbox with her — no shooter match, no waiting for other players, no story
you have to sit through first.

This is research + patterns + own-code rebuild. No commercial game file, code,
art, decryption, extraction, or leaked/ROM material was used. Lyra is the
Unreal lane only (mhvnsnt/Lyra, UE-Only licence); nothing from Lyra Content
goes into the phone app. Where a detail below is a pattern rather than a
verified in-game measurement, it says so.

## 1. Lyra — step by step (what happens first)

Lyra is Epic's Unreal sample shooter, not a story game. It has no character
select screen and no campaign in the vanilla sample.

1. **Splash / engine boot.** Engine starts, GameInstance + AssetManager start.
   No gameplay yet.
2. **Initial loading — the core Lyra timing rule.** The level loads, then the
   Experience loads *asynchronously* (Game Feature Plugins load only when
   needed). Gameplay does NOT start at BeginPlay. It starts only when the
   `OnExperienceLoaded` event fires, well after BeginPlay. Players who are
   waiting are only spawned then, by `RestartPlayer()`.
3. **Frontend main menu (Common UI).** Play, Settings/Options, Quit — pushed
   as activatable widgets on a stack, over a frontend level (a menu backdrop,
   not the gameplay map). Back pops the widget. No gameplay starts here.
4. **Mode select.** Pick an Experience: **Expanse** (team deathmatch) or
   **Convolution** (control points). An Experience is Lyra's configurable
   game mode: it sets the default pawn data and the action sets (HUD, parts).
   Picking it does not start play instantly — it queues the async load.
5. **Session / lobby (pattern, EOS cross-play in the sample).** Host or join,
   travel to the match map, Experience loads. First playable moment is gated
   on that load finishing.
6. **FIRST THING after select, in the world.** The spawn manager picks a
   free Player Start (LyraPlayerSpawningManagerComponent, team starts where
   set), spawns **Manny or Quinn** — Lyra's default mannequin characters —
   with the pawn data from the Experience, **already holding a weapon**, in
   third person, HUD on (health, weapon, crosshair pattern). You can move,
   aim, and shoot immediately. There is no "meet your character" scene, no
   maker, no tutorial level in vanilla Lyra — the match IS the first action,
   and the first goal is the mode goal (eliminations in Expanse, points in
   Convolution). End of match: scoreboard/results, then return to frontend.

So Jay's exact question — "once you select a character in Lyra, what's the
first thing that happens?" — has a Lyra-correct answer: **in vanilla Lyra you
don't select a character at all; you select a mode, wait for OnExperienceLoaded,
and then Manny/Quinn spawns with a weapon and the match starts.** Our game
adds the character-select step Lyra lacks (Chimera Phase 1, see section 3).

## 2. How the other researched games start

### Fortnite (pattern, from teardown + public guides)
1. Boot → lobby/main menu (mode card, locker, Play). Your locker character
   idles live in the lobby — this is the live-menu pattern our menu copies.
2. Pick a mode/card, press Ready (ready-gated lobby: nobody loads until the
   party is ready).
3. Matchmaking → Spawn Island (pre-game waiting area, you can move, pick up
   loot that does not carry over, cannot lose health) → 10-second timer →
   Battle Bus → jump → land → first playable goal: loot, survive, last one
   standing. First playable moment is fast, but it is gated on other players
   and the bus, not on you alone.

### The Sims 4 (pattern)
1. Main menu: New Game / Load Game / New Scenario (scenarios sit under New
   Game; a scenario needs a new game, not an existing household).
2. **Create-a-Sim FIRST, before any life.** Make a person: name, body/face
   morph sliders, hair, clothes, voice, walk style, one long-term Aspiration,
   three Traits. A random Sim is offered first; you change it, you never start
   from nothing in practice.
3. Pick a world and a lot (start small: bed, toilet, shower, fridge, stove —
   every room must serve a need or income).
4. Live Mode: clock starts, needs decay (Bladder, Fun, Hunger, Hygiene,
   Energy, Social — own-design starting values in our docs: warn 25, critical
   10). First goal is the Aspiration's first easy step at home, plus keeping
   needs up. No enemy, no timer to beat — the first "win" is a routine that
   works. Tutorial points at things (randomiser, tattoos) but does not lock
   you in a level.

### Skyrim Special Edition (owned on Steam in this project; pattern)
1. Main menu: Continue / New / Load.
2. **New game starts IN a scene, not in a menu.** You wake up, hands bound,
   on a cart to Helgen with three other prisoners. You can look around while
   Ralof talks. This is the tutorial in disguise: look, listen, follow.
3. At Helgen you are prompted to create your character (race, face, name) —
   creation happens *inside* the story, at the execution block.
4. Alduin the dragon attacks mid-execution — the interruption IS the first
   action beat. Escape Helgen Keep (Unbound): follow Hadvar or Ralof, fight
   through the keep, learn move/attack/loot in a closed space.
5. Out of Helgen the world opens completely: first goal is "follow your guide
   to Riverwood", then the world is yours. Time to first free play is long
   (cart + creation + escape), but every minute teaches a control.

### GTA V, story mode (pattern only)
1. No character creation for story mode. **Prologue FIRST, as Michael and
   Trevor in 2004, North Yankton** — a bank robbery that is also the
   tutorial, and it is not skippable in story mode.
2. First actions, in order: move to the door, aim at hostages to move them,
   open the in-game phone and hit Detonate, go into the vault, collect cash,
   switch character when prompted (Trevor shoots the guard holding Michael),
   take cover, shoot police, drive the getaway car following the GPS route.
   Each new control is introduced exactly when you need it, inside the story.
3. Prologue ends → **Franklin and Lamar** starts automatically: pick a car,
   follow Lamar, race, use Franklin's slow-motion driving, lose a wanted
   level, deliver the car. First open-world goal after that: missions from
   the map/phone, free roam between them. GTA Online is different (create a
   character, fly into Los Santos, Lamar tutorial) and is out of scope here.

### Koikatsu Party (pattern only — Maker + Studio tools, no game files used)
1. Launch → **Char Maker first, or Studio.** There is no "story start".
   Maker starts from a full default character, never from nothing: identity →
   face (head, eyes, brows, nose, mouth, ears, skin/makeup, each shape + size
   + position) → hair in separate slots (front/back/side/ahoge, own colour) →
   body (silhouette first, then bust/waist/hip/limbs) → layered outfit
   "coordinates" → personality (1 of 30 archetypes + voice, a behaviour
   preset, not a look slider) → preview from all sides → save as a card
   (numbers + asset IDs, not a blob; the card PNG carries the recipe).
2. Studio: empty viewport + Workspace list → add characters (default pose)
   → pose (preset, then FK joint by joint, then IK by dragging hands/feet,
   gaze as its own control) → face independently of pose → stage + props
   (attach to bone) → lights (key, fill, rim) → cameras (free orbit + saved
   slots) → timeline → save scene / pose / face separately.
3. First playable moment is immediate and creative: you are posing a
   character within minutes, not winning a level. The "goal" is the scene
   you save.

### Other Top Five examples (pattern, short)
- **Genshin Impact / Honkai: Star Rail:** menu character idles live; pick a
  character/team, tap to enter a world/quest; first goal is a story quest
  marker, with a guided path. Live-menu idle is the pattern our menu takes.
- **Street Fighter 6 / Tekken 8:** character select is a live idle + pose
  showcase; first action after select is a fight (or World Tour tutorial
  fight). First goal: win rounds; frame data is the shared language
  (startup / active / recovery, 60 fps, 1 frame = 16.7 ms).
- **Baldur's Gate 3:** character creator is called "the first boss" in
  guides — race, class, background, face — then you wake on the Nautiloid
  (mind-flayer ship) tutorial: move, meet Lae'zel, fight imps, free
  Shadowheart from a pod, reach the bridge, crash on the Sword Coast beach.
  First goal after the crash: find a cure for the tadpole, collect a party.
- **Elden Ring:** character creation first, then Church of Anticipation and
  the Grafted Scion — you are *meant* to die (or win) and wake in the
  Stranded Graveyard. Cave of Knowledge below is the optional tutorial
  (move, attack, dodge, flasks); out of the cave, Limgrave opens, first Sites
  of Grace guide you, Torrent the horse is the first big unlock. First goal
  is deliberately vague: explore, survive, follow the grace light.
- **Cyberpunk 2077:** lifepath + deep face/body/voice maker, then a short
  lifepath prologue that teaches move/shoot/drive before Night City opens.

### What the pattern is, across all of them
Every good start does exactly three things, in this order:
1. **Show, don't tell:** a live character, a place, or a scene is on screen
   before any long text.
2. **One action at a time, inside the thing itself:** move, then poke, then
   camera, then save — each taught by doing it, never by a wall of
   instructions, and never by a level you cannot leave.
3. **A first goal you can finish in minutes:** a pose saved, a room entered,
   a first fight won, a first need met — then the world opens. Lyra is the
   exception that proves it: its first goal is the match itself, because it
   has no maker and no tutorial world.

## 3. OUR start flow — Physique Lab / Chimera Phase 1 (wired in this push)

Boot → Main Menu (live) → Character Select (live minis) → Play → Tutorial
Sandbox → First Sandbox Goal → Free play. No shooter match, no waiting for
other players, no unskippable story.

| Step | Screen | What you see / do | First time vs every time |
|---|---|---|---|
| 0 | Boot | "Physique Lab" + Tap to start. One boot screen only. | Every launch |
| 1 | Main Menu (live) | Your last character idles live in the menu (breath, blink, gaze, sway; REAL / RETARGETED / AUTHORED clip label shown). Buttons: Play, Character Select, Studio/Maker, Settings, Save/Load. If no model is loaded, a plain "Load a model to see her live" hint — no fake figure, no purple-ghost placeholder. | Every launch after Boot |
| 2 | Character Select | Favorites first (Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy 2.0, Kasumi, Chun-li Summer). Live minis where a GLB is loaded; portrait fallback only where it is not; "?" + not playable where no file is on disk. Tap a mini to select. | Tap Character Select, or first run |
| 3 | Play → Loading | Short loading step, Lyra rule kept in plain form: the character + profile + physics defaults load first; play does NOT start on a half-loaded model. If a file is missing, that character stays "not playable" and play does not crash. | Every Play tap |
| 4 | Tutorial Sandbox | Small closed space, one character, five tiny steps, each done by doing it: (1) Move — drag to spin her, pinch to zoom; (2) Tap / poke — tap her, she reacts; (3) Jiggle — poke settles with lag, like real soft body (Verlet 60 / 1.4 / -9.8, XPBD 12 / 0.12 / 0.8); (4) Camera — orbit / follow / face-closeup; (5) Save pose — save this pose with a name. Each step ticks off as you do it. Skip is always offered; skipping never blocks free play. | First Play per character; re-runnable from Demos |
| 5 | First Sandbox Goal | Complete all five tutorial steps (or press "I already know this" once) → "First sandbox goal complete" + the pose is saved. That is the first win. | Once per character |
| 6 | Free play | Models tab + Lab picker: any lab, any saved pose/scene, Studio/Maker, life-sim, fight (sample frame data only), collection. Pause restores the exact lab / character / pose / camera. | After Step 5, or after Skip |

Why this order, in one line: Lyra gives us the loading rule and the
menu-stack; Fortnite gives us the live lobby character and ready-gate;
Sims gives us maker-before-life and needs as the first routine; Skyrim and
GTA give us "teach inside the scene, one control at a time"; Koikatsu gives
us maker → pose → save as the creative loop; Elden Ring gives us "dying /
skipping is allowed, the world stays open". None of their files, code, or
art are in this build.

## 4. What was wired in this push (own code)

- `lab/lab-gamestart.js` — "Game Start" lab, last in Lab.order after All
  Menus. It runs the OUR flow above as a working panel: step navigator
  (Boot → Menu → Select → Loading → Tutorial → Goal → Free play), a live
  idle meter (breath 14–18/min, blink every 3–6 s, gaze — numbers that tick
  while the panel is open, so the menu is never a still picture), and the
  five tutorial steps as real buttons that tick off and save a pose name
  on device (localStorage `physique-lab.gamestart-saves/1`). It claims no
  gesture (onPointerDown returns false) so camera drag/rotate keeps working.
  It does NOT draw a fake character figure: if no model is loaded, it says
  so plainly and points to Models / Load from this device.
- `docs/game-start-flows.md` — this doc.
- `lab/lab.js`, `index.html`, `sw.js` — Lab.order + titles + script tag +
  ASSETS + cache bump (see landing report for the numbers).

## 5. What remains not done (Muse-side, no homework list)

1. Live 3D model *inside* the Game Start panel itself: the panel shows the
   live idle numbers and routes to the main viewer, where a loaded GLB
   actually moves. A 3D viewport embedded in this small panel is not wired
   yet — the main viewer is the live viewport, and the panel says so.
2. Real-phone tap test of the tutorial steps and live-menu idle: headless
   screenshots only in this job; a live tap check is parent-side.
3. Deployed URL: not guessed; read back from the Cloudflare workflow run /
   dashboard by the parent, as in prior jobs.
4. Six favorite model files (Qhala file, Daldri, Conduit, Melanie, Kasumi,
   Chun-li Summer files) are still not on disk — their select rows stay
   "not playable", honestly labelled, until downloaded.
5. No commercial files/code/art, no decryption/extraction, no leaked/ROM
   material, no paid purchases, no CAPTCHA solver/bypass, no public repo
   for model files.
