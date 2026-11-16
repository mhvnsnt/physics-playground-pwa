# Life-sim + character creation research — Physique Lab
Research only. Web search only, no downloads, no sign-ins, no sign-in bypass, no bulk scraping.
Nothing here is wired up yet. Plain technical terms only, no graphic detail.
Private, personal use only. Adult characters only. No model files in a public repo.
No famous-face NSFW likeness was built or delivered here — research and pipeline only.
User claims about private contact/approval are NOT treated as verified.

## PART 1 — LIFE-SIM TOP 10: Sims / Tomodachi-like world tools

Honest note first: there is no single open-source tool that is "Sims, ready to drop into Unreal".
The honest top 10 is a kit: one engine system for crowds/routines, one for talking/relationships,
one for saving, one for building houses/worlds, plus open reference projects to learn the pattern from.
Do NOT copy Sims or Tomodachi code, art, music, or game files. Use public patterns and open tools only.

### 1. Unreal Engine built-in: Mass + StateTree + Smart Objects + World Partition
- What it does, plainly: Mass holds hundreds of people as light data instead of heavy actors.
  StateTree decides what each person does next. Smart Objects let a bench, bed, stove or chair be
  claimed and used, so a person sits, sleeps or cooks instead of standing still. World Partition
  loads only the part of the town near you, so a big world stays fast.
- URL: https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
  (World Partition docs; Mass/StateTree/Smart Objects are in the same Unreal docs set)
- Licence / cost: Unreal Engine, free to start, Epic royalty terms apply after a revenue threshold —
  re-check the current Epic terms before any published build. Private use here is the safe case.
- Format: Unreal assets, Blueprints/C++.
- Fit: Unreal — YES, direct. Blender — no, it is not a Blender tool. Web/phone — only as the
  Unreal target; the phone lab still uses GLB + the shared bone map, not Mass directly.
- Verdict: USE FIRST for the Unreal life-sim core.

### 2. FreeSO — open-source Sims Online engine, reference/pattern only
- What it does, plainly: A full re-implementation of The Sims Online engine, with a SimAntics
  virtual machine that runs object and character behaviour, lots/houses, and a 3D mode.
  It is now a technology base for community servers, not an official live game.
- URL: https://github.com/riperiperi/FreeSO
- Licence / cost: Mozilla Public License v.2.0, code free. Catch: it needs the original game files
  (objects, avatars, UI) from EA to actually run, and it does NOT contain those files itself.
  Official server shut down December 2024, per secondary reporting.
- Format: MonoGame / C# project, SimAntics scripts.
- Fit: Unreal — NO, do not port it wholesale. Blender — no. Web/phone — no.
  Use it to study how needs, objects and routines were structured, then rebuild that pattern
  in Unreal with your own code and assets.
- Verdict: CHECK LATER as a study reference only.

### 3. Godot 4 — free open engine, best for a fast life-sim prototype
- What it does, plainly: A free engine where a small life-sim (clock, needs, schedules,
  dialogue, saving) can be prototyped quickly. Published patterns show a time manager that
  sends hour/minute signals, NPCs that read a schedule table (time, place, activity), and
  navigation to that place. That exact pattern ports to Unreal as a schedule table + StateTree.
- URLs: https://clardy.eu/blog/2020-10-05-making-npc-system-in-godot
  and https://forum.godotengine.org/t/best-way-to-implement-an-npc-schedule/16902/2
- Licence / cost: MIT, free.
- Format: GDScript/C#, JSON schedule tables, Godot scenes.
- Fit: Unreal — NO, as a prototype only, not the Unreal target. Blender — no. Web/phone — yes,
  Godot exports to web/mobile, which is why it is useful for testing a loop before Unreal work.
- Verdict: USE for prototyping the loop, not as the final Unreal build.

### 4. inZOI — Unreal life-sim game, reference only, NOT a tool to wire in
- What it does, plainly: Krafton's Unreal Engine 5 life game. Characters (Zois) have needs,
  traits, values that drift with what they do, jobs/school, moods, relationships, house building,
  and a deep character creator with weight/muscle sliders and hair physics.
- URL: https://inzoitips.com/wiki/game/what-is-inzoi/
- Licence / cost: Paid game, Early Access, about $39.99 USD in the source found (re-check at purchase).
  It is a game to play and study, not a library, plugin, or licence to reuse its code/assets.
