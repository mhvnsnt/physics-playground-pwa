# PWA equivalent UI — original pattern pages, NOT Lyra

Open `index.html` in a browser to try the menus: main menu, model menu,
character wheel, lab, town, fight, settings, credits, pause/back stack, dialogs.

Self-contained and loadable: `index.html` + `styles.css` + `app.js` only.
No server, build step, login, model file, Lyra file, or outside data file
is needed — the labs register and roster are embedded in `app.js` (mirrored
in `labs-register.json` for reuse). That is deliberate, so the page also
works opened straight from a folder (`file://`).

These pages are built from scratch. They do the same JOBS as game menus
(a main menu, a settings page, a HUD), but their words, layout, HTML,
CSS and JS are original. No Lyra UI asset, texture, Blueprint, or code
was copied into them, because Lyra content is UE-Only Content —
licensed for use only with Unreal Engine-based products.

See `mapping.md` for the screen-by-screen Lyra -> PWA map, what is
pattern vs what is original, and the exact test steps.
See `../TESTING.md` for the full test checklist, and `../templates/`
for the build-on-top templates (menu, HUD, settings, animation keys).
Character select / the wheel is OURS: vanilla Lyra has no character-select screen.
