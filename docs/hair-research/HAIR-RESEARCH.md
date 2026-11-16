# Kimiko Hair — Research + Reverse-Engineering

**Date:** 2026-11-07 · **Order:** Jay ~10:10, replying to the v151 body-pass frame.
**Rule (Jay):** always make sure her hair is attached unless he says otherwise. The body-only
frame was one technical pass; the final clip always has her hair on.

## 1. What the hair piece IS — measured, not guessed

Inspected read-only in Blender 5.2.0 (background mode, no file modified) in BOTH the
original blend and the v151 render blend. The two are the **same mesh** — every count
identical (see §1.4).

### 1.1 Identity

| | |
|---|---|
| Object | `Kiriko Hair Mesh` (MESH) |
| Parent | `Kiriko` (the armature object), parent_type OBJECT, no parent bone |
| Type | **Hair cards** — flat polygon strips with strand textures + alpha maps |
| Verts / edges / polys | **217,516 / 367,884 / 153,025** |
| Faces | 151,466 quads (99%), 1,559 tris, 0 ngons |
| UVs | One layer, `Default UVs` · No vertex colours · **No shape keys** |
| Size (bbox) | 0.195 m wide × 0.327 m deep × 0.427 m tall |
| Span (world Z) | 1.574 m → 2.001 m — top of head down to upper chest / shoulders |
| Total surface area | 1.07 m² (median face area 2.1e-06 m² — the cards are finely subdivided) |

### 1.2 Proof it is hair cards (not strands, not fibermesh tubes)

- **Face shape:** median face aspect ratio **6.0** (long thin quads); 60% of faces have
  aspect ratio > 5, 31% > 10. Cards are long thin strips — exactly this.
- **Textures:** a strand diffuse + an opacity (alpha) map + a normal map. Strands are
  *painted* on the cards, not modelled as tubes. Fibermesh (tubes) would not need
  opacity maps.
- **Materials:** alpha blend method **HASHED** / surface render **DITHERED** — the
  standard card-transparency setup.
- **No particle system, no curve object, no hair bones** — it is a plain static mesh
  that only moves through the main armature's skin weights.

### 1.3 The four material groups (what each part is)

| Material | Faces | What it is | Textures |
|---|---|---|---|
| `Main-1` | 997 | Base / scalp cap — the solid under-layer that stops you seeing through the hair | `Kiriko_Hair_D` 4096² (diffuse) + `KirikoHair_Normal` 2048² |
| `Bow-1` | 562 | The **hair bow** accessory | `Kiriko_Base_D` 4096² + `Kiriko_Base_N` 4096² |
| `HairA-1` | 76,184 | Outer card layer (the long visible strands) | `C2` 2048² (colour) + `KirikoHair_OP` 2048² (opacity) + `KirikoHair_Normal` 2048² |
| `HairB-1` | 75,282 | Inner card layer (the under-layer strands) | `C2` 2048² (colour) + `KirikoHair_O` 2048² (opacity) + `KirikoHair_Normal` 2048² |

- **HairA + HairB = 151,466 faces = 99% of the mesh.** The two big card layers use the
  same colour texture (`C2`, teal-green horizontal strands with a bright highlight band)
  but **different opacity maps** (`OP` vs `O`) — two different strand patterns, layered
  for density.
- **`Kiriko_Hair_D` (4096²)** is the diffuse: vertical strands, dark green at the roots
  fading to bright teal-green with a highlight band. It is only on the 997-face base cap.
- **`KirikoHair_O` (2048²)** is the opacity map: horizontal fine wavy strands, white
  (opaque) on the left fading to black (transparent) on the right — this is what cuts each
  card into individual strand silhouettes.
- All textures are **packed** inside the v151 blend (67/68 images packed); in the original
  they live in `Kiriko blacked/textures/` (79 files).

### 1.4 Original vs v151 — identical mesh

Every mesh count is identical (verts 217,516; polys 153,025; quads 151,466; tris 1,559;
aspect-ratio median 6.0 / p90 17.9; faces per material 997 / 562 / 76,184 / 75,282;
vertex groups identical). The only difference: the v151 bbox is a hair wider
(X 0.198 vs 0.195 m) because the v151 file sits in a slightly different pose, and its
textures are packed. **The hair in the render is the original hair, untouched.**

### 1.5 How it is rigged / attached (why it moves with her)

- **One modifier only:** `Armature SkinBinding` (ARMATURE) → object `Kiriko`
  (the 246-bone Daz Genesis 8 rig). `use_vertex_groups = True`.
