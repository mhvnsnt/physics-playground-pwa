# Physics Playground — TANDEM INVENTORY

**Date:** 2026-12-05 · **Repo:** mhvnsnt/physics-playground-pwa · **Ref read:** main `e56e31757801ca931d1468c0858a4f38ac95df3c`
**Job:** Boss directive 2026-12-05 — Physics Playground and XXXSL develop in tandem. They share engine, character base, and physics stack. Playground = physics-simulator side (not sports). XXXSL = sports side. Same base, two games. This is the first tandem work: every character in the Playground, the physics attached to her, and the pull list for the shared base.

**How to read the numbers:** every count below is copied from the repo's own records — mainly `content/models.json` (the served registry), `content/character-rig-status.json` (2026-11-03), `docs/build-a-bitch/squishyfx/MODELS-INVENTORY.md` (measured 2026-11-16), `docs/build-a-bitch/models/megami/SOURCE.md` + `CENSUS.json`, `content/on-disk-models.json`, and `HANDOFF.md`. Where two repo records disagree, both are shown and flagged. Where no record exists, it says **Unknown** — nothing is invented.

**Big honest headline:** the physics *system* is built and shared-ready (see §4), but per-character jiggle is mostly **NOT wired** in the served builds. The SquishyFX measured inventory says "None wired" for almost every model. What most characters have today is: a physics *profile or preset on paper*, plus the app-wide defaults. Only a small set has real per-model physics data files. The pull list in §5 is honest about that.

---

## 1. Megami / Parvati — the anchor, verified

Boss's stated numbers: **469 bones, 474 morph targets, 86 textures.**

Repo record (`docs/build-a-bitch/models/megami/SOURCE.md`, census counted from the blend itself, Blender 4.2.23; full record in `CENSUS.json` next to it):

| Boss claim | Repo record | Verdict |
|---|---|---|
| 469 bones | Armature `Parvati`: **469 bones** (GZM widget rig; DEF-* + *.twk + driver bones). Master GLB cross-check: 22 skins × 469 joints | ✅ MATCH |
| 474 morph targets | **475 key blocks on mesh `geometry-5` = base `Basic` + 474 morphs.** "The 474 morphs match the master GLB's morph-target count exactly." | ✅ MATCH |
| 86 textures | Master GLB (`model-blend-master.glb`, 61,156,276 B): **86 images / 71 materials**. BUT the source blend holds **124 images (123 packed + 1 empty `Render Result` buffer)** — 38 more than the GLB (alternate wardrobe sets etc.). Served `Megami.glb` carries only **65 embedded textures** | ⚠️ MATCH for the master GLB; the full source blend has 124 images. Three different files, three different counts — all real |

