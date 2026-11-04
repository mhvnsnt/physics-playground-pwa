# Clean, professional UI — 2026-11-03

Jay's rule, 2026-11-03 ~08:48: no terminal-looking UI. Clean and professional,
like actual industry standards. Technical detail goes in ONE collapsed
section, closed by default, never as the main view.

## What looked terminal, and what it looks like now

| Screen | Before (terminal-looking) | Now (clean) | Replacement / pattern |
|---|---|---|---|
| Boot | None — app opened straight into Models, no start screen | Boot card: Physique Lab, one big "Tap to start" | lab-boot.js (sibling job, kept as the ONE boot screen) |
| Main menu | None — bottom tabs only, no game menu | Main menu cards: Play, Character Select, Studio/Maker, Settings | lab-boot.js, Chimera Phase 1 order |
| Character Select | Plain model list, Scarlett first, no favorites | Favorites first: Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie, Jessy, Kasumi, Chun-li Summer, each with a plain note (in the app / load from this device / not wired yet) | content/favorites.json + lab-boot.js |
| Models list | 32 served entries in plain order, long technical notes | Favorites box on top, then the served list unchanged (truthful, not reordered) | lab-boot.js |
| Lab picker | Small buttons, technical lab names, no HUD | Same 24 labs, clean card buttons, big tap targets (44px+), HUD on top with character name + energy + Pause + Menu | lab-cleanui.js, Lyra/Common UI layer order |
| Video Downloader lab | A `<pre>` command block as the main view — looked like a terminal script | Clean steps card in plain words; the exact command lives in ONE collapsed "Technical details" section, closed | lab-cleanui.js |
| Model Inspector lab | Long technical definition tables as the main view | Main view keeps clean cards; technical tables move into ONE collapsed "Technical details" section, closed | lab-cleanui.js |
| Touch & Poke lab | Placeholder dots at fixed coordinates (100,60 / 200,60 / 300,60), not measured on a real model | No coordinates on screen. Hint reads: "Tap a spot on the character to poke it. Drag anywhere else to move the camera." Dots are still placeholders in code until a real model measures them — labelled as such in docs, never shown as real positions | lab-cleanui.js + lab-touch.js comment |
| Settings | None — no global settings screen (boot job had a text-only settings card) | Real Settings screen: Quality, Sound, Subtitles, Hints — saved on this device, applied (hints hide/show) | lab-cleanui.js, adapted from Maaack (MIT) / gohud (MIT) settings pattern, own code |
| Pause | None | Pause screen: Resume, Settings, Main menu, Back to start screen | lab-cleanui.js |
| Save & Load | Lab #17 only, file unverified in snapshots | Save & Load screen: Save current character, Load, Delete, real list on this device | lab-cleanui.js |
| Bottom tabs | Small tab buttons | Same tabs (Demos, Models, Lab, Drills, Library, Archive, About), minimum 56px tap height, phone-first | lab-cleanui.js CSS |

## Two landing gaps — FIXED in this push, not shipped broken

1. MODELS_DATA shape mismatch: content/models-data.js is a bare list, but
   lab/lab.js line 186 and model-viewer.js line 27 read
   `MODELS_DATA.models`. Before this fix the Lab tab showed only Warrior
   and Rogue (+ Import). Fix: lab/lab-models-shim.js, loaded right after
   models-data.js and before lab.js, wraps a bare list as
   `{models: list}`. It does not reorder or fake any model. Source of
   truth stays content/models.json.
2. Madelyn profile not cached: content/profiles/madelyn.json exists at
   HEAD (SHA 983e67a2…) and Madelyn has a served entry with profile
   "madelyn", but it was not in sw.js ASSETS. Added to ASSETS in this
   push. Cache v29 -> v30 (v29 already at HEAD from the anatomy/teardown landings; this push adds boot, shim, cleanup, favorites and the Madelyn profile to ASSETS).

## What was NOT done (honest)

- No second boot screen: the full-stack main-menu job built its own boot
  screen in lab-mainmenu.js. This push does NOT ship that file. The ONE
  boot screen is lab-boot.js. Only the HUD/Settings/Save/Pause parts of
  the main-menu job were adapted into lab-cleanui.js, in own code.
- No served model render in the new screenshots: device-only favorites
  cannot render without their GLBs loaded in the full app. Served Qhala
  rendering is shown separately in the sibling boot job's shots.
- No live-browser tap video, no real-phone test: headless screenshots +
  stitched video only. Parent delegates a live 390x844 check if wanted.
- Daldri, Conduit, Melanie, Kasumi, Chun-li Summer: no model entries in
  the repo, so their rows say "Load from this device" / "not wired yet"
  in the main-menu job — in lab-boot.js they say "Load from this
  device". Nothing pretends they are served.
- Per-character jiggle tuning, Kiriko jiggle chains, and the 154-repo
  map remain open Muse-side work, not Jay homework.

## Files in this push

- lab/lab-models-shim.js (new)
- lab/lab-cleanui.js (new)
- lab/lab-boot.js (sibling job, kept)
- content/favorites.json (sibling job, kept)
- content/models-data.js, content/models.json (sibling staging, unchanged in shape)
- index.html (adds shim + cleanup script tags)
- app.js, model-viewer.js, lab/lab.js (sibling staging, unchanged by this job except as staged)
- sw.js (cache v30, adds boot + shim + cleanup + favorites + Madelyn profile, keeps the v29 anatomy assets)
- docs/favorites-main-screen.md (sibling job)
- docs/clean-professional-ui.md (this doc)