- Format: N/A — shipped game.
- Fit: Unreal — reference only (it proves the UE5 life-sim pattern works). Blender/web — no.
- Verdict: STUDY ONLY. Do not copy its characters, assets, or systems verbatim.

### 5. Yarn Spinner for Unreal — dialogue and relationship talk
- What it does, plainly: Writers write conversations in plain `.yarn` text files. The game runs
  them, shows choices, remembers variables (for example friendship score), and can save those
  variables with Unreal's save system. That is how talk changes a relationship over time.
- URL: https://github.com/yarnspinnertool/ysdocs/blob/HEAD/docs/yarn-spinner-for-unreal/unreal/README.md
  and https://yarnspinner.dev/install/
- Licence / cost: Free forever, open source (MIT in the wider Yarn Spinner project; Unreal version
  was in pre-release in the docs found, requires Unreal 5.4+). Paid Yarn Spinner+ extras exist.
- Format: `.yarn`, `.yarnproject`, Unreal Blueprints, USaveGame slots.
- Fit: Unreal — YES. Blender — no. Web/phone — via the Unreal build, not directly.
- Verdict: USE FIRST for dialogue/relationships in Unreal.

### 6. Ink by Inkle — branching story text
- What it does, plainly: A small language for branching stories and conversations. Write in
  `.ink` files, the runtime follows choices and tracks variables. Good for long, choice-heavy
  talk and for life events that branch on past choices.
- URL: https://game-ace.com/blog/narrative-game-design/ (comparison table; Ink is MIT, Unity plugin
  official, Unreal via community integration, web via JavaScript runtime)
- Licence / cost: MIT, free.
- Format: `.ink`, JSON export, community Unreal integration.
- Fit: Unreal — YES via community integration, check that integration's version first.
  Blender — no. Web — YES via JavaScript runtime.
- Verdict: USE as the second dialogue option, or for web-lab stories. Pick Yarn OR Ink as the
  single dialogue standard — do not run both in the same game.

### 7. Hyper Routine-driven NPC Framework v4 — paid Unreal routine kit
- What it does, plainly: A ready-made Unreal NPC kit built on StateTree: random roam, patrols,
  picking up items, using Smart Objects, day/night routines, and emotional states such as
  fleeing or cowering, plus team socialising.
- URL: https://www.fab.com/ja/listings/0065f6c6-c61e-44ba-a361-25e41c0c490a
- Licence / cost: PAID, $169.99 USD on the Fab listing found. Fab licence terms apply.
- Format: Unreal plugin/project, StateTree assets.
- Fit: Unreal — YES. Blender — no. Web/phone — only through the Unreal build.
- Verdict: CHECK LATER, paid — test on one small town scene before adopting, and do not buy
  without the user's separate approval (paid items were not approved in this research).

### 8. Wise Feline Utility AI — Unreal, scores every choice
- What it does, plainly: Instead of a fixed script, every thing a character could do gets a
  score each moment (hunger, tiredness, fear, how they feel about a person, how long ago
  something happened). The highest score wins. That gives routines that feel less robotic,
  plus built-in memory and emotion considerations, Smart Object use, and behaviour-tree actions.
- URL: https://www.fab.com/listings/94f4a41c-6235-4fd7-ab47-321b49562994
- Licence / cost: Paid Fab product — price was NOT shown in the search result found, do not guess it.
  Re-check the Fab page before any purchase decision.
- Format: Unreal plugin, Behaviour Trees, Blackboards, EQS.
- Fit: Unreal — YES. Blender — no. Web/phone — only through Unreal.
- Verdict: CHECK LATER — strong for "characters choose for themselves", but heavier to learn
  than a simple schedule table. Start with a schedule table, add scoring only if routines feel stiff.

### 9. Hyper Global Save System v4 — Unreal save/load for big worlds
- What it does, plainly: Saves and restores a big, streamed world: multiple character groups,
  autosaves and manual saves, streamed-level / World Partition state, actors that moved or
  changed, and travel between maps. The built-in Unreal save system alone does not do all
  of this for a large world — this is the gap it fills.
- URL: https://www.fab.com/listings/08e40e79-11e8-4a40-9fc1-93bc8f6a9d3e
- Licence / cost: Paid Fab product — price was NOT shown in the search result found, re-check Fab.
- Format: Unreal C++ plugin + Blueprint example project, USaveGame-based.
- Fit: Unreal — YES. Blender — no. Web/phone — Unreal build only; the phone/web lab needs its
  own small JSON save (character + profile + scene state), not this plugin.
