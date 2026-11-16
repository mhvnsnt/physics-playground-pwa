# Build-our-own specs — fill the gaps with our own code, not paid code

Plain words first. Every spec below is built ONLY from public
behaviour and public docs: what a tool is seen to do from the
outside, and what public docs say it does. We write our own code
from scratch. We do NOT copy a paid tool's code, assets, or game
files. We do NOT open, copy, or rebuild a paid tool's private
code. We do NOT download or buy a paid thing to copy it.

If a spec would need a paid asset to work, that spec stops at
the free and own boundary, and says so plainly. That is Spec 8.

All specs use the same shared pieces, so one fix helps every
character, not just one:
- One shared bone map: the bone names used in Blender, Unreal,
  and the phone lab are the same. Never make a second, different
  rig for the phone version.
- One shared physics profile per character: stiffness, damping,
  mass, and stretch limit per chain, saved as a small JSON record.
- Collision is always simple capsules and spheres on bones,
  never the render mesh.
- Phone budget: hero 50k triangles or less, 1K textures.
- Face language: ARKit-52 sliders, mapped per character to
  that character's own shape keys in Blender.

Every spec below has the same shape: what it does in everyday
words, inputs, outputs, and the step order — first in Unreal
(Mass, StateTree, Smart Objects), then in the phone lab.

---

## Spec 1 — Own routine states (gap from Hyper Routine, $169.99)

What it does, everyday words: a person has a day. They walk
around, patrol a path, sit down, sleep, cook, work, and go home.
If something scares them, they step back and crouch for a moment,
then go back to their day. If friends are near, they can spend
time together instead of standing alone.

Inputs:
- Schedule table: who, time of day, place, activity.
- Needs: hunger, energy, hygiene, fun, social. Each is a number
  from 0 to 100, going down over time.
- Smart Objects in the scene: bed, chair, bench, stove, each
  with a claim point and a use point.
- A scare trigger: a loud event, or a character walking too
  close too fast. The trigger type and strength only — no
  paid animation is copied.

Outputs:
- A StateTree state for each person, each moment: roam,
  patrol, sit, sleep, cook, work, go home, step back, crouch,
  spend time together.
- A claimed Smart Object, so two people do not sit in the
  same chair at once.
- A log line per state change, for testing: time, person,
  old state, new state, reason.

Step order — Unreal:
1. Build the schedule table as plain data, one row per person
   per time block. No code yet, just the table.
2. Build one Smart Object per furniture type: claim, use,
   release. Test with one person and one chair first.
3. Build StateTree states in this order: idle, walk to place,
   use Smart Object, go home. Test each one alone before
   adding the next.
4. Add roam and patrol: roam picks a nearby point at random,
   patrol follows a short list of points in order.
5. Add step back and crouch as simple states: step back moves
   away from the trigger, crouch lowers the body and changes
   face sliders to a worried look. Use our own keyframed pose,
   not a paid animation.
6. Add spend time together: if two friends are free and near
   each other, they pick a shared Smart Object (bench, table)
   and talk, using the dialogue system in WIRING-ORDER.md.
7. Test: one person for a full day, then five people, then
   a whole street. Check no two people claim the same chair,
   and no one gets stuck between states.

Step order — phone lab:
1. Load the same character GLB and the same bone map.
2. Load the same schedule table as JSON.
3. Play the same states as a simple loop: walk, sit, stand.
   The phone lab does not run Mass or StateTree — it plays
   the same states, with the same profile numbers, for testing.
4. Test on one character first, with tap to pick a person and
   rotate to look around, before adding more people.

Stop boundary: if a routine state would need a paid animation
file, stop. Use our own keyframed pose instead, and mark that
state as "own pose, not a paid animation".

## Spec 2 — Own scoring, so characters choose for themselves
## (gap from Wise Feline, price not shown)

What it does, everyday words: instead of always following the
schedule exactly, a character looks at everything they could do
right now, gives each choice points, and picks the highest.
Hungry scores eating high. Tired scores sleeping high. A friend
nearby scores talking high. That makes routines feel less robotic.

Inputs:
- Needs, 0 to 100 each: hunger, energy, hygiene, fun, social.
- Relationship scores: one number per other person, going up
  when they spend good time together, down when they argue.
- Time of day, distance to each Smart Object, and time since
  each activity was last done.
- Schedule: the planned activity, which still gets points, so
  a character does not ignore work all day just because fun
  scores high.

