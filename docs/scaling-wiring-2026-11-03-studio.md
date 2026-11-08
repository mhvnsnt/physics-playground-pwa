# Pose & Photo Studio — summary

In plain words: Jay can now search poses, save favourites and loadouts, check whether a pose loops cleanly, step through a photo timeline with camera zoom and three lights, save a private character card as numbers only, and pick props and places — all inside one lab file, with every button changing something on screen.

## Controls

- Pose library: search box, source filter (REAL / RETARGETED / AUTHORED), Use and Save buttons per pose, Save loadout, Show recent, and a two-character section that shows labels only with no clip file invented.
- Photo and video studio: movement-style picker (linear / smooth / stepped), Add keyframe, Play one step, Hide controls for photo toggle, camera zoom slider, and key / fill / rim light sliders.
- Character card (private, device only): Height, Build, Smile and Face sliders, outfit and pose name boxes, Save card (version goes up by one each save), and Check missing items, which names any missing item instead of swapping something in silently.
- Props and toys: prop list showing attach point, size and movement type, plus Studio set and Bedroom set buttons.
- Places: bedroom, studio, beach and club buttons, each showing size, lights and where the camera starts.

## Tests

11 tests passed, 0 failed (`node --test scaling-studio.test.js`), covering search, loop check (pose-only match fails, both-match passes), timeline curves, card validation naming the missing asset, prop records, environment presets, and a stubbed-DOM buildControls run with no Lab.ui.

## Not done

No push to GitHub was made, no phone test was run, and no model, clip, texture or prop file is claimed to exist: the library starts with AUTHORED sample label entries only, two-character poses are labels only, and character cards store numbers and asset names only, with missing assets reported by name.
