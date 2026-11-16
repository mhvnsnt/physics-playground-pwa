# Chimera vs Lyra — where we diverge, and what we keep

Plain language first. This is research and a plan, not a running game.
It is based on the already-delivered Lyra inventory in `../lyra/`
(15 screens S1–S15, Path A, skeleton project with EngineAssociation
5.8), on the standard public shape of the Lyra Starter Game, and on
Jay's standing direction for Chimera / Physique Lab. No Unreal Editor
exists on this Linux VM, so no Lyra project was opened here to check
this against, and no Editor test backs it. Where this file says
"check in Editor", that check is still owed on a Windows / macOS
machine with UE 5.8.

Licence boundary, kept exactly: Lyra content is UE-Only Content,
licensed for use only with Unreal Engine-based products. Lyra menus,
UI, assets, and textures stay IN the Unreal Lyra project. They are
never copied into the web PWA. The PWA is original pattern work.
Nothing in this file copies a Lyra file, a commercial game's files,
or any leaked material — patterns only, in our own words.

## 1. Lyra, 100% — what Lyra actually is

Lyra is Epic's sample game for Unreal Engine. It is not a finished
game you ship; it is a teaching frame that shows how a modern Unreal
game is put together. In one sentence: Lyra is a Halo-style,
team-based, first-person / third-person shooter sample, built to
show off Common UI menus, Game Features, Experiences, and the
Gameplay Ability System.

### 1.1 Boot and menu (Lyra's start)

- Launch → loading screen (CommonLoadingScreen plugin) → front-end
  level `L_LyraFrontEnd`.
- Main menu over a 3D background scene. Background characters are
  shown with "Pocket Worlds": small streamed level pockets that show
  a character in a menu without loading a full map.
- From the menu the player picks an Experience — a small data file
  that says which Game Features, which map, which player pawn, and
  which rules load for that session. Then a loading screen, then
  the match.
- Pause, settings, confirm dialogs, error dialogs, credits, and a
  HUD built from UIExtension points (named slots in the HUD layout
  where each Game Feature plugs in its own pieces) all come from the
  Common UI / CommonGame frame. Common UI "owns" input while menus
  are open: which button is selected, what Confirm / Cancel / Back
  do, how gamepad, keyboard, mouse, and touch move through menus.

### 1.2 Expanse — deathmatch

Expanse is Lyra's headline shooter mode, on the map `L_Expanse`.
In plain words: it is a Halo-style deathmatch / team deathmatch
arena. Players spawn with weapons, run around an arena, shoot each
other, score kills, respawn, and the match ends on score or time.
The loop is: spawn → fight → die → respawn → fight again, faster
each round. The HUD shows health, ammo, weapon, crosshair, score,
and kill feed — the classic shooter HUD. The fun is aiming,
movement, map control, and out-shooting the other team.

### 1.3 Convolution — control points

Convolution is Lyra's second headline mode: a control-point /
territory mode. Teams fight over points on the map, hold them to
score over time, and the team that holds the most, longest, wins.
Same shooter core as Expanse — same weapons, same pawns, same
abilities — but the win condition is territory, not just kills.
The loop is: move to a point → hold it under fire → rotate to the
next point → hold that. It teaches a different shooter skill:
position and team rotation, not just aim.

### 1.4 Manny and Quinn

Manny (male mannequin) and Quinn (female mannequin) are Lyra's demo
characters. They exist to prove the pawn, animation, and ability
systems work. They are not a roster, not characters with stories,
and not a character-select screen — vanilla Lyra has no character
select at all. The front end shows them as demo pawns; the player
does not "pick Manny" from a wheel the way Chimera picks a roster
character. In Chimera they stay as demo / test pawns in Unreal only,
never reskinned and passed off as Chimera characters.

### 1.5 Weapons

Lyra's weapons are the shooter core: hitscan / projectile guns with
magazines, reloads, weapon slots, aim-down-sights, recoil, spread,
and damage. The weapon set, the shooting feel, and the weapon HUD
(ammo count, weapon slot, crosshair) are what make Lyra feel like a
shooter. ShooterCore holds the shared weapon rules, and ShooterMaps
holds the maps those weapons are used on. Weapons are not a side
feature in Lyra — they are the main way the player interacts with
the world.

### 1.6 Abilities