Outputs:
- A score for each possible action, and the winning action.
- A short reason, for testing: which need or relationship
  pushed the winner over the top.
- Saved memory: last action, last person talked to, and when.

Step order — Unreal:
1. Write the score table as plain data: each action, and how
   many points each need gives it. Example in plain words:
   eating gets points when hunger is low, sleeping gets points
   when energy is low. Numbers are tuned by testing, not copied
   from a paid tool.
2. Build the scorer in StateTree or a Behaviour Tree: each
   moment, score every action, pick the highest. Tie goes to
   the schedule, so no one freezes on a tie.
3. Add memory as saved variables: last action, last talk,
   time since. Memory changes scores a little, not a lot.
4. Add talk variables: friendship scores saved with the
   dialogue system, so talk changes future scores.
5. Test: set hunger low and watch eating win. Set energy low
   and watch sleeping win. Set both low and watch the nearer
   Smart Object win. If a character loops between two actions,
   add a small "just did this" penalty and re-test.

Step order — phone lab:
1. Load the same score table as JSON.
2. Show the scores for one character in a test view, so a
   choice can be checked by eye before it is trusted in Unreal.
3. Play the winning action as a simple state, same as Spec 1.

Stop boundary: no paid scoring code is copied. Our weights
are our own numbers, tuned by our own tests.

## Spec 3 — Own save and load (gap from Hyper Global Save,
## price not shown)

What it does, everyday words: when you save, the game writes
down where everyone is, how they feel, who they like, and what
they were doing. When you load, it puts everyone back, with
the same feelings and friendships, and the same props moved
or changed.

Inputs:
- Per-actor record: ID, type, position, rotation, and own
  small data — needs, mood, friendship scores, current
  activity, and which Smart Object was claimed.
- Save slots: one autosave slot, one manual slot.
- A version number, so an old save never loads silently
  into a newer build.

Outputs:
- A SaveGame file in Unreal, and a small JSON save in the
  phone lab, with the same record shape.
- On load: old copies removed, fresh copies placed from
  records, Smart Object claims cleared and re-claimed only
  if the person is still using that object.
- A load check: count of people saved, count placed back,
  and any record that failed to place, listed plainly.

Step order — Unreal:
1. Give every person and important prop a stable ID that
   never changes when the game restarts.
2. Write one save record per ID: type, position, rotation,
   needs, mood, friendships, activity. Keep it small.
3. Save on a timer (autosave) and on a button (manual save).
   Write to a new file first, then replace the old file, so
   a crash mid-save does not eat the old save.
4. Load: remove old copies, place fresh copies from records,
   restore needs and friendships, clear Smart Object claims,
   then let characters pick their next action normally.
5. Test: move five people, change their needs, save, quit,
   load, and check positions and needs match. Test travel
   between two small maps the same way.
6. Later, staged: save by World Partition cell, so a big
   town saves in pieces. That is a later step, not a
   first-version need. Mark it as later until the small
   version passes its tests.

Step order — phone lab:
1. Save the same record shape as JSON: character, profile,
   scene state, and time.
2. Load from JSON and place the same character back, with
   the same profile numbers.
3. Test: save, reload the page, check the character and
   profile match.

Stop boundary: if a large streamed-world save would need a
paid plugin's file format, stop. Our own record format is
the save format for this kit.

## Spec 4 — Own mood and face mapping (gap from Wise Feline
## emotion system, and from routine polish)

What it does, everyday words: how a character feels shows on
their face. Happy, tired, worried, or playful are not separate
systems — they are the same face sliders, moved by different
amounts. Talk and events change mood, mood changes the face,
and the face fades back slowly, never snapping to neutral.

Inputs:
- Mood numbers: happy, tired, worried, playful, each 0 to 1.
- Events: talk outcome, good time together, argument, scare,
  need getting very low.
- ARKit-52 face sliders, mapped per character to that
  character's own shape keys.

Outputs:
- Face slider values per character, each moment.
- A fade: mood rises fast, falls slowly, in steps, so the
  face never jumps.
- A test record: event, mood before, mood after, face
  sliders used.

Step order — Unreal:
1. Map ARKit-52 sliders to each character's shape keys once,
   and save that map per character. Never multiply every
   slider past its safe limit — test each slider at 0, 0.5,
   and 1.0, front and side, and write down its safe maximum.
2. Connect mood to sliders in plain rules: happy lifts the
   mouth corners, tired lowers the eyelids, worried raises
   the inner brows. One dominant mood at a time; other moods
   stay at or below 0.3, so faces do not mush together.
