# Teardown — Fortnite / Lyra Starter Game — Lawful, Pattern-Only

**Scope and lawful route — read first.**
This is research + patterns + an own-code rebuild. It does NOT copy, extract,
reproduce, or claim to reproduce any commercial Fortnite file, Lyra Content
asset, code, art, sound, map, or character. No game file was opened, extracted,
or copied for this doc. No paid purchase, no sign-in, and no live browser
session was used — only public web search snippets and general, publicly
described game-system patterns.

Lyra is an Unreal Engine sample. Its licence is UE-Only in the task brief:
Lyra work belongs in the Unreal lane only. **Never copy Lyra Content into the
Physique Lab PWA.** The PWA side of this doc is therefore a *pattern
equivalent* written from scratch in web code — same kind of menu flow, same
kind of HUD rule — with none of Lyra's assets, widgets, or code.

**Plain-language summary:** Fortnite/Lyra shows how a polished game gets you
from “press start” to “playing” without getting lost: one front menu, one
choice of what to play, one waiting room (lobby) where your character stands
in the background, clear buttons during play, and a pause menu that always
lets you get out safely. Physique Lab can borrow that *shape* — not the art,
not the code — and use it to make its 24 labs feel like one game instead of
24 separate pages.

---

## 1. How the system works, step by step

### 1A. Boot → front menu → mode select → lobby → play → pause

Plain words first, then the technical name for the same step.

1. **Boot / splash.** The game loads, shows a logo/loading state, then a
   “press a button to continue” start screen.
   *Technical:* an initial map loads, then an async “experience” load begins.
   Gameplay must NOT start at level load — it starts only when the
   experience-loaded event fires. This matters: a loading spinner is not
   “ready”, and buttons must stay disabled until the ready event arrives.
2. **Main menu (front end).** A character or scene stands in the background
   while menu panels sit on top. Main choices are, in order: Play, and
   secondary choices such as Locker/customise, Settings, and Quit/Exit.
   *Technical:* a FrontEnd experience + a lobby-background map. The menu is a
   stack of activatable panels: only the top panel takes input, panels below
   stay visible but dimmed/inactive. Going “back” pops the top panel, it does
   not reload the whole menu.
3. **Mode select (experience selection).** The player picks *what kind of
   session* to enter — e.g. a solo practice map, a team match, or a creative
   sandbox — from a list of cards. Each card shows a name, a short
   description, and player-count/type tags.
   *Technical:* a “user-facing experience definition” is a data record, not a
   level: `{ id, title, description, mapId, pawnDataId, actionSets[], tags[] }`.
   Selecting a card only *chooses the record*; starting it loads its map and
   its action sets (extra abilities, HUD pieces, input bindings).
4. **Lobby / waiting room.** Before play starts, the player sees their
   character, their party/teammates if any, the chosen mode, and one big
   “Ready / Start” button. Changing character or settings here does not
   cancel the mode choice.
   *Technical:* lobby state is separate from gameplay state. Lobby data is
   `{ modeId, characterId, partyIds[], ready: boolean }`. “Ready” flips a flag;
   the host/session start is a separate step that checks every ready flag.
5. **Countdown / loading into play.** A short countdown or loading bar runs,
   then control is handed to the player character.
   *Technical:* on experience-loaded, spawn the pawn from Pawn Data, apply
   input config, attach the HUD layout, and only then enable player input.
   Input before this point is a bug, not a feature.
6. **In play — HUD.** While playing, the screen shows only what the player
   needs right now (see §2). Nothing from the menu stays on screen except a
   small pause/settings affordance.
7. **Pause (Escape menu).** Pressing pause freezes or suspends play input,
   shows a panel over a dimmed game view, and offers: Resume, Settings,
   and Quit/Leave (back to lobby or main menu). Resume must return to the
   exact state before pause — same character, same position, same lab.
   *Technical:* pause pushes a menu panel and suspends the gameplay input
   mapping context while keeping a separate UI input context active. Quit
   tears down the session in order: leave session → unload experience →
   load FrontEnd experience → show main menu. Skipping a step leaves stale
   HUD/input behind, which is the classic “menu buttons do nothing” bug.
8. **Settings.** Settings are grouped by tabs, typically: Video/graphics,
   Game, Audio, Accessibility, Input/Controls, Controller, Account. Every
   change is previewable, reversible, and saved per profile, not per session.
   *Technical:* a settings record `{ video: {...}, audio: {...}, input: {...},
   accessibility: {...} }` persisted to local storage/profile, applied on
   load, with a “reset to defaults” action. Never store a setting only in
   memory — a reload must not silently lose it.

