# Wiring order — UI first, no stubs presented as done

Plain words first. Wire in this order. Do not skip ahead and
leave an empty screen behind. A step is done only when it can
be shown working — a first screen you can open, a person who
walks and sits, a talk choice that changes a friendship score,
a save that loads back. A plan file, a list, or a still picture
is NOT a done step. It is a plan, and it is labelled as a plan.

Status words used below:
- DONE: shown working, with a test record.
- PLAN ONLY: written here, not run, not shown working yet.
- NOT RUN: needs Unreal or Blender, which are NOT installed
  on this Linux VM, so this step cannot be run here. It is
  not done. It waits for a Windows or Mac machine with Unreal
  and Blender installed, or for Unreal and Blender to be
  installed on a machine that can run them.

Right now, every Unreal and Blender step in this file is
NOT RUN on this VM. The four files in this folder are PLAN ONLY.
That is honest, and it is not presented as a working build.

---

## Step 0 — Set up clean, before any model or photo lands near a repo

Status: NOT RUN for Unreal and Blender parts. The folder rules
below are PLAN ONLY until they are made on the real machine.

1. Make a private folder for models, references, and saves,
   covered by a .gitignore, that is NOT in a public repo.
   Model files, downloaded videos, cookies, and keys never
   go into a public repo. Tools, settings, pipeline files,
   and docs may go in a repo. Model files and paid content
   may not.
2. Use code names for reference folders where possible, for
   example `private-refs/<character-code>/front.jpg, side.jpg,
   back.jpg, face-front.jpg, face-side.jpg, notes.txt`.
   Proportions go in notes as ratios, not guesses. Face
   landmarks go in notes: eye spacing, brow shape, nose width,
   lip shape, jaw width.
3. Do not collect or store anything without permission,
   anything sent in confidence, or anything involving a minor,
   never, no exception.
4. Pick the shared bone map and the shared physics profile
   format first, and use them for every character after this.
   One bone map per rig type, reused for every model and
   animation on that type. Never make a second, different
   rig for the phone version.

Test to pass before moving on: the private folder exists,
the .gitignore covers it, and a test model file placed there
does not show up in the repo. If that test fails, stop here.

## Step 1 — First screen first (UI first)

Status: NOT RUN on this VM. Unreal is not installed here.

What the user sees first, in order:
1. A start screen with plain choices: New Town, Load Town,
   Make a Character, and a test room. No dead buttons. A
   button that does nothing is a stub — do not ship it as done.
2. New Town opens an empty town with one house, one street,
   and one person standing in it. Not a full town yet — one
   house and one person, working, is the first pass.
3. Load Town opens the save list. If no save exists, it says
   so plainly, and offers New Town instead of opening a blank
   screen.
4. Make a Character opens the character maker, which is
   Step 7 below. Until Step 7 passes, this button says plainly
   "character maker not ready yet" and does not pretend to work.
5. The test room opens one character, with tap to pick, rotate
   to look around, and pinch to zoom, like the phone interaction
   the user asked for. This is the room where jiggle, softbody,
   and face tests are shown, with movement, not a still picture.

Test to pass: open the game, tap New Town, see one house and
one person, tap the person, rotate around them, and close the
game without an error. If any button does nothing, that button
is not done.

## Step 2 — Clock, schedule, and needs

Status: NOT RUN on this VM. Unreal is not installed here.

In order:
1. Clock: a game clock that runs, with time of day shown on
   screen. Test: let it run, watch the time move, pause it,
   and check it stops.
2. Schedule table: who, when, where, what activity. Start
   with one person and four time blocks: morning, midday,
   evening, night. Test: at each block, the person heads to
   the right place.
3. Needs: hunger, energy, hygiene, fun, social, each 0 to 100,
   going down over time. Show the numbers in a test view, so
   a choice can be checked by eye. Test: let needs fall, watch
   the numbers fall, and check no need goes below 0 or above 100.
4. Needs drive choice, simple version first: the lowest need
   wins, unless the schedule says otherwise. Test: set hunger
   low, watch the person head to food. Set energy low, watch
   them head to bed.

Test to pass: one person lives a full day — wakes, eats, works
or plays, goes home, sleeps — with needs going down and back
up at the right times, and the clock matching the schedule.
If the person stands still all day, this step is not done.

## Step 3 — Smart Object use

Status: NOT RUN on this VM. Unreal is not installed here.

In order:
1. One Smart Object first: one chair. One person claims it,
   sits, stands, and releases it. Test with one person and one
   chair, alone, before adding more.
2. Add a bed, a bench, and a stove, one at a time, same test
   each time: claim, use, release, no two people in the same
   chair.
3. Add walk-to-place: the person walks to the Smart Object
   before using it, instead of teleporting to it. Test: watch
   them walk, sit, and stand, with no sliding through furniture.
4. Add the own routine states from OWN-BUILD-SPECS.md, Spec 1:
   roam, patrol, sit, sleep, cook, work, go home, step back,
   crouch, spend time together. One state at a time, tested
   alone, before the next is added.

Test to pass: five people in one house, each claiming a different
Smart Object, using it, and releasing it, with no double claims
and no one stuck. If two people sit in the same chair, this
step is not done.

