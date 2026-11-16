# PATCH-NOTES — Boot / Menu / Play fix (live-site playthrough failures)

- Scope: BOOT / MENU / PLAY shell only. Adri's model file, clips, deform
  and face are owned by a separate coordinator — nothing here touches
  Adri's files, and no filename is hardcoded anywhere in this patch.
- Base: repo `mhvnsnt/physics-playground-pwa`, main HEAD `a8d580ae`,
  files as fetched 2026-11-05 into `~/workspace/live-fix/main/`.
- Patched files live ONLY in `~/workspace/live-fix/child-menu/` — the repo
  was not touched, nothing was pushed, no Blender, no browser used.
- Verification done: `node --check` passes on both patched files.
  No live run was possible in this task (see "Not verified" below).

## Patched files

- `~/workspace/live-fix/child-menu/lab-boot.js` (was `lab/lab-boot.js`)
- `~/workspace/live-fix/child-menu/lab-mainmenu-v2.js` (was `lab/lab-mainmenu-v2.js`)

## 1. Single boot path (P0-1)

### lab-boot.js

- L19–33 — guard at the top of the IIFE, before any node is created:
  if a `script[src*="lab-mainmenu-v2"]` tag exists on the page, OR
  `#pl2-root` exists, OR `window.PhysiqueLabMainMenuV2` exists, the
  whole v1 file returns early and builds no overlays, no header Menu
  button, no favorites box. v2 owns the boot. The tag check works
  because both files are `defer` scripts in `index.html` (v1 first,
  v2 second): they run after parsing, so v2's tag is already in the
  DOM when v1 runs. If v2's tag is ever removed from the page, v1
  builds again as the fallback menu — it is stood down, not deleted.
- L12–17 — header comment corrected: the old "only Qhala has its file
  in the repo" claim was stale and is removed.
- L35–43 — v1 FAVORITES table corrected to the served truth (all nine
  `servedName` set to their entry names, notes "In the app"), so the
  fallback path is honest if v1 ever builds again.

### lab-mainmenu-v2.js

- L697–709 (`build()`) — defensive removal: keeps the `hideAll()` call
  AND removes `#plBoot`, `#plMenu`, `#plChars`, `#plSettings` and
  `#plFavBox` nodes from the DOM if present (not just hide). Hiding
  alone left v1's wording ("Private 3D physics sandbox") on screen in
  the 2026-11-05 playthrough. `plFavBox` is v1's favorites box in the
  Models panel; v2 has its own Character Select, so it goes too.
- L739–749 (`pl2-boot-start` handler) — "Tap to start" now does two
  things together and then shows the menu at once (neither step blocks
  the menu): `autoLoadDefaultIntoViewer(defaultFavorite())` loads the
  default character into the Models viewer in the background, and
  `openLabWorld()` enters Live World v6 with the same pick. The world
  canvas renders behind the left glass rail: `#pl2-root` is transparent
  with `pointer-events:none` outside the rail (existing CSS, unchanged).
- L750–755 (`pl2-boot-app` handler) — same never-empty rule for "Go to
  the app (no menu)": the Models tab she lands on already has the
  default character loading.
- L586–600 `autoLoadDefaultIntoViewer(def)` — sets the stored pick
  (`setChainCharacter`, L171–179: localStorage key
  `physiqueLabSelectedCharacter` + `PhysiqueLabChain.setCharacter`, the
  same key the world entry reads), then clicks the default's Models row
  by entry name (never a hardcoded filename) with the same 40 x 250 ms
  retry loop `loadSelected` uses. No served default → readable status
  card, never silence.
- L602–611 `watchBootLoad(def)` — watches `#viewerName`: "Load failed"
  or a 30 s stall (Adri's file is 85 MB) counts as cannot-load and
  falls back; "loaded"/"meshes" means the viewer holds her and the
  function returns (the world entry loads the same pick into the Lab
  scene separately).
- L613–645 `fallbackBootLoad(def, reason)` — swaps the stored pick to
  the best alive served model, clicks its row, re-enters the world
  (world entry loads the new chain character when it differs), puts
  the menu rail back if it was open, and shows a status card naming
  the reason and the substitute, with "Retry <default>" and "Back to
  menu". If no alive fallback is served, the card says so with Retry /
  Character Select / Back to menu.
- L165–170 `defaultFavorite()` — Adri while her file is served, else
  the best alive served model. Never Qhala (0 real clips, T-pose only).
- L144–163 `bestAliveFavorite()` — `["Lae'zel", "Melanie Hazelton"]`
  in that order, resolved against live entries; static fallback to
  Lae'zel when no entries data has arrived yet.
- L206 — default selection changed from Qhala to Adri (focus order:
  Adri first, then Kimiko, Qhala parked).

## 2. Play starts the game (P1-5)

- L60–180 — served derivation. `entryIsServed(e)` (L115–117) mirrors
  the canonical rule in `lab.js` `PhysiqueLabChain.fileFor` /
  `lab-world-save.js`: served = entry exists AND `deviceOnly` is not
  true AND `source` is not `'terabox'` AND `local` is not true AND not
  imported. `resolveFavorites(entries)` (L118–137) re-derives every
  favorite's `servedName` (exact models.json entry name = viewer row
  name) and status from entries. `modelsEntries()` (L103–106) reads
  `window.MODELS_DATA.models` (`content/models-data.js`, loaded by
  `defer` in `index.html` before both menu scripts). `build()` calls
  `resolveFavorites(modelsEntries())` before the first render (L816),
  and `refreshServedFromModelsJson()` (L182–198) fetches
  `content/models.json` (same fetch the Models viewer does) and
  re-resolves + re-renders, silently on failure. The static FAVORITES
  table (L60–77) is only the fallback, derived from models.json
  2026-11-05. All stale "NOT in the repo" comments are removed.