### 1B. Buttons and HUD elements, in play

| Screen element | Plain meaning | Rule it teaches Physique Lab |
|---|---|---|
| Health bar (+ shield/armour bar above or beside it) | How much damage you can take | One primary status bar, always in the same corner, never moves between labs |
| Hotbar / inventory slots (numbered) | What you are holding, what you can switch to | Numbered, visible, selectable slots — not a hidden menu |
| Minimap / compass | Where you are and which way you face | A small orientation aid that never blocks the character |
| Interaction prompt (“Press E / Tap to interact”) | Something nearby can be used | Prompts appear only when in range, disappear when out of range |
| Kill feed / event feed | What just happened, briefly | Short-lived lines, newest on top, auto-fades — no permanent clutter |
| Timer / round info | How long is left, what phase you are in | Phase label + time, e.g. “Lobby”, “Playing”, “Paused” |
| Reticle / crosshair | Where an aimed action will land | Centre-screen only during aimed actions; hidden in menus/inspect |
| Damage / feedback numbers and flashes | Your action had an effect | Every action gets immediate visual feedback within one frame/tick |
| Pause button (small, corner) | You can always stop safely | Present on every gameplay screen, not only on the main menu |

### 1C. Camera behaviour

- **Third-person follow (default in Lyra/Fortnite-style play):** the camera sits
  behind and slightly above the character's shoulder, follows smoothly, and
  never snaps. Looking around rotates the camera around the character; moving
  moves the character, not the camera target.
- **Aim/zoom:** aiming narrows the view slightly and steadies it; releasing
  aim returns to the normal follow distance. No jump-cut between the two.
- **Menu/lobby camera:** a slow, fixed or gently orbiting shot of the
  character on a simple background. The camera does not need player input
  here — it is a showcase, not gameplay.
- **Inspect/close-up:** when inspecting, the camera moves to a fixed framing
  of the subject and orbit input rotates *around the subject*, not around
  the world. Leaving inspect returns to the previous camera, not to a
  default reset.
- *Technical pattern:* a Camera Mode record
  `{ distance, heightOffset, shoulderOffset, fieldOfView, lagSpeed,
  collision: "pull-in-near-obstacles" }`. Switching modes blends
  (`blendTimeSeconds`, e.g. 0.25–0.5) instead of cutting. Camera collision
  pulls the camera closer when a wall would block it, rather than letting
  the camera clip through geometry.

### 1D. Data flow (own-code description, no Lyra code)

```
User taps Play
  → choose ModeRecord (id, map, pawn, actionSets)
  → lobby state { modeId, characterId, ready }
  → Start: load experience (async) → onLoaded:
      spawn pawn → apply input config → attach HUD layout → enable input
  → during play: input events → abilities/actions → state change
      → HUD updates from state (never the reverse)
  → Pause: push panel, suspend gameplay input, keep UI input
  → Resume: pop panel, restore gameplay input
  → Quit: leave session → unload → FrontEnd experience → main menu
Settings: load profile → apply → any change writes profile immediately
  → a reload re-applies the same profile
```

Golden rule: **state is the source of truth; the HUD only displays it.**
If a button changes the HUD without changing state, a reload will “undo”
it — that is a stub, and this spec forbids it.

---

## 2. What Physique Lab already has

From the task brief (not re-verified in this session — taken as given):

- A Physique Lab PWA with 24 labs, including: inspect, jiggle, softbody,
  face, morph, rig, mocap, moveset, fight, collection, touch, save, biomech,
  showcase, originalviewer, videodownloader, and others in the 24.
- A main-menu lab with boot, main menu, character select, HUD, settings,
  save-load, and pause.
- Favourites, in order: Adri, original Kiriko, Qhala, Daldri, Conduit,
  Melanie, Jessy, Kasumi, Chun-li Summer.
- A Lyra UE 5.3 fork (mhvnsnt/Lyra), Unreal lane only, UE-Only licence.

What that already covers, mapped to §1: boot → menu → character select is
the FrontEnd pattern; HUD/settings/save-load/pause are the in-play shell;
collection is the locker equivalent; showcase/originalviewer are the lobby-
camera equivalent; touch is the interaction-prompt equivalent.

---

## 3. What is missing (gaps, not blame)

1. **A real mode-select step.** Labs are listed, but there is no single
   “choose what kind of session” card list with a description, player/session
   type, and a Ready/Start gate, as in §1A step 3–4.
2. **A lobby that holds state.** Character select currently does not, on the
   evidence in the brief, hold a separate lobby record (`modeId +
   characterId + ready`) that survives a settings change without losing the
   mode choice.
