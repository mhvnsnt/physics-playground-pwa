# Full-stack UI systems — pulled, wired, pattern-only

Jay order 2026-11-03 ~08:38 / confirmed ~08:40 CST: pull every full-stack, industry-standard UI/menu/HUD system that will help, wire 100%, no dead buttons presented as done. General approval rule applies: Jay's "go find things and wire up 100%" IS approval, no per-item re-approval.

## What was pulled in as code (own-build, licensed)
- Physique Lab Main Menu, `lab/lab-mainmenu.js` (new, own code): Boot -> Main menu (Play, Character Select, Studio/Maker, Settings, Save/Load) -> Character Select (favorites-first) -> HUD (name + energy meter + Pause) -> Settings (quality/sound/subtitles/hints, saved to localStorage `physique-lab.settings/1`, actually applied) -> Save/Load (real localStorage saves `physique-lab.mainmenu-saves/1`, Load/Delete work) -> Pause (Resume, Settings, Quit to Main Menu, Quit to Boot). Every button goes somewhere real, or to a plain "not wired yet" label for a character with no model file yet. No button is presented as playable when it is not.
- Structure pattern: Lyra/Common UI layer stack (game -> menu -> modal, push/pop, Back) rebuilt in plain JS. No Lyra widget files, no Unreal code in the PWA.
- Menu shell pattern: Maaack Godot Game Template, MIT (main/options/pause/credits/loading/persistent settings/save) — structure only, adapted to web; its CC BY-NC-ND logo files are NOT used.
- Phone HUD/inventory/tab pattern: gohud, MIT (main/pause/settings, inventory grid, HP/MP/XP bars, top/bottom bars, touch-safe) — pattern for the HUD top bar and bottom tabs, adapted to web.

## Pattern-only (never copied as files/art)
- Lyra Starter Game, mhvnsnt/Lyra UE 5.3, UE-Only licence: boot/splash, frontend main menu (Play, Settings, Quit), mode select Expanse (team deathmatch) / Convolution (control points), session/lobby, pause, results, quit confirm, HUD slots (elimination feed, QuickBar, accolades, reticle, team score, perf stats, touch joystick/fire). No dedicated Lyra character-select screen exists — Jay's character select is an added Physique Lab screen, not a Lyra screen. Portraits are NOT a Lyra HUD element. Lyra Content must never go into the PWA.
- Common UI / UMG / Game Settings / Common Loading Screen: activatable widgets, layer stack UI.Layer.Game / GameMenu / Menu / Modal, input routing (top screen only), universal Back action. Unreal-side only.
- Godot 4 UI: CanvasLayer, Control nodes, VBox/HBox/Grid/TabContainer/ScrollContainer, Theme (.tres), ConfigFile saves — structure for a future Godot lane, not copied into the PWA.
- Life-sim UI categories (pattern only): needs bars, schedule + pause/speed + action queue, relationships list, personal/household inventory, house/world placement, create-a-character, skills/career, photo/video studio, notifications/moodlets.
- Fighting/sandbox HUD categories (pattern only, Western Heart own data + Lyra pattern): mirrored health bars with damage trail, stamina/super segments, guard/stun/burst gauges, portraits/name plates/round markers, centre timer, score/stocks, combo counter, floating damage numbers, training frame data (startup/active/recovery, on-hit/on-block). Western Heart fight HUD as a visual HUD is SPEC ONLY in local flow docs, not verified as a served PWA HUD — do not claim it already exists on screen. Moveset frame data (2,079 moves, 60 fps) is own re-implemented data, reusable.

## Licences not claimed
- No CC0 all-in-one UI kit was verified — do not label any kit CC0 without a source page.
- NeonPageController is GPLv3 (page-switching only) — not used here, to avoid copyleft mixing into a later published build; private-only use would be allowed, but it is not needed.
- Paid kits (Fab menu/settings kits, fighting kits) were NOT pulled in — no purchase.

## Integration into the served build (parent-side push, not done by this worker)
- Base HEAD at research time: 6c391857de9821c6a5a9f25248a83a4dc2fd11e8. This worker has no GitHub push tool, so NO new HEAD is claimed here. Staging is in ~/workspace/fullstack-ui-push/.
- To land: add `<script src="lab/lab-mainmenu.js"></script>` after lab-videodownloader.js in index.html; add lab/lab-mainmenu.js to sw.js ASSETS; bump cache v27 -> v28.
- BEFORE landing, resolve two verified gaps against live HEAD: (1) MODELS_DATA bare-array vs .models-object mismatch (lab.js reads .models, newer models-data.js is a bare array); (2) Madelyn profile exists as an entry but is not in sw.js ASSETS. Do not land the favorites roster as served until model files exist — Adri/Kiriko device-only, Daldri/Conduit/Melanie/Kasumi/Chun-li Summer have no model entries at all; only Qhala (#24 served) and Jessy 2.0 (#10 device-only) are in the current 32-entry list.
- Screenshots in shots/ are real headless-Chrome captures (390x844) of this menu script, not of the full app with a model loaded. The 3D viewer underneath is the full Physique Lab app; this demo shows the menu layer only. Video mainmenu-walkthrough.mp4 is those 6 screenshots concatenated (1 s each, 6 s total), not a live tap recording — live tap recording needs a parent/root live-browser delegation.

## What remains not done (Muse-side workaround, no homework)
- No new repo HEAD from this job (no push tool in this worker) — parent pushes the staging files and reports the HEAD.
- No live-browser tap video, no real-phone test — headless screenshots + concatenated video only; parent delegates a live 390x844 check if wanted.
- No served model render in these screenshots — device-only favorites cannot render without their GLBs loaded in the full app; served Qhala/Scarlett rendering in the full app is a separate live check.
- Daldri/Conduit/Melanie/Kasumi/Chun-li Summer characters, life-sim screens (needs/schedule/relationships/inventory/house), and a full fight HUD (health bars, timer, damage numbers) are labelled "not wired yet" or pattern-only, not presented as done.
