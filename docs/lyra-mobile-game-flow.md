# Lyra-Start, Our-Game-On-Top — Mobile-Optimized Game Flow

**Status, read this first: SKELETON + FLOW SPEC ONLY. NOT a finished game, NOT run in Unreal Editor, NOT a game binary.**
- Unreal lane ONLY. Lyra Content is UE-Only ("Licensed for Use Only with Unreal Engine-based Products", `mhvnsnt/Lyra` README). Nothing from Lyra Content is copied into the Physique Lab PWA/web lab. The PWA keeps its own gesture layer and Western Heart GLBs.
- Editor run: NOT done on this Linux VM (no Unreal Editor build here, 7.7 GB RAM, 147 GB disk). Lyra Content: present in `mhvnsnt/Lyra` (UE 5.3 fork) but NOT present in the engine-fork sample copy (`mhvnsnt/UnrealEngine/Samples/Games/Lyra/` has Source/Config/Plugins, no `Content/`). Version decision still owed by Jay: use `mhvnsnt/Lyra` as-is on UE 5.3, or upgrade it to 5.8. Do NOT mix 5.3 Lyra Content with a 5.8 engine and call it working.
- Screen list below is reconstructed from Lyra's PUBLIC structure and docs (Lyra Experience / Frontend State Component / CommonUI / Common Loading Screen / Game Settings plugins, Expanse + Convolution modes, Manny/Quinn mannequins), plus the previously verified `mhvnsnt/Lyra` and engine-fork layouts. It is NOT a verified in-Editor walkthrough, because no Editor has opened a Lyra project in this task. Every screen is tagged: `LYRA-VERIFIED` (public docs/repo structure confirm it exists) or `LYRA-PATTERN` (standard CommonUI/Lyra flow, confirm exact widget names in Editor). Nothing here claims a widget, map, or asset file exists in this skeleton that is not listed in `lyra-mobile-project-skeleton/`.
- "Lowe's screen" in Jay's message is read as "loading screen" — that is how it is written throughout.
- No commercial game code, characters, maps, voices, or binaries are copied here. GTA's character wheel is a *pattern* (hold, pick on a radial menu, switch control), re-implemented in our own UI. Lyra's shooter maps, weapons, bots, and UI art are NOT shipped as Jay's game.

## How to read this document

- **Lyra-original** = what Lyra does, in Lyra's own terms.
- **Mobile** = what changes for a phone (touch, thumb zones, presets, no hover-only controls).
- **Our game on top** = Physique Lab's version of that screen, built on the same flow skeleton.
- Every screen ends with: Buttons, On-press result, Mobile layout, Our version, Status.
- Physics rule, carried over from the whole project: a suggested physics profile is NEVER auto-applied. Jay confirms it per character in a lab preview first. `jiggle_confirmed` stays false until then (see `character-wheel-living-world.md`, roster-save schema `physique-lab.roster-save/1`).

## The whole flow, in order (18 screens/segments)

| # | Screen / segment | Lyra-original? | Our version |
|---|---|---|---|
| S00 | Splash / engine boot | Yes | Physique Lab splash, same slot |
| S01 | Initial loading (Asset Manager + Experience async load) | Yes | Same, plus roster/profile preload |
| S02 | Frontend main menu | Yes | Models / Lab / Library / World, plus Lyra modes kept |
| S03 | Settings | Yes | + Physics profile per character, touch, mobile presets |
| S04 | Play / Experience select | Yes | Expanse + Convolution kept, + Fight / Lab / Life-sim / World |
| S05 | Online / session (host / join / EOS) | Yes | Local-first on phone; online kept as an option, not required |
| S06 | Character select | NO in vanilla Lyra — added by us | Character wheel (Kiriko, Adri, Qhala first) |
| S07 | Pre-match lobby / team / ready | Yes (pattern) | Roster check, profile-confirm check, ready |
| S08 | Match / level loading | Yes | Same, plus character + profile load |
| S09 | In-match HUD | Yes | + Jiggle tap targets, wheel button, needs bar |
| S10 | Pause menu | Yes | + Roster / Save, character switch |
| S11 | Settings from pause | Yes | Same stack as S03, returns to pause |
| S12 | End of match / scoreboard / results | Yes | Fight results + life-sim day summary + lab test log |
| S13 | Return to frontend | Yes | Back to main menu, roster saved |
| S14 | Quit game confirm | Yes | Same, with save-first prompt |
| S15 | Modal dialogs (error / disconnect / confirm) | Yes | Same layer system, touch-dismissable |
| S16 | Credits / legal notices | Yes (pattern) | Lyra/Epic + creator licences, per-model licence line |
| S17 | First-run / onboarding (new in our game) | No — ours | Controls tour, wheel tour, one measured jiggle test |

Total: **18 screens/segments. Lyra-original: 14. Added by our game: 2 (S06 character wheel as a dedicated screen, S17 onboarding). Changed in place: S02, S03, S04, S09, S10, S12, S13 (Lyra skeleton, Physique Lab content on top).**

---

## S00 — Splash / engine boot
- **Lyra-original (LYRA-VERIFIED, pattern):** Engine starts, GameInstance + AssetManager initialise, Lyra's startup map / frontend level begins loading. No gameplay yet. Any Epic/Unreal splash or legal notice shown here is engine/sample boilerplate, not gameplay.
- **Buttons:** None. Tap anywhere does NOT skip a mandatory legal/engine splash; a tap may advance a press-to-continue splash only if the build defines one.
- **On-press:** N/A.
- **Mobile layout:** Full-screen splash image, centred logo, bottom progress dot. No input required. Safe-area margins on notched phones. Portrait and landscape both supported; splash does not rotate mid-load.
- **Our version:** Same slot, Physique Lab splash (own logo/art, not Lyra art). Below it, in small text: version stamp + "Unreal lane — phone build". No model loads here.
- **Status:** Spec only. No splash asset created here.

