# Life-sim and make-your-own kit — Links

Plain words first. Every link below comes from the report
`life-sim-character-research.md`. No link was invented here.
If the report gave no link for a thing, that is said plainly below,
instead of guessing one.

Private, personal use only. No model files in a public repo.
Nothing on this page is bought, downloaded, or wired in yet.
This page is a list only.

---

## A. Free / built-in Unreal tools — wire these first

These cost no extra money beyond the normal Unreal terms.
Re-check the current Epic terms before any published build.
Private use here is the safe case.

### The Unreal life-sim core

- Unreal World Partition docs (Mass, StateTree, and Smart Objects
  are in the same Unreal docs set):
  https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
  - What it does, plainly: Mass holds lots of people as light data.
    StateTree decides what each person does next. A Smart Object
    is a bed, chair, bench, or stove a person can claim and use.
    World Partition loads only the town part near you.

- Unreal house and town building, built in:
  Level Instances + PCG + World Partition.
  Study note about building a very large open world in UE5:
  https://github.com/barrozo3d/unreal-sidekick/blob/HEAD/tutorials/lessons-learned-from-building-a-very-large-open-world-game-in-ue5-unreal-fest-ch.md
  - What it does, plainly: Level Instances are reusable house
    and room blocks. PCG scatters trees, props, and lots by rules.
    Together, that is build-a-house and fill-a-town without
    buying a separate builder plugin.

### Talk — pick ONE, see WIRING-ORDER.md

- Yarn Spinner for Unreal — the recommended talk tool in this kit:
  https://github.com/yarnspinnertool/ysdocs/blob/HEAD/docs/yarn-spinner-for-unreal/unreal/README.md
  https://yarnspinner.dev/install/
  - Free forever, open source. The Unreal version was in
    pre-release in the report, and needs Unreal 5.4 or newer.
    Writers write talk in plain `.yarn` text files. The game
    remembers things like a friendship score and can save it.
  - Paid Yarn Spinner+ extras exist. Price was not shown in
    the report. Do not buy them for this kit — the free base
    plus our own save is enough, see FREE-EQUIVALENTS.md.

- Ink by Inkle — the second talk option, NOT wired alongside Yarn:
  https://game-ace.com/blog/narrative-game-design/
  - MIT, free. The link in the report is a comparison page.
    Ink itself is free. Its official plugin is for Unity.
    Unreal use is through a community integration, so check
    that integration's version first. Do not run Yarn and Ink
    in the same game.

### Free character bases

- MPFB (MakeHuman for Blender) — the first base to use:
  https://3dxdev.com/tools/mpfb/
  - Free. Code is GPL, core mesh is CC0. Sliders change
    height, weight, muscle, and proportions. The shape stays
    the same mesh count, so weights and UVs survive slider
    changes. Rigs offered include default, GameEngine,
    CMU mocap, Mixamo, and a Rigify meta-rig.

- MPFB ARKit face-unit expression tool, release notes:
  https://static.makehumancommunity.org/mpfb/releases/release_2016.html
  - MPFB 2.0.16 and newer has an expression tool built
    around ARKit face units. That is the face-slider start
    for talking and expressions.

- Camille, free female base mesh with assets — ArtStation:
  https://www.artstation.com/marketplace/p/zD7bJ/free-female-base-mesh-with-assets-camille
  - Free, fully rigged for Unreal, Unity, and Blender, with
    blend shapes and visemes. Body-type wording on the page
    found was NOT stated as thick or curvy — do not label
    it thick. Useful as a clean rigged base to shape with
    sliders.

- Free Toon Female Character, Big Plus Size, Stylized Fat Woman — CGTrader:
  https://www.cgtrader.com/free-3d-models/character/woman/free-toon-female-character-big-plus-size-stylized-fat-woman
  - Free, rigged, full body and face rig, supports Maya,
    Blender, and Unreal, game and animation ready, in the
    report. Catch: no textures in the free version. The full
    textured version is a separate store item. Triangle count
    was not shown in the report — re-check the page.

### No link in the report — do not guess one

- Blender Studio Human Base Meshes: the report says free CC0,
  female meshes included, no rig — add Rigify. It gave no
  link, so none is listed here. Find the official Blender
  Studio page before downloading anything.
- Daz Genesis 8/9 through Diffeomorphic: only if you already
  own the Daz base legally. Import morphs BEFORE Rigify.
  The report gave no Daz or Diffeomorphic link, so none is
  listed here.
- Tripo 3D pricing: the report says auto-rigging is paid-tier
  in several sources and free exports are limited, and to
  re-check Tripo's own pricing page. It gave no Tripo link,
  so none is listed here. Tripo is sketch and reference
  only in this kit, never the final rigged character.

---

## B. Study / prototype only — learn from these, do not wire them in

