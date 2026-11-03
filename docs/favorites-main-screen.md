# Favorites main screen — 2026-11-03

Jay confirmed 2026-11-03 ~08:38: yes, use his favorites list to choose the
main screen order, and start showing screenshots and video of the game,
menus, and boot screen — he had not seen any of it yet.

## Order (confirmed)

1. Adri
2. Kiriko — original, SultryRenders, NOT the curvy version
3. Qhala
4. Daldri
5. Conduit
6. Melanie Hazelton
7. Jessy 2.0 (honorary)
8. Kasumi (honorary)
9. Chun-li Summer (honorary)

## What changed in the app

- New boot screen: shows first, "Physique Lab" + "Tap to start".
- New main menu, in Chimera Phase 1 order: Play, Character Select,
  Studio / Maker, Settings.
- Character Select shows the favorites above, with a live preview area
  (the Models 3D window) and the tap/rotate hint.
- The top of the Models list now has a "★ Favorites — your picks first"
  box with the same order. A "☰ Menu" button in the top bar reopens the
  main menu at any time.

## Honest limit — read this before claiming favorites are "in the app"

Only Qhala of the favorites has her file in the repo today
(`examples/qhala/Qhala.glb`, 3,531,852 B, verified at HEAD).
Jessy 2.0 is listed in `content/models.json` but her file
(`jessy_phone.glb`) is device-only — tapping her shows the app's own
"load from this device" hint, not a broken download.
Adri, Kiriko, Daldri, Conduit, Melanie Hazelton, Kasumi, and
Chun-li Summer are device-only files (local GLBs, not in the repo).
Their rows say "Load from this device" and take you to the device-load
buttons. Nothing in `lab/lab-boot.js` pretends a device-only model is
served, and the served model list itself was NOT reordered — the
favorites box sits on top of it, so the served list stays truthful.

Files: `lab/lab-boot.js` (boot + menu + favorites box),
`content/favorites.json` (this order, machine-readable),
`index.html` (loads lab-boot.js last), `sw.js` cache v27 → v28.

## Revert

Delete the `lab-boot.js` script tag from `index.html`, delete
`lab/lab-boot.js` and `content/favorites.json`, and set the cache back
to v27. The served model list and labs are untouched by this change.

## Portrait fix in this change

On a phone held upright, the Models 3D window used to collapse to
almost no height, because the panel below it is tall — so you could
load a model and still not see her. `lab-boot.js` now gives the Models
3D window a fixed 38vh height in portrait, so the model shows at the
top with the favorites below it. Verified in the portrait screenshot
below (Pond rendering, favorites list under her). Landscape was
already fine (row layout, canvas 634×293 in the test).

## Screenshots / video from the real served build (headless test)

Captured in Chrome for Testing 141, phone viewport 390×844 (model
landscape shot 844×390), from the served code in this push plus local
test copies of the served model files (Scarlett/Pond/Madelyn GLBs,
same names as the repo examples; Qhala's repo file was verified at
HEAD but was not copied into the test build, so Qhala was not used
for a render shot — only Pond, whose file was in the test build).
- boot-screen.png — boot screen, "Tap to start"
- main-menu.png — Play / Character Select / Studio-Maker / Settings
- character-select.png — favorites 1–9 in order
- models-favorites.png — Models tab, favorites box on top
- pond-model-portrait.png — Pond actually rendering in the app
  (portrait, after the 38vh fix), "Pond — 15 meshes, 0 clips"
- pond-model-landscape.png — same Pond render, landscape
- lab-picker.png — Lab picker, 24 labs confirmed in code
- walkthrough.mp4 — 6 s, 390×844, 10 fps: the captured walkthrough
  steps held in order (boot → menu → character select → models →
  lab → Pond). This is a step-held walkthrough from real screenshots,
  not a smooth 60 fps screen recording.