- L416 `loadSelected()` now delegates to L434 `loadFavorite(f)`, which
  keeps the existing served path (click row → `watchLoad` → bridge
  into the world via `openLabWorldForPlay`) and the existing failure
  cards with Retry.
- L417–433 `playBestAliveInstead()` + `fallbackPlayAction()` — the
  "Play with <name> instead" offer. Added to the device-only Play card
  (L434–465, alongside the existing "Open files" path), to the
  "loaded in Models view" card (L~500s, `watchDeviceLoad`), and to the
  world-bridge failure card (`failPlay`, Retry now correctly retries
  the same favorite via `loadFavorite(f)` instead of the stored
  selection). Play never dead-ends at a file picker.
- Status strings now carry motion honesty from `MOTION_NOTE` (L78–89):
  Adri "1 clip (frozen — new motion coming)", Kiriko "still pose
  (0 anims)", Qhala "0 real clips (T-pose only)", Melanie "1 real clip
  (4.25 s)", Jessy "0-frame actions only", Lae'zel "1 real clip
  (5.0 s)".

## 3. Look-first select (P1-1, menu side)

- L676–695 `renderSelect()` — card tap ONLY previews: sets
  `state.selected`, remembers the pick, marks the card `.is-selected`,
  calls `updateHero(f)`. It never loads a model, never switches tab,
  never enters the world. Only the separate "Play this character"
  button (`pl2-s-play` → `loadSelected`) loads. Stated in a code
  comment at the tap handler.
- L650–674 `updateHero(f)` + L727 hero markup — the hero area now has
  `<img id="pl2-select-hero-img">` for
  `content/menu-portraits/<slug>.png` (slug per favorite, L60–77:
  `adri`, `kiriko`, `qhala`, `daldri`, `conduit`, `melanie`, `jessy`,
  `kasumi`, `chunli-summer`), plus a `#pl2-select-hero-playhint` line
  reading "Look first — nothing loads until you tap Play. Tap Play to
  play as <name>." The `<img>` hides itself on error and the initials
  circle shows instead — never a broken-image icon. Same character
  re-tapped does not reload the portrait (`heroSlug` guard).
- L737 CSS — added `.pl2-hero-img` (84 px circle, `object-fit:cover`,
  hidden until loaded) and `.pl2-card.is-selected` (3 px blue outline).
- L819 `updateHero(state.selected)` replaces the old three-line hero
  init in `build()`; L823 exports `defaultFavorite` / `bestAlive` on
  `window.PhysiqueLabMainMenuV2` for testing.
- Note: the old v1 Character Select loaded a favorite immediately on
  tap (`openFavorite` on click). With the v1 guard that path never
  builds when v2 is present.

## Served-status table (derived from content/models.json, main a8d580ae)

Rule: served = entry exists AND `deviceOnly` is not true AND `source`
is not `'terabox'`. Adri / Kiriko / Daldri / Conduit / Melanie /
Kasumi / Chun-li Summer carry explicit `deviceOnly:false`; Qhala and
Jessy 2.0 carry no `deviceOnly` field (source `local`) → served.