3. Connect talk outcomes to mood: good talk lifts happy and
   friendship, an argument lifts worried and lowers friendship.
4. Test: trigger each mood alone, watch the face, check for
   clipping at the safe maximum, then trigger two moods and
   check the dominant one wins.

Step order — phone lab:
1. Load the same face map and the same slider values.
2. Play the same mood on the same character GLB, and check
   it front and side before trusting it in Unreal.

Stop boundary: no paid emotion pack, face pack, or animation
file is copied. Our face sliders are our own shape keys on
our own base.

## Spec 5 — Own simple outfit (gap from Everyday Outfit, $29.00)

What it does, everyday words: a plain top and bottoms that fit
the shaped body, move with it, and do not clip through it when
the character walks or sits.

Inputs:
- The shaped body, with slider values written down.
- Plain outfit shapes made in Blender: simple top, simple
  bottoms, no paid outfit file.
- The same skeleton and the same bone map as the body.

Outputs:
- An outfit that follows the body skeleton, with the same
  bone names, exported with the same FBX and GLB steps.
- A clipping test record: walk, sit, bend, and which parts
  clipped, if any, and what was fixed.

Step order:
1. Shape the body first, write the slider values down, and
   do not change the body shape after the outfit is fitted.
2. Make the outfit shapes in Blender, a little larger than
   the body where it bends — hips, shoulders, knees.
3. Weight the outfit to the same bones as the body.
4. Test walk, sit, and bend. Fix clipping by moving outfit
   vertices or by loosening the fit, not by shrinking the body.
5. Make the phone version from the same outfit, same bones,
   50k triangles or less in total with the body.

Stop boundary: if an outfit would need a paid outfit file or
its textures, stop. Make a plainer own outfit instead.

## Spec 6 — Own materials for the free plus-size base
## (gap from VIII $19.00 and Patreon plus-size, price not shown)

What it does, everyday words: the free plus-size base has a
rig but no textures in the free version. Our own materials
give it skin, clothes, hair, and eyes that look right in
Blender, Unreal, and the phone lab, without copying paid
textures.

Inputs:
- MPFB and CC0 textures only, plus plain colours and
  roughness settings made by us.
- The free base mesh, with its UVs unchanged.
- The phone budget: 1K textures.

Outputs:
- A material set per character: skin, hair, eyes, clothes,
  each with a plain name and a texture size.
- The same material names in Blender, Unreal, and the phone
  lab, so a fix in one place is a fix everywhere.

Step order:
1. List what the free base is missing: skin texture, hair,
   eyes, clothes. Check the file, do not guess.
2. Fill skin and clothes from MPFB and CC0 textures first.
   If a texture is missing, use a plain colour with roughness
   set by hand, and mark it as "plain colour, texture to come".
3. Test in Blender, then in Unreal, then in the phone lab,
   with the same lighting check each time: front, side, and
   in motion, not just a still picture.
4. Shrink textures to 1K for the phone version, and check
   the look again. If it breaks, the UVs changed — fix that,
   do not make a second different material set.

Stop boundary: no paid texture is copied, re-coloured, or
traced. If a look cannot be made from free textures and plain
colours, mark it as "plain colour for now" and move on.

## Spec 7 — Own slider presets and own rigging
## (gaps from slim-thick, over-exaggerated, plus-size presets,
## and Tripo paid auto-rig)

What it does, everyday words: body types are not separate
models. They are the same clean base, with different slider
numbers, saved under our own preset names. Slim-thick, plus-size,
and over-exaggerated are OUR preset names, written in our own
notes, not creator labels, unless a creator page itself uses
those exact words. The report found 0 verified pages using
"slim-thick", "bimbo / over-exaggerated", or "thick in all the
right places" as creator labels, so we do not assign those
words to anyone else's model.

Inputs:
- MPFB base, or Blender Studio base, or Camille base.
- Slider names from the report: height, weight, muscle,
  waist width, hip width, chest/bust size, bust firmness,
  belly depth, thigh width, upper-arm width, shoulder width,
  leg length, neck length.
- Front and side views, and a clipping test at each step.

Outputs:
- A preset file per body type, with every slider value
  written down, and the base it was made on.
- A rigged character from that preset, with weights fixed
  at hips and shoulders, and a phone version from the same
  skeleton.
