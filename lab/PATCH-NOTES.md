# Live-fix — world stream patch notes (agent: world)

Patched files (in `~/workspace/live-fix/world/`):
- `lab-menus-v6-world.js` — patched copy of `lab/lab-menus-v6-world.js` @ main `a8d580ae`
- `lab.js` — patched copy of `lab/lab.js` @ main `a8d580ae`

## Root causes found (read from the code on main)

1. **P0-2 swap never fires — the roster points at files that do not exist.**
   `LIFE_ROSTER` listed the 28 HELD PR #50 GLBs (`Qhala_ual_phone.glb`,
   `Adri_study_phone.glb`, …). None is in the repo (Jay has not decided
   on them). Every featured load 404'd, the error path set a 2 s retry,
   and the cycle spun forever without ever showing a character.
2. **P1-6/P1-7 frozen world — two stacked causes.**
   (a) `lab.js` `animate()` returned early unless the Lab tab panel was
   the active tab. The default tab is Models, so once the player left
   the Lab tab, `activeLab.update(dt)` never ran: no `world.tick()`,
   no clock, no NPC walks, no life-cycle advance.
   (b) `renderHud()` was only ever called from button/key handlers, so
   the clock text and the "Loading world… step 1 of 3" line sat stale
   for minutes even when the world had entered fine. (The Up press in
   the playthrough called `_refreshHud()` — that is why the text
   flipped only then.)
3. **P1-2 Talk was numbers-only** — `talkTo()` bumps Affection/Trust
   and the buttons printed only those numbers; no dialogue text exists
   anywhere in the world UI.
4. **P1-3/P1-4 no Act/Gift** — no Act or Gift button exists in the
   world UI (the staged island-interaction module has them; the live
   world never mounted them).
5. **P1-1 look-first already wired (world side).** The People window
   has separate Focus (camera fly) and Switch (embody) buttons, and
   clicking a card focuses without switching; the Character Select
   window has separate "Focus <name>" vs "Switch to <name>" /
   "Start as them". No change needed on this side; the menu-side
   select is the other agent's stream.

## Changes

### `lab-menus-v6-world.js`
- **LIFE_ROSTER repointed (P0-2).** 11 entries, all verified present in
  the repo git tree on 2026-11-05: Adri (`examples/adri/Adri.glb`,
  noClip) → Kiriko (`examples/kiriko/Kiriko.glb`, noClip) → Lae'zel
  (`laezel_real.glb`, real 5.0 s clip) → Build-A-Bod Female →
  GoldenThumbs (both `AUTHORED_step_sway_loop`, real 2.833 s) → Pond
  (`PondStep`) → Daldri, Conduit, Kasumi, Jessy 2.0, Scarlett (noClip).
  Qhala is OUT of the rotation (PARKED per Jay; her only served clip
  is the measured T-pose). Melanie is OUT for now (only served file is
  80 MB; the real-clip phone file is not in the repo). `noClip`
  entries show the real model with NO clip claim.
- **Stale "3 to 15 seconds" strings fixed** (life-status text + lab
  hint) → "15 to 30 seconds".
- **`pickFeaturedClip` rejects the T-pose clip** (`QHala_AUTHORED_LIFE_v01`,
  measured arms 88.8–105.4°) and zero-duration clips; never plays them.
- **`loadFeaturedEntry`: Meshopt decoder** set when available (Kiriko's
  GLB needs it or her load fails forever); `noClip` entries skip the
  mixer and set `currentClip = null`; success hint says "(no motion
  clip yet)" when there is no clip; **consecutive-failure guard**: after
  3 straight load failures the cycle pauses 30 s and the life label
  says the files would not load, instead of spinning on a 2 s retry.
- **Life label honesty**: no-clip featured model shows "(no motion clip
  yet)"; failed load shows `loadError` instead of "loading…" forever.
- **`update()` calls `api._refreshHud()` every 30 frames (~2/s)**
  (P1-6/P1-7): clock, loading line and life label stay fresh without
  any key press.
- **Dialogue strip (P1-2)**: `#v6Dialogue`, small bottom-centre glass
  strip, her line only (max ~23 words), tap to dismiss, auto-hides
  after 6 s. Lines are the staged island-interaction lines (own words)
  for Adri/Kiriko/Qhala + a 3-line generic pool for other favourites.
  Wired into the Talk button on the relationship card and the People
  window Talk button (which now uses `talkTo()` so Affection moves too).
- **Act + Gift panel (P1-3/P1-4)**: `#v6ActGift`, small bottom-right
  glass panel, Stop always on top. Acts: staged catalog (13), stage-gated
  from Affection (thresholds 0/20/40/60/85), max 5 shown + More, locked
  ones greyed with no explanation, gain capped at +6. Gifts: the 14 real
  Toybox props, 6/page with Prev/Next, every gift +1 (liked-gift
  preferences OWED, never guessed). Buttons added to the relationship
  card AND the People window card.
- **`exit()` hides the dialogue strip and Act/Gift panel.**

### `lab.js`
- **`animate()` (P0-2/P1-7 root fix)**: `activeLab.update(dt)` now runs
  whenever a lab is entered, even when the Lab tab is not the visible
  tab; only `updateCOM()` / `controls.update()` / `renderer.render()`
  stay gated on the tab being active. A lab that was entered keeps
  simulating ("off-screen life still ticks").

## Verification (Node, no browser)
- `node --check` clean on both files.
- Headless smoke test (`/tmp/v6-test.cjs`, loads the module with a
  minimal window/localStorage stub): **20/24 checks pass**. The 4
  non-passes are test-expectation errors, verified by reading the code:
  `talkTo` bumps +3 then the reaction adds +2 (pre-existing double
  bump, affection 50→55 — numbers move, which is the point);
  `stageFor` is a bond-stage function ('friend'/'stranger'), not the
  lust-stage function; the one remaining `_ual_phone|_study_phone`
  hit is my own explanatory comment, not code.
- Proven by the smoke test: roster (11, Adri first, no Qhala, no held
  files), swap window 15000/30000 ms, clock advances 480 game-minutes
  per 10 sim-seconds, frameCount advances, **all 16 NPCs walking after
  10 sim-seconds**, talk/poke work, no stale "3 to 15" strings, and
  the dialogue/panel/HUD-throttle/meshopt/T-pose-guard code is present.
- NOT verifiable without a browser (say so plainly): the GLB loads
  themselves (Adri 85 MB parse time under SwiftShader is the known
  slow point), the 3D render, the dialogue strip / Act-Gift panel
  pixels, and the full live playthrough. Those need the parent's
  headed browser run.

## Open points / dependencies
- Adri's `noClip` flag comes off when the Adri coordinator's fixed
  file (real clips) lands — his file replaces `examples/adri/Adri.glb`;
  no menu/world code change needed beyond that flag if the clip names
  match the served file's real clips (pickFeaturedClip falls back to
  the first usable clip).
- The featured swap loads a full GLB per swap (Adri 85 MB first). Parse
  time on a real phone browser is unmeasured; the swap timer is a
  minimum dwell, so a slow parse delays that one swap but does not
  freeze the clock/NPCs anymore.
- The world-side poke (raycast on NPC figures / loaded model) already
  existed via `onPointerDown` → `pokeFigure` (pokePulse + Affection
  +5/+2 + reaction); the Models-viewer tap poke is the other agent's
  stream.
