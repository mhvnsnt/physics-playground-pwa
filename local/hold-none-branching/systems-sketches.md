# Systems sketches — one per branch, in original terms

Plain simple language. Each sketch is the same three lines, so a builder
can start from it without copying any game: what the player does, what
systems it needs, what template file it maps to. All numbers below are
starting numbers from our own templates, not any game's data.

## Sketch A — Combat (fight / kick / strike / weapons / items / Lyra guns)

- **What the player does:** Walk up to a rival or a dummy. Tap strike
  for a punch, a longer press or a second button for a kick. Pick up a
  weapon from a spawn pad, fire it with the fire button, reload when
  empty. A big hit knocks the other body back; a takedown makes it go
  loose briefly, then it gets back up. Health drops, a heal pickup or
  heal action brings it back. A match ends, a respawn timer runs, you
  are back in the world.
- **What systems it needs:** Moveset-as-data (every move = wind-up +
  hit moment + settle + effect + animation template); hit detection
  (one hit moment, one effect); health + damage + heal numbers;
  ragdoll-on-hit flag (on for takedown only, off for the rest);
  quick bar + inventory + weapon spawner + pickup spots; fire / reload /
  ammo-counter / reticle in Unreal, tap-fire + ammo number as a pattern
  in the phone lab; rival memory (results → tag); respawn + match
  phases (warm-up → playing → post-game).
- **What template file it maps to:**
  `hold-none-work/audit/templates/combat-moveset-template.json`
  (jab, cross, hook, takedown — copy one, change one number + one pose),
  `hold-none-work/audit/templates/animation-key-templates.json`,
  `hold-none-work/lyra/templates/animation-fight-attack.json`,
  `hold-none-work/lyra/templates/physics-mod-patterns.md`.
  Lyra objects behind it in Unreal: see `lyra-objects-inventory.md`
  (pistol / rifle / shotgun / grenade, `GA_Melee`, dash, respawn).

## Sketch B — Life-sim (town, days, needs, friends)

- **What the player does:** Live a day. Wake in the bedroom, eat in
  the kitchen, train in the gym, meet people in the square, talk in the
  cafe, sleep at night. Talk to raise friendship, give a gift to raise
  it faster, ignore someone and it slips. Watch needs: eat when hungry,
  sleep when tired, play or dance when flat.
- **What systems it needs:** Clock (one day = 20 real minutes, one
  changeable number) + schedule (hour → place → activity); needs
  (energy, hunger, fun, affection, each 0–100, draining per hour, with
  low warnings under 25); friendship flags (met → friend → close →
  partner) that gate dialogue lines; dialogue as lines + choices +
  effects + next line, with a "no / leave" choice that always works;
  places with uses (chair = sit, table = eat, stage = perform).
- **What template file it maps to:**
  `hold-none-work/audit/templates/life-sim-template.json`
  (clock, needs, schedule, town places, relationships),
  `hold-none-work/audit/templates/dialogue-template.json`,
  `hold-none-work/audit/templates/system-templates.md` (town / life-sim).

## Sketch C — Creator / Studio (make it, pose it, save it)

- **What the player does:** Move sliders to build a body from parts,
  pick a look, save the character card (name + adults-only flag, or it
  is rejected). Pose the character from a template (idle, walk, wave,
  dance), orbit the camera with a drag, pinch to zoom, save the scene.
  Bring that character into town, the arena, or the open world.
- **What systems it needs:** Maker sliders (each clamped 0–100) +
  character card gate; creature parts as extra sliders (limbs, tail,
  ears, bulk); posing from animation templates (keys + gaps between
  keys, loop check); camera orbit / zoom / rotate on the phone;
  scene save + load; skin/look settings (colour, roughness, subsurface
  feel, gloss — as settings, not a copied shader).
- **What template file it maps to:**
  `hold-none-work/lyra/templates/character-creation-template.json`,
  `hold-none-work/lyra/templates/animation-idle.json`,
  `animation-walk.json`, `animation-wave.json`, `animation-dance.json`,
  `hold-none-work/lyra/templates/animation-how-to-build.md`,
  `hold-none-work/lyra/templates/skin-shader-template.md`.

## Sketch D — Open world, GTA-style free direction

- **What the player does:** Roam town + wilds with no forced quest.
  Walk up to anything and press: sit, talk, pick up, train, fight,
  trade. Make up your own goal — explore every place, befriend
  everyone, win every match, build the biggest roster. Turn the
  consequence dials down for pure free play, or up for a world that
  pushes back.