- Verdict: CHECK LATER, paid. For the first version, a simple per-actor save record
  (class + position + custom data, keyed by ID, destroy-and-respawn on load) is enough —
  that is the pattern Unreal forums recommend for open worlds.

### 10. Unreal house/world building: Level Instances + PCG + World Partition (built-in)
- What it does, plainly: Level Instances are reusable house/room blocks you place in a world.
  PCG (Procedural Content Generation) scatters trees, props and lots by rules. World Partition
  streams them in and out. Together that is the Sims-style "build a house, fill a town" system
  without buying a separate builder plugin. A known MIT Prefabricator plugin exists, but a
  recent large UE5 project report notes its team moved back to native Level Instances because
  keeping a plugin alive across engine upgrades was not worth it.
- URL: https://github.com/barrozo3d/unreal-sidekick/blob/HEAD/tutorials/lessons-learned-from-building-a-very-large-open-world-game-in-ue5-unreal-fest-ch.md
- Licence / cost: Built-in Unreal, no extra cost beyond Unreal terms. Prefabricator is MIT
  if the user still wants to test it.
- Format: Unreal levels, Level Instances, PCG graphs.
- Fit: Unreal — YES. Blender — houses/props can be modelled in Blender and imported.
  Web/phone — the phone lab shows one house/room at a time, not a full streamed town.
- Verdict: USE FIRST for building. Do not buy a separate house-builder plugin until the
  built-in version is proven too slow or too limited for one real house.

Life-sim core pattern to reuse in every tool above (public pattern, not copied code):
clock -> schedule table (who, when, where, activity) -> needs (hunger, energy, hygiene, fun,
social) decay over time -> character picks the activity that fixes the lowest need or follows
the schedule -> walks to a Smart Object -> uses it -> relationship score with the other
character changes -> mood/face sliders change -> everything is saved as small records.

## PART 2 — CHARACTER CREATION PIPELINE FOR A BEGINNER

Goal: an original, adult, rigged, physics-ready female character that can move in Unreal and
in the web/phone lab, starting from what Jay already knows (Tripo 3D) and learning Blender.

### What Tripo 3D can and cannot do
- CAN: Turn text or a picture into a mesh fast, with cleaner quad topology in newer versions,
  4K-style textures, part splitting, and, on paid tiers, basic auto-rigging (Uni-Rig).
  Good for: a quick shape, a prop, a first draft of a body to study and rebuild.
- CANNOT, reliably, on its own: Give you a production game rig with correct finger, face and
  softbody chains, clean weight painting at joints, a face that talks with ARKit-52 sliders,
  or a light phone version with correct LODs. Sources found note meshes still often need
  manual retopology/texture touch-up, hair/teeth/eyelids often come through fused, and no
  generator gives a proper face rig out of the box. Auto-rigging on Tripo is paid-tier only
  in several sources, and free-tier exports are limited — re-check Tripo's own pricing page.
- Rule for this project: Use Tripo as a sketch/reference mesh, NOT as the final rigged
  character. Rebuild or retarget onto a clean base in Blender (below), then rig properly.

### Step by step, plain words
1. Start from a clean base, not from scratch. Best beginner bases, in order:
   a. MPFB (MakeHuman for Blender) — free, GPL code, CC0 core mesh. Sliders for age, gender,
      height, weight, muscle, proportions, plus detailed targets. Fixed topology (13,380 body
      vertices in the source found) so UVs and weights survive slider changes. Rigs offered:
      default, GameEngine, CMU mocap, Mixamo, or a Rigify meta-rig.
      URL: https://3dxdev.com/tools/mpfb/
   b. Blender Studio Human Base Meshes — free CC0, female meshes included, no rig — add Rigify.
   c. Daz Genesis 8/9 via Diffeomorphic — only if you already own the Daz base legally.
      Import morphs BEFORE Rigify, or the morphs will not line up. Genesis is the base for
      several SmutBase models Jay already likes, which is why this route feels familiar.
   d. A Tripo mesh — import it, check it, then use it as a shape reference to sculpt the
      MPFB/Genesis base toward, rather than rigging the Tripo mesh directly.