Lyra uses Unreal's Gameplay Ability System (GAS): abilities are
small, data-driven actions a pawn can trigger — sprint, jump,
crouch, dash-style moves, weapon fire, grenade-style throws where a
mode defines one, and the interaction / use action. Each ability has
a cost, a cooldown, and an effect, and the system handles
prediction for online play. In Lyra the ability set serves the
shooter: move fast, shoot, reload, use, survive. It is not a
life-sim ability set (eat, sleep, talk) and not a physics-lab set
(poke, pose, jiggle) — those are Chimera's additions, built in our
own Game Features.

### 1.7 EOS and online

Lyra ships with online paths wired in: Epic Online Services (EOS)
and Steam paths appear in the 5.3 config, with a session / lobby
browser screen (S14), a player list, and ready-up for online modes.
That is the sample showing how a multiplayer shooter finds and
joins a session. It is a big, real system — accounts, sessions,
matchmaking, replication — and it is built for a shooter match, not
for a private single-player sandbox.

### 1.8 Common UI

Common UI is Lyra's menu system, and it is the part of Lyra Chimera
leans on most. Its pieces, in plain words:

- Activatable widgets + widget stack / layers: a screen that can
  open, close, and layer above another screen; Back walks down the
  stack.
- Common buttons with input-action labels: a button that shows
  which key, gamepad button, or touch tap activates it.
- Tab lists, carousels, text, and rich text for settings pages and
  lists.
- Input routing: only the top screen gets a button press when
  several screens are open.
- Common loading screen, game settings widgets (sliders, dropdowns,
  toggles bound to saved settings, with Apply / Reset / Back), and
  subtitle display.

The key idea is the layer stack + input routing. Chimera keeps that
idea — in Unreal through Common UI itself, in the PWA as original
code doing the same job — but Chimera's screens, words, and order
are its own.

### 1.9 Game Features

Lyra's game is split into plug-in folders under
`Plugins/GameFeatures/`, each switchable on or off without rewriting
the base game:

- ShooterCore — shared shooter rules, weapons, pawns, HUD pieces,
  gym map `L_ShooterGym`.
- ShooterMaps — Expanse map `L_Expanse` + Convolution mode map set.
- TopDownArena — top-down arena mode (a camera pattern worth
  studying, not a Chimera mode).
- ShooterExplorer — free-roam / exploration mode (the closest Lyra
  pattern to "walk around and look").
- ShooterTests — automated / device-property test maps, never
  shipped as game content.
- LyraExampleContent — example-only content, reference only.
- Core plugins (not Game Features, but required): CommonGame,
  CommonUser, CommonLoadingScreen, GameSettings, GameSubtitles,
  PocketWorlds, UIExtension, ModularGameplayActors, GameFeatures,
  GameplayMessageRouter, AsyncMixin — the frame, not the game.

Lyra's own guidance, which Chimera follows, is: do not edit the
base Lyra game unless you really must. Put your game in its own
Game Features. That is what keeps a later Lyra upgrade possible,
and it is why Chimera's work lives in `PL_*` features.

## 2. Chimera keeps — what we take from Lyra, unchanged in spirit

Keeping something means using Lyra's frame inside Unreal, under its
UE-Only licence — never copying it into the PWA or another engine.

| Kept | How Chimera uses it |
|---|---|
| The Lyra base itself (fresh 5.8, Path A) | The frame: engine, viewport, local player, settings storage, game instance, asset manager. Chimera is built on top of it, one Game Feature at a time. |
| Common UI: stack, input routing, dialogs, settings widgets, loading screen | The menu machinery. Chimera's screens are new, but they ride the same stack: push a screen, Back walks down, only the top screen takes input. |
| UIExtension HUD layout | The HUD stays a layout with named slots. Chimera plugs different pieces into those slots (character, animation, physics, goal) instead of health / ammo / kill feed in the sandbox. |
| Experiences + Game Features structure | Chimera's first-run Experience loads PL_Core + PL_CharacterWheel + PL_Lab — the same loading idea Lyra uses, with Chimera's own features. Later Experiences add town, fight, world. |
| Enhanced Input (actions + mapping contexts) | Move, look, jump, interact, pause, menu Confirm / Cancel / Back stay. Chimera adds its own actions in its own features (tap, drag-rotate, orbit, zoom, poke, pose, physics pause / reset). |
| Pocket Worlds preview pattern | The menu character preview idea: show a character in a menu without loading a full map. Chimera's character-select preview uses this pattern, implemented in PL_CharacterWheel. |
| Shooter mechanics, in part — see section 4 | Some shooter mechanics survive, but in a different style and play style (section 4). They are not deleted; they are moved out of the core and into an option. |
| Guns, in part — see section 4 | Guns survive as an option (fight / world modes, later phases), not as the first thing a new player meets. |
| Manny / Quinn as test pawns | Demo / test only, Unreal only. Useful for proving the frame works before a real roster model is imported. |
| ShooterCore / ShooterMaps as reference | Kept in the project, untouched, as reference Experiences. A later phase can offer a shooter-style mode as an option. They are not the first run, and their maps are not Chimera's sandbox. |
| Settings, pause, dialogs, credits frame | Same jobs, Chimera's own options and wording added on top. |

