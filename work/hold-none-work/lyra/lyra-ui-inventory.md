# Lyra UI inventory — plain-language map for Physique Lab

**Status, first and plainly: this is an inventory and a plan, NOT a running game.**
No Unreal Editor exists on this Linux VM (Ubuntu, no GPU), so no `.uproject`
was opened here, no Editor test was run, and no Fab claim was made. Anything
below marked "check in Editor" still needs a Windows or macOS machine, or a
cloud Windows PC, with Unreal Engine 5.8 installed.

**Licence boundary — keep exactly:**
Lyra content is **UE-Only Content, licensed for use only with Unreal
Engine-based products**. So Lyra menus, UI widgets, assets and textures stay
**inside the Unreal Lyra project**. They are **NOT** copied into the web PWA.
The PWA menus in `pwa-equivalent-ui/` are built from scratch, as patterns
only — same *job* (a main menu, a settings screen), different words, layout
and code. No Lyra file, texture, or line of code was copied into them.

**Base used:** `mhvnsnt/Lyra`, UE 5.3, real `Content/`, `EngineAssociation 5.3`,
verified 2026-11-02 from its `.uproject` and `Config/DefaultEngine.ini` /
`DefaultInput.ini` (see `~/workspace/lyra-5.8-upgrade.md` for that earlier check).
Project ID in that 5.3 config: `DDADB8BA44377B304677A6AEE0CA15E6`, project
name `Lyra`. Keep that 5.3 copy untouched as rollback — see Path A plan.

## How Lyra is put together, in simple words

Think of Lyra as three layers:

1. **The engine frame** — the starter code that runs the game: game engine,
   viewport, local player, settings storage, game instance. In the 5.3 config
   these are `LyraGameEngine`, `LyraGameViewportClient`, `LyraAssetManager`,
   `LyraLocalPlayer`, `LyraSettingsLocal`, game instance
   `/Game/B_LyraGameInstance`, default game mode `/Game/B_LyraGameMode`.
2. **Common UI — the menu system.** Common UI "owns" player input while menus
   are open: it decides which button is selected, what Confirm / Cancel / Back
   do, and how a gamepad, keyboard, mouse or touch screen moves through menus.
   Menus are built from "activatable widgets" — screens that can be pushed on
   top of each other in layers (HUD at the bottom, a pause menu above it, a
   settings page above that, a pop-up dialog on top). The HUD is not one
   screen; it is a layout with "extension points" where each game mode plugs
   in its own pieces (health, ammo, score, messages). That plug-in idea is
   called UIExtension.
3. **Game Features — the game modes, in plug-in folders.** Each mode lives
   in its own folder under `Plugins/GameFeatures/` and can be switched on
   or off without rewriting the base game. A mode is picked through an
   "Experience": a small data file that says which Game Features, which map,
   which player pawn and which rules to use for that session. Lyra starts
   in a front-end map, then loads the chosen Experience.

Rule for our work, from Lyra's own guidance: **do not edit the base Lyra
game unless you really must. Put our game in its own Game Features.**
That is what keeps a later Lyra upgrade possible.

## 1. Front end and start-up flow (Unreal lane)

| Step | What the player sees / what happens | Lyra piece (5.3, verified or standard sample pattern) |
|---|---|---|
| 1. Launch | Loading screen, then the front-end level | Map `/Game/System/FrontEnd/Maps/L_LyraFrontEnd`, loading screen from the CommonLoadingScreen plugin |
| 2. Front end | Main menu over a 3D background scene | Front-end map + front-end UI layout; background characters use "Pocket Worlds" (small streamed level pockets, used to show a character in a menu without loading a full map) — check exact widget name in Editor |
| 3. Choose | Play / settings / quit, then pick a mode | Main menu -> Experience selection (see section 2) |
| 4. Load | Loading screen, then the mode's map | Experience system loads the Game Features for that mode, then its map |
| 5. Play | HUD, pause menu on demand | HUD layout + UIExtension points for that Experience |
| 6. End / quit | Results or return to front end, or quit | Front-end Experience reload, or quit flow |

Default maps from the 5.3 config / developer settings (verified names):
front-end `L_LyraFrontEnd`, editor overview `L_DefaultEditorOverview`,
ShooterMaps `L_Expanse`, ShooterCore gym `L_ShooterGym`,
ShooterTests `L_ShooterTest_DeviceProperties`.