- **No separate hair bones, no jiggle bones, no cloth sim.** It deforms purely through
  skin weights on the main rig.
- **16 vertex groups.** Verts per group (a vert can be in several groups):
  `head` **213,612 (98% of all verts)**, `lowerJaw` 92,213, `neckUpper` 72,818,
  `chestUpper` 37,828, `neckLower` 36,886, `lCheekUpper` 29,936, `rCheekUpper` 29,944,
  `CenterBrow` 18,149, `lBrowMid` 12,721, `lBrowInner` 11,948, `rBrowOuter` 9,220,
  `lBrowOuter` 9,220, `rBrowMid` 5,786, `lEar` 3,387, `rEar` 3,387, `rBrowInner` 2,477.
- **What this means:** the hair follows the head (turns with her head), and the strands
  near the face follow the jaw/cheeks/brows, the strands at the nape follow the neck,
  and the long strands that fall to the chest follow the upper chest. That is why it
  reads as attached and natural in motion — and why the hair Armature must stay ON.
- **Why it is rendered separately:** this mesh is 217k verts / 153k polys of *deforming*
  hair. The v151 investigation proved body+hair deforming together stalls the render
  (the sampling stall). The fix is separate passes (body, then hair) + composite
  (hair over body). The hair pass is Colab Session B.

## 2. How this kind of hair is made (industry standard)

### 2.1 The three hair types (Daz's own taxonomy)

1. **Polygonal / mesh hair — hair cards.** Flat polygon strips with an opacity map, so
   they look like hair. The lowest poly, the game standard, and what Kimiko's hair is.
   Made strip by strip, placed by hand (or from curves/particles, then converted).
2. **Polygonal / mesh hair — fibermesh.** Polygons as *tubes* (ZBrush FiberMesh).
   Heavier than cards, used for brows/beards and some Daz hair.