## 3. Chimera diverges — where we are deliberately NOT Lyra

This is the core of the research: the points where copying Lyra
would make Chimera the wrong game, and what Chimera does instead.

### 3.1 Core loop: sandbox, not deathmatch

- Lyra's loop: spawn → shoot → die → respawn → shoot again.
  Winning means out-shooting the other team.
- Chimera's loop: pick a character → pose and play with them in a
  sandbox → test how they move and react → save a pose or setup →
  live a day in town, or fight a round, or explore — by choice.
  Winning is not the point of the first run. There is no enemy team
  in the tutorial, no kill feed, no respawn timer. The "win" in
  Phase 1 is finishing the first sandbox goal: pick a model, pick
  an animation, test physics, save a pose.
- Consequence: the HUD, the scoring, the spawn system, and the
  match timer are not core systems for Chimera. They are mode
  systems, used only inside a fight / shooter option later.

### 3.2 Genre: physics sandbox + life-sim, adult M-rated, private

- Lyra is a general-audience shooter sample. Chimera is a private,
  consensual, adults-only, M-rated sandbox. That changes the gate
  (adults-only 18+ confirm on first run), the roster (adult female
  and anthropomorphic adult female characters, thick / curvy
  preferred, with a bare-skin base form for physics purposes, under
  the standing collection rule), the content rules (adults only,
  private / local only, model files never in a public repo), and
  the tone (play, pose, and physics — not kill counts).
- Lyra has no life-sim at all. Chimera adds one: clock + needs
  (hunger, energy, mood, hygiene — in our own words, a Sims-style
  pattern only), dialogue (node-based dialogue pattern), and Smart
  Objects (a chair knows it can be sat on, a bed knows it can be
  slept in — implemented with Unreal Smart Objects in our features,
  not by copying another game's objects).
- Lyra has no physics-lab at all. Chimera's lab is the proving
  ground: model viewer, pose playback from templates, skin / outfit
  switching, jiggle / soft-body / cloth / ragdoll in that order,
  per-character physics profiles, and a safe-default fallback so a
  bad profile never crashes the game or stretches a model into a
  broken shape.

### 3.3 Phone-first tap / rotate, not mouse-and-keyboard shooter controls

- Lyra's controls assume keyboard / mouse or gamepad, and its 5.3
  config had touch set to None. Chimera is a phone app first: the
  player must be able to interact by tap and by rotating on screen,
  like the Prisma 3D interaction pattern — built from public UX
  patterns only, never by copying or reverse-engineering Prisma 3D
  code.
- Concretely: tap a model to poke it, drag to rotate the model or
  orbit the camera, pinch / wheel to zoom, big on-screen buttons
  for pose, animation, physics pause / reset, and save. Virtual
  sticks and a deliberate touch interface are set for the phone
  build; PC bindings do not transfer by themselves. This is new
  work in both lanes, not a Lyra carry-over.
- In the PWA this is already the pattern: drag the stage to rotate,
  short tap to poke, wheel to zoom. In Unreal it is new Enhanced
  Input actions + a touch interface, in our features only.

### 3.4 Character select: a real roster wheel, not demo pawns

- Vanilla Lyra has no character-select screen. Chimera's character
  select is a headline feature, not an afterthought: a wheel
  (drag / arrow keys to spin, tap / Enter to pick, plain list
  fallback for small screens and keyboard-only use), roster order
  Kiriko, Adri, Qhala first, then the rest of the approved roster,
  live preview, and a greyed-out rule — a model that is not loaded
  cannot be picked and never crashes the page or game.
- The radial wheel interaction pattern (hold to open, drag to pick,
  release to confirm) is a common game pattern. Using the pattern
  is fine; copying another game's wheel art, code, names, or
  characters would not be, and is not done here.

### 3.5 Maker / studio: build and save a setup, not just play a match

- Lyra has no maker. Chimera's Studio / Maker lets the player pick
  a character, a pose, and physics strength, and save that setup.
  It is part of Phase 1's main menu (Play, Character Select,
  Studio / Maker, Settings), not a hidden debug tool. Saving a setup
  in the maker also counts as a saved pose toward the first sandbox
  goal.