- **What systems it needs:** One connected world (places + wild spots
  as a list, not separate modes); one interaction gesture everywhere
  (walk up + press); standing per group (hostile / wary / neutral /
  friendly / allied) that opens or closes places, lines, and matches;
  ragdoll fall feel (body goes loose, physics briefly, back to idle);
  respawn back into the world, not into a menu; settings dials for
  damage, need drain, and day length.
- **What template file it maps to:**
  `hold-none-work/lyra/templates/menu-structure.json` (places as a
  tree), `hold-none-work/audit/templates/system-templates.md`
  (phone-as-tool, touch/poke),
  `hold-none-work/lyra/templates/physics-mod-patterns.md`,
  `hold-none-work/chimera/chimera-lab.js` (`createMix()` — systems +
  spots combine, no duplicates).

## Sketch E — Skyrim-style open world / quest / skill / crafting patterns

- **What the player does:** Roam the same open world, but now with a
  long game on top: pick up a task from a character or a place, do it
  (go somewhere, talk, bring an item, win a match), hand it in for
  standing or an item. Use a skill and it ticks up. Gather parts, take
  them to a workshop, combine them into an item you can use or wear.
- **What systems it needs:** Quest-as-data (starting flag + simple
  task + reward, no copied quest text); skills-by-doing (a number per
  skill + a small effect, e.g. a little faster or stronger); factions
  with five-band standing; crafting-as-data (recipe = 2–3 parts + a
  place = 1 item); gather spots (rock / tree / pickup, as a pattern
  from Lyra's Explorer sit/collect idea, rebuilt with our own objects);
  world-as-places (grow one place at a time).
- **What template file it maps to:**
  `hold-none-work/audit/templates/life-sim-template.json` (places +
  schedule, extended with a quest list),
  `hold-none-work/audit/templates/dialogue-template.json` (quest lines
  as dialogue), `hold-none-work/chimera/chimera-lab.js` (factions
  standing bands). No Skyrim file is mapped to — patterns only.

## Sketch F — GRE / teardown research patterns

- **What the player does:** Nothing in-game — this branch is research,
  not play. The player-facing result is better numbers and better
  shapes in Branches A–E: a match that paces well, a rival that
  remembers, an arena that feels like a place.
- **What systems it needs:** A question, not a file ("how should a
  match pace?", "how does a rival change after a loss?"); an answer
  written as our own numbers in our own templates; a check that the
  answer works in the mix layer without breaking other branches.
  No teardown file, no decompiled code, no reverse-engineered model
  is an input to this sketch.
- **What template file it maps to:** whichever branch template the
  question belongs to (combat template for fight pacing, life-sim
  template for social systems, creator template for builder shapes),
  plus `hold-none-work/chimera/chimera-lab.js` (rival memory, factions,
  mix layer). **Limit restated:** no GRE file was read in this job,
  and earlier notes conflict on what GRE even is (no repo named GRE
  found in one audit; a private `game-reverse-engineering` repo named
  in a later scope note). Until the parent confirms the exact source
  with Jay, this sketch stays a direction name only.

## Sketch G — The lab underneath it all

- **What the player does:** In the lab, tap a jiggle dot to poke it,
  drag elsewhere to orbit, pinch to zoom. Watch a spring settle, a
  body go loose and recover, a morph slide, a bulge respond. Play a
  video all the way through and take motion notes from continuous
  playback, not stills. Import a GLB, inspect it, check its rig, save
  it — on the device, never into a public repo.
- **What systems it needs:** Touch claim (tap near a dot = poke,
  everything else = camera); spring jiggle points (stiffness, damping,
  limits); softbody / ragdoll / morph / bulge / exertion labs, one at
  a time so each feel tunes alone; GLB import → inspect → rig-check →
  save flow; video viewer with continuous playback + notes.
- **What template file it maps to:**
  `hold-none-work/audit/templates/lab-template-touch-jiggle.js`,
  `hold-none-work/lyra/templates/physics-mod-patterns.md`,
  `hold-none-work/audit/templates/system-templates.md`
  (touch/poke, jiggle/softbody, funnel/rod shapes).

## How a builder uses these sketches

1. Pick one sketch. Copy its template file, do not edit the original.
2. Fill in only your own places, moves, lines, numbers, and names.
3. Test it in the lab first (does the move feel right? does the need
   drain at a sane rate? does the pose loop cleanly?).
4. Switch it on in the mix layer and check the combination test: does
   it still work when combat + life-sim + creator are all live?
5. If it only works alone, it is not done — back to the lab.
