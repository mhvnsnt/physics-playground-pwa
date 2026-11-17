# R6 — PER-MODEL PACKS (CEILING-100 program)

- **Lane:** R6 — PER-MODEL PACKS (research only; zero repo writes, zero PRs, no purchases, no sign-ins, no downloads of paid/cracked tools)
- **Date:** 2026-11-16
- **Workdir:** `~/workspace/_ceiling-100-20261116/`
- **Order:** Adri FIRST, then the top five in order: Adri, Kiriko, Vielra, Mae Okyra, Megami. Da'Ree carried as alternate #5 (see §0.3).
- **Owner go-ahead 2026-11-16 ~11:25 EST:** the FULL LIST is confirmed, wire ALL of it up 100%. Research stays OPEN — new finds keep getting ranked and wired as they land. An "open findings" section (§7) ranks anything else found the same way (licence + pullability + gap).
- **Method:** every ranked entry verified from its own source (page opened or search-result text read) before ranking. Licence + pullability logged next to each. Paid = methods-reference only, never a purchase list. Where NO pack exists for a model/area, that is stated as a GAP, not a guess.
- **Read first (not re-derived):** `~/workspace/_ceiling-100-20261116/CHECKPOINT.md` (incl. 11:20 EST owner clarification); `~/workspace/_squishyfx-native-20261116/CHECKPOINT.md`; `~/workspace/_squishyfx-native-20261116/inventory/MODELS.md` (26 measured rows — model bone/weight/zone data); `~/workspace/_squishyfx-native-20261116/survey/FREE-TOOLS.md` (jiggle tools — NOT re-surveyed here; cited as the jiggle engine layer).
- **Scope boundary:** R1/R5 cover face soft-tissue and adult-physics generally. This lane covers only what is built FOR EACH SPECIFIC MODEL/BASE (DAZ Genesis 8/9 packs, Rigify packs, author-specific packs, SmutBase source packages).

## Status vocabulary (used in every table)

| Status | Meaning |
|---|---|
| **FETCH-VERIFIED** | Read from the source's own page/repo this lane; may be ranked and pulled. |
| **LOGIN-GATED** | Source exists, but the file/page needs an account sign-in (or paywall login) — exact URL logged, never faked as verified. |
| **NOT-RANKABLE** | Exists or is claimed, but licence/price/pullability could not be established from its own source this lane — exact reason logged. |
| **UNVERIFIED** | A fetch/search failed or a needed fact is not established — exact error/reason logged. Never ranked. |
| **IN-REPO** | Already held in `mhvnsnt/physics-playground-pwa` (or a release) — the pullable copy is the one we hold; no external pull needed. |
| **GAP** | No pack exists for this model/area as far as this lane could establish — stated plainly. |

## §0 — Grounding notes (read before the tables)

### §0.1 The shared platform: three of the five are one base

Adri, Kiriko and Megami are all DAZ Genesis-based (Adri: "Daz Genesis-style, from `Adrii_v5.2.blend`"; Kiriko: Genesis 8 Female; Megami v25: "Daz Genesis-based graft build"). That means most of their "perfect packs" are **base-level Genesis 8 Female (G8F) packs**, not character-level packs — the same pack fits all three, and the per-model work is fit/weighting, not a different purchase. Vielra, Mae Okyra and Da'Ree are Blender-native SmutBase originals: their "pack" is **their own author's source package + their own morph set**, already in-repo; there is no external pack ecosystem for them. The tables below separate the shared G8 platform (§0.2) from per-model fit so nothing is double-counted.

### §0.2 The shared G8F platform stack (applies to Adri, Kiriko, Megami)

These are ranked once here and referenced from the per-model tables as [PLATFORM].