| Favorite | Served? | File (base + file) | Clips known |
|---|---|---|---|
| Adri | YES | examples/adri/Adri.glb (85,331,312 B) | 1 anim — FROZEN per brief; coordinator replacing file; 1 mesh, 20 images, no hair/clothing per brief |
| Kiriko (original) | YES | examples/kiriko/Kiriko.glb (27,063,092 B, meshopt) | 0 anims; 4 meshes, 14 images |
| Qhala | YES | examples/qhala/Qhala.glb | 0 real clips (T-pose only, per brief/playthrough); models.json notes give no clip count for this file — Qhala_complete.glb (30,880,812 B) lists 3 anims, a different file |
| Daldri | YES | examples/daldri/Daldri.glb (31,740,268 B) | 0 anims (static); 31 meshes, 13 images |
| Conduit | YES | examples/conduit/Conduit.glb (44,804,972 B) | 0 anims; 10 meshes, 44 images |
| Melanie Hazelton | YES | examples/melanie/Melanie.glb (80,391,596 B) | 1 anim, 4.25 s per brief (duration not in models.json); 41 meshes, 64 images |
| Jessy 2.0 | YES | examples/jessy/jessy_phone.glb (15,701,368 B) | 7 actions, all 0 frames |
| Kasumi | YES | examples/kasumi/Kasumi.glb (45,008,308 B) | 0 anims; 68 meshes, 110 images |
| Chun-li Summer | YES | examples/chunli-summer/ChunliSummer.glb (18,728,556 B) | 0 anims; 13 meshes, 26 images |
| Lae'zel (fallback, not a favorite) | YES | examples/laezel/laezel_real.glb (4,756,452 B) | REAL clip, frames 1–501, demo excerpt 1–150 = 5.0 s at 30 fps |

All nine favorites are served. No favorite is device-only on current
models.json, so the device-only Play card is now a safety path (it
fires only if the served list changes at runtime), not the normal path.

## What the playthrough will now show

1. Arrival: v2 boot screen only ("PHYSIQUE LAB / Tap to start"). No
   v1 full-screen overlay, no "Private 3D physics sandbox" wording.
2. "Tap to start": the menu rail appears on the left AND Live World v6
   enters behind it AND Adri starts loading into the Models viewer in
   the background. The Models tab, when opened, shows Adri loading /
   loaded instead of "Pick a model — nothing loads until you pick it."
3. Play (menu or Character Select) on any favorite: her served file
   loads in the viewer, then bridges into Live World v6 with her in
   it. A load/world failure shows a readable card with Retry (and, on
   the world-bridge failure, "Play with Lae'zel instead").
4. Play on a favorite that is device-only at runtime: status card with
   "Open files" AND "Play with Lae'zel instead" — never a bare file
   picker dead-end.
5. Character Select card tap: hero portrait (or initials circle),
   name, status, and "Look first — nothing loads until you tap Play.
   Tap Play to play as <name>." Nothing loads or switches until Play.
6. If Adri's file cannot load on boot: status card saying so, and the
   world opens with Lae'zel (real 5.0 s clip) instead — never an empty
   viewport, never a T-posed placeholder presented as alive.

## What could NOT be verified without a browser (saying so plainly)

- No live run: this task forbids browser use, so nothing was clicked,
  loaded, or rendered. `node --check` passes on both files; behaviour
  above is from code reading only.
- `content/models-data.js` was not in the fetched set (only
  `content/models.json`). The `MODELS_DATA` shape is assumed to mirror
  models.json, per `model-viewer.js` and `lab.js` usage
  (`window.MODELS_DATA.models`, entries with name/base/file/source/
  deviceOnly). If `models-data.js` is stale relative to models.json,
  the `models.json` fetch refresh corrects the menu after load.
- Portrait files `content/menu-portraits/*.png` were not in the fetched
  set — their existence is unverified. The `onerror` fallback covers a
  missing file (initials circle, no broken-image icon).
- Durations: Melanie 4.25 s and Lae'zel 5.0 s are per the task brief.
  models.json records clip counts only; Lae'zel's notes (frames 1–501,
  excerpt 1–150) are consistent with 5.0 s at 30 fps, Melanie's notes
  give no frame count.
- Qhala.glb clip count is not stated in models.json notes; "0 real
  clips" is per the brief / playthrough evidence, not from models.json.
- Adri's served GLB contents (1 frozen clip, no hair/clothing) were
  not re-parsed here — taken from the brief. The code never hardcodes
  her filename; it clicks the row by name, so the coordinator's
  replacement file is picked up automatically.
- Verified by code reading only, not by a headed run: the viewer GLB
  loading while the Lab tab is showing; `enterLab('menusv6')` loading
  the stored pick into the Lab scene; re-entering the world swapping
  in the fallback body; the world canvas rendering behind the rail.
- Known race: if Adri's 85 MB load stalls past 30 s and the fallback
  fires, her in-flight viewer load is not cancelled — whichever load
  finishes last wins the Models viewer (the Lab scene body is set
  separately by the world entry). Cosmetic only; the status card
  already explains the swap.
- Trade-off in the v1 guard: if `lab-mainmenu-v2.js` itself failed to
  load (404), no menu appears at all and the player lands on the bare
  app tabs, which still work. v2 is a local file in the same deploy,
  so a 404 there would mean the deploy itself is broken.
- Not changed on purpose: `loadSaveSlot`'s `resolveFile` in v2 (it
  mixes `window.PhysiqueLab.models` / `window.PhysicsLab.models`) —
  out of scope for this boot/menu/play fix; flagged for a later pass.
  The v1 header "Menu" button disappears with v1; v2's floating Menu
  button replaces it.