3. **A consistent HUD contract across labs.** HUD elements move or vanish
   between labs; there is no stated rule for which corner holds status,
   which holds the pause button, or when prompts appear/disappear.
4. **Camera-mode blending.** Inspect/orbit vs. follow/play cameras are not
   described as blended Camera Mode records with distance/offset/FOV/lag.
   A cut instead of a blend, or a camera that clips, breaks the feel.
5. **Pause that guarantees return.** Pause exists, but the spec here requires
   proof: resume returns to the exact lab, character, pose, and camera —
   and quit tears down in order (leave → unload → menu) with no stale HUD.
6. **Settings that persist and reset.** Settings exist, but the missing proof
   is: change → reload → same value; plus a working “reset to defaults”.
7. **Event feed / feedback discipline.** No stated short-lived feed rule
   (newest on top, auto-fade) for actions such as “saved”, “pose applied”,
   or “physics toggled”.

None of these gaps requires any Fortnite/Lyra file. All are closable with
own web code (PWA) or own Unreal code (Unreal lane), separately.

---

## 4. Own-code rebuild spec — no dead stubs

Every item below must ship with: (a) working code, (b) a visible UI element,
(c) a persistence or state check, and (d) a test the builder can run. If any
of (a)–(d) is missing, the item is NOT done — mark it “in progress”, never
“done”.

### Spec F1 — Mode Select (pattern: User-Facing Experience Card)

- **Pattern name:** Experience Card Select.
- **Parameters:** `id` (string), `title`, `description` (1–2 lines, plain
  words), `labId` (which Physique Lab it opens, e.g. `fight`, `inspect`,
  `showcase`), `sessionType` (`solo | practice | showcase`), `characterIds[]`
  (allowed favourites; empty = all), `tags[]`.
- **Maps to:** main-menu lab (PWA) and, in the Unreal lane only, a new
  own Experience Definition that references only own content.
- **Behaviour:** cards in a grid; tapping a card selects it (highlight +
  description panel); tapping Start only works when a card AND a character
  are selected. Start writes `session.modeId` and moves to Lobby (F2).
- **Acceptance test:** select card → reload page → card still selected
  (session storage); Start with nothing selected shows a plain-words hint
  (“Pick a lab first, then a character”) and does not open a blank lab.

### Spec F2 — Lobby (pattern: Ready-Gated Lobby)

- **Pattern name:** Ready-Gated Lobby.
- **Parameters:** `modeId`, `characterId`, `ready` (boolean),
  `cameraMode: "showcase-orbit"`.