- Later phases extend the maker toward skins / outfits and physics
  profiles per character. The maker is a creation tool first and a
  game mode second — the opposite priority from Lyra's match-first
  design.

### 3.6 Physics-first, not weapons-first

- In Lyra, the first thing a player learns is shooting. In Chimera
  Phase 1, the first thing a player learns is physics: poke, watch
  the bounce-back, pause physics, reset physics, change the pose,
  save. Weapons, where they appear later, are one interaction type
  among others (pose, poke, talk, sit, fight moves) — not the
  default verb for touching the world.
- Order inside Chimera's physics work, because each step depends on
  the last: static pose holds → jiggle / soft-body on idle + walk →
  cloth on outfits that have cloth → ragdoll on fall → interaction
  physics (tap / push response) last, because it needs the earlier
  steps stable.

### 3.7 Single-player private first, not online matchmaking first

- Lyra's S14 lobby browser, EOS, and Steam paths are built for
  finding strangers and starting a match. Chimera Phase 1 is private
  single-player: no lobby, no ready-up, no online promise. Lyra's
  online path is left untouched in the project until a real online
  decision is made. If online ever comes, it comes as a later,
  deliberate addition — not as the first-run flow.

### 3.8 Content rules: private models, original menus

- Lyra's content is UE-Only; Chimera's roster models keep their own
  creator licences, recorded per model, and model files stay private
  / local only, never in a public repo. For personal, private,
  non-commercial, non-published use, a commercial / redistribution
  licence restriction is reported for information; only a licence
  that forbids personal use itself, or a later plan to publish /
  redistribute, would reintroduce it as a blocker.
- Chimera's PWA menus are original equivalents, not Lyra copies.
  Similarity of job (a main menu, a settings page) is fine;
  similarity of expression (Lyra's exact layout, wording, colours,
  art) would be a bug, and is rewritten fresh where found.

## 4. Guns and shooter mechanics — kept, but in a different style and play style

Jay's direction is clear, and this section records it exactly: we
will still have some guns and mechanics, but in a different style
and a different play style from Lyra's Halo deathmatch. This is not
"no guns" and it is not "Lyra with a new skin". It is a deliberate
re-framing:

- **Different place in the game.** In Lyra, guns are the core loop
  and the first thing a new player meets. In Chimera, guns are an
  option inside later fight / world modes, behind the sandbox first
  run. A new player meets poke, pose, and physics first; guns are
  discovered later, by choice, not forced at boot.
- **Different play style.** Lyra's style is competitive arena
  shooting: fast respawns, kill feed, score, team territory, aim
  duels. Chimera's style for guns is slower, sandbox-first, and
  character-led: a prop / tool in a scene the player built, a fight
  move in a one-round fight-mode pattern (attack / block / dodge,
  with a move list — the NightSkyEngine / SchwarzerblitzEngine
  pattern, re-implemented in our PL_Fight, never copied), or a
  world-exploration interaction — not a ranked deathmatch grind.
  The fight pattern's win condition is a round result and a rematch,
  not a kill-count leaderboard.
- **Different mechanics emphasis.** What Chimera keeps from the
  shooter toolbox, and re-uses in its own way: aiming as a camera
  skill (orbit / zoom / target focus in the sandbox and fight
  camera), timed actions with cooldowns (the GAS pattern: an action
  has a cost, a cooldown, and an effect — reused for fight moves,
  poses, and physics toggles, not only for firing), weapon slots
  as an equipment idea (a character can hold a prop / weapon as
  part of a saved maker setup), and hit response as a physics event
  (a hit makes the model react through the physics profile, with a
  safe fallback, rather than only subtracting a health number).
  What Chimera does NOT carry over as core: magazine / reload
  pressure as the main tension, kill feed, respawn racing, or
  territory scoring as the game's purpose.