## S01 — Initial loading (Asset Manager + Experience async load)
- **Lyra-original (LYRA-VERIFIED):** Lyra does NOT start gameplay at `BeginPlay`. The level loads, then the Experience loads asynchronously (Game Feature Plugins load only when needed), and gameplay only starts when `OnExperienceLoaded` fires. The Frontend State Component then runs a multi-step async process to show the frontend menu as soon as possible. This is the core Lyra timing rule and it is kept exactly: **no gameplay, no character spawn, before `OnExperienceLoaded`.**
- **Buttons:** None during load, except a Cancel/Back if the loading-screen interface exposes one. No settings access during initial load.
- **On-press:** Cancel (if shown) returns to S00 / quits to OS, it does not jump into a half-loaded match.
- **Mobile layout:** Common Loading Screen pattern: full-screen loading art, progress bar + tip line ("Loading roster…", "Loading physics profiles…"), spinner. Never a blank black screen for more than a few seconds without a progress update. If load exceeds ~15 s on phone, show "Still loading — this is normal on first run" + a Cancel button.
- **Our version:** Same async rule, plus three preloads, all cancellable and all shown as steps: (1) roster file (`physique-lab.roster-save/1`), (2) bone maps (21-job canonical map, once per rig type), (3) physics profiles (defaults only — NOT applied as confirmed until Jay confirms per character). If a model file is missing, loading continues and that character lists as "model missing" in the roster, it does not crash the boot.
- **Status:** Spec only. Loading-screen widget spec is in `lyra-mobile-project-skeleton/Content/UI/WidgetSpecs/W_LoadingScreen.json`.

## S02 — Frontend main menu
- **Lyra-original (LYRA-PATTERN, CommonUI Activatable Widgets):** The frontend menu, pushed as a CommonUI activatable widget on its own layer, over a frontend level (often a Pocket World / menu backdrop, not the gameplay map). Navigation is widget-stack based: push a menu, pop back. Typical top-level entries in a Lyra-style frontend: Play, Settings/Options, Quit. Exact widget names to confirm in Editor.
- **Buttons (Lyra):** Play → S04. Options/Settings → S03. Quit → S14.
- **On-press:** Each button pushes its widget; Back pops it. No gameplay starts from this screen.
- **Mobile layout:** Bottom-anchored button stack, thumb-reachable, minimum touch target 48 dp, buttons at least 12 dp apart, no hover-only tooltips (every button has a visible label, not a hover reveal). Menu backdrop is a low-cost scene (no full match rendering behind the menu on phone).
- **Our version — main menu, Physique Lab:**
  - **Models** → character wheel / roster (S06), favorites first: original Kiriko, Adri, Qhala, then roster.
  - **Lab** → Lab select: Jiggle, Softbody, Ragdoll, Funnel/Rod, Face, Morph, Rig, Moveset, Fight, Video Viewer. (Lab order mirrors the PWA lab order, in Unreal form.)
  - **Library** → saved projects, animation library (R01–R15 reactions, Western Heart moves, Mixamo bases), video notes.
  - **World** → living world (character wheel world, S04 World mode).
  - **Play (Lyra modes)** → S04, Expanse + Convolution kept as Lyra-original modes, clearly labelled "Lyra sample modes".
  - **Settings** → S03. **Quit** → S14.
  - A small footer line: selected character + `jiggle_confirmed: yes/no` + engine version + build (phone preset).
- **Status:** Spec only. Widget spec: `W_MainMenu.json`.

## S03 — Settings
- **Lyra-original (LYRA-VERIFIED, Game Settings plugin):** Settings data is declared in C++ and shown through CommonUI activatable widgets. Categories in the Lyra/Game Settings pattern: Graphics/Display, Audio, Controls/Input, Accessibility, Gameplay. Changes apply via Game User Settings, then Save Settings to `GameUserSettings.ini`. Settings is a pushed widget layer, so it can be opened from the frontend AND from pause (S11), and Back returns to wherever it was opened from.
- **Buttons/options (Lyra):**
  - Graphics: Overall Scalability (Low/Medium/High/Epic), Resolution, Fullscreen Mode (Fullscreen / Windowed Fullscreen / Windowed), VSync, Frame Rate Limit.
  - Audio: Master, Music, Effects, Voice volume sliders; mute toggles.
  - Controls: Input mapping contexts (keyboard/mouse, gamepad), sensitivity, invert axes.
  - Accessibility: Subtitles on/off, subtitle size, colour-blind / contrast options where the plugin provides them.
  - Gameplay: Any game-specific toggles the Experience defines.
  - Footer: Apply, Reset to Defaults, Back.
