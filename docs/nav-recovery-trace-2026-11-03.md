# Navigation recovery — trace, root cause, staged fix (2026-11-03)

Staged patch only. NO push by this job. Parent pushes from a re-verified HEAD.
No old menu implementation was deleted or overwritten: v3/v4/v5/v6 files are
untouched (v5 and v6 diffed identical against the remote HEAD files); only
shared files are patched, every OLD snippet verified verbatim, count == 1,
before replacing. STOP rule honoured: no snippet mismatched.

## 0. HEAD verification (corrects a later audit note)

- Verified live HEAD at job time via GitHub `list_commits`:
  `002fb48bb3256eb17cab0642190d04b75031bcca`, main, "Live fix 2026-11-03:
  bright working main menu, no emoji, no broken avatar, WebGL loss handling,
  cache v46". This is the base all patches below were built against.
- The audit note about base `75f303eee4926292e5c8609d0b0c5e4ca3ddfb2c` is NOT
  the current HEAD. That SHA is PR #40's *base at merge time* ("Madelyn
  restored", merged 2026-11-03T10:50:33Z, head `fix/madelyn-restore`). Current
  main has moved on since then, to 002fb48b. A branch built on 75f303ee would
  be stale. Re-verify HEAD again at push time; siblings may land between.
- Remote files fetched at 002fb48b and diffed against local staging:
  `lab.js`, `index.html`, `lab-mainmenu-v2.js`, `lab-menus-v6-world.js`,
  `lab-perf-boot.js` are all IDENTICAL to the push-verified staging copies.
  Line numbers below are from those remote files.

## 1. Startup + navigation path, in plain words

```
index.html
  line 30   lab/lab-perf-boot.js   (NOT defer: runs first, installs the
                                   error panel, WebGL probe, PerfLoad lazy
                                   loader, and the document click listener)
  lines 256-286  vendor libs, models-data, app.js (tab switching),
                 lab core, model-viewer, local-models, lab/lab.js
  line 315  lab/lab-boot.js        (builds #plBoot/#plMenu/#plChars/#plSettings,
                                   bright in v46, with "Go to the app")
  line 316  lab/lab-mainmenu-v2.js (builds #pl2-root, bright v46 menu;
                                   on build, calls window.__boot.hideAll(),
                                   so the lab-boot overlays are hidden and
                                   only ONE menu system is on screen)
```

### Who owns the entry point — decision

**Intended owner: the v46 bright main menu (`lab-mainmenu-v2.js`, `#pl2-root`).**
It is the first thing the user sees (boot screen "Tap to start" -> Main menu:
Play, Character Select, Studio / Maker, Settings, Save / Load, bottom nav
Menu / Characters / Lab / Collection / Settings, floating "Menu" button).

**The bug in the ownership:** every exit path from that menu ends in
`dismissToApp()` (mainmenu line 78: `#pl2-root` gets `display:none`, floating
Menu button appears), which hands control back to the OLD shell — the
`app.js` tab bar (Models / Lab / Library / Archive / About, `app.js` lines
22-34: click a `.tab-btn`, toggle `is-active` on that tab's panel). The old
shell is therefore not "the entry point" — it is the fallback the menu
dismisses into — but because the menu's Lab/Studio paths only switched tabs
and loaded scripts (see §2), the fallback shell is all the user ever saw
after dismissing. That is exactly Jay's phone screenshots: Models tab (bright
grid, no model, "Pick a model — nothing loads until you pick it", favorites
Adri/Kiriko "Load from this device"), Lab tab (dark grid, "Pick a model,
then a lab to begin.", only model chips Scarlett/Madelyn/Pond/Ryusan, NO lab
buttons), Library, Archive ("Earlier 2D prototypes"), About — the old base
shell, with no world behind it.

### What stays where (no deletions)