2. Shape the body with sliders, not by pulling random vertices. MPFB/Daz-style slider names
   (technical names only): height, weight, muscle, gender, age, proportions, waist width,
   hip width, chest/bust size, bust firmness, belly depth, thigh width, upper-arm width,
   shoulder width, leg length, neck length. Change ONE slider, look from front AND side,
   write the value down. Body-type differences ARE slider combinations: a smaller waist
   with wider hips and thighs reads differently from a wider waist with a wider belly and
   wider arms, even at the same total weight. Never change the mesh count mid-shape, or
   shape keys, weights and UVs break.
3. Shape the face the same way: face width, jaw width, cheek fullness, nose width/length,
   eye size/spacing, brow height, lip fullness, chin shape. Keep the face on the same base
   mesh as the body, so head and body move together. For talking/expression, use the
   ARKit-52 face sliders (brow, eye, cheek, jaw, mouth, nose, tongue) as shape keys in
   Blender — MPFB 2.0.16+ has an expression tool built around ARKit face units, per its
   release notes: https://static.makehumancommunity.org/mpfb/releases/release_2016.html
4. Clean the mesh before rigging: apply scale/rotation, remove duplicate vertices,
   check for holes, make sure the body is in a T-pose or A-pose, feet on the ground plane,
   facing the same way every time (+Z forward in the shared VRM/Unreal map Jay already has).
5. Rig it with Rigify (Blender built-in). Place the Rigify meta-rig bones inside the body,
   match hips, spine, chest, neck, head, shoulders, arms, hands, legs, feet. Generate the
   control rig, then weight-paint: each vertex follows the nearest bone(s), with smooth
   falloff at shoulders, hips, elbows and knees. Test: bend every joint to its limit and
   look for pinching or collapsing. Fix weights, do not just add more bones.
6. Add physics chains AFTER the main rig works, one chain at a time, never stacked systems:
   chest, hip, thigh, belly, hair, tail/ears if the character has them. Each chain gets
   its own stiffness, damping, mass and stretch limit in the shared physics profile.
   In Blender use Wiggle 2 / Bone Physics or MustardUI jiggle cages for preview; in Unreal
   use one spring/softbody system per chain; in the web lab use the same profile numbers.
   Collision is always simple capsules/spheres on bones, never the render mesh.
7. Make the lighter phone version: duplicate the finished character, decimate to the phone
   budget (hero 50k triangles or less, 1K textures), keep the same skeleton and the same
   bone names, keep the same shape-key names where possible. Test the phone version with
   the same animation — if it breaks, the bone map changed, fix that, do not make a second
   different rig.
8. Export twice, from the same Blender file: FBX for Unreal (with the skeleton, baked
   keyframes, 1K textures) and GLB for web/phone (same skeleton, same bone map, Meshopt
   compression if used — do not add a second compressor). Import into Unreal, run the
   IK Retargeter to the Manny/Quinn mannequin skeleton once per source rig type, then reuse
   that retargeter for every character and animation on that rig type.
9. Test before calling it done: walk, jump, bounce, dance. Measure, do not guess:
   bounce frequency, how fast it settles, squash and volume return, no clipping through
   the body, face sliders hitting their targets. Save the profile with the character.
   If a step fails, fix that step and re-test — do not present a still picture as a pass.

### Collecting and organising references, privately
- Folder rule: references live in private/local storage only, in a folder that is NOT in a
  public repo and is covered by a .gitignore. Example structure, private only:
  `private-refs/<character-code>/front.jpg, side.jpg, back.jpg, face-front.jpg, face-side.jpg,
  notes.txt` — use a code name in the folder, not a person's full name, where possible.
- What to collect for building, not for sharing: a neutral front view, a neutral side view,
  a neutral back view, all in the same pose, plus a front and side face view. Note proportions
  as ratios (for example shoulder width vs hip width, leg length vs torso length), not as
  guesses. Note face landmarks: eye spacing, brow shape, nose width, lip shape, jaw width.
- What NOT to collect or store: anything you do not have permission to use, anything private
  sent to you in confidence, anything involving a minor (never, no exception), and anything
  you plan to publish. If a reference is for a real person, keep it private, do not publish
  or share the resulting likeness without that person's documented approval for that use.
  A verbal claim of approval is not documentation — keep the private build private until
  approval is documented for a specific person and a specific use.
