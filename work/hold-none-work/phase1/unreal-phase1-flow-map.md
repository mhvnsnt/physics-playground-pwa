# Chimera Phase 1 — Unreal flow map on top of the Lyra base

Plain language first: this is a plan and a skeleton, NOT a running
Unreal game. There is no Unreal Editor on this Linux VM (Ubuntu, no
GPU), so no project was opened, compiled, or packaged here. Everything
below marked "Editor step" still needs a Windows / macOS machine, or a
cloud Windows PC, with Unreal Engine 5.8 installed, plus the fresh 5.8
Lyra claim that is still owed by Jay. Do not claim otherwise.

Base used: the already-delivered Lyra inventory in
`../lyra/` — 15 screens S1–S15, Path A (fresh 5.8 Lyra in a new folder,
5.3 copy kept untouched as rollback), skeleton project
`PhysiqueLab.uproject` with EngineAssociation 5.8, and our Game
Features `PL_Core`, `PL_CharacterWheel`, `PL_Lab`, `PL_World`,
`PL_LifeSim`, `PL_Fight`, `PL_Physics`.

Licence boundary, kept exactly: Lyra content is UE-Only Content,
licensed for use only with Unreal Engine-based products. Lyra menus,
UI widgets, assets, and textures stay IN the Unreal Lyra project.
They are never copied into the web PWA. The PWA menus in `pwa/` are
original equivalents built as patterns — same job, different words,
layout, and code.

## Chimera Phase 1 flow, in order (Chimera's own way, not Lyra's shooter-only flow)

```
Boot screen
  → Main menu: Play | Character Select | Studio / Maker | Settings
  → Character Select: live preview, tap / rotate
  → Tutorial sandbox: move, tap / poke, jiggle / physics react, camera, save pose
  → First start / first sandbox goal: pick model, pick animation, test physics, save
  → Free sandbox (the goal's home — later phases add town, fight, world)
```

Lyra's own start flow is different, and that difference IS Phase 1:
Lyra goes boot → front-end menu → Experience (mode) select → a
shooter match (Expanse deathmatch or Convolution control points).
Chimera Phase 1 never sends a first-time player into a deathmatch.
It sends them into a sandbox, with a character they picked, and a
small goal that teaches the controls. Shooter modes stay available
later as options — they are not the first run. See also
`docs/chimera-vs-lyra-divergence.md` for the full keep / diverge list.

## Screen-by-screen: reused, replaced, or new

| Lyra screen | Chimera Phase 1 decision | Why, in plain words |
|---|---|---|
| S1 Loading screen (CommonLoadingScreen) | REUSED, restyled only through our own Game Feature's loading wording | Every game needs a loading cover. Ours says Chimera's own words; the cover job is Lyra's frame, which we are allowed to use inside Unreal. |
| S2 Main menu (front end, L_LyraFrontEnd) | REPLACED in flow, KEPT as frame | The front-end map and menu frame stay, but the menu itself is Chimera's: Play, Character Select, Studio / Maker, Settings. No "pick a shooter match" as the first choice. Play routes tutorial-first, then sandbox — see wiring order below. |
| S3 Experience / mode select | REPLACED for Phase 1 | Phase 1 has one first-run Experience: the Chimera sandbox Experience (see below). The full mode list (lab, town, fight, world) arrives in later phases; it is not the first-run screen. |
| S4 Settings — video | REUSED frame, Chimera options added | Resolution, quality, frame-rate limit stay; phone touch size and camera-shake comfort are added by PL_Core. |
| S5 Settings — audio | REUSED | Master / music / effects volume, captions. No change in Phase 1. |
| S6 Settings — controls / input | REUSED + NEW touch actions | Keyboard / mouse / gamepad bindings stay. New: tap, drag-rotate, pinch-zoom, orbit, poke — added in OUR Game Features only, never by editing Lyra's base mapping contexts. Note: Lyra 5.3 had DefaultTouchInterface = None, so phone touch is new work, not a carry-over. |
| S7 Settings — gameplay / accessibility | REUSED + comfort additions | Captions, camera shake, haptics toggle added by PL_Core. |
| S8 Pause menu | REUSED frame, Chimera entries | Resume, restart, settings, quit to main menu, quit game — same job, with "back to sandbox" as the resume home in Phase 1. |
| S9 Confirm / modal dialog | REUSED | "Are you sure?" for quit, discard pose, reset progress. Same Common UI dialog job. |
| S10 Error / message dialog | REUSED, never faked | Missing model, failed load, or missing feature shows an honest message. A failure is never reported as a success. |
| S11 Credits / legal | REUSED frame, Chimera text | Lyra licence line stays as a fact; Chimera credits and per-model creator licences are added fresh. |
| S12 HUD (UIExtension layout) | REUSED layout, Chimera pieces plugged in | HUD stays a layout with named extension points. Phase 1 plugs in only: character name, animation name, physics on/off, goal progress. No health / ammo / kill feed in the sandbox — those belong to shooter Experiences, not to Phase 1. |
| S13 Scoreboard / results | NOT USED in Phase 1 | A results table returns later for fight / drill results (pattern only). No shooter scoreboard in the first run. |
| S14 Session / lobby browser (EOS / Steam) | NOT USED in Phase 1, kept untouched | Private single-player first. No online lobby is promised. Lyra's online path is left alone until a real online decision is made. |
| S15 Character / hero select | NEW — does not exist in vanilla Lyra | This is PL_CharacterWheel (see below). Lyra's front end only shows Manny / Quinn as demo pawns; it has no pick-a-character screen. Ours is built from scratch. |