- **On-press:** Apply writes + applies settings immediately; Reset restores defaults (with a confirm dialog, S15); Back pops without applying unsaved changes, after a "Discard changes?" prompt if anything changed.
- **Mobile layout + presets (this is where mobile changes the most):**
  - **Presets first, sliders second:** Phone preset buttons — Low / Medium / High — at the top. Low = 30 fps cap, reduced shadows, no Lumen/Nanite, 0.75 render scale, 1K textures, 4 characters max in world. Medium = 60 fps cap (if device allows), medium shadows, 1.0 render scale, 6 characters max. High = 60 fps cap, high shadows, 1.0+ render scale, 8 characters max — only offered if the device reports enough memory/GPU, otherwise greyed out with "Not recommended for this phone".
  - Touch section (new, ours): Touch sensitivity slider, virtual joystick size (Small/Medium/Large), button opacity, left-handed mode (mirror joystick + buttons), gyro look on/off, haptics on/off (off by default, see below).
  - No mouse-hover, no keyboard-only binding screen as the only path: every control has a touch equivalent, and gamepad is an *additional* option, not required.
  - Every slider shows its number value next to it (no guessing from a bare bar).
- **Our version — extra settings, Physique Lab:**
  - **Physics profile per character:** list of roster characters, each with its profile name + `jiggle_confirmed: yes/no`. Tapping a character opens its lab preview (from the PWA flow: swing/bounce test, frequency/amplitude/settle numbers). Jay confirms or rejects there. **No profile is auto-applied from this screen.** Changing a profile here only changes the *proposed* profile; confirmation is a separate step.
  - **Jiggle/softbody toggles:** per-chain on/off (breast, butt, thigh, belly, hair, tail, skirt), global stiffness/damping display (defaults: jiggle 60 / 1.4, softbody 12 / 0.12 / pressure 0.8 — shown, not silently changed).
  - **Haptics:** optional, off by default, local device only, hard intensity cap, no cloud control. Turning it on requires a separate explicit toggle + a device-pair step, never bundled into "Apply all".
  - **Video viewer:** frame-rate cap for viewer (60/120), motion-notes export on/off.
- **Status:** Spec only. Widget spec: `W_Settings.json`. Settings data classes are skeleton headers in the skeleton project, not compiled.

## S04 — Play / Experience select
- **Lyra-original (LYRA-VERIFIED):** An Experience is Lyra's configurable Game Mode/State. Each level specifies its Default Lyra Experience in World Settings. The Experience Definition configures default Pawn Data + Experience Action Sets (HUD extension, component injection, etc.). Lyra ships two: **Expanse** (team deathmatch) and **Convolution** (control point). Selecting an Experience does not start gameplay instantly — it triggers the async Experience load (S01 rule, then S08).
- **Buttons (Lyra):** Expanse → S05/S08 (team deathmatch). Convolution → S05/S08 (control point). Back → S02.
- **On-press:** Experience is queued, loading screen shows (S08), then lobby/match flow (S07) or direct spawn, depending on the Experience's rules.
- **Mobile layout:** Large mode cards, one per mode, with a one-line description + player count + "Phone-friendly?" tag. No tiny radio list. Cards are at least 72 dp tall, full-width, stacked vertically on portrait phones.
- **Our version — mode cards, in order:**
  1. **World (our flagship)** — living world, character wheel, all roster characters alive at once. → S06, then S07, then S09 World HUD.
  2. **Fight** — Western Heart moves (2,079 moves, 60 Hz), one controlled character vs AI / second character. → S06, then S09 Fight HUD.
  3. **Lab** — Jiggle / Softbody / Ragdoll / Funnel-Rod / Face / Morph / Rig / Moveset / Video Viewer, one character at a time, measured tests on. → S06, then S09 Lab HUD.
  4. **Life-sim** — clock / schedule / needs / Smart Objects / Yarn Spinner dialogue, one household at a time, wheel to switch households. → S06, then S09 Life-sim HUD.
  5. **Expanse (Lyra sample)** — team deathmatch, Manny/Quinn, labelled "Lyra sample mode".
  6. **Convolution (Lyra sample)** — control point, Manny/Quinn, labelled "Lyra sample mode".
  - Every card shows: mode name, what you do in it in one sentence, characters required, and whether it needs online (see S05).
- **Status:** Spec only. Experience definitions are data specs in the skeleton (`Content/Maps/MapSpecs.json` + `Plugins/GameFeatures/*/FeatureSpec.json`), not Editor-created Experience assets.

## S05 — Online / session (host / join / EOS)
- **Lyra-original (LYRA-VERIFIED, Common User + EOS):** Lyra demonstrates cross-play multiplayer using Epic Online Services (EOS). Common User provides the interface between Blueprint/C++ and the Online Subsystem. Session flow in the Lyra pattern: sign in / initialise user → host a session OR join / browse sessions → travel to the match map → Experience loads. Exact session UI (server browser vs invite-only) varies by Lyra version and must be confirmed in Editor.
- **Buttons (Lyra pattern):** Host Game, Join Game / Server Browser, Invite Friends (EOS), Back. Session list rows show map/mode/player count/ping where available.
- **On-press:** Host → creates session, goes to S07 lobby. Join → attempts travel, on failure shows S15 error dialog ("Could not join session") with Retry / Back. Sign-in failure → S15, with a plain-language reason, never a silent return to menu.
- **Mobile layout:** Session list is full-width rows, 64 dp minimum, with a big Join button per row (not a tiny row tap target). No keyboard-only server IP entry as the only join path. A "Play offline / local" button is always visible at the top, because phone play must not require online.
- **Our version — local-first:** **Default on phone is local / offline.** World, Fight (vs AI), Lab, and Life-sim all work with no session, no EOS sign-in, no account. Online is an opt-in card ("Play online (Lyra sample modes)") that opens the Lyra session flow above. No Physique Lab roster, profile, or save ever requires an online sign-in to open. If EOS sign-in fails, the game falls back to local with a dialog, it does not block the main menu.
- **Status:** Spec only. No EOS account, session, or server is created in this task. EOS sign-in is Jay's step on a Windows Editor build, if online is ever wanted.

