# Daz 3D Top 10 — for a private physics sandbox / life-sim game
## Research + wiring plan only. Nothing here is claimed as wired up until it is actually tested.

Project: private, personal, non-published physics sandbox / life-sim game.
Engine: Unreal Engine, not Unity. Plus Blender. Plus a phone / web lab.
Plain words throughout. No graphic detail.

## The 4 limits, plainly

1. **Wiring means tools, bridges, settings, docs and pipeline files — not model files in a public repo.**
   Daz Studio, bridges, add-ons and your own settings can go in a private pipeline folder.
   Daz model files, textures, morphs and paid Daz content stay private and local only.
   They never go in a public repo, a public build, or a shared link.

2. **Daz content licensing for games is messy. Check it per product. Do not assume.**
   In short, from Daz's own licence explanations as summarised in forums and guides:
   - Standard licence: renders, pictures and videos are fine. What you hand to someone else is a flat picture, not the 3D model itself.
   - Interactive licence: needed when the actual 3D model, rig, morphs or textures go inside a distributed game or app, so the player can move and change it.
   - You need one for **each product used** — base figure, each morph pack, each outfit, each hair, each skin — if that product is in the game build.
   - Not every product offers an interactive licence. If it does not offer one, it cannot be used in a distributed 3D game on that basis.
   - Under an interactive licence, extra rules reported include: never ship the native Daz formats (.duf / .dsf), protect the model against extraction, and get Daz's written consent before selling the character as a separate in-game purchase, or before cloud delivery / post-install delivery when revenue is high.
   - One forum summary notes an exception for a game engine build that is **not distributed at all**. That is the private-test case only.
   - One secondary source checked 2026-09-15 reported US$50.00 for an interactive add-on on Genesis 9 Starter Essentials. **Do not treat US$50 as the price for every product.** Check the exact product page at purchase time.
   - **Before any publishing, selling or sharing decision, re-check the official Daz interactive licence page for that exact product.** This report is research, not legal advice.

3. **No sexualized likeness of a named real person.**
   Daz work here is for original / generic characters. A real-person client character needs that person's documented approval first. That approval is not in hand here and must not be assumed from a claim in chat.

4. **If a price or licence could not be verified in this pass, this report says so.**
   No price or licence is invented.

## Genesis 8 vs Genesis 9 — the choice that matters most

Pick **one generation per character** and stick to it. Mixing generations needs a converter and extra work.

### Genesis 8 / 8.1 — the safe, big-library choice
- Separate male and female base figures.
- Genesis 8.1 is basically Genesis 8 with: torso surface split into head + body, new 8.1 UV layout, a new expression / face system, and the PBR Skin shader on core characters.
- Genesis 8.1 can use about 99% of Genesis 8 content out of the box, with small tweaks for the new surfaces. Genesis 8 skins can be used on 8.1 in many cases, but skins made for 8.1 UVs do not simply go back to Genesis 8.
- Why it fits this project best right now: the largest library of characters, outfits, hair and morphs, and the generation most SmutBase Genesis models in this project are built on. Less conversion, fewer surprises.
- Starter Essentials: free with Daz Studio download. File format in Daz: .DUF.

### Genesis 9 — the newer, single-base choice
- One unified base that is shaped into masculine or feminine with sliders, instead of two separate bases.
- Entirely new UV layout, new rig, new bends, new expressions, and PBR Skin with higher-detail skin maps (including 8K detail maps on core G9 characters, where 8.1 uses more generic tiled detail maps).
- Genesis 9 skins, textures and material zones cannot simply be reused from Genesis 8. Old outfits and hair often fit reasonably, but fitting Genesis 9 content back onto Genesis 8 is poor, and converting a Genesis 8 character shape to Genesis 9 is a real project, not a one-click copy — head shape, eyes / eye sockets, mouth separation, joint bends and corrective morphs all need checking.
- Starter Essentials: free with Daz Studio download, SKU 86958 in the search results. File format in Daz: .DUF. An optional 3D-printing licence add-on was shown at US$50.00 on that page — that is a printing add-on, not an interactive game licence.
- Use Genesis 9 when: you want the newest skin and face system, you are starting a brand-new original character, and you do not need the old Genesis 8 library for that character.

**Project rule from this:** start new Daz characters on Genesis 8 / 8.1 unless there is a specific Genesis 9 reason. Keep Genesis 9 as a second, separate lane, not mixed into the same character.

## Top 10