- How references are used: they guide slider values and sculpting on the clean base above.
  They are NOT pasted as a texture, NOT used as an AI training set by default, and NOT
  uploaded to a third-party face service by default. Local-first processing (Blender locally,
  MediaPipe on-device where used) is the rule from the earlier adult-industry research.

### Beginner learning path (in order)
1. MPFB: make 3 characters that differ ONLY in sliders (one slim, one wider, one taller) and
   export each as GLB. If the exports look right, you understand the base.
2. Rigify: rig one MPFB character, pose it, fix weights at hips/shoulders, export FBX to Unreal.
3. Shape keys: add 5 face sliders and 5 body sliders by hand, test them at 0, 0.5 and 1.0.
4. Physics: add ONE jiggle chain, test it with a walk, measure settle time, then add the rest.
5. Tripo rebuild: take one Tripo mesh, rebuild its proportions on an MPFB base, and compare
   the two side by side. Keep the MPFB version as the game character.

## PART 3 — MISSING ARTIST + BODY-TYPE MODEL SEARCH (list only)

Rules applied: a model counts only if a live page was found in this pass or is carried forward
from the parent's prior verified list and marked as such. Print-only files are flagged
separately and are NOT game-ready rigged files. Body-type wording is the creator's own wording
only — if the page does not say it, this report says "not stated" and does not invent it.
No private contact or approval is treated as verified.

### A. Missing artists — rigged, game-ready: still 0 new in this pass

- GloRilla — SPECIAL CASE, UPDATE: a Little You 3D page now exists, which the earlier pass
  had only as an unverified snippet.
  - GloRilla, Little You 3D, https://www.littleyou3d.com/products/glorilla
  - Creator: Little You 3D (designer name not shown on the page opened).
  - Price: search snippet showed $14.99 USD; the page opened in this pass showed $0 USD with
    no price breakdown — FLAG THIS DISCREPANCY, do not assume either price is final.
  - Format: Print It Yourself OBJ + MTL, personal-use licence note on the page, for
    conversion to STL for printing. Figure sizes 2–8 cm listed.
  - Rigged: NO evidence of a game rig on the page. This is a PRINT FIGURE, not a rigged
    game character. Rig/file size not shown.
  - Body-type wording: not stated on the page.
  - Alternate spellings searched: "Big Glo" (earlier stage name), "Gloria Woods" / Gloria
    Hallelujah Woods — results in this pass were biographies only, no 3D model page.
    The name "GloRilla" is a play on Gloria + gorilla, per biography sources, which is why
    plain "gorilla" searches return animal models, not the artist — do not count those.
  - Verdict: STILL 0 rigged, game-ready GloRilla models verified. The Little You figure is
    a starting shape for a rebuild only, not a ready character. Build route: MPFB base +
    private references, per Part 2, with the private-use/approval rules above.
- Latto — still 0 live.
  - No new verified live model page in this pass. Prior pass: the one indexed Sketchfab
    "Latto" opened to "This Sketchfab 3D model has been disabled" — not counted, not live.
  - Verdict: 0 verified. Build route, not a download route, unless a new live page appears.