More Megami facts from SOURCE.md:
- Source lives in **GitHub release `megami-source-parvati-20261116`** (596 MB blend is over the git blob limit): `ParvatiCommission.blend` in 2 parts (314,572,800 + 281,287,344 B), reassembled sha256 `cfc9864a…8612a`; also `ParvatiCommission.rar` (326,033,257 B) and `model-blend-master.glb` (61,156,276 B, sha256 `d0a51630…960`).
- Objects: 66 (55 MESH + 5 LIGHT + 4 EMPTY + 1 ARMATURE + 1 CAMERA). ⚠️ The 2026-10-22 intake record said 90 objects — **24-object discrepancy unresolved, flagged in SOURCE.md itself**. A second independent count (redress lane `blend-inspect.json`) also says 66.
- Meshes include body `geometry-5`, clothing (`Top-1`, `The Choker`, `Bodystocking-1`, `geometry-11`–`geometry-18`), `Flora Hair Genesis 8 Female` (her default hair), `brow10`, `Lashes`, sheer robe `temp`. Her Angel variant has its own afro hair part (from the Western Heart pull records).
- Clothing textures ARE in the source (packed XF / YF02 / Tracy / Kayla / GoldenPalace sets) — the old "clothing textures incomplete" note was about the stripped conversion, not the source. Gap closed 2026-11-16.
- Actions in blend: **none**. Her moves come from Western Heart data: `content/movesets/megami.json` (Jun Kazama base, 52,393 B) + `content/movesets/megami-clips.json`. HANDOFF calls it a "real moveset of 304 moves" (count is HANDOFF's, not re-counted here).
- **Served build gap:** shipped `examples/megami/Megami.glb` (18,653,568 B in repo; SquishyFX measured the same file at 18,562,548 B — small record mismatch, flagged) carries only a **52-bone rig** (SquishyFX counted 54 joints in 1 skin — flagged) and 65 embedded textures, ~311K tris. The full 469-bone / 474-morph source is NOT in the served build yet. Same open gap as Adri's morphs (see §5).
- Other Megami builds on record (SquishyFX inventory, measured 2026-11-16): **v25 graft line** (release `megami-facebody-20261110`, 62,221,612 B, 470 joints, 198 weighted, body mesh alone 6,664 morph targets, hair mesh 384,602 verts = 79% of file, 34 images, 0 animations); pilot2-v5 (59,095,872 B, 470 joints, body 7,616 morph targets); combined-v4 afro line (58,774,425 B, 470 joints); `parvati-full.glb` from the redress workdir (191,604,148 B, on clouddog-storage release, not in this repo).
- Physics attached to Megami: SquishyFX preset exists in two versions — `docs/build-a-bitch/squishyfx/presets/megami-served.json` (3 zones: NO belly, NO cheek; tongue BLOCKED — no tongue surface) and `presets/megami-v25.json` (4 zones: no belly). BodyPhysics wiring exists for both. FSMP bone physics: **not configured** for either. Her `content/profiles/megami.json` is a measurements profile only (5 ft 3.1 in, hip 49.8 in, ~175 lb) — no jiggle block. Jiggle state in served build: **none wired** (SquishyFX inventory).
- Note per the task: her master GLB was re-fetched and hash-verified into the XXXSL repo's downloads — that copy lives on the XXXSL side; this inventory only records it.

---

## 2. Every character — the full table

Sources: **[M]** = `content/models.json` · **[R]** = `content/character-rig-status.json` · **[S]** = SquishyFX MODELS-INVENTORY (measured) · **[H]** = HANDOFF.md · **[D]** = `content/on-disk-models.json` / `docs/all-models-manifest.md`.
"Physics attached" only lists what a repo record actually says. **Defaults** = app-wide defaults only (jiggle stiffness 60 / damping 1.4 / gravity −9.8; softbody XPBD stiffness 12 / damping 0.12 / pressure 0.8) [D].

### 2a. Top five (ranked by HANDOFF, measured 2026-11-16, PR #204)

| # | Character | Model files in repo | Bones | Morphs | Textures | Physics attached (repo record) |
|---|---|---|---|---|---|---|
| 1 | **Adri** | `examples/adri/Adri.glb` 4,199,500 B [M]; `Adri-gp-restored.glb` 14,509,496 B; `Adri_study_phone.glb` 3,244,124 B. Source blend `Adrii_v5.2.blend` local only [R] | 727 (Rigify-pattern, 1 skin; only 189 joints carry weights [S]); hair rigs 89+57 [R] | Source: 557 shape keys, 52 blendshapes [H]. **Served GLB: 0 morph targets** [S] — the gap HANDOFF calls "fix first" | Served GLB 20 images [S]; source blend 44 materials / 106 images [R] | **Richest physics of any character.** SquishyFX preset `presets/adri.json` (41,634 B, 6 zones); BodyPhysics wiring: FSMP configured (Adri-only: `adri-fsmp.xml`, cheek lattice, tongue SDF, teeth SDF probes, CBPC), XPBD 14 capsules; gap: no `bone` block — JiggleEngine on defaults. Mouth/tongue bone-driver physics (txTongue* drivers, lip/chin correction bones). BUT SquishyFX inventory (2026-11-16) says soft-body jiggle "None wired" in the served build — preset exists, live wiring was still landing. No glute bone exists — glutes from pelvis/thigh weights |
| 2 | **Kiriko (original, SultryRenders)** | `examples/kiriko/Kiriko.glb` 5,286,424 B [M]; `Kiriko_full.glb` — ⚠️ byte-identical duplicate of Kiriko.glb, the real 39,333,284 B full-textured build was never in the repo [M]; `Kiriko_study_phone.glb` 23,009,588 B. Source `Kiriko Blacked.blend` + textures 169 MB, local only [R] | Genesis 246 per skin × 4 skins [S]; Rigify 624 also recorded [R] (two rigs in source) | Unknown in served records (not stated) | Served 14 images [M]; phone GLB 29 materials / 30 textures [R] | SquishyFX preset `presets/kiriko.json` (5 zones, bone-tuned; FSMP not configured). Profile `content/profiles/kiriko.json` carries the defaults explicitly (jiggle 60/1.4/−9.8, XPBD 12/0.12/0.8) with `jiggle_chains_in_rig: null` — chains NOT measured by that lane [S]. Full DAZ jiggle bone names present in rig (l/rBreast, Areola, Nipple, Pectoral) [S]. Real clips: KirikoIdle + KirikoWalk (UAL retargets) [M] |
| 3 | **Vielra** | `examples/vielra/Vielra.glb` 20,993,740 B [M] | 920 (`rig.015` × 8 skins) [S] | **1,965 morph targets served** (body mesh 1,744) [M][S] | All 36 external texture files recovered + relinked 2026-11-10 [M]; image count in GLB not stated | SquishyFX preset `presets/vielra.json` (6 zones; no bone block — defaults; FSMP not configured). Jiggle: none wired in served build [S]. 0 animations |
| 4 | **Mae Okyra** | `examples/maeokyra/MaeOkyra.glb` 6,563,484 B [M] | 2 skins used; bone count not stated in [M] (Unknown) | **969 morph targets served** [M][H] | 8 images [M] | SquishyFX preset `presets/mae-okyra.json` (3 zones only: glutes/belly/cheek — no breast/thigh zones; no bone block; FSMP not configured). Jiggle: none wired [S-era record]. 0 animations. Source wart: 2 orphan shape keys deleted by Blender on load — source defect, disclosed [M] |
| 5 | **Megami / Parvati** | see §1 | source 469 / served 52 | source 474 / served Unknown (not stated for served GLB) | master GLB 86 / blend 124 / served 65 | see §1 |
| Alt-5 | **Da'ree** | `examples/daree/Daree.glb` 14,466,516 B [M]; also `LAFAN1_walk1_DaRee.v3.glb` 14,568,068 B and `hook_hands_DaRee.v3.glb` 14,545,720 B in repo | **1,399 bones** [H]; served skin count not split in [M] | 108 morph targets [M][H] | 28 images [M] | SquishyFX preset `presets/daree.json` (6 zones; no bone block — defaults; FSMP not configured). **Real animation clip** in source (rigAction, 4,201 channels) [M][H]. Jiggle wired state: not stated as wired |

### 2b. Western Heart fighters served in the Playground

| Character | Model file (repo) | Bones | Morphs | Textures | Physics attached (repo record) |
|---|---|---|---|---|---|
| **Scarlett** | `examples/scarlett/Scarlett.glb` 22,025,596 B | ⚠️ CONFLICT: [M] says 251-bone deform-only rig; [S] measured the served file at **1,111 joints** (full control rig), 247 weighted; [R] also says Rigify 1,111 | [M] 17 morphs | 16 embedded [M] | Profile named in [M] but `profiles/scarlett.json` is measurements only [S]. SquishyFX preset `presets/scarlett.json` exists (small, 2,414 B). **Best breast/butt chains in the set** [S]: DEF-breast.L/R + .001/.002/.003 chains, Butt_L/R + .001–.004, thigh chains. Jiggle: none wired [S] |
| **Madelyn** | `examples/madelyn/Madelyn.glb` 7,444,140 B; `madelyn_phone_decoded.glb` 1,686,784 B | ⚠️ CONFLICT: [M] says restored to 170 joints; [S] measured served file at **522 joints**, 170 weighted | ⚠️ [M] says 153 restored (92 body + 61 face); [S] measured **0 morph targets in the served file** | 16 unique embedded [M]; phone decode 3 images [S] | Preset `presets/madelyn.json` exists (2,071 B). 3-segment breast chains (LeftBreast1/2/3) + buttock chains measured [S]. Jiggle: none wired [S]. Profile file is measurements only |
| **Pond** (source: Tsuyu Asui) | `examples/pond/Pond.glb` 12,233,228 B; + study/UAL phone variants | 224-bone original rig [M][S] (176 weighted) | Unknown (not stated) | 10 embedded images, 8 meshes [M] | Physics profile `content/profiles/pond.json` exists — [M] flags "re-check against new rig — refresh pending". 4-segment breast chains + Butt/Butt2 chains measured [S]. 3 anims: PondIdle, PondStep, PondWalk [S] |
| **Ryusan** (source: Mina Ashido) | `examples/ryusan/Ryusan.glb` 2,121,260 B | 73-bone re-rig **with breast bones — chest jiggle chain live** [M] | Unknown | ⚠️ **0 embedded textures** in game file — defect flag, WH fix lane baking textures, refresh pending [M] | Jiggle chain live per [M] (one of only two fighters where a record says "live"). Moves: `content/movesets/ryusan.json` (Lucky Chloe base). Profile `profiles/ryusan.json` exists |
| **Tobi** (source: Miruko) | `examples/tobi/Tobi.glb` 4,119,856 B | 73-bone re-rig **with breast bones — chest jiggle chain live** [M] | Unknown | 6 embedded [M] | Jiggle chain live per [M]. Moves: `content/movesets/tobi.json` (Hwoarang base, 698 moves per [M]). Profile exists. Pre-fix seam-split verts flagged — refresh pending [M] |
| **Menajerii** (source: Vixen) | `examples/menajerii/Menajerii.glb` 14,008,816 B | 52-bone rig, 28 meshes, ~403K tris [M] | Unknown | ⚠️ **0 embedded textures** — owner-flagged 2026-10-23, WH fix lane, refresh pending [M] | Profile exists; no jiggle record beyond defaults. Moves: `content/movesets/menajerii.json` (Roger Jr. base) |
| **Chatur** (source: Rahkasa, Oversoul spirit body) | `examples/chatur/Chatur.glb` 2,032,456 B | 52-bone rig, ~59K tris [M] | Unknown | 5 embedded [M] | **"Heavy-mass physics profile"** [M] — profile `profiles/chatur.json` exists. Moves: `content/movesets/chatur.json` (True Ogre base). WH audit verdict on rig: OK [R] |

### 2c. The intake ten (each has a REAL physics profile with jiggle + softbody + ragdoll numbers)

These ten carry the small physics-format profiles in `content/profiles/` (jiggle stiffness/damping + per-chain sizes, softbody XPBD, ragdoll friction/mass/restitution) — the cleanest per-character physics data in the repo. Example (Essi): jiggle stiffness 54, damping 1.3, chain sizes breast 1.25 / butt 1.85 / thigh 1.75 / belly 1.05 / hair 1.1 / skirt 1.3; softbody stiffness 10, damping 0.12, pressure 0.9; ragdoll friction 0.6, massScale 1.05, restitution 0.22.

| Character | Model file (repo) | Bones | Morphs / shape keys | Textures | Physics brief (from [M] notes) |
|---|---|---|---|---|---|
| **Essi** | `examples/essi/Essi.glb` 13,553,112 B | 542-bone dual rig | 271 shape keys in source | Unknown | Hip/thigh spring fit at high soft-tissue mass; jester outfit cloth chains. Profile `essi.json` (real physics format, quoted above) |
| **Poppy** (fan model, LoL yordle — flagged as fan model in [M]) | `examples/poppy/Poppy.glb` 11,880,752 B | 465 | 308 shape keys in source | Unknown | Low-mass spring profile — light/petite contrast case vs Essi |
| **Qhala** (serpentine cobra-girl) | `examples/qhala/Qhala.glb` 4,931,052 B; `Qhala_complete.glb` 3,393,316 B (143 morph targets, 3 anims, 9 images [M]); `Qhala_ual_phone.glb` | Source rig 2,237 bones (control+deform); GLB ships deform rig only | 136 shape keys (thicc, belly size, waist slim); complete build 143 morph targets | Complete build 9 images | **Non-humanoid ragdoll + long-chain spring case** — the ragdoll/spring stress test. Profile `qhala.json` (physics format) + a measurements profile under the same name in the bios set |
| **O'rn** | `examples/orn/Orn.glb` 21,076,032 B | 482 (460 body + 22 cape) | 78 shape keys in source | Unknown | Largest/heaviest of the ten: **high-mass ragdoll, collision impulse + joint-limit stress case** |
| **MrSmith** (male — existing, keep-only per repo collection rule) | `examples/mrsmith/MrSmith.glb` 11,378,720 B | 677 (609 deform + 68 metarig) | 142 DAZ-style corrective morphs | Source textures fully external, packed at conversion (count Unknown) | Profile `mrsmith.json` (physics format) |
| **KirillVolkov** (male, keep-only) | `examples/kirillvolkov/KirillVolkov.glb` 8,785,480 B | 742 single rig | 10 shape keys | Unknown | Profile exists (physics format) |
| **Baigo** (male, keep-only) | `examples/baigo/Baigo.glb` 7,338,584 B | 651 | 18 shape keys | Unknown | Profile exists (physics format) |
| **Lestya** (206 cm) | `examples/lestya/Lestya.glb` 4,624,352 B | 779 | 3 shape keys | Unknown | Only one of the ten with **real multi-frame actions in source**, kept in GLB |
| **BioFemale** (SultryRenders Halloween Bio Female) | `examples/biofemale/BioFemale.glb` 11,462,272 B | Genesis 8 Female + Rigify, 869 | 423 DAZ HD morphs | Source textures fully external, packed at conversion (count Unknown) | Profile exists (physics format) |
| **Succubus** | `examples/succubus/Succubus.glb` 12,721,744 B | 586 (557 body + 17 tail + 12 wings) | 331 shape keys | 94 source images | Profile exists (physics format). Tail + wing bones = extra spring-chain material |

### 2d. Batch-3 intake + later served builds (2026-11-09/10 records in [M])

| Character | Model file (repo) | Bones | Morphs | Textures/images | Physics / notes |
|---|---|---|---|---|---|
| **Astra** | `examples/astra/Astra.glb` 7,319,652 B (served); source phone file 29,632,116 B | Rigify 1,099 (1,413 total) [R] | **1,449 morph targets served** | 0 images — untextured model [M] | 4 AUTHORED clips in `astra_animated.glb` [R]; 4 anims in served build [M]. Profile `profiles/astra.json` is measurements format |
| **Daldri** | `examples/daldri/Daldri.glb` 3,863,112 B (from 31,740,268 B phone file) | Unknown in [M] served note | **117 morph targets preserved** | 13 images, 31 meshes | **Real baked jiggle data file exists:** `docs/daldri-jiggle-2026-11-03.json` — Verlet spring-damper bakes per chain: breast.L/R (stiff 45, damp 1.2, max 6.55°, 4-bone chains incl. areola/nipple), cheek.L/R (50/1.3), thigh.L/R (65/1.6), belly via tweak_spine (55/1.5). Plus `docs/daldri-wiring-report-2026-11-03.md`. 0 anims in served build. [R] (2026-11-03) listed Daldri as not-on-disk — superseded by the 2026-11-09 served build |
| **Conduit** | `examples/conduit/Conduit.glb` 6,180,488 B (from 44,804,972 B) | preserved from source, count not stated | ⚠️ WORKING version: source shape keys NOT baked; finished 100% version still owed [M] | 44 images, 10 meshes | 0 anims. Profile `conduit.json` exists. [R] not-on-disk note superseded 2026-11-09 |
| **Melanie Hazelton** | `examples/melanie/Melanie.glb` 19,897,096 B (rebuilt 2026-11-10, lossless) | 436 (`LBF RIG`) + hair rigs 4/4/8/39 [S] | Unknown | **All 64 source images** incl. Fabric_Emissive [M]; hair ~304K verts [S] | Breast/butt bone names present [S]. Animation clip pair-verified vs source [M]. 2026-11-09 reduction had broken her textures; 11-10 rebuild fixed it |
| **Kasumi** | `examples/kasumi/Kasumi.glb` 19,534,936 B (rebuilt 2026-11-10, lossless) | 875 (`Kasumi_rig` × 64 skins) [S] | rig/morphs pair-verified vs source [M]; count not stated | Source export 45,008,308 B; textures shredded by first reduction, fixed in rebuild [M] | Breast/Butt + ORG/DEF variants in rig [S]. No jiggle profile found [S] |
| **Chun-li Summer** | `examples/chunli-summer/ChunliSummer.glb` 9,007,236 B in repo (phone record 18,728,556 B) | Unknown | ⚠️ WORKING version: morphs not baked; 100% version owed [M] | 13 meshes, 26 images | 0 anims. "Summer version only, never Thick" [M] |
| **Hara** | `examples/hara/Hara.glb` 21,631,352 B | 402-bone MHX rig + 48-bone mask rig | **4,403 morph targets — biggest morph count served** | 24 images | ⚠️ NO breast/butt joint names in rig [S] — jiggle zones would need region masks. Mask mesh is most of the file (238,377 verts). 0 anims |
| **Juniper Actias** | `examples/juniperactias/JuniperActias.glb` 23,667,392 B | 1,476 (DAZ metarig carries no skin) | 400 morph targets | 49 images | MCH-AUTO-breast + tweak_breast chains present [S]. Source's 9 actions are all single-frame poses — no clip [M] |
| **Matara Kan** | `examples/matarakan/MataraKan.glb` 18,754,540 B | 1,131 (+ 88-bone DAZ metarig, no skin) | 86 morph targets | 38 images (UDIM sets all packed) | MCH-AUTO-breast chains present [S]. 0 anims |
| **Lizzy** | `examples/lizzy/Lizzy.glb` 3,806,016 B | 686 | 63 morph targets | 18 images | breast.L/R present [S]. Materials rebuilt from Cycles bakes after exporter broke them [M]. 0 anims |
| **Grussy** | `examples/grussy/Grussy.glb` 3,505,608 B | **Two rigs: 536-bone exo rig + 502-bone body rig** | 4 morph targets | 9 images | BreastBase + Breast1/2/3 chains on both rigs [S]. 1 anim (MouthAction — static pose, no real motion clip exists) [M] |
| **Desert Gobbo** (non-humanoid edge case) | `examples/desertgobbo/DesertGobbo.glb` 4,458,544 B | 1,061 (+ 5-bone camera dolly rig) | 2 morph targets | 7 library textures NOT in package — placeholdered [M] | Breast-named bones on a goblin rig [S]. 2 anims (pose + camera dolly) |
| **Reptilian / Alien Woman** | `examples/reptilianalienwoman/ReptilianAlienWoman.glb` 3,125,400 B | 706-joint Rigify, only 37 weighted joints [S] | 0 morph targets | ⚠️ Only 2 of 7 packed source textures survived export; Lizard Skin maps lost in material conversion [M] | DEF-breast.L/R measured (588v/681v), no butt bone [S]. 0 anims |

### 2e. Bases, phone-clip builds, and animation-library rigs

| Character | File | Bones | Morphs | Textures | Notes / physics |
|---|---|---|---|---|---|
| **GoldenThumbs Feminine Humanoid Base** | `examples/goldenthumbs/goldenthumbs_phone_clip.glb` 876,948 B | Rigify finish 706 (160 DEF) [R]; ⚠️ [D] held-back note says the local base is "0 bones, UNRIGGED in practice" — records conflict by file version | 0 (base mesh only) | None (no materials in source) [R] | Pose test 8/8 PASS + IK PASS [R]. Base mesh for building on — no hair in base |
| **Studio Female (Blender Studio)** | `examples/studio-female/studio_female_clip.glb` 3,531,488 B | Rigify 706, body + 2 eyes skinned [R] | Unknown | 1 plain material, no textures [R] | AUTHORED step-sway clip frames 1–85 [M] |
| **Build-A-Bod Female** | `examples/buildabod/buildabod_phone_clip.glb` 1,682,040 B | 174 | Unknown | 0 materials/images in clip [M]; full phone GLB 32 MB local only [R] | AUTHORED step-sway clip [M] |
| **Lae'zel** | `examples/laezel/laezel_real.glb` 4,756,452 B (served) | BG3 Female Rig 417 (phone GLB 418 skin joints) [R] | Unknown | ⚠️ Original textured; phone copy clay/procedural — 101/119 textures missing in local copy [D] | **REAL clip**: frames 1–501 in blend, excerpt 1–150 served; 48 actions in source file [R]. Physics: LIVE DEFAULT profile applied 2026-11-03 (`profiles/laezel.json`) [M] + served biomechanics lab (pulse, breath, fluids, organ proxies) [M] |
| **Jessy 2.0** | `examples/jessy/jessy_phone.glb` 14,802,848 B in repo ([M] record says 15,701,368 B — flagged) | Rigify 525 + metarig 104 [R][M] | Unknown | One creator texture path missing in source download (skin normal map) [R] | 7 actions, all 0 frames — no real motion [R]. Defaults only |
| **Yeah!-Chan (gal)** | `examples/yeahgal/yeahgal_phone.glb` 4,818,840 B | 74 | Unknown | Unknown | 12-frame action only [M]. Defaults only. (Yeah boy file also exists — existing male, keep-only, NOT a menu character [D]) |
| **Spooki** | `examples/spooki/spooki_phone.glb` 3,385,620 B in repo ([M] record 2,706,916 B — flagged) | Armature 284 | Unknown | Unknown | 0 actions [D]. Defaults only |
| **Wolf (women's)** | `examples/wolf-womens/wolf_womens_phone.glb` 3,342,616 B | ⚠️ GLBs 0 skins / 0 animations (static Sketchfab exports); rig works in Prisma 3D per owner firsthand [R] | Unknown | 8 textures in women's zip [R] | Derivative carries AUTHORED_idle_60 [R]. Skinned clip still owed [M] |
| **Wolf (werewolf)** | `examples/wolf-werewolf/wolf_werewolf_phone.glb` 6,650,388 B | Same static-export caveat; derivative has 1 skin [M] | Unknown | 8 images [M] | AUTHORED_idle_60 [M] |
| **UAL Mannequin (Quaternius)** | `content/animations/ual_standard.glb` | Rigify DEF- rig (count not stated) | Unknown | Unknown | **46 animation clips** (walk, dance, punch, swim, sit, spells) — retarget source for the whole cast [M] |
| **KayKit Knight** | `content/animations/kaykit_knight.glb` | 41 joints | Unknown | Unknown | **76 embedded animation clips** [M] |
| **Business Man (Quaternius)** (male, existing) | `content/animations/business_man.glb` | Shared Quaternius rig (count not stated) | Unknown | Unknown | 24 clips, modular 4 skinned meshes [M] |
| **Piranha Plant** (fan character) | `examples/piranha-plant/PiranhaPlant.glb` 20,382,992 B in repo | Auto-Rig Pro pruned to **117-bone deform skeleton**, renamed to the PWA humanoid map (22/22 core bones) [M] | 20 of ~40 source shape keys kept (rest were on dropped accessory meshes) [M] | 11 of 22 packed source textures embedded (other 11 = alternate outfits not shipped) [M] | Head petals are real deform bones — **spring on the profile's hair chain** [M]. Real baked animations: FlipMocap (owner's flip-video mocap retarget) + UAL_Idle / UAL_Walk [M]. Physics profile `piranha-plant.json` exists |

### 2f. Named but no served model in the registry

| Name | What exists | Status |
|---|---|---|
| **Ann** | Bio `docs/bios/ann.md` + profile `content/profiles/ann.json` | No entry in `content/models.json`, no `examples/ann/` dir — **no served GLB found. Unknown** |
| **Lae'zel (futa variant)** | Bio + profile `lae-zel-futa.json` | Variant record only; served model is the female Lae'zel above |
| **Rahkasa** | Bio (625 B stub) + profile; she is also Chatur's source model | Her own served build: `examples/rahkasa/Rahkasa.glb` 3,371,816 B (from 51,012,464 B phone file), 2 meshes, 6 images, 0 anims [M] — listed in models.json after Chatur group |
| **Honeybebou** | Parked per HANDOFF (Genesis 8 Female, carries a look: green tongue/pink edges, face paint, curly hair, collar, braces) | Parked — everything saved in repo + release per HANDOFF; no served GLB entry read in this pass. **Counts Unknown** |

Props and environments in the registry (NOT characters, listed so nobody miscounts the cast): Halloween toys HTST, Overwatch plugs, Speculum, Fusta, CandyShop candycorn, Cum Geometry v3, AnalHook, Milking machine v1.03, Town square lot (environment). `examples/` also holds dirs with no registry entry read this pass: `environments/`, `toys/` (BaseballBat_phone.glb), `mrsmith` etc. already covered. Bios exist for 29 names in `docs/bios/` — every bio name maps to a character above except Ann (2f).

**Cast count (served registry, characters only):** 8 Western Heart / core (Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur) + Adri + Kiriko (+duplicate) + intake ten + Lae'zel, Jessy, Yeah-gal, Spooki, 2 Wolves, 3 bases (GoldenThumbs, Studio Female, Build-A-Bod) + batch-3 thirteen (Astra, Daldri, Conduit, Melanie, Kasumi, Chun-li Summer, Vielra, Mae Okyra, Da'ree, Reptilian, Grussy, Desert Gobbo, Lizzy, Hara, Matara Kan, Juniper Actias, Rahkasa) + Piranha Plant + 3 animation-library rigs = **~55 character entries** in `content/models.json`. Exact count depends on whether bases/anim-rigs/duplicates count — the registry itself is the authority.

