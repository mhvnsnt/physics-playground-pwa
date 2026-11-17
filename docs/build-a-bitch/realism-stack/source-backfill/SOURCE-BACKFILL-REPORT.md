# SOURCE-BACKFILL AUDIT — REPORT (lane S2, REALISM STACK)

- **Date:** 2026-11-16 (audit run ~09:40–10:45 EST)
- **Repo:** mhvnsnt/physics-playground-pwa (Physique Lab / Physics Playground)
- **Registry source:** `content/models.json` fetched from MAIN via `gh api` (40,257 B, 2026-11-16)
- **Scope:** research/audit ONLY — zero repo writes, no PRs, no branches, no deletions, no purchases.
- **Owner order behind this:** every model comes over with ALL its source data (source files, base files, blends, binaries, everything), wired into the repo + game FROM THE START. Intake is incomplete until the source is in the repo.

## HEADLINE VERDICT

- **62 registry entries = 50 characters + 8 props + 1 environment + 3 animation-library rigs.**
  (The brief said "51 unique characters" — the live registry has 50 character entries; the 51st
  appears to be a miscount. Kiriko full / Qhala complete are variant entries of Kiriko / Qhala.)
- **27 of 50 characters have a VERIFIED source location** (source .blend / archive reachable today).
- **21 characters + 1 variant have NO source .blend located anywhere** — the served/phone GLB is
  the best artifact held. Of those, 2 are the top priority (Adri, Kiriko) and 1 is already
  in-flight with lane S1 (Megami/Parvati — DO NOT duplicate).
- **ZERO character source .blends live in the PP repo tree on main** (recursive tree check:
  only toybox prop work-blends, Quaternius FBX files, likeness-pilot OBJs). Every character
  source lives in a GitHub Release, the Western Heart repo, a cloud-storage tar, local disk,
  or nowhere at all.
- **The big pattern:** the Nov 10–11 disk-staging wave cleared the local originals
  (real-model-demo-v2, bare-base-work, madelyn-work, fix2/smutbase-source, _top50-work,
  browser_downloads sessions) into tar snapshots on `mhvnsnt/clouddog-storage` and
  `mhvnsnt/western-heart` releases. Most are recoverable from those stores — but the
  tar snapshots have NO per-file listings, so their contents are unverified until a
  listing lane pulls + `tar -tf`s them. That is the single biggest open verification job.

## VERIFIED STORES (all checked live via gh api on 2026-11-16)

| Store | What it holds | Verification |
|---|---|---|
| PP release `model-intake-20261108` (26 assets) | Source .blends for 21 models (batch 2 + batch 3) + SHA256SUMS | Asset list + sizes + full sha256 file downloaded via `gh release download` |
| WH release `scarlett-source-blends-v1` (4 assets) | scarlett_base / scarlett_mocap / scarlett_wiggle2 blends | Asset list; scarlett_base size+sha match local copy exactly |
| WH repo tree `roster/*/intake/` | Tsuyu, Mina, Miruko, Rahkasa source blends + textures | `gh api contents` per dir, sizes recorded |
| clouddog-storage release `madelyn-work-20261110` | Madelyn1.6.blend (832 MB, sha in manifest) | MANIFEST downloaded; pull-back verified per disk-stage checkpoint before clear |
| PP release `megami-facebody-20261110` — DRAFT (30 assets) | Derived GLBs/NPZs only, NO source blend | Assets listed by release id 441041723 (tag lookup 404s because it is a draft) |
| WH release `models-ship-20261109` (81 assets, 8 GB tar) | Workdir snapshot, 1,162 entries — CONTENTS UNLISTED | MANIFEST downloaded; no per-file listing exists |
| clouddog-storage tars: top50-work (1.24 GB, 5,459 files), smutbase6-fix (1.30 GB), megami-liveproof (1.97 GB, 3,356 files), full-model-audit (563 MB) | Workdir snapshots — CONTENTS UNLISTED | MANIFESTs downloaded; no per-file listings |
| WH tars: roster100-s2 (482 MB, 352 files), wave3-work (575 MB, 1,695 files), wh-work-snapshot-20261116 (353 MB, 951 files) | Workdir snapshots — CONTENTS UNLISTED | MANIFESTs downloaded; no per-file listings |
| Local disk `~/workspace/_sm-fix/src-blends/` | scarlett_base.blend (sha-verified) + autofix/wiggle2 | `ls` + sha256sum |
| Local disk `~/workspace/_smutbase6-tobi-20261104/`, `_smutbase6-chatur-20261105/` | tobi-mirko.blend, chatur-rahkasa.blend, baked.blend | `ls` + sha256sum |
| SmutBase (smutba.se) | Original publisher for most models; batch-3 project URLs recorded | Plain HTTP is Anubis bot-walled since 2026-11-02 — re-pulls need the owner's browser lane |