| # | Tool | What it does, in plain words | Cost / licence (as verified) | File formats | Fits | Pipeline step |
|---|---|---|---|---|---|---|
| 1 | Daz Studio — https://www.daz3d.com/daz-studio-4-pro | The free program where you build a character from a ready-made, rigged human base, shape it with sliders, dress it, pose it and test it. Includes the Iray renderer and the Daz content library tools. | App: free. Content: mostly paid, some free Starter Essentials. Governed by the Daz EULA. A free Daz account is needed to download. | Daz native .DUF / .DSF inside Studio; exports FBX, OBJ and more via bridges / exporters | Windows / Mac desktop. Not phone. This is the starting room, not the game itself. | Base character, shape, pose |
| 2 | Genesis 8 / 8.1 base — https://www.daz3d.com/genesis-8-starter-essentials | The rigged male + female base humans. A bought "character" is mostly sliders + skin on top of this base. | Starter Essentials: US$0.00 as shown. Per-product Daz licence; interactive game licence is a separate per-product check (see limits above). | .DUF in Daz; FBX / OBJ on export | Daz Studio, then Blender / Unreal via bridges below | Base character, body sliders |
| 3 | Genesis 9 base — https://www.daz3d.com/genesis-9-starter-essentials | The newer single base shaped into masculine or feminine. Newer skin, face and rig system. See G8 vs G9 section above. | Starter Essentials: free as shown. Per-product Daz licence; interactive game licence is a separate per-product check. Optional 3D-printing add-on shown at US$50.00 — not a game licence. | .DUF in Daz; FBX / OBJ on export | Daz Studio, then Blender / Unreal via bridges below, with more material rebuilding than G8 | Base character, body + face sliders |
| 4 | Diffeomorphic Daz Importer (Blender) — via Open3DLab extensions in Blender, https://open3dlab.com/extensions/ | The main Daz-to-Blender bridge. It reads a saved Daz scene straight into Blender, brings the rig, body + face shape sliders, joint fixes, materials and baked animation, and can convert to Rigify or MHX rigs. This is the bridge other Daz-to-Blender users call the most complete, especially for Genesis 9, where plain FBX export loses material and face work. | Free. Listed as GPL-2.0-or-later, version 5.2.0 repackaged, Blender 4.2+. The tool is free; the Daz content it imports is still under Daz licence. | Reads Daz .DUF scenes; outputs Blender .blend, then FBX / GLB for Unreal / web | Blender (main). Then Unreal + web via export. | Rig, face, shape transfer to Blender; bake animation |
| 5 | Daz to Unreal Bridge (DazToUnreal) — https://www.daz3d.com/daz-to-unreal-bridge | A pair of plug-ins, one in Daz Studio and one in Unreal, that send a character, outfit, hair and props straight into Unreal, with materials, face sliders and joint fixes. Character support is mainly Genesis 3 and Genesis 8 in the official description; Genesis 9 users report it works with extra rotation / retarget checks in UE 5.4. | **Verify at checkout — conflicting listings found.** Daz's bridges page says download Studio free and get bridges at no extra cost. A Fab listing for the same plug-in showed US$39.99. Do not pay until the official Daz page is checked. The plug-in gives **no Daz content licence** — interactive licences are still per product. | FBX-based transfer into Unreal; Unreal skeletal mesh, materials and textures in the Content Browser | Unreal Engine (main). Windows / Mac for the Daz side. | Rig + materials transfer to Unreal; animation retarget base |
| 6 | Daz in-Studio tools: dForce + Decimator — https://www.daz3d.com/decimator-for-daz-studio | dForce is Daz Studio's cloth and hair physics: it drapes clothes and hair over a moving body instead of leaving them stiff. Decimator is the separate plug-in that cuts triangle count while keeping the shape, for lighter versions. Together they are the "make it move, then make it light" step inside Daz. Note from users: Decimator levels cannot be saved back into the Daz scene as a new level — export the reduced version and bring it in as needed. | dForce: part of Daz Studio's system as described in Daz docs — no separate price verified in this pass. Decimator: **separate paid plug-in, price not verified in this pass — do not assume a price.** Both are still under Daz content licence rules for the models they touch. | Works on Daz figures; export OBJ / FBX after reduction | Daz Studio, then Blender / Unreal | Cloth / hair physics in Daz; lighter version (LOD) |
| 7 | MPFB / MakeHuman (Blender) — https://3dxdev.com/tools/mpfb/ | The free, game-safe fallback base. MakeHuman rebuilt inside Blender: pick sliders for height, weight, body shape and features, get a rigged human, then shape it further in Blender. No Daz licence chain, so this is the base to use when a character must be safe to ship in a game without a per-product Daz check. Already local to this project as MPFB system assets. | Free and open source. Code GPL-3.0-or-later; core assets and base mesh CC0. Note: only core assets are CC0 — community packs mix CC0 and CC-BY, so check each pack. Add-on about 43 MB, Blender 4.2 LTS and newer; skins / clothes / hair come from separate packs. | Blender .blend; export FBX, OBJ, DAE, GLB | Blender (main). Then Unreal + web. | Game-safe base character, body sliders, rig |
| 8 | GoE Character Creator Base (Superhive) — https://superhivemarket.com/products/realistic-male-character-creator-base-rigged-140-blendshapes--arkit-52--add-on?search_id=50479497 | A paid Blender character base with a control panel: 140+ face + body shape sliders per character, including the 52 standard face sliders (ARKit 52), a full body rig, JSON presets to save a look, and export tools. This is the Blender-native answer to the Daz face system, and it plugs straight into the project's existing face-slider plan. | **Paid, clearly marked.** Single male base shown at US$99.99; male + female bundle shown at US$129.99; listings show a range up to about US$399.96 depending on licence tier — check the exact tier on the page before buying. Older Classic editions without ARKit 52 were shown at US$54.99–US$64.99. Superhive licence, not a Daz licence. Any adult-oriented expansion packs are sold separately depending on version — **verify their terms before use; do not assume they cover game use.** | Blender .blend; export FBX / GLB | Blender (main). Then Unreal + web. | Face (ARKit 52) + body sliders, rig, presets |
| 9 | Marvelous Designer — https://www.marvelousdesigner.com/explore/guide/top-3d-cloth-simulation-garment-modeling-software-2026 | The industry-standard clothing tool: draw flat 2D sewing patterns, stitch them, drape them on a body, simulate fabric, then export the garment for a game. Best for outfits that must move and fit different body shapes. For the phone lab, bake the simulated outfit to a low-triangle mesh and use Unreal cloth, not the full simulation mesh. | **Paid subscription, rental-only.** Personal plan shown at US$39/month or US$280/year. Enterprise pricing is higher and changes often — check the vendor page. Ignore third-party "lifetime US$59" offers found in search — those are not the vendor's rental pricing. | Import animated character; export FBX, USD, Alembic, OBJ, and caches | Standalone (Windows / Mac / Linux), then Blender + Unreal | Clothing: pattern, drape, simulate, export |
| 10 | ActionForge — https://actionforge.app | A free, browser-based animation tool: drop in an unrigged GLB / FBX, it fits a human rig to it, you pick and layer animation clips, move hands / feet with live IK, attach a prop, then export. Its built-in animation library is CC0. This is the fastest way to get a new character moving with the project's ~50-animation goal, before baking to Unreal. | Tool: free, no login, runs in the browser, beta. **Caution:** no terms of service / privacy page was found in this pass, and the tool's own code is all rights reserved even though its animation library is CC0. Test on one non-private character first, and check the tool's terms before using it on private client work. | In: GLB / FBX. Out: GLB / FBX, with presets for Unreal 4/5, Mixamo and Character Creator rigs | Browser, then Blender + Unreal + web | Animation, auto-rig, retarget, bake |