- Sexyy Red — still print-only.
  - Sexyy Red, Little You 3D, https://www.littleyou3d.com/products/sexyy-red-O6qhbVQn
    (carried forward from prior verified list; $14.99, Print It Yourself OBJ/MTL, personal-use,
    print figure, rig not shown — NOT rigged game-ready).
  - Meshy "Sexyy" tag gallery (https://www.meshy.ai/tags/sexyy) is a generic AI-model word,
    NOT a Sexyy Red artist model — DO NOT COUNT IT.
  - Verdict: 0 rigged, game-ready Sexyy Red models verified. Build route per Part 2.
- Similar names / builds, new in this pass:
  - Doja Cat Grammys model, Sketchfab, angeljo.45.3d,
    https://sketchfab.com/3d-models/doja-cat-grammys-model-7ba0286acb0c4c1783d2d10cb95eb1e3
    557.9k triangles / 290.6k vertices, made in Blender, page says "This model is not rigged."
    Licence/price not shown in the search result — re-check the page before use.
    Verdict: NOT game-ready without rigging; a rebuild/rigging candidate only, and a similar
    female-artist build reference, not a substitute for Latto/Sexyy Red/GloRilla.
  - Cardi B — carried forward from prior list: CGTrader print model, $9.95, STL/OBJ, split
    into 4 parts, prepared for printing, rig not shown — PRINT ONLY, not game-ready.
- Carried forward, rigged, game-ready, from the parent's prior verified list
  (not re-opened in this pass — re-check before download):
  - Nicki Minaj, Sketchfab, divilifestudio,
    https://sketchfab.com/3d-models/nicki-minaj-1e967498f5c74c0d902aece7b3bb9ba8
    FBX, 87 MB download, 296.8k triangles, Rigged: Yes, 0 animations, UE4 mannequin skeleton.
    Body-type wording: not stated.
  - Megan Thee Stallion Avatar, Sketchfab, JS3D,
    https://sketchfab.com/3d-models/megan-thee-stallion-avatar-cacd33ce9c6c4d839231fc2f1ed734e8
    127.9k triangles, page describes it as fully rigged. Body-type wording: not stated.
  - Megan Thee Stallion, Sketchfab, Headsketch.xyz,
    https://sketchfab.com/3d-models/megan-thee-stallion-e582a68f1f714930b751ac839e7877f4
    58.1k triangles, rig not shown. Body-type wording: not stated.
  - Nicki Minaj Character Low-poly, CGTrader, 3Desiigner94,
    https://www.cgtrader.com/3d-models/character/woman/nicki-minaj-character-3d-model
    $9.90, rigged, low-poly, 53,000 polys without clothes / 86,000 with. PAID — needs
    separate approval under the user's free-first rule before buying.
  - All other Nicki/Megan/Sexyy Red/Carnival print listings from the prior list remain
    PRINT ONLY and are not repeated here as game models.

### B. Body-type examples — creator wording only

User search terms were: slim-thick, bimbo / over-exaggerated thick, BBW, thick in all the
right places, fat, and other thick variations. Those are SEARCH terms, not creator labels,
unless a page below uses the exact words. Do not relabel a model in chat with a term its
page does not use.

1. Plus-size / fat wording, verified, rigged, game-ready:
   - Free Toon Female Character Big Plus Size Stylized Fat Woman, CGTrader,
     https://www.cgtrader.com/free-3d-models/character/woman/free-toon-female-character-big-plus-size-stylized-fat-woman
     Creator wording in title: "Big Plus Size", "fat Woman". Free, rigged, full body + facial
     rig per page, supports Maya/Blender/Unreal, game/animation ready. No textures in the
     free version per page (full textured version is a separate store item). Triangle count
     not shown in the search result — re-check the page.
   - VIII 3D Plus-Size Female Model — Fat Woman, Superhive,
     https://superhivemarket.com/products/viii-3d-plus-size-female-model-fat-woman-stylized-girl-cartoon-low-poly-3d-model
     Creator wording: "Plus-Size", "Fat Woman". $19.00, full facial + body rig, low-poly,
     Blender/Unreal-ready per page. Triangle count not shown in the search result.
   - Everyday Outfit Plus-Size Jeans Female Model, Superhive,
     https://superhivemarket.com/products/everyday-outfit-plus-size-jeans-female-model?search_id=33022025
     Creator wording: "Plus-Size". $29.00, full rigged including facial rig, UE Mannequin
     Skeleton support per page. This is a clothed everyday-outfit version, not a bare base —
     check the base body in the file before using it for physics.
   - Plus sized Cartoon African Female, Patreon, ElegantMeshStudio,
     https://www.patreon.com/ElegantMeshStudio/shop/plus-sized-cartoon-african-female-low-3d-803965
     Creator wording: "Plus sized". 441.6 MB, 8 files, full rigged including facial rig,
     UE Mannequin Skeleton support per page. Price/access not shown in the search result —
     Patreon access, re-check before use.
2. Thick / curvy wording, already in Jay's approved set (not new, carried forward):
   - Thick Female base mesh in pose, Sketchfab, lastbloodworth — creator wording "Thick".
     4 MB, 12.9k triangles, NOT rigged — needs rigging. This is Jay's thickness baseline.
   - Base mesh Thick females, Sketchfab, lastbloodworth — creator wording "Thick".
     7 MB, 17.6k triangles, NOT rigged — needs rigging.
   - Female base mesh (thicc), Sketchfab, desto4u — creator wording "thicc" in the title.
     126 kB, Blender, NOT rigged — easily riggable per prior pass.
   - Free Female Base Mesh With Assets — Camille, ArtStation,
     https://www.artstation.com/marketplace/p/zD7bJ/free-female-base-mesh-with-assets-camille
     Free, fully rigged for Unreal/Unity/Blender, blend shapes/visemes. Body-type wording:
     NOT stated as thick/curvy on the page found — do not label it thick. Useful as a clean
     rigged base to shape with sliders in Part 2.
3. Slim-thick wording — NO verified standalone body model found in this pass:
   - Closest leads, NOT counted as body models: a Payhip clothing set rigged for
     "AZELEA SLIM & THICK" bases (https://payhip.com/b/qIrgm?ref=jinxxy) — that is clothing
     for existing VRChat bases, not a body itself; and a Payhip bag "modeled to my personal
     edit of saikuras slim thick body base" (https://payhip.com/b/c2wib) — that proves a
     "slim thick body base" name exists in the VRChat world, but no verified standalone
     download page for that base was opened in this pass. Do not present either as a
     slim-thick character model.
   - Practical route for slim-thick: MPFB sliders — smaller waist, wider hips/thighs,
     moderate overall weight — then save that slider preset as "slim-thick" in YOUR OWN
     project notes. That preset name is yours, not a creator label, and must be marked as such.
4. Bimbo / over-exaggerated thick wording — 0 verified with that exact creator wording
   in this pass. Do not invent it. Closest shape description found, with its OWN wording,
   not relabelled: a Meshy community female described as "athletic and curvaceous with
   oversized proportions, thick muscular thighs, wide hips, narrow waist"
   (https://www.meshy.ai/tags/female?kind=model&sort=downloads) — AI-generated gallery
   models, mostly static T-pose meshes, rig via Mixamo/Rigify/Unreal retargeting per that
   page. That description is the page's wording; calling it "bimbo" would be inventing a label.
   Practical route: same slider method as slim-thick, pushed further on hip/thigh/chest
   sliders with a clipping test at each step, saved as your own preset.
5. "Thick in all the right places" wording — 0 verified pages using that exact phrase
   in this pass. It is a user description, not a creator label found. The plus-size and
   thick-base examples above are the nearest verified examples; check each one in preview
   and record YOUR OWN measured slider values, rather than assigning this phrase to a model.
6. "Fat" wording beyond the plus-size examples above: a STLFinder aggregator list mentions
   "Fat Female rigged 3d Character" and "Rigged Base Mesh Fat Female Character-Realistic"
   (https://www.stlfinder.com/3dmodels/free-3d-character-models-rigged/) — aggregator leads
   only, original pages not opened in this pass, so NOT counted as verified models here.
   Follow the aggregator link to the original creator page and verify rig/format/licence
   before counting either one.

### Summary counts for the parent (do not overstate)
- Life-sim: 10 systems listed, 4 use-first in Unreal (built-in Mass/StateTree/Smart Objects/
  World Partition, Yarn Spinner, built-in building), 2 study references (FreeSO, inZOI),
  1 prototype engine (Godot), 1 second dialogue option (Ink), 2 paid check-later (Hyper
  Routine NPC, Wise Feline, Hyper Save — actually 3 paid items in the list, with 2 prices
  not shown; count carefully when presenting: Hyper Routine $169.99 shown, Wise Feline
  price not shown, Hyper Save price not shown).
- Character pipeline: Tripo = sketch/reference only; MPFB/Blender Studio/Daz+Diffeomorphic =
  clean bases; Rigify = rig; ARKit-52 = face; one-chain-at-a-time physics; phone LOD from
  the same skeleton; FBX to Unreal, GLB to web.
- Missing artists, rigged game-ready, NEW in this pass: 0. GloRilla gains a print-only
  Little You page (price discrepancy flagged). Latto stays 0 live. Sexyy Red stays print-only.
  Doja Cat gains an unrigged Sketchfab page (rigging candidate only).
- Body types, verified with creator wording: plus-size/fat — 4 models above (1 free, others
  paid/Patreon, prices as shown); thick/thicc — Jay's already-approved Sketchfab bases;
  slim-thick, bimbo/over-exaggerated, and "thick in all the right places" — 0 verified
  with those exact creator labels in this pass; the honest route is slider presets built
  on a clean base, labelled as your own presets, not as creator labels.