## S06 — Character select (OUR screen — no dedicated Lyra-original equivalent)
- **Lyra-original:** Vanilla Lyra has NO dedicated character-select screen. The pawn is set by the Experience's Pawn Data (Manny or Quinn mannequin, cosmetic variants via tagged actors). Do not claim Lyra has a wheel or a hero-select screen — it does not, in the sample as shipped. This screen is entirely ours, built on Lyra's pawn-data pattern.
- **Buttons (ours):** Character wheel + list fallback, from `character-wheel-living-world.md` §3, kept exactly:
  - Open: hold the wheel button 250 ms (on-screen, bottom-right, thumb zone) OR tap Models on the main menu.
  - Wheel: characters in a circle around the centre (currently controlled character in the centre), each slice shows name + silhouette/portrait + status dot (green/amber/red for lowest need <40/<25). Drag/tilt to a slice, preview line shows name + activity + location. Release = switch. Release with no slice = cancel.
  - List fallback: one row per character — name, current activity ("eating in kitchen"), location, lowest need. Tap a row = same switch flow.
  - Footer: Confirm / Back. A character with `jiggle_confirmed: false` shows a "Profile not confirmed" badge, but can still be selected — selection does not auto-confirm a profile.
- **On-press (switch flow, from the wheel spec):** (1) Hold → wheel opens, controlled character idles, NPCs keep living. (2) Pick → preview. (3) Release/Confirm → wheel closes, outgoing character's state is saved (position, facing, pose, activity, place, needs, relationships, profile name), camera flies ~0.8 s (0.3 s fade if far), control transfers to the new character, outgoing character's AI takes over immediately. (4) Switching back later restores from saved state, advanced by however long its life-sim tick ran while away.
  - Edge cases, handled, not crashed: switching to a sleeping character (camera arrives, character stays asleep until woken by schedule/alarm); switching mid-activity (activity continues or pauses per Smart Object rules, never teleports the character out of the object); switching to a "model missing" character (row is greyed out, tap shows "Model file missing — download / restore it", no switch).
- **Mobile layout:** Wheel radius sized so slices are ≥64 dp at the outer edge on a phone, centre is not a tap target. List rows ≥64 dp. Portraits/silhouettes are generated from the character's own model (no copied game art). Left-handed mode mirrors the wheel button to the bottom-left.
- **Our version — roster order:** Favorites first: original Kiriko, Adri, Qhala, then Daldri, Conduit, Melanie Hazelton, Thicc Videl, Da'ree, Nico Robin, Amethyst, then the rest of the roster. Manny/Quinn appear ONLY in Lyra sample modes (S04 cards 5–6), as "Lyra mannequins", never mixed into the Physique Lab roster as if they were Physique Lab characters.
- **Status:** Spec only. Widget spec: `W_CharacterWheel.json` + `W_CharacterList.json`. Wheel touch module already exists in the PWA as `local/pullin/lab-touch.js` (Node-tested, not yet merged into the real lab) — the Unreal wheel re-implements the same hold/drag/release semantics in CommonUI, it does not copy the PWA code verbatim.

## S07 — Pre-match lobby / team / ready
- **Lyra-original (LYRA-PATTERN):** After Experience selection and session setup, Lyra's flow includes team creation / assignment and a ready/countdown phase before gameplay starts. Exact lobby UI (team buttons, ready toggle, countdown length) varies by Experience and must be confirmed in Editor. Gameplay still does not start until `OnExperienceLoaded` + the Experience's start rules are satisfied.
- **Buttons (pattern):** Team A / Team B (Expanse), Ready toggle, Back to menu (abandons the session with a confirm dialog, S15), Settings (→ S11 stack).
- **On-press:** Ready = all players ready → countdown → S08/S09. Back = confirm → return to S02, session left/closed per S05 rules.
- **Mobile layout:** Ready is a single large button, bottom-centre, thumb zone. Team buttons are full-width cards, not small toggles. Countdown is large, centred, with a Cancel button visible throughout.
- **Our version:** Lobby is re-used as a **roster check screen**, not just a team screen:
  - List of characters entering this mode, each with: name, profile status (`jiggle_confirmed`), needs snapshot, current activity.
  - If a character's profile is unconfirmed, a badge says "Profile not confirmed — test in Lab first?" with a button to Lab (S04 Lab) — it does NOT block entry, and it does NOT auto-confirm.
  - Ready button = "Start" for single-player modes (World/Fight/Lab/Life-sim), "Ready" for Lyra online modes.
  - Team select only appears for Expanse/Convolution; World/Fight/Lab/Life-sim skip teams entirely.
- **Status:** Spec only.

