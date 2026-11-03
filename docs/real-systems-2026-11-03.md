# Real systems — D-pad / poke / About / re-entry / save / switch / Play, 2026-11-03

Repo: `mhvnsnt/physics-playground-pwa` (private). Base: main HEAD
`35cbabe148fc0bb005fa7b5b4d2c116fe03ac93a` at first read, rebased onto `cf056f5e0e96c525421ac3823f4b8516e78f5380` after two sibling landings (a GLB landing and a models-entries push that already used cache name v49 for a different shell — hence v50 here, to avoid a service-worker cache-name collision). This push:
cache v50, text/code only, no binaries, no .glb in the sw shell,
no old menu file deleted or overwritten (v3/v4/v5/v6 intact), old
shell Library/Archive/About remain reachable, PR #41 untouched,
no workflow, branch-protection, or visibility change.

## Priority fixes first (headed check 2026-11-03 4:36–4:57 PM CST, live v48)

### 1. D-pad movement — root cause found in code, fixed

Before: repeated clicks, holds, and arrow keys never changed the
"Player at" readout, which stayed `0.0, 3.0` all session.
Trace (actual event path, not a guess):
- The on-screen D-pad lives in the v6 `worldpreview` window and
  calls `movePlayer(dx, dz)`, which is correct in isolation
  (chain test: clamp ±21, push-out to r2.2). But the "Player at"
  readout is built ONCE in `windowContent('worldpreview')` and
  `renderHud()` never refreshed it — so even a successful move
  left the readout stale. Re-entry then showed the true moved
  position, which looked like a second bug (see item 4).
- Arrow keys had NO handler anywhere: `lab.js` only handles
  keys 1/2/3 for camera slots, and v6 had no key listener, even
  though its header promised "on-screen arrows or keys".
- A held button fired one click only, so a 2 s or 25 s hold
  could not keep moving.

After (this push, `lab/lab-menus-v6-world.js`):
- HUD gains a `v6HudPlayer` span, refreshed by `renderHud()` on
  every move, so movement is visible even when the worldpreview
  window is not open; the window readout card is refreshed in
  place too (id `v6PlayerReadout`).
- D-pad buttons use pointerdown (move once + repeat every
  150 ms until pointerup/leave/cancel) with a click fallback for
  keyboard activation, guarded so one press never counts twice.
- A document arrow-key handler moves the player whenever the
  world is entered (labCtx set), regardless of which window is
  open; key repeat gives hold-to-move; typing in a text field
  is left alone. Guarded for the menus-v6 Node test's fake
  document (`typeof doc.addEventListener === 'function'`).
- Node proof: simulated clicks accumulate, clamp ±21 holds,
  push-out to exactly r2.2 from House 1, hold source present.
  Headed phone re-check is still owed — this is NOT claimed
  fixed on a phone until the parent sees "Player at" change.

### 2. 3D poke + Relationships poke — root cause found, fixed

Before: taps on the central figure and Relationships Poke for
Qhala left the hint unchanged and Affection/Trust at 50, while
proximity hints cycled normally (so proximity works, poke
registration does not).
Trace:
- Relationships cards printed hardcoded `affection: 50, trust:
  50` and the Poke button only called `renderHud()`, which never
  re-rendered the cards — so a poke that did increment internal
  counts was invisible.
- 3D tap raycast only the capsule figures. The gold capsule is
  hidden while a real model is present (`playerFigure.visible =
  !(labCtx && labCtx.model)`), and the loaded model itself was
  never a raycast target — so tapping the central (loaded)
  figure hit nothing.

After:
- `world.relationships[name] = { affection, trust, pokeCount }`
  starts at 50/50/0; `pokeFigure` adds +5 affection / +2 trust
  and the poke count; `talkTo` adds +3/+1 and the chat social
  effect. Relationship cards print the live numbers + poke
  count, and Talk/Poke re-open the active window + set a hint
  with the new numbers.