## 2. Complete UI screen inventory — Lyra screen -> what it does -> Physique Lab

"Vanilla Lyra" = the sample as Epic ships it, before we add anything.
"Check in Editor" = the screen exists in the standard sample pattern, but
its exact widget asset name must be confirmed on first Editor open, because
asset names differ slightly between Lyra versions. No name below is a
copied asset — names given are the public, standard Lyra names already
recorded in the 5.3 config check.

### A. Screens every player meets

| # | Lyra screen | What it does | Physique Lab mapping |
|---|---|---|---|
| S1 | Loading screen | Covers level / Experience loading; shows progress | PWA: loading view (pattern only). Unreal: keep Lyra's, restyle only through our own Game Feature's loading settings where allowed |
| S2 | Main menu (front end) | Play, Settings, Quit; shows the front-end scene | PWA: `index.html` main-menu view. Unreal: keep Lyra's flow, add our own "Physique Lab" Experience entries — do not rewrite Lyra's menu widget |
| S3 | Experience / mode select | Pick a game mode (an Experience): which rules, map and features load | PWA: mode cards (Lab / Life-sim town / Fight / World). Unreal: new Experiences in our Game Features, one per mode |
| S4 | Settings — video | Resolution, window mode, frame-rate limit, quality presets | PWA: settings view, video section (original code, browser settings only) |
| S5 | Settings — audio | Master / music / effects volume, subtitles on/off | PWA: settings view, audio section |
| S6 | Settings — controls / input | Key, mouse and gamepad bindings; sensitivity; invert look | PWA: settings view, controls section + touch section (new, ours) |
| S7 | Settings — gameplay / accessibility | Subtitles, camera shake, difficulty-style options where the sample offers them | PWA: settings view, comfort section (motion, camera shake, haptics toggle) |
| S8 | Pause menu | Resume, restart, settings, quit to main menu, quit game | PWA: pause overlay on every mode view |
| S9 | Confirm / modal dialog | "Are you sure?" — quit, leave session, apply settings, discard changes | PWA: dialog box component (original) |
| S10 | Error / message dialog | Connection failed, content failed to load, missing feature | PWA: message banner + dialog; Unreal: keep Lyra's, never fake a success |
| S11 | Credits / legal | Sample credits and licence notes | PWA: credits view (our own credits + licence notes, written fresh; Lyra licence line quoted as a fact, not copied as an asset) |
| S12 | HUD (in-game overlay) | Health, ammo/weapon, crosshair, score, kill feed, messages, timers — pieces vary by Experience | PWA: HUD bar per mode (Lab / town / fight). Unreal: keep Lyra HUD layout, plug our pieces in through UIExtension points only |
| S13 | Scoreboard / results | End-of-match scores and stats (shooter modes) | PWA: results view (pattern only). Physique Lab: reuse the *pattern* (a results table) for fight / drill results; not a shooter scoreboard copy |
| S14 | Session / lobby browser (online modes) | Find or host a session, player list, ready-up (EOS / Steam paths in 5.3 config) | PWA: NOT built — private single-player first. Unreal: keep Lyra's online path untouched until a real online decision is made; do not promise multiplayer |
| S15 | Character / hero select | **NOT IN VANILLA LYRA — see section 3.** Lyra's front end shows Manny / Quinn as demo pawns, but it does not ship a character-select screen | **Ours, both lanes.** See section 3 and the PWA wheel |

### B. Common UI widget building blocks (the pieces screens are made of)

These are engine / plugin classes, not pictures to copy. In Unreal they
are used as-is; in the PWA they are re-implemented from scratch in HTML/CSS.

