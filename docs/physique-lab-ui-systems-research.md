# Physique Lab — Open / Free Full-Stack UI Systems Research
Research only, 2026-11-03. No purchases, no repo push, no commercial game files.
Rule applied: a kit is only called free when its licence was verified in a source page
in this search. Unverified = pattern-only, do not pull code until its LICENSE file is checked.

## 1. Godot 4 UI, in plain language

Godot's UI is built in, no extra purchase needed. Think of it as layers of paper
on top of the 3D world:

- **Control** = the base for every button, label, slider, panel and bar.
  You never use plain Control itself; you use its children.
- **CanvasLayer** = a transparent sheet pinned to the screen, not to the 3D
  camera. HUD goes on one sheet (layer 1), pause on a higher sheet (layer 10),
  loading on top (layer 100), so menus never get hidden behind the character.
- **Containers do the layout, not fixed positions.** VBoxContainer stacks
  things top-to-bottom (a menu), HBoxContainer left-to-right (a top bar),
  GridContainer makes a grid (inventory / character tiles), MarginContainer
  adds padding, TabContainer makes tabbed settings, ScrollContainer makes a
  long model list scroll on a phone. Never hard-code pixel positions — that
  breaks on different phone sizes.
- **Theme** = one saved style file (.tres) for fonts, colours and button
  shapes. Change it once, every screen changes. One button can override
  just its own size or colour without breaking the theme.
- **Settings saving** = ConfigFile saved to user://settings.cfg (volume,
  graphics, text size, key/gamepad bindings). Save/load for a game =
  save_slot / load_slot with a dictionary, or nodes in a save group.
- **Character select** in Godot is not a built-in screen — it is a pattern:
  a GridContainer/ScrollContainer of character cards + a 3D preview viewport
  (SubViewport) + a confirm button. The kits below give you the menu/saving
  shell; you build the character grid on top of it.

