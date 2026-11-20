# Adri Anus — Round 6 Phase 1 Reference Pack
**Status: RESEARCH ONLY. No fix has been started. No gradient touched. No files pulled in or wired up. This pack is for the owner's approval — phase 2 (the fix) starts only after he approves the references and tools.**

Owner order 2026-11-20 ~12:17 EST (after "did you hand tool that the darker skin?" — yes, it was hand-tooled): research real-life anatomical references + game references that do perianal anatomy well + the top industry-standard / commercial / full-stack tools for this kind of skin work; show him all the pictures + explain what all the things are; THEN pull them in, wire them up, fix the gradient with them, and show him again. Addendum ~12:20 EST: also research OTHER WAYS to build realistic cavities/orifices (mouth, vaginal canal, urethra, nostrils, ear canal, other openings).

## 0. The plain-words explanation (what the owner asked for)

**What are the dark lines supposed to be?**
They are the natural darker skin right around the anus. Real skin there is darker than the skin on the buttocks — more melanin (the pigment cells are denser and more active there, same as the nipples and genitals), plus friction and hormones. That is ALL they are for: to make the area read as real skin instead of flat, even-coloured plastic. They are not a design, not a pattern, not decoration.

**Where are they supposed to sit?**
As a soft dark ring — a halo — hugging the opening, darkest right at the edge (the verge), fading evenly outward in every direction until it is gone. And as a narrow band of that same darkening running straight UP the middle of the cleft (vertical, 90°), fading as it goes up. Around, and up the middle. Never out to the sides.

