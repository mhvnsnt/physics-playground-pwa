# PATCH NOTES — Models Viewer fixes (live-site playthrough 2026-11-05 ~18:41)

**Source:** `mhvnsnt/physics-playground-pwa`, main HEAD `a8d580ae`, files as fetched
under `~/workspace/live-fix/main/`. Patched copies only — the repo was not
touched, nothing was pushed, no Blender, no browser. Adri's files were not
touched (separate coordinator owns them).

**Files in this dir:**
- `model-viewer.js` — patched (+152 lines vs main)
- `styles.css` — patched (+36 lines vs main)
- `viewer-harness.js` — node test harness used to verify the JS (stub DOM +
  stub THREE, runs the real patched file; `node viewer-harness.js`)

## Fix 1 — POKE (P0-3): tapping a loaded model now does something

**What the playthrough saw:** tapping a loaded model's torso did nothing.

**Changes — `model-viewer.js`:**
- L44–55 — poke state: `pokeRay`, `pokePtr`, `pokePulses`, and the honest
  counter `window.__viewerPoke = { count: 0, last: null, lastAt: 0 }`
  (count of pokes landed + name of the last target hit).
- L294–396 — the poke block: `onPokeDown` / `onPokeUp` / `onPokeCancel`
  (L300–316), `pokeTargetFor` (L317), `startPokePulse` (L322),
  `stepPokePulses` (L338), `fireJiggleImpulse` (L354), `handlePokeTap`
  (L374), plus the three `canvas.addEventListener('pointer…')` lines
  (L394–396).
- L145 — `animate()` steps active pulses every frame.
- L204 — `clearScene()` clears `pokePulses` so a pulse can't keep running
  on a removed model.

**How it works:** pointerdown records x/y/time; pointerup within **250 ms**
AND **<10 px** movement is a tap — anything else is an orbit drag and is
ignored. A second finger down cancels the pending tap (pinch, never a
poke). Listeners never call `preventDefault`/`stopPropagation`, so
OrbitControls rotate/zoom/pan are untouched. On a tap, a `THREE.Raycaster`
raycasts the loaded model group; on a hit it fires:
- a **visible spring pulse** on the hit mesh (or its nearest skinned
  parent): +5% scale swell with a small rotation wobble over 450 ms, then
  restores the exact pre-poke transform — no snap, no drift on re-poke;
- a short toast **"Poked \<model name\>"** — and nothing else. It never
  claims a deform or a jiggle that did not happen;
- `window.__viewerPoke.count++` and `last` = the hit object's name.
- a **best-effort jiggle impulse** (`fireJiggleImpulse`, L354): it tries
  `currentGroup.userData.v6Jiggle.impulse()` (the Lab world's Verlet jiggle,
  the only jiggle attachment found by reading the fetched code) and then a
  `window.Jiggle` with `impulse`/`poke`/`pokeAt`, all inside try/catch.
  **On the Models tab this will usually be absent** — `lab/lab-jiggle.js`
  is a lazy-loaded Lab 'physics' group file, and no `window.Jiggle` global
  exists anywhere in the fetched code — so the spring pulse alone is the
  visible reaction, by design. Taps on empty space do nothing (no poke,
  no toast).

**What the playthrough will now show:** tap Qhala's torso → she visibly
pulses (swell + wobble, ~half a second), toast "Poked Qhala" appears,
`window.__viewerPoke.count` is 1. Dragging still orbits; pinching still
zooms.

## Fix 2 — PAUSE HONESTY (P2-2): no dead "Pause" on a clipless model

**What the playthrough saw:** Qhala ("11 meshes, 0 clips", "Rest pose")
showed a Pause button that looked pressed but did nothing.

**Changes — `model-viewer.js`:**
- L267–290 (`onModelLoaded`): after the clips/idle setup,
  `hasMotion = (mixer && actions.length > 0) || !!idle`. `idle` is null
  exactly when there is no working procedural idle (the "Rest pose" case,
  or no ModelPrep at all); `mixer` exists only when real clips exist.
  - Motion exists → current behaviour, and the button is explicitly
    re-enabled (`disabled = false`, `aria-disabled` removed, "Pause",
    `aria-pressed="true"`), so a "No clip" model can't leave it disabled
    for the next model.
  - No motion → `disabled = true`, `aria-disabled = "true"`,
    text **"No clip"**, `aria-pressed="false"`.
- L463 — `btnPlay` click handler now returns early when `btnPlay.disabled`
  (belt-and-braces on top of the existing `!mixer && !idle` guard).

**Changes — `styles.css`:**
- L190–191 — `.btn:disabled { opacity: 0.45; cursor: default; }` (and no
  press-scale while disabled), so "No clip" reads as dimmed, not pressed.

**What the playthrough will now show:** Qhala loads → the button reads
**"No clip"**, dimmed, unclickable. A model with a real clip (or a working
procedural idle) still shows Pause/Play toggling as before.

## Fix 3 — SCROLL + OVERFLOW (P2-1): the 52-model list is reachable

**What the playthrough saw:** the 52-model list was unreachable by mouse
scroll (wheel did nothing, drag selected text, scroll position reset);
panels overflowed.

**Root causes found (read from the fetched files):**
1. `.model-list` was a **horizontal-only strip** (`display:flex` row,
   `overflow-x:auto`). A mouse wheel sends *vertical* scroll, so over the
   list the wheel did nothing by design. Dragging a chip selected its
   text instead of scrolling.