Sources: Godot docs pattern via
https://github.com/josphk/love-2-vibe/blob/HEAD/wiki/engines/godot/module-11-ui-menus.md
and https://github.com/wesleysalzer/gamecodex/blob/HEAD/packages/server/docs/godot-arch/guides/G9_ui_control_systems.md
Godot engine licence: MIT, verified in Godot docs
(https://docs.godotengine.org/en/4.0/about/complying_with_licenses.html).

## 2. Kits / templates — pull-in vs pattern-only

| Name | URL | Licence (verified?) | Categories covered | Pull in as code/pattern | Pattern-only / caution |
|---|---|---|---|---|---|
| Godot engine itself | https://github.com/josphk/love-2-vibe/blob/HEAD/wiki/engines/godot/module-11-ui-menus.md (guide); engine at godotengine.org | MIT — verified | All UI building blocks, HUD, menus, pause, settings, inventory grids | Code: built-in Control/CanvasLayer/Theme system. Use as the reference structure for every screen. | — |
| Maaack Godot Game Template (+ Minimal + Menus variants) | https://github.com/Maaack/Godot-Minimal-Game-Template ; full template https://github.com/Maaack/Godot-Game-Template (via Asset Library listing) | MIT — verified on GitHub repo page and Godot Asset Library | Main menu, options/settings menus, pause menu, credits, loading screen, persistent settings, level loader, win/lose screens, basic save, gamepad, music/UI-sound controllers | Code: BEST starting shell for Physique Lab menus. Copy main/options/pause/credits/loading + ConfigFile settings. | Watch: its plugin logo files (plugin_logo/logo.png) are CC BY-NC-ND 4.0 — replace before any sharing. Its saves are resource files; docs warn they can carry injected scripts — use JSON/dictionary saves for user files instead. |
| gohud | https://github.com/thruthesky/gohud/blob/HEAD/skills/gohud/SKILL.md ; repo https://github.com/thruthesky/gohud | MIT — verified in its skill doc | Main, pause, settings menus; inventories (slot grid); HUD (HP/MP/XP bars, quick slots, joystick, summon/choice columns); top/bottom/side bars, dialogs, sheets, drawers, popovers, forms, snackbars, swipe tabs, lazy lists, pull-to-refresh, swipe rows, date/time pickers; 7 runnable screen templates; 1,271 icons; touch-safe, safe-area aware | Code: pure GDScript addon at res://addons/gohud, Godot 4.7+. Best for phone HUD + inventory grid + bottom tab bar + virtual joystick in one kit. | Themes/presets are global — switching theme rebuilds screens. Check its own font note for CJK languages. |
| NeonPageController (Metapika) | https://github.com/metapika/neon-page-controller | GPLv3 — verified on Godot Asset Library listing | Page switching only: main menu, HUD, settings, dialogue, inventory pages via PageType enum + Page nodes + PageController | Code, with a GPLv3 caveat: fine for Jay's private-only use, but GPLv3 is copyleft — do NOT mix it into anything later published/distributed without a licence review. | Does NOT itself give you menus/HUD art or save/load — it only switches between pages you build. |
| Comedot | https://github.com/invadingoctopus/comedot | MIT — verified on its Asset Store page | Logo → main menu → options, input remapping, pause overlay, stat bars/counters, skill buttons, inventory/ability components (120+ components), save/load of preferences via config files | Code: MIT, Godot 4.8+. Useful as a component library, not a first choice — it is 2D-focused and much bigger than needed. | Confirm Godot version match (4.8+) before pulling. |
| crystal-bit godot-game-template | https://github.com/crystal-bit/godot-game-template (via https://github.com/rivendale/opensource/blob/HEAD/engines/godot.md) | NOT individually verified in this search — do not claim MIT | Scene changes with transitions, threaded loading (web fallback), audio/language/resolution/FPS settings in ConfigFile, localisation, CI builds + GitHub Pages deploy | Pattern only until its LICENSE file is opened. | No save-game system in its feature list. |
| bitbrain godot-gamejam | https://github.com/rivendale/opensource/blob/HEAD/engines/godot.md (summary) | NOT individually verified in this search — do not claim MIT | Settings, boot splash, menus, pause, JSON save of the Persist group, translations | Pattern only until its LICENSE file is opened. JSON-save pattern is the one to copy (safer than resource saves). | Its deploy workflow pins an external action — pin the version, do not use @master. |
| JSUI | https://orktes.github.io/jsui/ ; source github.com/orktes/jsui | MIT — verified on its site | Main menu, HUD, inventory, battle pass, scoreboard, dialogue, settings, loading, notifications, victory screens; runs in Godot 4 (GDExtension), Unity 6, browser/WASM, own C/C++ renderer; React Native-style UI, QuickJS + Yoga layout + Skia paint | Code, cross-engine option: write UI once in React Native style, ship it in Godot and on the web. Attractive for phone + web + engine parity. | Newer, smaller ecosystem than plain Godot UI. Evaluate with one screen first; do not adopt for the whole app on day one. |
| Rive runtimes (Unity/Unreal/C++) | https://uat.rive.app/game-ui | MIT for the runtimes — verified on that page (editor files are a separate matter) | HUDs, menus, inventories, characters, lists, state machines, data binding (health/ammo/inventory), responsive layouts, joysticks | Code/pattern: animated vector UI that plays the same in each engine. Good for polished animated menus/HUD if Jay wants motion design. | Rive is a design tool + runtime, not a ready-made menu template — Jay still designs every screen. Do not confuse runtime licence with asset licence. |
| Unreal UMG + Common UI (built into Unreal) | Pattern docs: https://github.com/pagemastr/unreal-engine-skills/blob/HEAD/skills/umg-and-slate/SKILL.md and https://github.com/osseous/skills/blob/HEAD/skills/unreal-engine/references/umg-slate.md | Built into Unreal Engine (not a separate MIT/Apache/CC0/GPL kit) — use under Jay's existing Unreal/Epic access | Widget Blueprints, Canvas/Horizontal/Vertical/Overlay boxes, buttons, text, images, progress bars, lists; Common UI adds activatable-widget screen stack, back navigation, input routing (only top screen gets input), gamepad/touch/mouse handling, style assets, MVVM data binding (UE 5.1+) | Pattern + engine code: this is the Unreal-side equivalent of Godot's Control system. For Unreal, build screens as CommonUI activatable widgets on a stack — that is the Lyra-style production pattern. | No free full menu/HUD template verified here for Unreal. Do NOT pull paid Fab/itch kits (see Excluded). The screen list below is the spec to rebuild in UMG/Common UI. |

### Excluded (paid / unverified as free — pattern only, never pulled in)
- Juliusschmidt Godot Menu & Settings Kit — paid bundle on itch
  (https://juliusschmidt.itch.io/godot-menu-settings-kit): main/pause/options/
  save-slots/rebinding, but paid, so excluded. Its feature list is a useful
  checklist only.
- Dark UI Kit + Unreal Project (IndigoLay, itch) — paid, 13+ screens
  (start/settings/inventory/HUD/radial/map/results). Checklist only.
- Rally Multiplayer Lobby Kit (Fab) — paid, CommonUI menu system. Checklist only.
- Ink & Brush Dojo fighting UI kit (itch) — paid art pack. Checklist only
  for fighting HUD categories below.
- muakbank_zombie Godot project — its README shows a complete screen list
  (Title, CharacterSelect, LevelSelect, HUD, PauseMenu, Settings, GameOver,
  Credits) but its licence was NOT verified here, so structure only, no code.

## 3. Web / Three.js UI patterns (Physique Lab style)

| Pattern | How it works on phone + web | Licence / pull-in |
|---|---|---|
| Three.js core | WebGL/WebGPU 3D in the browser, no plugin. GLTFLoader loads .glb, MeshStandard/Physical materials, OrbitControls for rotate/pan/zoom. | MIT — verified. Pull in as code. |
| React Three Fiber (R3F) | Declarative React version of Three.js: <Canvas>, useFrame, useGLTF, Html (DOM labels anchored to 3D), Center/Bounds to auto-fit a model. | MIT — verified in R3F skill doc. Pull in as code if the web app is React. |
| drei helpers (OrbitControls, Environment, useGLTF, Text, Float, ScrollControls) | OrbitControls = drag to rotate, pinch to zoom, two-finger pan on touch. Environment = HDRI lighting presets. Center/Bounds = frame any character. | MIT per pmndrs ecosystem, but NOT separately re-verified from drei's own LICENSE in this search — open drei's LICENSE before pulling, then pull in as code. |
| Bottom tab bar + model list (app shell) | Bottom bar: Lab / Characters / Items / Worlds / Studio / Settings. Each tab is a screen, not a page reload. Model list = scrollable cards (thumbnail, name, tag, favourite star); tap a card loads that GLB into the viewer; long-press/swipe row = favourite, duplicate, delete. Keep the 3D canvas full-screen behind the UI, panels as overlays/sheets, not separate pages. | Pattern (no licence needed — it is a layout, not code). Build with plain HTML/CSS or any MIT UI code; do not copy a commercial app's art. |
| Lab pickers | Picker = a sheet/drawer with sections: character, outfit/morph, pose/animation, prop, environment, lighting. Each section is a horizontal swipe row of chips/cards. Changing a chip swaps the model/prop or morph live, without leaving the viewer. | Pattern. Same as model list above. |
| Touch gestures (phone-first) | 1 finger drag = orbit/rotate character. Pinch = zoom. 2 finger drag = pan. Tap = select/tap-interact on a body part or prop. Double-tap = reset camera. Swipe left/right on a card row = next/previous character. Touch targets at least 44×44 px. OrbitControls already handles rotate/pinch/pan; tap-select needs raycasting (Three.js Raycaster / R3F events) on top of it. | Pattern + Three.js/R3F code above. Gesture libraries were not licence-verified here, so implement gestures with native touch events / OrbitControls rather than adding an unverified gesture library. |
| Performance rules for phone web | Cap model size, compress textures, bake lighting where possible, lazy-load the 3D bundle (do not block first paint), lower quality on older phones, recover from WebGL context loss. | Pattern from Three.js mobile guides. |

## 4. Life-sim / Sims-style UI categories — PATTERNS ONLY
No Sims code, art or assets are pulled in. These are category names to copy as
screen/panel ideas, rebuilt from scratch:

| Category | What it shows in Physique Lab terms |
|---|---|
| Needs / motives | Bars for the character's current state (energy, mood, comfort, etc.). Keep as small bars + numbers, never colour-only — add labels for accessibility. |
| Schedule / time | Day/time control, pause, speed (pause / normal / fast), action queue (what the character will do next, in order). |
| Relationships | List of other characters met, with portrait, name, relationship level and type (friend / household / romantic filters). Tap a row for details. |
| Inventory (personal) | Grid of items the character carries; tap for detail, equip/use, move to household storage. |
| Household inventory / collection | Items not placed, plus a Collection view (sets completed, items found, progress per set). |
| House / world (Build-Buy) | Lot info, room/function sorting for props, place/move/delete props, save a room/world to a library. In Lab terms: environment picker + prop placement. |
| Create-a-character | Appearance, outfit categories, traits, aspirations/goals, starting relationships. In Lab terms: character select + morph/outfit/shape-key panel. |
| Skills / career | Skill list with level + progress to next level; career/schedule panel with work time and daily tasks. |
| Photo / video studio | Camera mode, pose picker, capture screenshot/video, save to a gallery, share/export locally. This maps directly to Jay's requested studio tab. |
| Notifications / moodlets | Short status chips explaining why a mood/need changed ("just exercised", "tired"). |

## 5. Fighting / sandbox HUD categories — PATTERNS ONLY
No commercial fighting-game code or art is pulled in. Rebuild these as HUD widgets:

| Category | What it shows |
|---|---|
| Health | Mirrored P1/P2 bars with fill, damage-trail (ghost) bar, recoverable portion, critical/low-health state. |
| Stamina / meter | Stamina bar, super/meter segments (levels 1–3), guard gauge (+ broken state), stun gauge, burst gauge. |
| Portraits + names | Character portrait frame, name plate, round markers (won / lost / perfect / draw). |
| Timer + score | Round timer in the centre, score/stocks, combo counter (HIT/HITS, Counter!, Punish!, Reversal!, Guard Break!, Parry!). |
| Damage numbers | Floating numbers on hit (rise ~1.5 s and vanish, value cuts, never counts up); combat log as the quiet text version of the same events. |
| Moveset / frame data (training view) | Move list, input icons (QCF/QCB/DP/charge/360-style), frame-meter pips, damage panel, startup/active/recovery frames, on-hit/on-block advantage. This is a training-mode panel, not a HUD element during normal play. |
| Announcer / results | Round 1/2/3, READY / FIGHT / K.O. / Time Up / Perfect / Draw banners, winner banner, match-stats panel, rematch/continue. |
| Sandbox extras (for Lab, not versus) | Pose/animation picker, physics toggles (jiggle on/off, strength), slow-motion, camera presets, record/play, reset pose. These sit in a bottom sheet, not in the versus HUD. |

## 6. Recommended pull-in order for Jay's private build
1. **Maaack (MIT)** — main/pause/settings/credits/loading/save shell. Private use, replace the CC BY-NC-ND logo.
2. **gohud (MIT)** — phone HUD, inventory slot grid, bottom/top bars, joystick, tabs/lists. This is the closest single kit to "phone + HUD + inventory".
3. **Three.js (MIT) + R3F (MIT)** — web viewer: OrbitControls gestures, GLB loading, model list + lab picker shell. Verify drei's LICENSE, then add it.
4. **NeonPageController (GPLv3)** — only if a single page-switch controller is wanted, and only with the GPLv3 note kept in THIRD_PARTY.md. Skip if Maaack/gohud already cover switching.
5. **Unreal side: UMG + Common UI** — rebuild the same screen list as activatable widgets; no paid template needed. Use JSUI (MIT) only if one UI codebase for Godot + web + Unreal is worth its learning curve.
6. **Patterns only** — Sims categories (§4) and fighting HUD categories (§5) as screen specs, built from scratch in whichever engine shell is chosen.

## 7. What was NOT verified / still needs a check before code is pulled
- crystal-bit and bitbrain licences (open their LICENSE files first).
- drei's own LICENSE file (expected MIT, not re-verified here).
- Any Unreal Fab/itch template (all found here were paid — excluded).
- No CC0 UI kit covering all categories was found in this search; CC0 items
  here are limited to the general rule (Godot/Maaack/gohud/Three.js are MIT,
  NeonPageController is GPLv3). Do not label anything CC0 without a source page.