## Other Daz ecosystem pieces (inside the top 10, not separate slots)

- **Morphs:** body, face and expression sliders sold per generation. A Genesis 8 morph does not automatically work on Genesis 9. Converters exist (for example, a Figure Converter for Genesis 9 is sold in the Daz store), but a converted shape still needs head, eye, mouth and joint checks. Use morphs only for the generation they were made for, unless you budget conversion time.
- **Clothing:** Daz outfits auto-fit to the Genesis base, but auto-fit is not the same as a good fit on an extreme body shape. Test dForce drape or Marvelous Designer refit on the actual body sliders, not on the default body.
- **Hair:** Daz hair ranges from simple polygon hair to strand-based hair. Strand hair looks best in renders and is heaviest in a game. For phone / Unreal, use a baked, lighter hair mesh or Unreal groom only after a LOD pass, and test it on the actual head shape.
- **Animation:** Daz pose presets, aniBlocks and baked timeline animation. For this pipeline, bake animation to keyframes in Daz or Blender before export — do not rely on a live Daz animation system surviving the trip to Unreal.
- **Official Daz to Blender Bridge (backup, not a separate top-10 slot):** free via a Daz account checkout (US$0), converts rig, textures and materials, and outputs OBJ / MTL / FBX. It is simpler than Diffeomorphic, but users report Diffeomorphic is more complete, especially for face sliders and Genesis 9 materials. Use the official bridge as a backup, Diffeomorphic as the main Blender path.
- **Check later, not in the top 10:** Reallusion Character Creator 4/5 (paid, strong licensed bases, free Blender / Unreal auto-setup), MetaHuman Creator (free with Unreal / Epic account, Unreal-only faces), Auto-Rig Pro for Blender (price not verified in this pass — forum posts mention about US$40–US$50, do not rely on that), Rokoko Blender plug-in (free retargeting, check later), and the Daz Figure Converter for Genesis 9 (paid, check per product).

