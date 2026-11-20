# Texture Standards Survey — Top Industry-Standard Systems for Painting & Texturing Realistic Human Bodies, Organs & Soft Tissues

**Date:** 2026-11-20
**Lane:** texture-standards survey (owner order 2026-11-20 ~12:19 EST)
**Purpose:** Research only. Rank the top systems in the field, top of the field first, so the owner can approve references and tools before any fix work. Nothing here is wired into the game — the fix work stays with the round-6 lane after owner approval.
**Rule applied throughout:** for every item — what it is, what it does best, WHY it is top of its field, free vs paid, and the FREE top-level equivalent if it is paid. No purchase list. Licence is logged honestly next to each item; licence never gates pulling it in.

## How to read the rankings

- **#1 in a section = the reference is the floor.** MEETS = industry standard reached. ABOVE = better than the top. BELOW = fix before delivery.
- **The one-sentence version of the whole survey:** real skin reads as real because of three things together — (1) real scanned detail (pores, wrinkles, blemishes at every scale), (2) light that scatters *inside* the tissue instead of bouncing off the surface (subsurface scattering, in layers, varying across the face — ears and nostrils transmit far more light than a forehead), and (3) two specular layers (one broad soft sheen for moisture, one tight for oil). One flat colour + one clean specular layer + uniform scattering = plastic/wax, every time. (Source: Marco Mori hyperreal portrait studies — Houdini/ZBrush/Redshift workflow.)
- **The anti-plastic checklist** (applies to every model we ship): scanned or measured detail at pore scale; SSS that varies by body region; two specular layers; breakup at every scale (pores, fine wrinkles, uneven colour, small blemishes, asymmetry between left and right).

## Baseline this survey protects

The Adri anus opening from round 5 is the **approved baseline v1** (owner verdict 2026-11-20 ~12:20 EST — "really realistic in the way it forms and opens"). GLB sha256 `9c74377fe27a995122d85958d9177f16871f8913342833c319cc995df7c0b2c0` (17,293,510 B), opening 1.00 → 19.40 → 34.17 mm, clip `adri-anus-spread-r5-48f.mp4`. Future rounds are V2/V3 **upgrades of this baseline, never a redesign from scratch**. The opening behaviour is approved and must not be touched; what this survey fixes is the *surface* — the texture, gradient and shading around it.

---

## (a) Texture-painting tools — ranked by what the top film/game studios actually use for human skin

### #1 — Substance 3D Painter (Adobe) — the game-industry standard
- **What it is:** Layer-based PBR texture painting directly on the 3D model. Smart materials and smart masks (procedural wear, dirt, edge masks driven by curvature/AO/normal), UDIM support, export presets for Unity/Unreal.
- **What it does best:** the fastest path from a bare model to a finished, game-ready PBR skin set. The layer stack (base colour + roughness + normal + height, each with its own masks) is how every shipped game's skin is built.
- **Why it is top:** it *is* the pipeline. Studios hire for it; asset stores ship in it; Unreal/Unity import its exports natively. For human skin specifically, the workflow is: scanned albedo base → vein/mottle/freckle layers as masked fills → roughness variation (T-zone oilier than cheeks) → micro-normal from a scan library.
- **Free vs paid:** PAID — $24.99/mo Texturing plan or $249.88/yr prepaid; Steam Painter 2026 $199.99 one-time; 30-day trial.
- **Free top-level equivalent:** **ArmorPaint** (open source, zlib licence; free to compile from source, ~$19 for pre-compiled binaries) — the closest open-source match: layer-based PBR painting, node materials, UDIM, PBR export. Smaller material/generator library than Painter; compose with **Material Maker** (MIT, procedural materials) + **Blender texture paint** for the bake/export side. Gap vs Painter: smart-material library depth and studio interchange — closed by using scanned base maps (TexturingXYZ / 3D Scan Store free samples) instead of procedural smart materials.
- **Reference image:** `images/01-substance-painter-skin.png` — Painter viewport, aged male bust, layer stack visible incl. `veines_mains`, `veines_visage`, `blackhead`, `Freckles`, `sunbrownspots`. Source: The Rookies entry by Thomas Antipoff. Licence: artist portfolio image, © the artist — shown as reference only.

### #2 — Mari (Foundry) — the film-industry standard
- **What it is:** High-end 3D paint for hero film assets. Built at Weta for *King Kong* / *Avatar*. Up to 32K textures, hundreds of UDIMs, PTEX (paint without UVs), projection painting from photos.
- **What it does best:** hero close-up skin at film resolution — the face that fills a cinema screen. Projection-painting real photography straight onto the model is Mari's signature move, and it is exactly the method our own paint work should copy (our Honeybebou source-extracted paint, PR #270, is Mari-style projection in miniature).
- **Why it is top:** every major VFX house uses it (Digital Domain, DNEG, Framestore, ILM). When a film face has to hold up at 4K, it was painted in Mari.
- **Free vs paid:** PAID — $86/mo or $689/yr; free non-commercial edition exists (watermarked / non-commercial licence — log it honestly if ever used).
- **Free top-level equivalent:** **Blender texture paint + projection** (free, GPL) for the painting itself, plus **ArmorPaint** for layers. No free tool matches Mari's 32K/UDIM scale — but our models ship at 2K–4K, where Blender + ArmorPaint reach the same visible result.
- **Reference image:** `images/09-mari-5-hero.png` — Mari 5.0 hero asset (dinosaur head, open mouth, tongue visible — a cavity rendered in a paint tool). Source: Elephorm. Licence: Foundry promotional image, © Foundry — reference only.