Also new in Phase 1, with no Lyra equivalent at all:
boot screen with adults-only 18+ confirm (Chimera's own gate, inside
Unreal as a Common UI activatable widget), tutorial sandbox map /
room, first sandbox goal tracker, and Studio / Maker (character +
pose + physics-strength setup, saved).

## Exact Game Feature / Common UI wiring order

Do these in order, one at a time, smoke-testing each before the next.
This matches Path A Layers 0–3 and GameFeatures.json order 0–3; later
layers (World, LifeSim, Fight, Physics full profiles, phone packaging)
are NOT Phase 1 and are not started here.

### Step 0 — Fresh 5.8 Lyra, no our content yet (Editor step, NOT done here)
1. Jay claims fresh 5.8 Lyra from Fab / Launcher into a NEW folder
   (never over the 5.3 copy). Record sample version + UE patch.
2. Open in UE 5.8 Editor, compile, smoke-test: front end, Settings,
   Expanse, Convolution, pause, quit to front end. Log results.
3. Confirm the exact widget / input-action asset names against the
   S1–S15 inventory — 5.8 may have renamed some. Correct the inventory;
   a rename is a correction, not a failure.

### Step 1 — PL_Core (our frame additions)
- New Game Feature `PL_Core`: Chimera gameplay tags, saved-settings
  defaults (quality, volume, captions, reduce shake, haptics, touch
  size), Chimera loading-screen wording (original text only).
- Common UI: no Lyra base widget edited. PL_Core adds its own settings
  rows through the Game Settings system.
- Editor test: settings open, save, reload, and Lyra's own settings
  still work.

### Step 2 — PL_CharacterWheel (new character select)
- New Game Feature `PL_CharacterWheel`: roster data (Kiriko, Adri,
  Qhala first, then the rest of the approved roster), wheel UI as a
  new Common UI activatable widget pushed on the widget stack, live
  preview via the Pocket Worlds pattern (a small streamed level pocket
  showing the character in the menu, implemented in OUR feature),
  pawn handoff: the chosen character is stored and handed to the
  sandbox Experience when it loads.
- New Enhanced Input actions, in OUR feature only: wheel rotate,
  wheel confirm, camera orbit, camera zoom, tap model, drag rotate
  model. Never edit Lyra's base mapping contexts.
- Missing-model rule: a model that is not imported shows greyed out
  and cannot be picked — it never crashes the game.
- Editor test: wheel opens from the main menu, spins by drag and by
  keys, picks a loaded character, refuses a missing one, and the
  chosen pawn spawns in a test sandbox Experience.