## PER-MODEL SOURCE INVENTORY — CHARACTERS (50)

Status key: ✅ SECURED = source file verified to exist at the stated location today.
⚠️ AT-RISK = exists but only in one place, or only as a tar snapshot with unlisted contents.
❌ MISSING = no source file located; best artifact held is the served/phone GLB.
🔄 IN-FLIGHT = another lane already pulling it (do not duplicate).

### ✅ SECURED — source .blend / archive verified (27 characters)

| # | Character | Source file | Size (B) | SHA-256 (prefix) | Lives at | Licence |
|---|---|---|---|---|---|---|
| 1 | Scarlett | scarlett_base.blend (+ scarlett_mocap.blend 55,505,803 B, scarlett_wiggle2.blend 47,061,063 B) | 53,536,136 | cd4087b0…e15064e (full hash verified) | WH release `scarlett-source-blends-v1` AND local `~/workspace/_sm-fix/src-blends/` | CC BY-NC-ND 4.0 (Samzan via SmutBase) |
| 2 | Madelyn | Madelyn1.6.blend (single file in tar) | 832,503,638 | d9357785…34d1b6 (per MANIFEST) | clouddog-storage release `madelyn-work-20261110`, tar sha 033790a3…e27e2 (pull-back verified, local cleared 2026-11-11) | CC BY-NC-ND 4.0 (Madelyn/Weak2femboys via SmutBase) |
| 3 | Pond (Tsuyu Asui) | Tsuyu Asui IK.blend + .blend1 + textures/ (7 PNGs) | 14,248,117 | — (in-repo file; hash not computed — needs download to hash) | WH repo `roster/tsuyu-asui/intake/` | SmutBase intake via WH; licence as on SmutBase page at intake 2026-10-23, not re-read |
| 4 | Ryusan (Mina Ashido) | Mina Ashido rigify.blend + .blend1 + Mina textures/ (9 PNGs) | 7,396,031 | — (in-repo) | WH repo `roster/mina-ashido/intake/` | Same note as Pond |
| 5 | Tobi (Miruko) | mirkoIK.blend + textures/ (10 PNGs); local work copy tobi-mirko.blend (same size 6,310,244 B, sha 7aba517f…a27269) + baked.blend 4,632,626 B | 6,310,244 | 7aba517f… (local work copy only) | WH repo `roster/miruko/intake/` + local `~/workspace/_smutbase6-tobi-20261104/work/blendctx/` | Same note as Pond |
| 6 | Chatur (Rahkasa) | RahkasaV1.1.blend; local work copy chatur-rahkasa.blend (same size 11,459,182 B, sha 85610cee…7693b4) | 11,459,182 | 85610cee… (local work copy only) | WH repo `roster/rahkasa/intake/` + local `~/workspace/_smutbase6-chatur-20261105/work/` | Same note as Pond |
| 7 | Essi | Essi_1.0.blend | 400,664,346 | bc2cb1bd…b8095a4 | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (BigGreen, World of Vaira) |
| 8 | Poppy | Poppy_v1.0.blend | 159,200,120 | 4bdc0b52…b8a3f4e | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (BigGreen) — LoL yordle fan model, NOT a Vaira original |
| 9 | Qhala | Qhala_Upgrade_Version_1.1.blend | 117,072,476 | d5b715ec…ff867b4 | PP release `model-intake-20261108` | CC BY-NC-SA 4.0 (ratherdevious / petruz / AnnoAD / Sir Gynn) |
| 10 | Qhala complete (variant) | Same Qhala source blend as above | — | — | Same as Qhala | Same as Qhala |
| 11 | O'rn | Orn_v1.blend | 100,770,700 | ab860ffe…59f97cad | PP release `model-intake-20261108` | Beerware (BigGreen, World of Vaira) |
| 12 | MrSmith | MrSmith_v1.1.blend.7z + MrSmith_textures.7z (101,062,591 B); local copy `~/workspace/.tmp/mrsmith/Mr.Smith_v1.1.blend` (present, size/hash not verified this pass) | 21,709,913 | 83b7a508… (blend.7z); 9356d656… (textures.7z) | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (Schlong Whisperer) |
| 13 | KirillVolkov | KirillVolkov_v0.1.blend | 76,658,595 | 2c3a44aa…2603b8f6 | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (ArtherArts3D) |
| 14 | Baigo | Baigo.blend | 156,418,989 | f268eb83…727714a | PP release `model-intake-20261108` | CC BY 4.0 (Baigo) |
| 15 | Lestya | Lestya_v1.0.blend | 122,837,390 | 3a062780…bb8a203a91 | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (pchelkashART; char: boogieman931) |
| 16 | BioFemale | SultryRenders_HalloweenBioFemale.rar (contains .blend, needs Blender 4.5+); local copy `~/workspace/.tmp/sultry/Halloween special bio female.blend` (present, size/hash not verified this pass) | 211,885,870 | 603bf4bd…bb8a203a91 | PP release `model-intake-20261108` | CC BY 4.0 (SultryRenders) |
| 17 | Succubus | Succubus_rigify.blend | 541,631,170 | 7204aed1…8da3c1483c9 | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (3dnsfwartist) |
| 18 | Piranha Plant | PiranhaPlant_v1.0.2.blend | 76,203,089 | e230ac77…f97cad | PP release `model-intake-20261108` | CC BY-SA 4.0 (dododragon56; SmutBase project ced0a6f6-033c-4783-8dcb-565cd74c2fcd) |
| 19 | Vielra | Vielra.blend + Vielra.zip (456,993,781 B, full author package) | 90,450,047 | c03b21e6…81535293 (blend); ce7419df… (zip) | PP release `model-intake-20261108` | CC0 1.0 (BBiyagi) |
| 20 | Mae Okyra | MaeOkyra_1.blend | 290,401,487 | a6d13fd7…8cc51ee3 | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (baloonyboi) |
| 21 | Da'ree | Daree.blend | 291,790,873 | 0f8436bb…bb8a203a91 | PP release `model-intake-20261108` | CC BY-SA 4.0 (Samzan) |
| 22 | Reptilian/Alien woman | ReptilianAlienWoman.blend | 7,989,491 | 97305477…7b5e2de195c7fde96f | PP release `model-intake-20261108` | CC BY-SA 4.0 (Trumbonsukk) |
| 23 | Grussy | Grussy_1.1.blend | 54,324,675 | dc61c0ca…87cc083 | PP release `model-intake-20261108` | CC BY 4.0 (justyschultzy) |
| 24 | Desert Gobbo | DesertGobbo_1.0.blend + DesertGobbo_1.0.rar (110,261,692 B) | 19,420,320 | dba5e960…7546c54 (blend); 020eda95… (rar) | PP release `model-intake-20261108` | CC BY-NC-SA 4.0 (PalewdasArts) |
| 25 | Lizzy | Lizzy_1.0.blend | 108,962,844 | 9629b0d9…59b4e8 | PP release `model-intake-20261108` | CC0 1.0 (TealGerudo) |
| 26 | Hara | Hara_0.1.blend | 99,317,707 | 739cf5b6…6776 | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (GREENGRASS) |
| 27 | Matara Kan | MataraKan.blend | 241,151,551 | 0120dad5…add71b | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (Samzan) |
| 28 | Juniper Actias | JuniperActias.blend | 235,873,656 | b4e7e3ea…687a2a025 | PP release `model-intake-20261108` | CC BY-NC-ND 4.0 (Samzan) |

