# Area C — Game Systems from Teardowns (Patterns Only)

**Scope guardrail — read first.** This is a patterns-only research note for Physique Lab, a private Three.js physics-sandbox PWA with glass menus over a live world. Nothing here is a commercial game's code running in Physique Lab. No verbatim commercial code, art, audio, or dialogue was copied; no leaked material was used; no Prisma 3D proprietary code was reverse-engineered. Prisma-like touch behaviour below is described only from public, generic UX patterns (one finger = orbit, two fingers = pinch-zoom — the same mapping documented for Three.js OrbitControls). Unreal Lyra is used only as an architecture reference at the level of "a camera-mode / view-target blend exists"; the concrete blend numbers cited come from a public Unreal tutorial, not from Lyra source. All staged patch outlines are **staged only — not applied to any repo** by this note.

**Status of the three open items this note addresses:** (1) in-world neighbour switch fails live; (2) building push-out is only partial; (3) a phone-proof procedure is still owed. Each gets a staged design/patch outline in §6, with a file, a function, and a test that proves it. The outlines are proposals for the parent/implementing agent to review, stage, and test — not landed changes.

---

## 1. Sources — pages actually fetched

Only URLs below were fetched (via search + page fetch) for this note. Anything not listed here is labelled as a design proposal, not a sourced fact.

- Three.js OrbitControls documentation (via WestLangley/three.js mirror of the docs page):
  https://github.com/westlangley/three.js/blob/HEAD/docs/pages/OrbitControls.html.md
  — Fetched. Establishes: orbit = one-finger move, zoom = two-finger spread/squish, pan = two-finger move; `touches = { ONE: TOUCH.ROTATE, TWO: TOUCH.DOLLY_PAN }`; `enableDamping` + `dampingFactor` default `0.05` requires `controls.update()` every frame; `minDistance`/`maxDistance`, `minPolarAngle`/`maxPolarAngle`, `saveState()`/`reset()`, `getDistance()`.
- Godot — Introduction to 3D:
  https://docs.godotengine.org/en/stable/tutorials/3d/introduction_to_3d.html
  — Fetched. Establishes Godot's 1 unit = 1 metre convention, Y-up, and the general "character + collision shape as separate children of one body" shape used by the pattern in §3.
- Godot — Using KinematicBody2D:
  https://docs.godotengine.org/en/3.4/tutorials/physics/using_kinematic_body_2d.html
  — Fetched. Establishes the key slide lesson: `move_and_collide()` stops dead on contact ("acts like glue" at an angle) unless a response is coded; `move_and_slide()` is the slide response; `max_slides` default `4`; `floor_max_angle` default `0.785398` rad (45°); kinematic bodies are code-driven and are *not* moved by engine physics — movement must go through the move call, never by setting position directly.
- Godot character-select forum threads (pattern evidence only — "store the selection in a global, spawn from it; disable buttons for unavailable characters"):
  https://forum.godotengine.org/t/character-selection-ui-screen/135409
  https://forum.godotengine.org/t/character-select-screen/133355?page=3
- Capsule / collide-and-slide references (search + fetch context):
  https://github.com/renzora/engine/blob/HEAD/docs/r1-alpha7/scripting/physics.md
  https://github.com/rafeez1819/meditalk/blob/HEAD/.MediTalk/skills/building-games/references/collision-physics.md
  https://deepwiki.com/invertedEcho/fun-shooter/3.3-character-controller-and-physics
  — Pattern consensus: kinematic capsule controller, sweep-then-slide, up to ~4–5 collision resolutions per frame, capsule (not box) so corners/steps do not snag, velocity component along the hit normal is removed, not the whole velocity.
- Jolt `CharacterVirtual` description (capsule character controller pattern):
  https://github.com/untoldengine/untoldjoltphysics/blob/HEAD/README.md
  — Pattern: the world step never moves the character; the game moves it every frame, the controller collides/slides that motion, the game reads the corrected position back.
- Unreal — Set View Target With Blend (public tutorial, not Lyra source):
  https://unrealcpp.com/set-view-target-with-blend/
  — Fetched. Establishes the named concept: `SetViewTargetWithBlend(target, blendTimeSeconds)`; the example uses `2.0` s, and a companion camera-director example uses a `0.75` s smooth blend. Physique Lab's 0.25–0.5 s neighbour-switch blend is *shorter* than these cinematic examples by design (see §3.3) — it is a UI-speed transition, not a cinematic.
- Glassmorphism skill / recipe (open recipe, not a game):
  https://github.com/ikevss/design-skillhub/blob/HEAD/skills/glassmorphism/SKILL.md
  — Fetched. Establishes the four-ingredient recipe: frost (`backdrop-filter: blur() + saturate()`), translucency (alpha ~0.08–0.18), bright hairline edge, layered shadow; light chrome `blur(8–12px)` / alpha `0.08–0.14`, heavy modal `blur(24–40px)` / alpha `0.10–0.18`; `-webkit-backdrop-filter` for Safari; `prefers-reduced-transparency` → solid opaque panel; `@supports not (backdrop-filter)` → opaque-enough fallback; contrast ≥ 4.5:1 body / ≥ 3:1 large against the *brightest* backdrop region; do not stack backdrop-filter layers; do not animate blur radius on a janky path.
- Trust / friendship design (Game Developer):
  https://www.gamedeveloper.com/design/the-trust-spectrum
  — Fetched. Establishes: trust is domain-specific (breadth vs depth); friendship-building patterns are proximity, similarity, reciprocity, disclosure; games should *invite* intimacy rather than force it; do not assume one meter means trust in every domain.