## S08 — Match / level loading
- **Lyra-original (LYRA-VERIFIED, Common Loading Screen):** Map + Experience assets load, Game Feature Plugins for that Experience activate, Pawn Data resolves, HUD extension points register. Loading screen (Common Loading Screen plugin) shows progress, with `ILoadingProcessInterface` implementers able to show it for any long process, not just level load.
- **Buttons:** Cancel (if the loading interface exposes it) → back to S07/S02, with a confirm if a session is already created. No gameplay input during load.
- **On-press:** Load complete → `OnExperienceLoaded` → S09. Load failure → S15 error dialog with Retry / Back to menu, and a plain-language reason (missing map, missing Content, version mismatch).
- **Mobile layout:** Same as S01, plus a mode-specific tip line and a character preview silhouette (own model, not Lyra art, for our modes). Progress must update — no frozen bar. On phone, if a level load exceeds ~20 s, show "Still loading — try Low preset in Settings if this keeps happening" (links to S03).
- **Our version:** Extra load steps, shown as checklist lines: character GLB/FBX → bone map → physics profile (proposed, not confirmed) → Smart Objects (World/Life-sim) → animation library (Fight/Lab). A missing model does not fail the whole load — that character is listed as missing and the rest load.
- **Status:** Spec only. Widget spec: `W_LoadingScreen.json` (shared with S01).

## S09 — In-match HUD
- **Lyra-original (LYRA-PATTERN, UIExtension + CommonUI):** HUD is a CommonUI layout with extension points (Gameplay Tag → Activatable Widget map). Typical Lyra HUD elements: health, weapon/ammo, crosshair, kill feed, score, timer, team indicator, damage direction. Exact HUD widgets are Experience-dependent and must be confirmed in Editor.
- **Buttons (Lyra):** Pause button (→ S10). No mouse-only HUD interactions.
- **Mobile layout (Lyra mobile scalability):** HUD elements are scaled for phone (DPI scaling, safe areas), damage indicators are large and directional, text is readable at arm's length — no tiny desktop HUD text shrunk onto a phone.
- **Our version — HUD, by mode, all touch-first:**
  - **Shared, always visible:** Pause button (top-right, 48 dp), wheel button (bottom-right, 64 dp, hold 250 ms), virtual joystick (bottom-left, resizable in S03), action buttons (bottom-right cluster, 56 dp each, context per mode).
  - **World HUD:** needs bar (5 needs, tap to expand), current activity line ("Eating in kitchen"), roster mini-strip (tap a portrait = wheel), clock (life-sim time).
  - **Fight HUD:** health/stamina bars for both fighters, move name on hit, timer, score, Western Heart move input hints (tap buttons, not keyboard combos).
  - **Lab HUD:** chain selector (tap a jiggle dot = select that chain, from the PWA gesture spec), stiffness/damping readouts, test record button (starts a measured test, saves a test log — never auto-applies a profile from it).
  - **Life-sim HUD:** needs, schedule block, Smart Object prompt ("Use chair" button when near), dialogue button (Yarn Spinner).
  - **Lyra sample HUD:** Manny/Quinn health/ammo/score/timer, as Lyra defines it, unchanged.
  - **Jiggle tap targets:** only on the controlled character. NPC jiggle is simulated, not directly tappable, to keep the phone HUD readable.
- **Status:** Spec only. Widget specs: `W_HUD_World.json`, `W_HUD_Fight.json`, `W_HUD_Lab.json`, `W_HUD_LifeSim.json`, `W_HUD_Lyra.json` (all in WidgetSpecs, as data).

## S10 — Pause menu
- **Lyra-original (LYRA-PATTERN, CommonUI layers):** Pause pushes a widget layer above the HUD (Common Game layers: HUD layer, then menu layer above it). Gameplay pauses (single-player) or continues (online, per session rules — pause does not pause other players online). Typical entries: Resume, Settings, Quit to Main Menu, Quit Game.
- **Buttons (Lyra):** Resume → back to S09. Settings → S11. Quit to Main Menu → S13 (with save/confirm if needed). Quit Game → S14.
- **On-press:** Resume pops the pause layer, control returns, no reload. Quit paths go through S15 confirms where a session/save would be lost.
- **Mobile layout:** Pause button is always reachable (top-right, not hidden behind a gesture). Pause menu is a centred card, buttons full-width, ≥56 dp tall, Back/Resume at the bottom in the thumb zone.
- **Our version — extra pause entries, Physique Lab:**
  - **Switch Character** → S06 wheel (from pause, same switch flow, game world keeps living underneath).
  - **Roster / Save** → roster screen: save now, load a saved roster, per-character state (position, needs, relationships, profile name, `jiggle_confirmed`).
  - **Lab Preview** (from Fight/World) → jump to Lab with the current character, test a profile, return to pause without losing match state (single-player only).
  - **Settings** → S11. **Resume** → S09. **Quit to Main Menu** → S13. **Quit Game** → S14.
- **Status:** Spec only. Widget spec: `W_PauseMenu.json`.

## S11 — Settings from pause
- **Lyra-original:** Same Settings widget stack as S03, pushed above pause. Back returns to S10, not to the frontend. This is a CommonUI layer rule, not a separate settings screen — S03 and S11 are the same widget, different return target.
- **Buttons/options:** Identical to S03 (graphics, audio, controls, accessibility, gameplay + our physics/touch/haptics/video sections).
- **On-press:** Apply → applies immediately, stays in pause stack. Back → S10, with discard-changes prompt if needed.
- **Mobile layout:** Identical to S03. Settings opened from pause must not require a match reload to apply graphics presets — presets apply on next frame / next load, and the menu says so in plain words ("Graphics changes apply now; world reload not needed").
- **Our version:** Identical to S03, including the per-character physics profile list (proposed only, confirm in Lab preview, never auto-applied from here).
- **Status:** Spec only. No separate widget file — see `W_Settings.json`.

