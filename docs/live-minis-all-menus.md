# Live Minis + All Menus — 2026-11-03

Jay order 2026-11-03 ~09:19 CST, in plain words: every character rigged,
every menu authored, Character Select minis LIVE and animated — not static
cards. T-pose renders are saved and referenced, but they are NOT the
select art.

## What a live mini is

A mini is a small live 3D model in the select grid / menu thumbnail:
- Fully rigged (the loaded model's own rig, not a proxy).
- Animated: breath, idle sway, blink, gaze, plus a clip — REAL if the
  original file had one, RETARGETED if a pose track was retargeted via
  the 21-job bone map, AUTHORED if it was made in Blender / in this app.
  The label is always shown; a clip is never claimed as real when it is
  authored, and never claimed as retargeted when it is not.
- Hair, texture, eyes, eyebrows, lashes are the loaded model's own.
  A bald or clay mini means the load is broken, not that the mini is
  "stylised".
- T-pose is ONLY the first showcase. After that, motion only.
- If no model file is loaded, the card is a labelled fallback:
  portrait image if one exists, otherwise a "?" card that says
  "No portrait yet — model file not on disk" and is NOT playable.
  No character is faked as playable without a file.

## How a mini goes live (phone)

Load a GLB from this device in the Models tab / GLB Import lab.
The mini reuses the main viewer loader and clip list. If the model has
no clip, the mini runs the AUTHORED idle (breath 14–18/min, blink every
3–6 s for ~150 ms, gaze saccades, sway) so it is never a frozen statue.
Jiggle on a loaded model uses the shared defaults: Verlet 60 / 1.4 /
-9.8 and XPBD 12 / 0.12 / 0.8, tuned per character later, not invented
per character here.

## Served code

- `lab/lab-live-minis.js` — "Live Minis" lab: roster, pose picker
  (T-pose first-only, Idle, Walk, Dance, Sit, Lean), clip labels,
  tap-to-select, portrait fallback, one collapsed technical section.
- `lab/lab-all-menus.js` — "All Menus" lab: Boot, Main Menu,
  Character Select (live minis, favorites first), Studio/Maker,
  Settings (working, saved on device), Save/Load (working list on
  device), Pause, Lab picker, Models, Collection/Library, Archive,
  About, Demos, Drills, HUD, Life-sim, Fight, Studio.
  Lab.order now ends `… top5, liveminis, allmenus`.
- `content/character-rig-status.json` — per-character rig status
  (schema `physique-lab.character-rig-status/1`).

## T-pose / pose renders — saved and referenced, NOT select art

Existing renders, local only (binaries are not pushed via snapshot;
the repo references them at `content/portraits/<name>.png` and they
must be loaded from device / a binary route before the served menu
shows them):

- Kiriko full render: `kiriko-full-here.png` (1080×1080, Blender 5.2
  Cycles, hair/eyebrows/lashes/eyes on) and `kiriko_card.png` (1.2 MB).
- Kiriko T-pose showcase: `fullbody-demos/kiriko/kiriko_pass1_tpose.png`.
- Adri card: `adri_card.png` (4.5 MB, Blender 5.2 Workbench — Cycles
  died on Adri's Daz materials on this VM, labelled as Workbench).
- Jessy card: `jessy_card.png` (1.3 MB, Blender 5.2 Cycles 32 samples).
- Kiriko card video: `kiriko_card.mp4` (53 KB, camera orbit only,
  model static — labelled as such, NOT a live animation).

These are first-showcase / pose records. The select art is the live
mini system above.

## Teardown wiring — what was pulled over, pattern only

No commercial game file, code, art, decryption, extraction, or leaked
material was used. Systems were studied and rebuilt in own code:

- Fortnite / Lyra → boot, main menu, mode cards, ready-gated lobby
  pattern, HUD layout, pause stack, blended camera modes.
- Sims 4 → Maker sliders, needs, clock, action queue, relationships,
  skills, inventory/funds, lot/catalogue.
- Skyrim SE → three-pool HUD, compass strip, four-tab menu,
  categorised inventory + favourites + dual hand slots, skills,
  quest journal + map + fast travel pattern, eye/orbit camera.
- GTA V → protagonist switch pointer, rotating minimap + GPS route,
  wanted-heat state machine, in-game phone, radial weapon wheel,
  mission chains with checkpoint retry, partial-regen health.
- Koikatsu Party → Maker (base → face → hair slots → body → layered
  outfits → personality → save card), Studio (Workspace list, FK/IK
  pose, face vector, props, three lights, camera slots, timeline,
  separate character/pose/face/scene saves).
- Top Five Systems (11 categories × 5) → menus, maker, HUD, camera,
  life-sim, fight/frame data, physics, animation/retarget, face,
  studio, save/collection — each with a missing → wired mapping in
  `docs/top5-systems-study.md` and `docs/top5-systems-matrix.json`.

## Open kits pulled in (licence per item)

- Kenney UI Pack — CC0, 430+ UI pieces. Download was blocked (403
  hotlink protection) in the UI-art job, so no Kenney PNG is claimed
  as used; the menu CSS accepts those PNGs as drop-in replacements.
- Maaack Godot Game Template — MIT (menu/options/pause/save shell,
  adapted to web, no logo files).
- gohud — MIT (phone HUD/tab-bar pattern, adapted to web).
- Godot 4 UI — MIT engine (layout structure only).
- Three.js — MIT (viewer pattern only).
- Rapier — MIT/Apache (already used in the Lab).
- Rigify + Wiggle Bones 1.1.2 in Blender 5.2 — see Rigify/Wiggle docs.

## What is NOT done yet

- Six favorite portraits / model files: Qhala (file), Daldri,
  Conduit, Melanie Hazelton, Kasumi (file), Chun-li Summer (file) —
  labelled, not faked; they become playable only when their files
  are downloaded.
- Per-character jiggle tuning and Kiriko jiggle chains (still null,
  not invented).
- Live-browser tap video and real-phone test of the minis — headless
  screenshots + stitched video only in this job; live tap needs
  live-browser delegation.
- Served model renders for device-only favorites — cannot render
  without their GLBs loaded in the full app.
- Kenney PNGs — not downloaded (403), documented, not faked.
