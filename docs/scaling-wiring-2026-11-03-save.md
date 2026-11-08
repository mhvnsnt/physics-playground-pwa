# Saves & Collection (directions 28–29)

In plain words: you can now save a character, a pose, a face, or a scene as its own separate save, find it again in your collection, check whether anything it needs is missing, load it back, or delete it. Saves are versioned, so saving over the same slot steps the version up instead of quietly replacing it, and the panel says plainly that saves aim for under 200 ms each. A short first goal walks you through moving, poking, jiggling, moving the camera, and saving a pose; once all five are ticked, free play is marked unlocked. Milestones for your first pose saved, first scene saved, and first character collected light up only when those things really happen in the panel.

## Controls

- Save form: character name, pose name, face name, and scene name boxes, plus a Save button.
- Save-kind buttons: Pose, Face, Scene, Character — each kind is saved and shown separately.
- Save list: Load, Check, and Delete buttons on every save. Check names any missing item by name and never swaps in a replacement.
- Collection browser: All, Favorites, Served, Device-only, and Not yet downloaded filters, a search box, Favourite/Unfavourite buttons, and a recent-saves list.
- First-goal checklist: tick-off buttons for move, poke, jiggle, camera, and save a pose, with a "free play unlocked" readout once all five are done.
- Milestones list: first pose saved, first scene saved, first character collected.

## Tests

9 of 9 tests pass (`node --test scaling-save.test.js`): exact save format `physique-lab.save/1`, version increment on re-save, missing-asset naming, separate save kinds, collection filters and search, recent ordering, first-goal completion only with all five steps, milestones on real events, and panel building with the plain-DOM fallback when `Lab.ui` is missing.

## Not done

- Nothing is pushed to GitHub (per task: no push), and there is no phone test.
- Saves live in memory in this lab, with localStorage used only if available and guarded so a missing store never crashes the panel; a real repo-wide save store is not wired in here.
- No model, texture, clip, or character file is claimed to exist: the collection starts empty unless the host passes items in, and a character is only added to the collection when you actually save one in the panel.
