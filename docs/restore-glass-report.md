# RESTORE GLASS UI — staged patch, NOT pushed

Jay 2026-11-03 ~18:40, with phone screenshots. He is NOT asking for the pre-AI original UI, and NOT asking to keep what he sees now. He wants BACK the upgraded glass windows/panels front end that was built (menus v5/v6), plus the world view behind them — all of it, 100%.

## What Jay sees now (from his screenshots, not from code alone)

1. Old shell: Models/Lab/Library/Archive/About tab bar, "Pick a model, then a lab to begin", "Labs are still loading. If this stays, tap Retry", "Load from this device", "No model yet" cards for Adri and Kiriko (original).
2. Menus v3: Home/Pick/Fight/Studio/Close bottom nav, pink "▶ Menus v3" button, and a scene slot labelled "STUB SCENE — harness only / Stand-in for the live model canvas. The v3 lab overlays this without covering it fully" overlapping everything.
3. The live world view (town, lots, neighbours, player) is missing/gone from the front end he sees.

## Root cause — three stacked causes, all verified against live v51 files

**Cause A — the bright menu is a fullscreen opaque menu, and dismissing it lands on the old shell.**
Live `lab/lab-mainmenu-v2.js` builds `#pl2-root` as `position:fixed; inset:0; z-index:9999; background:#e8eef6` — opaque, full screen, not glass over a world. Its `dismissToApp()` only hides that root. What is underneath is the old shell in `index.html` (tab bar, Models/Lab/Library/Archive/About panels, viewer canvas, Lab canvas). So every time the menu is dismissed — "Go to the app", "Open Lab world" fallback, bottom-nav taps — the player lands on the old shell. The glass world (menus v6) is NOT the front end; it is one lab at the END of a long picker.

**Cause B — Live World v6 is last in the Lab picker, and the picker is empty until lazy scripts arrive.**
Live `lab/lab.js` `Lab.order` ends `..., menusorganized, menusv3scaling, menusv4, menusv5, menusv6`. `buildPicker()` runs at boot before any lab script registers, and only `refreshPicker()` after the `lab-menus` + `physics` groups load rebuilds it. Until then the Lab tab shows the readable fallback "Labs are still loading. If this stays, tap Retry" — exactly Jay's screenshot. A phone that opens the Lab tab first, or whose service worker serves an older shell, never reaches v6 without scrolling to the bottom of a 47-item picker.

**Cause C — Menus v3 is a floating overlay, not a picker lab, and its scene slot is a stand-in.**
`lab/lab-menus-v3.js` is NOT in `Lab.order` at all. When its script loads (the `menus-legacy` group in `lab/lab-perf-boot.js`), `build()` unconditionally appends a pink "▶ Menus v3" button (`position:fixed; right:14px; bottom:150px; z-index:9998`) to the body. Opening it renders `.v3-root` (fixed, z-index 9999) with a scene slot whose label in the live file is "Live scene — your model shows here in the app" and whose code comment says "In the harness it is a labelled stand-in." The "STUB SCENE — harness only" wording in Jay's screenshots is NOT in the live v51 v3 file — it is an older cached build's wording for the same stand-in slot (or a harness demo build). That is consistent with a stale service worker on his phone: the live sw.js is cache-first for shell files, so an old SW keeps serving old menu code until sw.js itself is re-fetched and the cache name changes. Either way, the player-reachable path to a stub scene is real in older builds and must be closed, not left as a floating button.

**Also verified, and NOT a bug to "fix" by faking:**
- `menusv3scaling` (Scaling Menus) is in `Lab.order` but its script lives only in the `menus-legacy` group, which no live code path loads — a dead picker row.
- `menusv4` (Live World Windows) is in `Lab.order` but `lab/lab-menus-v4-world.js` 404s on the live site ("The page could not be found") — another dead picker row.
- The v6 glass recipe itself is intact in live `lab/lab-menus-v6-world.js`: `blur 16px saturate 160%`, `rgba(10,16,28,0.55)`, radius 20px, 48px targets, 8px gaps, window 86% × 78%, 300ms transitions, HUD ≤120px portrait. The glass front end was not deleted; it was buried behind Causes A and B.

## What the staged patch does (stage only, no push)

Staged in `stage/` (repo-relative paths, base = live v51 files fetched 2026-11-03 ~18:41 CST):

