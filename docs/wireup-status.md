# Wiring the served app — plain words, honest status

This is the step where code that was sitting in `local/` (tested on its own,
not in the app) finally gets loaded by the real app. It is PARTIAL, not 100%.
Nothing here is phone-tested or real-model-tested yet.

## What was wired in this run

- **Touch & Poke lab (`lab/lab-touch.js`, lab name `touch`).** Tap near a
  dot to poke it. Drag anywhere else to move the camera, as before.
  Rule, kept exactly from the tested work: one finger only, within 42 px
  of a dot, claims the touch; 43 px away does not claim; two fingers are
  never claimed, so pinch zoom stays with the camera. Tap window 320 ms,
  double-tap cancels the first poke, hold 500 ms.
- **Save & Load lab (`lab/lab-save.js`, lab name `save`).** Saves with the
  schema `physique-lab.save/1`, in the browser's IndexedDB first, with a
  local-storage fallback. A save with a different schema is refused, not
  silently changed. Also exposed as `window.PhysicsLab.save = {save, load, list}`.
- **Rapier bridge (`lab/lab-rapier-bridge.js`).** A helper that starts OFF.
  It does NOT replace the jiggle or softbody solvers, and it does not load
  a Rapier engine file itself. While ON, it only hands a poke to the jiggle
  lab if that lab offers a `poke()` function; otherwise it does nothing.
- **Lab list (`lab/lab.js`).** Only change: `touch` and `save` added at the
  end of `Lab.order` (after `collection`), with their titles. Nothing else
  in that file was touched.
- **App page (`index.html`).** Only change: three script tags added after
  `lab-collection.js`, for the three new files above. Without those tags
  the new labs would never load, even though they are in the service
  worker list.
- **Offline list (`sw.js`).** Only change: the three new file paths added
  to ASSETS. The cache name was NOT bumped: the repo's `sw.js` already
  says `physics-playground-v19`, so the "held v19 bump" from older notes
  is already done, not still held. Verified from the repo file itself.

## Tests run in this job (all passed)

- `node --check` passed on all staged JS files (touch, save, bridge,
  lab.js, sw.js).
- `node wireup.test.mjs` — ALL PASS: 42 px claims (sideways and up/down),
  43 px does not claim, far points do not claim, no dots = no claim,
  first finger claims / second finger refused / finger can claim again
  after release, bridge starts OFF and `poke()` returns false while OFF,
  save schema is `physique-lab.save/1`, a good save round-trips, and a
  wrong-schema save is refused (not changed).
- A bug found during staging was fixed and re-tested: the touch lab's
  pointer-up originally never released its finger tracker, so a second tap
  would have been refused as a "second finger". It now releases on pointer-up.

## What is NOT done — read this before calling it 100%

1. **Jiggle `poke()` hookup NOT done.** Checked the served jiggle lab
   (`lab/lab-jiggle.js`): it does NOT expose a `poke()` function. So
   tapping a dot in the Touch lab today will only show the "Poke" note
   and change nothing in the jiggle model. Wiring a real poke into the
   jiggle lab is a separate, careful edit to that lab — it was NOT made
   here, because changing the jiggle solver blindly could break the
   working jiggle lab. Same caveat for the Rapier bridge in ON mode.
2. **Touch dots are placeholders.** Other labs can add real dots via
   `window.PhysicsLab.touchTargets`. Until they do, three fallback dots
   (100,60 / 200,60 / 300,60) are used. Those are NOT positions measured
   on a real model.
3. **Live browser registration NOT verified.** The labs register only if
   `window.PhysicsLab` exists when their scripts load. No browser test
   was run in this job.
4. **Phone test NOT done.** Touch feel, IndexedDB in a real mobile
   browser, and behaviour on a real model are all untested.
5. **Pinch caveat (existing app routing, not new code).** If a pinch
   starts with its first finger on a dot, that finger is claimed and the
   camera is disabled for that gesture. A pinch starting elsewhere is
   never claimed and works as before.
6. **Real-model test NOT done.** No model file was changed or added by
   this wiring. The physics numbers in the app are still defaults, not
   per-character measurements — see `docs/physics-wiring-status.md`.