## Wiring plan — the pipeline, in order

This is what "wired up 100%" means here. Each step must be done and checked on one test character before it is called done for all characters. No step is skipped and presented as done.

### Step 0 — Set up, private only
- Install Daz Studio + Daz Install Manager / DazCentral on a desktop computer (Daz Studio is not a phone tool).
- Install Blender (newest) + Diffeomorphic from the Blender extensions system.
- Create a private local folder only, for example `local/daz/`:
  - `local/daz/tools/` — bridge settings, Diffeomorphic settings, export presets. No model files here.
  - `local/daz/profiles/<character>.json` — the shared physics / shape profile for that character.
  - `local/daz/tests/` — test logs, triangle counts, texture sizes, pass / fail notes.
- Add a `.gitignore` rule before any Daz work lands near a repo: Daz model files, textures, morphs, .duf / .dsf, .blend files containing Daz content, and FBX / GLB exports of Daz content are never committed to a public repo.
- Record for every character: generation (G8 / G8.1 / G9), base, morph packs used, outfit, hair, and licence status for each product. If a product has no interactive licence and the game will ever be distributed, that character is **not** cleared for distribution — it stays a private test character.

### Step 1 — Base character (Daz Studio)
- Load Genesis 8 / 8.1 Female (default lane) or Genesis 9 (second lane). Do not mix.
- Shape the body with sliders only at this stage. Save the shape as a named preset in Daz, and write the slider values into `local/daz/profiles/<character>.json` so the same shape can be rebuilt.
- Keep the base bare-body shape separate from outfit shapes. Physics work needs the bare base first, outfits second.

### Step 2 — Face (Daz Studio)
- Shape the face with Genesis face sliders. Note which sliders are standard face units and which are custom vendor sliders — custom sliders need extra import steps in Diffeomorphic (load missing morphs when importing a pose / action).
- Map the face to the project's shared face language: the 52 standard face sliders, plus the project's own wild-expression keys, in a per-character face map file. One face map per character, same numbers in Blender, Unreal and web.

### Step 3 — Clothes + hair (Daz Studio, then Marvelous Designer if needed)
- Dress the character in Daz and test auto-fit on the actual shaped body, not the default body.
- For moving clothes: use dForce in Daz for a first drape test, or Marvelous Designer for a pattern-built outfit. Bake the result — do not ship a live dForce simulation as a game asset.
- Hair: pick polygon hair for the game lane, strand hair for render-only tests. Record which one is used per character.

### Step 4 — Rig + shape transfer to Blender (Diffeomorphic)
- Save the Daz scene (.duf), export to Blender with Diffeomorphic, and import in Blender.
- Check: bones in the right places, body sliders arrive as shape keys, face sliders arrive, joint fixes behave when the limbs bend, and materials look correct in Blender (Genesis 9 PBR Skin will need material rebuilding — budget for that).
- Convert to Rigify or MHX only if the project needs that rig. Note: swapping the rig can break shape-key drivers, so test face + body sliders again after any rig swap.
- This is also where the universal skeleton map plugs in: write a small bone map for this character — "Daz bone X = standard job Y" — and reuse it for every animation on this character.