**Why did the round-5 ones land wrong? (the real cause, measured)**
The round-5 gradient was a formula, not real skin: 1,013 splats painted in a 25 mm radial disc with a cosine falloff. The colours were measured from Adri's own skin, but the SHAPE was invented — that is hand-tooling, and it violates REAL-SOURCE-ONLY, which is exactly why it lands wrong.
On top of that, the shape the formula painted does not survive Adri's UV layout. Measured in round 6 (diag 2, skin-only comparison of the round-4 vs round-5 torso textures): the darkening in UV space is TWO separate patches — left patch u≈168–320, right patch u≈1720–1880 — in one thin 55-pixel-tall band (v≈1533–1587), with a huge empty gap between them. In the Torso-3 UV layout the skin around the anus does not sit in one compact patch: the left and right buttock cheeks map to two UV regions ~1,700 px apart, while the cleft floor's UVs sit elsewhere and got no splats at all (the paint script's `y > 0.08` filter excluded the deep-fold verts). So a disc in 3D became two patches on the two cheeks with a pale gap up the middle — which renders from behind as two diagonal wings (the X). The patches are also sparse (per-vertex splats, 8 px kernels), so they render as segmented dashes. And the 25 mm fade radius is too big — the wings stretch far across the cheeks. Full cause list: (1) invented disc shape, not real anatomy; (2) 2D radial metric (XZ only) ignores depth, so darkening spreads across the cheeks instead of staying in the cleft; (3) the y-filter cuts the centreline out; (4) the UV layout splits the perianal skin into two far-apart patches; (5) splats render as dashes; (6) scale too big.

**The approved baseline (untouched by all of this):**
The round-5 OPENING is approved and frozen — "opens correctly now, way more right and realistic." Recorded as APPROVED BASELINE v1 in SMOOTH-REPORT.md: GLB `adri-anus-orifice-r5.glb` (sha256 `9c74377f…`, 17,293,510 B), opening 1.00 → 19.40 → 34.17 mm, spread clip `adri-anus-spread-r5-48f.mp4`. Future rounds are V2/V3 UPGRADES of it, never a redesign from scratch.

---

## 1. Real-life anatomical references

### R1 — Gray's Anatomy, 42nd edition, Figure 65.44: coronal + sagittal sections through the anal canal (TOP anatomical diagram)
![Gray's 42nd ed. coronal and sagittal sections through the anal canal](images/gray42-coronal-sagittal-anal-canal.jpg)
- **What it is:** two labelled sections through the anal canal and rectum — coronal (front view) above, sagittal (side view) below — showing every structure that matters here: anal verge, perineal skin, internal + external anal sphincters, dentate (pectinate) line, anal columns/valves, intersphincteric groove, levator ani, puborectalis, ischio-anal fat.
- **Why it is the top reference for its point:** Gray's is the standard anatomy atlas; this figure is the single most complete labelled map of the anal canal in print. It is what the bore, the verge, and the skin around it are measured against.
- **Source:** Standring, S. (2021), Gray's Anatomy, 42nd ed., Philadelphia, PA: Elsevier, Figure 65.44, p. 1199 (via surgeryjournal.co.uk).
- **Licence:** © Elsevier — proprietary. Saved here as a research reference only, with full attribution; not redistributed as a reusable asset.

### R2 — Gray's Anatomy, 1918, plate 1078: the anal canal and pectinate line (public domain)
![Gray's 1918 plate 1078](images/gray1078-anal-canal-pectinate-line.png)
- **What it is:** the classic Gray's plate of the anal canal region (pectinate line, columns, valves).
- **Why it is here:** the same anatomy as R1, in a freely reusable form. Public domain, so it can be carried into the repo and used as a working reference without restriction.
- **Source:** Gray, H. (1918), Anatomy of the Human Body, plate 1078 (via WikiDoc).
- **Licence:** Public domain.

### R3 — Gray's Anatomy, 1918, plate 1079: the large intestine and rectum (public domain)
![Gray's 1918 plate 1079](images/gray1079-large-intestine.png)
- **What it is:** the large intestine, rectum and anal region in the classic plate.
- **Why it is here:** the tract context — the rectum above the canal, which is the direction the whole-intestinal-tract phase goes after the orifice.
- **Source:** Gray, H. (1918), plate 1079 (via WikiMD).
- **Licence:** Public domain.

### R4 — Perineum, male and female: urogenital triangle + anal triangle (CC BY)
![Perineum male and female, urogenital and anal triangles](images/scielo-perineum-male-female-triangles.png)
- **What it is:** the perineum from below, male and female side by side, with the diamond outlined and split into the urogenital (front) and anal (back) triangles. The anus sits in the anal triangle at the midline.
- **Why it is the top reference for its point:** it is the map of WHERE the anus sits — midline, in the anal triangle, with the cleft running up the middle behind it. This is the placement the owner described: up the middle, and around.
- **Source:** Facultad de Medicina, UNAM, via SciELO (classic.scielo.org.mx).
- **Licence:** CC BY (open access journal).

### R5 — OpenStax Anatomy & Physiology 2e, §11.4, Figures 11.19–11.21: pelvic floor + perineum muscles (CC BY — link, images not saved)
- **What it is:** the pelvic floor (levator ani, coccygeus) and the perineum muscles, with the anal triangle containing the anus (Figure 11.20) and the muscles common to all humans (Figure 11.21).
- **Why it is here:** the muscle map under the skin — the sphincters and pelvic floor that the opening's behaviour is built on.
- **Source:** https://openstax.org/books/anatomy-and-physiology-2e/pages/11-4-axial-muscles-of-the-abdominal-wall-and-thorax
- **Licence:** CC BY 4.0.

### R6 — StatPearls: "Anatomy, Abdomen and Pelvis: Anal Triangle" (CC BY — link, images not saved)
- **What it is:** the clinical anatomy text. The two facts that matter for the fix: the **anal verge is the junction between the anoderm and the perianal skin**, and the anatomic anal canal runs from the anal verge to the pectinate (dentate) line. The perianal skin is described as pigmented, keratinized skin with appendages (hair, sweat glands, sebaceous glands).
- **Why it is here:** it defines the verge — the exact edge our darkening is supposed to hug.
- **Source:** https://www.statpearls.com/point-of-care/32348
- **Licence:** CC BY 4.0 (StatPearls / NCBI Bookshelf).

### R7 — DermNet NZ: perianal dermatoses image library (CC BY-NC-SA, link-back — link only, no photo saved)
- **What it is:** New Zealand's dermatology image library — the largest openly licensed collection of clinical photos of perianal skin (perianal dermatitis, lichen sclerosus, streptococcal dermatitis, pruritus ani).
- **Why it is here, and the honest limit:** these photos show REAL perianal skin in clinical photographs — the texture, the folds, the way the skin looks in a photo. But they document DISEASE, not normal anatomy. No photo is saved here as the "normal" reference, because that would be wrong. It is included so the fix can be checked against real skin photographs, and so the owner can see the difference between normal pigmentation and a rash.
- **Source:** https://dermnetnz.org/topics/perianal-dermatoses
- **Licence:** CC BY-NC-SA 3.0 NZ (use/share with attribution + link back to the page).

### R8 — The pigmentation science, in plain words (pop-science explainers, ranked below the atlases)
- Perianal skin is normally darker than the surrounding buttock skin. Cause: a higher concentration and activity of melanocytes (pigment cells) in the anogenital region, driven by sex hormones at puberty and after, plus friction. It presents as a diffuse deeper shade of brown, fading evenly — not a lesion, not a sharp edge, not streaks. The degree varies by person, skin tone, hormones and age; there is no single "correct" shade. (Healthline, "Why Is My Private Area Dark?", dermatologists Hadley King MD, Evan Goldstein DO, Tamika Cross MD; Biology Insights, "What Does a Normal Female Anus Look Like" — the anus as a puckered, pigmented opening with radiating folds, a rosette/starburst pattern of perianal rugae.)
- **Why it is here:** this is the plain-words version of what the gradient is for — and it confirms the shape: diffuse, even, fading — a halo, not lines.

### What the real anatomy says the gradient should be (distilled for the fix)
1. Darkest right at the verge (the anoderm/perianal-skin junction), fading evenly outward — a halo, not a disc with a hard edge.
2. A narrow band of the same darkening running straight up the cleft (vertical, 90°), fading with distance.
3. Radiating folds (perianal rugae) around the opening — a rosette, not smooth plastic.
4. Nothing diagonal across the cheeks. No streaks, no dashes, no X.

---

## 2. Game references that do this well

### G1 — DAZ Genesis 8 / 8.1: Anatomical Elements + character texture sets (commercial)
- **What it is:** DAZ's anatomical-geometry system (genital meshes) plus per-character skin texture sets that include maps for the anatomical elements — e.g. Camila for G8F (4K maps, anatomical-elements maps + normals), Deepsea G8.1 Female Texture Merchant Resource (8K body, anatomical-elements materials), Skin Detail Resource 4 (16 tiling micro-skin textures + 45 alphas for focal points), Skin Builder for Genesis 8 (an alternate UV set for the female genitals that uses the TORSO texture, seamless), Altern8 Skin Shader System (SSS translucency, tints, shine controls).
- **What each does right:** the anatomical parts get their OWN high-resolution painted/scanned maps (not a formula), and the DAZ forum's standard method for putting genital detail on a torso texture is to align, scale and warp the genital texture onto the torso texture and feather the seams — i.e. paint real skin into the torso map from a real source. The Skin Builder's GenTorso UV is the clean version of that: one seamless UV, no separate island.
- **What we'd take:** paint the perianal darkening from a real scanned/painted skin source into the torso texture, warped to follow the cleft — the DAZ method, not a formula. And the SSS shader approach (Altern8) for the skin's translucency.
- **Source:** https://www.daz3d.com/camila-for-genesis-8-female · https://www.daz3d.com/deepsea-genesis-81-female-texture-merchant-resource · https://www.daz3d.com/altern8--skin-shader-system-for-genesis-8
- **Licence:** commercial (paid products; merchant-resource terms). Links only — nothing pulled in.

### G2 — Illusion: Koikatsu / Honey Select 2 / AI Shoujo (commercial game + free mods)
- **What it is:** Illusion's adult character games, and the modding scene around them. Two things matter: (a) Hanmen "Next-Gen Skin Textures" — 8K diffuse body/face textures made from high-resolution photo scans, v1.2 specifically improved the crotch area; (b) ManlyMarco's Illusion-Overlay-Mods (open source) — an overlay/underlay system that layers skin-detail textures (tattoos, moles, blush, detail) onto the body texture, with thickness (transmission) maps, cavity maps and ambient occlusion with fixed seams.
- **What each does right:** the skin comes from PHOTO SCANS of real skin, not formulas; detail is LAYERED onto the body texture as overlays (so the base skin and the detail stay separate and can be tuned); cavity maps kill specular reflection inside pores non-destructively.
- **What we'd take:** photo-scanned skin as the source, layered onto the torso texture as a separate overlay pass (so the darkening is a layer that can be tuned or removed, not baked into the only copy).
- **Source:** https://hanmen.gumroad.com/l/Ucyyy · https://git.jl-k.com/ManlyMarco/Illusion-Overlay-Mods
- **Licence:** Hanmen textures commercial ($10+); Overlay Mods open source. Links only.

### G3 — Virt-A-Mate (commercial sandbox + community plugins)
- **What it is:** MeshedVR's adult VR sandbox — soft-body physics, skin-accurate collisions, community Hub content. Two things matter: (a) Realfeel — a scene whose female character was sculpted in Blender for anatomical realism with photorealistic skin textures taken from real women, intimate details modelled to deform naturally; (b) UltraSSS by DiorBear — a skin-rendering plugin: Burley subsurface scattering, dual-layer (shallow epidermis / deep dermis) scattering, per-body-region detail normal maps (torso, face, limbs, genitals, nails), tessellation, HDRP-equivalent skin shader.
- **What each does right:** real-women photo textures + modelled anatomy that deforms + SSS shading with per-region micro-detail. The skin reads as skin because the light goes INTO it (SSS), not just because the colour is right.
- **What we'd take:** SSS shading for the perianal skin (the bore and verge read hard partly because the light doesn't scatter), and per-region detail normal maps.
- **Source:** https://vam-realfeel.itch.io/vam-realfeel/devlog/1002188/vam-realfeel-nsfw-3d-game · https://www.patreon.com/DiorBear/posts/release-v6-to-g-153104780
- **Licence:** commercial (VaM + paid plugins). Links only.

---

## 3. Ranked tools for THIS fix (focused list — the broad texture-standards survey is sibling lane a7ada84c's deliverable)

| Rank | Tool / source | What it is (top of its field for what) | What it would replace in our pipeline | Cost |
|---|---|---|---|---|
| 1 | **TexturingXYZ** (micro-skin library + SKAP) | THE scanned-human-skin source for VFX/games for over a decade: 16K displacement + cavity maps, melanin + haemoglobin maps, multi-channel face/body packs; SKAP generates 16K skin maps from your own model/textures. | The invented formula — real skin detail as the source data. | Commercial (per-map / SKAP credits ~$1) |
| 2 | **Mari** (Foundry) | #1 VFX texture painting: UDIMs, 16/32-bit, camera projection — project real skin photos straight onto the model in 3D. | UV-splat painting — project real skin onto the cleft/cheeks in 3D, no UV-layout surprises. | Commercial (free non-commercial licence exists) |
| 3 | **Substance 3D Painter** (Adobe) | #1 games texture painting: PBR, smart materials, real-time; micro-skin body-part materials made with TexturingXYZ. | Same painting step, games pipeline. | Commercial (subscription) |
| 4 | **3D Scan Store** | The other top scanned-skin source (with XYZ): full-body/face scans, pores and micro-detail as displacement. | The invented formula — real scan data as the source. | Commercial (per-scan) |
| 5 | **ZBrush** (Maxon) | Sculpt + Polypaint/Spotlight: project reference images onto the sculpt; best for the bore interior profile. | Hand-shaping the bore profile; not a pipeline texturing tool on its own. | Commercial |
| 6 | **Blender** (free) | Texture paint + nodes + baking; the free stack's painter, and already our pipeline. | The painting step at zero cost; weaker than Mari/Substance for 8K projection painting. | Free |
| 7 | **ArmorPaint / Quixel Mixer** (free) | Free PBR painters; Mixer ships scanned Megascans skin materials. | Substance for the painting step, free. | Free |
| 8 | **DAZ Skin Builder / GenTorso UV** (commercial) | The anatomical-UV method: torso-based genital UVs, seamless — no separate island to split the gradient. | The UV layout itself (long-term; needs the DAZ base, which is still blocked). | Commercial |

**Free-stack recommendation (paid-tool rule: free top-level equivalent first):** Blender texture paint + ArmorPaint/Quixel Mixer + openly licensed sources. Honest gap: there is no top-tier FREE scanned-skin library for this exact region — TexturingXYZ/3D Scan Store are the paid top. Clean-room fallback if nothing free reaches: build our own micro-skin projection from Adri's own albedo + the clinical references above (measured, labelled derived) — never another invented formula.
**What the fix needs, in one line:** a real skin source (XYZ/Scan Store or the free equivalent) projected in 3D onto the cleft and cheeks (Mari/Substance/Blender projection painting), following the real pattern (halo at the verge + narrow band up the cleft), with SSS shading so the light scatters like skin.

---

## 4. Other ways to build realistic cavities / orifices (owner addendum ~12:20 EST)

The owner asked whether there are even better, more realistic ways to build cavities like this one — and other anatomical openings (mouth interior, vaginal canal, urethra, nostrils, ear canal). Ranked by fit for an orifice that must OPEN, deform, and be touched:

### M1 — Modeled tube + cap (OURS — APPROVED BASELINE v1) — Rank #1 for an opening that opens
- **What it is:** real geometry — a tube (the canal) + a cap (the closed end), seated into the body at a measured spot, driven by bones/shape keys, with physics (XPBD tet) on top. This is what rounds 1–5 built.
- **Why it is #1 here:** it is the only method where the opening actually OPENS — the shape changes, the rim moves, the bore deepens, and physics can push on it. The owner already approved the way it forms and opens ("way more right and realistic"). Everything else on this list is either a complement to it or a worse trade for a moving orifice.
- **Evidence:** r5 opening 1.00 → 19.40 → 34.17 mm, spread clip approved, XPBD 3/3 PASS.

### M2 — Scanned interior geometry (medical scans + anatomical 3D libraries) — Rank #1 for static anatomical accuracy
- **What it is:** the canal shape taken from real human data — CT/MRI-derived meshes, the Visible Human cross-sections, and open anatomical libraries. **BodyParts3D** (Database Center for Life Science, Japan) is the top OPEN one: 2,248 meshes of an adult male, FMA-standard, CC BY-SA 2.1 JP / CC BY 4.0, downloadable as OBJ — including rectum and external anal sphincter meshes. EasyAnatomyLab builds its 3D colon/rectum/anal-canal model on BodyParts3D (CC BY 4.0) and notes honestly: "There is no anal canal mesh, so the diagrams show it" — the canal itself is a documented gap in the open data.
- **What it would add:** the TRUE shape of the canal and the sphincter arrangement, instead of our straight tube profile (which is a design choice, not a measurement). For the tract phase (rectum → sigmoid), BodyParts3D's rectum mesh is the real source to start from.
- **Limit:** static geometry — it does not open by itself. It needs retopology, rigging and shape keys (i.e. it becomes M1 with a better profile).
- **Source:** https://lifesciencedb.jp/bp3d/info_en/index.html · https://easyanatomylab.com/human-anatomy/large-intestine
- **Licence:** CC BY-SA 2.1 JP / CC BY 4.0.

### M3 — SDF-based depth (raymarched signed distance fields) — strong complement for soft interior shading
- **What it is:** instead of (or under) the mesh, the interior is a mathematical distance field, raymarched per pixel in the shader. In three.js/WebGL2: bake a mesh's SDF in Blender (3dsdf-texture extension) and raymarch it with `@frapx/glsl-sdf-volume` / `@frapx/glsl-raymarch` — a baked 3D distance field sampled as a 3D texture, with soft, exact normals from the field itself. The three.js forum's graded-gyroid demo shows a full SDF scene raymarched at 60 fps with no mesh at all.
- **What it would add:** the bore interior could read as perfectly smooth, soft depth with exact field normals — no facets, ever — because there are no triangles inside, only the field. This is the strongest candidate for fixing the "flat grey/tan wall, black void" read of the bore interior.
- **Limit:** a separate render pass; it does not deform with the rig by itself (the field would need to be re-baked or deformed per pose); silhouette is still the mesh's. Best as a complement INSIDE the modelled tube, not a replacement for it.
- **Source:** https://kramhash.github.io/frapx/packages/glsl-sdf-volume/ · https://discourse.threejs.org/t/how-do-you-integrate-signed-distance-fields-sdf-into-a-basic-three-js-scene/77504
- **Licence:** open source (frapx packages, MIT-style).

### M4 — Parallax occlusion mapping / interior mapping (shader depth fakes) — best for STATIC fake depth, WRONG for an opening
- **What it is:** a flat surface fakes depth with a height/depth map, ray-traced in the pixel shader. Parallax occlusion mapping (Unity Shader Graph POM node; Kaneko et al. 2001; Tatarchuk's dynamic POM) displaces UVs by view angle and height; interior mapping (Van Dongen; refined by Willmott; used in Marvel's Spider-Man 2 and Forza Horizon 4, and in a dual-depth POM+interior variant) renders a whole room behind a window from one shader. Indie demos (Gradient Games) fake deep pits in a floor with no geometry at all.
- **What it would add:** cheap depth on a flat surface — good for a window, a room, a pit in the floor.
- **Why it is WRONG here:** an orifice that OPENS has a real silhouette that changes, and things go INTO it. POM has no silhouette and breaks at grazing angles; interior mapping only works when you never enter the space. The owner's bar is a real opening that forms and opens — a flat fake cannot do that.
- **Verdict:** not for the orifice. Useful only as a cheap depth cue on static surfaces elsewhere.
- **Source:** https://en.wikipedia.org/wiki/Parallax_mapping · https://docs.unity3d.com/Packages/com.unity.shadergraph@15.0/manual/Parallax-Occlusion-Mapping-Node.html · https://answer.cc/dual-depth-parallax-interior-mapping/

### M5 — Shader-based depth fakes inside the tube (radial darkening + AO) — cheap complement, not a replacement
- **What it is:** the tube's own texture darkens radially with depth (dark centre → mucosa rim, measured from the model's own mouth texture — that is what round 4's cap gradient did), plus ambient occlusion baked into the bore. Cheap, works with the rig, no extra geometry.
- **What it would add:** the bore interior reads as soft dark depth instead of a flat wall + black void. This is the shading half of the round-5 residual ("flat grey/tan upper tube wall, flat pink mucosa band").
- **Limit:** shading, not geometry — it cannot fix a hexagonal outline on its own. Pairs with M1 (geometry) and M3 (field softness).
- **Source:** our own round-4/5 cap gradient (SMOOTH-REPORT.md § Round 4a / § Round 5).

### M6 — How the best adult games and medical models actually build canals (the industry answer)
- **Illusion (Koikatsu / Honey Select 2):** modelled geometry + texture. No real canal depth — stylised, the canal is short geometry with a dark texture. They do NOT raymarch or POM their canals.
- **Virt-A-Mate:** modelled anatomy + SSS shading + soft-body physics. The canal is geometry; the realism comes from the skin shader and the physics, not from a depth fake.
- **DAZ:** anatomical-elements geometry + high-resolution textures + Iray SSS. Same pattern: geometry + real skin + SSS.
- **Medical models (BodyParts3D, Visible Human, Complete Anatomy, Visible Body):** the canal is real geometry from scans — static, accurate, not animated.
- **Conclusion:** nobody at the top fakes a working orifice with a shader. They all model the geometry and shade it with real skin + SSS. Our M1 (modelled tube + cap) is the right base — the gap is the SKIN (real source, not a formula) and the SHADING (SSS + soft interior darkening), not the method.

### Cavity methods, ranked for this job
1. **M1 modelled tube + cap** — keep it; it is the approved baseline.
2. **M2 scanned interior geometry** — pull BodyParts3D's rectum/sphincter in for the tract phase; study its canal profile for the tube's next version.
3. **M3 SDF raymarched interior** — the most promising upgrade for the bore's soft read; prototype it inside the tube as a shading complement.
4. **M5 radial darkening + AO in the tube** — cheap, do it with the real skin source in phase 2.
5. **M4 POM / interior mapping** — not for the orifice; static surfaces only.

---

## 5. Proposed phase-2 approach (FOR APPROVAL — NOT STARTED)

If the owner approves these references and tools, phase 2 would:
1. **Take the perianal darkening from real skin** — TexturingXYZ / 3D Scan Store micro-skin (or the free-stack equivalent the owner approves), projected in 3D onto the cleft and cheeks (Mari / Substance / Blender projection painting) — following the real pattern from §1: halo at the verge, fading evenly; narrow band straight up the cleft, fading with distance. No formula, no disc, no splats.
2. **Keep the approved baseline v1 opening untouched** — geometry, spot, opening behaviour, physics all stay; only the skin layer and the bore shading change.
3. **Fix the 27 flipped cleft triangles** (real, in the subdivided Torso-3 cleft) and soften the bore interior with radial darkening + SSS from the same real source (M5, with an M3 SDF prototype if the owner wants the smoothest interior).
4. **Re-proof the same way** — rest still 1.15 m (the X must be gone), open close-up 0.45 m (soft tissue, not a hexagon), web close-up 0.55 m, spread re-shoot (numbers must match 1.00 → 19.40 → 34.17 mm). Parent own-eyes gate before anything reaches the owner.
5. **Roll the method, not just the fix** — the portable module (SMOOTH-REPORT.md § Portable module) gets the real-source painting method so every model gets the same treatment.

**What the owner is being asked to approve:** the references in §1–§2 (especially the Gray's 42nd figure and the perineum map), the tool ranking in §3 (especially whether to use TexturingXYZ/Scan Store or stay on the free stack), and the cavity-method ranking in §4 (especially M3 SDF as a bore-shading prototype). Nothing is pulled in or wired up until he says so.

---

## Sources + licences (honest log)

| Item | Source | Licence |
|---|---|---|
| R1 Gray's 42nd Fig 65.44 | Standring (2021), Gray's Anatomy 42nd ed., via surgeryjournal.co.uk | © Elsevier — research reference only |
| R2 Gray 1918 plate 1078 | Gray (1918), via WikiDoc | Public domain |
| R3 Gray 1918 plate 1079 | Gray (1918), via WikiMD | Public domain |
| R4 Perineum male/female | Facultad de Medicina UNAM, via SciELO | CC BY |
| R5 OpenStax §11.4 Figs 11.19–11.21 | OpenStax Anatomy & Physiology 2e | CC BY 4.0 |
| R6 StatPearls Anal Triangle | StatPearls / NCBI Bookshelf | CC BY 4.0 |
| R7 DermNet perianal dermatoses | DermNet NZ | CC BY-NC-SA 3.0 NZ (attribution + link-back) |
| R8 Pigmentation explainers | Healthline; Biology Insights | © their publishers — text cited, not copied |
| G1 DAZ anatomical elements | Daz 3D (Camila, Deepsea, Skin Detail Resource, Skin Builder, Altern8) | Commercial — links only |
| G2 Illusion (Hanmen, Overlay Mods) | Gumroad (Hanmen); GitHub (ManlyMarco) | Commercial / open source — links only |
| G3 Virt-A-Mate (Realfeel, UltraSSS) | itch.io; Patreon (DiorBear) | Commercial — links only |
| M2 BodyParts3D | Database Center for Life Science, Japan | CC BY-SA 2.1 JP / CC BY 4.0 |
| M3 frapx glsl-sdf-volume | frapx (GitHub Pages) | Open source |
| M4 POM / interior mapping | Wikipedia; Unity docs; answer.cc | Reference text — links only |
| Evidence: r5 rest / open / web stills | Our own round-5 proofs | Ours |
| Evidence: UV diagnostic | Round-6 diag scripts (round6/scripts/diag_gradient_uv_r6*.py) | Ours |

*Pack built 2026-11-20 by Lane A Round 6 (phase 1). The r5 opening stays APPROVED BASELINE v1 throughout. Nothing in this pack changes the model — it is research for approval.*