- **Maps to:** character select + showcase labs.
- **Behaviour:** shows the chosen character in a slow showcase orbit, the
  mode card, and one big Start button that is disabled until `ready` is
  true. A “Ready” toggle flips `ready`; changing character or opening
  settings does NOT clear `modeId`. Start loads the lab (F1's `labId`) with
  that character.
- **Acceptance test:** pick mode → open settings → close → mode still shown;
  Start disabled until Ready; after Start, the lab opens with the same
  character, not a default.

### Spec F3 — HUD Contract (pattern: Fixed-Corner HUD Layout)

- **Pattern name:** Fixed-Corner HUD Layout.
- **Parameters:** `statusCorner: "top-left"`, `pauseCorner: "top-right"`,
  `slotsCorner: "bottom-centre"`, `feedCorner: "top-right-below-pause"`,
  `promptRule: "in-range-only"`.
- **Maps to:** every lab's HUD; the main-menu lab owns the layout file so
  labs do not invent their own corners.
- **Behaviour:** status (character name + active physics state), pause
  button, numbered slots, and feed are in the same place in every lab.
  Prompts appear only when an interaction is in range/available and vanish
  otherwise. HUD elements are driven from state (see §1D).
- **Acceptance test:** open three different labs in turn; screenshot/check
  that status, pause, and slots are in the same corners in all three.

### Spec F4 — Camera Modes (pattern: Blended Camera Mode)

- **Pattern name:** Blended Camera Mode.
- **Parameters:** `distance`, `heightOffset`, `shoulderOffset`, `fov`,
  `lagSpeed` (0 = snap, higher = smoother; use a value that feels smooth
  but responsive, e.g. a 0.25–0.5 s blend), `blendTimeSeconds`,
  `collision: "pull-in"`.
- **Modes to ship (own names):** `follow` (play), `showcase-orbit` (lobby),
  `inspect-orbit` (inspect lab), `face-closeup` (face lab).
- **Maps to:** inspect, showcase, originalviewer, fight, moveset labs.
- **Behaviour:** switching modes blends over `blendTimeSeconds`; orbit input
  rotates around the subject; leaving inspect returns to the mode that was
  active before inspect, not to a hard-coded default.
- **Acceptance test:** switch follow → inspect → follow; camera never
  jump-cuts and never ends up inside the character; record a short screen
  capture as visual proof (movement, not a text chart).

### Spec F5 — Pause Stack (pattern: Activatable Panel Stack)

- **Pattern name:** Activatable Panel Stack.
- **Parameters:** `stack[]` (panel ids, top last), `suspendGameplayInput:
  true` on pause, `restoreOnResume: true`.
- **Maps to:** main-menu lab's pause + settings.
- **Behaviour:** Pause pushes `pause` onto the stack and suspends gameplay
  input; Settings pushes `settings` on top of `pause`; Back pops one panel.
  Resume pops all panels and restores gameplay input and the exact prior
  lab/character/pose/camera. Quit pops all, tears down in order
  (leave → unload → menu), and shows the main menu with no leftover HUD.
- **Acceptance test:** pause mid-pose → open settings → change a value →
  Back → Resume → same pose and camera; Quit → main menu with no HUD
  elements left on screen.

### Spec F6 — Settings Profile (pattern: Persisted Settings Profile)

- **Pattern name:** Persisted Settings Profile.
- **Parameters:** `video: { quality: "low|medium|high|auto", }`,
  `audio: { masterVolume: 0–100, muted: boolean }`,
  `input: { touchRotate: boolean, tapToInteract: boolean }`,
  `accessibility: { largeText: boolean, reducedMotion: boolean }`.
- **Maps to:** settings in the main-menu lab; applied by every lab on load.
- **Behaviour:** every change writes immediately; reload re-applies; a
  “Reset to defaults” button restores defaults and writes them too.
- **Acceptance test:** change volume + quality → reload → both values
  unchanged; Reset → defaults shown after reload.

### Spec F7 — Event Feed (pattern: Fading Event Feed)

- **Pattern name:** Fading Event Feed.
- **Parameters:** `maxLines: 5`, `fadeAfterSeconds: 4`, `newestFirst: true`.
- **Maps to:** save, touch, fight, moveset labs (any action that needs
  confirmation).
- **Behaviour:** each action posts one plain-words line (“Saved.”, “Pose
  applied.”); lines fade after `fadeAfterSeconds`; the feed never blocks
  taps on the character.
- **Acceptance test:** do three actions; three lines appear newest-first
  and fade; tapping the character still works while a line is visible.

### Spec F8 — PWA vs. Unreal split (licence guard)

- **PWA lane:** F1–F7 implemented in own web code only. No Lyra asset, class
  name, widget, or file is copied in. Names above are generic pattern names.
- **Unreal lane only:** an own Experience Definition / Game Feature Plugin
  may be created in the mhvnsnt/Lyra fork, referencing only own maps and
  own content, under the UE-Only licence. That lane is a separate job; it
  does not feed files back into the PWA.
- **Acceptance test:** a file search of the PWA tree finds no Lyra Content
  path and no Fortnite asset name; the Unreal job lists only own assets.

---

## 5. What could NOT be verified — do not invent

- The exact current Fortnite button order, season names, shop/locker item
  names, and matchmaking details were NOT verified: no live game, no
  sign-in, and no live browser session were used, and public search snippets
  do not settle them. This doc therefore describes the stable *pattern*
  (menu → mode → lobby → play → pause), not a current-season walkthrough.
- Exact Lyra widget/class internals beyond the publicly described
  Experience / FrontEnd / Camera Mode concepts were NOT verified from
  source here. Where this doc gives a Lyra technical term, it is the public
  concept name, not a claim that a specific Lyra file was inspected.
- Whether Physique Lab's existing HUD/settings/pause already pass the
  acceptance tests in §4 is NOT verified in this session: the brief states
  those features exist, but no repo or live PWA check was in scope for this
  teardown task. The parent agent should run F1–F7 acceptance tests against
  the real build before marking any gap “closed”.
- Favourite-character file state (downloaded, rigged, textured) was NOT
  re-checked here; favourites are taken from the brief as given.

## Sources consulted (public search only)

- Public Lyra Experience / FrontEnd notes: https://x157.github.io/UE5/LyraStarterGame/Experience/
- Public Lyra FrontEnd customisation notes: https://x157.github.io/UE5/LyraStarterGame/How-To-Customize-Lyra-FrontEnd
- Public Fortnite HUD element list (Creative HUD Controller description):
  https://fortnite.fandom.com/wiki/HUD_Controller
- General Fortnite mode/settings chapter outline (search snippet only, not
  treated as a current-season source).