- 3D tap targets now include `labCtx.model`. Tapping the model
  pokes the player and, when the controlled character is a
  neighbour, that neighbour too, with a hint showing count,
  affection, and trust, and a window refresh.
- Node proof: poke Qhala → 1 poke, 55/52; second poke → 2 pokes,
  60/54; unknown figure rejected; relationships window shows
  the live numbers. Headed re-check still owed.

### 3. About link — fixed everywhere it misleads

Before: About "GitHub repo →" went to
`mhvnsnt/blend-physics-playground` (latest aaa118e).
After: it goes to `mhvnsnt/physics-playground-pwa`. Library
cards were checked one by one against this repo: the two cards
whose content actually lives here (`examples/quaternius`,
`docs`) now point here and are labelled "(this app)"; the
other seven cards keep pointing to the separate Blender repo
because that content does not exist in this repo (verified by
fetch failures at HEAD), and are now labelled "(separate
Blender repo)" so they no longer present that repo as this
app's repo. The TeraBox folder name
`/blend-physics-playground/...` is a folder path, not a GitHub
link, and is unchanged.

### 4. Re-entry position — preserved, and the mystery explained

Before: re-entering Live World v6 kept world id, frames, time,
money, and Picked Qhala, but "Player at" changed `0.0, 3.0` →
`-1.0, -5.0`. That change was the stale-readout bug in item 1
made visible: the first readout was stale at spawn, and the
fresh readout on re-entry showed the position the (invisible)
moves had actually reached.
After, belt and braces: every move and every world exit writes
`{ worldId, x, z }` to session localStorage
(`physiqueLabWorldPlayer`, never uploaded), and `enter()` for
the same world id restores it (clamped, before the town and
the player model are built, so both stand where the player
left them). A different world id would start at spawn; no such
id exists yet (the id is constant `physique-lab-world-1`).
Node proof: move → store → reset to spawn → restore returns
the moved position. Headed re-check still owed.

## Save / Load (original brief, after the four fixes)

New shared module `lab/lab-world-save.js` (loaded before
`lab/lab.js` in `index.html`, precached in sw v50):
- 3 slots in localStorage only (`physiqueLabWorldSaves`), never
  uploaded. Each slot: character name + served file path (null
  when no served file), player x/z, world clock, needs
  hunger/energy/mood (0..100, plus fun/social/comfort when
  present), timestamp. Creation clamps live values; loading is
  strict — corrupt JSON or an out-of-range stored need reports
  `corrupt-save`, never a silent fix-up and never an empty slot.
- Empty slots report `empty-slot`; the menu shows "No saves
  yet" only when all three are empty (a true empty state).
- A slot with no served file, or a file no Lab entry serves,
  fails with `no-served-file` / `file-not-served`.
- Save from the main menu (Save / Load → Save current game,
  and the menu Pause screen → Save game) and from in-world
  pause (v6 Pause → Save game) and from any empty slot in the
  v6 Saves window. Saving uses the first empty slot; full
  slots report `slots-full` instead of silently overwriting.
  The older roster lab (`lab/lab-save.js`) is untouched.
- Load (menu or v6 Saves window) sets the chain character,
  enters the same Lab world, verifies the Lab scene actually
  holds the saved character, and only then applies player,
  clock, and needs. A mismatch is a readable card with Retry /
  pick another character / load from device / back to menu —
  never a capsule world pretending to be the saved character.
- Needs now include `mood` (default 70) in the v6 world; Eat,
  Rest, Chat, and Play nudge it (+5/+10/+5/+15, clamped).

## In-world character switch

- v6 character-card Pick now calls `switchToCharacter`, not
  the old camera-only pick (that function is kept for its
  camera plan and its existing test). The switch calls
  `Lab.switchCharacter` (new in `lab/lab.js`): it loads the
  neighbour's served file into the Lab scene on demand, swaps
  the controlled body without reframing the camera and without
  moving the player (the v6 update loop snaps the new body to
  the player each frame), and updates the saved character name.