- FreeSO, open-source Sims Online engine:
  https://github.com/riperiperi/FreeSO
  - Code free, Mozilla Public License 2.0. Catch: it needs
    the original game files from EA to actually run, and it
    does NOT contain those files itself. Official server shut
    down December 2024, per secondary reporting in the report.
    Study how needs, objects, and routines were structured,
    then rebuild that pattern in Unreal with your own code
    and assets. Do not copy Sims code, art, music, or files.

- Godot 4, fast life-sim prototype engine:
  https://clardy.eu/blog/2020-10-05-making-npc-system-in-godot
  https://forum.godotengine.org/t/best-way-to-implement-an-npc-schedule/16902/2
  - MIT, free. Useful for testing the clock, needs, schedule,
    talk, and saving loop quickly, then rebuilding that same
    pattern in Unreal. Not the final Unreal build.

- inZOI, Unreal life-sim game — reference only, NOT a tool:
  https://inzoitips.com/wiki/game/what-is-inzoi/
  - Paid game, Early Access, about $39.99 in the source found.
    Re-check at purchase. It is a game to play and study, not
    a library, plugin, or licence to reuse its code or assets.
    Do not copy its characters, assets, or systems word for word.
    It is also listed in section C, because it is paid.

---

## C. Paid items — do NOT buy yet

Prices below are exactly what the report showed. Where the
report said a price was not shown, that is written here.
Do not guess a price.

### Paid Unreal kits

- Hyper Routine-driven NPC Framework v4 — Fab:
  https://www.fab.com/ja/listings/0065f6c6-c61e-44ba-a361-25e41c0c490a
  - PAID, $169.99 shown in the report. Fab licence terms apply.
  - What it does, plainly: a ready-made Unreal NPC kit built
    on StateTree — random roam, patrols, picking up items,
    using Smart Objects, day and night routines, and emotional
    states such as fleeing or cowering, plus team socialising.

- Wise Feline Utility AI — Fab:
  https://www.fab.com/listings/94f4a41c-6235-4fd7-ab47-321b49562994
  - PAID Fab product. Price was NOT shown in the report.
    Do not guess it. Re-check the Fab page before any decision.
  - What it does, plainly: every thing a character could do
    gets a score each moment — hunger, tiredness, fear, how
    they feel about a person, how long ago something happened.
    The highest score wins, so routines feel less robotic.

- Hyper Global Save System v4 — Fab:
  https://www.fab.com/listings/08e40e79-11e8-4a40-9fc1-93bc8f6a9d3e
  - PAID Fab product. Price was NOT shown in the report.
    Re-check the Fab page before any decision.
  - What it does, plainly: saves and restores a big, streamed
    world — many character groups, autosaves and manual saves,
    streamed-level and World Partition state, actors that moved
    or changed, and travel between maps.

### Paid game used as reference only

- inZOI — see section B for its link.
  - About $39.99, Early Access, in the source found.
  - NOT a tool to wire in, even if bought later. Study only.

### Paid character and model items in the report

- Nicki Minaj Character, low-poly — CGTrader, 3Desiigner94:
  https://www.cgtrader.com/3d-models/character/woman/nicki-minaj-character-3d-model
  - $9.90 shown. Rigged, low-poly, 53,000 polys without
    clothes, 86,000 with. PAID — needs separate approval
    under the free-first rule before buying. Do not buy yet.

- VIII 3D Plus-Size Female Model, Fat Woman — Superhive:
  https://superhivemarket.com/products/viii-3d-plus-size-female-model-fat-woman-stylized-girl-cartoon-low-poly-3d-model
  - $19.00 shown. Full facial and body rig, low-poly,
    Blender and Unreal ready, in the report. Triangle count
    was not shown — re-check the page. Do not buy yet.

- Everyday Outfit Plus-Size Jeans Female Model — Superhive:
  https://superhivemarket.com/products/everyday-outfit-plus-size-jeans-female-model?search_id=33022025
  - $29.00 shown. Full rigged including facial rig, UE
    Mannequin Skeleton support, in the report. This is a
    clothed everyday-outfit version, NOT a bare base. Check
    the base body in the file before using it for physics.
    Do not buy yet.

- Plus sized Cartoon African Female — Patreon, ElegantMeshStudio:
  https://www.patreon.com/ElegantMeshStudio/shop/plus-sized-cartoon-african-female-low-3d-803965
  - Price and access were NOT shown in the report. Patreon
    access — re-check before use. 441.6 MB, 8 files, full
    rigged including facial rig, UE Mannequin Skeleton
    support, in the report. Do not buy yet.

- GloRilla — Little You 3D, print figure only:
  https://www.littleyou3d.com/products/glorilla
  - Price problem, do NOT assume either number: a search
    snippet showed $14.99, but the page opened in the report
    showed $0 with no price breakdown. Print It Yourself
    OBJ + MTL, personal-use licence note, figures 2–8 cm.
    NO game rig shown on the page. This is a PRINT FIGURE,
    not a rigged game character. Do not buy yet, and do not
    count it as a game model either way.