| Common UI piece | Job in plain words | Physique Lab use |
|---|---|---|
| Activatable widget + widget stack / layers | A screen that can be opened, closed, and layered above another screen; back button walks back down the stack | Every PWA view + dialog uses the same stack idea, in original JS (`showView` / dialog stack in `app.js`) |
| Common button (with input-action label) | A button that shows which key / gamepad button / touch tap activates it | PWA buttons show their key hint in text; no Lyra button art copied |
| Common text / rich text, tab list, carousel | Text, tabbed pages, sideways lists | PWA settings tabs, mode carousel on the main menu |
| Common input: action bar / input router | Decides which screen gets a button press when several screens are open | PWA: only the top view / dialog handles keys; background views ignore them (see `app.js`) |
| Common loading screen | Full-screen cover while content loads, with a spinner / progress | PWA loading view |
| UIExtension points | Named slots in the HUD where a Game Feature plugs in its own widget | Unreal only. PWA equivalent: named HUD slots in HTML (`#hud-left`, `#hud-center`, `#hud-right`) that each mode fills — same pattern, original code |
| Game Settings widgets | Sliders, dropdowns, toggles bound to saved settings, with Apply / Reset / Back | PWA settings controls bound to `localStorage` (original) |
| Subtitle display | On-screen spoken lines, from the GameSubtitles plugin | PWA: caption line under the HUD, off by default, toggled in settings |

### C. Input actions (Enhanced Input) — what the player can press

Lyra uses Enhanced Input: small "input action" files (e.g. move, look,
jump) grouped into "mapping contexts" for keyboard/mouse, gamepad and
touch. Exact action asset names vary by Lyra version — **confirm the exact
names in the 5.8 Editor on first open; do not rename them by guessing.**
The table below is the standard Lyra shooter / movement set, plus the
menu set, plus what Physique Lab adds. The 5.3 config already verified:
`DefaultPlayerInputClass = EnhancedPlayerInput`,
`DefaultInputComponentClass = LyraInputComponent`,
`DefaultTouchInterface = None` — touch was *not* set up in 5.3, so the
phone touch setup in section 5 is new work, not a carry-over.

| Group | Actions (standard Lyra pattern) | Physique Lab change |
|---|---|---|
| Move / look | Move (WASD / left stick), Look (mouse / right stick), Jump, Sprint, Crouch | Keep for Unreal fight / world modes. PWA: left virtual stick + drag-to-look |
| Combat (shooter modes) | Fire, Aim, Reload, Weapon slots, Grenade / ability where the mode defines one | Keep ONLY inside shooter Experiences. Physique Lab fight mode reuses the *pattern* (attack / block / dodge) with its own actions — it does not reuse shooter weapon code as a fight system |
| Interact | Interact / Use, Pause | Keep. PWA: big on-screen Interact button + tap-on-model (see wheel / lab touch) |
| Menu / Common UI | Confirm, Cancel / Back, Tab next/previous, Move selection (up/down/left/right), Pause | Keep in Unreal. PWA: keyboard arrows + Enter / Escape, touch taps, same jobs |
| NEW — ours, both lanes | Character-wheel open (hold), wheel rotate, wheel confirm, camera orbit, camera zoom, touch-tap model, touch-drag rotate model, pose / animation play-pause, physics pause / reset | Unreal: new input actions in OUR Game Features only, never by editing Lyra's base mapping contexts. PWA: implemented in `app.js` touch controls |

### D. Game Features inventory (the plug-in folders)

| Game Feature (5.3 `.uproject` plugin list, verified) | What it is | Physique Lab decision |
|---|---|---|
| ShooterCore | Shared shooter rules, weapons, pawns (Manny / Quinn mannequins), HUD pieces, gym map `L_ShooterGym` | Keep as a reference Experience in Unreal only. Do not turn it into the lab or fight mode; those are ours |
| ShooterMaps | Expanse map (`L_Expanse`) + Convolution mode map set | Keep as reference maps in Unreal only |
| TopDownArena | Top-down arena mode | Keep as reference; its camera pattern (top-down) is useful to study, not to copy as our town camera |
| ShooterExplorer | Free-roam / exploration mode | Keep as reference; closest Lyra pattern to a "walk around and look" mode |
| ShooterTests | Automated / device-property test maps | Keep for testing; never ship test maps as game content |
| LyraExampleContent | Example-only content plugin | Reference only; do not ship example content as Physique Lab content |
| Lyra core plugins (not Game Features, but required): CommonGame, CommonUser, CommonLoadingScreen, GameSettings, GameSubtitles, PocketWorlds, UIExtension, ModularGameplayActors, GameFeatures, GameplayMessageRouter, AsyncMixin | Menu layers, user/session handling, loading, settings, subtitles, menu character display, HUD plug-in points, modular pawns, feature loading, message routing, async helpers | Keep all enabled in 5.8 (see skeleton `.uproject`). They are the frame, not the game |
| **PL_CharacterWheel (OURS)** | Character select wheel + roster | New Game Feature, both lanes (Unreal: new plugin; PWA: wheel view) |
| **PL_Lab (OURS)** | Physics lab: model viewer, pose, jiggle / soft-body test, drills | New Game Feature / PWA lab view |
| **PL_LifeSim (OURS)** | Town life-sim: needs, clock, dialogue, Smart Objects pattern | New Game Feature / PWA town view |
| **PL_Fight (OURS)** | Fight mode: attack / block / dodge pattern | New Game Feature / PWA fight view |
| **PL_World (OURS)** | World / explore mode | New Game Feature / PWA world view |