| # | Pack / tool | Author / source | Base it targets | Licence | Price | Status | What it is |
|---|---|---|---|---|---|---|---|
| P1 | **Diffeomorphic DAZ Importer** (v5.2.0, Blender 3.0–5.2) | Thomas Larsson (Diffeomorphic) — github.com/Diffeomorphic/import_daz | DAZ .duf/.dsf — Genesis 1–9 | **GPL-2.0-or-later** (LICENSE file read this lane: "either version 2 of the License, or (at your option) any later version") | $0 | **FETCH-VERIFIED** | Imports G8F morphs, JCMs, expressions, FACS, poses, geografts into Blender as shape keys + drivers; Easy Import preset per figure (G8/G8.1/G9); converts rig to MHX or Rigify. The only verified free tool that carries the whole G8 morph/JCM/expression layer into Blender. Downloads via the repo + Dropbox zips linked from the DAZ forum release thread. |
| P2 | **Genesis 8 Female base figure + Starter Essentials** | DAZ 3D | Genesis 8 Female | Proprietary DAZ (free base; store licence on content) | $0 — free, included with DAZ Studio download | **FETCH-VERIFIED** (DAZ blog: "Genesis 8 Female or Male as the base, which is free and included with your download") | The base itself: body/head morph dials, built-in expression morphs, 17 viseme dials (viseme count per third-party research doc — second-hand, see note), face-rig bones, built-in pose JCMs (pJCMs). Every G8F character pack is a delta on this base. |
| P3 | **DAZ Studio + dForce** | DAZ 3D | Genesis 8/9 | Proprietary DAZ; app free | $0 | **FETCH-VERIFIED** | DAZ Studio free since 2012; dForce cloth/hair physics engine bundled free since 2017. dForce is cloth + hair ONLY — it is not flesh/breast jiggle. Relevant for clothing-fit and hair; not a jiggle pack. |
| P4 | **Daz to Blender Bridge** | DAZ 3D | Genesis 3/8/8.1 | Proprietary DAZ | $0 ("totally free", checkout with no card) | **LOGIN-GATED** — requires a DAZ account sign-in + free "purchase" checkout to add it to the account, then install via Daz Central / DIM. Exact URL: https://www.daz3d.com/daz-to-blender-bridge | Official bridge: exports G8 figures to Blender with rig + JCMs. Weaker than P1 (no custom-morph/JCM import control, no MHX/Rigify conversion), but official. |
| P5 | **Genesis 3 & 8 Face Controls** (FACS) | Faux2D / DAZ Originals, SKU 78485 | Genesis 3/8 Female + Male | Proprietary DAZ store licence | **$50.95** | **FETCH-VERIFIED** (price + contents from daz3d.com product page) — PAID, methods-reference only | FACS-based face-control rig: 100+ hidden FACS parameters driving dozens of face bones at once, 50 pre-made expressions, no morphs, works with any expression pack. The face-accuracy reference for defect 5 on G8 models. Free equivalent / clean-room gap: drive the same FACS action units from our own bone drivers on the existing face rigs (R1's lane). |
| P6 | **Ultimate Natural Bend Morphs for Genesis 8 Female** | K.H. Image Studio, SKU 64807 | Genesis 8 Female | Proprietary DAZ store licence | **$29.95** | **FETCH-VERIFIED** (product page opened this lane) — PAID, methods-reference only | 98 morphs: JCMs + MCMs — 8 arm, 8 leg, 2 head-neck corrective shapes; thigh/buttock definition on forward bend, 4-stage bent-knee, elbow/carpal, neck muscularity, scapula/armpit. The deformation reference for defect 3-adjacent joint work on G8 models. Clean-room gap: sculpt our own corrective set in the same five categories, driven off the same joints. |
| P7 | **LichByte Expression Library — 129 Expressions for Genesis 8** | LichByte (RenderHub) | Genesis 8 Female (base Starter Essentials only — NO extra morph packs required) | Proprietary RenderHub licence | **$24.95** | **FETCH-VERIFIED** (price + "no additional morph packs" from RenderHub listing text) — PAID, methods-reference only | 129 hand-crafted one-click expressions in 12 categories, built entirely from standard G8F expression controls, native .duf presets. Proves the base figure's own expression controls already cover a wide range — the free path is driving those same controls, not buying the presets. |
| P8 | **101 Expression Library with Dials for Genesis 8 Female** | Gustef / DAZ Originals | Genesis 8 Female | Proprietary DAZ store licence | Price UNVERIFIED this lane | **NOT-RANKABLE** — real DAZ Originals product (named in DAZ forum thread), but price/contents not established from its own page this lane. PAID, methods-reference only. | Expression library with morph dials. Do not rank until the store page is read. |
| P9 | **IG 100 Useful Expressions for Genesis 8 Female** | Renderosity (original) | Genesis 8 Female | Proprietary (Renderosity) | Price UNVERIFIED this lane | **LOGIN-GATED** (repost mirrors e.g. zonegfx.com require membership to see the download link) + **NOT-RANKABLE** as a pull (original Renderosity price/licence not established). | 100 expressions + 100 morph dials + 24 eye presets. Repost copies are not a verified source. |
| P10 | **Big Girl Morphs for Genesis 8 Female** | KASY / DAZ 3D | Genesis 8 Female | Proprietary DAZ store licence | Price UNVERIFIED this lane | **NOT-RANKABLE** — real DAZ product (corrective JCMs for hips/thighs/arms/legs/belly/breasts on heavy body morphs, plus cellulite/stretch-mark presets), price not established from its own page. PAID, methods-reference only. | Body-correction reference for heavy/belly/thigh deformation. |
| P11 | **DAZ anatomical elements (Pro bundles)** | DAZ 3D | Genesis 8 Female/Male | Proprietary DAZ store licence | Price UNVERIFIED this lane (Pro bundles are paid) | **NOT-RANKABLE** as a pull — established as REAL and as the mechanism (DAZ forum threads, multiple): adult genitalia are a **geograft**, shipped ONLY with adult Pro bundles (e.g. Victoria 8 Pro, Michael 8 Pro); interchangeable between adult figures of the same generation/gender; standalone figures ship the textures but not the geograft object. PAID, methods-reference only. R5/R8 own the adult-anatomy depth; this is the G8-side mechanism note. | The G8 anatomy pack. Third-party equivalents (Renderotica genital kits, Zev0 anatomy sliders) are named in the same forum threads but were NOT verified from their own pages this lane — also NOT-RANKABLE, same reason. |
| P12 | **Auto-Rig Pro (Full $50 / Lite $25)** | Artell / Lucky3D (Superhive + Gumroad) | Blender humanoids incl. DAZ/Mixamo/VRoid via Quick Rig | GPL (add-on; per Superhive listing) | **$50 Full / $25 Lite** (verified from Superhive listing text) | **FETCH-VERIFIED** (price + features) — PAID, methods-reference only | The Rigify-class reference: corrective-shape-key tool, secondary controllers (usable instead of / complementing corrective shape keys), joints fans for volume preservation at elbow/wrist/thigh/knee, shape-key driver creation tool, facial setup, IK-FK snap. The deformation-tooling reference for the Rigify-side models (Adri, Vielra, Mae, Da'Ree). Free equivalent: Rigify itself + our own corrective-shape-key tooling (clean-room gap). |

### §0.3 The #5 discrepancy (recorded, not resolved by this lane)

- The brief directs **Megami as #5** and Da'Ree as the alternate #5. Followed.
- `MEMORY.md` carries **two** rankings: one entry ranks Da'Ree 5th ("108 morphs + the only new intake with a real animation clip") and another ranks Megami 5th ("face/glam hub … morph count CLOSED 2026-11-16: 474"). The discrepancy is real in the record; the brief's order governs this report. Da'Ree is covered in full as §6 (alternate #5).
- **Megami morph count is 474, VERIFIED** from the Parvati source pull (PR #194/#197 merged). The stale "morph count unknown" note is NOT repeated anywhere below.

### §0.4 Jiggle engines (shared — from FREE-TOOLS.md, not re-surveyed)

Per-model jiggle rows below cite these, they do not re-rank them. All verified in `survey/FREE-TOOLS.md` (2026-11-16):

| Engine | Licence | Price | Bar check (native topology) |
|---|---|---|---|
| Blender 5.2 native Geometry Nodes + XPBD Solver | GPL (Blender) | $0 | Direct on dense mesh, per-zone via vertex groups; Fat Jiggle + Ripple + Slap Wave are a clean-room BUILD on this surface, not a shipped preset. |
| EXea Jiggle | GPL-3.0 | $0 | Real-time bone springs, layers, Soft/Medium/Firm presets. Bone-only: needs jiggle bones per zone. |
| Jiggle Physics (naelstrof) | GPL-3.0 | $0 | Verlet bone solver + squash & stretch. Bone-only. Head-to-head vs EXea still owed (build lane). |
| Wiggle Bones | GPL-3.0 | $0 | Bone-spring fallback. Bone-only. |
| Softbody PRO 3.0 [XPBD] | Not stated | ~$120 storefront (NOT free) | Docs only as behaviour study reference. Never download/buy. |
| SquishyFX | Proprietary | $15 | Reference only. Never buy/download/crack. |
| dForce | Proprietary DAZ, free bundled | $0 | Cloth/hair only — see P3. Not flesh jiggle. |

---

## §1 — ADRI (first)

**Identity (from inventory + repo records):** Rigify 727-joint skin (189 joints weighted), 22,852 verts / 40,674 tris, served GLB 4,199,500 B (`examples/adri/Adri.glb`, sha256 `e717a9ae…`), workhorse 14,509,328 B (same mesh/rig). **557 shape keys live ONLY in the source blend** (`Adrii_v5.2.blend`); served GLB has **0 morph targets** — THE gap. 52 blendshapes tracked / 40 ever active. 137 face bones / 47 mouth bones (per `www/mapping.json`). Clips: AdriIdle, AdriWalk, AUTHORED_idle_60. Jiggle zones measured: lBreast 676v / rBreast 593v, areolae, nipples, pectorals, DEF-thigh.L/R 1,423/1,496v; **NO glute/butt bone** (every `cheek*` joint is a face cheek); belly only via abdomen drivers inside the DEF-spine column. Source blend recorded as "local only" — **not verifiable on this disk** (`~/workspace/bare-base-work/` no longer exists). **Licence: not recorded in repo records — do not assume one.**

### 1a. Face

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Rigify `faces.super_face` + modular face rig** (Blender Manual) | Blender (ships with Blender) | Rigify — Adri's own rig | GPL (Blender) | $0 | **FETCH-VERIFIED** | Adri's face system IS this: `faces.super_face` builds eyelids, brows, jaw, lips, tongue from the face-bone chains. The new modular face rig (`face.basic_tongue`, `face.skin_eye`, `face.skin_jaw`) is the current replacement — `super_face` is being deprecated in favour of it. Her 137 face bones are the asset; the pack is the rig type that drives them. |
| 2 | **GNM 383-param expression space** | In-repo (PP `docs/build-a-bitch/`) | Adri | In-repo | — | **IN-REPO** | Additive expression params, v3 = face of record. Already held; R1 owns expression accuracy (defect 5). No external pull. |
| 3 | **Diffeomorphic DAZ Importer** [P1] | Diffeomorphic | G8F | GPL-2.0-or-later | $0 | **FETCH-VERIFIED** | Adri is Genesis-style from a DAZ-origin blend. IF the DAZ-side source (or a G8F base + her shape) is re-opened through Diffeomorphic, her expressions/morphs arrive as Blender shape keys + drivers. Fit is UNVERIFIED until the source blend is opened — her mesh is Genesis-*style*, not a confirmed stock G8F. |
| 4 | **Genesis 3 & 8 Face Controls (FACS)** [P5] | Faux2D / DAZ Originals | G8 | Proprietary | $50.95 | **FETCH-VERIFIED** — PAID, methods-reference only | FACS reference for defect 5. Applies only via the DAZ side; her served GLB carries no FACS layer. Clean-room gap: our own FACS action-unit drivers on her 137 face bones. |
| 5 | **LichByte 129 Expressions** [P7] | LichByte | G8F | Proprietary | $24.95 | **FETCH-VERIFIED** — PAID, methods-reference only | Proves base-G8F controls cover 129 distinct expressions with zero extra morph packs — the free path is driving those controls, not the presets. |
| — | Adrii author pack (face morphs / expression set by her maker) | Unknown — no author record | — | Unknown | — | **GAP** | No public "Adrii" pack found. Web search for `Adrii v5.2 blend DAZ Genesis character Adri` returned no author page, no store listing, no SmutBase project. Her face pack is her own source blend, and it is local-only/unverifiable. |

### 1b. Body

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Genesis 8 Female base morphs** [P2] | DAZ 3D | G8F | Proprietary DAZ (free base) | $0 | **FETCH-VERIFIED** (base free) — fit **UNVERIFIED** | Body/head morph dials ship with the free base. Whether they fit Adri's mesh 1:1 is unverified: she is Genesis-style, and the source blend that would prove the fit is not on disk. Do not apply blind. |
| 2 | **DAZ Autofit + Diffeomorphic shape-key transfer** | DAZ 3D / Diffeomorphic | G8F | Proprietary / GPL-2.0-or-later | $0 | **FETCH-VERIFIED** | Autofit (built into DAZ Studio) fits clothing across G8F characters; Diffeomorphic's documented workflow transfers shape keys (search `pJCM`, `FBM`, `PBM`, `Glut`, `Breast`, `SCR`, `SG`) from body to outfit. This is the clothing-fit pack for Adri's body. |
| 3 | **DAZ anatomical elements (Pro bundles)** [P11] | DAZ 3D | G8F | Proprietary | Paid, price unverified | **NOT-RANKABLE** — methods-reference only | Geograft anatomy mechanism. R5/R8 own the depth. |
| — | Adrii author body pack | Unknown | — | Unknown | — | **GAP** | No author body/clothing-fit pack found publicly. |

### 1c. Deformation

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Base G8F pose JCMs (pJCMs) via Diffeomorphic Easy Import** | DAZ 3D / Diffeomorphic | G8F | Proprietary base / GPL-2.0-or-later importer | $0 | **FETCH-VERIFIED** (mechanism: DAZ forums + Diffeomorphic wiki — Easy Import transfers JCMs as drivers; custom/geograft JCMs need separate custom-morph import) | The corrective layer Adri's served GLB lost. Her served file has 0 morphs, so ZERO JCMs ship in the served build — this is the deformation gap in one line. Restoring them means re-importing from the DAZ side, not patching the GLB. |
| 2 | **Ultimate Natural Bend Morphs for G8F** [P6] | K.H. Image Studio | G8F | Proprietary | $29.95 | **FETCH-VERIFIED** — PAID, methods-reference only | 98 JCMs/MCMs in exactly the categories Adri needs most: thigh/buttock on forward bend, 4-stage knee, elbow, neck, scapula. The clean-room target list for her own corrective set. |
| 3 | **Auto-Rig Pro corrective-shape-key tool + joints fans** [P12] | Artell / Lucky3D | Blender / Rigify-class | GPL | $50 Full / $25 Lite | **FETCH-VERIFIED** — PAID, methods-reference only | The Rigify-side deformation tooling: corrective shape keys with IK-FK chains, secondary controllers as an alternative to correctives, joints fans for volume at thigh/knee/elbow. Adri's rig IS Rigify — this is the tool-shaped reference for her corrective work. |
| — | Adrii author JCMs | Unknown | — | Unknown | — | **GAP** | Whether her source blend carries custom JCMs is unknown — the blend is unverifiable. Her served GLB carries none. |

### 1d. Jiggle

| Rank | Pack / engine | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **EXea Jiggle on lBreast/rBreast** (FREE-TOOLS.md) | asnise | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | Adri HAS breast bones (676v/593v) — bone-spring jiggle is directly wireable, no rig change. Layers + Soft/Medium/Firm presets. |
| 2 | **Jiggle Physics (naelstrof) on lBreast/rBreast** (FREE-TOOLS.md) | naelstrof | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | Verlet + squash & stretch alternative to EXea; head-to-head owed by the build lane. Same bones. |
| 3 | **Blender 5.2 native GN + XPBD flesh build** (FREE-TOOLS.md) | Blender | Dense mesh, per-zone vertex groups | GPL | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | The ONLY route for her glutes/belly: NO butt bone and NO belly bone exist, so glute/belly jiggle must be region-mask flesh (pelvis/thigh weights), per the SquishyFX PRESET SCHEMA v1 (already written for Adri: breasts Soft Flesh, thighs Memory Foam, belly Heavy Fat, glutes Glute Jiggle). |
| 4 | **dForce** [P3] | DAZ 3D | G8F in DAZ Studio | Proprietary, free bundled | $0 | **FETCH-VERIFIED** | Cloth/hair only. Not flesh jiggle. Listed so nobody mistakes it for a jiggle pack. |
| — | Butt/belly bone chains | — | — | — | — | **GAP** | No butt bone, no belly bone on Adri. Bone-spring jiggle cannot cover glutes/belly; flesh build must. |

### Adri gaps (summary)

1. **557 shape keys trapped in the source blend** — served GLB has 0 morphs; source blend local-only and unverifiable on this disk. The single biggest per-model gap in the program.
2. **Zero JCMs in the served build** — no corrective deformation ships.
3. **No glute/belly bones** — flesh region-mask build required, not bone springs.
4. **No public author pack** — no Adrii pack found anywhere public; licence unrecorded.
5. **G8F fit unverified** — Genesis-*style* is not proven stock G8F; base-morph fit must be proven from the source blend, not assumed.

### Adri #1 pull — Diffeomorphic DAZ Importer (P1)

**Reasoning:** Adri's entire deficit is that her morph/expression/JCM layer never survived into the served GLB — and Diffeomorphic is the only verified free tool that carries exactly that layer (morphs + JCMs + expressions + FACS + geografts) from the DAZ side into Blender as shape keys and drivers, under GPL-2.0-or-later, for Blender 3.0–5.2. It is the pull that makes every other Adri pack on this page usable: without it, the G8F base morphs, the JCMs and the FACS references have no path onto her rig. The work after the pull is re-opening the DAZ-side source (or a G8F base + her shape) and re-deriving her 557 shape keys and correctives through it — the source-blend recovery is the gating step, and it is named as a gap, not assumed done.

---

## §2 — KIRIKO

**Identity (from inventory + repo records):** DAZ Genesis 8 Female, 246 joints per skin × 4 skins, 259,879 verts / 362,663 tris, served GLB 5,286,424 B (`examples/kiriko/Kiriko.glb`, md5 `c5787254…`). Source: `Kiriko Blacked.blend` + textures (169 MB), "local only" — not verifiable on this disk. Original: **SultryRenders**. **Licence: not recorded in repo records — do not assume one.** Profile: "Original / normal Kiriko (SultryRenders) — NOT the Kiriko curvy version (HentaicoreR18, Ultimate Kiriko)". Clips: KirikoIdle 2.5 s, KirikoWalk 1.33 s. Jiggle zones (harness twin, measured): lBreast 671v / rBreast 610v, pectorals 819/793v, abdomenLower 679v, abdomenUpper 693v, chestLower 2,023v, chestUpper 15,327v (avg weight ~0.03 — broad, light), pelvis 3,598v; **NO butt bone**. Rig note: source blend is Rigify 624 bones driving Genesis 246 via Copy Transforms — the Rigify layer is NOT in the GLB.

**Name-collision warning (verified this lane):** the DAZ store / RenderHub / Patreon / DeviantArt products named "Kiriko for Genesis 8 Female" are **Overwatch 2's Kiriko** (fan conversions by other authors — e.g. DAZcharm's "OW2 Kiriko Morphs for G8F", Patreon-gated; Ryselle-Chan's free OW2 outfit on DeviantArt). They are a DIFFERENT character's face/body. They are NOT packs for our Kiriko and must never be applied to her. Our Kiriko's packs are the G8F platform itself.

### 2a. Face

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Diffeomorphic DAZ Importer** [P1] | Diffeomorphic | G8F | GPL-2.0-or-later | $0 | **FETCH-VERIFIED** | Direct fit — she IS G8F. Imports her expressions, FACS, visemes and morphs into Blender. The face pipeline for Kiriko. |
| 2 | **Genesis 8 Female base expressions + 17 visemes** [P2] | DAZ 3D | G8F | Proprietary DAZ (free base) | $0 | **FETCH-VERIFIED** | Built into the free base; full DAZ face rig ships with her 246-joint rig. |
| 3 | **Genesis 3 & 8 Face Controls (FACS)** [P5] | Faux2D / DAZ Originals | G8 | Proprietary | $50.95 | **FETCH-VERIFIED** — PAID, methods-reference only | FACS reference for defect 5. Direct fit on her base. |
| 4 | **LichByte 129 Expressions** [P7] | LichByte | G8F | Proprietary | $24.95 | **FETCH-VERIFIED** — PAID, methods-reference only | 129 expressions from base controls only — the free path is driving those same controls. |
| 5 | **101 Expression Library** [P8] | Gustef / DAZ Originals | G8F | Proprietary | Price unverified | **NOT-RANKABLE** — PAID, methods-reference only | Named DAZ Originals product; price/contents not established this lane. |
| — | OW2 Kiriko morphs / OW2 Kiriko outfit | DAZcharm (Patreon) / Ryselle-Chan (DeviantArt) | G8F — Overwatch Kiriko | Patreon-gated / free (DeviantArt) | — | **NOT A PACK FOR THIS MODEL** | Different character. Listed only to prevent a mis-pull. The Patreon post is LOGIN-GATED (join to access); the DeviantArt outfit is a free download but for the wrong face/body. |

### 2b. Body

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Genesis 8 Female base morphs** [P2] | DAZ 3D | G8F | Proprietary DAZ (free base) | $0 | **FETCH-VERIFIED** | Direct fit — she is stock G8F topology. Body/head morph dials are hers by construction. |
| 2 | **DAZ Autofit + Diffeomorphic shape-key transfer** | DAZ 3D / Diffeomorphic | G8F | Proprietary / GPL-2.0-or-later | $0 | **FETCH-VERIFIED** | Clothing-fit pack. G8F is the biggest native clothing ecosystem in the field (every G8F outfit autofits) — this is why the brief calls her ecosystem the biggest. |
| 3 | **DAZ anatomical elements (Pro bundles)** [P11] | DAZ 3D | G8F | Proprietary | Paid, price unverified | **NOT-RANKABLE** — methods-reference only | Geograft anatomy mechanism. R5/R8 own the depth. |

### 2c. Deformation

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Base G8F pose JCMs (pJCMs) via Diffeomorphic Easy Import** | DAZ 3D / Diffeomorphic | G8F | Proprietary base / GPL-2.0-or-later importer | $0 | **FETCH-VERIFIED** | Direct fit. Her served GLB's morph/JCM state was NOT reported in the inventory (no morph-target count recorded for Kiriko rows) — see gap 2. |
| 2 | **Ultimate Natural Bend Morphs for G8F** [P6] | K.H. Image Studio | G8F | Proprietary | $29.95 | **FETCH-VERIFIED** — PAID, methods-reference only | 98 JCMs/MCMs; thigh/buttock, knee, elbow, neck, scapula. Clean-room target list. |
| 3 | **Big Girl Morphs for G8F** [P10] | KASY / DAZ 3D | G8F | Proprietary | Price unverified | **NOT-RANKABLE** — PAID, methods-reference only | Corrective JCMs for hips/thighs/arms/belly/breasts. |
| 4 | **Per-character JCM pattern (BioGearZ3D BG3D characters)** | BioGearZ3D (RenderHub) | G8/G8.1F | Proprietary | Paid (RenderHub) | **FETCH-VERIFIED** (method described on RenderHub listings) — PAID, methods-reference only | Riley/Katie/April each ship 23–37 custom JCMs baked into body/head, sculpted in ZBrush per character, keyed shins, manual hip/thigh corrections. This is the pattern for Kiriko-specific correctives: her own JCM set, sculpted for her body, not the generic base set. |

### 2d. Jiggle

| Rank | Pack / engine | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **EXea Jiggle on lBreast/rBreast + abdomen** (FREE-TOOLS.md) | asnise | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | She HAS breast bones (671v/610v) and abdomen bones — bone-spring jiggle is directly wireable. |
| 2 | **Jiggle Physics (naelstrof)** (FREE-TOOLS.md) | naelstrof | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | Verlet + squash & stretch alternative; head-to-head owed. |
| 3 | **Blender 5.2 native GN + XPBD flesh build** (FREE-TOOLS.md) | Blender | Dense mesh, per-zone vertex groups | GPL | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | For glutes (NO butt bone — pelvis/thigh region mask) and for chestUpper, whose 15,327v at ~0.03 avg weight is a diffuse torso weight, not a tight jiggle group — flesh masking must be re-derived, not taken from that bone. Preset schema already written for Kiriko (breasts Soft Flesh, abdomen Heavy Fat, glutes Glute Jiggle, thighs Memory Foam). |
| 4 | **dForce** [P3] | DAZ 3D | G8F in DAZ Studio | Proprietary, free bundled | $0 | **FETCH-VERIFIED** | Cloth/hair only. Her dForce outfits (the G8F catalogue is full of them) simulate in DAZ Studio; not flesh jiggle. |
| — | Butt bone chains | — | — | — | — | **GAP** | No butt bone. Glutes = region mask only. |

### Kiriko gaps (summary)

1. **Served-GLB morph/JCM state unmeasured** — the inventory reports no morph-target count for Kiriko's served or harness builds. Whether her served GLB carries any morphs/JCMs is UNVERIFIED (not a claim of zero — a missing measurement).
2. **No butt bone** — glutes = region mask only.
3. **Rigify layer not in the GLB** — source blend has Rigify 624 driving Genesis 246; the GLB ships Genesis only. Any Rigify-side face/body tooling must be re-derived from the source blend (local-only, unverifiable on this disk).
4. **Licence unrecorded** — SultryRenders original, no licence in repo records.
5. **OW2 name collision** — the public "Kiriko G8F" packs are a different character; a careless pull would put the wrong face/body on her.

### Kiriko #1 pull — Diffeomorphic DAZ Importer (P1)

**Reasoning:** Kiriko is the cleanest case in the program: she IS stock Genesis 8 Female, so the entire G8F platform fits her 1:1 with no fit risk — and Diffeomorphic is the verified free (GPL-2.0-or-later) tool that carries that platform's morphs, JCMs, expressions and FACS into Blender, where our rigs, our jiggle and our web runtime live. It is also the tool that resolves gap 1: re-importing her through it establishes, from the DAZ side, exactly which morphs/JCMs her served GLB should carry. No other single pull unlocks face + body + deformation for her at once.

---

## §3 — VIELRA

**Identity (from inventory + repo records):** SmutBase, **CC0 1.0 (BBiyagi)**. Served GLB 20,993,740 B (`examples/vielra/Vielra.glb`, sha256 `2e2890c6…`). **1,965 morph targets served — the most of any served GLB** (body.006 alone: 1,744). 57,834 verts / 93,010 tris, 8 meshes, 920-joint rig (`rig.015` × 8 skins), 0 animations, 26 images. Jiggle zones (names only — meshopt file, weight counts pending): breast.L/R, ORG-/DEF-breast.L/R. Source: batch-3 intake .blend — **the author's full source package, all 36 externally linked texture files recovered and resolving**; re-exported in-repo with Blender 5.2.4, morphs preserved (`export_apply=False`), then texture-reduce + meshopt. **No external packs exist for Vielra beyond her own source package** (see below).

### 3a. Face

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own 1,965-morph set (served)** | BBiyagi (via SmutBase) | Vielra herself | CC0 1.0 | $0 | **IN-REPO / FETCH-VERIFIED** (measured in inventory) | The face pack IS her morph set. 1,744 morphs on body.006 alone. Nothing external beats it; nothing external is needed. |
| — | External face/expression pack | — | — | — | — | **GAP** | No external expression set, FACS pack or face-rig pack exists for Vielra. The work is a morph audit (see gap 1), not a download. |

### 3b. Body

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own source package (.blend + 36 textures)** | BBiyagi (via SmutBase) | Vielra herself | CC0 1.0 | $0 | **IN-REPO** | Author's full source package, already recovered and re-exported in-repo (2026-11-10). Body morphs, textures and rig all come from it. |
| — | External body/anatomy pack | — | — | — | — | **GAP** | No G8F pack fits her — she is NOT a Genesis figure (custom 920-joint rig, own topology). DAZ packs do not apply. |

### 3c. Deformation

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own morph set as correctives** | BBiyagi | Vielra herself | CC0 1.0 | $0 | **IN-REPO** — corrective role **UNVERIFIED** | Whether any of the 1,965 morphs are joint-driven correctives (JCM-style) is NOT established — no morph audit exists. They are shape keys in the file; their drivers (if any) were not audited. |
| 2 | **Auto-Rig Pro corrective-shape-key tool** [P12] | Artell / Lucky3D | Blender | GPL | $50 Full / $25 Lite | **FETCH-VERIFIED** — PAID, methods-reference only | The tool-shaped reference IF correctives must be authored for her: corrective shape keys + joints fans. She is a Blender-native rig, so this is the applicable reference (not the DAZ JCM packs). |
| — | External JCM pack | — | — | — | — | **GAP** | No JCM pack exists for a non-Genesis custom rig. Correctives must be authored per her joints. |

### 3d. Jiggle

| Rank | Pack / engine | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **EXea Jiggle on breast.L/R + ORG-/DEF-breast chains** (FREE-TOOLS.md) | asnise | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | She HAS breast chains by name (meshopt — weight counts pending a decoder/Blender read). Bone-spring jiggle is wireable once weights are confirmed. |
| 2 | **Jiggle Physics (naelstrof)** (FREE-TOOLS.md) | naelstrof | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | Verlet alternative on the same chains. |
| 3 | **Blender 5.2 native GN + XPBD flesh build** (FREE-TOOLS.md) | Blender | Dense mesh, per-zone vertex groups | GPL | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | For glutes/belly — no butt-bone names were found on her rig; flesh region masks required. |
| — | Butt bone chains | — | — | — | — | **GAP** (names) | No butt-bone joint names found in her rig (inventory §2.12). Weight counts for her breast chains are also still pending (meshopt) — the chain list is names-only until decoded. |

### Vielra gaps (summary)

1. **No morph audit** — 1,965 morphs served, but which are expressions, which are body shapes, which (if any) are joint correctives is unmapped. A morph-audit lane is the work; no download fills it.
2. **No external pack ecosystem** — she is a custom Blender original; DAZ/Rigify pack catalogues do not apply.
3. **No butt bones (by name)** — glutes = region mask only.
4. **Weight counts pending** — meshopt file; per-joint vertex counts need a meshopt decoder or Blender read.
5. **0 animations** — no real clip; jiggle proof needs a driven pose/clip supplied by the application lane.

### Vielra #1 pull — NONE (her own source package, already in-repo)

**Reasoning:** Vielra is the one model in the five where the perfect pack is already held: BBiyagi's full source package under CC0, with all 36 textures recovered, re-exported in-repo with all 1,965 morphs preserved. There is no external pack that adds anything — she is not Genesis, so the DAZ catalogue does not fit her, and no author-side expression/JCM pack exists publicly. The #1 pull is therefore "no pull": the work is (a) a morph audit of the 1,965 shape keys (expressions vs body vs correctives), and (b) a meshopt-decode/Blender weight read to confirm her breast chains. Pulling anything else would be pulling the wrong base onto the wrong model.

---

## §4 — MAE OKYRA

**Identity (from inventory + repo records):** SmutBase, **CC BY-NC-ND 4.0 (baloonyboi)**. "Mae Okyra OC" (original character). Served GLB 6,563,484 B (`examples/maeokyra/`), converted in-repo from the batch-3 intake .blend (Blender 4.2.3 export, morphs preserved, `export_apply=False`), then texture-reduce + meshopt. **969 morph targets**, 26 meshes, 2 skins used, 8 images, **0 animations**. Rig/joint names were NOT measured in the inventory (not one of the 26 measured rows' joint-name lists — see gap 2).

**Note on a same-name listing:** a "Mae Okyra Sexy Anime" 3D-print listing ($10, by 3D Forge) appears on Cults3d/Thangs. It is an STL print file, not a rig/morph pack, and its relationship to baloonyboi's SmutBase model is unverified — **NOT-RANKABLE as a pack** (different format, different purpose, authorship unlinked). It is listed here only so nobody mistakes it for her pack.

### 4a. Face

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own 969-morph set (served)** | baloonyboi (via SmutBase) | Mae Okyra herself | CC BY-NC-ND 4.0 | $0 | **IN-REPO / FETCH-VERIFIED** (measured in inventory) | The face pack IS her morph set. Same situation as Vielra: nothing external beats it. |
| — | External face/expression pack | — | — | — | — | **GAP** | No external expression set or face-rig pack exists for this OC. Morph audit owed (same as Vielra gap 1). |

### 4b. Body

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own source .blend (batch-3 intake)** | baloonyboi (via SmutBase) | Mae Okyra herself | CC BY-NC-ND 4.0 | $0 | **IN-REPO** | Converted in-repo; morphs preserved. Body, rig and textures come from it. |
| — | External body/anatomy pack | — | — | — | — | **GAP** | Not Genesis; DAZ packs do not apply. No author-side body pack found publicly. |

### 4c. Deformation

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own morph set as correctives** | baloonyboi | Mae Okyra herself | CC BY-NC-ND 4.0 | $0 | **IN-REPO** — corrective role **UNVERIFIED** | No morph audit; whether any of the 969 are joint-driven correctives is not established. |
| 2 | **Auto-Rig Pro corrective-shape-key tool** [P12] | Artell / Lucky3D | Blender | GPL | $50 Full / $25 Lite | **FETCH-VERIFIED** — PAID, methods-reference only | Tool-shaped reference if correctives must be authored for her Blender-native rig. |
| — | External JCM pack | — | — | — | — | **GAP** | None exists for a non-Genesis custom OC. |

### 4d. Jiggle

| Rank | Pack / engine | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Blender 5.2 native GN + XPBD flesh build** (FREE-TOOLS.md) | Blender | Dense mesh, per-zone vertex groups | GPL | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | Ranked first because her bone chains are UNMEASURED — flesh region masks work off the mesh, not the rig, so they do not depend on the missing joint data. |
| 2 | **EXea Jiggle / Jiggle Physics** (FREE-TOOLS.md) | asnise / naelstrof | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) — applicability **UNVERIFIED** | Bone-spring jiggle needs jiggle bones. Her joint names/chains were not measured in the inventory; whether she has breast/butt chains is unknown until a joint-name read is done. Do not wire until measured. |
| — | Measured jiggle chains | — | — | — | — | **GAP** (measurement) | No joint-name/weight data for Mae Okyra in the inventory. |

### Mae Okyra gaps (summary)

1. **No morph audit** — 969 morphs, roles unmapped (expressions vs body vs correctives).
2. **Rig unmeasured** — joint names, breast/butt chains, weighted-joint counts all unknown; a `measure_glb.py` pass on her served GLB closes this.
3. **No external pack ecosystem** — OC, not Genesis; no author-side pack found publicly.
4. **0 animations** — no real clip; jiggle proof needs a driven pose/clip.
5. **Licence is NC-ND** — CC BY-NC-ND 4.0: non-commercial, no derivatives. Logged honestly; per program law, licence never gates a pull-in, but any redistribution/derivative use must be checked against the ND term by the coordinator before it leaves the repo.

### Mae Okyra #1 pull — NONE (her own source .blend, already in-repo)

**Reasoning:** same as Vielra. Her perfect pack is her own author source under CC BY-NC-ND 4.0, already converted in-repo with all 969 morphs preserved, and no external pack fits a non-Genesis OC. The #1 work is measurement, not a download: run the inventory measurer on her served GLB (joint names + chains + weights) and audit the 969 morphs. Any external "pack" pulled for her would be the wrong base.

---

## §5 — MEGAMI

**Identity (from inventory + repo records + MEMORY.md):** SmutBase **Parvati** source, via Western Heart (roster/parvati). Tekken base: **Jun Kazama**. Served build: 52-bone WH rig (three-bodies file; served PP build measures **54 joints, 1 skin** — quote the build, not "Megami's rig"). Served GLB 18,562,548 B (`examples/megami/Megami.glb`), 218,104 verts, 65 embedded textures, meshopt-packed 30.9 MB → 19.5 MB. **Morph count NOW VERIFIED 474** — counted from the Parvati source blend (595,860,144 B, sha `cfc9864a…`; 469 bones, 474 morphs / 475 key blocks incl. base, 55 meshes, 66 objects, 123 packed textures, 0 actions), landed in release `megami-source-parvati-20261116` + PR #194 merged + PR #197 merged. Clothing textures ARE in the source (packed XF/YF02/Tracy/Kayla/GoldenPalace sets) — the old "incomplete" note described the stripped conversion, not the source. Graft line v25: 470-joint Parvati rig, 484,099 verts, body `geometry-5` with **6,664 morph targets** in v25 (7,584 in the served build, 7,616 in pilot2-v5 — quote the build). v25 jiggle zones: lBreast 1,421v / rBreast 1,296v, pectorals 3,183/3,099v, chest.twk 4,610v, pelvis.twk 10,458v, thigh.bend.twk.L/R 7,092/3,829v; **NO glute/butt bone**. Served 52/54-bone rig: NO breast/butt bones at all. Face/glam hub: GNM face, lash v7, afro v2 built on her. Moves: `content/movesets/megami.json` (real moveset content, WH data).

**Name-collision warning (verified this lane):** "Parvati Holcomb for Genesis 8 and 8.1 Female" is a DAZ character of The Outer Worlds' Parvati Holcomb (commissioned by Legofan; CP DAZ Patreon post, **LOGIN-GATED** — join to access). That is a DIFFERENT Parvati. It is NOT our Megami's source and must never be pulled as her pack. Our Parvati is the SmutBase/WH-roster Parvati on a Jun Kazama base.

### 5a. Face

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Parvati source blend — 474 morphs** | SmutBase Parvati via Western Heart | Megami herself | SmutBase intake via WH (see western-heart intake records) | — | **IN-REPO** (release `megami-source-parvati-20261116`, PRs #194/#197) | The face pack IS the source: 474 morphs counted from the blend itself. The gap is now getting them into a shipped build (same gap class as Adri's 557) — not finding them. |
| 2 | **GNM face + lash v7/v8 + afro v2** | In-repo (PP face/glam hub) | Megami | In-repo | — | **IN-REPO** | Face/glam work already built on her. R1 owns expression accuracy (defect 5). |
| 3 | **Diffeomorphic DAZ Importer** [P1] | Diffeomorphic | G8F | GPL-2.0-or-later | $0 | **FETCH-VERIFIED** | Her graft line is DAZ Genesis-based. Diffeomorphic is the path to re-derive G8F expressions/FACS/JCMs into the v25 line from the Genesis side. |
| 4 | **Genesis 3 & 8 Face Controls (FACS)** [P5] | Faux2D / DAZ Originals | G8 | Proprietary | $50.95 | **FETCH-VERIFIED** — PAID, methods-reference only | FACS reference for defect 5, via the Genesis side. |
| — | Parvati Holcomb (Outer Worlds) G8F character | CP DAZ (Patreon) | G8F — different character | Patreon-gated | — | **NOT A PACK FOR THIS MODEL** | Different Parvati. LOGIN-GATED Patreon post. Listed only to prevent a mis-pull. |

### 5b. Body

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Parvati source blend (full source data)** | SmutBase Parvati via WH | Megami herself | SmutBase intake via WH | — | **IN-REPO** (release `megami-source-parvati-20261116`) | 55 meshes, 123 packed textures, clothing texture sets included. Per the owner source-files rule, this IS the body pack — all of it came over with the model. |
| 2 | **Genesis 8 Female base morphs** [P2] | DAZ 3D | G8F | Proprietary DAZ (free base) | $0 | **FETCH-VERIFIED** (base free) — fit **UNVERIFIED** | Her graft line is Genesis-based, but the exact G8F-fit of the Parvati body is not proven from a DAZ-side re-import. Do not apply blind. |
| 3 | **DAZ Autofit + Diffeomorphic shape-key transfer** | DAZ 3D / Diffeomorphic | G8F | Proprietary / GPL-2.0-or-later | $0 | **FETCH-VERIFIED** | Clothing-fit pack via the Genesis side. |
| 4 | **DAZ anatomical elements (Pro bundles)** [P11] | DAZ 3D | G8F | Proprietary | Paid, price unverified | **NOT-RANKABLE** — methods-reference only | Geograft anatomy mechanism. R5/R8 own the depth. |

### 5c. Deformation

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Base G8F pose JCMs (pJCMs) via Diffeomorphic Easy Import** | DAZ 3D / Diffeomorphic | G8F | Proprietary base / GPL-2.0-or-later importer | $0 | **FETCH-VERIFIED** | The corrective layer for the v25 Parvati line. Her served 52/54-bone rig carries no JCMs (no breast/butt bones, game-style rig); the v25 470-joint rig is where correctives live. |
| 2 | **Ultimate Natural Bend Morphs for G8F** [P6] | K.H. Image Studio | G8F | Proprietary | $29.95 | **FETCH-VERIFIED** — PAID, methods-reference only | 98 JCMs/MCMs; thigh/buttock, knee, elbow, neck, scapula. Clean-room target list for her corrective set. |
| 3 | **Auto-Rig Pro corrective-shape-key tool + joints fans** [P12] | Artell / Lucky3D | Blender / Rigify-class | GPL | $50 Full / $25 Lite | **FETCH-VERIFIED** — PAID, methods-reference only | Her v25 rig is Rigify-style (.twk/.bend/.twist/.fk/.ik) — this is the applicable Rigify-side deformation reference. |
| — | Served-rig JCMs | — | WH 52/54-bone rig | — | — | **GAP** | The served game-style rig has no corrective layer and no breast/butt bones. Correctives belong on the v25 line, not the served rig. |

### 5d. Jiggle

| Rank | Pack / engine | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **EXea Jiggle on v25 lBreast/rBreast + chest.twk** (FREE-TOOLS.md) | asnise | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | v25 HAS breast bones (1,421v/1,296v) + a 4,610v chest.twk — bone-spring jiggle is directly wireable on the v25 line. |
| 2 | **Jiggle Physics (naelstrof)** (FREE-TOOLS.md) | naelstrof | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | Verlet alternative on the same v25 chains. |
| 3 | **Blender 5.2 native GN + XPBD flesh build** (FREE-TOOLS.md) | Blender | Dense mesh, per-zone vertex groups | GPL | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | The ONLY route for the served 52/54-bone build (no breast/butt bones) and for glutes on v25 (NO butt bone — pelvis.twk/Hips/thigh region mask). Preset schema already written for v25 (breasts Soft Flesh, chest.twk Soft Flesh, glutes Glute Jiggle, thighs Memory Foam). Note: v25 has **0 animations** — jiggle proof needs a driven pose/clip. |
| 4 | **dForce** [P3] | DAZ 3D | G8F in DAZ Studio | Proprietary, free bundled | $0 | **FETCH-VERIFIED** | Cloth/hair only. Not flesh jiggle. |
| — | Served-rig bone jiggle | — | WH 52/54-bone rig | — | — | **GAP** | No breast/butt bones on the served rig. Bone-spring jiggle cannot run on the served build; flesh build only. |

### Megami gaps (summary)

1. **474 morphs not yet in a shipped build** — the source pull landed the morphs (PR #194/#197); getting them into a shipped Megami build is the open step (same gap class as Adri's 557).
2. **Served rig has no jiggle bones and no correctives** — served 52/54-bone rig is a game rig; all deformation/jiggle work belongs on the v25 Parvati line.
3. **No glute bone on any build** — glutes = pelvis.twk/Hips/thigh region mask on v25, region mask on served.
4. **v25 has 0 animations** — jiggle/collision proof needs a driven pose/clip.
5. **90-vs-66 object discrepancy** (intake record said 90 objects; two independent counts say 66) — open from the source pull; a recount lane owns it, not this lane.

### Megami #1 pull — Diffeomorphic DAZ Importer (P1)

**Reasoning:** the morphs themselves are already in-repo (474, verified), so Megami's #1 pull is not a model pack — it is the tool that restores the layer her served rig lost: G8F expressions, FACS and pose JCMs into the v25 Parvati line, under GPL-2.0-or-later, free. It is the same reasoning as Adri and Kiriko, and for the same reason: the Genesis platform is her base, Diffeomorphic is the only verified free carrier of that platform into Blender, and without it her 474 morphs sit beside the rig instead of driving it. Second priority (not a pull): getting the 474 morphs into a shipped build.

---

## §6 — DA'REE (alternate #5)

**Identity (from inventory + repo records):** SmutBase, **CC BY-SA 4.0 (Samzan)**. Served GLB 14,466,516 B (`examples/daree/`), converted in-repo from the batch-3 intake .blend (Blender 4.2.3 export, morphs preserved, `export_apply=False`), then texture-reduce + meshopt. **108 morph targets**, 53 meshes, 1 skin, 28 images, **1 animation: `rigAction`, 4,201 channels** — the only new intake with a real animation clip (this is why MEMORY.md ranks her 5th). Rig/joint names were NOT measured in the inventory — see gap 2. Author note: Samzan also authored Scarlett, MataraKan and JuniperActias (all SmutBase, CC BY-NC-ND 4.0) — his models share rig conventions (MCH-AUTO-breast, breast_pivot, tweak_breast chains on JuniperActias/MataraKan), which is a lead for Da'Ree's chain audit, not a verified fact about her rig.

### 6a. Face

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own 108-morph set (served)** | Samzan (via SmutBase) | Da'Ree herself | CC BY-SA 4.0 | $0 | **IN-REPO / FETCH-VERIFIED** (measured in inventory) | The face pack IS her morph set — smallest of the five (+alternate), but it is hers and it is in-repo. |
| — | External face/expression pack | — | — | — | — | **GAP** | None exists for this OC. Morph audit owed. |

### 6b. Body

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own source .blend (batch-3 intake)** | Samzan (via SmutBase) | Da'Ree herself | CC BY-SA 4.0 | $0 | **IN-REPO** | Converted in-repo; morphs preserved. |
| — | External body/anatomy pack | — | — | — | — | **GAP** | Not Genesis; DAZ packs do not apply. No author-side body pack found publicly. |

### 6c. Deformation

| Rank | Pack | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Her own morph set as correctives** | Samzan | Da'Ree herself | CC BY-SA 4.0 | $0 | **IN-REPO** — corrective role **UNVERIFIED** | No morph audit. |
| 2 | **Auto-Rig Pro corrective-shape-key tool** [P12] | Artell / Lucky3D | Blender | GPL | $50 Full / $25 Lite | **FETCH-VERIFIED** — PAID, methods-reference only | Tool-shaped reference if correctives must be authored for her Blender-native rig. |
| 3 | **Samzan author-pattern (JuniperActias / MataraKan chain conventions)** | Samzan (via SmutBase) | Samzan's rigs | CC BY-NC-ND 4.0 (those two) | $0 | **FETCH-VERIFIED** (inventory measured those rigs) — applicability to Da'Ree **UNVERIFIED** | Lead only: Samzan's other models carry MCH-AUTO-breast / breast_pivot / tweak_breast chains. If Da'Ree shares the convention, her deformation/jiggle chains follow the same pattern — but her joints were not measured, so this is a hypothesis to check, not a finding. |
| — | External JCM pack | — | — | — | — | **GAP** | None exists for a non-Genesis custom OC. |

### 6d. Jiggle

| Rank | Pack / engine | Author / source | Base | Licence | Price | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Blender 5.2 native GN + XPBD flesh build** (FREE-TOOLS.md) | Blender | Dense mesh, per-zone vertex groups | GPL | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) | Ranked first because her bone chains are UNMEASURED — flesh masks do not depend on the missing joint data. |
| 2 | **EXea Jiggle / Jiggle Physics** (FREE-TOOLS.md) | asnise / naelstrof | Blender bone rigs | GPL-3.0 | $0 | **FETCH-VERIFIED** (via FREE-TOOLS.md) — applicability **UNVERIFIED** | Needs jiggle bones; her joint names/chains were not measured. Do not wire until measured. |
| — | Measured jiggle chains | — | — | — | — | **GAP** (measurement) | No joint-name/weight data for Da'Ree in the inventory. |

### Da'Ree gaps (summary)

1. **Rig unmeasured** — joint names, breast/butt chains, weighted-joint counts all unknown; a `measure_glb.py` pass closes this.
2. **No morph audit** — 108 morphs, roles unmapped.
3. **No external pack ecosystem** — OC, not Genesis; no author-side pack found publicly.
4. **Smallest morph set of the six** — 108 vs Vielra 1,965 / Mae 969 / Megami 474 / Adri 557 (source only). Her distinction is the real animation clip (`rigAction`, 4,201 channels), not morph depth — that clip is her unique asset and the reason she is the alternate #5.

### Da'Ree #1 pull — NONE (her own source .blend, already in-repo)

**Reasoning:** same as Vielra and Mae Okyra. Her perfect pack is her own author source under CC BY-SA 4.0, already converted in-repo with all 108 morphs preserved, and her one-of-a-kind asset — the `rigAction` clip — already ships in the served GLB. No external pack fits a non-Genesis OC. The #1 work is measurement (joint names + chains + weights) and a morph audit.

---

## §7 — OPEN FINDINGS (owner go-ahead 2026-11-16 ~11:25 EST: research stays open)

Anything else found this lane that helps what we are building, ranked the same way (licence + pullability + gap) so the coordinator can wire it in a later round. These are NOT per-model packs — they are adjacent finds that change the build. Paid = methods-reference only.

| # | Finding | Source | Licence | Price | Status | What it is / why it matters |
|---|---|---|---|---|---|---|
| O1 | **Clothes Simulation Plugin for DAZ** (real-time cloth physics, full-body collision incl. body/hips/glutes/thighs/chest) | intenzo (RenderHub) | Not established | Not established | **NOT-RANKABLE** — price/licence not established from its own page this lane (RenderHub listing text read via search snippet only; product page not opened) | Real-time inertial/pendulum clothing physics inside DAZ Studio without dForce; hybrid full-surface Genesis mesh projection + anatomical capsule collision keeps garments out of pelvis/hips/glutes/thighs/chest. Directly adjacent to defect 3 (full-body collision) on the DAZ side and to clothing-fit for the G8 models. Follow-up: open the RenderHub page, establish price/licence, rank it. Do not pull until ranked. |
| O2 | **Hair Simulation Plugin for DAZ** (real-time hair physics, bake support) | intenzo (RenderHub) | Not established | Not established | **NOT-RANKABLE** — same reason as O1 (snippet only, page not opened) | Real-time inertial/pendulum hair physics without dForce; works with polygon/card hair and strand-based hair across Genesis generations. Adjacent to hair jiggle for the G8 models (Kiriko's hair is 84% of her file's verts). Follow-up: same as O1. |
| O3 | **SmutBase (smutba.se) as a platform** | smutba.se | Per-project licences (CC0 / CC BY / CC BY-NC-ND / CC BY-SA seen across our models) | $0 (free downloads per platform description) | **FETCH-VERIFIED** (platform exists; description verified via Scam Detector review + SFMLab crawl article) — per-model project pages **NOT-LOCATED** this lane (no project UUIDs in repo records; web search did not surface Vielra/Mae/Da'Ree project pages) | Independent platform "for artists to share and access 3D resources… models, textures, sceneries, and HDRIs specifically tailored for machinima filmmakers." Our five SmutBase models came from it via batch intake; the in-repo copies are the pullable copies. Any future per-model re-pull needs the project UUID from the intake records first — search alone does not find these pages. Login requirement for downloads NOT established this lane — do not claim LOGIN-GATED without evidence. |
| O4 | **Mustard3D DAZ-outfit import guide (Diffeomorphic workflow)** | mustard3d.eu — https://mustard3d.eu/docs/import-daz-outfits/ | Guide text (free docs) | $0 | **FETCH-VERIFIED** (guide read this lane) | Step-by-step: DAZ Studio Morph Loader Pro → Diffeomorphic Easy Import → convert armature to MHX/Rigify → transfer shape keys (search `pJCM`, `FBM`, `PBM`, `Glut`, `Breast`, `SCR`, `SG`). This is the documented method for the clothing-fit work on Adri/Kiriko/Megami. It also confirms Diffeomorphic handles Rigify conversion — the bridge between the DAZ packs and our Rigify rigs. |
| O5 | **Diffeomorphic 5.2.0 released; Blender 5.2 support** | DAZ forum release thread + GitHub repo | GPL-2.0-or-later | $0 | **FETCH-VERIFIED** | Add-ons v5.2.0 (DAZ Importer, MHX Runtime System, BVH/FBX Retargeter) released for Blender 3.0–5.2; dev version recommended even on 5.1 for bug fixes. Distribution: GitHub repo + Dropbox zips linked from the forum thread + Bitbucket downloads page. Our build lane uses Blender 5.2 — this version is the one to pull. Note: the 5.2 add-on does not yet use Blender 5.2's new dynamic nodes (experimental); dynamics are the same as 5.1 unless set up manually. |
| O6 | **Genesis 8.1 / 9 add a FACS layer out of the box; G8 does not** | DAZ forum (trusted third-party add-ons thread) | — | — | **FETCH-VERIFIED** (forum statement) — second-hand, not DAZ's own page | G8.1 and G9 carry FACS-based facial parameters built in; G8 needs the Face Controls product (P5) for FACS. Relevance: if any G8 model is ever migrated to G8.1/G9, the FACS layer comes free with the base — a migration consideration for Kiriko/Adri/Megami, not a pull. |
| O7 | **Per-character JCM pattern (BioGearZ3D)** | BioGearZ3D (RenderHub) | Proprietary | Paid (RenderHub) | **FETCH-VERIFIED** (method on listings) — PAID, methods-reference only | Every BG3D character ships 23–46 morphs with 23–37 custom JCMs sculpted in ZBrush per character, keyed shins, manual hip/thigh corrections, navel JCMs — baked into body/head. This is the strongest evidence in the lane that the "perfect pack" for a character is a per-character JCM set, not the generic base set. It is the method pattern for Adri/Kiriko/Megami-specific correctives (sculpt per body, slave to the base JCM via DeltaAdd, body morph as 2nd-stage Multiply controller — the DAZ forum documents the exact controller setup). |
| O8 | **Ryselle-Chan free OW2 Kiriko outfit (DeviantArt)** | Ryselle-Chan (DeviantArt) | Free download (DeviantArt) | $0 | **FETCH-VERIFIED** (listing text read) — **NOT A PACK FOR OUR KIRIKO** | Complete rebuild of the Overwatch Kiriko costume in Blender 3.3, fitted for G8F via Transfer Utility. Listed because it is a free, verified G8F clothing-fit worked example (Transfer Utility method) — useful as a clothing-fit method reference, and as the clearest proof of the OW2 name collision. Never apply its morphs/shape to our Kiriko. |
| O9 | **Daz Studio 6 (2026) + Genesis 9 unified figure** | DAZ 3D | Proprietary DAZ; app free | $0 app | **FETCH-VERIFIED** (review, June 2026 release) | DAZ Studio 6.25 (June 4, 2026) ships Genesis 9 unified base mesh, bundled dForce, and bridges to Blender/Unreal/Unity. Relevance: the G8 platform above is previous-generation; G9 is the current base. No G9 migration is proposed here — recorded so a later round can weigh G8-vs-G9 for new pulls. |

### Open-findings gaps (for the coordinator's later rounds)

- O1/O2 need a RenderHub page read (price + licence) before they can be ranked or pulled.
- O3 needs project UUIDs from the western-heart intake records before any SmutBase re-pull can be attempted.
- P8/P9/P10/P11 need their own store pages read (price + contents) before they can be ranked as pulls; they are currently methods-reference only on the strength of being real named products.

---

## §8 — Master ranking (one line per model)

| Model | #1 pull | Licence | Status | The one-sentence reason |
|---|---|---|---|---|
| **Adri** | Diffeomorphic DAZ Importer (P1) | GPL-2.0-or-later | FETCH-VERIFIED | Only verified free carrier of the morph/JCM/expression layer her served GLB lost (557 shape keys, 0 in GLB). |
| **Kiriko** | Diffeomorphic DAZ Importer (P1) | GPL-2.0-or-later | FETCH-VERIFIED | She IS stock G8F — the whole platform fits 1:1, and this is its only verified free carrier into Blender. |
| **Vielra** | NONE — own source package, in-repo | CC0 1.0 | IN-REPO | 1,965 morphs + full source already held; no external pack fits a non-Genesis custom rig. Work = morph audit + weight read. |
| **Mae Okyra** | NONE — own source .blend, in-repo | CC BY-NC-ND 4.0 | IN-REPO | 969 morphs already held; no external pack fits a non-Genesis OC. Work = rig measurement + morph audit. |
| **Megami** | Diffeomorphic DAZ Importer (P1) | GPL-2.0-or-later | FETCH-VERIFIED | 474 morphs already in-repo; Diffeomorphic restores the G8F expression/FACS/JCM layer her served rig lost. |
| **Da'Ree** (alt #5) | NONE — own source .blend, in-repo | CC BY-SA 4.0 | IN-REPO | 108 morphs + the only real clip (`rigAction`) already held; no external pack fits. Work = rig measurement + morph audit. |

## §9 — Cross-model findings (for the Phase-2 synthesis)

1. **One tool unlocks three models.** Diffeomorphic is the #1 pull for Adri, Kiriko and Megami alike — the three Genesis-based models share one platform, one importer, one GPL licence. Wire it once, apply three times.
2. **The other three models need no pull at all.** Vielra, Mae Okyra and Da'Ree are author-original Blender models whose perfect packs are their own source packages, already in-repo under CC0 / CC BY-NC-ND / CC BY-SA. Their work is measurement + audit, not acquisition. Any external "pack" pulled for them would be the wrong base.
3. **The served GLBs lost the deformation layer.** Adri: 0 morphs. Kiriko: morph state unmeasured (gap, not zero). Megami served rig: no JCMs, no breast/butt bones. The deformation packs in this report all live on the DAZ/Blender side, not in the served files — the synthesis must plan a re-derivation step, not a GLB patch.
4. **No butt bone exists on Adri, Kiriko or Megami v25.** Glute jiggle is a flesh region-mask build on all three, per the SquishyFX preset schema. Only Scarlett/Madelyn/Pond (outside the five) have butt chains.
5. **Name collisions are a live mis-pull risk.** "Kiriko" (Overwatch) and "Parvati" (Outer Worlds) are different characters with G8F products under the same names. Both are flagged in the tables; the synthesis/coordination must check character identity before any pull.
6. **Paid references converge on three numbers:** Face Controls $50.95 (FACS), Ultimate Natural Bend $29.95 (98 JCMs/MCMs), Auto-Rig Pro $50/$25 (corrective tooling). Those three are the clean-room spec: our own FACS drivers + our own 98-morph-class corrective set + our own corrective-shape-key tooling.
7. **Licence notes for the coordinator:** Adri + Kiriko licences unrecorded (do not assume); Megami is SmutBase-via-WH intake (see western-heart records); Vielra CC0 (freest); Mae Okyra CC BY-NC-ND 4.0 (ND term — check before any derivative leaves the repo); Da'Ree CC BY-SA 4.0 (share-alike on derivatives). Per program law, licence never gates a pull-in — it is logged honestly here.

## §10 — Living-log findings (fold into `docs/build-a-bitch/realism-stack/REALISM-STACK.md`)

- **What:** Diffeomorphic DAZ Importer v5.2.0 is the #1 pull for Adri, Kiriko and Megami — GPL-2.0-or-later, free, imports G8F morphs/JCMs/expressions/FACS into Blender. **Source:** https://github.com/Diffeomorphic/import_daz (LICENSE read 2026-11-16). **Licence:** GPL-2.0-or-later. **Status:** FETCH-VERIFIED. **Gap:** none on the tool; the gap is the source-blend recovery (Adri) and the served-GLB morph state (Kiriko) it must be run against.
- **What:** Genesis 8 Female base figure + Starter Essentials is free with DAZ Studio and carries body/head morph dials, built-in expressions, 17 visemes and pose JCMs. **Source:** https://www.daz3d.com/blog/making-custom-models-for-3d-printing-with-daz-studio. **Licence:** Proprietary DAZ (free base). **Status:** FETCH-VERIFIED. **Gap:** fit to Adri/Megami unverified (Genesis-style / Genesis-based, not proven stock G8F); direct fit only on Kiriko.
- **What:** Genesis 3 & 8 Face Controls (Faux2D) is the FACS reference for G8 face accuracy — 100+ FACS params, 50 expressions, bone-driven, no morphs. **Source:** https://www.daz3d.com/genesis-3--8-face-controls. **Licence:** Proprietary DAZ store. **Status:** FETCH-VERIFIED, PAID $50.95, methods-reference only. **Gap:** free equivalent is our own FACS action-unit drivers on existing face bones (R1).
- **What:** Ultimate Natural Bend Morphs for G8F is the JCM reference — 98 morphs (thigh/buttock, 4-stage knee, elbow, neck, scapula). **Source:** https://www.daz3d.com/ultimate-natural-bend-morphs-for-genesis-8-female. **Licence:** Proprietary DAZ store. **Status:** FETCH-VERIFIED, PAID $29.95, methods-reference only. **Gap:** clean-room own corrective set in the same five categories.
- **What:** Auto-Rig Pro is the Rigify-side deformation-tooling reference — corrective shape keys, secondary controllers, joints fans. **Source:** https://superhivemarket.com/products/auto-rig-pro. **Licence:** GPL. **Status:** FETCH-VERIFIED, PAID $50 Full / $25 Lite, methods-reference only. **Gap:** our own corrective-shape-key tooling on Rigify.
- **What:** Vielra's perfect pack is her own CC0 source package (1,965 morphs, 36 textures) — already in-repo, no external pull. **Source:** SmutBase/BBiyagi via batch-3 intake; inventory MODELS.md §2.12. **Licence:** CC0 1.0. **Status:** IN-REPO. **Gap:** morph audit (roles of the 1,965) + meshopt weight read.
- **What:** Mae Okyra's perfect pack is her own CC BY-NC-ND 4.0 source .blend (969 morphs) — already in-repo, no external pull. **Source:** SmutBase/baloonyboi via batch-3 intake; inventory MODELS.md. **Licence:** CC BY-NC-ND 4.0. **Status:** IN-REPO. **Gap:** rig unmeasured (joint names/chains) + morph audit; ND term to check before derivatives leave the repo.
- **What:** Megami's morph count is 474, VERIFIED from the Parvati source blend (PR #194/#197); her #1 pull is Diffeomorphic to restore the G8F expression/FACS/JCM layer. **Source:** release `megami-source-parvati-20261116`; https://github.com/Diffeomorphic/import_daz. **Licence:** SmutBase intake via WH / GPL-2.0-or-later (importer). **Status:** FETCH-VERIFIED / IN-REPO. **Gap:** 474 morphs not yet in a shipped build; served rig has no jiggle bones or correctives.
- **What:** Da'Ree (alternate #5, CC BY-SA 4.0 Samzan) holds the only real animation clip among the new intakes (`rigAction`, 4,201 channels) + 108 morphs; no external pull. **Source:** SmutBase/Samzan via batch-3 intake; inventory MODELS.md. **Licence:** CC BY-SA 4.0. **Status:** IN-REPO. **Gap:** rig unmeasured + morph audit.
- **What:** "Kiriko for G8F" and "Parvati Holcomb for G8F" products are DIFFERENT characters (Overwatch Kiriko; Outer Worlds Parvati Holcomb) and must never be pulled as packs for our Kiriko/Megami. **Source:** web search 2026-11-16 (DAZcharm Patreon, Ryselle-Chan DeviantArt, CP DAZ Patreon). **Licence:** n/a. **Status:** FETCH-VERIFIED (as a warning). **Gap:** none — a guardrail, not a gap.
- **What:** Clothes/Hair Simulation Plugins for DAZ (intenzo, RenderHub) are adjacent finds for real-time cloth/hair physics with full-body collision on the DAZ side. **Source:** RenderHub listings (via search snippet). **Licence/price:** not established. **Status:** NOT-RANKABLE — follow-up read of the product pages owed before ranking.

## Sources (all visited 2026-11-16)

- https://github.com/Diffeomorphic/import_daz (repo + LICENSE file — GPL-2.0-or-later verified)
- https://www.daz3d.com/genesis-3--8-face-controls ($50.95)
- https://www.daz3d.com/ultimate-natural-bend-morphs-for-genesis-8-female ($29.95, page opened)
- https://www.daz3d.com/blog/making-custom-models-for-3d-printing-with-daz-studio (G8F free base + free bridge)
- https://www.daz3d.com/daz-to-blender-bridge (free, account-gated)
- https://www.daz3d.com/big-girl-morphs-for-genesis-8-female (price unverified)
- https://www.renderhub.com/lichbyte/lichbyte-expression-library-129-expressions-for-genesis-8 ($24.95)
- https://www.renderhub.com/biogearz3d/bg3d-riley-for-genesis-8-and-8-1-female (per-character JCM pattern)
- https://superhivemarket.com/products/auto-rig-pro ($50 Full / $25 Lite)
- https://mustard3d.eu/docs/import-daz-outfits/ (Diffeomorphic outfit/shape-key workflow)
- https://www.daz3d.com/forums/discussion/689606/diffeomorphic-add-ons-version-5-2-0-released/p2 (v5.2.0 release, Blender 3.0–5.2)
- https://www.daz3d.com/forums/discussion/750926/fixing-corrective-morph-issue-on-merged-geograft-on-diffeomorphic (JCM import behaviour)
- https://www.daz3d.com/forums/discussion/374731/gen-8-pro and https://www.daz3d.com/forums/discussion/comment/7752296/ (anatomical-elements geograft mechanism, Pro bundles only)
- https://digiliner.org/daz-studio-review/ (DAZ Studio free, dForce bundled since 2017)
- https://zonegfx.com/genesis-3-8-face-controls/ and https://zonegfx.com/ig-100-useful-expressions-for-genesis-8-female/ (reposts — membership/login required to see download links)
- https://www.patreon.com/cpdazart/posts/parvati-holcomb-133182425 (Parvati Holcomb — different character, join to access)
- https://www.patreon.com/posts/ow2-kiriko-for-123944832 (OW2 Kiriko morphs — different character, join to access)
- https://www.deviantart.com/dazcharm/art/OW2-Kiriko-Morphs-for-G8F-Rainy-Days-Edition-1168562134 (OW2 Kiriko — different character)
- https://www.deviantart.com/ryselle-chan/art/Free-Download-Kiriko-Overwatch-2-Outfit-933286886 (OW2 Kiriko outfit — different character)
- https://smutba.se (platform; per-model project pages not located — no UUIDs in repo records)
- https://www.scam-detector.com/validator/smutba-se-review/ and https://sfmlab.com/news/the-roblox-scraper-technical-details/ (SmutBase platform description)
- https://docs.blender.org/manual/en/latest/addons/rigging/rigify/rig_types/faces.html (Rigify `faces.super_face`, modular face rig)
- https://github.com/xander-rudolph/game-asset-engine/blob/HEAD/docs/reference/daz-genesis.md (17 visemes on G8/8.1/9; FACS layer on 8.1/9 — second-hand for the viseme count)
- `~/workspace/_squishyfx-native-20261116/inventory/MODELS.md` (all model measurements, bone/weight/zone data)
- `~/workspace/_squishyfx-native-20261116/survey/FREE-TOOLS.md` (jiggle engines — cited, not re-surveyed)
- `~/workspace/physics-playground-pwa/content/models.json` (authors, licences, sources: Vielra CC0 BBiyagi; Mae Okyra CC BY-NC-ND baloonyboi; Da'Ree CC BY-SA Samzan; Megami SmutBase-via-WH; Adri/Kiriko licence unrecorded)
- `~/workspace/_ceiling-100-20261116/CHECKPOINT.md` (program defects, 11:20 EST owner clarification, Megami 474 verified)

## Unverified / not-ranked log (exact reasons)

- **101 Expression Library (G8F)** — real DAZ Originals product, but price/contents not established from its own store page this lane → NOT-RANKABLE.
- **IG 100 Useful Expressions (G8F)** — original Renderosity price/licence not established; repost mirrors require membership login → LOGIN-GATED (reposts) + NOT-RANKABLE (as a pull).
- **Big Girl Morphs for G8F** — real DAZ product; price not established from its own page → NOT-RANKABLE.
- **DAZ anatomical elements / Pro bundles** — mechanism verified (geograft, Pro-bundle-only), price not established → NOT-RANKABLE as a pull.
- **Renderotica genital kits / Zev0 anatomy sliders** — named in DAZ forum threads only; own pages not read → NOT-RANKABLE.
- **Clothes/Hair Simulation Plugins for DAZ (intenzo)** — RenderHub pages not opened; price/licence not established → NOT-RANKABLE.
- **SmutBase per-model project pages (Vielra / Mae Okyra / Da'Ree)** — no project UUIDs in repo records; web search did not surface them → NOT-LOCATED. In-repo intake copies are the pullable copies. Login requirement for downloads NOT established — not claimed.
- **Kiriko served-GLB morph/JCM state** — inventory reports no morph-target count for Kiriko → UNVERIFIED (missing measurement, not a claim of zero).
- **Adri G8F fit / Megami G8F fit** — Genesis-style / Genesis-based, not proven stock G8F → UNVERIFIED until the source blend / DAZ-side re-import proves it.
- **Vielra / Mae Okyra / Da'Ree morph roles** — no morph audit exists → corrective/expression roles UNVERIFIED.
- **Mae Okyra / Da'Ree rig chains** — joint names/weights not measured in the inventory → UNVERIFIED.
- **Adrii_v5.2.blend / Kiriko Blacked.blend** — recorded as "local only"; directories no longer exist on this disk → source blends UNVERIFIABLE this lane.
- **"Mae Okyra Sexy Anime" $10 STL (Cults3d/Thangs, 3D Forge)** — same-name listing; authorship link to baloonyboi's model unverified; STL print file, not a rig/morph pack → NOT-RANKABLE as a pack.