### #3 — ZBrush polypaint (Maxon) — the sculptor's paint
- **What it is:** Paint colour per-vertex (per-poly) directly on the sculpt, no UVs needed. Skin workflow taught everywhere: red base → veins → skin layers, to simulate translucent skin.
- **What it does best:** colour that follows the sculpt — pores, wrinkles and colour variation painted *while* sculpting, so detail and colour never drift apart. The industry go-to for the sculpt + polypaint stage, usually finished in Substance/Mari.
- **Why it is top:** it is where the face is *made*. Every realistic head starts as a ZBrush sculpt with polypaint; the texture maps are derived from it.
- **Free vs paid:** PAID — ZBrush subscription (Maxon).
- **Free top-level equivalent:** **Blender sculpt + vertex paint** (free, GPL) — same per-vertex colour workflow, no UVs needed; bake to texture maps for the game. Gap: ZBrush's brush engine and community alphas — closed with free alpha libraries and Blender's own sculpt brushes.
- **Reference image:** `images/10-zbrush-polypaint.jpg` — polypaint vs flat material side-by-side (Brad Myers, ArtStation). Source: ArtStation / bradm3d.com. Licence: © the artist — reference only.

### #4 — 3DCoat / 3DCoat Textura
- **What it is:** Direct painting on curved geometry, layers + projection, handles UDIM and stacked UVs well (e.g. DAZ figures), pressure-based opacity control. Textura is the focused, cheaper texturing-only edition.
- **What it does best:** painting on difficult UV layouts (DAZ Genesis figures, stacked UVs) where Painter fights you. Good middle ground between Blender and Painter.
- **Why it is top:** the best *independent* painter — the one studios reach for when Painter/Mari don't fit the asset.
- **Free vs paid:** PAID (perpetual licence, cheaper than Painter/Mari).
- **Free top-level equivalent:** **ArmorPaint** again, or Blender texture paint. 3DCoat's edge is UV handling; Blender's UV tools + ArmorPaint cover it at our scale.

### #5 — ArmorPaint — the free top-level equivalent (see #1)
- Open source (zlib), layer-based PBR painting, node materials, UDIM, PBR export. The one to actually install for our pipeline. Free to compile; ~$19 pre-compiled.

### #6 — Quixel Mixer — FREE, but being sunset
- **What it is:** Scan-data + PBR painting with Smart Materials from Megascans.
- **What it does best:** the fastest free way to get scanned-real skin materials onto a model.
- **Why it is *not* #1:** being sunset — final offline build 2023.1 with 800+ smart materials, no future updates or bug fixes. Use it while it works; do not build a pipeline that depends on it.
- **Free vs paid:** FREE.
- **Reference:** Megascans scan library itself remains the gold standard for scanned surfaces; the *library* outlives the tool.

### #7 — Blender texture paint — free, and already in our pipeline
- Texture/vertex paint, shader nodes, Cycles baking. NOT layer-based PBR painting and manual bake setup — that is the gap vs Painter. But it is free, it is what our lanes already use, and with ArmorPaint beside it the gap closes.
- **Free vs paid:** FREE (GPL).

### Also noted
- **Mudbox** (Autodesk): legacy sculpt/paint tool, largely superseded by ZBrush + Painter; not recommended for new work.
- **Material Maker** (MIT): procedural material authoring — no direct model painting, but the free source of the procedural layers (mottle, pores, veins) that feed ArmorPaint/Blender.
- **Krita / GIMP** (free): 2D complements — flat-map touch-up, palette work, never the primary paint.

---

## (b) Skin-detail libraries — what makes skin read as real skin

Real skin is not one colour. It is: pores, fine wrinkles, blemishes, freckles, colour variation (redder cheeks/nose, paler forehead), stretch marks, veins under thin skin, peach fuzz, asymmetry. Every library below sells *measured* versions of those — scanned from real people, never drawn.

### #1 — TexturingXYZ — the leading company for ultra-high skin detail
- **What it is:** 4K–16K albedo + displacement maps for photorealistic human skin. **VFace** = scanned models + 16K albedo/displacement + micro-detail maps (cavity, normal), compatible with Character Creator and MetaHuman. Multi-channel displacement split into secondary / tertiary / micro layers. **SKAP** browser platform generates 16K displacement/cavity maps from a user OBJ, $1/credit.
- **What it does best:** pore-level truth. The before/after (flat skin vs XYZ detail) is the single most convincing demo in the field — the same head goes from mannequin to person.
- **Why it is top:** used for DAZ Genesis 8.1 Victoria/Michael and across film/game hero faces; the Adobe Substance partnership (tileable body-part micro grains — arm/body/back/leg, men and women — with displacement, roughness/specular/scattering maps; hybrid `.sbsar` materials letting artists tweak pigmentation and vascularization) means XYZ detail ships inside the industry-standard tool.
- **Free vs paid:** PAID (per-pack pricing; SKAP $1/credit).
- **Free top-level equivalent:** **3D Scan Store free HD head scan** (personal use only) + **free full-body male bodybuilder scan** (10K maps) for base detail; **Ten24 free samples**; and our own measured route — derive micro-detail from the model's own albedo (what round 5 did for colour) plus procedural pore alphas from free libraries. No free source matches XYZ's 16K multi-channel set — the honest gap is resolution and channel separation, not method.
- **Reference image:** `images/02-texturingxyz-macro.jpg` — macro skin render from TexturingXYZ's own making-of (elf character; pores, vellus hair, freckle, mole, SSS). Source: texturing.xyz. Licence: © TexturingXYZ — reference only.

