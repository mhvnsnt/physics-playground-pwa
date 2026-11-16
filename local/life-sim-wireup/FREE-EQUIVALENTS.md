# Free equivalents for every paid item — pay for nothing yet

Plain words first. Rule for this whole kit: pay for nothing yet.
For each paid thing, first wire up the free thing that does the
same job. Then build our own version only for the gap that is
left. The user can get the paid thing later, when he has money.
Nothing here is bought, downloaded, or copied from a paid tool.

"Free" below means free under its own licence, or built into
Unreal or Blender at no extra cost beyond the normal engine
terms. Re-check each licence and the current Epic terms before
any published build. Private use here is the safe case.

How to read each entry:
- Paid thing: what it is, and the price the report showed.
- Free equivalent: the free tool, or free tools together,
  that do the same job.
- Covered: the part of the paid job the free tools cover.
- Gap left: what is still missing. Each gap has a spec in
  OWN-BUILD-SPECS.md. Gaps are not covered by buying, copying,
  or guessing — they are covered by our own build, or left
  plainly as not covered yet.

---

## 1. Hyper Routine-driven NPC Framework v4 — $169.99 shown

Paid job, plainly: ready-made Unreal NPC routines on StateTree
— random roam, patrols, picking up items, using Smart Objects,
day and night routines, emotional states such as fleeing or
cowering, and team socialising.

Free equivalent — use together:
- Unreal built-in Mass + StateTree + Smart Objects, free
  under Unreal terms. This is the same base the paid kit
  is built on.
- Our own schedule table: who, when, where, what activity.
  A plain data table, written by us.
- Our own routine states in StateTree: roam, patrol, sit,
  sleep, cook, work, walk home. Written by us, from the public
  pattern: clock -> schedule -> needs -> walk to Smart Object
  -> use it -> save.

Covered: roam, patrol, Smart Object use, day and night
routines, picking up and using an item, and a schedule that
changes through the day.

Gap left: ready-made flee and cower polish, and ready-made
team socialising. Those need our own simple states.
Spec: OWN-BUILD-SPECS.md, Spec 1 (own routine states).

## 2. Wise Feline Utility AI — price NOT shown in the report

Paid job, plainly: instead of a fixed script, every thing a
character could do gets a score each moment — hunger,
tiredness, fear, how they feel about a person, how long ago
something happened. Highest score wins, so routines feel
less robotic. Built-in memory and emotion considerations,
Smart Object use, and behaviour-tree actions.

Free equivalent — use together:
- Unreal built-in StateTree, plus Unreal built-in Behaviour
  Trees, Blackboards, and EQS, all free under Unreal terms.
- Our own scoring table, written by us: each possible action
  gets points from needs, relationship, time of day, distance,
  and time since last use. Highest total wins. Tie goes to
  the schedule, so characters never freeze.
- Start simple: a schedule table first. Add scoring only if
  routines feel stiff. The report says the same thing.

Covered: choosing for themselves by score, memory as saved
variables, Smart Object use, and behaviour-tree actions.

Gap left: a ready-made, already-tuned memory and emotion
system, and tuning tools. Those need our own score weights
and our own mood and face mapping.
Specs: OWN-BUILD-SPECS.md, Spec 2 (own scoring) and Spec 4
(own mood and face mapping).

## 3. Hyper Global Save System v4 — price NOT shown in the report

Paid job, plainly: saves and restores a big, streamed world
— many character groups, autosaves and manual saves, streamed
level and World Partition state, actors that moved or changed,
and travel between maps.

Free equivalent — use together:
- Unreal built-in SaveGame (USaveGame), free under Unreal terms.
- Our own per-actor save record, written by us: for each
  person and important prop, save its ID, its type, where it
  is, and its own small data (needs, mood, friendship, what
  it was doing). On load, remove the old copy and place a
  fresh copy from the record. That is the pattern Unreal
  forums recommend for open worlds, in the report.
- Our own save slots: one autosave slot, one manual slot,
  and a version number, so an old save never loads silently
  into a newer build.

Covered: the first-version save — one town, one house, people
and props put back where they were, needs and friendships kept,
autosave and manual save, and travel between a small number
of maps.

Gap left: large streamed-world polish — saving many groups
across many streamed cells at once, and seamless travel with
no loading pause. That is a later, staged own build, not a
first-version need.
Spec: OWN-BUILD-SPECS.md, Spec 3 (own save and load).

## 4. inZOI — about $39.99, Early Access, reference only

Paid job, plainly: none, as a tool. inZOI is a shipped life
game to play and study. It is NOT a library, plugin, or licence
to reuse its code or assets. Do not buy it as a kit part.

Free equivalent — for learning the pattern only:
- Godot 4 prototype of the loop: clock, needs, schedule,
  talk, saving. Free, MIT.
- Our own Unreal kit from section 1, 2, and 3 above.
- Study notes written from what the game shows in public:
  needs, traits, values that drift with what a character does,
  jobs and school, moods, relationships, house building, and
  weight and muscle sliders in its character creator.