### Step 5 — Physics in Blender (jiggle + softbody, one system per chain)
- Add jiggle chains with named chains only (the project's chain names), one physics system per chain, never stacked systems on the same chain.
- Softbody, if used, runs on a low-triangle proxy cage that drives the high-detail skin, with a volume target so the body squashes and comes back instead of collapsing.
- Collision uses simple spheres / capsules on bones for body parts and props. Never use the render mesh for collision.
- Bake the physics to keyframes before export. The game and the web lab play baked keys plus live jiggle numbers from the shared profile — they do not re-run Daz's cloth system.

### Step 6 — Lighter phone version (Decimator + Blender + Unreal LODs)
- In Daz, use Decimator (separate licence) or, in Blender, use decimate / retopology on a copy.
- Target for the phone lab, from the project's existing phone rules: hero character 50,000 triangles or less, 1K textures (512–1K for small parts), and LOD steps (for example 100% / 50% / 25% of the game mesh).
- Keep the full-detail version for desktop / Unreal, and the light version for phone / web. Record both triangle counts and texture sizes in the test log.

### Step 7 — Export to Unreal (Daz to Unreal Bridge, or Blender FBX)
- Preferred Unreal path A: Daz to Unreal Bridge, straight from Daz, then check rotation, twist bones and retarget in Unreal.
- Preferred Unreal path B: Blender FBX after Step 5, with the same skeleton and the same shared profile numbers.
- Do not use both paths for the same character and mix the numbers. Pick one path per character and record it.
- In Unreal, use the IK Retargeter to map the character to the Manny / Quinn mannequin skeleton for shared animations, and use Unreal Chaos for cloth / softbody in-game, with the same pressure / volume targets as Blender.

### Step 8 — Export to web / phone (GLB)
- Export GLB from Blender, with baked animation, LODs, 1K textures, and the shared profile JSON alongside it.
- Test in the phone lab: tap, rotate / orbit, pinch, walk / jump / bounce, and the same face sliders as Blender / Unreal.

### Step 9 — Measured tests, not guesses
For each character, log: triangle count, texture size, rig bone count, face sliders that move, jiggle frequency / damping / settle time, squash / volume loss, and contact / no-clipping pass or fail.
A character is not "wired up" until it passes on a real test in Blender, Unreal and the phone lab, with the log saved. Suggested physics patches stay unapplied until the user confirms them in a preview.

## What to wire first (recommended order)

1. Daz Studio + Genesis 8 / 8.1 Starter Essentials (free starting point, biggest library).
2. Diffeomorphic (free Blender bridge — the main Blender path).
3. MPFB (free, game-safe base — the safe lane when Daz licensing blocks a distributed build).
4. Daz to Unreal Bridge (check the official free / paid status first, do not pay on a stale listing).
5. ActionForge (free animation / retarget test on one character).
6. GoE Blender base (paid — only after the free lanes are tested, and only with the exact licence tier checked).
7. Marvelous Designer (paid subscription — only when an outfit needs pattern-built cloth).
8. Genesis 9 lane (second lane, after G8 is working — do not start here if the goal is the fastest working character).
9. dForce + Decimator (dForce test in Studio; Decimator only after its price is verified).
10. Full pipeline test on one original character, end to end, with a test log, before rolling out to the next character.

## What this report does NOT do

- It does not download, buy or install any Daz content. That step needs a desktop computer with Daz Studio, a Daz account, and a per-product licence check.
- It does not claim any tool is wired up, tested, or working in Unreal / Blender / phone yet. Those are the next steps, with test logs.
- It does not use mirror / bundle sites found in search. Only official Daz, Fab, Superhive, Marvelous Designer and Open3DLab sources are used for prices and licences above. A bundle site listing Daz content in bulk was seen in search and is deliberately not used or linked here.
- It does not build a likeness of a named real person, and it does not assume approval for one.

## Sources used (official / primary where possible)

- Daz Studio 4 Pro: https://www.daz3d.com/daz-studio-4-pro
- Genesis 8 Starter Essentials: https://www.daz3d.com/genesis-8-starter-essentials
- Genesis 9 Starter Essentials: https://www.daz3d.com/genesis-9-starter-essentials
- Daz Bridges: https://www.daz3d.com/daz-bridges/
- Daz to Blender Bridge announcement: https://www.daz3d.com/forums/discussion/comment/5859146/
- Daz to Unreal Bridge (Fab listing, price conflict noted): https://www.fab.com/listings/bb96540f-475e-4387-b609-a8aa74d95e3e
- Daz interactive licence discussion (forum, re-check official page before distribution): https://www.daz3d.com/forums/discussion/561356/question-about-licenses
- Diffeomorphic via Open3DLab extensions: https://open3dlab.com/extensions/
- Decimator for Daz Studio: https://www.daz3d.com/decimator-for-daz-studio
- MPFB: https://3dxdev.com/tools/mpfb/
- GoE Realistic Male base (ARKit 52): https://superhivemarket.com/products/realistic-male-character-creator-base-rigged-140-blendshapes--arkit-52--add-on?search_id=50479497
- GoE bundle docs: https://superhivemarket.com/products/realistic-male--female-character-creator-bundle--rigged--280-blendshapes--arkit-52--blender-add-on/docs
- Marvelous Designer guide / pricing: https://www.marvelousdesigner.com/explore/guide/top-3d-cloth-simulation-garment-modeling-software-2026
- ActionForge: https://actionforge.app

---
*Research only, 2026-11-02. Prices and licence terms change — re-check the exact product page before buying, downloading, or distributing anything.*