- Sexyy Red — Little You 3D, print figure only:
  https://www.littleyou3d.com/products/sexyy-red-O6qhbVQn
  - $14.99, carried forward from the earlier verified list.
    Print It Yourself OBJ + MTL, personal use, print figure,
    rig not shown — NOT rigged game-ready. Do not buy yet.

- Cardi B — CGTrader, print model, carried forward in the report:
  - $9.95 shown. STL and OBJ, split into 4 parts, prepared
    for printing, rig not shown — PRINT ONLY, not game-ready.
  - The report gave no link for this one, so none is listed
    here. Do not guess one.

- Tripo 3D paid-tier auto-rigging:
  - Paid-tier only in several sources, in the report.
    Price was NOT shown in the report, and no Tripo link was
    given. Re-check Tripo's own pricing page before any use.
    The free equivalent in this kit is Rigify, see
    FREE-EQUIVALENTS.md. Do not pay for auto-rigging yet.

---

## D. Carried-forward rigged models — re-check before any download

These were carried forward from an earlier verified list.
The report says they were NOT re-opened in that pass.
Re-check rig, format, licence, and page terms before use.
No price was shown for these in the report — do not assume
they are free, paid, or still live.

- Nicki Minaj, Sketchfab, divilifestudio:
  https://sketchfab.com/3d-models/nicki-minaj-1e967498f5c74c0d902aece7b3bb9ba8
  - FBX, 87 MB download, 296.8k triangles, Rigged: Yes,
    0 animations, UE4 mannequin skeleton. Body-type wording:
    not stated.

- Megan Thee Stallion Avatar, Sketchfab, JS3D:
  https://sketchfab.com/3d-models/megan-thee-stallion-avatar-cacd33ce9c6c4d839231fc2f1ed734e8
  - 127.9k triangles, page describes it as fully rigged.
    Body-type wording: not stated.

- Megan Thee Stallion, Sketchfab, Headsketch.xyz:
  https://sketchfab.com/3d-models/megan-thee-stallion-e582a68f1f714930b751ac839e7877f4
  - 58.1k triangles, rig not shown. Body-type wording:
    not stated.

- Doja Cat Grammys model, Sketchfab, angeljo.45.3d:
  https://sketchfab.com/3d-models/doja-cat-grammys-model-7ba0286acb0c4c1783d2d10cb95eb1e3
  - 557.9k triangles, 290.6k vertices, made in Blender.
    Page says: this model is not rigged. Licence and price
    were not shown — re-check the page before use.
  - NOT game-ready without rigging. A rigging candidate
    only, and a similar female-artist build reference — not
    a substitute for Latto, Sexyy Red, or GloRilla.

- Latto: still 0 live in the report. The one indexed Sketchfab
  "Latto" page opened to "This Sketchfab 3D model has been
  disabled" in the earlier pass. No live link is given here,
  because none was verified live.

### Not models at all — do not count these as characters

- Meshy "Sexyy" tag gallery:
  https://www.meshy.ai/tags/sexyy
  - A generic AI-model word, NOT a Sexyy Red artist model.
    Do not count it.

- Meshy female tag gallery, closest shape description only:
  https://www.meshy.ai/tags/female?kind=model&sort=downloads
  - AI-generated gallery models, mostly static T-pose meshes.
    The page wording found was "athletic and curvaceous with
    oversized proportions, thick muscular thighs, wide hips,
    narrow waist". Calling it by another body-type word would
    be inventing a label. Do not relabel it.

- Payhip clothing for existing VRChat bases, NOT a body:
  https://payhip.com/b/qIrgm?ref=jinxxy
  - A clothing set rigged for "AZELEA SLIM & THICK" bases.
    Clothing, not a body itself.

- Payhip bag, NOT a body:
  https://payhip.com/b/c2wib
  - Modelled to a personal edit of a "slim thick body base".
    That proves the name exists in the VRChat world, but no
    verified standalone download page for that base was opened
    in the report. Do not present it as a slim-thick character.

- STLFinder aggregator list, leads only:
  https://www.stlfinder.com/3dmodels/free-3d-character-models-rigged/
  - Mentions "Fat Female rigged 3d Character" and "Rigged
    Base Mesh Fat Female Character-Realistic". Original pages
    were NOT opened in the report, so neither is counted as
    a verified model here. Follow the aggregator link to the
    original creator page and verify rig, format, and licence
    before counting either one.

### Thick bases already approved — no link in this report

- Thick Female base mesh in pose, Sketchfab, lastbloodworth:
  creator wording "Thick". 4 MB, 12.9k triangles, NOT rigged.
- Base mesh Thick females, Sketchfab, lastbloodworth:
  creator wording "Thick". 7 MB, 17.6k triangles, NOT rigged.
- Female base mesh (thicc), Sketchfab, desto4u:
  creator wording "thicc" in the title. 126 kB, Blender,
  NOT rigged.
- The report gave no links for these three, so none are
  listed here. Do not guess their Sketchfab links.