### #2 — 3D Scan Store / Ten24 — scanned people, animation-ready
- **What it is:** Retopologised animation-ready body scans, 6-subdivision ZBrush subtools, 16K texture maps, ecorche (muscle) models, HD head scans from a 120-camera rig. Free HD head scan (personal use only); free full-body male bodybuilder scan, 10K maps, ZTL.
- **What it does best:** a whole scanned person you can rig — body + head + textures, consistent topology.
- **Why it is top:** the 120-camera rig + retopology pipeline is the reference for scan quality; their free samples are the honest free entry point to real scanned skin.
- **Free vs paid:** PAID per-scan; free samples as above.
- **Free top-level equivalent:** the free samples themselves (head scan + bodybuilder scan) + **3D.SK free Adelle Sabelle female body scan** ($0, see below).
- **Licence restriction to log honestly:** the Ten24 **SP-6M dataset** (82,390 RAW scans of 7,420 paid individuals, 5,849,690 RAW photos, 16,384×16,384 px textures, 11 expressions each, unified topology/UVs) **cannot be used to create sexually explicit content, biometric systems, or surveillance; Ten24 does not work with governments or companies producing adult content.** Our game is adult content — the SP-6M dataset is therefore NOT a source we can pull from. The 3D Scan Store *retail scans* (individual products) do not carry that dataset restriction in their product licence, but the SP-6M dataset itself is off-limits. Logged, not gated — but the dataset is excluded on its own terms.
- **Reference image:** `images/06-scanstore-split.jpg` — raw scan mesh vs textured model, same pose (Ten24 / 3D Scan Store). Source: 3dscanstore.com. Licence: © Ten24 / 3D Scan Store — reference only.

### #3 — 3D.SK (ArtStation store)
- Clean A-pose full-body scans, diverse ethnicities/body types/ages (~$24.90+ per scan), facial scans with 36 expressions (~$72+). **Free Adelle Sabelle female body scan, $0** — the free female full-body scan in the field.
- **Free vs paid:** PAID per-scan; free sample as above.

### The skin-detail rule (from all three)
Pores alone don't do it. The stack is: **albedo colour variation** (mottle, redness maps) + **displacement at 3 scales** (secondary wrinkles, tertiary fine lines, micro pores) + **cavity/AO map** (pores and creases darken) + **roughness variation** (oily T-zone vs dry cheeks) + **SSS colour** (warm red under thin skin). Miss any layer and it reads flat — which is exactly what happened to our r5 gradient: colour only, no displacement, no cavity, no roughness change, and a shape invented by formula instead of measured from skin.

---

## (c) Scanned-human / photogrammetry sources — realistic body textures from real scanned people