Covered: learning the pattern — what a life-sim needs to do,
in what order, and how it should feel.

Gap left: everything that makes inZOI a shipped game — its
characters, art, world, and content. That gap is NOT filled.
We do not copy its characters, assets, or systems. Our world
is built from our own characters, houses, and props only.
Spec boundary: OWN-BUILD-SPECS.md, Spec 8 (what we stop at).

## 5. Nicki Minaj Character, low-poly, CGTrader — $9.90 shown

Paid job, plainly: a rigged, low-poly female character,
53,000 polys without clothes, 86,000 with, in the report.

Free equivalent — use together:
- The carried-forward Sketchfab Nicki Minaj by divilifestudio:
  FBX, 87 MB, 296.8k triangles, Rigged: Yes, UE4 mannequin
  skeleton. Re-check that page before any download — the
  report did not re-open it, and it gave no price for it.
  Do not assume it is free or still live.
- MPFB make-your-own base, free, shaped with sliders to a
  low-poly phone target (50k triangles or less). This is
  the safe, own-character route, and the one to use first.

Covered: a rigged female base, and a low-poly target for
the phone version.

Gap left: the exact paid character itself, and any likeness
of a real person. That gap is NOT filled by copying the paid
file or by publishing a likeness. A private build stays
private, and sharing or publishing a real person's likeness
needs that person's documented approval for that specific
person and use. A verbal claim is not documentation.
Spec boundary: OWN-BUILD-SPECS.md, Spec 8.

## 6. VIII 3D Plus-Size Female Model — $19.00 shown

Paid job, plainly: a low-poly, plus-size female model with
full facial and body rig, Blender and Unreal ready.

Free equivalent — use together:
- Free Toon Female, Big Plus Size, on CGTrader: free, rigged,
  full body and face rig, Maya, Blender, and Unreal ready.
  Catch: no textures in the free version.
- MPFB make-your-own plus-size preset: push weight, waist,
  hip, thigh, and belly sliders on the clean MPFB base, test
  front and side, write the numbers down, save it as YOUR OWN
  preset. Label it as your own preset, not as a creator label.

Covered: a rigged plus-size base, with face rig, that moves
in Blender and Unreal.

Gap left: textures in the free version, and a realistic look
if the free toon style is not the look wanted. Those need
our own materials, made from MPFB and CC0 textures only.
Spec: OWN-BUILD-SPECS.md, Spec 6 (own materials).

## 7. Everyday Outfit Plus-Size Jeans Female Model — $29.00 shown

Paid job, plainly: a clothed, plus-size female model with
full rig including facial rig, and UE Mannequin Skeleton
support. Clothed everyday outfit — NOT a bare base, in the
report, so check the base body before using it for physics.

Free equivalent — use together:
- The same free plus-size base as item 6 above.
- Our own simple outfit, made in Blender: plain shapes for
  top and bottoms, fitted to the shaped body, tested for
  clipping at each step. Not a copy of the paid outfit.

Covered: a rigged plus-size character that can wear clothes
in the game.

Gap left: a ready-made, already-fitted everyday outfit.
That needs our own outfit build.
Spec: OWN-BUILD-SPECS.md, Spec 5 (own simple outfit).

## 8. Plus sized Cartoon African Female, Patreon — price NOT shown

Paid job, plainly: a plus-size cartoon female, 441.6 MB,
8 files, full rig including facial rig, UE Mannequin
Skeleton support, in the report. Price and access were not
shown. Patreon access — re-check before use.

Free equivalent: exactly the same as item 6 — the free
CGTrader plus-size base plus our own MPFB plus-size preset.
No Patreon access is needed for this kit.

Covered: a rigged plus-size base with face rig.

Gap left: the same texture and style gaps as item 6.
Spec: OWN-BUILD-SPECS.md, Spec 6.

## 9. GloRilla, Little You 3D — price unclear, print only

Paid job, plainly: none, as a game character. This is a
print figure, 2–8 cm, OBJ + MTL, with no game rig shown.
Price is unclear: $14.99 in a snippet, $0 on the page opened
in the report. Do not assume either number.

Free equivalent:
- MPFB make-your-own base, shaped with sliders, using
  private references only, in a private folder that is not
  in a public repo, covered by a .gitignore.
- The print figure is a starting SHAPE to look at only, not
  a rigged character, and not a file to rig directly for a
  game build without checking its licence and size limits.

Covered: a shape reference to study, and a clean base to
rebuild proportions on.

Gap left: a rigged, game-ready GloRilla character. That gap
is NOT filled by the print file, and NOT filled by publishing
a likeness. Private build only, with the approval rules in
item 5 above.
Spec: OWN-BUILD-SPECS.md, Spec 7 (own slider presets) and
Spec 8 (stop boundary).

## 10. Sexyy Red, Little You 3D — $14.99 shown, print only

Paid job, plainly: none, as a game character. Same shape as
item 9 — print figure, OBJ + MTL, rig not shown, NOT
rigged game-ready.

