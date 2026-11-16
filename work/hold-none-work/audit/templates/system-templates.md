# System templates — designs to build on top of

Plain simple language. Each system below is a structure, not a copied file.
Build Jay's own code from the structure. The source repos that inspired the structure
are named, but no code or data was copied from them.

## 1. Touch / poke / orbit (phone first)

Structure, from physics-playground-pwa `lab/lab-touch.js` (already Jay's own code):
- One finger down: if it lands within 42 px of a jiggle dot/target, that lab claims the
  touch and pokes. If not, the touch belongs to the camera (OrbitControls).
- Two fingers: never claimed by poke. Pinch zoom always stays with the camera.
- Tap window 320 ms. Hold 500 ms. Double-tap cancels the first tap's poke (no double poke).
- Build on it: add new targets by pushing `{x, y}` dots. Add a new poke type (soft press,
  flick, hold-and-drag) as a new lab that follows the same claim rule: claim only your
  own dots, give everything else back to the camera.

## 2. Jiggle / softbody

Structure, from blend-physics-playground jiggle labs + PWA jiggle/softbody labs:
- Each soft part gets three numbers: stiffness, damping, delay (see animation templates).
- The body moves first (bones). The soft part follows, late, then springs back.
- Tune with bounce-jiggle-test, one number at a time, on a real model, before any dance.
- Build on it: add a new soft part by copying the chest entry, renaming it, and tuning it.
  Do not add a soft part by copying a game's softbody code.

## 3. Funnel / rod (biomechanics sandbox)

Structure, from Funnel repo `SoftFunnel.tsx` + `HardCylinder.tsx`, already ported in
PWA `lab/lab-funnel.js`:
- Soft funnel = a mesh of points, each with a rest position. Each frame: spring pull back
  to rest (stiffness), slow down (damping), stretch past a yield point (rest moves a little),
  tear past a tear point (rest breaks), push out so volume is kept.
- Hard cylinder = a solid rod that pushes funnel points out of itself (no clipping) + grip
  friction so the funnel sticks a little while sliding.
- Build on it: change stiffness, yield, tear, and grip numbers. Change the funnel shape.
  Keep user-facing words plain and non-clinical.

## 4. Customiser (mirror / wardrobe)

Structure, from Bannon `CharacterForge.ts` / `bannon_customizer.js` pattern + the
Cyberpunk-style customiser pattern (pattern only, no game files):
- Steps: pick a base → change sliders (body shape, colours, hair, clothes) → preview in
  a mirror room → save as a preset (numbers only, not a model file).
- Presets are text. They can be shared as text. Model files stay local.
- Build on it: add a slider by adding one number to the preset + one control in the panel.
  Sliders that already exist in Physique Lab's morph lab are the starting set.

## 5. Town / life-sim

Structure, from `life-sim-template.json` + PWA `local/life-sim/`:
- Clock (one day = 20 real minutes, changeable) → schedule (where a character is, by hour)
  → needs (energy, hunger, fun, affection, each 0–100, draining per hour) → actions
  (eat, sleep, talk, play) that refill needs → relationship flags that unlock dialogue.
- Build on it: add a place (copy a town_places entry), add a schedule row, add a need
  (copy a needs entry). Every new action is sit-to-stand + a template animation + a need change.

## 6. Dialogue

Structure, from `dialogue-template.json`:
- Line = text + choices. Choice = text + effect (numbers/flags) + next line.
- A line can require a flag. A "no / leave" choice must always exist and must work.
- Build on it: write Jay's own lines. Never copy lines from a game, book, or show.

## 7. Combat / moveset

Structure, from `combat-moveset-template.json`:
- Move = startup + active + recover + animation template name + effect + ragdoll flag.
- Change one timing number and one pose, and it is a new move.
- Build on it: add moves by copying a move entry. Ragdoll-on-hit is the only move that
  makes the body go loose — use it sparingly, or every fight looks like a fall.

## 8. Phone as the tool

Structure, from the phone-app pattern (Jay's own requirement: tap + rotate, like Prisma 3D
interaction, built from public UX patterns only — never Prisma 3D's code):
- Tap = poke / select. Drag = orbit. Pinch = zoom. Two-finger rotate = turn the model.
- The phone screen is the whole controller. No keyboard needed.
- Build on it: every new feature gets a phone gesture first (tap? drag? pinch?), then
  a button only if no gesture fits.

## What NOT to build from

- Full game animation files (stopped, per Jay's template priority).
- Extracted Steam game files, meshes, textures, scripts, or code (never).
- Leaked / gigaleak / teardown files (never).
- Another app's proprietary code (never — public UX patterns only).