## S12 — End of match / scoreboard / results
- **Lyra-original (LYRA-PATTERN):** Match ends per Experience rules (score limit, time limit, point capture). Results/scoreboard widget shows: teams/players, kills/deaths/score (Expanse), points captured (Convolution), match duration. Buttons: Play Again, Return to Main Menu.
- **Buttons (Lyra):** Play Again → S07/S08 with the same Experience. Return to Main Menu → S13.
- **On-press:** Play Again reloads the Experience (S08 rule). Return saves any session stats per Lyra's rules, then pops to frontend.
- **Mobile layout:** Scoreboard is a scrollable list, rows ≥56 dp, winner highlighted at the top, no tiny desktop table shrunk onto a phone. Play Again and Main Menu are full-width buttons at the bottom.
- **Our version — results, by mode:**
  - **Fight:** winner, move list used, damage dealt, test log link ("Save this fight's physics test?").
  - **World/Life-sim:** day summary — schedule completed, needs end state, relationships changed (+/−), activities done. This is a summary, not a score — no "win/lose" for life-sim.
  - **Lab:** test results — frequency, amplitude, settle numbers per chain, pass/fail vs ±20%/±25%/±30% tolerances, and a "Propose profile" button (proposal only — Jay confirms in preview, never auto-applied).
  - **Lyra sample modes:** Lyra scoreboard, unchanged.
  - **All modes:** Play Again / Same Mode, Change Mode (→ S04), Main Menu (→ S13).
- **Status:** Spec only. Widget spec: `W_Results.json`.

## S13 — Return to frontend
- **Lyra-original:** Pop all gameplay widgets, unload the Experience's Game Features, return to the frontend level/menu (S02). Session is left/closed per S05 rules.
- **Buttons:** None — this is a transition, not a menu. If a save is pending, a modal (S15) appears first: "Save before leaving?" → Save / Don't Save / Cancel.
- **On-press:** Save → roster + profile proposals + test logs saved, then S02. Don't Save → S02 without saving. Cancel → back to S12/S10.
- **Mobile layout:** Transition uses the loading screen (S08 pattern) if unloading takes time, never a frozen frame. Frontend menu reappears with the previously selected character still selected.
- **Our version:** Same, plus roster save is explicit: "Roster saved" confirmation line on the main menu footer for 3 seconds after return. A failed save shows S15 with Retry, it does not silently drop the roster.
- **Status:** Spec only.

## S14 — Quit game confirm
- **Lyra-original:** Confirm dialog, CommonUI modal layer. Buttons: Quit / Cancel. On desktop, Quit closes the application; on mobile, Quit returns to the OS home / app switcher (platform rules apply).
- **Buttons:** Quit → application closes (or returns to OS). Cancel → back to wherever quit was requested from (S02 or S10).
- **On-press:** If a roster/save is unsaved, S14 is preceded by the S13 save prompt — quit never silently discards a save.
- **Mobile layout:** Dialog is centred, buttons full-width, ≥56 dp, Quit is NOT the default highlighted button if a save is pending (to prevent an accidental tap losing progress). Back/gesture also cancels, it does not quit.
- **Our version:** Same, plus a line under Quit: "Roster saved: [time]" or "Roster NOT saved — save first?" if unsaved.
- **Status:** Spec only. Widget spec: `W_QuitConfirm.json`.

## S15 — Modal dialogs (error / disconnect / confirm)
- **Lyra-original (LYRA-PATTERN, CommonUI modal layers):** Modals are pushed above all other widgets. Types in the Lyra pattern: error (session failure, load failure, version mismatch), disconnect, confirm (quit, discard changes, reset settings), and sign-in failure.
- **Buttons:** Per dialog: Retry / Back, OK / Dismiss, Confirm / Cancel, Save / Don't Save / Cancel. Every dialog has at least one visible, tappable dismissal — no dialog that can only be closed with a keyboard key.
- **On-press:** As labelled. Retry re-attempts the failed step once, then shows the dialog again with the same plain-language reason if it fails again (no infinite silent retry loop).
- **Mobile layout:** Centred card, max 90% screen width, title + one plain-language sentence + buttons stacked vertically, ≥56 dp. No dialog text smaller than body text. No hover tooltips.
- **Our version:** Same layer system, plus Physique Lab dialogs: "Model file missing", "Profile not confirmed", "Save failed — Retry?", "Physics test failed — see log?", "Lyra Content missing — see lyra-linux-fix.md" (this last one only appears if someone tries to open a Lyra sample mode without Content present, and it links to the fix steps, it does not pretend the mode works).
- **Status:** Spec only. Widget spec: `W_ModalDialog.json`.

## S16 — Credits / legal notices
- **Lyra-original (LYRA-PATTERN):** Lyra Content includes a Legal folder, and Epic sample projects carry Epic/Unreal notices. Exact credits screen (if any) must be confirmed in Editor — Lyra may show legal notices at boot (S00) rather than as a separate menu screen. This document lists it as a segment, not a guaranteed separate screen.
- **Buttons:** Back → S02 (if it is a menu screen) or Continue (if it is a boot notice).
- **Mobile layout:** Scrollable text, readable size, no tiny legal print shrunk onto a phone.
- **Our version:** Credits/legal screen, reachable from Settings → About, listing: Unreal Engine + Lyra sample (Epic, UE-Only licence for Lyra Content), Physique Lab (own code), Western Heart moves (own project), and **per-model creator + licence lines** for every roster character (from SmutBase per-project licences, reported exactly, never guessed). A model with an unknown licence lists as "Licence unknown — check before sharing", never as free.
- **Status:** Spec only.

