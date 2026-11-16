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