---

## 3. Per-character physics data — where it actually lives

1. **SquishyFX presets** (`docs/build-a-bitch/squishyfx/presets/`) — only 8 characters + 1 combo: `adri.json` (41,634 B), `kiriko.json`, `megami-served.json`, `megami-v25.json`, `vielra.json`, `mae-okyra.json`, `daree.json`, `scarlett.json` (2,414 B), `madelyn.json` (2,071 B), `three-bodies.json`. These feed the BodyPhysics wiring (`docs/build-a-bitch/body-physics/wiring/<model>.json`).
2. **Physics-format profiles** (`content/profiles/*.json`, ~700–1,100 B with jiggle/softbody/ragdoll blocks) — the intake ten + Piranha Plant (essi, poppy, qhala, orn, mrsmith, kirillvolkov, baigo, lestya, biofemale, succubus, rahkasa, piranha-plant). The other ~30 profile files are **measurements profiles** (height/bust/waist/hip/weight from mesh volume) — useful mass data for the shared base, but they are NOT jiggle configs.
3. **Kiriko's profile** carries the app defaults written out (60/1.4/−9.8, XPBD 12/0.12/0.8) with chains explicitly unmeasured.
4. **Daldri's baked jiggle** (`docs/daldri-jiggle-2026-11-03.json`) — real per-chain Verlet spring-damper numbers (quoted in §2d). One of the only *baked* per-character physics files.
5. **Ryusan + Tobi** — breast-bone re-rigs with "chest jiggle chain live" per models.json.
6. **FSMP (Bullet bone physics)** — configured for **Adri only**. Every other model reports `fsmp: 'not-configured'` until per-model XML + assets exist. The BodyPhysics README is explicit: "Never invent an XML."
7. **App defaults** [D]: jiggle stiffness 60, damping 1.4, gravity −9.8; softbody XPBD stiffness 12, damping 0.12, pressure 0.8. Rule in the record: per-character profiles are NEVER auto-applied — the owner confirms per character in a preview first.
8. **Mass data for all**: `docs/build-a-bitch/biology-runtime/mass-models.json` (127,025 B) + the measurement profiles give per-character volume/weight estimates (method: mesh cross-section volume × 950–1050 kg/m³ density).