- Old shell tabs (Models / Lab / Library / Archive / About) stay in
  `index.html` and `app.js`, intact. Per the parent proposal they stop being
  the *landing* navigation: the bright menu owns entry, and Library/Archive/
  About remain reachable (mainmenu Collection -> `tab-library`; the old tab
  bar remains under the menu for the fallback path). They are NOT deleted,
  and no v3/v4/v5/v6 file is overwritten.
- `lab-boot.js` overlays stay in the repo but are hidden by the main menu
  build; they are a second, older entry system, not the owner. Its "Go to
  the app" button (`plGoApp` -> `hideAll`) is the same dismiss-to-shell
  pattern, which is why the Playwright test that clicked Lab through the
  boot overlay timed out (sibling CI job's fix: enter through the menu's
  own "Go to the app" control, then navigate — not duplicated here).

## 2. Lab discovery — root cause (exact, not a guess)

### The registry

- `lab/lab.js` line 20: `Lab.order` lists ~50 lab names, ending
  `... menusorganized, menusv3scaling, menusv4, menusv5, menusv6`.
- `lab/lab.js` lines 561, 609-620: `buildPicker()` walks `Lab.order` and
  adds a `.lab-pick` button ONLY for a name already present in `Lab.labs`
  (`if (!Lab.labs[name]) return; // script failed to load: skip quietly`).
  There is no other picker builder anywhere in the repo.
- Registration: `lab-menus-v5-world.js` line 455 sets
  `PL.labs.menusv5`; `lab-menus-v6-world.js` line 767 sets
  `PL.labs.menusv6` (same `window.PhysicsLab` object lab.js uses). The
  physics labs (jiggle, softbody, fluid, ragdoll, face, ...) register the
  same way from their own `lab-*.js` files — but NONE of those files is a
  boot script any more.

### The boot / lazy-load order that breaks it

- `index.html` lines 256-316: after the perf patch, the ONLY Lab script on
  boot is `lab/lab.js` (line 286). Every other lab script is a comment:
  "perf v45: lazy-loaded on demand via PerfLoad, not on boot" (jiggle,
  softbody, fluid, ragdoll, face, morph, inspect, rig, moveset, fight,
  menus-v5, menus-v6, and the rest).
- `lab/lab.js` lines 713-724: `initLabUI()` runs on `DOMContentLoaded` (or
  immediately) and calls `buildPicker()` exactly once. At that moment
  `Lab.labs` is EMPTY — no lab script has loaded yet — so the picker gets
  ZERO buttons. The model chips, by contrast, DO appear, because
  `buildModelChips()` reads `MODELS` from `content/models-data.js`, which
  IS a boot script. That matches both observations exactly: model chips
  present, lab buttons absent.
- `lab-perf-boot.js` lines 131-132 (old): on a click whose closest
  `[data-tab]` is `tab-lab`, it calls `loadGroup('lab-menus')` and
  `loadGroup('physics')` — `lab-menus` = `['lab/lab-menus-v5-world.js',
  'lab/lab-menus-v6-world.js']`. Those scripts DO register `menusv5` and
  `menusv6` into `Lab.labs`. But NOTHING ever calls `buildPicker()` again
  afterwards. No lab script calls it, PerfLoad never called it, the main
  menu never called it. So the picker stays empty forever, however
  successfully the scripts load. **A script load is not a picker rebuild —
  that is the whole bug.**
- Secondary gap (same family): the main menu's Lab nav (line 241) and
  Studio handler (line 212) only did `dismissToApp(); goTab('tab-lab');
  loadGroup(...)`. They switched tabs and started downloads, then stopped.
  They never entered a lab, so even after the picker fix a user landing on
  the Lab tab would still face an empty-then-populated picker with no
  world running. The fix below enters the world, it does not just populate
  the list.

### Why the 15:22 headed check and the phone screenshots agree