### #1 — Ten24 / 3D Scan Store (see §b #2)
The largest high-resolution head-scan database in the field (SP-6M: 82,390 RAW scans, 7,420 people, 16K textures, 11 expressions each, unified topology for morphing/rig reuse/expression transfer). **Licence restriction (logged honestly, see §b #2): the SP-6M dataset cannot be used for sexually explicit content — excluded for our adult game on its own terms.** Retail scans are separate products.

### #2 — Renderpeople — 250-DSLR photogrammetry rig
- **What it is:** 4,500+ individual 3D people from a 250-camera rig; 8K textures supersampled from 16K RAW; Posed People Plus (300K meshes, 4 base colour variations, PBR maps + high-precision masks). Free sample model to download.
- **What it does best:** clothed, posed, *real* people at scale — the best source for "a person standing in a room" reference, and the masks (skin vs cloth separation) are the part our pipeline should copy.
- **Free vs paid:** PAID per-model; free sample available.
- **Free top-level equivalent:** the free sample + Humano3D free samples (below).
- **Reference image:** `images/14-renderpeople-jade.jpg` — rigged scanned person, T-pose (Renderpeople "Jade"). Source: renderpeople.com. Licence: © Renderpeople — reference only.

### #3 — AXYZ / Chaos Anima — scanned people in motion
- 3,000–4,000 scanned people + **4D humans in motion** (scanned movement, not just poses), crowd / neural-crowd system, renders in V-Ray/Corona/Vantage. Now part of Chaos (acquired). Used by HOK, Gensler (arch-viz, not games — but the 4D capture method is the one to study for moving skin).
- **Free vs paid:** PAID (commercial, per-asset / subscription).

### #4 — Humano3D — rigged scans with faces that move
- Rigged scanned people, **52 Apple ARKit blendshapes**, 101-bone skeleton, 8K PBR maps + skin/cloth masks, 4 colour variations, 4 LODs. Free sample models.
- **What it does best:** the closest off-the-shelf match to our own stack — scanned body + ARKit-52 face + masks, which is exactly the face/body system our CEILING work builds toward.
- **Free vs paid:** PAID per-model; free samples available.

### The scanned-human rule
Scanned data beats painted data at every scale — but only if the scan is *used as the base*, not as a picture to copy. Our round-5 gradient failed because the shape was invented by formula; the scanned sources above are the fix: take the darkening *shape* from a real scan (perianal darkening follows the cleft, up the middle and around — the owner's own words), not from a radial falloff.

---

## (d) Anatomical / organ texture and model sources — how medicine renders tissue so it reads as real tissue

### #1 — Anatomage Table — the most advanced real-human-based 3D anatomy system
- **What it is:** Digitized cadavers built from frozen cadaver slices, segmented and reconstructed, detail to 0.5 mm; thousands of annotated structures; real-tissue physiological simulation (cardiac motions, kinesiology, pregnancy); 1,100+ histology scans. FDA-cleared for diagnosis/clinical use; adopted by leading medical schools.
- **What it does best:** the ground truth for "what does the inside of a person actually look like, in 3D, at every layer" — including the pelvic floor and perianal region, which is our exact problem area.
- **Why it is top:** it is not an illustration — it is segmented real human tissue, reconstructed. No artist's guess anywhere in the chain.
- **Free vs paid:** PAID, institutional hardware (not a consumer purchase). No free equivalent at this fidelity.
- **Free top-level equivalent:** **Visible Human Project** (below, public domain) + **Z-Anatomy** (below, open source) — same principle (real human data, segmented), lower resolution, free.
- **Reference image:** `images/07-anatomage-table.jpg` — Anatomage Table showing full-body anatomy (UCF Health Professions). Source: healthprofessions.ucf.edu. Licence: © UCF / Anatomage — reference only.

### #2 — Visible Human Project (U.S. National Library of Medicine) — the ground-truth real-human data
- **What it is:** Male cadaver: 1,871 cryosections at 1 mm intervals, 2048×1216 px, ~15 GB. Female: 5,189 sections at 0.33 mm intervals, ~40 GB. Plus CT at 1 mm and MRI. Free download, no licence agreement required since 2019, NLM acknowledgement required.
- **What it does best:** the actual cross-sections of a real person — every tissue, every colour, at 0.33–1 mm. This is the colour and structure reference our perianal work should be measured against: real tissue is layered, veined, and uneven, never one flat pink.
- **Why it is top:** public-domain ground truth. Everything else in this section is derived from data like this or illustrated from it.
- **Free vs paid:** FREE (public domain, NLM acknowledgement required).
- **Reference image:** `images/08-visible-human-chest.png` — transverse chest section (real specimen, blue embedding medium, Kodak scale bar). Source: Visible Human Project via GitHub mirror (kohnech/visible-human-project). Licence: public domain (NLM) — acknowledgement required.
- **Reference image (anatomy plates):** `images/15-grays-colon-rectum.png` — Gray's Anatomy 1918 plate 537: blood supply to the large intestine, colon and rectum in situ, inferior mesenteric artery → sigmoid arteries → superior rectal artery. Directly relevant to the tract direction (rectum → sigmoid colon). Source: Gray's Anatomy (1918), via gastroscholar.com. Licence: public domain.

### #3 — Zygote Body — the browser anatomy atlas
- **What it is:** Browser WebGL anatomy (formerly Google Body). Lite free — complete male and female anatomy with search/layer controls. Premium $4/mo or $38/yr; Professional $98/mo or $998/yr. The open-3d-viewer code is open source.
- **What it does best:** the fastest way to *look* at layered anatomy in a browser — peel skin → muscle → organ, male and female, free.
- **Free vs paid:** FREE Lite tier; paid Premium/Professional.
- **Free top-level equivalent:** the Lite tier itself, plus **Z-Anatomy** (below).
- **Reference image:** `images/13-zygote-body.jpg` — Zygote Body browser, male + female muscular system side by side. Source: allthingsgym.com (Zygote Body screenshot). Licence: © Zygote Media Group — reference only.

### #4 — Z-Anatomy — free, open-source 3D atlas
- Built on BodyParts3D, volunteer-maintained; models downloadable for Blender. The free, open, Blender-native anatomy source — the one our lanes can actually pull into Blender today.
- **Free vs paid:** FREE (open source).

### #5 — BioDigital Human — detailed free 3D anatomy platform
- Male and female, free tier, dissectible in the browser. Good for quick layer-by-layer checks.
- **Free vs paid:** FREE tier.

### #6 — Visible Body — Human Anatomy Atlas
- Complete dissectible male/female gross anatomy, microanatomy, cross-sections, pathology models, AR dissection, 3D flashcards. $24.99 one-time (Atlas); Suite subscription. 2027 edition adds female reproductive system, testis, lymph node models.
- **Free vs paid:** PAID ($24.99 one-time).

### #7 — Medical atlases: Netter & Gray's Anatomy
- **Netter's Atlas of Human Anatomy** — the illustrator's gold standard; every plate hand-painted from dissection. Paid book/app.
- **Gray's Anatomy (1918 edition)** — public domain; all plates free. The 1918 plates (like #15 above) are the free, legal, citable anatomy reference for the tract work.
- **Free top-level equivalent:** Gray's Anatomy 1918 (public domain) — already in the pack.

### How surgical simulation / medical visualisation renders tissue
The pattern across Anatomage, Visible Human and surgical sims: **real data first, layered rendering second, no invented colour.** Tissue reads as tissue because (1) the geometry is segmented from real slices (not sculpted), (2) each tissue type gets its own colour/roughness/SSS from measured values, and (3) the layers are *separate* — skin, fat, muscle, mucosa are different materials, not one material with a painted gradient. That third point is the direct lesson for our anus work: the perianal darkening should be a *separate material zone following the anatomy*, not a painted radial gradient on the torso texture.

---

## (e) Skin / soft-tissue shading systems — subsurface scattering as the top engines do it

The shared truth across every engine below: **skin is three layers** (epidermis = tone/waterproof, dermis = connective tissue, hypodermis/subcutis = fat + blood vessels), and the shader models that with **three scattering layers of increasing radius** (shallow = pigment, mid = dermis, deep = blood tone). Plus a **primary reflection** (skin oil, ~0.1 roughness) and often a **secondary reflection** (sheen/clear-coat). Skin scatters ~1 mm at real size; IOR ~1.4.

### #1 — Arnold aiStandardSurface (Autodesk) — the film standard
- `standard_surface` SSS: light enters, scatters, exits. Subsurface weight / colour / radius / scale; **randomwalk** type (the accurate one). Skin scatters ~1 mm at real size, IOR 1.4, coat layer for skin oil ~0.1 roughness.
- **OpenPBR** is now the default shader in Maya 2027 (aiStandardSurface when the pipeline uses it) — the industry is converging on one open standard surface, which is good for us: learn OpenPBR once, it ports everywhere.
- **Free vs paid:** PAID (Arnold, subscription; included with Maya/3ds Max).
- **Free top-level equivalent:** **Blender Cycles Random Walk Skin** (below) — same random-walk method, free.

### #2 — V-Ray VRaySkinMtl (Chaos) — the arch-viz / VFX standard
- Dedicated skin material with three scattering layers — **Deep** (hypodermis), **Medium** (dermis), **Shallow** (epidermis) — each with its own colour, amount and radius. Alternative: VRayFastSSS2 (general SSS with skin preset, faster to set up). Workflow rule from the top artists: **set the Scale first** (test on ear/nose — thin areas show SSS first), then work the layers one at a time from deep to shallow, zeroing each amount to see it alone. Reallusion Character Creator Auto Setup converts its Digital Human Shader into Arnold and V-Ray graphs automatically — and its mouth-cavity note matters for us: **ambient occlusion darkens the mouth cavity, adding depth** (same principle as our anus cap darkening).
- **Free vs paid:** PAID (Chaos subscription).
- **Free top-level equivalent:** Blender Cycles Random Walk Skin + layered maps.

### #3 — Redshift Skin shader (Maxon) — the GPU standard
- Dedicated Skin shader: **Shallow / Mid / Deep Scatter** layers (same three-layer model) + **Primary Reflection** (epidermis oil/waterproof layer) + **Secondary Reflection** (oily sheen / clear-coat). Energy-conserving reflections. Current workflows use the **OpenPBR / Standard material SSS** instead of the legacy Skin shader — same convergence as Arnold. The docs' own example uses a **free 3D Scan Store head model** to show SSS in thin (ear) vs thick (head) areas.
- **The anti-plastic rule, stated best here:** SSS must **vary across the face** — ears and nostrils transmit far more light than a forehead. A single uniform scattering value is the fastest way to make a head look like wax. Two specular layers (broad moisture + tight oil) + breakup at every scale complete it. (Marco Mori hyperreal portrait studies, Houdini/ZBrush/Redshift.)
- **Free vs paid:** PAID (Maxon subscription).
- **Free top-level equivalent:** Blender Cycles Random Walk Skin.

### #4 — UE5 MetaHuman skin — the real-time standard
- Scanned data for proportions/wrinkles; skin shader with SSS + **dual-lobe specular**; texture maps control oiliness/roughness; SSS opacity/colour tuned per skin tone; ears/nose glow subtly under backlight. Textures replaceable in Substance Painter or Mari using photo scans or TexturingXYZ packs. MetaHuman Creator integrated into Unreal Engine 5.6.
- **What it does best:** the best *real-time* skin in the world — and the proof that scanned data + layered SSS + dual-lobe specular works at 60 fps, not just in offline renders. That is directly our target: our web/three.js build needs the real-time version of this, not the offline version.
- **Free vs paid:** FREE under the Unreal Engine licence.
- **Reference image:** `images/03-metahuman-creator.png` — MetaHuman Creator UI, photorealistic female head (pores, freckles, green eyes). Source: 3dvf.com. Licence: © Epic Games — reference only.

### #5 — Unity HDRP skin — the other real-time standard
- Screen-space blur SSS via **Diffusion Profile** assets: Scattering Color, Multiplier, Max Radius (in mm), IOR (~1.4 for skin). **Texturing Mode: Post-Scatter** applies albedo *after* the SSS pass — use this for scanned data/photographs that already contain blur from SSS (i.e. our scanned/measured albedo). Pre- and Post-Scatter blurs the albedo for a softer look. Dual-lobe specular (primary/secondary multipliers + lobe mix). Border Attenuation approximates SSS occlusion. Based on Burley's normalized diffusion (Disney SSS) — two parameters, volume albedo + shape.
- **Free vs paid:** FREE (Unity free tier; HDRP included).
- **Why it matters for us:** HDRP's Post-Scatter rule is the exact answer to "how do we use scanned skin without double-blurring it" — and three.js has no built-in equivalent, which is a gap our own shader work has to close (custom SSS approximation in the web build).

### #6 — Blender Cycles Random Walk Skin — the free top-level equivalent (use this)
- Free, in-engine SSS designed for skin (random-walk method, same family as Arnold's). The one our Blender proof renders should use. Pair with the three-layer map stack (§b) and it reaches the same visible result as Arnold/V-Ray/Redshift at our render scale.
- **Free vs paid:** FREE (GPL, inside Blender).

### The shading synthesis (for the round-6 fix)
Our current web/Blender skin is effectively one diffuse colour + one specular. The top systems all do: **three scattering layers + two specular lobes + per-region SSS variation + roughness maps + cavity darkening**. The cheapest high-impact upgrade for Adri's perianal region, in order: (1) per-region SSS variation (thin mucosa scatters more than cheek skin), (2) cavity/AO darkening inside the bore (already partly there via the cap — deepen it radially), (3) roughness variation (mucosa glossier than surrounding skin), (4) a separate mucosa material zone following the anatomy instead of a painted gradient. All four are free to implement in Blender/three.js — no purchase needed.

---

## (f) Game references — who does human bodies / organs / soft-tissue texturing well

### Mainstream games

#### #1 — The Last of Us Part II (Naughty Dog) — the bar for faces and skin in games
- **What it does right:** 500+ facial capture points (vs ~200 industry standard); 15× more animation data than its predecessor; Emotional Systematic Facial Animation — ~20 emotional states across 25 key characters; veins popping, eyes reddening, skin bruising *dynamically* with physical treatment. Face-model actors cried seeing themselves.
- **Why it is top:** the face is not a texture — it is a *system* (capture + blendshapes + dynamic skin response). Bruising and reddening that react to what happens to the character is the closest a game has come to living skin.
- **Reference image:** `images/04-tlou2-ellie.jpg` — Ellie close-up, freckles, scratch, dirt, cold light (GameSpot). Source: gamespot.com. Licence: © Naughty Dog / Sony — reference only.

#### #2 — Horizon Forbidden West (Guerrilla) — the bar for imperfection as realism
- **What it does right:** Aloy's skin is "frankly, real" — subtly windburned cheeks, barely-visible peach fuzz, blemishes/freckles/subtle asymmetries *embraced*, rosacea-like complexion, scars from Zero Dawn carried across games and healed over time.
- **Why it is top:** it proves the point of §b — realism comes from imperfection and history on the skin, not from smoothness. A scar that persists and heals between games is a skin *system*, not a texture.
- **Reference image:** `images/05-aloy-horizon.jpg` — Aloy face close-up, freckles, braids, tribal paint (GameRant). Source: gamerant.com. Licence: © Guerrilla / Sony — reference only.

#### #3 — Cyberpunk 2077 (CD Projekt Red) — the bar for face detail density
- **What it does right:** the most detailed character faces in a video game — pores, eyelashes, one small imperfection under the left eye, dilating pupils; numbered preset character system where skin-type settings dictate how light interacts with the face; ray tracing; genitalia options (2 sizes male, pubic hair styles — limited, but present).
- **Why it is top:** density of detail per square centimetre of face, and skin *type* as a light-interaction setting (not just a colour).
- **Reference image:** `images/11-cyberpunk-v.png` — V close-up, cybernetic facial lines, stubble, pores. Source: gamespecifications.com. Licence: © CD Projekt Red — reference only.

#### #4 — MetaHuman (Epic / UE5) — the bar for real-time digital humans
- See §e #4. The reference is the floor: scanned proportions/wrinkles + layered SSS + dual-lobe specular, at 60 fps, free under the UE licence. Every real-time human we ship should be measured against a MetaHuman head under the same light.

### Adult games

#### #1 — Virt-A-Mate / VaM (Meshed VR) — the deepest adult sandbox
- **What it is:** the deepest PC VR adult sandbox. Soft-body physics with skin-accurate collisions; detailed textures, real-time lighting.
- **What it does right:** **Realfeel scene** — Michaela, sculpted in Blender with anatomical realism; skin from high-resolution photorealistic textures taken from real women; intimate details modelled to respond naturally to movement/deformation; wetness, natural gloss, fluid reflections. The lesson: intimate anatomy is modelled as *deforming geometry with its own material* (wetness/gloss as a material property), not as a flat texture — the same lesson as our anus orifice (modelled tube + cap, not painted hole).
- **Free vs paid:** base via Patreon (paid); community Hub content free.
- **Free top-level equivalent:** the method is free (Blender sculpt + measured textures + soft-body) — the VaM base itself is paid.
- **Reference image:** `images/16-vam-render.jpeg` — VAM-style character render (clothed, neutral). Source: imagehub.cc. Licence: © the artist — reference only.

#### #2 — Koikatsu / Honey Select 2 (Illusion, studio closed January 2023)
- The deepest slider character creators in adult gaming. HS2 = more realistic look; Koikatsu = stylised cel-shaded anime. Skin overlays via **Illusion Overlay Mods** (open source, GitHub — ManlyMarco) — tattoos/skin overlays saved in character cards. HF Patch is the community standard install. Steam Koikatsu Party $59.99.
- **What it does right:** the overlay system — skin detail as *stackable, swappable layers* on top of a base body, saved with the character. That is the architecture our per-model skin packs should copy (base + overlay layers, not one baked texture).
- **Free vs paid:** PAID ($59.99 Steam); overlay mods open source / free.

---

## (g) Body cavities and orifices — how the top systems build and texture openings (owner addendum 2026-11-20 ~12:20 EST)

The owner asked: are there OTHER WAYS to get cavities like the Adri anus opening, and different types of anatomical openings, even more and better and realistic? Ranked methods below. **Our current method (modelled tube + cap, round 5 baseline) is method #1 — and the research validates it: it is the same principle medicine uses for hollow organs.**

### Method #1 — Modelled tube + cap (fully modelled interior geometry) — RANK #1, the professional standard
- **What it is:** the opening is real geometry — a tube going inward, with an interior surface, a rim, and a cap/deep end. The mouth, the vaginal canal, the anus: all built as separate modelled parts (teeth by type, gums in layers, tongue, inner cheeks; or tube + rim + cap).
- **Who does it best:** professional character art everywhere (ZBrush/Mari/Substance pipeline); **OmniFaceRig** (SIGGRAPH Asia 2026, Meta/Facebook Research, open source — github.com/facebookresearch/omnifacerig) automatically generates inner-mouth geometry (teeth, gums, tongue) + up to 155 FACS blendshapes from a static surface-only mesh, with SDF constraints to fit the inner mouth without teeth–face intersections; **CGTrader photorealistic human mouth model** (8K mouth maps, 16-bit displacement, fully modelled tongue, intricately crafted teeth, $39.90); **RedNebulaStudios human teeth/gums/tongue** ($7.50, FBX, 2 LODs, 9,164/4,468 tris, 2048 maps).
- **Why it is top:** it deforms correctly (topology supports speech/emotion/opening), it catches real light and shadow inside the cavity, and it works from every angle — no camera cheat. The mouth-interior rule from the top artists: *realistic oral anatomy separates amateur from professional work* — block out jaw/gum mass following jaw curvature, boolean/dynamesh cutouts for teeth, individual tooth types as separate subtools with variation/wear, gums sculpted in layers (Orb Cracks brush for stippled healthy-gum texture, Standard brush with alpha for the fibrous free gingival margin). **SSS is the key shader property for believable gums, tongue and interior tissue.**
- **Free vs paid:** OmniFaceRig FREE (open source); mouth models paid ($7.50–$39.90); the method itself is free (Blender sculpt).
- **Free top-level equivalent:** the method, in Blender, with OmniFaceRig for the mouth pipeline.
- **Our status:** the Adri anus orifice IS this method (modelled tube + cap, 13 ring loops, 102 radial segments, round 5). The research confirms we picked the right method — the remaining work is surface/shading, not method.
- **Reference image:** `images/12-mouth-interior.jpg` — fully modelled mouth: teeth, stippled gums, tongue, inner cheeks, wet specular (Blender Artists). Source: blenderartists.org. Licence: © the artist — reference only.

### Method #2 — Scanned interior geometry (real cavity scans) — RANK #2, the ground-truth method
- **What it is:** the inside of the cavity is captured from a real person/anatomy, not modelled.
- **Who does it best:** **intraoral scanning** (dentistry) — handheld wands project structured light/laser, sensors record the pattern, software builds a colour 3D model of the oral cavity in real time. Top systems: iTero (Align, hybrid imaging + NIRI), 3Shape TRIOS 6, Dentsply Sirona Primescan 2 (full arch under a minute), Medit i900, DEXIS IS 3800W, SHINING 3D Aoralscan 3 (~$12,999). Scans export as STL for CAD/CAM. For the pelvis: **MRI 3D reconstruction** — 120-patient study (*Medicine*, 2025) built anatomically accurate HOLLOW cavity models (uterus, vagina, bladder, rectum) via Mimics segmentation → Geomagic Wrap NURBS → SolidWorks Boolean shelling, with measured wall thicknesses (vaginal wall 3.97 ± 0.56 mm, bladder 1.52 ± 0.28 mm, rectal wall 1.38 ± 0.19 mm); University of Geneva study: in-vivo MRI-based 3D pelvic models, STL, open source, 3D-printable kit.
- **Key finding:** most existing 3D reconstructions depict pelvic organs as SOLID structures — but uterus/vagina/bladder/rectum are all HOLLOW. **The hollow cavity is the fidelity gap.** Our modelled-tube method is the game-engine version of exactly this medical result.
- **Free vs paid:** scanners are paid hardware ($13K+); the MRI pelvic models are open source / free (STL); the *method* (structured-light scan → mesh) is what photogrammetry does, and open-source scan processing (Meshroom etc.) is free.
- **Free top-level equivalent:** Geneva open-source pelvic STLs; photogrammetry for accessible cavities.

### Method #3 — SDF-based depth (signed distance functions) — RANK #3, the procedural/technical method
- **What it is:** an SDF returns the distance from any point to the nearest surface (positive outside, negative inside). Uses: (a) **sphere tracing / raymarching** — render tunnels/corridors/cavities from math alone, no mesh at all; (b) **fake AO via SDF + Jump Flood Algorithm** — O(log N) fullscreen passes, exponential falloff = soft contact shadow inside a cavity; (c) **fitting** — OmniFaceRig uses SDF constraints to fit inner-mouth geometry without intersections; (d) **collision/projection** — an SDF of the cavity drives contact (our own XPBD tongue work uses the same idea).
- **Who does it best:** the demoscene/raymarching community for pure-SDF cavities; Meta's OmniFaceRig for SDF-constrained fitting; TextMeshPro for SDF text rendering (resolution-independent edges — the same math, different use).
- **Why it is #3 not #1:** SDF depth is brilliant for *shading and fitting*, but a pure-SDF cavity doesn't deform like tissue and doesn't give you a mesh to rig. Best used *with* method #1: modelled tube for the shape, SDF for the depth darkening, AO and collision inside it.
- **Free vs paid:** FREE (math + open-source implementations).
- **Free top-level equivalent:** itself — implement in our own shader/harness code.

### Method #4 — Shader depth fakes (darkening without geometry) — RANK #4, the cheap method
- **What it is:** paint the cavity as darkness — radial gradient, AO bake, cavity map, or a dark disc — on flat geometry, with no interior mesh.
- **Who does it best:** every game that needs a nostril/ear canal at distance; Reallusion's note that **ambient occlusion darkens the mouth cavity, adding depth** is the honest version of this.
- **Why it is last:** it only works from one angle and at distance. Up close it reads as a painted hole — which is exactly the failure mode of our round-3/round-4 anus (flat dimple, "looks like flat mesh") and of the r5 gradient's diagonal streaks (a painted shape that doesn't follow the body). **This method is what we are moving AWAY from.** Keep it only as a *supplement* inside a modelled cavity (radial darkening inside the tube so depth reads as soft darkness — the round-6 soft-tissue shading idea), never as the cavity itself.

### Cavity-type notes (which method per opening)
| Opening | Best method | Notes |
|---|---|---|
| Mouth interior | #1 modelled + #3 SDF fit | OmniFaceRig is the reference pipeline; SSS is the key shader |
| Vaginal canal | #1 modelled tube + #2 MRI hollow-cavity data | Hollow, not solid; wall ~4 mm; mucosa material separate from skin |
| Urethra | #1 modelled (small tube) + #4 darkening | Tiny — darkening does most of the work at our scale |
| Nostrils | #1 modelled (short tube) + #4 AO | Short tube + strong AO; SSS varies (thin cartilage transmits light) |
| Ear canal | #1 modelled (curved tube) + #4 darkening | Curved tube; never a straight hole |
| Anus / rectum | #1 modelled tube + cap (our r5 baseline) + #2 MRI wall data (rectal wall 1.38 ± 0.19 mm) + #3 SDF for depth/AO | The tract direction: extend tube rectum → sigmoid colon (SMOOTH-REPORT § Tract scoping); Gray's plate 537 for the vascular anatomy |

---

## Ranked summary — the whole survey on one page

| Rank | Item | Section | Free? | Free equivalent |
|---|---|---|---|---|
| 1 | Substance 3D Painter | (a) tools | Paid | ArmorPaint |
| 2 | Mari | (a) tools | Paid | Blender paint + ArmorPaint |
| 3 | ZBrush polypaint | (a) tools | Paid | Blender sculpt + vertex paint |
| 4 | TexturingXYZ | (b) skin detail | Paid | 3D Scan Store free samples |
| 5 | 3D Scan Store / Ten24 retail scans | (b)(c) | Paid + free samples | Free HD head + bodybuilder scans |
| 6 | Anatomage Table | (d) anatomy | Paid (institutional) | Visible Human Project (public domain) |
| 7 | Visible Human Project | (d) anatomy | **Free (public domain)** | — |
| 8 | Arnold aiStandardSurface / OpenPBR | (e) shading | Paid | Blender Cycles Random Walk Skin |
| 9 | V-Ray VRaySkinMtl | (e) shading | Paid | Blender Cycles Random Walk Skin |
| 10 | Redshift Skin / OpenPBR | (e) shading | Paid | Blender Cycles Random Walk Skin |
| 11 | UE5 MetaHuman skin | (e)(f) | **Free (UE licence)** | — |
| 12 | Unity HDRP skin | (e) shading | **Free** | — |
| 13 | Blender Cycles Random Walk Skin | (e) shading | **Free** | — (this is the equivalent) |
| 14 | TLOU2 face/skin system | (f) games | Paid game | — (reference only) |
| 15 | Horizon Forbidden West skin | (f) games | Paid game | — (reference only) |
| 16 | Cyberpunk 2077 faces | (f) games | Paid game | — (reference only) |
| 17 | Virt-A-Mate / Realfeel | (f) adult | Paid (Patreon) + free Hub | Method is free (Blender) |
| 18 | Koikatsu / HS2 + overlay mods | (f) adult | Paid game; mods free | Overlay-mod method |
| 19 | OmniFaceRig (mouth/cavity pipeline) | (g) cavities | **Free (open source)** | — |
| 20 | MRI hollow pelvic cavity models | (g) cavities | **Free (open source STL)** | — |
| 21 | Zygote Body Lite / Z-Anatomy | (d) anatomy | **Free** | — |
| 22 | Gray's Anatomy 1918 | (d) anatomy | **Free (public domain)** | — |
| 23 | Renderpeople / Humano3D / AXYZ | (c) scans | Paid + free samples | Free samples |
| 24 | 3DCoat / Quixel Mixer | (a) tools | Paid / Free (sunset) | ArmorPaint / Blender |

## What to pull in first (recommended order for the round-6 fix, pending owner approval)
1. **Visible Human Project + Gray's Anatomy 1918** — free, public domain, ground truth for tissue colour/structure and the tract. Pull now, no licence question.
2. **OmniFaceRig** — free, open source; the cavity-fitting pipeline (SDF constraints) — study it for the anus/orifice fitting method, not just the mouth.
3. **Geneva open-source MRI pelvic STLs** — free; the hollow-cavity reference for the tract direction.
4. **Blender Cycles Random Walk Skin + three-layer map stack** — free; the shading upgrade (per-region SSS, dual-lobe specular, cavity darkening).
5. **3D Scan Store free HD head scan + free bodybuilder scan; 3D.SK free Adelle Sabelle scan** — free samples; the scanned-detail base the gradient shape should be measured from.
6. **ArmorPaint** — free; the layer-based painter for the redo of the perianal gradient as a *material zone following the anatomy*, not a painted radial falloff.
7. **MetaHuman (UE5, free)** — the real-time skin reference to measure our web build against.

## Gaps / honest limits
- **V-Ray / Redshift / HDRP**: researched and closed in this write (see §e) — no gap remains.
- **Ten24 SP-6M dataset**: excluded for our adult game on its own licence terms (no sexually explicit content). Retail scans are separate products; the dataset is not pulled.
- **Adult-game imagery**: VAM reference kept to a clothed, neutral render; no explicit imagery in the pack, by design. The survey's adult-game entries are described from their published methods, not from explicit captures.
- **Image downloads**: some source URLs may fail from this VM (hotlink protection / proxy). Any image that failed to download is listed in `IMAGES.md` with its source URL and licence so it can be re-pulled from a browser session.

## Sources & licences (summary)
Every image in `images/` is a real published reference (tool viewport, scanned human, clinical atlas, shipped game), never hand-drawn or invented. Source + licence are logged per image in `IMAGES.md`. Commercial images (Substance, Mari, MetaHuman, TLOU2, Horizon, Cyberpunk, Anatomage, Zygote) are © their owners and included as reference only, per the standing rule (licence logged honestly, never gating the work). Public-domain images (Visible Human Project, Gray's Anatomy 1918) are marked as such. No image in this pack was bought, and nothing in this pack is wired into the game.