Free equivalent: exactly the same as item 9 — MPFB
make-your-own base, private references only, print figure
as a shape to look at only.

Covered: a shape reference, and a clean base to rebuild on.

Gap left: a rigged, game-ready character, and any likeness
rules, exactly as item 9.
Spec: OWN-BUILD-SPECS.md, Spec 7 and Spec 8.

## 11. Cardi B, CGTrader — $9.95 shown, print only

Paid job, plainly: none, as a game character. Print model,
STL and OBJ, split into 4 parts, prepared for printing,
rig not shown — PRINT ONLY, in the report. No link was
given in the report, so none is listed here.

Free equivalent: MPFB make-your-own base, private
references only, same as items 9 and 10.

Covered: a shape reference only, if a live page is ever
verified. Right now, not even that is verified live.

Gap left: a rigged, game-ready character, and likeness rules,
exactly as item 9.
Spec: OWN-BUILD-SPECS.md, Spec 7 and Spec 8.

## 12. Tripo 3D paid-tier auto-rigging — price NOT shown

Paid job, plainly: turn a generated mesh into a rigged
character quickly, on a paid tier, in several sources.
Free exports are limited, in the report.

Free equivalent — use together:
- MPFB rigs: default, GameEngine, CMU mocap, Mixamo, or
  Rigify meta-rig, all offered by MPFB in the report.
- Blender built-in Rigify: place the meta-rig, generate
  the control rig, weight-paint by hand, bend every joint
  to its limit, fix pinching at shoulders and hips.
- Tripo stays as sketch and reference only: import a Tripo
  mesh, look at its proportions, rebuild those proportions
  on the MPFB base, keep the MPFB version as the game
  character.

Covered: a working rig, with weight painting, that moves
in Blender and Unreal.

Gap left: one-click auto-rig speed. Rigify takes longer,
because weights are fixed by hand. That time is the trade
for free. No paid auto-rig step is needed for the first
characters.
Spec: OWN-BUILD-SPECS.md, Spec 7, step order for rigging.

## 13. Yarn Spinner+ paid extras — price NOT shown

Paid job, plainly: extras on top of free Yarn Spinner.
The report does not say what those extras are, and gives
no price for them.

Free equivalent:
- Free Yarn Spinner base: plain `.yarn` files, choices,
  variables for friendship and mood, saved with Unreal's
  own SaveGame.
- Our own save of talk variables, in the same per-actor
  record as item 3.

Covered: talk, choices, and saved relationships, with no
extras needed.

Gap left: whatever the paid extras add. Since the report
does not name them, that gap is left plainly as unknown,
not guessed. If an extra is ever needed, name it first,
then build our own version of that one named thing.
Spec: OWN-BUILD-SPECS.md, Spec 2, for talk variables.

## 14. Payhip clothing and bag items — NOT character tools

These are listed in the report only to say they are NOT
body models, so they are listed here only to close them out:
- A clothing set for existing VRChat bases — clothing, not
  a body. Free equivalent: our own simple outfit, Spec 5.
- A bag modelled to a personal edit of a body base — not a
  body, and no verified standalone base download was opened.
  Free equivalent: none needed. Do not buy either one to
  get a body, because neither one is a body.

---

## Summary table — paid thing, free replacement, gap

- Hyper Routine $169.99 -> Unreal Mass/StateTree/Smart
  Objects + own schedule table. Gap: flee/cower polish,
  team socialising. Spec 1.
- Wise Feline, price not shown -> Unreal StateTree,
  Behaviour Trees, Blackboards, EQS + own scoring table.
  Gap: tuned memory/emotion system. Specs 2 and 4.
- Hyper Global Save, price not shown -> Unreal SaveGame +
  own per-actor records. Gap: large streamed-world polish.
  Spec 3.
- inZOI ~$39.99 -> Godot prototype + own Unreal kit, study
  only. Gap: shipped game content — NOT filled. Spec 8.
- Nicki low-poly $9.90 -> carried-forward Sketchfab Nicki
  (re-check page) + MPFB own base. Gap: exact paid file
  and likeness — NOT filled. Spec 8.
- VIII $19.00 -> free CGTrader plus-size base + own MPFB
  preset. Gap: textures, realistic look. Spec 6.
- Everyday Outfit $29.00 -> same free base + own outfit.
  Gap: ready fitted outfit. Spec 5.
- Patreon plus-size, price not shown -> same free base +
  own preset. Gap: same as VIII. Spec 6.
- GloRilla print, price unclear -> MPFB own base, private
  refs only. Gap: rigged character, likeness — NOT filled.
  Specs 7 and 8.
- Sexyy Red print $14.99 -> MPFB own base. Gap: same.
  Specs 7 and 8.
- Cardi B print $9.95 -> MPFB own base. Gap: same.
  Specs 7 and 8.
- Tripo paid auto-rig, price not shown -> MPFB rigs +
  Rigify, by hand. Gap: one-click speed only.
- Yarn Spinner+ extras, price not shown -> free Yarn +
  own talk-variable save. Gap: unknown extras, not guessed.