1. `lab/lab-glass-entry.js` (NEW) — `window.PhysiqueLabGlassEntry.enterGlassWorld()`:
   - Goes to the Lab tab, loads `lab-menus` + `physics` groups if needed, refreshes the picker, then enters `menusv6`.
   - First Lab-tab click per session auto-enters v6 (later deliberate picks of other labs are not forced back).
   - `hideLegacyV3()` removes any injected pink v3 launch button and closes any v3 root.
   - Draws nothing, fakes no model, changes no model status.
2. `lab/lab-mainmenu-v2.js` — `#pl2-root` is now transparent (`background:transparent`, `pointer-events:none` on the root, `pointer-events:auto` on screens) and `.pl2-screen` is a real glass panel: `rgba(10,16,28,0.55)`, `backdrop-filter: blur(16px) saturate(160%)`, radius 20px, max 86% × 78%, centred, 300ms transitions, 48px menu buttons, 8px gaps. Boot/menu screens no longer use `min-height:100%` + `padding-top:30vh` (the fullscreen look). `dismissToApp()` now calls `enterGlassWorld()` instead of stranding the player on the bare old shell; fallback is the Lab tab alone.
3. `lab/lab.js` — `Lab.order` now starts `menusv6, menusv5, ...` (v6 first). `menusv3scaling` and `menusv4` removed from the order (dead rows, see above). All other labs unchanged and in their old relative order.
4. `lab/lab-menus-v3.js` — pink launch button creation removed (`var launch = null`). `open()` is gated: only the explicit `#menus-v3` hash may open it; any other call routes to `enterGlassWorld()` instead. The scene-slot label is now "NOT WIRED — no live model here. Use Live World v6." v3 is no longer presented as a menu to any player.
5. `index.html` — loads `lab/lab-glass-entry.js` (defer) immediately after `lab-mainmenu-v2.js`.
6. `sw.js` — cache `physics-playground-v51` → `physics-playground-v52`, shell gains `lab/lab-glass-entry.js`. The v52 bump is required: the live SW is cache-first for shell files, so without a new cache name a phone on an old SW would keep serving the old menu/shell (Cause C's stale-build mechanism).

NOT in the stage, deliberately:
- No `content/models.json` / `content/models-data.js` change. Adri and Kiriko (original) are NOT in `models.json` at all (39 entries, none for them); they exist only in the mainmenu `FAVORITES` list as `servedName: null, status: 'Load from this device'`. That wording is honest, and the stage keeps it, with an added comment stating the blocker (below). Qhala, Jessy, Lae'zel, GoldenThumbs, Studio Female, Build-A-Bod, Wolf womens/werewolf, YeahGal, YeahBoy, Spooki, HTST, OWTBP, Speculum, Fusta, Cum Geometry, candycorn, Town square lot and the rest ARE `source: local` in `models.json` and must show as live — the stage does not touch them, and nothing in it can turn them back into "No model yet".
- `lab/lab-menus-v6-world.js` is NOT in the stage (byte-identical to live v51; its glass recipe and world code were already correct). The merge job must not re-push an unchanged copy as if it were a fix.
- No world-view code was rewritten. v6's world (town, 7 lots, neighbours, player, D-pad) already renders in the headed v50 check; the patch only makes it the front end instead of the last picker item.

## Models wording — the exact blocker, no faking

- Adri: phone GLB `hold-none-work/phone-glbs/adri_phone.glb` = **85,331,312 B**. NOT in the repo.
- Kiriko (original): textured phone GLB **39,333,284 B**; meshopt phone GLB **27,063,092 B**. NOT in the repo.
- Both are over GitHub web upload's **25 MB** cap, so the browser-upload route that landed the 17 smaller GLBs cannot land them. The route owed is a **direct git push from a credentialed machine** (not MCP `create_or_update_file`, proven corrupt for binaries; not snapshot push, text-only). Until those files actually land, Adri and Kiriko MUST keep saying "Load from this device" / "No model yet" — flipping their entries to `local` now would point the Models list at 404s, which is exactly the "models keep saying" confusion in reverse.
- The same 25 MB / direct-push blocker applies to the other large staged GLBs (Daldri 31,740,268 B; Qhala complete 30,880,812 B; Astra 29,632,116 B; Rahkasa 51,012,464 B; Milking v1.03 26,242,976 B) — Qhala's *served sample* (`examples/qhala/Qhala.glb`, 11 meshes, 0 clips) is what shows as live today, not the complete file.

## Tests (honest results)

- `node --check` on all 6 staged JS files: **PASS** (lab.js, lab-mainmenu-v2.js, lab-menus-v3.js, lab-glass-entry.js, sw.js; v6 unchanged, checked from live copy).
- Existing `lab/menus-v6.test.mjs` (67 assertions) run against the staged-equivalent v6 file (live v51 copy, unchanged by this patch): **67 passed, 0 failed**.
- Custom staged-file assertions (17 checks): **17 PASS** — glass recipe present in mainmenu, root not opaque, dismiss calls glass entry, v6 first in order, menusv3scaling/menusv4 removed from order, v3 launch button gone, v3 open gated on hash, v3 scene labelled NOT WIRED, sw v52 + glass entry in shell, index loads glass entry after mainmenu, glass entry enters menusv6 and hides v3 launch, v6 glass recipe intact, Adri/Kiriko still device-only (not faked).
- NOT run here: nav test, chain test, real-systems test verbatim (they assert against repo paths and, for nav, encode superseded two-tap Play / sw v47 behaviour — the merge job should re-run them against the merged tree and update the superseded assertions, not claim them here). Headed phone proof is the parent's browser job, NOT claimed here: the patch must be seen on a phone as bright menu → glass windows over a visible, playing world, with Home/Pick/Fight/Studio/Close working and no "STUB SCENE" and no pink "Menus v3" button, before it is called restored.

## Push steps for parent (AFTER the merge coordinator finishes — do not race it)

1. Re-verify main HEAD (it was `a024b24d` at repoint, then AnalHook `463e02c7` landed on top; siblings may have landed since — re-fetch `content/models.json`, `lab/lab.js`, `lab/lab-mainmenu-v2.js`, `lab/lab-menus-v3.js`, `sw.js`, `index.html` at the new HEAD and confirm each staged file's base text still matches; if any base moved, rebase the staged edits onto the new base, do not push over it).
2. Push exactly these 6 files (text/code only, no binaries): `index.html`, `lab/lab.js`, `lab/lab-mainmenu-v2.js`, `lab/lab-menus-v3.js`, `lab/lab-glass-entry.js` (new), `sw.js` (v52).
3. Verify read-back SHAs match the staged files, then verify Vercel serves `physics-playground-v52` (first check may still show v51 — wait and re-check, do not claim from a stale check).
4. Parent browser job, fresh tab (old SW must be flushed): bright menu → glass panels over a visible world → Lab tab auto-enters v6 → Home/Pick/Fight/Studio/Close work → Settings as a glass panel over the world → no "STUB SCENE", no pink "Menus v3" button, no "Labs are still loading" as the front end → served models show live, Adri/Kiriko honestly still device-only until their direct-git landing.
5. If the phone still shows the old shell or v3 stub after v52 is served, that is a stale-SW phone (fresh tab / clear site data), not a new code bug — say so with the v52 evidence, do not re-push the same patch.

## Files

- Staged patch: [stage/index.html](sandbox://workspace/restore-glass-work/stage/index.html), [stage/lab/lab.js](sandbox://workspace/restore-glass-work/stage/lab/lab.js), [stage/lab/lab-mainmenu-v2.js](sandbox://workspace/restore-glass-work/stage/lab/lab-mainmenu-v2.js), [stage/lab/lab-menus-v3.js](sandbox://workspace/restore-glass-work/stage/lab/lab-menus-v3.js), [stage/lab/lab-glass-entry.js](sandbox://workspace/restore-glass-work/stage/lab/lab-glass-entry.js), [stage/sw.js](sandbox://workspace/restore-glass-work/stage/sw.js)
- Audit copies (live v51 files fetched for diagnosis): `~/workspace/restore-glass-work/audit/`
- SHA-256 of staged files: index.html `0130fdc2…`, lab-glass-entry.js `07daeb19…`, lab-mainmenu-v2.js `4843ce81…`, lab-menus-v3.js `c360ba6d…`, lab.js `9f7ce476…`, sw.js `db4d6050…` (full hashes in the parent report)