Both saw the same state through different paths: headed check — "Physics
labs list empty after picking Qhala"; phone — Lab tab with model chips and
no lab buttons. In both cases `buildPicker()` had already run once, empty,
and lazy registration afterwards never rebuilt it. The Qhala model being
picked is irrelevant to the picker: the picker does not gate on a model
(`MODEL_LABS` in lab.js line 229 gates only which labs show the Lab model
list / hide the viewer model, not picker population), and `menusv6` is NOT
in `MODEL_LABS`, so the world does not require a model to render — it
renders town + NPCs + player with or without a loaded model, and shows the
loaded model if one is present. The fix therefore populates the picker
regardless of model state, and the world preview works without a model.

## 3. Staged fix (patch files, not a push)

Staged in `stage/` (patched full copies in `stage/patched/` for testing;
the parent push applies the `.patch.txt` files against the re-verified
HEAD files — every OLD snippet was verified verbatim, count == 1, before
replacing; STOP on mismatch, never guess):

1. `lab.js.patch.txt` (+ `lab.js-testhook.js.patch.txt`) — `buildPicker()`:
   counts added buttons; if zero, appends a readable note ("Labs are still
   loading. If this stays, tap Retry.") plus a working "Retry loading
   labs" button (re-loads lab-menus + physics, then rebuilds). Exports
   `Lab.refreshPicker = buildPicker`, `window.__labPickerRefresh`, and
   `__labTest.refreshPicker`. Diff vs remote: 33 changed lines.
2. `lab-perf-boot.js.patch.txt` (+ `lab-perf-boot-obj.js.patch.txt`) —
   the `tab-lab` click handler now does
   `Promise.all([loadGroup('lab-menus'), loadGroup('physics')]).then(refreshLabPicker)`,
   where `refreshLabPicker()` calls `PhysicsLab.refreshPicker` (or the
   `__labPickerRefresh` fallback). PerfLoad also exposes `refreshLabPicker`.
   Diff vs remote: 17 changed lines.
3. `lab-mainmenu-v2.js.patch.txt` set (watch / helper / appbtn / studio /
   nav) — new `openLabWorld()` helper: dismiss menu, switch to Lab tab,
   load `lab-menus`, rebuild the picker, then ENTER `menusv6` via
   `__labTest.enter('menusv6')`; on failure a readable status card with
   Retry, never silence. Wired to: the new "Open Lab world" button on the
   Main menu screen, the bottom-nav Lab button, and the Studio / Maker
   button (which previously landed on the empty picker). Play success
   (`watchLoad`: viewer shows "loaded"/"meshes") now shows a status card
   "… loaded — open the Lab world" with an "Open Lab world" button,
   instead of ending silently on the Models screen. Diff vs remote: 41
   changed lines.
4. `sw.js.patch.txt` — cache `physics-playground-v46` -> `v47`, because
   served files change (lab.js, perf-boot, mainmenu). Shell list unchanged
   otherwise, still never a `.glb`. No `index.html` change is needed (no
   new files); the parent push must still bump the cache exactly as staged.

### Playable chain after the fix (code path, not a claim of a render)

Character Select (main menu, favorites) -> Qhala -> Play -> served row
clicked in Models -> viewer shows "Qhala loaded" -> status card "Open Lab
world" -> `openLabWorld()` -> Lab tab -> `lab-menus` loaded -> picker
rebuilt (menusv5 + menusv6 buttons visible) -> `enter('menusv6')` ->
v6 `enter(ctx)`: bright sky `0xbfd4ff`, hemisphere 1.0 + directional 1.2,
town group built (7 lots: Town Square, House 1, Cafe, Park, Sandy Beach,
Boxing Ring, Concert Stage), NPC figures + gold player figure added to the
Lab scene, camera mode applied. `update(dt)` ticks NPC walk-then-dwell,
arm/leg swing, breath, head yaw, and the player figure follows
`movePlayer()`. D-pad (v6 `buildControls`, kind `dpad`): Up/Down/Left/
Right call `movePlayer(dx, dz)`, which clamps to ±21 on both axes and
pushes the player out of building circles (House/Cafe r=2.2, Stage r=2.6,
Ring r=2.2) instead of walking through them. Play keeps the same world:
`selectModel` in lab.js re-enters the active lab after a model change, and
v6's camera bounce is 900 ms easeInOutCubic in the same world, no reload,
no black flash (v6's own `renderState` goes loading -> ready, or
`webgl-unavailable` with a plain-words error + flat town map, never a
black blank screen).

### Tests run (staged, honest scope)

- `node --check` passes on all four patched files (lab.js, perf-boot,
  mainmenu, sw.js).
- `stage/nav-recovery.test.mjs`: **18 passed, 0 failed.** Covers: all
  required strings in the patched files; no emoji in the patched mainmenu
  (code, not comments); sw cache v47 and SHELL-list (not comments) contains
  no `.glb`; a logic simulation of the exact picker loop proving the bug
  (picker built at boot = 0 buttons, stays 0 after registration without
  refresh) and the fix (refresh after registration = menusv5 + menusv6).
  One initial failure was a test bug (the `.glb` regex matched the word in
  a sw.js comment) — fixed by scanning the SHELL list only, then re-run
  clean. The simulation is labelled as a simulation; it is not a browser
  render.
- `lab/menus-v6.test.mjs` re-run from staging: **67 passed, 0 failed**
  (v6 world logic — lots, NPC walk-then-dwell, D-pad, bounds clamp,
  building push-out, poke, quests, needs, god vs first-person, VR not
  faked — unchanged, because the v6 file itself is untouched).
- NOT run here (generic subagent, no live browser): headed browser check
  and phone screenshots. Those are parent-owned and still owed; see §4.

## 4. What still needs headed phone verification (parent-owned)

After the parent pushes the staged patch from a re-verified HEAD (cache
v47) AND verifies Vercel serves the new commit + new `sw.js` (the 14:40
stale-code lesson: never re-check before that verification), run a headed
check on Jay's phone screenshots, not desktop only:

1. Fresh tab: bright boot -> bright Main menu (no emoji, no broken
   avatar). This menu OWNS entry; it must not be a disposable overlay.
2. Character Select -> Qhala -> Play -> "Qhala loaded" -> "Open Lab
   world" -> Lab tab shows the town world rendering (bright sky, lots,
   figures), NOT a dark grid and NOT an empty picker.