## Step 4 — Talk: pick Yarn Spinner, NOT Ink as well

Status: NOT RUN on this VM. Unreal is not installed here.
Yarn Spinner for Unreal was in pre-release in the report and
needs Unreal 5.4 or newer — re-check its version first.

Recommendation, plainly: pick Yarn Spinner, not Ink, for the
Unreal game. Why, in plain words:
- Yarn Spinner has a direct Unreal version, with docs for
  Unreal, in the report. Writers write talk in plain `.yarn`
  text files, the game shows choices, remembers variables like
  a friendship score, and saves those variables with Unreal's
  own save system.
- Ink is also free and good, but its official plugin is for
  Unity, and Unreal use is through a community integration.
  That means checking someone else's integration version first,
  and keeping it alive across Unreal upgrades, for no gain in
  the first version.
- Running both Yarn and Ink in the same game means two talk
  systems, two variable stores, and two things to fix when
  talk breaks. Pick one. Yarn is the one.
- Ink is NOT thrown away: it stays as the web-lab story option
  only, for long choice-heavy stories in the phone lab, where
  its JavaScript runtime fits. It is not a second dialogue
  system in the Unreal game.

In order:
1. Install free Yarn Spinner for Unreal, version checked
   first, Unreal 5.4 or newer.
2. Write one short talk in a `.yarn` file: a greeting, two
   choices, and a friendship score that goes up on a kind
   choice and down on a rude choice. Test it with one person.
3. Save the friendship score with the save system from
   Step 6, so talk from yesterday still counts tomorrow.
4. Add talk to a Smart Object moment: two friends on a bench
   talk, instead of standing silent. Test: talk, pick a choice,
   check the friendship number changed, save, load, check it
   is still changed.
5. Do NOT add Yarn Spinner+ paid extras. Price was not shown
   in the report, and the free base plus our own save covers
   talk, choices, and saved relationships.

Test to pass: two people talk, a choice changes a friendship
score by a visible amount, the score survives a save and a load,
and the next talk remembers it. If talk resets on load, this
step is not done.

## Step 5 — Relationships, mood, and face

Status: NOT RUN on this VM. Unreal and Blender are not
installed here.

In order:
1. Relationships: one friendship score per pair of people,
   going up on good time together, down on arguments. Show
   the score in a test view. Test: spend time together, watch
   the score rise; argue, watch it fall.
2. Scoring, simple then scored: start with the schedule and
   the lowest need, from Step 2. Add own scoring only if
   routines feel stiff, using OWN-BUILD-SPECS.md, Spec 2:
   each action gets points from needs, relationship, time,
   distance, and time since last use. Highest wins, tie goes
   to the schedule.
3. Mood: happy, tired, worried, playful, each 0 to 1, driven
   by talk outcomes, good time, arguments, scares, and very
   low needs. Mood rises fast and falls slowly, in steps,
   never snapping to neutral.
4. Face: map ARKit-52 sliders to each character's own shape
   keys, using OWN-BUILD-SPECS.md, Spec 4. Test each slider
   at 0, 0.5, and 1.0, front and side, and write down its safe
   maximum. Never multiply every slider past its safe limit.
   One dominant mood at a time; other moods stay at or below
   0.3, so faces do not mush together.
5. Body reaction, plainly: a flinch, a turn, or a recoil is a
   small movement of the body, plus a jiggle impulse on the
   right chain, plus a face change. Test it as movement, not
   as a still picture.

Test to pass: a kind talk lifts a friendship score and shows a
happy face; an argument lowers the score and shows a worried
face; both faces fade back slowly; and the same mood shows
correctly on the phone-lab version of the same character.
If a face clips past its safe limit, that slider is not done.

## Step 6 — Save and load

Status: NOT RUN on this VM. Unreal is not installed here.

In order:
1. Stable IDs: every person and important prop gets an ID
   that never changes when the game restarts.
2. Per-actor records: ID, type, position, rotation, needs,
   mood, friendships, current activity, and claimed Smart
   Object. Keep each record small. See OWN-BUILD-SPECS.md,
   Spec 3.
3. Autosave on a timer, manual save on a button. Write to a
   new file first, then replace the old file, so a crash
   mid-save does not eat the old save.
4. Load: remove old copies, place fresh copies from records,
   restore needs and friendships, clear Smart Object claims,
   then let characters pick their next action normally.
5. Version number on every save, so an old save never loads
   silently into a newer build.
6. Later, staged: save by World Partition cell for a big town.
   That is later, not first-version. Mark it as later until
   the small version passes its tests.

Test to pass: move five people, change their needs and
friendships, save, quit, load, and check positions, needs,
and friendships match. Travel between two small maps and
check the same. If a person loads in the wrong place, or a
friendship resets, this step is not done.

## Step 7 — Make-your-own characters, practice order

Status: NOT RUN on this VM. Blender is not installed here.
Unreal is not installed here. This whole step waits for
Blender and Unreal on a machine that can run them.

Practice in this exact order. Do not skip to the last step
and call the earlier steps done.

### 7a. Three slider characters, MPFB first