### Step 3 — Chimera first-run Experience + PL_Lab tutorial sandbox (Phase 1 core)
- New Experience asset (in PL_Lab, not in Lyra's base): "Chimera
  First Run". It loads, in order: PL_Core, PL_CharacterWheel,
  PL_Lab. It uses a small sandbox map / room (ours, built in the
  Editor — not Expanse, not the ShooterGym as a game map).
- Common UI wiring order, in sequence — this is the Phase 1 flow:
  1. Boot: CommonLoadingScreen cover → adults-only confirm widget
     (PL_Core). Confirming 18+ pushes the main menu; declining stays
     on boot / quits. This gate is Chimera's own; it is not a Lyra
     screen.
  2. Main menu (our activatable widget, pushed on the Common UI
     stack over the front-end map): buttons Play, Character Select,
     Studio / Maker, Settings. Back / Cancel walks the stack down.
  3. Play routing (in PL_Lab logic, not in Lyra's menu widget):
     if the tutorial is not finished → push the tutorial sandbox;
     if it is finished → load the free sandbox directly.
  4. Character Select: PL_CharacterWheel widget, preview via Pocket
     Worlds, pick → store character → return to the previous screen
     (menu, or tutorial if Play sent the player there first).
  5. Tutorial sandbox: the sandbox Experience with a tutorial
     controller that ticks each step only when the player actually
     does it — move (Enhanced Input Move / drag), tap / poke
     (tap action on the model), jiggle / physics react (poke while
     the physics profile is on, visible bounce-back), camera (orbit
     30°+ total or zoom change), save pose (pose snapshot saved).
     Finish button is disabled until all 5 steps are done.
  6. First sandbox goal: the same sandbox, with a goal tracker
     (PL_Lab) — pick model, pick animation, test physics, save pose.
     Goal progress shows in the HUD extension point. All 4 done →
     "first sandbox goal complete" state is saved, and the player is
     in free sandbox. Studio / Maker (PL_Lab maker panel: character +
     pose + physics strength, save setup) also counts as a saved pose.
  7. Pause / quit: Common UI pause widget → resume, settings, quit
     to main menu, quit game. Quitting to menu reloads the front-end
     Experience; it never drops the player into a shooter match.
- Shooter Game Features (ShooterCore, ShooterMaps, TopDownArena,
  ShooterExplorer, ShooterTests) are NOT loaded by the Phase 1
  Experience. They stay in the project as reference, untouched, so a
  later phase can offer a shooter-style mode as an option — not as
  the first run.
- Editor test, in sequence, on the Editor machine: boot → menu →
  select (spin, pick, refuse missing) → tutorial (all 5 steps tick by
  doing them, Finish unlocks) → sandbox goal (all 4 steps, banner /
  saved state) → pause → quit to menu → quit game. Log each step
  with the Editor log lines, not from memory.

### Step 4 — What Phase 1 deliberately does NOT wire in Unreal
- No town / life-sim, no fight mode, no world explore mode (later
  phases, PL_World / PL_LifeSim / PL_Fight).
- No full per-character physics profiles (PL_Physics full pass is a
  later layer; Phase 1 uses the lab's safe-default physics + a
  visible jiggle response, with a bad profile falling back to safe
  defaults instead of crashing).
- No phone packaging claim (touch interface must be set deliberately
  and tested on a real phone — PC bindings do not transfer alone).
- No Fab claim, no packaged build claim — none was done on this VM.

## PWA mirror of this map

The PWA lane (`pwa/`) follows the same order with original code:
boot view → menu view → select view → tutorial view → sandbox view
(+ maker + settings). It is not a copy of the Unreal widgets; it is
the same flow, rebuilt for the web, so the flow can be tested today
without an Editor. Where the two lanes differ, this file (Unreal) is
the authority for Unreal, and `pwa/README.md` is the authority for
the PWA.

## Status of this map

- PLAN / SKELETON: this file, the skeleton `.uproject`, and Path A.
- NOT DONE (needs Editor machine): fresh 5.8 Lyra claim, Editor open,
  compile, Steps 0–3 tests above, any packaged build, any phone test.
- The PWA lane's code checks are recorded separately in
  `verification-checklist.md` and `test-log.md`. They do not prove
  anything about the Unreal lane.