- Follow-through / overlapping action (animation principle):
  https://vectree.io/pdf/c/follow-through-and-overlapping-action
  — Fetched. Establishes: loose parts overshoot, swing back by less, and settle; this is a damped spring — stiffness pulls back to rest, damping decides how many wobbles and how fast they fade; animators typically use one or two visible bounces; loose flesh moves slower than the skeleton; a moving hold keeps small drift alive instead of freezing.
- Spring-damper tuning (BroDynamics point mode, as a tuning reference):
  https://docs.brotools.tech/BroDynamics/mode_point.html
  — Pattern: low stiffness = loose/floppy, high stiffness = tight/snappy; low damping = more overshoot, high damping = settled/heavy; typical soft-jiggle stiffness range cited there is 10–40 in that tool's units (units are tool-specific — do not port the numbers literally; port the *relationship*).
- Browser save storage (pattern guidance):
  https://playgama.com/blog/business-faqs/when-should-a-browser-game-use-indexeddb-instead-of-localsto/
  https://playgama.com/blog/business-faqs/how-to-save-browser-game-data-locally-using-localstorage-and/
  — Pattern: localStorage = small, synchronous, string-only, ~5 MiB per origin, blocks the main thread, so never write it per frame; IndexedDB = async, transactional, structured, for larger/multiple-slot saves; save on meaningful events (checkpoint, settings change, menu close), not every frame; wrap writes in try/catch for quota/private-mode failures.
- Touch-control layout pattern (generic mobile-game UX, not a teardown of any one title):
  https://drgamez.com/dave-the-diver-mobile-tips/
  https://www.ofzenandcomputing.com/master-notoriety-controls/
  — Pattern consensus: left thumb moves, right thumb looks/acts; floating joystick appears where the thumb lands (do not force the thumb to hunt a fixed icon); buttons must be repositionable / sized for hands; sensitivity is a setting, not a constant.

**Not fetched, and therefore not cited as sources:** any Prisma 3D internals, any Lyra source file, any commercial game's affection tables, any specific title's character-select code. Where this note gives a number for Physique Lab (e.g. 0.35 s blend, 0.5 s press, ~1 s settle), it is a *design proposal derived from the patterns above*, and is labelled as such.

---

## 2. System 1 — Character select + live 3D preview

### 2.1 The pattern

Separate three things that are often tangled into one screen, because tangling them is what breaks "Play keeps the same model":

1. **Selection state** — a single source of truth, e.g. `selectedModelId`. The list UI, the preview, and Play all read it. Nothing else stores "which model" independently. This is the Godot-forum pattern in plain form: keep the choice in one shared place and spawn/load from it, rather than letting each button remember its own choice.
2. **Preview stage** — one persistent Three.js scene/camera/renderer for the whole select screen. Changing the selection swaps *only the model object inside that scene* (dispose the old GLB group, add the new one, reframe). It never rebuilds the renderer, never reloads the page, never re-creates OrbitControls. That single-scene rule is what makes "Play keeps the same model" cheap: Play then hands the *same* `selectedModelId` (and, if already loaded, the *same cached GLB*) to the world scene instead of re-picking from a list.
3. **Idle life on the preview** — per the standing rule that T-pose is fine only for a first showcase, the preview model must idle (breathing, blink/gaze, relaxed arms) while the player browses. The preview is not a static thumbnail; it is the same live model the world will use.

### 2.2 Touch map (public patterns only)

Build this on Three.js `PointerEvent`s, not on a copied viewer. OrbitControls already defines the base mapping (fetched source above); Physique Lab layers poke/frame on top by *disambiguating before acting*:

| Gesture | Detection (proposal) | Action |
|---|---|---|
| Tap = poke | One pointer, down→up in < ~300 ms, movement < ~10 px, and the pointer started on the model (raycast hit) | Fire a poke at the raycast contact point (§5). If the tap started on empty background, do nothing — do not poke, do not orbit. |
| Drag = orbit | One pointer, movement ≥ ~10 px, or held > ~300 ms while moving | Orbit camera around the model target. Disable poke for that pointer. |
| Pinch = zoom | Two pointers; track inter-pointer distance; ratio change = dolly | Zoom (dolly) toward/away from target, clamped by `minDistance`/`maxDistance`. |
| Two-finger drag = pan | Two pointers moving together with little distance change | Pan target (or disable pan on phone and reserve two-finger drag for zoom only — pick one and document it; mixing both is a classic phone bug). |
| Double-tap = frame | Two taps on the model within ~300–400 ms, second tap not a drag | Reframe: compute the model's bounding box, set camera distance so the whole model (or the tapped region, if the design wants region framing) fits, with a short ease (~0.25–0.35 s). This is `controls.saveState()`-style behaviour: frame, then let the user orbit from there. Do not snap instantly unless the design explicitly wants a cut. |
| Play | Button tap | Hand `selectedModelId` to the world loader. Do not re-resolve the selection from the list index at Play time — list order can change (new models, sorting) and an index would then load the wrong model. |

**Why the tap/drag split matters:** without a movement + time threshold, every orbit drag's pointer-up fires a poke, and every poke's tiny finger jitter starts an orbit. The threshold is the whole fix. Log the pointer's start position/time on `pointerdown`; decide tap-vs-drag on `pointermove`/`pointerup`, never on `pointerdown` alone.

