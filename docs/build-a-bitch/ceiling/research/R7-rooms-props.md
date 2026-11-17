# R7 — REAL ROOMS + PROPS (CEILING program, research lane)

- Lane: R7, research-only. Zero repo writes, zero PRs, no purchases, no sign-ins, no downloads.
- Date: 2026-11-16. Workdir: `~/workspace/_ceiling-100-20261116/`
- Read first (not re-derived): `~/workspace/_realism-stack-20261116/rooms/CHECKPOINT.md` + `ROOMS-MANIFEST.md` (5 Life Cut rooms extracted as GLBs, all PASS own-eyes); CEILING `CHECKPOINT.md` incl. the 11:20 EST owner clarification (do NOT remake existing videos; log everything in the realism-stack living log).
- Method: every source below was verified from its own page or from search results quoting its own licence/terms page. Statuses used: **FETCH-VERIFIED** (own page opened or licence/terms confirmed from the source's own pages via search), **LOGIN-GATED** (free account / token required to pull — never faked), **NOT-RANKABLE / UNVERIFIED** (could not be verified — never ranked).

## 0. What the 5 done rooms already are — and what they are NOT

The queue-chat rooms lane extracted the Life Cut v2 film page's own `buildSets()` groups with the stock three.js r147 `GLTFExporter` (`{binary:true, onlyVisible:false}`, textures embedded, no hand-built geometry). The 5 GLBs are faithful exports — and the manifest is honest about their limit: **the film's rooms as authored ARE primitive-built sets** (boxes/cylinders/spheres/planes + procedural canvas textures). They are not high-poly real-asset rooms.

| Room | GLB | Size | Meshes | What it holds (real contents) | Realism gap this lane must fill |
|---|---|---|---|---|---|
| dining | `room-dining.glb` | 76,028 B | 17 | wood floor, 2 walls, kitchen counter, 2 plates w/ green food mound + orange piece, drinking glass, pendant + bulb, wall art | Plates/food are green mounds — replace/dress with real scanned food + real tableware |
| gym | `room-gym.glb` | 68,452 B | 16 | dark floor, back wall, mirror, yoga mat, 2 dumbbells, kettlebell, bench | Dumbbells/kettlebell are ball+handle primitives — real scanned gym equipment |
| bathroom | `room-bathroom.glb` | 38,480 B | 12 | tile floor/wall, vanity + countertop, sink bowl + drain, faucet, mirror, green towel, bath mat | **No toilet, no tub, no shower, no toilet paper** — the owner's bar (shit/piss/vomit you can TELL) cannot be met in this room as-is |
| car | `room-car.glb` | 63,060 B | 18 | seats, dash, steering-wheel torus, pillars, roof, mirror, door, 60 m road, sky, hill | Cabin is primitive; real car interior is a separate pull (see §3) |
| reststop | `room-reststop.glb` | 45,704 B | 13 | asphalt, building wall + trim, door + knob, "REST STOP" sign, parked car | Exterior shell only — needs real street dressing |

Export method to reuse for props (from the rooms lane): load the REAL source headless, export the source's own group with the matching three.js `GLTFExporter`, textures embedded, `onlyVisible:false`. For pulled props the equivalent is: **import the real downloaded file (GLB/glTF/OBJ/FBX) into Blender, export GLB with textures embedded, record dimensions + source + licence + sha256 in the manifest — never rebuild the prop by hand.**

Grounding inside PP itself (checked on disk 2026-11-16): PP already has this pattern working — `content/props/` holds GLBs (e.g. `dining_table.glb`, `dining_chair_02.glb`, `GothicBed_01.glb`, `bleach_bottle.glb`, `kenney-LICENSE-CC0.txt`), `content/props.json` is generated from a manifest via `tools/build-collection-data.py` (do not hand-edit) with per-prop author / licence / source_url / physics profile (rigid / soft / container / fracture, Rapier solver), and `content/scenes/pieces/` holds Poly Haven pieces with `source_url` like `https://polyhaven.org/a/outdoor_table_chair_set_01` and licence `CC0 (Poly Haven)`. New props land the same way: file in `content/props/` (or `content/scenes/pieces/` for set pieces), manifest entry with source_url + licence + intended test, generated JSON rebuilt by the tool.

## 1. Ranked prop sources, per category

Ranking rule: real scanned/modelled assets first, CC0 first, no-login first, GLB/glTF-native first, game-ready poly/texture quality second. Licence never gates a pull-in — it is logged honestly next to the item.

### 1A. Food models (plates of food, drinks, snacks) — the dining room's biggest gap

| # | Source | What (verified) | Licence | Pullability | Format / quality |
|---|---|---|---|---|---|
| 1 | **Sketchfab — naka2012 "foodscan" photogrammetry series** — e.g. https://sketchfab.com/3d-models/sliced-musk-melon-bb71097528224362afa2df6b7b81676d ; https://sketchfab.com/3d-models/slice-of-strawberry-cake-91282c22db3949c2b482337b998ce7c3 ; https://sketchfab.com/3d-models/sweet-corn-9755673c836b46818144112aa0b5451f ; https://sketchfab.com/3d-models/musk-melon-c252f4673dc74c9992a24c411a216b06 | Real food photogrammetry-scanned with Meshroom / DC-G9 Pro / iPhone 15 Pro (melon, corn, peach, strawberry cake, birthday cake, etc.), tagged `foodscan` / `photogrammetry`. The only verified source that is *food-specific* and *real scans*, not modelled lookalikes. | **CC BY** (per model page, e.g. sliced melon, sweet corn, strawberry cake) — attribution required | **LOGIN-GATED** — free Sketchfab account + API token/OAuth for the Download API; search + licence metadata need no auth (`GET /v3/search`, `GET /v3/models/{uid}`) | glTF/GLB/USDZ via Download API. **Quality warning: 428k–769k triangles per item** (sliced melon 763.8k, strawberry cake 768.7k, musk melon 715.2k, corn 427.9k) — scan-raw, not game-ready. A LOD/retopo pass is required before web use; that is a build-lane decision, flagged here, not hidden. |
| 2 | **Sketchfab — other foodscan authors** — e.g. https://sketchfab.com/3d-models/photo-scan-of-food-6b65a1c9cffb480b9b779ce60d4e2849 (Mishazawa, Polycam scan, CC BY, 120.5k tris); https://sketchfab.com/3d-models/philly-cheesesteak-sloppy-joes-427c2651c1ad4776a5dfa263ecb7cccf (phuson, 3D Zephyr, ~50 photos, 20.3k tris) | Real scanned dishes / piles of food, mixed tri counts, some game-ready (20k tris) | CC BY per model (check each; some carry a NoAI flag, e.g. Mishazawa — log it, do not use for AI training) | **LOGIN-GATED** (same as above) | glTF/GLB. Quality varies wildly per author — verify each model page. |
| 3 | **CGTrader — free food models** — https://www.cgtrader.com/3D-models/Food.html | 91,982 food models listed; free filter exists; includes photo-scanned packs (e.g. 6 butter croissants, 515 MB archive, 4K/2K/1K PBR, FBX/OBJ) and photogrammetry bakery packs (13 models, FBX+PNG, PBR). Mostly paid; free subset is real but small. | Per-model royalty-free / free licence — **check each listing** | **LOGIN-GATED** (account to download; free tier) — NOT-RANKABLE as a bulk source, rankable per-model only | FBX/OBJ/MAX, 1K–4K PBR. High quality where scanned, but format needs Blender → GLB conversion. |
| — | RigModels vegetables/food scans — https://rigmodels.com/?searchkeyword=vegetables | Lists scanned vegetables (banana 112k polys, kale 176k, "20 plates various food" 353k polys) but the page itself returns "Please login to continue" | **UNVERIFIED** — licence never seen; login wall blocks verification | **LOGIN-GATED + UNVERIFIED** — do not rank, do not pull until a lane logs in and records the licence | Unknown |

**Gap:** no verified free source exists for *plated meals as a set* (plate + food + cutlery together, game-ready, CC0). The dining room's two green-mound plates stay placeholders until naka2012-style scans are pulled and LOD'd, or a CC0 food pack is found. Also no verified source for drinks (glasses of liquid, bottles) as scans — GSO (below) has real mugs/bottles.

### 1B. Tableware (plates, cups, cutlery, glasses)

| # | Source | What (verified) | Licence | Pullability | Format / quality |
|---|---|---|---|---|---|
| 1 | **Google Scanned Objects (GSO)** — https://huggingface.co/datasets/g-ronimo/objects (GLB mirror) ; paper https://arxiv.org/pdf/2204.11918 ; original catalogue https://fuel.gazebosim.org/1.0/GoogleResearch/models (cited in the paper/notes) | 1,030–1,033 real 3D-scanned household items (Downs et al., ICRA 2022). Includes mugs, ramekins, cups, bowls, bottles, packaged food — real products at real size in metres. GLB mirror: Draco-compressed, WebP textures ≤2048 px, `meta.json` per item with licence. **Limitation: scanner capture area ≤ ~50 cm (breadbox size) — no chairs, no tables, no large furniture.** | **CC BY 4.0** (© 2020 Google LLC) — attribution required; brands/logos on scanned products belong to their owners | **FETCH-VERIFIED** — no account; direct GLB download from the Hugging Face mirror; original OBJ/PNG on Gazebo Fuel | GLB (mirror) / OBJ+PNG (original). Avg visual mesh ~1.4 MB OBJ. Web-ready via the GLB mirror. Best tableware source by far. |
| 2 | **Poly Haven models** — https://polyhaven.com/license (opened live 2026-11-16) | 521 models (API count Oct 2026), photoreal props incl. tableware/furniture sets; PP already pulls these (`content/scenes/pieces/`, CC0). Keyless public API: `api.polyhaven.com` (`/assets`, `/info/{id}`, `/files/{id}`), formats glTF/Blend/FBX/USD. | **CC0** — verified on the licence page itself: "You can use our assets for any purpose, including commercial work… You do not need to give credit… You can redistribute them." | **FETCH-VERIFIED** — no login, no key; API needs a User-Agent/Referer naming the app; no scraping (use the API) | GLB/glTF, 1K–8K PBR (colour/normal/roughness/AO/displacement). Highest quality-to-friction ratio in this whole report. |
| 3 | **Sketchfab (general tableware search, Downloadable + CC filter)** — https://help.sketchfab.com/en/articles/16152215-crediting-users-for-3d-model-downloads | Largest variety; per-model licence (CC0 / CC BY / BY-NC / BY-SA / Standard). Downloadable toggle + licence filter required. | Per model — CC0 preferred, CC BY with attribution, **exclude BY-NC** | **LOGIN-GATED** (free account + token for downloads) | glTF/GLB/USDZ. Quality varies per author — verify each page. |

### 1C. Tables / chairs / furniture

| # | Source | What (verified) | Licence | Pullability | Format / quality |
|---|---|---|---|---|---|
| 1 | **Poly Haven** — https://polyhaven.com/license | Photoreal furniture + sets (PP already uses: outdoor table+chair set, castle door, chainlink fence). Real-world scale, PBR. | **CC0** | **FETCH-VERIFIED** (no login, keyless API) | GLB/glTF, 1K–8K. #1 for any furniture it actually has — check the catalogue per item, it is curated (~521 models), not exhaustive. |
| 2 | **Quaternius** — https://quaternius.com/packs/furniture.html (Furniture Pack: desks, chairs, tables, doors, bookcases) | Low-poly stylised packs, consistent style, FBX/GLTF/OBJ/Blend. Furniture Pack, Ultimate Furniture Pack, Ultimate House Interior Pack. | **CC0** (stated per pack page; "free to use in personal and commercial projects") | **FETCH-VERIFIED** — free, no signup, direct zips per pack | glTF/GLB/FBX/OBJ. Low-poly stylised — **style clash risk** against photoreal rooms/characters; use only where the film/game already uses that style, or as greybox/dressing, never as the photoreal hero furniture. |
| 3 | **Kenney** — https://kenney.nl/assets | Curated CC0 game-asset packs (Furniture Kit, City Kits, etc.), shared consistent style, `.glb`/`.gltf`/OBJ. PP already ships `kenney-LICENSE-CC0.txt` in `content/props/`. | **CC0** ("all game assets on the asset pages are public domain licensed (CC0)", attribution not required) | **FETCH-VERIFIED** — free, no signup, direct zip | GLB/glTF. Same stylised caveat as Quaternius. Best for bulk dressing / background rooms. |
| 4 | **Poly Pizza** — https://poly.pizza/ ; API docs https://www.mcp-for-blender.com/docs/integrations/poly-pizza | ~10,600 free low-poly models incl. the rescued Google Poly archive; every model a single self-contained `.glb`; search across Kenney + Quaternius + community. **~69% of the catalogue is CC-BY (attribution required)** — filter `licence=CC0`. Scale is arbitrary (Google Poly) — must pass a real-world `target_size` in metres on import. | CC0 or CC-BY **per model** | **LOGIN-GATED** — free API key from poly.pizza/settings/api (free account) for the official API; CDN download URL itself needs no auth once known. Static CDN behind bot protection — may block datacentre IPs. | GLB only. Light geometry — good for dressing many props cheaply; not photoreal. |
| 5 | **3D Warehouse (SketchUp)** — https://prod-aws-help.sketchup.com/fr/3d-warehouse/3d-warehouse-terms-use-faq | 5.8M+ models, incl. real manufacturer furniture (BIMobject-style) and whole interiors. General Model License allows use in combined works, not resale of the model alone. | Site licence (General Model License); per-model creator terms vary — **verify each model** | **LOGIN-GATED** — free Trimble ID; free accounts 3 downloads/day (up to 100/day via promo videos) | SKP / COLLADA (.dae) / OBJ — **needs Blender conversion to GLB**; quality varies wildly; older SKP (2017/2018) files cannot be downloaded at all. Ranked last for that friction. |

### 1D. Toilets + bathroom stuff (toilet, sink, tub, towels, toilet paper) — the owner's bar lives here

| # | Source | What (verified) | Licence | Pullability | Format / quality |
|---|---|---|---|---|---|
| 1 | **Sketchfab — bathroom collections + individual models** — collections: https://sketchfab.com/javi2325/collections/bath-cc6c5f0b384e421087d36f49823a77b6 (toilet, toilet paper, sink, urinal, stalls, "CC0 - Toilet Paper Roll") ; https://sketchfab.com/ItsJustSMN/collections/decorations-d99304e520f7441bb3fb1800bb3d465e (bathtub, shower cabin, sink cabinet, "Toilet Suite Kohler Reach") ; https://sketchfab.com/angelasantillan322/collections/banos-d4c30864d0dd4b9fb60873cd32a924a7 ; tag page https://sketchfab.com/tags/restroom ; model https://sketchfab.com/3d-models/toilet-d-4a78e34ba11f45e4b2c00f486460e5c4 (CC BY, 725 tris) | The **only** verified source that actually has toilets, tubs, showers, toilet-paper rolls, towel rails, urinals and vanities as downloadable models — incl. game-ready ones ("Game Ready - Dirty Old Toilet", "Game Ready - Bathroom Sink", "Game Ready - Toilet Roll", "Bathtub Game Ready Asset"). Real manufacturer-style fixtures (Kohler Reach suite) exist alongside stylised ones. | **Per model** — CC0 (e.g. "CC0 - Toilet Paper Roll"), CC BY (e.g. toilet-d), Standard for others. **Check each model page; exclude NC/ND.** | **LOGIN-GATED** (free account + token) | glTF/GLB/USDZ. Quality: game-ready low-poly sets exist; high-poly photoreal fixtures are rarer — verify tri counts per model. |
| 2 | **Poly Haven / ambientCG** — https://polyhaven.com/license ; https://docs.ambientcg.com/license/ | PBR materials (tile, ceramic, porcelain, chrome, towel fabric) + HDRIs for the bathroom; ambientCG: 2,037 materials, 434 HDRIs, 34 3D models (API count Oct 2026). **Neither is a fixture library** — they dress the room, they do not supply the toilet. | **CC0** both | **FETCH-VERIFIED** — both no-login, no-key APIs | Materials to 8K. Use for tile/ceramic/mirror surfaces in the bathroom rebuild. |
| 3 | **3D Warehouse** — see §1C row 5 | Real manufacturer bathroom suites (Kohler etc. via BIMobject-style uploads), whole-bathroom scenes. | Site licence, per-model | **LOGIN-GATED** (Trimble ID, 3/day free) + SKP→GLB conversion | SKP/DAE. Fallback if Sketchfab lacks a specific fixture. |

**Gap:** no verified CC0 source for a *photoreal scanned toilet/tub*. The bathroom's toilet must come from Sketchfab per-model (CC0/CC BY) or 3D Warehouse — both need a build lane to verify each fixture's licence + tri count + real-world scale before landing.

### 1E. Bedroom / living-room dressing

| # | Source | What (verified) | Licence | Pullability | Format / quality |
|---|---|---|---|---|---|
| 1 | **Poly Haven** — https://polyhaven.com/license | Photoreal beds, sofas, lamps, vases — PP already holds `GothicBed_01.glb`, `Sofa_01.glb`, `ArmChair_01.glb`, `Rockingchair_01.glb`, `bedDouble.glb`, `lampRoundTable.glb`, `throw_pillows_01.glb`, `antique_ceramic_vase_01.glb` in `content/props/`. | **CC0** | **FETCH-VERIFIED** | GLB/glTF, PBR. #1 — already proven in PP. |
| 2 | **Quaternius Ultimate House Interior Pack / Kenney Furniture Kit** — https://quaternius.com/packs/furniture.html ; https://kenney.nl/assets | Full interior dressing in one consistent low-poly style. | **CC0** | **FETCH-VERIFIED** | glTF/GLB. Stylised caveat (§1C). |
| 3 | **Sketchfab whole-room models** — e.g. https://sketchfab.com/3d-models/small-house-beach-house-town-house-1-bedroom-cad05724ba58444587df1ac97b1f1097 (1-bedroom house incl. bathroom with toilet/sink/shower/bathtub, "Free 3D Model") | Whole houses/rooms as single models — useful as reference or as a donor room, but a single fused mesh is **not** a prop set; needs splitting before use in PP. | Per model | **LOGIN-GATED** | glTF/GLB. Verify licence + whether the mesh is separable. |

### 1F. Gym props

| # | Source | What (verified) | Licence | Pullability | Format / quality |
|---|---|---|---|---|---|
| 1 | **Sketchfab (Downloadable + CC filter, "gym" / "dumbbell" / "kettlebell" / "bench" search)** — licence rules https://help.sketchfab.com/en/articles/16152215-crediting-users-for-3d-model-downloads | Only verified source with real gym equipment as individual models (dumbbells, kettlebells, benches, racks, mats). No single curated gym pack was verified — per-model search required. | Per model (CC0/CC BY preferred) | **LOGIN-GATED** | glTF/GLB. Verify tri counts + scale per model. |
| 2 | **Poly Haven** — https://polyhaven.com/license | No verified gym-equipment models in the catalogue counts seen; check per-item search at pull time. Materials (rubber floor, metal) + HDRIs apply. | **CC0** | **FETCH-VERIFIED** | — |
| 3 | **Quaternius / Kenney / Poly Pizza** — see §1C | Low-poly generic props; unlikely to have realistic gym equipment; check at pull time, do not assume. | **CC0 / CC-BY per model** | **FETCH-VERIFIED / LOGIN-GATED (Poly Pizza API)** | Low-poly stylised. |

**Gap:** no verified photoreal scanned gym-equipment pack. The gym room's dumbbells/kettlebell/bench stay primitive until a Sketchfab per-model pull lands, or a lane scans real equipment (Polycam/PhotoCatch/iPhone photogrammetry — the same consumer method naka2012/Mishazawa use; flagged as a build-lane option, not done here).

### 1G. Surfaces, materials, lighting (dresses every room)

| # | Source | What (verified) | Licence | Pullability | Format / quality |
|---|---|---|---|---|---|
| 1 | **Poly Haven** — https://polyhaven.com/license | 869 textures, 997 HDRIs (API count Oct 2026), 1K–8K, full PBR map sets. | **CC0** | **FETCH-VERIFIED** | JPG/PNG/EXR. |
| 2 | **ambientCG** — https://docs.ambientcg.com/license/ ; API https://agentapilist.com/agent-tools/ambientcg-api/ | 2,037 materials, 434 HDRIs, 34 3D models; largest CC0 material library; v3 API, no key for public assets. | **CC0 1.0** | **FETCH-VERIFIED** (search-verified from its own licence page; API docs warn it is run by one person — cache results) | JPG/PNG to 8K. Best for tile/wood/fabric/metal across all rooms. |
| 3 | **Quixel Megascans (via Fab)** — https://twirl.tools/blog/is-megascans-free ; https://venogame.com/en/quixel-megascans-free-for-good-game-developers/ | **~23,000 photo-scanned 3D assets** (models, tileable PBR surfaces, vegetation, decals, materials). Full library made free on Fab 2026-11-05, "free indefinitely", Fab Standard License, usable "in any game engine or tool", AI-training rights added. **This is the highest-quality scan library in existence — and the hardest to pull.** | Fab Standard License (Personal/Professional tiers; $100k revenue line; **no resale/redistribution of the raw assets alone** — a game/film using them is fine, a texture pack bundling them is not) | **LOGIN-GATED** — free Epic Games account required; **no public download API** (Fab.com / Epic Launcher / UE Fab plugin only); listings were still rolling out to free until 2026-11-12. A build lane needs a signed-in Epic account + the standing sign-in rule; this research lane did not sign in. | FBX/OBJ/glTF varies per asset; 4K–8K scans. Ranked #3 here only because of pull friction — on pure quality it is #1. **Do not plan a bulk Megascans pull until the Fab pull path is proven by a signed-in lane.** |

### 1H. Reference / low-relevance libraries (checked, not ranked for props)

| Source | Verdict | Licence | Pullability |
|---|---|---|---|
| **Smithsonian Open Access** — https://www.si.edu/spotlight/openaccesshighlights/default ; GLB repack https://huggingface.co/datasets/cfahlgren1/smithsonian-3d-glb (3,451 objects, CC0, GLB + LODs) | Real scans, but **museum objects** (Apollo 11 capsule, Wright Flyer, fossils, statues) — not rooms/props. Useful only for set dressing oddities / hero artefacts. | **CC0** ("If you see 'CC0' by a 3D model, it is yours to take and remix") | **FETCH-VERIFIED** — no registration; REST API; GLB repack on Hugging Face (not Smithsonian-endorsed). |
| **NASA 3D Resources** — https://nasa3d.arc.nasa.gov/models ; https://science.nasa.gov/3d-resources (GitHub mirror `nasa/NASA-3D-Resources`, ~5 GB) | Spacecraft / rovers / terrain only. **No rooms, no props.** Not usable for this job. | Public domain (US govt, generally no copyright; credit NASA, no endorsement, no logos) | **FETCH-VERIFIED** — free, no account. |
| **Blendkit (formerly BlenderKit)** — https://the3dai.com/ai-3d-texturing/blog/free-blender-assets ; https://docs.blender.org/manual/sk/2.93/addons/3d_view/blenderkit.html | 23,877 free models + 43,975 materials + 5,113 HDRIs on the free plan (Oct 2026); in-Blender drag-and-drop. Useful as a fallback dressing source. | Royalty-Free or CC0 per asset; commercial use OK; **no reselling the raw asset** | **LOGIN-GATED** — free account + add-on; free downloads through the add-on, not the website. |
| **CGTrader / TurboSquid free tiers** | Large, mostly paid; free subset real but per-model licence + account. Fallback only. | Per model | **LOGIN-GATED** — not ranked as a bulk source. |

## 2. Rooms status — the 5 done, what's missing, the lab alternative

### 2A. Done (never re-extract)

| Room | GLB | Status | Source |
|---|---|---|---|
| dining | `room-dining.glb` (76,028 B, 17 meshes) | DONE, PASS own-eyes | Life Cut v2 `buildSets()` dining |
| gym | `room-gym.glb` (68,452 B, 16 meshes) | DONE, PASS own-eyes | Life Cut v2 `buildSets()` gym |
| bathroom | `room-bathroom.glb` (38,480 B, 12 meshes) | DONE, PASS own-eyes — **but no toilet/tub** | Life Cut v2 `buildSets()` bathroom |
| car | `room-car.glb` (63,060 B, 18 meshes) | DONE, PASS own-eyes | Life Cut v2 `buildSets()` car |
| reststop | `room-reststop.glb` (45,704 B, 13 meshes) | DONE, PASS own-eyes | Life Cut v2 `buildSets()` reststop |

Staged at `~/workspace/_realism-stack-20261116/rooms/`; the coordinator lands the PR. This lane did not touch them.

### 2B. The lab — NOT extractable as a GLB (read from the manifest, not re-derived)

The "lab" is **not a three.js set**. In the film it is a 2D DOM overlay (`<div id="lab"><canvas id="labCv">`, `drawLab` lines 593–686 of `life-cut-v2/www/index.html`): a 2D-canvas instrument panel (pressure/volume plots, telemetry rows). There is no lab 3D scene to export and no substitute GLB was improvised. **Real alternative (from the manifest, endorsed here):** preserve the lab as a standalone 2D canvas module (port `drawLab` + its lab-data feed out of `index.html` lines 593–686) **or** as a baked screenshot texture on a plane — not a GLB room. Film lab frames: 2832–3131. That is a build-lane job, not a research gap.

### 2C. Rooms the game still needs (beyond the 5)

None of these exist in the film. Each needs either a real-room pull (Sketchfab whole-room / Poly Haven sets) or a build from pulled props — **never a hand-built lookalike room**.

| Room needed | Why | Best real source (from §1) | Status |
|---|---|---|---|
| **Bedroom** | The game needs a private room; PP already holds bed/sofa/lamp GLBs (`content/props/`) | Poly Haven furniture + props (§1E #1); Quaternius House Interior Pack as stylised fallback | NOT STARTED — props exist, room assembly not done |
| **Kitchen (full)** | Dining has a counter + 2 plates only; no stove, fridge, cabinets, sink | Sketchfab per-model (fridge, oven, cabinets — cf. ItsJustSMN decorations collection); Poly Haven; GSO for small items | NOT STARTED |
| **Living room** | Sitting / social space; PP has sofa/armchair/vase GLBs already | Poly Haven (§1E #1) | NOT STARTED — props exist, room assembly not done |
| **Street / exterior** | Reststop is a shell; game needs a street to run/dance on | Poly Haven environments + HDRIs; Megascans surfaces/vegetation (Fab, LOGIN-GATED); Quaternius Downtown City MegaKit (315 models, CC0, stylised) | NOT STARTED |
| **Store / shop** | Buying/food context for the dining/food work | Sketchfab whole-room models; Poly Pizza low-poly shop props | NOT STARTED |
| **Hallway / stairs / doorway** | Connects rooms; PP already holds `large_castle_door.glb` (Poly Haven, CC0) in `content/scenes/pieces/` | Poly Haven | NOT STARTED |
| **Car interior (real)** | The film car cabin is primitive; a real interior matters for the car scenes | Sketchfab per-model car interiors (verify licence/scale); Megascans (Fab) for surfaces | NOT STARTED — gap; no verified CC0 real car interior found in this pass |
| **Bathroom v2 (real fixtures)** | Current bathroom GLB has no toilet/tub — the owner's bar cannot be met there | Sketchfab bathroom collections (§1D #1) — toilet, tub, shower, toilet-paper roll, towel rail | NOT STARTED — highest-priority room upgrade |

## 3. #1 pull per category (with reasoning)

| Category | #1 pull | Why this one |
|---|---|---|
| Food | **Sketchfab naka2012 "foodscan" series (CC BY)** — start with sliced musk melon + strawberry cake + sweet corn | The *only* verified food-specific real-scan source. CC BY is honest and loggable; LOGIN-GATED is the only friction, and the standing sign-in rule covers it. **Caveat carried forward:** 428k–769k tris each — the build lane must LOD them before web use; do not ship raw scans. |
| Tableware | **Google Scanned Objects via the Hugging Face GLB mirror (CC BY 4.0)** | Real scanned mugs/bowls/bottles at real size, already GLB + Draco + WebP, no login, `meta.json` per item. Zero-friction, web-ready. |
| Tables / chairs / furniture | **Poly Haven (CC0)** | Already proven in PP (`content/props/`, `content/scenes/pieces/`), photoreal, keyless API, no login, GLB-native. Where Poly Haven lacks an item, Quaternius/Kenney (CC0, stylised) fill in — never hand-build. |
| Toilets + bathroom | **Sketchfab bathroom collections, per-model CC0/CC BY (LOGIN-GATED)** — start with "CC0 - Toilet Paper Roll" + a game-ready toilet + bathtub from the javi2325 / ItsJustSMN collections | The *only* source that actually has toilets/tubs/showers/toilet paper. No CC0 photoreal toilet pack exists anywhere verified — this is the honest best, and each fixture's licence + tris + scale must be verified at pull time. |
| Bedroom / living-room dressing | **Poly Haven (CC0)** — props already in `content/props/` | Proven, photoreal, zero friction; room assembly is the remaining work, not sourcing. |
| Gym props | **Sketchfab per-model search (Downloadable + CC filter)** | No curated gym pack verified anywhere; per-model Sketchfab is the only source with real gym equipment. Flagged as a gap, not a solved category. |
| Surfaces / materials / light | **ambientCG (CC0) + Poly Haven (CC0)** — ambientCG first for sheer material count (2,037), Poly Haven first for HDRIs | Both no-login, no-key, 8K PBR. Megascans would win on quality alone but loses on pull friction (Epic account, no API) — revisit once a signed-in lane proves the Fab path. |
| Whole-room donor (if needed) | **Sketchfab whole-house/room models, per-model licence** | Only as a donor to split into props; a fused single mesh is not a prop set. |

## 4. How to wire props into the PP runtime + the film pipeline (build-lane instructions)

1. **Pull:** use the source's own API/download path (Poly Haven keyless API; Sketchfab Download API with the signed-in token; GSO HF GLB mirror direct). Record per item: source URL, author, licence, download date, sha256, tri count, texture resolution, real-world dimensions in metres. **Never** pull via scraping where the source forbids it (Poly Haven ToS §3.1, Sketchfab ToS).
2. **Convert (no hand-building):** import the real file into Blender, export GLB with textures embedded (`binary:true`, same as the rooms lane). For FBX/OBJ/SKP sources, conversion is format translation, not remodelling — geometry and textures stay the source's. Record the conversion command + tool version in the manifest.
3. **Scale + place:** set real-world scale in metres at import (Poly Pizza / GSO / Sketchfab models arrive at arbitrary scale — measure against the room GLB's known dimensions, e.g. dining 9.0 × 3.4 × 9.0 m, bathroom 8.0 × 3.2 × 8.0 m). Place props as children of the room group or as named anchor points in the room manifest; record position/rotation/scale per prop.
4. **Land in PP:** file → `content/props/` (single props) or `content/scenes/pieces/` (set pieces), following the existing pattern; manifest entry with `name`, `label`, `file`, `author`, `license`, `source_url`, `intended_test`; physics class from `props.json` (rigid / soft / container / fracture) + Rapier solver profile; rebuild generated JSON with `tools/build-collection-data.py` (do not hand-edit `props.json` / `scenes.json`).
5. **Verify (own-eyes, per the highest-standard bar):** GLB structural parse (counts vs source) + GLTFLoader load-back (0 errors) + own-eyes render vs the source model page / reference photo, with film-matched lighting — the same three-way check the rooms lane ran. A prop that fails any leg is not landed.
6. **Film pipeline:** rooms stay the film page's own `buildSets()` groups; props dress them as additional groups in the same scene graph, exported the same way (headless Chromium + r147 `GLTFExporter`, textures embedded). Do not re-render or re-shoot existing Life Cut films (owner clarification 11:20 EST) — new props prove themselves in fresh proof renders/videos of the *dressed rooms*, not in remade films.
7. **Lab:** not a GLB — port `drawLab` as a 2D canvas module or bake it as a screenshot texture on a plane (see §2B).

## 5. Findings in living-log form (fold into `docs/build-a-bitch/realism-stack/REALISM-STACK.md`)

- **What:** Poly Haven is the #1 zero-friction real-prop source (521 models, CC0, keyless API, GLB-native, already proven in PP). **Source:** https://polyhaven.com/license (opened live 2026-11-16). **Licence:** CC0. **Status:** FETCH-VERIFIED. **Gap:** curated catalogue (~521 models) does not cover toilets, gym equipment, or a full kitchen — those need Sketchfab per-model pulls.
- **What:** Real scanned food exists only as Sketchfab photogrammetry (naka2012 "foodscan", CC BY), 428k–769k tris per item. **Source:** https://sketchfab.com/3d-models/sliced-musk-melon-bb71097528224362afa2df6b7b81676d and sibling models. **Licence:** CC BY. **Status:** LOGIN-GATED (free account + token). **Gap:** no CC0 game-ready plated-meal set exists; LOD pass required before web use.
- **What:** Google Scanned Objects is the best tableware source (1,030 real scanned household items, GLB mirror, real size). **Source:** https://huggingface.co/datasets/g-ronimo/objects ; paper https://arxiv.org/pdf/2204.11918. **Licence:** CC BY 4.0. **Status:** FETCH-VERIFIED. **Gap:** scanner limit ~50 cm — no furniture, no large props.
- **What:** Toilets/tubs/showers/toilet paper exist only on Sketchfab per-model (collections by javi2325, ItsJustSMN, angelas) — no verified CC0 photoreal toilet pack exists. **Source:** https://sketchfab.com/javi2325/collections/bath-cc6c5f0b384e421087d36f49823a77b6 ; https://sketchfab.com/tags/restroom. **Licence:** per model (CC0 / CC BY / Standard). **Status:** LOGIN-GATED. **Gap:** the bathroom GLB has no toilet/tub — highest-priority room upgrade; each fixture needs licence + tris + scale verified at pull time.
- **What:** Quixel Megascans (~23,000 scans) went fully free on Fab 2026-11-05 under the Fab Standard License, usable in any engine — highest quality, hardest pull. **Source:** https://twirl.tools/blog/is-megascans-free ; https://venogame.com/en/quixel-megascans-free-for-good-game-developers/. **Licence:** Fab Standard (no raw-asset resale/redistribution). **Status:** LOGIN-GATED (free Epic account; no public download API). **Gap:** do not plan a bulk pull until a signed-in lane proves the Fab path.
- **What:** ambientCG is the largest CC0 material library (2,037 materials, 434 HDRIs). **Source:** https://docs.ambientcg.com/license/. **Licence:** CC0 1.0. **Status:** FETCH-VERIFIED (search-verified from its own licence page). **Gap:** only 34 3D models — a material source, not a prop source.
- **What:** The lab is not a 3D room and has no GLB; the real alternative is porting `drawLab` as a 2D canvas module or baking it as a screenshot texture on a plane. **Source:** `~/workspace/_realism-stack-20261116/rooms/ROOMS-MANIFEST.md` (read, not re-derived). **Status:** FETCH-VERIFIED (from the manifest). **Gap:** build-lane job; no research gap remains.
- **What:** Rooms still needed beyond the 5: bedroom, full kitchen, living room, street/exterior, store/shop, hallway, real car interior, bathroom v2 with real fixtures. **Source:** this lane's §2C. **Status:** NOT STARTED. **Gap:** props for bedroom/living room already exist in `content/props/`; assembly is the work, not sourcing.
- **What:** RigModels food/vegetable scans could not be verified (login wall, licence unseen). **Source:** https://rigmodels.com/?searchkeyword=vegetables. **Status:** UNVERIFIED / LOGIN-GATED — not ranked, not pulled.
- **What:** Smithsonian Open Access (CC0, 3,451-object GLB repack) and NASA 3D Resources (public domain) were verified but are not prop sources — museum/space objects only. **Source:** https://www.si.edu/spotlight/openaccesshighlights/default ; https://nasa3d.arc.nasa.gov/models. **Status:** FETCH-VERIFIED, low relevance — logged so a later lane does not re-research them.

## 6. Open questions for the coordinator / build lanes

1. **LOD policy for scan-raw food (428k–769k tris):** the native-topology floor says never decimate character models — does it extend to scanned food props, or does the build lane produce a game-ready LOD while keeping the raw scan in the repo as the source of record? Needs a coordinator call before the food pull.
2. **Fab/Megascans pull path:** who holds the signed-in Epic account, and is the standing sign-in approval (Google/Gmail + GitHub) extended to Epic/Fab? Until proven, Megascans stays a paper #1.
3. **Sketchfab token:** the Download API needs a free Sketchfab account + API token (or OAuth). Same question as (2) — which account, and who provisions the token?
4. **Bathroom v2 scope:** does the build lane replace the bathroom GLB's primitive vanity/sink with real fixtures, or dress the existing GLB with pulled props alongside? The toilet + tub are the owner's bar — recommend replacement of the fixture set, coordinator's call.
5. **Car interior:** no verified CC0 real car interior was found — is a Sketchfab per-model interior pull acceptable, or does this wait for a scan?

---
*R7 complete. Research only — no repo writes, no PRs, no purchases, no sign-ins, no downloads. All licences logged honestly; licence never gated a ranking. Unverified sources are marked UNVERIFIED, never ranked.*