- No served file → plain "No served file for X — load from
  device", current body and selected character untouched, no
  capsule swap. A file that fails to load reports `load-failed`
  the same way.

## Play-to-world bridge

- Served Play: viewer load success now auto-enters the world
  (one-tap success path). The old second-tap "Open Lab world"
  card is gone. After entering, the bridge verifies the Lab
  scene holds the played character; on mismatch or on a world
  that never enters, it shows a readable card with the exact
  problem plus Retry, Back to menu, and Load from device.
- Viewer load failure keeps Retry + Load from device and gains
  Back to menu.
- Device-only Play: the device card is watched; if a device
  file actually loads in the viewer, the card says plainly that
  she is in the Models view but the Lab world needs a served
  file for her, so Play does not auto-enter a capsule world in
  her name. Buttons: pick another character, back to menu.

## Files changed (text/code only)

- `lab/lab-world-save.js` (new)
- `lab/lab.js` — chain `fileFor`, `Lab.switchCharacter`,
  `__labTest` modelFile/switchCharacter/servedFileFor
- `lab/lab-menus-v6-world.js` — D-pad HUD/hold/keys, poke +
  relationships, player persistence, save/load/switch, Saves
  window, Pause Save, needs mood
- `lab/lab-mainmenu-v2.js` — real Save / Load screen, menu
  save, save-load flow, Play auto-enter + verified failure,
  device-load watch
- `index.html` — About link, Library repo labels, world-save
  script before lab.js
- `sw.js` — cache v48 → v50 (via sibling v49, see header), world-save precached, still no
  .glb precached
- `e2e/real-systems.test.mjs` (new)
- `docs/stub-status-2026-11-03.md` (new, all 28 items)
- `docs/real-systems-2026-11-03.md` (this file)

## Tests (actual numbers)

- `e2e/real-systems.test.mjs`: 55 passed, 0 failed. It asserts
  the fixes AND the placeholder behaviour it must not show
  (old fixed 50/50 card, fake Save 1/2/3, demo saves text,
  second-tap Play card), and runs real v6 + world-save logic
  in Node: simulated D-pad clicks/clamp/push-out, poke
  counts + affection/trust, session restore, save round-trip,
  corrupt-slot handling, switch keep-position, switch refusal.
- `lab/menus-v6.test.mjs` (repo version, run against the new
  v6 file): 67 passed, 0 failed. One fix made during testing:
  the arrow-key listener is guarded for Node's fake document.
- `e2e/chain.test.mjs` (chain stage layout, new files as
  stage, pre-chain audit files): 28 passed, 0 failed.
- Nav-recovery test: not run verbatim, because two of its
  assertions encode the superseded behaviour (two-tap Play
  card, sw v47). Its still-valid assertions were re-checked
  against the new files and all hold: picker refresh, picker
  note + Retry, Open Lab world button, Lab/Studio enter the
  world, menusv6 enter + readable fallback, no emoji, sw v50
  with no .glb in the shell list.
- `node --check` passed on all changed JS files (lab.js,
  lab-mainmenu-v2.js, lab-menus-v6-world.js, lab-world-save.js,
  sw.js).

## Still NOT done (plain list, exact blockers)

- Headed phone verification of all four priority fixes and of
  save/switch/Play (bright menu → served character → Play →
  world → D-pad moves "Player at" → poke changes Affection/
  Trust → re-enter keeps position → save → load restores) is
  still owed: this agent cannot run a live browser, so the
  parent must run it after verifying Vercel serves the new
  commit + sw v50. Until that check is seen, nothing here is
  claimed fixed on a phone.
- Stub items still NOT WIRED are listed with blockers in
  `docs/stub-status-2026-11-03.md` (notably: gesture merge,
  video watcher/viewer, cloth/hair/active-ragdoll, Blender lane
  run, optimizer tool, asset-sources doc, Quaternius decision,
  Unreal/Aura presence).
- CI: PR #41 untouched (no workflow change, no merge, no
  branch-protection or visibility change). Its CI result is
  separate.