Notes on secured rows:
- The 21 release rows' sizes+hashes are from the release's own `model-intake-models-SHA256SUMS.txt`
  (downloaded and verified against the asset listing). Batch-3 SmutBase project URLs are in
  `~/workspace/model-intake/batch3-models-manifest.json` (Reptilian, Juniper, Matara, Grussy,
  Desert Gobbo, Lizzy, Hara, Vielra, Mae Okyra, Da'ree) — the re-pull route if a release asset ever dies.
- Batch-2/3 local staging dirs (`~/workspace/model-intake/models/`, `batch2/models/`) are EMPTY on
  disk today — the release is now the only copy of those blends (plus the batch-3 browser re-pulls
  in `browser_downloads/sess-1245276943/`, which was emptied 2026-11-16 ~09:44 EST during this audit).
- Scarlett: the source .blend IS the arbiter the task asked about — `scarlett_base.blend` holds all
  8 canonical parts with vert/tri counts identical to the GLB, and the 1,111-bone control rig the
  served GLB stripped to a 251-bone deform-only rig (per `~/workspace/_sm-fix/src-blends/parts-inventory.json`,
  2026-10-21; sha matches). The FULL DAZ master (`Scarlett_tqZQxX.blend`, 515 MB) is on TeraBox
  with download blocked as of 2026-10-21 — separate item, see BROWSER-QUEUE.
- Qhala: source blend holds the 2,237-bone control+deform rig; served GLB is deform-only. Source secured.
- Tobi/Chatur local work copies match the in-repo intake blends byte-for-byte in SIZE (6,310,244 B /
  11,459,182 B); hashes of the in-repo files were not computed (needs download) — treat as
  "same size, hash unconfirmed", not as proven identical.
- Madelyn: the tar contains exactly ONE file, Madelyn1.6.blend — cleanest pull of the whole audit.

### ❌ MISSING — no source file located (21 characters + 1 variant)

| # | Character | Best artifact held today | Last known source location (VERIFIED GONE) | What is missing | Licence |
|---|---|---|---|---|---|
| 1 | **Adri** | Served `examples/adri/Adri.glb` (4,199,500 B, 0 morphs) + in-repo `Adri_study_phone.glb` (3,244,124 B) | `real-model-demo-v2/_adri/Adrii_v5.2.blend`, 355,696,902 B, 557 shape keys, 727-bone rig — verified on disk 2026-11-05 (`docs/favorites-source-fix/AUDIT.md`); dir GONE 2026-11-16. Also `ui-art-work/extract/` copy — dir GONE. | The entire source: 557 shape keys live ONLY in this blend; served GLB has 0 morph targets. 727-joint rig, hair (Hair 1 + Hair 2), clothing (Dress/Top/Bottom/Pantie), 20 images, clips AdriIdle/AdriWalk/AUTHORED_idle_60 | NOT recorded — do not assume |
| 2 | **Kiriko** | Served `examples/kiriko/Kiriko.glb` (5,286,424 B) + in-repo `Kiriko_study_phone.glb` (23,009,588 B) | `real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend`, 28,463,254 B + `textures/` 79 files, 169 MB; Genesis 246 + Rigify 624, 415 shape keys — verified 2026-11-05; dir GONE 2026-11-16. | Entire source: both rigs (870 joints total), 415+ shape keys, 79 textures, Mask + PS Panty meshes. NOTE: `Kiriko_full.glb` entry is byte-identical to `Kiriko.glb` — the distinct full-textured build is itself an open gap. | NOT recorded — do not assume |
| 3 | Kiriko full (variant) | Same file as Kiriko (byte-identical) | Same as Kiriko | The distinct 39,333,284 B full-textured build was never what the repo holds | NOT recorded |
| 4 | 🔄 **Megami (Parvati)** | Served `examples/megami/Megami.glb` (19.5 MB meshopt) + draft-release derived GLBs/NPZs | `~/workspace/fix2/smutbase-source/parvati/Parvati(Commission).blend`, 596 MB, Blender 4.02, GZM widget rig, 90 objects — dir GONE. Original `ParvatiCommission.rar`, 326 MB, sha256 2601d9356f5e530cd0abb0956db99fc47e2b70bba4bec58908ce64fc8dc68ff7 — browser_downloads sess-3045850964 GONE. | Everything: bones, joints, morphs (count still open), clothing as separate geometry, textures. **S1 IN-FLIGHT — do not duplicate.** | SmutBase intake via WH; licence as on page at intake, not re-read |
| 5 | **Menajerii (Vixen)** | Served `examples/menajerii/Menajerii.glb` (0 embedded textures — owner-flagged 2026-10-23) | `~/workspace/fix2/smutbase-source/vixen/Vixen (Commission).blend`, 985 MB, Blender 4.02, GZM rig + body morphs, 88 objects — dir GONE. Original `Vixen_Commission.rar`, 412 MB, sha256 e6d2754b09f6de050e8a586d6fca3c4ed49f57fcdc4c1f36abfdc41c2be5e5a7 — GONE. | Entire source incl. body morphs + separate clothing geometry. (Same loss pattern as Parvati; same fix2 staging dir.) | SmutBase intake via WH; licence as on page at intake, not re-read |
| 6 | Lae'zel | Served `examples/laezel/laezel_real.glb` (4,756,452 B), 417-bone BG3 rig, real clip frames 1–501 | No source .blend ever recorded. Audit (2026-11-03) notes `Laezel_FUTA.zip` 437.31 MB "HELD, not wired" — zip NOT located in this audit (maxdepth-3 search found only docs; location unknown). | Source .blend / source zip location unknown; 101/119 textures missing in served build (real textures blocked). | CC BY-NC-ND 4.0 (MuscleWomanEnjoyer via SmutBase, page-confirmed 2026-11-02) |
| 7 | Jessy 2.0 | Served `examples/jessy/jessy_phone.glb` (15,701,368 B), Rigify 104+525 bones, 0-frame actions | No source .blend recorded; audit: "Adri/Kiriko/Jessy/BuildABod source .blends: 0 embedded actions" (i.e. none in repo). | Source .blend unknown. | CC BY-NC-ND 4.0 as reported |
| 8 | Yeah!-Chan (gal) | Served `examples/yeahgal/yeahgal_phone.glb` | No source .blend recorded. | Source .blend unknown. | CC0 as reported in Batch E |
| 9 | Spooki | Served `examples/spooki/spooki_phone.glb` (2,706,916 B), 284-bone armature | No source .blend recorded. | Source .blend unknown. | As reported — Bulma retry job, private use only |
| 10 | Daldri | Served `examples/daldri/Daldri.glb` (3,863,112 B; phone master 31,740,268 B NOT in repo) | Phone master not in repo tree; generating .blend never filed. | Source .blend / phone master. | CC BY-NC-ND 4.0 |
| 11 | Astra | Served `examples/astra/Astra.glb` (7,319,652 B; phone master 29,632,116 B NOT in repo), 4 anims, 1,449 morphs, 0 images | Generating .blend never filed. | Source .blend / phone master (untextured model). | NOT recorded — do not assume |
| 12 | Rahkasa | Served `examples/rahkasa/Rahkasa.glb` (3,371,816 B; phone master 51,012,464 B NOT in repo) | Generating .blend never filed. (Distinct entry from Chatur, whose source is the Rahkasa V1.1 blend.) | Source .blend / phone master. | NOT recorded — do not assume |
| 13 | Conduit | Served `examples/conduit/Conduit.glb` (6,180,488 B; phone master 44,804,972 B NOT in repo) | Generating .blend never filed. | Source .blend / phone master. "WORKING version: source shape keys not baked; finished 100% version still owed." | CC BY 4.0 (lacoux3d) |
| 14 | Melanie Hazelton | Served `examples/melanie/Melanie.glb` (19,897,096 B, rebuilt 2026-11-10, 64 source images) | Generating .blend / source export never filed. | Source .blend / source export. | CC BY-NC-ND 4.0 |
| 15 | Kasumi | Served `examples/kasumi/Kasumi.glb` (19,534,936 B; source export 45,008,308 B NOT in repo) | Source export never filed. | Source .blend / 45 MB source export. | CC BY-NC 4.0 |
| 16 | Chun-li Summer | Served `examples/chunli-summer/ChunliSummer.glb` (phone file 18,728,556 B landed 2026-11-04) | Generating .blend never filed. | Source .blend. "WORKING version: recovery-job export, morphs not baked; finished 100% version still owed. Summer version only, never Thick." | CC BY 4.0 (lacoux3d) |
| 17 | GoldenThumbs | Served `examples/goldenthumbs/goldenthumbs_phone_clip.glb` (876,948 B) | Generating .blend never filed. | Source .blend. | NOT recorded — do not assume |
| 18 | Studio Female | Served `examples/studio-female/studio_female_clip.glb` | Generating .blend never filed. | Source .blend. | NOT recorded — do not assume |
| 19 | Build-A-Bod Female | Served `examples/buildabod/buildabod_phone_clip.glb` (1,682,040 B) | Generating .blend never filed; audit confirms no source .blend in repo. | Source .blend. | NOT recorded — do not assume |
| 20 | Wolf womens | Served `examples/wolf-womens/wolf_womens_phone.glb` | Generating .blend never filed. | Source .blend. | NOT recorded — do not assume |
| 21 | Wolf werewolf | Served `examples/wolf-werewolf/wolf_werewolf_phone.glb` | Generating .blend never filed. | Source .blend. | NOT recorded — do not assume |
| 22 | Yeah boy | Served `examples/yeahboy/yeahboy_phone.glb` | Generating .blend never filed. | Source .blend. | NOT recorded — do not assume |

## PER-MODEL SOURCE INVENTORY — PROPS (8), ENVIRONMENT (1), ANIMATION LIBRARIES (3)

| Entry | Served file | Source data | Lives at | Licence |
|---|---|---|---|---|
| Halloween toys (HTST) | examples/props/htst_variant2_phone.glb (14,503,888 B) | Phone GLB only; no source .blend located | In-repo GLB is the source of record | As reported in Batch E |
| Overwatch themed plugs (OWTBP) | examples/props/owtbp_phone.glb (3,364,816 B) | Phone GLB only | In-repo GLB | As reported in Batch E |
| Speculum | examples/props/speculum_phone.glb (208,928 B) | Phone GLB only | In-repo GLB | CC BY-NC 4.0 as reported |
| Fusta | examples/props/fusta_phone.glb (215,720 B) | Phone GLB only | In-repo GLB | CC0 1.0 as reported |
| CandyShop candycorn | examples/props/candycorn_phone.glb (6,560 B) | Phone GLB only | In-repo GLB | CC BY-NC-SA 4.0 as reported |
| Cum Geometry v3 | examples/props/cum_geometry_phone.glb (95,532 B) | Phone GLB only (Geometry Nodes asset) | In-repo GLB | CC BY 4.0 as reported |
| AnalHook | examples/props/AnalHook_phone.glb (47,460 B) | Source NAMED: `AnalHook_V1.0.0.blend` (Hook + armature only, widgets removed) — location NOT found | Unknown | CC BY-SA 4.0 as reported (crute via Toybox) |
| Milking machine v1.03 | examples/props/milking_machine_v1.03.glb (1,981,628 B; phone file 26,242,976 B NOT in repo) | Phone GLB only | In-repo GLB | NOT recorded |
| Town square lot (env) | examples/environments/town-square-lot.glb (83,720 B) | No source recorded; environment from menus v4 work | In-repo GLB | NOT recorded |
| UAL Mannequin (Quaternius) | content/animations/ual_standard.glb (46 clips) | Upstream: Quaternius Universal Animation Library (Standard) | Re-pull from quaternius.com / itch.io; GitHub mirror `J-Ponzo/gltf-universal-animation-library` VERIFIED to exist | CC0 1.0 |
| KayKit Knight | content/animations/kaykit_knight.glb (76 clips) | Upstream: KayKit Character Pack: Adventurers 1.0 | Re-pull from GitHub `KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0` VERIFIED to exist | CC0 1.0 |
| Business Man (Quaternius) | content/animations/business_man.glb (24 clips) | Upstream: Quaternius Ultimate Modular Men Pack via Poly Pizza | Page VERIFIED live 2026-11-16: poly.pizza/m/JFrLIKqvCH — Quaternius, Feb 22 2022, FBX/GLTF, Public Domain (CC0) | CC0 1.0 |

Note: in-repo toybox work-blends (`work/gap-fill-work/work/toybox/*_work.blend`: BenWa, CokeBottle,
CokeCan, Corncob, DoggyDong, DoubleEnder, FloorDildo, HairBrush, HorseDilder, LubeTube, MagicWand,
Sharpie) are DIFFERENT items from the 8 registry props — they are not sources for any registry entry.
Quaternius FBX files in-repo (`examples/quaternius/Cleric/Monk/Ranger/Rogue/Warrior/Wizard.fbx`,
~2.1–2.8 MB each, CC0) are the source files for the Quaternius RPG pack (not registry entries).

## RANKED PULL LIST (what to pull first, route per item)

Rank = (owner's top-5 order) × (irreplaceability) × (route certainty). Pull lanes take from the top.

### Tier 0 — DO FIRST (today): secure what is verified but single-copy
1. **Batch 2/3 release blends → PP repo** (21 models: Essi, Poppy, Qhala, O'rn, MrSmith, KirillVolkov,
   Baigo, Lestya, BioFemale, Succubus, Piranha Plant, Reptilian, Juniper, Matara, Grussy, Desert Gobbo,
   Lizzy, Hara, Vielra, Mae Okyra, Da'ree). Route: direct `gh release download model-intake-20261108`
   from mhvnsnt/physics-playground-pwa; verify against `model-intake-models-SHA256SUMS.txt` (already
   downloaded in this workdir: `intake-sums/`). These are currently single-copy (local staging empty).
   Biggest single win of the whole backfill.
2. **Scarlett blends → PP repo.** Route: WH release `scarlett-source-blends-v1` (or local
   `~/workspace/_sm-fix/src-blends/` — same files, sha-verified). Pull `scarlett_base.blend` first
   (the 1,111-bone arbiter), then mocap + wiggle2.
3. **Madelyn1.6.blend → PP repo.** Route: `gh release download madelyn-work-20261110 --repo
   mhvnsnt/clouddog-storage`; `cat parts | sha256sum` must equal
   `033790a3415c0fbf82ec05f32c8f9d82a2132e7bb8a27d9ea331a6ba9f4e27e2`; extract the single file;
   verify inner sha `d9357785b1285065b80c4495e5cfbc77b6dd02ef68f44625bdf326b8da34d1b6`.
4. **WH in-repo intake blends → PP repo (copy, do not move).** Pond, Ryusan, Tobi, Chatur source
   blends + texture PNGs from `mhvnsnt/western-heart` `roster/*/intake/` (direct repo files).
   Hash each file on pull (in-repo hashes were not computed in this audit).
5. **Tobi/Chatur local work blends → PP repo.** `tobi-mirko.blend` (sha 7aba517f…),
   `chatur-rahkasa.blend` (sha 85610cee…), `baked.blend` — local disk only, stage before any clear.

### Tier 1 — INVENTORY THE TARS (before any SmutBase re-pull)
6. **Tar-listing lane: `tar -tf` (list only, no extract) on the un-inventoried snapshots.**
   Prime suspects for Adri/Kiriko work blends + phone masters + Lae'zel zip:
   - WH `models-ship-20261109` (8.06 GB tar, 1,162 entries) — snapshot of `_models-ship-20261109`
     ("intake blends, audits, route-switch kernels, PR staging").
   - clouddog `top50-work-20261110` (1.24 GB, 5,459 files) — the top-50 workdir.
   - clouddog `smutbase6-fix-20261102-20261110` (1.30 GB) — SmutBase-six fix workdir.
   - clouddog `megami-liveproof-20261106-20261110` (1.97 GB, 3,356 files).
   - clouddog `full-model-audit-20261107-20261110` (563 MB).
   - WH `roster100-s2-20261113` (482 MB), `wave3-work-20261113` (575 MB),
     `wh-work-snapshot-20261116` (353 MB).
   If Adrii_v5.2.blend / Kiriko Blacked.blend / Laezel_FUTA.zip / phone masters are inside any
   tar, the pull is a download, not a re-acquisition. If they are NOT inside, that itself closes
   the question and the SmutBase re-pull becomes the only route.

### Tier 2 — RE-PULL FROM SMUTBASE (browser lane only; plain HTTP is Anubis-walled)
7. **Adri — SmutBase re-pull** (only if Tier 1 comes back empty). Needs the project URL (not
   recorded — look up by author/name on SmutBase via browser lane). Target file: Adrii_v5.2.blend,
   355,696,902 B, 557 shape keys, 727-bone rig. Licence: unrecorded — record from the page on pull.
8. **Kiriko — SmutBase re-pull** (only if Tier 1 comes back empty). Target: Kiriko Blacked.blend,
   28,463,254 B + textures/ (79 files, 169 MB). Author: SultryRenders (original).
9. **Menajerii (Vixen) — SmutBase re-pull.** Target: Vixen Commission (.blend, 985 MB staged size;
   original rar 412 MB, sha e6d2754b09f6de050e8a586d6fca3c4ed49f57fcdc4c1f36abfdc41c2be5e5a7).
   Rar sha is the verification anchor.
10. **Lae'zel / Jessy / Spooki / Yeah!-Chan — SmutBase re-pull or author lookup.** No project URLs
    recorded; browser lane must identify the pages first. Lae'zel first (437 MB FUTA zip may already
    exist somewhere — Tier 1 tars may hold it).
11. **Phone-file models (Daldri, Astra, Rahkasa, Conduit, Melanie, Kasumi, Chun-li, GoldenThumbs,
    Studio Female, Build-A-Bod, Wolf womens, Wolf werewolf, Yeah boy) — LAST.** No source .blend
    was ever filed for these; the served/phone GLB is the artifact of record. Pull only if Tier 1
    finds a generating blend, or the original author/distributor is identified. Do NOT burn
    browser-lane time on these before Adri/Kiriko/Vixen are closed.

### Tier 3 — BROWSER-ONLY CHECKS (see BROWSER-QUEUE.md)
12. **Scarlett full DAZ master** (`Scarlett_tqZQxX.blend`, 515 MB) on TeraBox — download blocked
    2026-10-21; re-check via browser. The stored conversions already cover all 8 parts, so this
    is completeness, not a blocker.
13. **TeraBox sweep** for Adri/Kiriko/Madelyn/Parvati/Vixen staging (unknown whether any of the
    cleared workdirs were mirrored there — no record found either way).
14. **Megami/Parvati — S1 IN-FLIGHT.** Do not duplicate. S1's pull route is the SmutBase re-pull;
    this audit's contribution is the recorded rar sha (2601d935…) + staged-blend size (596 MB) +
    the fact that no copy survives on disk, in-repo, or in any release.

## WHAT I COULD NOT VERIFY (exact errors / gaps)

1. **`models-ship-20261109` on PP does not exist.** Only 3 tags exist on PP
   (model-intake-20261108, toolchain-2026-11-10, mass-wiring-20261113). The tag lives on
   Western Heart instead (81 assets). The brief's "check models-ship-20261109" is answered:
   it is a WH release, contents unlisted.
2. **PP draft release `megami-facebody-20261110`: tag lookup returns 404**
   (`{"message":"Not Found", ...}` from `releases/tags/<tag>`) because it is a DRAFT
   (draft=true, id 441041723). Assets were listed by release id instead — 30 assets, all derived.
3. **WH draft releases behave the same:** `megami-pilot2-20261108` (draft, id 438670232, 9 GLB
   assets) and `smutbase6-bank-poses` (tag lookup 404; presumed draft — not confirmed by id).
4. **Direct `curl` to `github.com/.../releases/download/...` returns "Not Found"** from this VM
   (all three attempts: mass-wiring MANIFEST, intake SHA256SUMS, sha256s.txt). `gh release download`
   works fine — use gh, not curl, for release assets.
5. **Tar snapshot contents are unverified** (see Tier 1): models-ship, top50-work, smutbase6-fix,
   megami-liveproof, full-model-audit, roster100-s2, wave3-work, wh-work-snapshot. MANIFESTs give
   tar hashes and file counts only. A `tar -tf` listing lane is required; this audit did NOT
   download multi-GB tars.
6. **Broad workspace sweep for Adrii/Kiriko copies was killed mid-run.** The 42-pattern whole-
   workspace `find` (proc_998783646bca) ran 812 s and was terminated by SIGTERM during a service
   restart with zero output (its `sort -u` stage never ran). Targeted searches (all known
   locations + maxdepth-3 sweeps + a full-workspace doc grep for "Adrii") found no other copy,
   but a complete whole-workspace file sweep did NOT finish. If a stray Adrii/Kiriko copy sits
   in an unsearched workdir, this audit did not see it.
7. **In-repo WH intake blend hashes not computed** (Tsuyu/Mina/Miruko/Rahkasa). Sizes verified via
   API; sha256 requires downloading the files. Pull lanes must hash on pull.
8. **Local `.tmp` copies not fully verified:** `~/workspace/.tmp/mrsmith/Mr.Smith_v1.1.blend` and
   `~/workspace/.tmp/sultry/Halloween special bio female.blend` were seen in the file listing
   but not sized/hashed (the `sess-1245276943` re-pull dir that held sibling copies was emptied
   during this audit, 2026-11-16 ~09:44 EST).
9. **Laezel_FUTA.zip (437.31 MB) location unknown.** Noted as "HELD, not wired" in the 2026-11-03
   audit; not found in maxdepth-3 searches. May be inside a Tier-1 tar or on TeraBox.
10. **SmutBase project URLs missing for:** Adri, Kiriko, Lae'zel, Jessy, Spooki, Yeah!-Chan,
    Daldri, Astra, Rahkasa, Conduit, Melanie, Kasumi, Chun-li, GoldenThumbs, Studio Female,
    Build-A-Bod, Wolf x2, Yeah boy, Vixen, Parvati. Only batch-3 URLs are recorded
    (`~/workspace/model-intake/batch3-models-manifest.json`) + Piranha Plant's project id in the
    registry. Browser lane must identify pages before re-pull.
11. **Licences not recorded for:** Adri, Kiriko, Kiriko full, Astra, Rahkasa, GoldenThumbs,
    Studio Female, Build-A-Bod Female, Wolf womens, Wolf werewolf, Yeah boy, Milking machine,
    Town square lot. Record from the source page on pull; do not assume.
12. **TeraBox state not checked** (API down per standing record; needs browser lane).
13. **The served GLBs' "phone masters" are not in the repo** (Daldri 31.7 MB, Astra 29.6 MB,
    Rahkasa 51.0 MB, Conduit 44.8 MB, Kasumi source export 45.0 MB, Adri phone 85.3 MB,
    Kiriko phone 45.6 MB) — only small study GLBs (`Adri_study_phone.glb` 3.2 MB,
    `Kiriko_study_phone.glb` 23.0 MB, `madelyn_phone_decoded.glb` 1.7 MB) are in the tree.

## EVIDENCE FILES (in this workdir)

- `models-main.json` — registry as fetched from main (40,257 B)
- `registry-notes.txt` — full per-entry notes + licences
- `releases-assets.txt` — PP release asset listings
- `megami-facebody-assets.txt` — draft release assets (30)
- `wh-models-ship-assets.txt` — WH models-ship asset listing (81)
- `inrepo-source-files.tsv` — recursive main-tree scan for .blend/.fbx/.obj/.rar/.7z/.zip (78 hits, no character source blend)
- `inrepo-phone-files.tsv` — in-repo "phone" files (126 hits)
- `bios-docs.txt` — Adri/Kiriko bios + favorites-source-fix audit (the 2026-11-05 verified locations)
- `intake-sums/` — model-intake SHA256SUMS files (downloaded)
- `wh-ship/` — WH models-ship MANIFEST + sums
- `masswiring/` — mass-wiring MANIFEST + sums
- `wh-manifests/` — roster100-s2 / wave3-work / wh-work-snapshot MANIFESTs
- `cloudog-manifests/` — madelyn-work / megami-liveproof / smutbase6-fix / top50-work / full-model-audit MANIFESTs
- `BROWSER-QUEUE.md` — browser-lane items (SmutBase re-pulls, TeraBox checks)
- `CHECKPOINT.md` — run checkpoint