3. **Strand-based hair (SBH).** Single lines of vertices, no volume, rendered as curves
   (Daz's Strand-Based Hair Editor, Unreal Groom, Maya XGen). Best quality, heaviest.
   **SBH came after Genesis 8** — so a Genesis 8-era hair like Kimiko's is polygonal
   (cards), not SBH.

### 2.2 The standard card workflow (games + Daz)

1. **Sculpt / block the volume.** A rough hair volume (a sculpted cap or a sphere
   shaped to the head) defines the silhouette and flow.
2. **Groom guides.** Draw guide curves on the scalp following the hairstyle's flow
   (parting, fringe, length, curl). In Blender: hair curves / particle hair; in Daz:
   the hair is authored as cards directly.
3. **Cards from guides.** Lay flat subdivided planes (cards) along the guides, layered
   from the scalp outward — under-layers first, outer layers on top. Roots at the scalp,
   tips free. This is what Kimiko's HairA (outer) + HairB (inner) layers are.
4. **Bake the strand textures.** Render/groom a patch of dense hair orthographically
   and bake it into maps: **diffuse (colour + strands), opacity/alpha (strand
   silhouettes), normal (strand bump),** plus flow / ID / AO / root maps. Kimiko's set is
   D + O/OP + Normal (+ C2 colour). A 4K diffuse + 2K opacity/normal is a high-end set.
5. **UV + material.** Unwrap each card so the strands run along its length; assign the
   maps; alpha blend (hashed/dithered) + double-sided + anisotropic highlight.
6. **Rig.** Skin the cards to the head bone (Kimiko: head 98%, plus jaw/neck/chest for
   the strands that touch those parts). No separate hair bones needed for a basic
   attach; add a few bone chains or a spring/cloth sim only if the hair must swing.
7. **Export.** FBX/glTF as a normal mesh (cards are just geometry) — works in Unreal,
   Unity, and the web. For Unreal's strand-based Groom, convert cards → strands and
   export Alembic instead.

### 2.3 The tools (free first, licence + cost each)

| Tool | What it does | Licence / cost |
|---|---|---|
| **Blender** (blender.org) | The base tool. Hair curves, particle hair, Geometry Nodes, baking, rigging, Cycles/Eevee render | **Free, GPL (open source)** |
| **Daniel Bystedt / Jacques Lucke "Curves to Cards"** (ArtStation, Curve Hair Project Files) | Geometry Nodes setup: converts hair curves into card meshes | **Free** |
| **HairNet** | Add-on: particle hair from modelled strips/curves (older, Blender 2.9) | **Free** |
| **Tuftwork** (Superhive / Ispyr Games Discord) | Draw hair cards directly on the head in Blender; braids in 0.70 | **Free public beta (Discord) / $15, GPL-3.0**, Blender 5.2+ |
| **FollicleFX** (folliclefx.com) | C++ grooming engine for Blender; clumping, frizz/curl, braids/locs; card generator in progress | **Free Community Edition** |
| **Sisir** (sisir, CGChannel 2026-07) | Standalone guide-based grooming tool; exports PLY/Alembic to Blender/Maya/Unreal | **Free for personal use** (commercial licence coming), Windows only; card support planned, not yet present |
| **OpenGameArt "Hair Alphas For Days"** | 85 free hair alpha textures for making cards | **Free, CC0** |
| **Hair Tool** (Blender Market, Bartosz Styperek) | The standard paid card tool: curves → cards, texture baking, auto UVs, jiggle bones | **Paid, ~$50+** — NOT bought; use only if Jay approves |
| **PixelHair** (YelzKizi, Blender Market) | Library of pre-made hairstyles (particle hair + cap), convertible to cards | **Paid** — NOT bought |
| **VFX Grace 3D Hair Brush** | Hair brush add-on; free viewer has 4 hairstyles, full version has 40 | **Free viewer / paid full** |
| **Daz Studio + Daz to Blender Bridge / Diffeomorphic** | Import Daz hair into Blender (how Kimiko's hair got here) | **Free** (Daz Studio free; Diffeomorphic free/open) |
| **Maya XGen / Ornatrix / ZBrush FiberMesh** | The film/AAA grooming tools | Paid (Maya/ZBrush) — not needed; Blender covers the card workflow |

**Recommendation:** for making our own hair, use **Blender + the free "Curves to Cards"
nodes** (or Tuftwork, which is built for Blender 5.2 and is GPL). Hair Tool is the paid
standard but is NOT needed — the free route does the same job. Do not buy anything
without Jay.

## 3. Where to collect more hair like it (free only)

| Source | What you get | Licence / cost |
|---|---|---|
| **SmutBase (smutba.se)** — Jay's existing source | Full character packs (Daz G8/G8.1) — each brings its own hair, built the same card way as Kimiko's. The single best source for hair that fits our models. | **Free downloads; creator chooses a licence per project.** Private use only; never into a public repo. |
| **Daz 3D — free hair** (daz3d.com + Daz forums) | Free G8F hair, e.g. "Short Hairs G8F Volume I" (6 short polygonal styles, rigged for G8F, free via Google Drive). Daz store also has free items. | **Free; Daz licence per product.** |
| **UnityUnreal.com (Daz/Poser hair)** | Free Daz/Poser hairstyles, Genesis 3/8/8.1/9 compatible, no registration. | **Free.** |
| **ZoneGFX** (zonegfx.com) | Free Daz models, e.g. Santana Hair for G8F (twin pigtails, 136 morphs). | **Free; login needed for download links.** |
| **Sketchfab — free downloadable, CC-BY** | Standalone hair: "Realistic Brown 3D Hair – Game Ready" (4.2k tris, CC-BY), "Long Wavy Hair" (711k tris, 4K textures), "Female Head (with hair)" (61.8k tris, CC-BY). Use the free-download filter. | **Free; CC-BY per model (credit the creator).** |
| **CGTrader — free section** | Free hair: "Real-time long hair" (41k faces, LODs, UE5 project), "Real Time Hair Card Female Hairstyle" (50k polys), "15 Braided Hairstyles" pack (blend/fbx/obj). | **Free; licence per model — check each one.** |
| **DeviantArt / Patreon (free posts)** | e.g. DAZcharm "GB Raven for G8F" — free CE Blend file via Patreon (no paywall), includes hair + brows + lashes. Base model from SmutBase. | **Free; credit the creator.** |
| **ArtStation (free)** | e.g. David Solomon's free anime hair pack (6 stylized hairstyles, Blender files + custom shader). | **Free.** |
| **RigModels** | Free anime hair (e.g. "Anime Hair", 112k polys, fbx/obj/gltf, 4K textures). | **Free download.** |

**Best fit for us:** SmutBase first (same Daz G8 card construction, same rig, drops straight
onto our models). Sketchfab CC-BY second (standalone hair, clean licence). Daz free hair
third (native G8F, same pipeline).

## 4. Make-our-own workflow (so we can start making hair)

Use **Blender (free) + the free "Curves to Cards" nodes** (or Tuftwork). No paid tool needed.

1. **Reference + plan.** Pick a hairstyle (photo / video still / an existing hair piece).
   Decide length, parting, fringe, and which layers it needs (under-layer, outer layer,
   fringe, accessory like a bow).
2. **Scalp cap.** Duplicate the head mesh, shrink it slightly, delete the face — this is
   the solid cap under the cards (Kimiko's `Main-1`, 997 faces). It stops see-through gaps.
3. **Guide curves.** On the cap, draw hair curves following the flow (Blender hair curves
   or particle hair). Comb them into clumps. This is the groom.
4. **Cards from curves.** Run "Curves to Cards" (or Tuftwork: draw the cards on the head).
   Layer under → outer. Roots at the scalp, tips free. Aim for long thin quads.
5. **Bake the maps.** Groom a dense hair patch, bake diffuse + opacity + normal
   (2048² minimum; 4096² for the hero diffuse, like Kimiko's D). Or paint the strand
   texture, or reuse a CC0 alpha pack (OpenGameArt "Hair Alphas For Days").
6. **UV + material.** Unwrap cards so strands run along their length. Principled BSDF +
   the maps; alpha blend HASHED; double-sided; anisotropic highlight. Split into
   material groups the way Kimiko's is (base cap, outer layer, inner layer, accessory).
7. **Rig.** Add an Armature modifier → the character's armature. Weight-paint:
   head ~100% for the bulk, jaw/neck/chest for the strands that touch those parts
   (copy Kimiko's weight pattern: head 98%, lowerJaw, neckUpper, chestUpper, cheeks).
   No separate hair bones needed for a basic attach.
8. **Test on the model.** Render the hair pass alone (like Colab Session B), then
   composite hair over body. Check: no bald gaps at the parting, no cards poking through
   the face/neck, strands follow the head when it turns, no flicker in motion.
9. **Save as a reusable piece.** Keep the hair as its own object (`<Name> Hair Mesh`)
   with its own materials + packed textures, so it can be swapped onto any model with
   the same rig. Record licence (ours = our own work, free to use).

**First make-our-own target:** a long dark hairstyle in Kimiko's style (same card
construction, same weight pattern) — prove the workflow by building one, then use it as
the template for the rest.

## 5. The hair rule — how it is enforced

- **Default: hair ON in every render and show.** The v151 body pass was body-only by
  design (a technical pass); the hair pass (Colab Session B) renders `Kiriko Hair Mesh`
  with its Armature ON, and the two passes composite (hair over body).
- **Never show a bald/hairless final render as the finished thing.** If a frame is
  body-only, label it "body pass" and say the hair pass is separate.
- **The hair is a separate object** (`Kiriko Hair Mesh`), so it can be hidden for a
  technical pass and shown for the final — but the final always has it.

## 6. Files

- Inspection script: [inspect_hair.py](sandbox://workspace/hair-research/inspect_hair.py)
- Original-blend dump: [hair_original.json](sandbox://workspace/hair-research/hair_original.json)
- v151-blend dump: [hair_v151.json](sandbox://workspace/hair-research/hair_v151.json)
- Hair render script (not run — Blender is held by the Pond W1 smoothing re-render):
  [render_hair.py](sandbox://workspace/hair-research/render_hair.py)
- This report: [HAIR-RESEARCH.md](sandbox://workspace/hair-research/HAIR-RESEARCH.md)
- Source blends (read-only, not modified):
  `~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend` (28 MB)
  and `~/workspace/models-do-top15/out/v151-kiriko-v4an.blend` (326 MB)
- Hair textures (original): `Kiriko blacked/textures/` —
  `Kiriko_Hair_D.png` (4096²), `C2.png` (2048²), `KirikoHair_O.png` (2048²),
  `KirikoHair_OP.png` (2048²), `KirikoHair_Normal.png` (2048²),
  `Kiriko_Base_D.png` / `Kiriko_Base_N.png` (4096², the bow)

## 7. Open items / honest limits

- A **hair-only render** (front + back of the mesh alone) was not run: the Pond W1
  smoothing agent holds Blender for its re-render chunks, and the one-Blender-at-a-time
  rule stands. The hair's on-model look will be proven by Colab Session B (the hair
  pass), which is the planned next step — that is the real proof, not a local still.
- The **opacity maps' exact UV orientation** (D is vertical strands, O/C2 are horizontal)
  was not fully traced through the node links; the Blender dump records which image each
  material uses, but not the UV rotation per map. Not blocking — the maps are used as
  shipped and render correctly.
- The **bow's** exact construction (is it a separate mesh island or its own object?) was
  not separated out: it is material slot 1 (`Bow-1`, 562 faces) on the same mesh, using
  the Base D/N textures. It renders with the hair.