### E. Manny and Quinn — what they are, and what they are not

Manny (male mannequin) and Quinn (female mannequin) are Lyra's demo
characters. They show that the pawn, animation and ability systems work.
They are **not** Physique Lab characters, and they are **not** a character
roster. In Physique Lab they stay as demo / test pawns in the Unreal lane
only (UE-Only Content). Our roster (Kiriko, Adri, Qhala first, then the
rest of the approved roster) lives in our own Game Features and in the
PWA, with our own imported models — never by reskinning Manny / Quinn
and calling that a new character.

## 3. Character select — NOT in vanilla Lyra (say this plainly)

Vanilla Lyra has **no character-select screen and no character wheel**.
It has a front-end menu, an Experience (mode) select, and demo pawns.
Any wheel, roster list, or "pick who you play" screen in Physique Lab is
**ours, built from scratch**:

- **Unreal lane:** a new `PL_CharacterWheel` Game Feature. It shows the
  roster, previews the selected character (Pocket Worlds pattern for a
  menu preview, implemented in our feature), and hands the chosen pawn to
  the loaded Experience. It does not edit Lyra's front-end widget.
- **PWA lane:** the wheel view in `pwa-equivalent-ui/index.html` — drag
  or arrow-keys to spin, tap / Enter to pick, list fallback for small
  screens and for keyboard-only use. Roster order from the earlier spec:
  Kiriko, Adri, Qhala first, then the rest of the roster. A missing model
  shows greyed out and cannot be picked — it never crashes the page.
- **Pattern note:** a radial "hold to open, drag to pick, release to
  confirm" wheel is a common game pattern (used by many games). Using
  that *pattern* is fine. Copying another game's wheel art, code, names
  or characters would not be — and is not done here.

## 4. What is wired in Unreal vs what is only a plan

| Item | State on this VM |
|---|---|
| UI inventory (this file) | DONE — written from the 5.3 config check + standard Lyra sample pattern |
| 5.8 skeleton `.uproject` + Config + Game Features list | DONE — in `unreal-skeleton/`; text files only, see its README |
| Path A upgrade / migration plan | DONE — `lyra-5.8-path-a-plan.md` |
| PWA equivalent menus | DONE — working pattern pages in `pwa-equivalent-ui/`; open `index.html` in a browser to try them |
| A converted, opening 5.8 Lyra project | NOT DONE — needs a real Editor (see section 5) |
| Fab claim for fresh 5.8 Lyra | NOT DONE — owed by Jay, not claimed here |
| Any Editor test, compile, or packaged build | NOT DONE — no Editor on this VM, no claim made |

## 5. What still needs Windows / macOS / cloud Windows PC

1. Epic Games Launcher install of UE 5.8.x (pick one patch, use it everywhere).
2. Fab claim / Launcher download of the fresh 5.8 Lyra Starter Game into
   a NEW folder (never over the 5.3 copy).
3. First Editor open of the fresh 5.8 Lyra, compile check, and confirmation
   of the exact widget / input-action asset names flagged "check in Editor".
4. Touch interface setup: 5.3 had `DefaultTouchInterface = None`. The
   phone build needs a deliberate touch interface + virtual joysticks,
   tested on a real phone — PC bindings do not transfer by themselves.
5. Migration of our Game Features one at a time (Path A plan, layer order).
6. Packaging test for the target platform (Windows first, phone second).

No step above was faked on this VM. If a later report claims an Editor
build, a Fab claim, or a phone Unreal test without naming the machine
and the Editor log, treat that claim as unverified.