- **Different feel.** Lyra's guns feel like Halo: snappy, arena-tuned,
  balanced for fair team fights. Chimera's guns, where they appear,
  should feel like part of a toy box: slower, heavier, more about
  posing, staging a scene, and watching the physics react than
  about winning a duel. If a gun in Chimera starts feeling like the
  only way to play, that is a design bug — the sandbox must stay
  fun with no gun equipped at all.
- **What is NOT decided here.** Exact weapon list, damage numbers,
  and whether any shooter-style mode ever becomes multiplayer are
  later-phase decisions, not Phase 1 decisions. Phase 1 wires no
  gun at all: it wires the sandbox, the maker, and the goal that
  teach the controls a gun mode would later reuse. Claiming a
  Chimera gun is "done" in Phase 1 would be false.

## 5. Start vs start — the two first runs, side by side

| Step | Lyra start | Chimera Phase 1 start |
|---|---|---|
| 1. Boot | Loading screen → front-end level | Boot screen → adults-only 18+ confirm (Chimera's own gate) |
| 2. Menu | Main menu: Play, Settings, Quit — over the front-end scene | Main menu: Play, Character Select, Studio / Maker, Settings — Chimera's own menu |
| 3. Pick | Experience / mode select: pick a shooter mode | Character Select: pick who you play — live preview, tap / rotate, wheel + list |
| 4. Learn | Jump straight into a match and learn by playing (and dying) | Tutorial sandbox: move, tap / poke, jiggle / physics react, camera, save pose — each step ticked only by doing it |
| 5. First goal | Win a match / hold points (Expanse / Convolution) | First sandbox goal: pick a model, pick an animation, test physics, save a pose |
| 6. After | Next match, rematch, or quit to front end | Free sandbox, or maker, or settings — then, in later phases, town, fight, world by choice |

The difference in one line: Lyra asks "can you win a shooter match?"
first. Chimera asks "can you pick a character, play with them, and
save something you made?" first. Everything else in Chimera — town,
fight, world, and yes, guns in their new style — hangs off that
second question, not the first.

## 6. Divergence checklist for later phases (so nobody drifts back to Lyra by accident)

- [ ] A new player never lands in a deathmatch on first run.
- [ ] The sandbox works and is fun with no gun equipped.
- [ ] Character select, maker, and tutorial are main-menu items,
  not debug screens.
- [ ] Phone tap / rotate / zoom works before any shooter mode is
  offered on phone.
- [ ] A missing model greys out and cannot be picked, in both lanes.
- [ ] No Lyra Content, UI, texture, or code appears in the PWA.
- [ ] No commercial game file, binary, code, or asset appears in
  either lane; patterns only, in our own words.
- [ ] No model file goes into a public repo, ever.
- [ ] A gun mode, when it arrives, is labelled as an option, plays
  in Chimera's slower sandbox / fight style, and is tested on its
  own — it never replaces the sandbox as the game's home.
- [ ] Any claim of an Editor build, Fab claim, live browser test,
  or phone test names the machine, the build, and the log — or it
  is not claimed at all.

## Sources used for this research

- `../lyra/lyra-ui-inventory.md` — S1–S15 screens, Common UI pieces,
  input actions, Game Features, Manny / Quinn note, licence boundary.
- `../lyra/lyra-5.8-path-a-plan.md` — Path A, skeleton status, Editor
  steps still owed.
- `../lyra/on-top-wiring-order.md` — Layers 0–8, template-first rule,
  physics order, patterns-only rule for commercial games.
- `../lyra/unreal-skeleton/PhysiqueLab.uproject` + `GameFeatures.json`
  — EngineAssociation 5.8, PL_* feature list and layer order.
- `../lyra/pwa-equivalent-ui/mapping.md` — Lyra screen → PWA pattern
  map, what is pattern vs original.
- Standing direction in this task: Chimera keeps guns and some
  shooter mechanics, in a different style and play style; core is
  sandbox / life-sim / adult M-rated / phone-first tap-rotate /
  character select / maker / studio / physics-first, not Halo
  deathmatch.
- NOT used as a source: any Lyra project opened in an Editor (none
  exists on this VM), any commercial game file, any leaked material.
  Where a Lyra detail above is a standard sample pattern rather than
  a verified 5.8 asset name, it is flagged "check in Editor" in the
  inventory, and that flag stands here too.
