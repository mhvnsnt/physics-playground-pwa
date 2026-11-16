# Chimera Phase 1 PWA — first-run flow (original code)

Open `index.html` in a browser. No build step, no install, no login,
no server, no model file, no Lyra file.

## The flow, in order

1. **Boot** — progress bar, then "Continue — adults only, 18+".
   Confirming 18+ unlocks the rest on this device only.
2. **Main menu** — Play, Character Select, Studio / Maker, Settings.
   Play goes to the tutorial until the tutorial is finished, then
   straight to the sandbox.
3. **Character Select** — roster (Kiriko, Adri, Qhala first, then the
   rest). Live canvas preview: drag to rotate, short tap to poke,
   wheel / pinch to zoom, arrow keys rotate, Enter picks. A greyed-out
   roster entry cannot be picked and does not crash the page.
4. **Tutorial sandbox** — 5 steps, each ticked off only when you
   actually do it: move, tap / poke, jiggle / physics react,
   camera, save pose. Finish unlocks the sandbox.
5. **Sandbox + first goal** — free play with 4 goal steps: pick a
   model, pick an animation, test physics, save a pose. When all 4
   are done, a "First sandbox goal complete!" banner shows.
6. **Studio / Maker** — pick a character, a pose, and physics bounce,
   save the setup. Saving here also counts as a saved pose.
7. **Settings** — picture, sound, touch, comfort; saved on this device
   only, in browser storage. Nothing is sent anywhere.

## What the preview is — and is not

The preview is a simple figure drawn on a canvas in `app.js`, with a
spring bounce when poked with physics on. It is NOT a real character
model, NOT a real body simulation, and NOT proof that a real model
loads or that phone physics runs at a given speed. It proves the
first-run flow, the tap / rotate interaction, and the goal tracking
work in sequence. Real models, real animation clips, and real
soft-body physics are later steps, tested on their own.

## Saved progress

First-run progress lives under browser-storage key `chimera-phase1-v1`
(adult confirmation, picked character, tutorial steps, goal steps,
saved pose). Settings live under `chimera-phase1-settings`. "Start
fresh" on the boot screen clears the first-run key.

## Licence boundary

Lyra content is UE-Only Content, licensed for use only with Unreal
Engine-based products. It stays in the Unreal project. Nothing from
Lyra — no art, texture, widget, Blueprint, or line of code — is in
this folder. This page is original pattern work: same jobs (boot,
menu, select, settings), different words, layout, and code.