## S17 — First-run / onboarding (OUR screen)
- **Lyra-original:** None. Lyra assumes a developer/user who already knows Unreal. This screen is entirely ours.
- **Buttons:** Next, Skip Tour, Start in Lab, Start in World.
- **Flow (4 steps, skippable at any step):**
  1. "This is Physique Lab, on Unreal" — what the three lanes are (Unreal game, Blender characters, phone lab).
  2. "Move" — virtual joystick + camera drag, tap to select, pinch to zoom (phone) / mouse+keys (desktop, if offered).
  3. "Switch characters" — hold the wheel button, pick a slice, release (character wheel tour, with Kiriko as the example).
  4. "Physics is measured, not guessed" — one tap-poke test on a chain, see frequency/amplitude/settle numbers, and the rule: profiles are proposed, Jay confirms, never auto-applied.
- **On-press:** Next → next step. Skip Tour → S02, tour can be re-opened from Settings → About → "Replay tour". Start in Lab / Start in World → S04 with that mode pre-selected, then S06.
- **Mobile layout:** Full-screen cards, one idea per card, large Next/Skip buttons, no walls of text, no mandatory account sign-in to finish the tour.
- **Status:** Spec only. Widget spec: `W_Onboarding.json`.

---

## Mobile optimization — applied to every screen above (checklist)

1. **Touch targets:** ≥48 dp (buttons), ≥56 dp (primary actions), ≥64 dp (wheel slices, list rows). Gaps ≥12 dp. No target that requires a precise fingertip.
2. **No hover-only, no keyboard-only, no mouse-only:** every action has a visible label + a touch path. Gamepad is additional, never required.
3. **Thumb zones:** primary actions bottom-centre/bottom-right (right-handed) or mirrored (left-handed mode in S03). Pause top-right, always reachable. No critical button in the top-left corner on a phone.
4. **Virtual controls (in-match):** left virtual joystick (move), right cluster (jump, interact, wheel, pause). Joystick size Small/Medium/Large in S03. Camera drag anywhere else on screen (not on buttons). Tap = select/poke, double-tap = reset camera (320 ms window, from the PWA gesture spec), long-press = menu, swipe = pose/mode cycle where the mode defines it.
5. **Scalability presets (S03):** Low (30 fps, no Lumen/Nanite, 0.75 scale, 1K textures, ≤4 world characters), Medium (60 fps if device allows, medium shadows, 1.0 scale, ≤6 characters), High (60 fps, high shadows, 1.0+ scale, ≤8 characters, only if device qualifies). Device profiles for Android/iOS in `Config/Android/` and `Config/IOS/`.
6. **Rendering on mobile (Unreal mobile rules, to confirm in Editor):** forward shading path for mobile, Mobile HDR off on Low, texture streaming on, LODs on every character (hero ≤50k tris, NPCs lower), no full match scene rendered behind menus.
7. **Loading:** Common Loading Screen everywhere a load takes time, progress + tip + cancel where possible, never a frozen frame. First-run load may be longer — the loading screen says so.
8. **Safe areas + rotation:** safe-area margins on notched phones, portrait for menus (with landscape allowed), landscape for gameplay. A rotation mid-match does not reload the level.
9. **Performance guardrails:** world character cap per preset (above), NPC tick rates (near 2×/s, far 1×/5 s, from the wheel spec), jiggle only on the controlled character at full rate, NPC jiggle simulated at reduced rate.
10. **Accessibility:** subtitles, text scaling, button opacity, left-handed mode, gyro on/off, haptics off by default. All in S03, all touch-settable.

## Our game on top — screen-by-screen summary table

| Lyra screen | Kept as-is? | Our change |
|---|---|---|
| S00 Splash | Skeleton kept | Own splash art + version stamp |
| S01 Initial loading | Rule kept exactly (`OnExperienceLoaded`) | + Roster/bone-map/profile preload, missing-model tolerance |
| S02 Main menu | Widget stack kept | Models / Lab / Library / World + Lyra modes |
| S03 Settings | Plugin kept | + Physics per character, touch, mobile presets, haptics off by default |
| S04 Experience select | Expanse + Convolution kept | + World / Fight / Lab / Life-sim cards |
| S05 Online/session | EOS pattern kept | Local-first on phone, online opt-in only |
| S06 Character select | **Does not exist in Lyra** | **Added: character wheel + list, Kiriko/Adri/Qhala first** |
| S07 Lobby/ready | Pattern kept | Roster check + profile-confirm badge, teams only for Lyra modes |
| S08 Level loading | Plugin kept | + Character/profile/Smart Object/animation load steps |
| S09 HUD | Extension-point pattern kept | Per-mode HUDs, wheel button, needs bar, jiggle tap targets |
| S10 Pause | Layer kept | + Switch Character, Roster/Save, Lab Preview |
| S11 Settings from pause | Same widget as S03 | Same, returns to pause |
| S12 Results | Pattern kept | Fight / day summary / lab test log, per mode |
| S13 Return to frontend | Flow kept | Explicit roster-saved confirmation |
| S14 Quit confirm | Dialog kept | Save-first prompt, Quit not default if unsaved |
| S15 Modals | Layer kept | + Model-missing, profile, save-failed, Content-missing dialogs |
| S16 Credits/legal | Pattern kept | + Per-model creator/licence lines |
| S17 Onboarding | **Does not exist in Lyra** | **Added: 4-step tour, skippable, re-playable** |

## What is NOT in this flow (deliberately)