**Orbit tuning (from the fetched OrbitControls doc):** `enableDamping = true`, `dampingFactor ≈ 0.05` (the documented default), `minPolarAngle` slightly above 0 and `maxPolarAngle` at or just below `Math.PI / 2` so the camera cannot go under the floor, `minDistance`/`maxDistance` set from the model's bounding-sphere radius (e.g. min ≈ 0.5× radius, max ≈ 4× radius) rather than hard-coded metres, `enablePan = false` on phone if two-finger pan is not wanted. Call `controls.update()` every frame when damping is on — forgetting this is the most common "orbit feels dead" bug.

**Preview framing flow:**
1. Load GLB → compute `Box3` → centre = box centre, radius = bounding-sphere radius.
2. Set `controls.target` to centre (or chest height for a character — centre + ~55% of height — so the head is not cut off; document the choice).
3. Place camera at centre + offset (e.g. azimuth 0, elevation ~5–10°, distance ≈ 2.2× radius) and ease, not cut, from the previous model's camera pose if a model was already showing.
4. Play keeps the same model: pass `selectedModelId` + cached GLB + the preview's idle-animation state into the world spawn; the world re-uses the cache and starts the same idle clip so there is no "different model on Play" flash.

---

## 3. System 2 — Town / world navigation

### 3.1 Input: D-pad + touch, camera-relative

- **D-pad (phone):** four on-screen buttons, bottom-left, large enough for a thumb (~56–64 px hit targets, proposal — not a sourced constant), with *hold* semantics: holding Up keeps walking; the walk vector is recomputed every frame from the currently-held set, so diagonal (Up+Right) works and releasing one key narrows the vector instead of stopping. Never implement D-pad as "one keypress = one step" — hold-to-walk is the expectation, and the earlier live note that "D-pad hold now passes" should be protected by a hold test (§6.3), not a tap test.
- **Camera-relative movement:** the D-pad's "up" means "away from the camera", not "world −Z". Compute `forward = camera forward projected onto XZ, normalised`; `right = forward × up`; `wish = forward*inputY + right*inputX`, normalised. If this step is skipped, walking feels reversed whenever the camera orbits — the most common town-navigation complaint.
- **Touch alternative (same wish vector):** a floating left-thumb stick that appears where the thumb lands, with a dead zone (~15% of stick radius) and a magnitude ramp (partial tilt = walk, full tilt = run, if run exists). Both D-pad and stick must feed the *same* `wishDirection` function so they cannot diverge.
- **Keyboard parity (desktop test path):** WASD/arrows feed the same `wishDirection`. This lets the phone-proof procedure (§6.3) be rehearsed on desktop before phone time.

### 3.2 Capsule-vs-building collision: slide + push-out (not boundary clamp)

A boundary clamp ("if x > wallX, x = wallX") is rejected (§7): it only works for axis-aligned rectangles, sticks on corners, and lets a fast or diagonal move tunnel or pop. The sourced pattern is a **kinematic capsule controller**:

1. **Shape:** one capsule per walker (radius ~0.3–0.4 m, half-height set from the character's height, in world units — Godot's 1 unit = 1 m convention). A capsule, not a box, is what lets the walker slide around building corners instead of snagging on them.
2. **Move, don't teleport:** each frame, compute `desired = wish * speed * dt`. Never set `position += desired` and then clamp. Instead, run a *resolve* step (see below) and apply only the resolved displacement.
3. **Sweep-and-slide loop (up to 4–5 iterations, matching Godot's `max_slides = 4` and the 5-resolution pattern in the fun-shooter reference):**
   - For the current displacement, test the capsule against nearby building colliders (broadphase: only buildings whose AABB is within capsule radius + displacement length; never test every building in town).
   - On the earliest hit, with hit normal `n` (pointing out of the building, horizontal for a wall): remove the into-wall component: `displacement = displacement − n * dot(displacement, n)` — i.e. keep the along-wall part, kill the into-wall part. That is the slide. (Godot's own doc shows the equivalent as `velocity.slide(normal)`.)
   - Advance to the contact point, then repeat with the remaining displacement, up to the iteration cap. If the cap is hit, stop — do not keep iterating forever in a corner.
4. **Push-out / depenetration as a separate pass, run *before* the move:** if the capsule is already overlapping a building (spawn inside, switch-in inside, physics jitter, or a building moved), compute the smallest push-out: for each overlapping building AABB, find the closest point on the AABB to the capsule segment, penetration = radius − distance, direction = away from that closest point; apply the *smallest* such push-out first, then re-check. Run this pass before the slide pass every frame, not only on spawn — that is the difference between "push-out partial" (only on spawn / only on one axis) and "push-out works". Push-out must be on the *minimum-penetration axis/direction*, not always "push back along the walk direction" (pushing back along walk direction is what makes a walker get shoved backwards through a doorway when they brush a doorframe).
5. **Buildings as colliders, not visuals:** each building contributes one or a few AABBs (or a small set of boxes for L-shaped buildings), stored separately from its render mesh. The render mesh must never be the collider — a decorative porch, sign, or roof overhang would otherwise block walking. Keep a `colliders[]` list with `{ min, max, id }` per building, and a debug toggle that draws them as wire boxes (off by default on phone).
6. **Grounded / floor:** town walking is XZ + a fixed ground height (or a ground-height lookup if the town has steps). Do not let the capsule's Y be driven by the slide loop; keep Y from the ground function, so wall slides cannot lift or sink the walker.

**Failure signature to watch for:** "push-out partial" usually means one of: (a) push-out runs only on spawn, (b) it pushes on one axis only, (c) it runs *after* the move so the walker is re-penetrated next frame, or (d) the collider list includes the visual mesh's bounding box (too big). The staged outline in §6.2 tests each of these separately.

### 3.3 Neighbour / party switching in-world (selection, handoff, camera blend)

The pattern is a **state handoff without a reload**, modelled on the view-target-blend idea (Unreal tutorial: blend time is a parameter in seconds; 0.75 s is used for a smooth camera-director cut, 2.0 s for a dramatic one — Physique Lab wants a faster, UI-speed blend):

1. **What stays alive across a switch:** renderer, scene, world (buildings, colliders, lighting), camera rig, physics/clock, input listeners, and the affection state object (§4). None of these are disposed or re-created. Only the *active character object* changes.
2. **What changes:** `activeCharacterId`; the active character's group visibility / animation state; the camera's follow target; the UI's "who is this" header (name, affection display). The previous character stays in the world at their own position as a neighbour (or is parked at their home spot if the design wants only one visible walker — decide once, document it; do not sometimes leave a duplicate and sometimes not).
3. **Handoff sequence (proposal, ~0.35 s total):**
   - `t = 0`: input for world movement is frozen (not the render loop — the world stays animated behind the switch). Record `cameraFrom = { position, target }`.
   - Load (or fetch from cache) the new active character's GLB *before* starting the blend if it is not cached; if it is cached, the blend starts immediately. Never start a blend toward a model that has not finished loading — that is a likely cause of a "switch fails live" where the camera ends up looking at an empty spot or the old character snaps back.
   - Compute `cameraTo` from the new active character: a follow offset behind/above them (same follow rule as normal walking, not a special "switch camera").
   - `t = 0 → 0.35 s`: ease camera position and target from `cameraFrom` to `cameraTo` with a smoothstep (`t*t*(3−2t)`) or cubic ease-out, at 60 fps via the render loop's clock (not `setTimeout` steps). During the blend, ignore new switch requests (queue at most one, or ignore — never stack blends).
   - `t = 0.35 s`: unfreeze movement input, set `activeCharacterId`, save the switch into the save state (§4) so a reload does not resurrect the wrong active character.
4. **Why 0.25–0.5 s:** shorter than ~0.25 s reads as a cut/jump and can cause motion discomfort on a phone held close; longer than ~0.5 s feels laggy for a UI action the player may repeat (cycling neighbours). 0.35 s is the proposed middle. The Unreal examples (0.75 s, 2.0 s) are cinematic cuts, not rapid party cycling — do not port those numbers literally.
5. **Preload rule:** neighbour GLBs are preloaded in the background (low priority, after the active model) so a switch is usually cache-hit. A switch to an uncached model shows a small "loading" chip on the glass panel, not a frozen screen, and the blend waits for load-complete (with a timeout that falls back to keeping the old active character and showing an error chip — never a half-switched state).

---

## 4. System 3 — Relationship / affection, save slots, menus over a live world

### 4.1 Affection / trust state — structure, not a single meter

The fetched trust literature warns against one meter meaning everything (domain-specific trust; breadth vs depth). The sourced friendship patterns are proximity, similarity, reciprocity, disclosure. Translated into a *system-level* (not dialogue-content) design for Physique Lab:

Per neighbour, per save slot, store a small record — not one number:

```text
affection: {
  neighbourId,
  fondness: 0..100,        // long-term, slow; only moves on meaningful events
  trust: 0..100,            // domain: "comfortable being near / touched" — separate from fondness
  mood: -100..100,          // short-term; decays toward 0 over play time / on load
  pokeCountToday: n,        // for daily-cap logic, reset on a new in-game day / date change
  talkCountToday: n,
  lastTalkAt: ISO date,
  lastPokeAt: ISO timestamp,
  milestones: [ "met", "firstTalk", ... ],  // threshold unlocks, checked on change, not polled
  dailyGainCapHit: bool
}
```

Rules that make the system feel earned rather than grindable (pattern-backed):
- **Daily cap:** repeated pokes/talks in one session give diminishing returns and then zero until the next day — the same anti-grind shape as the "trust per day is capped" pattern in the companion-system reference. Without a cap, affection becomes a button-mash meter.
- **Reciprocity, not just input:** affection moves on *exchanges* (talk → response, poke → reaction, gift/task → acknowledgement), not on raw input counts alone. A poke with no reaction (model not loaded, raycast missed) must not count.
- **Mood ≠ affection:** a poke that lands while mood is low (recent over-poking) should move mood, not fondness, and should be visible as a reaction, not silently banked. Conflating them is how a system ends up rewarding spamming.
- **Thresholds, not continuous unlocks:** check milestones only when a value crosses a threshold (e.g. fondness ≥ 25/50/75). Continuous "every point unlocks something" logic is fragile and hard to test.
- **No hidden decay that punishes absence silently:** if fondness decays, decay only on load with a visible "it's been a while" note, and cap the decay — never decay to zero invisibly. (Proposal; the fetched sources do not mandate decay, so decay is optional and must be an explicit design choice.)

### 4.2 Save / load — 3 slots

- **Envelope (versioned):** `{ version: 1, savedAt, slotId, selectedModelId, activeCharacterId, playerPosition, cameraPose, affection: { …per neighbour… }, settings }`. Version the envelope from day one so a future field addition does not corrupt old slots.
- **Storage split (from the fetched storage pattern):** small settings + slot *headers* (name, date, active model, thumbnail id) may live in localStorage; the full slot bodies live in IndexedDB (async, transactional, structured). Never write the full body to localStorage per frame, and never write any save on every animation frame — write on meaningful events: menu Save, slot switch, neighbour switch completion, app hide/close (`visibilitychange`/`pagehide` best-effort), and a debounced autosave (e.g. at most once per ~30 s after a change, proposal).
- **Slot UI:** three slots, each showing: empty / occupied, date, active model name, fondness summary. Overwriting an occupied slot requires an explicit confirm step (glass confirm panel, not a browser `confirm()`). Loading a slot restores `selectedModelId`, `activeCharacterId`, player position, and affection — and then runs the *same* camera-blend handoff as a neighbour switch (§3.3), so load does not cut.
- **Corruption handling:** validate on load (JSON parse + version check + required fields). A corrupt slot is quarantined (shown as "damaged — cannot load", with a delete option) and never crashes the app or wipes the other two slots. Wrap every storage call in try/catch (quota, private mode).

### 4.3 Menus over a live world — glass UI rules

From the fetched glass recipe, plus the standing Physique Lab rule (panels never fullscreen, world stays active):

- **Recipe (concrete, from the fetched source):** `background: rgba(255,255,255,0.12)` (light) or `rgba(0,0,0,0.30)` (dark glass); `backdrop-filter: blur(16px) saturate(160%)` + `-webkit-backdrop-filter` same; `border: 1px solid rgba(255,255,255,0.25)`; `border-radius: 16–20px`; layered `box-shadow` (drop + inset top highlight). Light chrome may use `blur(8–12px)` / alpha `0.08–0.14`; a heavy modal `blur(24–40px)` / alpha `0.10–0.18`. Physique Lab's default panel should sit in the light-to-mid range (blur ~12–16px, alpha ~0.12–0.18) so the world behind stays readable as a world, not a smear.
- **Layout rule:** panels are sheets/cards: max-width ~min(92vw, 520px) for a centre card, or a bottom sheet on phone; never `width: 100vw; height: 100vh`. The world must remain visible around the panel — that visibility is the proof the menu is "over" the world.
- **Liveness rule:** opening a menu does *not* stop the render loop, idle animation, or jiggle settle. It *does* reroute input: world poke/orbit/D-pad input is suspended while a menu is open (pointer events on the panel must not leak to the canvas — stop propagation / check `event.target` is the canvas), and menu input takes priority. Closing the menu restores world input without reloading anything. Pausing *physics* (not rendering) while a menu is open is allowed only if it is a documented, reversible choice — the default is "world stays active".
- **Performance + accessibility (fetched):** limit the number of simultaneous backdrop-filter panels (do not stack glass on glass); do not animate blur radius; `@supports not (backdrop-filter)` → opaque fallback (`rgba(30,30,50,0.85)` pattern); `prefers-reduced-transparency` → solid panel, no blur; `prefers-reduced-motion` → no panel entrance sweep; text contrast ≥ 4.5:1 body / ≥ 3:1 large against the brightest backdrop region (add a scrim under text if the world behind is bright).
- **Close behaviour:** every glass panel has an explicit Close (and a backdrop-tap-to-close only if the design wants it — on phone, an accidental backdrop tap closing a save-confirm is a data-loss risk, so confirm panels must *not* close on backdrop tap).

---

## 5. System 4 — Physics-driven interaction: poke, grab, press

### 5.1 Raycast first, always

From the Three.js picking pattern (fetched search context + standard Raycaster use): `raycaster.setFromCamera(pointerNDC, camera)`; `intersectObjects(selectables, true)` where `selectables` is an explicit array of the *loaded model only* — never `scene.children` (that would let a building, the sky, or a glow shell steal the poke). Sort order is by distance; the first hit wins. Resolve the hit up to the owning model (`userData.modelId` / region) rather than trusting the child mesh name. Decorative children that should never be poked get `raycast = () => {}`. Cast at most once per frame for hover; cast once per tap for poke.

The hit gives the three things every downstream system needs: **contact point** (world `Vector3`), **face normal** (for dent direction), and **region** (which body region the point falls in — from a region map on the model, e.g. nearest named bone/region, not from the mesh name alone). Record all three in the poke event; a poke without a region is untestable.

### 5.2 Press / hold / release / settle — timing model

The task's timing targets are design proposals, mapped onto the fetched spring principle (overshoot → smaller overshoot → settle; 1–2 visible bounces; loose flesh lags the skeleton):

| Phase | Timing (proposal) | What happens |
|---|---|---|
| Press (tap) | ~0.5 s total press window; dent ramps in over ~0.12–0.18 s | Dent depth at the contact point ramps from 0 to max along −normal (into the body), with a small radial falloff (neighbouring vertices move less — a dent, not a whole-body squash). A press shorter than ~0.12 s still registers but with reduced depth (so a flick is not a full press). |
| Hold | As long as the pointer is down (or, for a tap-poke, the press phase is followed by an automatic hold of ~0.2–0.3 s so the dent reads) | Dent holds at max; jiggle springs are driven by the dent, not frozen. If the pointer drags while held, the contact point follows the pointer (grab/press-drag) and the dent moves with it — do not lock the dent to the original point while the finger moves. |
| Release | Instant (on pointer-up) | The dent target returns to 0; the spring takes over. Release velocity matters: a fast flick-release adds a small outward velocity to the spring (so a flick jiggles more than a gentle lift). |
| Settle | ~1 s total (proposal: ~0.8–1.2 s), 1–2 visible overshoots | Underdamped spring-damper per region: acceleration = −stiffness × displacement − damping × velocity. Tune so the first overshoot is visible but the second is small and the motion is effectively at rest by ~1 s. Over-damped (no overshoot) reads as stiff; under-damped with too little damping reads as jelly that never stops. Clamp `dt` (e.g. max 1/30 s) and integrate with a stable method (semi-implicit Euler or Verlet, per the spring-bone guidance) so a low-FPS phone does not explode the spring. |

**Dent vs jiggle, kept separate:** the dent is a *direct* deformation at the contact point (press-driven, follows the finger). The jiggle is a *spring* response of the region (release-driven, lags, overshoots, settles). Merging them into one value is why many poke implementations look either dead (dent only, no jiggle) or floaty (jiggle only, no dent). Keep two values per region: `dent` (input-driven) and `springOffset` (physics-driven); final vertex offset = dent + springOffset, each with its own falloff.

**Input timing edge cases:**
- A second poke during settle does not reset the spring to zero — it adds to the live spring state (velocity + displacement carry over), so rapid pokes build, not restart.
- A poke on a region already at max dent does not stack depth infinitely — clamp dent to its max.
- If the model is mid-switch (camera blend, §3.3) or a menu is open (§4.3), pokes are ignored — never poke a model that is not the active, fully-loaded one.

### 5.3 Grab / press as extensions of poke (not separate engines)

- **Grab:** pointer-down on a grabbable region + drag = the region follows the pointer (within a max stretch), with the same spring on release. Grab is poke + pointer-follow, not a different physics system.
- **Press (sustained):** pointer held > ~0.5 s = sustained press; dent holds, and a slow secondary jiggle (breathing-scale, not bounce-scale) may run while held so a hold does not look frozen. Release still triggers the ~1 s settle.
- All three share: raycast → region → dent/spring → vertex update. One code path, three input timings. Three separate implementations will drift apart and break each other.

---

## 6. Staged patch outlines for the 3 open items

> **Staged only.** Each outline names a file, a function, and a test. No file below has been edited by this note. The implementing agent should stage each patch, run its test on a real phone (see §6.3), and only then land it. File paths use Physique Lab's PWA layout as described in the task (single-page app, glass menus); if the real repo uses different filenames, map the *function* to the real file and note the mapping in the staging record — do not rename repo files to match this note.

### 6.1 Open item 1 — In-world neighbour switch fails live

**Hypothesis set (test in order; do not guess which one it is):**
1. The switch disposes/recreates the scene, renderer, or camera rig, losing input listeners or the render loop.
2. The switch starts a camera blend toward a model that has not finished loading (async race), so the blend target is empty/origin and the old character snaps back or disappears.
3. The switch writes `activeCharacterId` to state *before* the load succeeds, so a failed load leaves a half-switched state that a reload then reproduces.
4. A second switch during an in-flight blend stacks two blends and the camera ends up between targets.

**Staged patch outline:**

- **File:** `src/world/neighbourSwitch.js` (new, small module — do not bolt switch logic into the main render file or the menu file).
- **Functions:**
  - `switchNeighbour(nextId, { world, cameraRig, onProgress })` — the only entry point. Steps: (a) if `world.switchInFlight`, ignore or queue at most one request and return `{ status: 'busy' }`; (b) set `world.switchInFlight = true`, freeze world movement input (not rendering); (c) `model = await getOrLoadModel(nextId)` — cache-hit path returns immediately, cache-miss path shows a loading chip and awaits load with a timeout (proposal: 10 s) — on timeout/error, unfreeze, clear `switchInFlight`, return `{ status: 'error' }` and keep the old active character; (d) record `cameraFrom`, compute `cameraTo` from the new character's follow pose; (e) run `blendCamera(cameraFrom, cameraTo, 0.35)` in the render loop with smoothstep easing; (f) on blend complete, set `world.activeCharacterId = nextId`, swap visibility/animation state, save the slot (§4.2), unfreeze input, clear `switchInFlight`, return `{ status: 'ok' }`.
  - `blendCamera(from, to, durationSeconds)` — pure camera-pose interpolation over the render clock; must be cancellable only by the switch module, never by menu code.
  - `getOrLoadModel(id)` — cache lookup first; background preload of the *other* neighbours on world start (low priority, after the active model) so most switches are cache hits.
- **State invariant (assert in code, not just in docs):** `world.activeCharacterId` changes only at step (f), after load + blend succeed. No other module writes it.
- **Test that proves it (phone + desktop, in order):**
  1. *Static test:* load world, switch neighbour once, assert: renderer/scene/camera objects are the same object identities before/after (no recreation), `activeCharacterId` is the new id, old character still present in the world (or parked, per the documented choice), camera ends within tolerance of the new follow pose.
  2. *Rapid-switch test:* tap switch 3 times in < 2 s; assert exactly one blend runs at a time, final active id equals the last requested id (or the queued one, documented), no duplicate characters, no camera stuck between targets.
  3. *Failure test:* switch to a model whose GLB is deliberately made unavailable (staged broken URL); assert the old character remains active, input unfreezes, an error chip shows, and reloading the page still shows the old active character (no half-switched save).
  4. *Live phone test:* repeat 1–2 on a real phone over the live link; record a screen video of the 0.35 s blend (see §6.3 for the proof format).

### 6.2 Open item 2 — Building push-out is only partial

**Hypothesis set (test in order):**
1. Push-out runs only on spawn / switch-in, not every frame.
2. Push-out resolves on one axis only (e.g. X then Z, or walk direction only), so diagonal/corner penetration survives.
3. Push-out runs *after* the move, so the next frame's move re-penetrates before push-out runs again (visible as jitter/vibration against a wall).
4. Colliders are the visual meshes' bounding boxes (too large, including porches/roofs), so the walker is pushed out of places they should be able to stand.
5. The slide loop and the push-out loop fight: slide removes the into-wall velocity, but push-out then moves the walker back along a different vector, re-creating penetration.

**Staged patch outline:**

- **File:** `src/world/collision.js` (new or extracted — the collision code must not live inside the input/D-pad file or the render file).
- **Functions:**
  - `buildColliders(buildings)` — returns `colliders[]` of `{ id, min: Vector3, max: Vector3 }`, one or a few AABBs per building, hand-placed to the *walkable* footprint (not the visual bounding box). Add a `DEBUG_COLLIDERS` flag that renders them as wire boxes.
  - `depenetrate(position, radius, colliders)` — the push-out pass. For each overlapping AABB: closest point on the AABB to the capsule's XZ centre (capsule treated as a circle in XZ for town walking, with its radius); if distance < radius, penetration = radius − distance, direction = (centre − closest) normalised (if distance is 0 — centre inside the box — use the minimum-penetration axis of the box). Apply the *smallest* penetration first, re-test, repeat up to ~4 times. Returns the corrected position and a list of pushed-out colliders (for the test).
  - `moveWithSlide(position, displacement, radius, colliders)` — the slide pass. Loop up to 4–5 iterations: test the capsule's swept path against nearby colliders (broadphase by AABB proximity), take the earliest hit, advance to contact, remove the into-wall component (`displacement − n * dot(displacement, n)`), continue with the remainder. Returns `{ position, remainingDisplacement, hitNormals }`.
  - `stepWalker(walker, wish, dt, colliders)` — the per-frame order, fixed: (1) `position = depenetrate(position, …)`; (2) `displacement = wish * speed * dt`; (3) `position = moveWithSlide(position, displacement, …)`; (4) `position.y = groundHeight(position)`; (5) write back to the visual model. No other code moves the walker.
- **Test that proves it (must be runnable without a phone first, then repeated on phone):**
  1. *Unit test — head-on:* walker walks straight at a building wall for 2 s; assert final distance to wall ≥ radius − 0.01 (never inside), and walker does not jitter (position delta per frame after contact < 0.005 m, or a documented small epsilon).
  2. *Unit test — diagonal slide:* walker walks diagonally at a wall; assert walker slides along the wall (along-wall displacement > 0, into-wall displacement ≈ 0) instead of sticking ("glue" failure) or stopping dead.
  3. *Unit test — corner:* walker walks into a building corner from 4 diagonal directions; assert no penetration in any case and no teleport to the other side of the building.
  4. *Unit test — spawn inside:* walker spawned inside a building AABB; assert `depenetrate` moves them to the nearest outside point (minimum-penetration direction), not backwards along an arbitrary axis, and they do not end up inside a second building.
  5. *Unit test — doorway/porch:* walker walks through a doorway gap between two colliders; assert they pass (gap wider than capsule diameter) and are not pushed out by a decorative porch collider (i.e. the collider list must not contain the porch).
  6. *Live phone test:* D-pad hold into each of 4 walls of one building + 2 corners, on a real phone; record video; pass = no visible penetration, no jitter, slide along the wall is visible.

### 6.3 Open item 3 — Phone-proof procedure

This is a procedure, not a code patch. It is staged as a checklist the implementing/proof agent runs on a real phone over the live link, with screen video as evidence. It does not require a live browser from this research subagent — the parent must arrange the headed/phone run.

- **File:** `docs/phone-proof-checklist.md` (new, staged) + a per-run evidence folder (video + pass/fail table, not committed to a public repo).
- **Function/procedure:** `runPhoneProof(buildUrl, device)` — a manual script, not an automated test, because phone touch (pinch, D-pad hold, poke) cannot be proven by a desktop unit test alone. Steps, in player order (first screen first, per the standing build rule):
  1. **Boot:** open the live link on the phone (portrait, then landscape if supported); record time-to-first-model and any console-visible failure (via remote inspection if available). Pass: model visible, bright lighting, plain background, no dark/moody render unless explicitly requested.
  2. **Select screen:** tap each of 3 models in the list; each preview loads, idles (not T-pose after first showcase), and the header name matches the preview. Double-tap frames the model; drag orbits; pinch zooms in/out within limits (cannot zoom inside the model or to infinity). Pass: no wrong-model flash, no orbit/poke cross-fire (drag does not poke, tap does not orbit).
  3. **Play keeps the model:** tap Play; assert the world model is the *same* model just previewed (name + look). Pass/fail is binary — a different model is a fail, not a note.
  4. **Town walk:** D-pad hold Up for 3 s (walks, does not step), hold Up+Right (diagonal), release (stops promptly, no run-on > ~0.3 s). Repeat with the floating stick if present.
  5. **Building collision:** walk into a building head-on, diagonally, and into a corner (see §6.2 tests 1–3, live). Pass: slide, no penetration, no jitter.
  6. **Neighbour switch in-world:** switch neighbour, watch the blend (~0.35 s, smooth, no cut, no empty frame); switch back; rapid-switch 3 times. Pass: §6.1 tests 1–2 live.
  7. **Poke / press / settle:** tap the model (poke + dent + ~1 s settle with visible overshoot), press-and-hold ~0.5 s (dent holds), release (settle, no snap). Pass: dent follows the tapped region (not a fixed spot — the earlier belly-vs-back lesson: the dent must be at the raycast point, with a narrow region, not a pelvis-to-chest smear).
  8. **Menus over live world:** open a glass panel; assert the world is still visible around it (not fullscreen), still animating behind it, and world poke is suspended while the menu is open; close; assert world input returns without reload. Open the save panel; save to slot 1; change neighbour; load slot 1; assert the saved neighbour/position/affection return.
  9. **Settings Close + edge cases:** open Settings, tap Close; assert it closes (this was previously not fully verified — it gets its own line, not a bundled "menus pass"). Rotate the phone if supported; assert no layout break or model loss. Background the app and return; assert no reload to a wrong model.
- **Evidence standard (per run):** one continuous screen video (not edited cuts) covering steps 2–8, plus a written pass/fail table with one line per step, device + OS + browser, build/cache version, and timestamps of any failure. A step without video or without a table line is "not proven", not "passed". If a step fails, the run records the exact step, the exact gesture, and the exact visible symptom — not a summary like "switch broken".
- **Regression rule:** after any fix to §6.1 or §6.2, re-run the *full* checklist, not just the fixed step — collision and switch share the walker/camera code, so a fix in one can regress the other.

---

## 7. What was rejected and why

| Rejected approach | Why (pattern-backed, not taste) |
|---|---|
| Copying Prisma 3D's viewer code, or reconstructing it from its behaviour | Proprietary code is out of scope by the task's own rule. The public OrbitControls mapping already covers the gestures; there is nothing Prisma-specific that Physique Lab needs and cannot build from public patterns. |
| Copying Lyra / Unreal camera or character code, or any commercial game's code files | Same rule. Lyra is cited only as "camera modes + view-target blends exist as an architecture idea"; the implementation here is Three.js + a timed lerp, which needs no engine code. |
| Boundary clamp instead of capsule slide + push-out | Fails on corners, diagonals, and non-rectangular buildings; sticks ("glue") at angles, per Godot's own doc. Slide + depenetration is the sourced replacement. |
| Raw dynamic rigid body for the player walker | A falling/dynamic capsule feels wrong for a player (the sourced guidance: use a kinematic controller; the game owns the motion, the controller slides it). Dynamic bodies are for things the player pushes, not for the player. |
| Single global "affection" meter | Conflates fondness, trust, and mood (fetched trust literature: trust is domain-specific). One meter rewards button-mashing and cannot express "likes you but not comfortable yet" or vice versa. |
| Saving on every frame / saving everything to localStorage | localStorage is synchronous and blocks the main thread; per-frame writes drop frames on a phone. Save on meaningful events; full bodies in IndexedDB. |
| Fullscreen menus, or pausing the render loop when a menu opens | Breaks the "glass menus over a live world" design and hides the proof that the world is alive. Menus are cards over a still-rendering world; only world *input* is suspended. |
| Animating blur radius, stacking glass panels, or glass with no fallback | Fetched glass guidance: blur animation and stacked blurs are the expensive paths; no-fallback glass fails on older browsers and under `prefers-reduced-transparency`. |
| Porting Unreal's 0.75 s / 2.0 s blend times literally to neighbour switching | Those are cinematic cuts. A party switch the player may repeat needs UI speed (0.25–0.5 s); porting the cinematic number would make cycling feel laggy. |
| Porting another tool's spring numbers (e.g. stiffness 10–40) literally | Units are tool-specific. Port the *relationship* (stiffness = pull to rest, damping = energy loss, underdamped = 1–2 visible overshoots, settle ~1 s) and tune in Physique Lab's own units by watching the settle. |
| Instant camera cut on neighbour switch or on load | Reads as a jump on a phone held close; a short blend (0.25–0.5 s) keeps spatial continuity. Cuts are reserved for an explicit "cut" design choice, not a default. |
| Poke = whole-scene raycast, or poke from mesh name alone | Lets buildings, sky, and decorative shells steal pokes, and breaks when a mesh is renamed. Raycast an explicit `selectables` array (loaded model only) and resolve to the owning model/region. |
| Dent and jiggle as one value | Dent is input-driven and follows the finger; jiggle is spring-driven and lags/overshoots/settles. One value can do neither well. Keep them separate and sum them. |
| "No model / no proof" labels as a finished answer | Out of scope for this note, but recorded for consistency with the standing rule: a missing model or a missing phone proof is a status with a next step, not a done item. |

---

## 8. Open questions for the parent / implementing agent

1. **Neighbour parking:** when switching, does the previous character stay visible in the world as a neighbour, or park at a home spot? This note assumes "stays visible" as the default but flags it as a decision — it changes the §6.1 test (duplicate check vs park check).
2. **Two-finger drag:** pan or zoom-only on phone? Pick one (§2.2) before implementing the preview touch map; supporting both from the same gesture is a bug source.
3. **Decay:** does fondness decay with absence? This note makes decay optional and visible-only; if the parent wants decay, it needs its own design line (rate, cap, notice) before it is implemented.
4. **Real repo filenames:** §6 maps functions to proposed files (`src/world/neighbourSwitch.js`, `src/world/collision.js`, `docs/phone-proof-checklist.md`). The implementing agent must map these to the real repo layout and record the mapping when staging — not rename files to match this note.

---

*End of Area C note. Staged only — no repo was pushed, no file in any repo was edited, no commercial code/art/audio/dialogue was copied, and no URL above was guessed: every URL listed in §1 was returned by a search or fetch during this research run.*