1. Make 3 MPFB characters that differ ONLY in sliders: one
   slim, one wider, one taller. Export each as GLB.
2. Check each export front and side. If the exports look
   right, you understand the base. If not, fix the sliders,
   do not move on.
3. Save each character's slider values in its own notes.
   Status: NOT RUN.

### 7b. Rig one character with Rigify

1. Clean the mesh: apply scale and rotation, remove duplicate
   vertices, check for holes, T-pose or A-pose, feet on the
   ground, facing the same way every time.
2. Place the Rigify meta-rig, match hips, spine, chest, neck,
   head, shoulders, arms, hands, legs, feet. Generate the
   control rig.
3. Weight-paint, bend every joint to its limit, fix pinching
   at hips and shoulders. Do not just add more bones.
4. Export FBX to Unreal, run the IK Retargeter to the Manny
   and Quinn mannequin skeleton once for this rig type, and
   reuse that retargeter after this.
   Status: NOT RUN.

### 7c. Face and body sliders, by hand

1. Add 5 face sliders and 5 body sliders by hand.
2. Test each at 0, 0.5, and 1.0, front and side.
3. Map face sliders to the ARKit-52 language from Step 5.
   Status: NOT RUN.

### 7d. One measured jiggle chain, then the rest

1. Add ONE jiggle chain — chest, hip, thigh, belly, hair,
   or tail and ears, one only. Never stack systems.
2. Test it with a walk. Measure, do not guess: bounce
   frequency, how fast it settles, squash and volume return,
   no clipping through the body.
3. Save the chain's stiffness, damping, mass, and stretch
   limit in the shared profile. Only then add the next chain,
   one at a time, same test each time.
4. Collision is capsules and spheres on bones, never the
   render mesh.
   Status: NOT RUN.

### 7e. Tripo rebuild on an MPFB base, last

1. Take one Tripo mesh. Import it, check it, use it as a
   shape reference to sculpt the MPFB base toward.
2. Rebuild its proportions on the MPFB base, using steps
   7a to 7d above. Compare the two side by side.
3. Keep the MPFB version as the game character. The Tripo
   mesh itself is never the final rigged character.
4. Make the phone version from the same file: 50k triangles
   or less, 1K textures, same skeleton, same bone names,
   same shape-key names where possible. Test the phone version
   with the same animation — if it breaks, the bone map
   changed, fix that, do not make a second rig.
5. Export twice from the same Blender file: FBX for Unreal,
   with skeleton and baked keyframes, and GLB for web and
   phone, with the same bone map and Meshopt compression
   if used — do not add a second compressor.
6. Final test before calling a character done: walk, jump,
   bounce, dance, with measured numbers saved in its profile.
   If a step fails, fix that step and re-test. Do not present
   a still picture as a pass.
   Status: NOT RUN.

## Step 8 — Houses, town, and props, after people work

Status: NOT RUN on this VM. Unreal is not installed here.

1. Build one house from Level Instances: rooms as reusable
   blocks, placed in the world, streamed by World Partition.
2. Scatter props by PCG rules: trees, lots, street props.
   Test one house and one street first, before a whole town.
3. Put Smart Objects in the house — bed, chair, bench, stove —
   and test Step 3 again inside the house, not just outside.
4. Do NOT buy a separate house-builder plugin until the
   built-in version is proven too slow or too limited for
   one real house.

Test to pass: a person walks into a house, uses the bed, chair,
and stove, and walks out, with the town still running fast.
If the house is empty of working Smart Objects, this step is
not done.

## Step 9 — What is NOT wired in this kit, plainly

- FreeSO is not wired in. It is a study reference only, and
  it needs original EA game files it does not contain.
- inZOI is not wired in. It is a game to study, not a tool.
- Godot is not the final build. It is a prototype loop only.
- Ink is not wired in alongside Yarn. Ink stays as a web-lab
  story option only.
- No paid tool is bought, copied, or wired in under this kit.
  If the user gets a paid thing later, with his own money and
  his own approval, that paid thing is wired in under its own
  licence at that time, as a separate step.
- No model file, reference photo, or paid content goes into
  a public repo, at any step.

## Full order, short version

0. Private folder and .gitignore, shared bone map and profile.
1. First screen: New Town, Load Town, Make a Character,
   test room. No dead buttons.
2. Clock, schedule table, needs.
3. Smart Object use, one chair first, then bed, bench, stove.
4. Talk: Yarn Spinner only in Unreal. Ink is web-lab only.
5. Relationships, mood, and face, with safe slider limits.
6. Save and load, per-actor records, autosave and manual save.
7. Make-your-own characters: 3 slider characters, rig one,
   face and body sliders, one measured jiggle chain, then
   Tripo rebuild on an MPFB base.
8. Houses and town, from Level Instances and PCG, after
   people work.
9. Re-test everything as movement, with measured numbers,
   before calling anything done.

Every step above that needs Unreal or Blender is NOT RUN on
this Linux VM, because Unreal and Blender are not installed
here. The files in this folder are the plan, the links, the
free replacements, and the own-build specs. They are not a
working build, and they are not presented as one.