- No Lyra shooter maps, weapons, bots, or UI art shipped as Jay's game. Lyra modes are kept as labelled sample modes in the Unreal lane only.
- No Lyra Content in the PWA. The PWA flow (gesture demo, jiggle/softbody labs, video viewer) is a separate lane with its own models (Western Heart GLBs), not a copy of Lyra.
- No paid/closed game content (Virt-A-Mate, Koikatsu, Honey Select, GTA, etc.) — patterns only, never files. See the parent's standing rule on this.
- No online requirement. No account sign-in required to open the game, pick a character, or play World/Fight/Lab/Life-sim locally.
- No auto-applied physics profile, anywhere in this flow.

## Project skeleton — what is in `lyra-mobile-project-skeleton/`

```
lyra-mobile-project-skeleton/
  README.md                          — status, version decision, build steps (Windows Editor)
  PhysiqueLabMobile.uproject         — own project, Lyra-pattern plugins, NOT Lyra's .uproject
  Config/
    DefaultEngine.ini                — GameInstance/AssetManager pattern, Enhanced Input, CommonUI
    DefaultGame.ini                  — game name, default maps (menu + world, as names, not .umap files)
    DefaultInput.ini                 — Enhanced Input mapping contexts (touch + gamepad, as data)
    Android/AndroidEngine.ini        — mobile scalability preset defaults (Low/Medium/High)
    IOS/IOSEngine.ini                — iOS preset defaults (same presets, iOS device profile names)
  Source/PhysiqueLabMobile/
    Public/                          — module + GameMode + Experience + CharacterWheel headers (skeleton)
    Private/                         — matching .cpp skeletons (skeleton, NOT compiled)
  Content/
    UI/WidgetSpecs/*.json            — one JSON spec per widget (S00–S17), NOT .uasset binaries
    Maps/MapSpecs.json               — level list (menu, world, lab, fight, life-sim, Lyra sample maps as names)
  Plugins/GameFeatures/
    PL_Fight/FeatureSpec.json        — Western Heart moves, Fight HUD, results
    PL_Lab/FeatureSpec.json          — Jiggle/Softbody/Ragdoll/Funnel/Face/Morph/Rig/Moveset/Video
    PL_LifeSim/FeatureSpec.json      — Clock/needs/Smart Objects/Yarn Spinner dialogue
    PL_World/FeatureSpec.json        — Living NPCs, roster/save, Smart Objects, world base v1
    PL_CharacterWheel/FeatureSpec.json — Wheel + list, switch flow, roster-save schema
```

**Explicitly NOT in the skeleton:** no `.uasset` files, no `.umap` files, no Lyra Content, no Lyra maps/weapons/characters, no compiled binaries, no Editor-generated files. Those are created in Unreal Editor on Windows, from these specs, once the version decision (5.3 vs 5.8) is made and Lyra Content is present where a Lyra sample mode is wanted. Claiming otherwise would be fake progress.

## Build steps (Windows Editor — Jay's step, not done here)

1. Decide version: `mhvnsnt/Lyra` as-is on UE 5.3, OR upgrade that project to 5.8 (Epic upgrade path, unattempted here).
2. Open the matching Unreal Editor (Windows; Aura 1.2.4 is Windows/macOS only, no Linux installer).
3. Create a new project from `PhysiqueLabMobile.uproject` in the skeleton, or import the skeleton's Config/Source/WidgetSpecs into a Lyra-based project — do NOT overwrite `mhvnsnt/Lyra` itself; Jay's game is a separate project that uses Lyra as a pattern/sample, not a fork edit of Lyra.
4. Create the UMG widgets from `Content/UI/WidgetSpecs/*.json` (CommonUI Activatable Widgets, one per spec), the maps from `Content/Maps/MapSpecs.json`, and the Game Features from `Plugins/GameFeatures/*/FeatureSpec.json`.
5. Set the startup map to the main-menu map, the GameInstance/AssetManager per `Config/DefaultEngine.ini`, and the Experience definitions per S04.
6. For Lyra sample modes only: ensure Lyra Content is present (from `mhvnsnt/Lyra`, UE 5.3, or from Epic/Fab for the matching version). Without it, S04 Lyra cards must show "Content missing — see lyra-linux-fix.md" (S15 dialog), not a broken mode.
7. Phone test: S02 menu, S06 wheel with 2+ characters, S09 HUD, S10 pause/switch, S12 results, on Android, at Low preset first, then Medium. Record FPS, touch misses, and character cap before calling any screen "mobile-optimized".

## Still needs Jay

1. **Version decision:** `mhvnsnt/Lyra` on UE 5.3 as-is, or upgrade to 5.8? This blocks every Editor step.
2. **Windows Editor machine:** Unreal Editor + Aura 1.2.4 cannot run on this Linux VM. Which Windows machine, and may Aura be installed there?
3. **Lyra Content claim (only if Lyra sample modes are wanted from Epic/Fab rather than from `mhvnsnt/Lyra`):** claim Lyra Starter Game free in Epic/Fab for the matching version, then Legendary/Launcher route per `lyra-linux-fix.md`.
4. **Phone test:** Android, Low preset first, wheel + switch + living NPCs, how many NPCs at once perform well.
5. **Roster confirmation:** first 4–8 characters (Kiriko, Adri, Qhala first) + per-character physics confirmation in Lab preview.
6. **Sign-ins gating roster models:** Sketchfab, TeraBox, Daz, BlendSwap — never bypassed.
7. **Exact Lyra widget/map names:** confirm in Editor against the Lyra version actually opened, and correct any `LYRA-PATTERN` screen in this document where the Editor shows a different name/flow.
