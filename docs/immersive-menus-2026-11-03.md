# Immersive menus — Physique Lab — 2026-11-03

Plain-language summary: every menu is now a big, picture-led screen that sits
over the live scene, with big buttons you can tap on a phone. Settings, Save
and Pause open as panels over the scene — you never get sent to a plain
words-only page for them. One button, "Immersive menus", opens the whole set;
`#immersive` in the address opens it straight away for checking.

New code: `lab/lab-immersive-menus.js` (original code, written for this app).
Loaded from `index.html`. Cache bumped to v38 in `sw.js` because served
files changed (a sibling lab had already taken v37 in the same window, so
this push went v37 → v38 and kept that sibling's assets). Existing labs were NOT replaced or duplicated: boot, live
minis, live menu, animation library, life systems, expansion, game start,
anatomy and top-five labs stay as they were, and this lab hands off to them
("Open in the app", "Load from this device", tab buttons) instead of copying
their work.

## The honest picture rule (kept, no exceptions)

- A live 3D model shows only where a real GLB is actually loaded.
- No file = a plain text card that says "No model yet". No figure, no purple
  ghost, no CSS silhouette, no mannequin, no other character's picture, no
  AI-made substitute picture.
- Served today, only Qhala has a file in the app (`examples/qhala/Qhala.glb`).
  Adri, original Kiriko, Daldri, Conduit, Melanie Hazelton, Jessy 2.0,
  Kasumi and Chun-li Summer are device-only files, so in the served app they
  correctly show "No model yet" until the user loads them from their device.
  Kiriko / Adri / Jessy renders that exist locally on Jay's device are NOT
  served and are NOT claimed as served art here. The separate missing-favorites
  download job (Qhala first, then Kasumi, Melanie, Chun-li Summer, Conduit,
  Daldri, one at a time) owns getting those files; this lab does not fake them
  while it runs.
- Favourite order everywhere: Adri, original Kiriko, Qhala, Daldri, Conduit,
  Melanie Hazelton, Jessy 2.0, Kasumi, Chun-li Summer.
- Technical detail lives in exactly ONE collapsed block, closed by default,
  on the Home screen. It is never the main view.
- Labels are plain and simple. Transitions between screens blend over
  about 0.35 seconds (inside the 0.25–0.5 s range used by the live menu).

## Per-menu authored status — all 24

| Menu | Art / live model | What works when you tap |
|---|---|---|
| Boot / Start | Full-screen gradient art background, picked character card | Play → Home; Start the story; Pick a character first |
| Main Menu (Home) | Full-screen art, Health/Magic/Stamina bars, compass strip, favourite cards | Pick a card, Play, Start story, Fight, Studio, Daily life; one closed technical block |
| Character Select | Favourite-order cards, team stars | Tap to pick; add up to 4 to a team; pose-show card; Fight now; story with this team |
| Studio / Maker | Art background, pose buttons | Stand/Walk/Sit/Wave/Dance/Fight pose set the current move; Eye view ↔ turn-around camera toggle; tap/drag/pinch/double-tap explained in plain words |
| Settings (panel over scene) | Panel over the live scene | Sound, brightness and bigger-buttons sliders, saved on this device |
| Save / Load (panel over scene) | Panel over the live scene | 3 slots, save the character + team + story step on this device, load a slot back |
| Pause (panel over scene) | Panel over the live scene | Keep playing, Settings, Save and load, Back home |
| HUD (On screen) | Bars, compass strip, map box, portrait name, heat label, frame counter | Turn with the slider, Get noticed / Hide and cool down, start/stop the 60 fps frame counter |
| Lab picker | Big picture buttons | Jiggle, Soft body, Ragdoll, Face, Cloth, Fight, Capture, Touch — each names its full lab in the app |
| Models | Favourite-order cards | Pick, Load from this device (opens the app's real file picker) |
| Collection / Library | Favourite-order cards + practice props card | Shows what is here vs "No model yet"; props already in the app named |
| Archive | Art background, big buttons | Opens the app's 2D demos and practice drills tabs |
| About | Art background | Plain explanation of the app and its open tools |
| Demos | Big buttons | Opens the app's demo tab (ragdoll, jiggle tower, zero-gravity) |
| Drills / Practice | Big buttons for 7 drills | Each drill names its practice notes in the app |
| Life-sim (Daily life) | Hunger/Energy/Fun/Friends bars | Eat, Rest, Play, Visit a friend — bars move and save |
| Fight | Selected character card, frame-data table | Fight starts the 60 fps counter (1 frame = 16.7 ms); move wheel with 8 actions; Start/Hit/Recover frames shown |
| Animation Library (Moves) | Move buttons, now-playing line | Idle breath, Blink, Walk, Run, Wave, Punch, Kick, Dance, Sit, Jump |
| Expansion Layers | Layer toggle buttons | Weather, Day and night, Crowd, Pets, Vehicles, Photo mode on/off, saved |
| Game Start / Tutorial Sandbox | Story steps, quest marks, missions, map, phone, switch | Maker-first, lifepath, optional practice cave, quest-mark tap, mission checkpoint retry + replay, character switch with off-screen state, world map fast travel to found places only, phone tabs, use-to-improve skills — see "Expanded flows" below |
| Video Downloader (Video saver) | Input + queue line | Adds a link to a device-only queue; the full saver lab handles the real file; nothing is uploaded or put in app files |
| Anatomy (Body) | Big buttons | Body layers screen; open the body lab in the app |
| Anatomy Layers | Layer toggle buttons | Skin, Muscle, Bone, Organs, Face muscles on/off, "on now" line |
| Top Five | Numbered favourite cards 1–5 | Full 9-name favourite order listed underneath |

## Expanded flows wired in this push (pattern-only, original code)

- Genshin / Star Rail pattern: menu characters idle live, pick a team of up to
  4, tap a quest mark (◆) to go to that story step. Wired: team pick on
  Select, quest marks on Game Start, idle sway on cards (the card panel
  sways gently — this is panel motion, not a drawn figure).
- Street Fighter 6 / Tekken 8 pattern: select is a live idle + pose show,
  the first action after select is a fight, frame data at 60 fps.
  Wired: pose-show card, "Fight now" straight from Select, fight screen with
  a live frame counter and a Start/Hit/Recover table in frames and ms.
- Baldur's Gate 3 pattern: making a character is the first big job, then a
  tutorial told inside the story (move, meet a companion, fight small foes,
  free a companion, reach the bridge, crash-land), then a first goal (find a
  cure, gather a party). Wired: maker-first story steps, story-told tutorial
  steps, "gather the party" as the first goal.
- Elden Ring pattern: make a character first, a first boss you are meant to
  lose to (or may win), wake in a graveyard, an optional practice cave, then
  the open world opens, with a first big unlock (a mount). Wired:
  creation-first, "skip the practice cave" choice, open-world unlock after
  the cave or the skip, Town as the first open-world goal.
- Cyberpunk 2077 pattern: lifepath + deep maker, then a short lifepath
  opening that teaches move/shoot/drive before the city opens. Wired: three
  plain original backgrounds (city / travelling / workshop), each leading
  into an opening that teaches move, aim, phone and drive.
- Skyrim Special Edition pattern (Jay owns it on Steam; pattern only, no
  files taken): compass strip, three-pool HUD (Health/Magic/Stamina), a
  four-part menu, categorised inventory + favourites, skills that improve
  by use, staged quest journal, world map + fast travel only to found
  places, eye-view ↔ turn-around camera, gated tutorial → open world.
  Wired: all of these, in plain labels, on HUD, Game Start and inventory.
- GTA V story pattern (story mode only; Online is out of scope): prologue
  that teaches by doing (move, aim, phone, drive on a GPS line), switching
  characters while the others live off-screen, rotating minimap + big map +
  GPS, wanted heat Searching → Cooling down → Clear, a phone with
  Contacts / Messages / Email / Camera, a hold-to-open radial wheel,
  mission chains with checkpoint retry and replay. Wired: all of these, in
  original wording, on Game Start, HUD and Fight. No GTA characters, places
  or story beats are copied — only the systems' shapes.
- Horizontal (more games, same layers) and vertical (deeper under each
  layer): camera modes (eye / turn-around), HUD presets (bars + compass +
  minimap), maker sliders via the existing maker labs, studio poses, daily
  needs, fight frame data, animation library, face via the existing face
  lab, save slots, collection order, anatomy layers, and menu navigation
  itself are all covered above as one connected set rather than separate
  text pages.

## Study sources — licence and pattern-vs-pulled split

LAWFUL ROUTE ONLY. "Pattern" means: an idea about flow, placement or layout,
rebuilt here in original code. "Pulled" means: code, art or files actually
taken into this repo. Nothing commercial was pulled.

| Source | Licence / status | Pattern taken | Pulled into this repo |
|---|---|---|---|
| Jay's own mhvnsnt/Lyra fork (Unreal 5.3) | UE-Only licence | Menu flow, settings-as-panel, character-select-to-play flow | NOTHING. Lyra menus/UI/assets stay in the Unreal lane; the PWA menus here are built from scratch as equivalents. No Lyra Content files copied. |
| Maaack Godot Template | MIT | Menu structure only | Nothing copied; structure rebuilt |
| gohud | MIT | HUD layout ideas (bars, compass, minimap) | Nothing copied; layout rebuilt |
| Godot 4 UI | MIT | Panel-over-scene layout | Nothing copied; layout rebuilt |
| Three.js viewer | MIT | Live 3D viewport idea (owned by existing viewer labs) | Nothing new; existing vendored viewer reused, not re-copied |
| Kenney UI Pack | CC0 | Big icon-button look | No PNGs claimed or copied — buttons here are CSS, not Kenney art |
| Blender / Rigify / Wiggle Bones | GPL | Rig and jiggle ideas (owned by existing labs) | Nothing new copied |
| MediaPipe | Apache 2.0 | Face-tracking idea (owned by existing face lab) | Nothing new copied |
| Rapier | MIT / Apache | Physics engine idea (owned by existing labs) | Nothing new copied |
| Fortnite, Sims 4, Skyrim SE, GTA V, Koikatsu, Genshin, Star Rail, SF6, Tekken 8, BG3, Cyberpunk, Elden Ring | Commercial — pattern only | Screen flow, button placement, camera blend, HUD layout, quest/mission/phone/wheel shapes as listed above | NOTHING. No files, code, art, logos, decrypted or extracted material, no leaked/ROM material, no paid purchases, no CAPTCHA solver or bypass. |

## Screenshots (headless, honestly labelled)

Headless-Chromium captures of this exact menu code, in
`~/workspace/immersive-menus-push/shots/` (local copies; the repo push is
text/code/docs only, so shots are NOT in the repo — see "What is not done"
for the live-tap step). Files: `boot-portrait.png`, `main-portrait.png`,
`main-landscape.png`, `select-portrait.png`, `fight-portrait.png`,
`gamestart-portrait.png`, `hud-portrait.png` — portrait 390×844, landscape
844×390. They were taken with Playwright's Chromium headless shell from a
local harness page that loads only `lab-immersive-menus.js`, so the
pictures show the real menu code, not a mock-up. (The Hatch Chrome binary
in this cell refused to start, blocked by its WebGL domain policy, so
Playwright Chromium was used instead — same menu code, same sizes.)
Where no model file is loaded the pictures honestly show the plain
"No model yet" card. A walkthrough stitched from these screenshots is
acceptable and must be labelled as screenshots, not a live tap recording.

## What is NOT done (no homework list — parent-side delegations)

- Live tap recording and real-phone test: NOT claimed here. Those need the
  parent / a live browser or a real phone, which this subagent cannot do.
- Real model renders for Adri, Kiriko, Daldri, Conduit, Melanie, Jessy 2.0,
  Kasumi, Chun-li Summer in the served app: NOT done here — owned by the
  separate missing-favorites download job, one at a time, Qhala first.
- Full 3D live minis inside this overlay: the existing live-minis / live-menu
  labs own live canvases; this lab hands off to them rather than duplicating
  a second viewer, so a served page without a loaded GLB shows text cards.
- GTA Online, paid content, and any commercial game content: out of scope
  by design, pattern only.

## Files landed

- `lab/lab-immersive-menus.js` (new)
- `index.html` (one script line added after `lab/lab-gamestart.js`)
- `sw.js` (cache → v38; new lab + this doc added to the asset list, sibling Lae'zel assets kept)
- `docs/immersive-menus-2026-11-03.md` (this file)