2. `renderModelList()` in `model-viewer.js` wiped `listEl.innerHTML` and
   rebuilt all 52 chips — including when the `content/models.json` fetch
   resolved after boot — which reset the scroll position to the top and
   dropped the active-row highlight.
3. `.demo-side` (the sheet under the canvas in portrait) was
   `flex: 0 0 auto` with **no overflow**, so when its content (local-load
   box + list + controls) was taller than the space under the 38vh canvas
   it was clipped with no way to reach it.
4. `.tab-panel` has `overflow:hidden` — that is the app shell and stays;
   scrolling is handled by the inner containers, not the panel.

**Changes — `styles.css`:**
- L340–362 — `.model-list` is now a **vertical list**: `flex-direction:
  column`, `max-height: 220px`, `overflow-y: auto`, `overflow-x: hidden`,
  `-webkit-overflow-scrolling: touch`, `overscroll-behavior: contain`,
  `touch-action: pan-y`, thin dark scrollbar. The wheel scrolls it on
  desktop; touch drags scroll it on phone. This is a deliberate layout
  change (horizontal chip strip → vertical scrolling list); the dark-glass
  look, chip styling, and 48 px thumb targets are unchanged.
  The same class styles `#labModelList`, so the Lab tab list gets the
  identical fix.
- L363–386 — `.model-chip` gets `user-select: none` /
  `-webkit-user-select: none` + `touch-action: manipulation` (drags scroll
  instead of selecting text), and `.model-chip .mc-name` gets ellipsis
  overflow so long names stay inside the row.
- L134–148 — `.demo-side` is now `flex: 0 1 auto; min-height: 0;
  overflow-y: auto` in portrait, so the sheet scrolls instead of
  clipping. The landscape rule (`flex: 0 0 240px`, already scrollable)
  still overrides it; the Lab tab's `.lab-side` already scrolled.

**Changes — `model-viewer.js`:**
- L164–193 — `renderModelList()` saves `scrollTop`/`scrollLeft` before
  the rebuild and restores them after, and re-applies `is-active` to the
  loaded model's row — matched **by name**, because a fetch re-render
  replaces the `MODELS` objects (object identity would miss).

**What the playthrough will now show:** wheel over the model list scrolls
through all 52 rows; dragging a chip scrolls instead of selecting text;
the list no longer snaps back to the top when `models.json` arrives; the
side sheet scrolls instead of clipping the controls off-screen.

**Checked, not a bug:** the `scrollIntoView` calls on `#localLoad`
(`lab__lab-boot.js:57`, `lab__lab-mainmenu-v2.js:159,277,327`) fire only
when the user explicitly taps "Load from this device" in a menu — they
scroll the sheet to the local-load box on purpose and never target the
model list, so they were left alone.

## Verification

- `node --check model-viewer.js` — **passes** (styles.css has no JS to
  check; the CSS diff was read through line by line).
- **No node DOM test exists in the repo for these files**, so a harness
  was written instead: `viewer-harness.js` in this dir runs the real
  patched `model-viewer.js` in a `vm` context against a stub DOM + stub
  THREE (fake skinned mesh, `ModelPrep` with `IdlePose.ok = false`, a
  controllable clock and fetch). `node viewer-harness.js` →
  **27/27 PASS**, covering: boot list render; Qhala 0-clip → disabled
  "No clip" + "Rest pose" + dead-click no-op; tap → poke counted, target
  recorded, toast "Poked Qhala", pulse swells mid-pulse and restores
  exactly; drag (100 px), slow press (300 ms), second finger, and
  empty-space tap all correctly NOT pokes; clip model → button re-enabled
  and Pause/Play toggles; scroll position + active highlight survive the
  `models.json` re-render.
- The repo's own `__viewerTest` hook was not changed.

## Could NOT verify without a browser (saying so plainly)

- **Real OrbitControls behaviour:** the harness stubs OrbitControls. That
  a quick tap doesn't also rotate the camera, and that the pulse is
  clearly visible on the real Qhala GLB (30 MB, slow to parse), needs a
  headed-browser check on the live site.
- **Real wheel/touch scrolling** of the vertical list and the side sheet
  (harness asserts scroll-position logic, not actual input events or
  layout) — needs a desktop + phone check.
- **The jiggle impulse path:** no jiggle system is loaded on the Models
  tab in the fetched code, so `fireJiggleImpulse` returning false there
  is expected and untestable here; if the Lab world ever attaches
  `v6Jiggle` to a Models-viewer model, that path fires — it was verified
  by reading `lab__lab-menus-v6-world.js:2850–2854,3263–3265` only.
- **Visual check** of the "No clip" dimming and the vertical list against
  the dark-glass look — needs eyes on the live page.

## Known remaining item (outside this patch's files)

- `lab__lab.js` `buildModelChips()` still wipes `#labModelList`
  (`innerHTML = ''`, line ~704; called from ~410, ~431, ~828). The CSS
  in this patch makes `#labModelList` scrollable, but a rebuild there
  still resets its `scrollTop`. The same 3-line save/restore used in
  `renderModelList()` should be applied to `buildModelChips()` by whoever
  owns `lab__lab.js`. Not patched here: the task's files were
  `model-viewer.js` + `styles.css`.