- A test record: walk, jump, bounce, dance, with bounce
  frequency, settle time, squash and volume return, and
  no clipping.

Step order — make a preset:
1. Start from the clean base. Change ONE slider, look from
   front AND side, write the value down. Repeat, one slider
   at a time. Never change the mesh count mid-shape, or shape
   keys, weights, and UVs break.
2. Slim-thick preset, our own name: smaller waist, wider
   hips and thighs, moderate overall weight. Test for clipping
   at hips and thighs.
3. Plus-size preset, our own name: wider waist, wider belly,
   wider arms, wider hips and thighs, at a higher weight.
   Test for clipping at belly, arms, and thighs.
4. Over-exaggerated preset, our own name: hip, thigh, and
   chest sliders pushed further, one step at a time, with a
   clipping test at each step. Stop at the step where clipping
   cannot be fixed — that step is past the safe limit.
5. Save each preset under its own name, with its base and
   its values, in our own notes. Never present a preset name
   as a creator's label.

Step order — rig that preset:
1. Clean the mesh: apply scale and rotation, remove duplicate
   vertices, check for holes, T-pose or A-pose, feet on the
   ground, facing the same way every time.
2. Rigify: place the meta-rig bones inside the body, match
   hips, spine, chest, neck, head, shoulders, arms, hands,
   legs, feet. Generate the control rig.
3. Weight-paint: each vertex follows the nearest bone or
   bones, with smooth falloff at shoulders, hips, elbows,
   and knees. Bend every joint to its limit, look for
   pinching or collapsing, fix weights, do not just add
   more bones.
4. Face: add 5 face sliders and 5 body sliders by hand,
   test each at 0, 0.5, and 1.0, using the ARKit-52 map from
   Spec 4.
5. Physics, one chain at a time, never stacked: chest, hip,
   thigh, belly, hair, tail or ears if the character has them.
   Each chain gets its own stiffness, damping, mass, and
   stretch limit in the shared profile. In Blender, use
   Wiggle 2, Bone Physics, or MustardUI jiggle cages for
   preview. In Unreal, use one spring or softbody system
   per chain. In the phone lab, use the same profile numbers.
6. Phone version: duplicate the finished character, cut to
   50k triangles or less, 1K textures, same skeleton, same
   bone names, same shape-key names where possible. Test the
   phone version with the same animation — if it breaks, the
   bone map changed, fix that, do not make a second rig.
7. Export twice from the same Blender file: FBX for Unreal,
   with skeleton and baked keyframes, and GLB for web and
   phone, with the same bone map and Meshopt compression
   if used — do not add a second compressor. In Unreal, run
   the IK Retargeter to the Manny and Quinn mannequin skeleton
   once per source rig type, then reuse that retargeter for
   every character and animation on that rig type.
8. Tripo rebuild, last: take one Tripo mesh, rebuild its
   proportions on the MPFB base using steps 1 to 7 above,
   compare the two side by side, and keep the MPFB version
   as the game character. The Tripo mesh itself is never the
   final rigged character.

Stop boundary: if a preset would need a paid model's mesh,
textures, or rig, stop. Use the clean base and our own slider
numbers instead.

## Spec 8 — What we stop at, plainly

These gaps are NOT filled, and are not filled by copying,
buying, or guessing:
- A paid tool's code, assets, animations, textures, or file
  format. If our own build would need to open or copy a paid
  file to work, stop at the free and own boundary and mark
  that part as "not covered yet".
- A shipped game's characters, art, world, or content, from
  inZOI, Sims, Tomodachi, or any other game. Study the pattern,
  build our own world.
- A real person's likeness for publishing, sharing, or selling.
  A private build stays private. Publishing, sharing, or selling
  a real person's likeness needs that person's documented
  approval for that specific person and that specific use.
  A verbal claim is not documentation. Until that approval is
  documented, the build stays private and is not shared.
- Anything involving a minor, never, no exception.
- Anything collected without permission, or sent in confidence.
  References live in private and local storage only, in a
  folder that is not in a public repo, covered by a .gitignore,
  using a code name where possible. References guide slider
  values and sculpting only. They are NOT pasted as a texture,
  NOT used as an AI training set by default, and NOT uploaded
  to a third-party face service by default.
- A paid thing bought later does not change this rule: if the
  user gets a paid thing later, with his own money and his own
  approval, that paid thing is wired in under its own licence
  at that time, as a separate step. It is not back-filled into
  these own-build specs as if it had been free all along.