3. Lab picker itself (via "‹ Labs" back) now lists lab buttons, including
   "Live World v6" (and "Live World Glass" v5), with or without a model
   picked.
4. D-pad moves the gold player, clamped to the town, pushed out of
   buildings; NPC figures walk, then dwell at lots, then walk on.
5. Bottom nav Lab, Menu button, and Studio / Maker all land in the world,
   not on an empty picker. Library / Archive / About remain reachable and
   intact, but are not the landing navigation.
6. Any step black, covered, silent, or dead = NOT DONE. A menu click, a
   script load, or a picker button appearing is NOT proof the world
   rendered — the world canvas, figures, and D-pad movement are.

## 5. Non-duplication notes

- Sibling CI job (`ci-fix-pr/stage/`: `deploy.yml` allowlist + `nav.mjs`
  startup-aware test) is a DIFFERENT job: deployment packaging + test
  entry sequence. This job does not duplicate it, does not touch
  `.github/workflows`, does not change branch protection, does not redeploy,
  and does not push to main. Its scope is the in-app navigation path only.
- Vercel production (`https://physics-playground-pwa.vercel.app`) is
  untouched by this job. Cloudflare/GitHub Actions status is out of scope
  here except as noted in §1 (Vercel success does not erase the CI
  failures, and vice versa).
- Pipeline rules honoured: bright lighting only (v6 sky `0xbfd4ff`, no
  dark/moody default); no deliverable claimed without an output file
  (patched files + test output above); rejected work never silently
  approved (no relabel touched); private model files never public (no
  binaries staged, no model files in the patch); no commercial game
  files/code/models copied (v6 patterns only, own code).