---

## 4. The shared physics stack (what both games would share)

Root runtime (no-build static PWA, served as-is):
- `index.html` (23,287 B), `app.js` (22,827 B), `lab.js` (32,777 B), `model-viewer.js` (25,147 B), `local-models.js` (7,624 B), `styles.css` (26,089 B), `sw.js` (6,122 B, service worker / cache), `manifest.json` (576 B).

Physics + rig core (`lab/core/` — the real shared engine):
- `lab/core/body-physics.js` (35,361 B) — **BodyPhysics, the ONE always-on layer.** Fixed step order every frame: mocap pose → FSMP → SquishyFX (incl. JiggleEngine) → XPBD skin step → containment clamp. One `poke()` fans out to all layers. Enforces "physics never off": a clip with `physicsOffFrames > 0` is a FAILED proof.
- `lab/core/squishyfx.js` (62,316 B) — SquishyFX surface jiggle/ripple/slap (Verlet lattice on native topology; zones from the mesh's own skin weights; region masks where no bone exists). The hard-required layer.
- `lab/core/jiggle-engine.js` (8,723 B) — JiggleEngine bone-chain springs (breast/butt/thigh/belly/hair/tail/skirt by bone-name regex). Created only inside SquishyFX — never a second engine.
- `lab/core/fsmp.js` (15,440 B) — FSMP Bullet rigid-body bone chains + cheek lattice + tongue SDF (assets in `docs/build-a-bitch/ceiling/w10/`, GPL-3.0 license carried). Adri-only assets today.
- `lab/core/xpbd.js` (4,976 B) + full XPBD skin solver in `docs/build-a-bitch/ceiling/w8w9/xpbd-skin.mjs` / `xpbd-core.mjs` — self-collision, capsule contacts, SDF contacts, friction.
- `lab/core/contact-rig.js` (39,657 B) + `contact-rig-jolt.js` (46,848 B) + `jolt-loader.js` — contact/ragdoll rig on Jolt; `rapier-loader.js` also present. `contact-bvh.js` (17,700 B) — BVH contact.
- `lab/core/rig.js`, `humanoid.js` (canonical humanoid bone map), `model-prep.js`, `model-restore.js`, `anim-stack.js`, `moveset.js`, `fight-ai.js`, `face.js` + `face-landmarker.js`, `capture.js`, `viewer-camera.js`.
- Lab layer (`lab/`): `lab-jiggle.js` (13,177 B), `lab-contact.js`, `lab-body-loop.js`, `lab-biomech.js`, `lab-biology.js` (30,584 B), `lab-buildabitch.js`, `lab-fight.js`, gameplay-* modules (physics, pushout, touch, haptics, world…), plus the menu/UI stack.
- Biology runtime (`docs/build-a-bitch/biology-runtime/`): `body-state.mjs` (49,979 B), `deformation.mjs`, `mass-models.json`, `materials.mjs`, `tissue-response.mjs`, `organ-reactivity.mjs`, `emission-patterns.mjs`, `fluid-appearance.mjs` — the mass/material/deformation data layer under the physics.
- Blender side: `docs/build-a-bitch/body-physics/blender/bake_body_physics.py` + SquishyFX GN tree (`squishyfx/blender/sqfx_jiggle_v2.blend`, 120 nodes) — bakes the same per-model params to MDD + JSON. FSMP/XPBD have no Blender equivalent (runtime-only).
- Animation: vendored Motion-Matching TS port + `tools/motion-matching/` (orangeduck, MIT, pinned commit — the only other SOURCE.md in the repo), CMU mocap retargets, UAL/KayKit clip libraries, `content/animation-library.json`, movesets for the 6 WH fighters with real Tekken-base data (megami, pond, ryusan, tobi, menajerii, chatur).
- Tests (`tests/`): `xpbd.test.mjs`, `rig.test.mjs`, `biology-runtime.test.mjs`, `biology-organs.test.mjs`, `biology-wiring.test.mjs`, `mass-model.test.mjs`, `mocap.test.mjs`, `moveset.test.mjs`, `fight.test.mjs`, `face.test.mjs`, `faceparams.test.mjs`, `model-restore.test.mjs`, `gameplay.test.cjs`, `perf-groups-wiring.test.mjs`, `play-boot-pick.test.mjs`, `layout-overlap.test.mjs`, `capture.test.mjs`, `syntax.test.mjs` + `tests/roster/`, `tests/scaling/`, `tests/toolchain/`.
- Character data layer: `content/models.json` + `models-data.js` (registry), `content/profiles/` (42 files), `content/movesets/`, `content/character-rig-status.json`, `docs/ik-retarget-map.json` (21-job canonical bone map [D]).

---

## 5. PULL LIST — into the shared base (ranked)

Ranking logic: (a) source data complete in-repo or in a named release, (b) physics data actually exists per-character, (c) morphs/bones survive in a build XXXSL can use, (d) fewest known defects.

| Rank | Pull | Why | Missing / blocked |
|---|---|---|---|
| 1 | **The physics stack itself** (`lab/core/body-physics.js` + squishyfx + jiggle-engine + xpbd + contact-rig/jolt + humanoid map + biology-runtime mass/materials) | It is already built as ONE shared layer with an always-on rule and tests. This is the tandem engine — both games plug characters into it | FSMP assets are Adri-only; XPBD Blender bake doesn't exist (runtime-only) — fine for a runtime-shared base |
| 2 | **Megami / Parvati — SOURCE build** (release `megami-source-parvati-20261116`: master GLB 61 MB, 469 bones, 474 morphs, 86 images; blend 596 MB) | The anchor character. Counts verified two independent ways (census + redress-lane inspect). Full clothing textures packed. Presets exist for served + v25 builds. Master GLB already re-fetched into XXXSL downloads (XXXSL side) | A served-format build carrying the full 469 bones / 474 morphs does **not exist yet** — the in-repo served GLB is the 52-bone cut. Building that full build is the work, not a pull. v25 graft build (62 MB, 470 joints, 6,664 body morphs) is release-only, not in git. Blend is release-only (over blob limit) |
| 3 | **Adri** (served GLB in repo + SquishyFX preset + FSMP assets + tongue/mouth physics) | Only character with FSMP configured; richest physics data in the project; preset is the tissue-parameter reference (STAR params) for tuning everyone else | **Source blend is local-only and its recorded path no longer exists on disk** [S] — source survival risk. Served GLB has **0 of her 557 source shape keys** — morph wiring is the known #1 gap [H]. No glute bone (region-mask workaround documented) |
| 4 | **The intake ten as a physics test set** (Essi, Poppy, Qhala, O'rn, Lestya, BioFemale, Succubus + MrSmith/KirillVolkov/Baigo) | The only group with real per-character jiggle+softbody+**ragdoll** profiles in one consistent format; they were literally intake physics test cases (spring fit, ragdoll mass, joint limits, long-chain springs). GLBs all in repo | Per-chain mapping is a follow-up on some profiles (Essi note). MrSmith/Baigo texture counts Unknown (external source textures). Males are keep-only under the repo collection rule — pull them as physics test rigs, not as new cast |
| 5 | **Kiriko** (served GLB in repo + preset, bone-tuned) | Full DAZ jiggle bone set in-rig; real idle/walk clips already retargeted; 5-zone preset | The distinct full-textured build (39 MB) is **missing** — `Kiriko_full.glb` in repo is a byte-duplicate of the small build. Source blend local-only (169 MB). Jiggle chains in rig explicitly unmeasured in her profile |
| 6 | **Vielra + Mae Okyra + Da'ree** (batch-3, morphs preserved in served builds) | Biggest *served* morph counts after Hara: 1,965 / 969 / 108; presets exist for all three; Da'ree has a real source animation clip | All: jiggle not wired in served builds; presets lack bone blocks (defaults). Mae has only 3 zones (no breast/thigh). Da'ree's other 3 source actions didn't export |
| 7 | **Hara** (4,403 morphs served) | Morph-count leader in a served, in-repo build | **No breast/butt bones in rig** — jiggle needs region masks built; 0 anims; mask mesh dominates the file |
| 8 | **Daldri** (baked jiggle file + wiring report) | Only character besides the presets with *baked per-chain spring numbers* on disk — direct port into JiggleEngine terms | No animation in served build; source phone file (31.7 MB) reduced to 3.86 MB served — full build is not in git |
| 9 | **Western Heart fighter set** (Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Chatur) | They already carry real Tekken-base movesets — the closest thing to XXXSL-ready fighters; Scarlett/Madelyn/Pond have the best measured breast/butt chains; Ryusan/Tobi jiggle chains live | Scarlett + Madelyn served-file counts **contradict the registry notes** (see §6) — needs a re-measure before porting. Ryusan + Menajerii have **0 textures** in the game file (fix lane on WH side). Pond profile refresh pending. Tobi refresh pending |
| 10 | **Astra + Juniper Actias + Matara Kan + Lizzy + Grussy + Kasumi + Melanie** (batch-3 served builds) | In-repo, lossless-rebuilt (Kasumi/Melanie), big rigs, morphs preserved | Jiggle: none wired, no presets. Astra untextured (0 images). Several are meshopt — per-joint weight counts unmeasured [S] |
| 11 | **Bases: GoldenThumbs / Studio Female / Build-A-Bod + UAL & KayKit clip libraries** | Clean bases for building new characters on the shared skeleton; 46 + 76 + 24 ready clips for retargeting | GoldenThumbs records conflict (706-bone rigged vs "0 bones unrigged" by file version — verify which file before use). Bases have no textures/materials by design |
| 12 | **Lae'zel** | Real embedded animation (frames 1–501) — rarest thing in the cast; live default physics profile applied | Textures broken in the local phone copy (101/119 missing) — original blend is local-only (675 MB); do NOT port the clay copy as her look |
| 13 | **Qhala** is already in rank 4 — her *complete* build (`Qhala_complete.glb`, 143 morphs, 3 anims) is the one to pull, not the older `Qhala.glb` | — | Live World v6 flow for Qhala sits in open PRs #42/#43/#45 on the Playground side (HANDOFF) — not on main |
| Hold | **Conduit, Chun-li Summer** | WORKING versions only — source shape keys/morphs NOT baked; the repo itself says the finished 100% versions are still owed. Pulling now would port an incomplete character | Needs the finished builds first |
| Hold | **Wolf (both), Yeah-gal, Spooki, Jessy** | Static or near-static: Wolf GLBs are unskinned Sketchfab exports (rig lives in Prisma, not in the file); Jessy/Spooki have 0-frame actions; Yeah-gal has a 12-frame action | Need real rigged/clip builds before they can carry physics |
| Hold | **Reptilian/Alien Woman, Desert Gobbo** | Texture loss on export (Reptilian: 5 of 7 source textures didn't survive) / non-humanoid edge case | Texture pipeline fix first (Reptilian) |

---

## 6. Discrepancies and unknowns (honest list)

1. **Megami textures — 86 vs 124 vs 65:** all three are real, for three different files (master GLB 86 images / source blend 124 images / served GLB 65 embedded). Boss's "86" matches the master GLB exactly.
2. **Megami objects — 66 vs 90:** census says 66, two independent counts agree; the 2026-10-22 intake said 90. Unresolved in SOURCE.md itself.
3. **Megami served bones — 52 vs 54:** models.json says 52-bone rig; SquishyFX measured 54 joints in the served file's one skin. File size also differs slightly between records (18,653,568 vs 18,562,548 B).
4. **Scarlett — 251 vs 1,111 bones; Madelyn — 170 vs 522 bones, 153 vs 0 morphs:** the registry notes describe the *intended* restored deform builds; the SquishyFX lane measured the *actual served files* and flagged that they still carry the full control rigs (Scarlett §8, Madelyn §8 of their inventory). **The served files do not match the registry notes.** Re-measure before any port.
5. **Adri morphs:** HANDOFF top-five says 557 shape keys + 52 blendshapes in source; served GLB has 0 morph targets [S]. Both records stand — source vs served.
6. **Dated records conflict on availability:** character-rig-status.json (2026-11-03) lists Qhala, Daldri, Conduit, Melanie, Kasumi, Chun-li as not-on-disk / not playable. models.json records served builds for all of them dated 2026-11-09/10. The later record wins, but the old file was never updated — anyone reading rig-status alone gets a stale picture.
7. **HANDOFF.md is stale on repo state:** it says main tip `6da2bf7` (#301) and 26 open PRs; the tree read for this inventory is at `e56e3175` and the workshop pass counted 28 open PRs. (Already queue item Q1 in WORK_QUEUE.md.)
8. **Jessy / Spooki file sizes** differ between the examples listing and models.json notes (Jessy 14,802,848 vs 15,701,368 B; Spooki 3,385,620 vs 2,706,916 B).
9. **Only ONE character SOURCE.md exists** in the whole repo (Megami's). Search confirms just 2 SOURCE.md files total (the other is `tools/motion-matching/SOURCE.md`, a code source). Every other character's "source" is a registry note, a bio, or a local-only path — there is no per-character source census for anyone else.
10. **Unknowns (no repo record found):** served morph counts for Kiriko, Pond, Ryusan, Tobi, Menajerii, Chatur, Scarlett-served (beyond the conflict), Melanie, Kasumi (count), Jessy, Spooki, Yeah-gal, Wolves; texture counts for Essi, Poppy, O'rn, Lestya, KirillVolkov, Baigo; Mae Okyra's bone count; Ann's model (none found); Honeybebou's counts (parked, not read this pass); per-joint weight counts for every meshopt file (SquishyFX lane marks them PENDING — needs a meshopt decoder / Blender read).
11. **Local-only sources are a survival risk for the tandem base:** Adri's blend, Kiriko's blend (169 MB), Lae'zel's blend (675 MB), Jessy's blend, the Wolf zips, and the phone GLBs in `~/workspace/all-models-work/` are NOT in the repo (binary GLBs can't go through the repo's snapshot push [D]). If that disk dies, several characters' sources die with it. The repo record says the route (Git LFS / release asset / direct upload) is still the owner's call.

---

## 7. Sources read for this inventory

Root tree + `docs/`, `docs/build-a-bitch/`, `docs/build-a-bitch/models/megami/`, `docs/bios/` (29 bios), `examples/` (all 52 subdirs), `content/`, `content/profiles/` (42 files), `content/movesets/`, `lab/`, `lab/core/`, `tests/`, `docs/build-a-bitch/body-physics/`, `docs/build-a-bitch/squishyfx/` + `presets/`, `docs/build-a-bitch/biology-runtime/`, `docs/build-a-bitch/tools/`.
Files read in full or in part: `docs/build-a-bitch/models/megami/SOURCE.md`, `docs/bios/megami.md`, `HANDOFF.md`, `content/models.json` (all ~62 entries), `content/on-disk-models.json`, `content/character-rig-status.json`, `content/profiles/megami.json`, `content/profiles/qhala.json`, `content/profiles/adri.json`, `content/profiles/essi.json`, `content/profiles/scarlett.json`, `docs/daldri-jiggle-2026-11-03.json`, `docs/all-models-manifest.md`, `docs/COLLECTION.md`, `docs/build-a-bitch/body-physics/README.md`, `docs/build-a-bitch/squishyfx/MODELS-INVENTORY.md`. Code search: `filename:SOURCE.md` (2 hits, confirmed complete).
Not read in full: `CENSUS.json` (54,958 B — summarized via SOURCE.md, which is its own summary of it), `docs/MASTER-OWED.md`, the other ~28 bios individually (names + profile mapping verified from listings), `LANDING-MANIFEST.md`.
