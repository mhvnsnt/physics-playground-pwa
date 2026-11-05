# Model status

Every model the app references, as of `main` @ `e10e33b` (2026-11-04).
See [`../ASSET-PIPELINE.md`](../ASSET-PIPELINE.md) for how a model gets from
its source `.blend` to a served file.

## Where this list comes from

- **Registry:** `content/models.json` (52 entries). `content/models-data.js`
  is its generated twin (`window.MODELS_DATA`, "generated from
  content/models.json — do not hand-edit"); both must change together.
- **Code-added entries:** `lab/lab.js` (and the older root `lab.js`) push two
  CC0 Quaternius FBX characters, Warrior and Rogue, onto the list at runtime.
- **Not listed here:** models a user imports on their own phone through
  `local-models.js`. Those live only in that device's IndexedDB
  (`wh-local-models`), are device-only by design, and are never in the repo.

## Served vs device-only: the rule the code uses

A model is **served** when its entry has a repo path (`base` + `file`, or
`url`) and none of `deviceOnly`, `local: true`, or `imported`. The one rule
lives in `PhysiqueLabChain.fileFor` / `servedFileFor`
(`lab/lab.js`, `lab/lab-world-save.js`, `lab/lab-menus-v6-world.js`). A
device-only entry gets `null` back, so Play and the world switch have no file
to load on a fresh install, and `model-viewer.js` shows "load … from this
device" instead of fetching.

## Counts

| | Count |
|---|---|
| Registry entries (`content/models.json`) | 52 |
| — served (repo path, no device-only flag) | 52 |
| — device-only by registry flag | 0 |
| Code-added served FBX (Warrior, Rogue) | 2 |
| **Total models referenced** | **54 (54 served, 0 device-only by flag)** |
| Served in the registry but still wired as device-only in the menu favorites | 7 (Adri, Kiriko, Daldri, Conduit, Melanie Hazelton, Kasumi, Chun-li Summer) |
| Served files over Cloudflare Pages' 25 MiB per-file limit | 11 |

The registry and the menu disagree. Commits `988725c`, `6c6fbb7`,
`1949379`, `a364fef` and `213b771` (2026-11-04) landed these favorites' files
under `examples/` and added served registry entries. The `FAVORITES` arrays in
`lab/lab-mainmenu-v2.js` and `lab/lab-boot.js` still say `servedName: null`
("Load from this device"), and `content/favorites.json` still says
`served: false`. So in the menu these seven still act device-only.

Over-limit files: the deploy goes to Cloudflare Pages, which accepts at most
25 MiB (26,214,400 B) per file
(https://developers.cloudflare.com/pages/platform/limits/). The 11 files
flagged below are in git, but the current deploy cannot publish them.

## Table

"Source .blend known?" uses only what the repo records
(`content/models.json` notes, `content/on-disk-models.json`
`original_file`, `content/profiles/*.json`, `content/animation-library.json`,
`tools/blender5/*`). "Not recorded" means this repo doesn't name one. It does
not mean no source exists.

| Name | Path | Served / device-only | Source .blend known? | Status / notes |
|---|---|---|---|---|
| Scarlett | `examples/scarlett/Scarlett.glb` | Served | Yes — `scarlett_base.blend` (named in registry notes) | 19,910,992 B |
| Madelyn | `examples/madelyn/Madelyn.glb` | Served | Yes — "recovered original blend" (file name not recorded in repo) | 3,827,096 B |
| Pond | `examples/pond/Pond.glb` | Served (registry) | — | On hold — source character is a minor; no further asset work |
| Ryusan | `examples/ryusan/Ryusan.glb` | Served (registry) | — | On hold — source character is a minor; no further asset work |
| Tobi | `examples/tobi/Tobi.glb` | Served | Western Heart intake records (not named in this repo) | 4,119,856 B; refresh pending (per registry notes) |
| Menajerii | `examples/menajerii/Menajerii.glb` | Served | Western Heart intake records (not named in this repo) | 13,896,480 B; 0 embedded textures (defect flag); refresh pending (per registry notes) |
| Megami | `examples/megami/Megami.glb` | Served | Western Heart intake records (not named in this repo) | 19,511,148 B; refresh pending (per registry notes) |
| Chatur | `examples/chatur/Chatur.glb` | Served | Western Heart intake records (not named in this repo) | 2,361,776 B |
| Lae'zel | `examples/laezel/laezel_real.glb` | Served | Yes — inside `Laezel.zip` (content/on-disk-models.json) | 4,756,452 B; clay/procedural (textures missing) |
| Jessy 2.0 | `examples/jessy/jessy_phone.glb` | Served | Yes — `Jessy_v2.blend` | 15,701,368 B; no motion yet |
| Yeah!-Chan (gal) | `examples/yeahgal/yeahgal_phone.glb` | Served | Yes — `yeahgal_v2.blend` | 4,818,840 B |
| Spooki | `examples/spooki/spooki_phone.glb` | Served | Yes — inside `Spooki_-_Public_Release.zip` | 2,706,916 B; no motion yet |
| Halloween toys (HTST) | `examples/props/htst_variant2_phone.glb` | Served | Yes — `HTST.blend` | 14,503,888 B; no motion yet |
| Overwatch themed plugs (OWTBP) | `examples/props/owtbp_phone.glb` | Served | Yes — `OWTBP_ywjBsWZ.blend` | 3,364,816 B; no motion yet |
| Speculum | `examples/props/speculum_phone.glb` | Served | Yes — `Speculum.blend` | 208,928 B; no motion yet |
| Fusta | `examples/props/fusta_phone.glb` | Served | Yes — `Fusta.blend` | 215,720 B; no motion yet |
| CandyShop candycorn | `examples/props/candycorn_phone.glb` | Served | Yes — `candyshop_candycorn_1_0_0.blend` | 6,560 B; no motion yet |
| Cum Geometry v3 | `examples/props/cum_geometry_phone.glb` | Served | Yes — `Cum_Geometry_v3_by_Ren_Ceifer.blend` | 95,532 B; no motion yet |
| UAL Mannequin (Quaternius) | `content/animations/ual_standard.glb` | Served | n/a — CC0 GLB library asset | 6,671,104 B |
| KayKit Knight | `content/animations/kaykit_knight.glb` | Served | n/a — CC0 GLB library asset | 3,659,532 B |
| Business Man (Quaternius) | `content/animations/business_man.glb` | Served | n/a — CC0 GLB library asset | 1,529,248 B |
| Essi | `examples/essi/Essi.glb` | Served | Source examined ("in source" counts), file name not recorded | 12,701,728 B |
| Poppy | `examples/poppy/Poppy.glb` | Served | Source examined ("in source" counts), file name not recorded | 11,290,196 B |
| Qhala | `examples/qhala/Qhala.glb` | Served | Yes — `Qhala_Upgrade_Version_1.1.blend` | 3,531,852 B |
| O'rn | `examples/orn/Orn.glb` | Served | Source examined ("in source" counts), file name not recorded | 20,017,256 B |
| MrSmith | `examples/mrsmith/MrSmith.glb` | Served | Source examined, file name not recorded | 10,661,612 B |
| KirillVolkov | `examples/kirillvolkov/KirillVolkov.glb` | Served | Source examined, file name not recorded | 7,741,220 B |
| Baigo | `examples/baigo/Baigo.glb` | Served | Source examined, file name not recorded | 6,794,744 B |
| Lestya | `examples/lestya/Lestya.glb` | Served | Source examined (actions "in source"), file name not recorded | 3,785,300 B |
| BioFemale | `examples/biofemale/BioFemale.glb` | Served | Source examined, file name not recorded | 10,248,792 B |
| Succubus | `examples/succubus/Succubus.glb` | Served | Source examined, file name not recorded | 12,078,648 B |
| Piranha Plant | `examples/piranha-plant/PiranhaPlant.glb` | Served | Source examined (SmutBase project ced0a6f6…), file name not recorded | 20,382,992 B |
| GoldenThumbs | `examples/goldenthumbs/goldenthumbs_phone_clip.glb` | Served | Yes — `golden-thumbs-feminine-humanoid-base-mesh.blend` | 876,948 B; no textures in this file; licence not recorded |
| Studio Female | `examples/studio-female/studio_female_clip.glb` | Served | Yes — inside `human-base-meshes-bundle-v1.4.1.zip` | 3,531,488 B; no textures in this file; licence not recorded |
| Build-A-Bod Female | `examples/buildabod/buildabod_phone_clip.glb` | Served | Yes — inside `BuildABod_Female_1_3.7z` | 1,682,040 B; licence not recorded |
| Wolf womens | `examples/wolf-womens/wolf_womens_phone.glb` | Served | Yes — inside `the-wolf-rig-blender-womens-version-porn.zip` | 3,342,616 B; licence not recorded |
| Wolf werewolf | `examples/wolf-werewolf/wolf_werewolf_phone.glb` | Served | Yes — same Wolf zip as above | 6,650,388 B; licence not recorded |
| Yeah boy | `examples/yeahboy/yeahboy_phone.glb` | Served | Yes — `yeahboy.blend` | 5,439,332 B; licence not recorded |
| Town square lot | `examples/environments/town-square-lot.glb` | Served | Unknown — not recorded | 83,720 B; licence not recorded |
| AnalHook | `examples/props/AnalHook_phone.glb` | Served | Yes — `AnalHook_V1.0.0.blend` | 47,460 B |
| Adri | `examples/adri/Adri.glb` | Served | Yes — inside `Adrii_v5.2.rar` | **85,331,312 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; Menu favorites (`lab/lab-mainmenu-v2.js`, `lab/lab-boot.js`) still wire this as device-only (`servedName: null`) even though the file is now in `examples/`; licence not recorded |
| Kiriko | `examples/kiriko/Kiriko.glb` | Served | Yes — SultryRenders original (archive `SultryRendersKiriko_Blacked.rar`); profile cites "full original .blend" | **27,063,092 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; **Current default pick in Main Menu v2** (`lab/lab-mainmenu-v2.js`: `state.selected = FAVORITES[1]`, `'Kiriko (original)'`, `servedName: null`). The menu still treats her as device-only and the menu name does not match the registry name `Kiriko`, so on a fresh install (no IndexedDB copy) **Play cannot load her — breaks Play**; licence not recorded |
| Kiriko full | `examples/kiriko/Kiriko_full.glb` | Served | Yes — same source as Kiriko | **39,333,284 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; licence not recorded |
| Qhala complete | `examples/qhala/Qhala_complete.glb` | Served | Yes — `Qhala_Upgrade_Version_1.1.blend` | **30,880,812 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy |
| Daldri | `examples/daldri/Daldri.glb` | Served | Partial — only `daldri_work.blend` (a working copy) is named | **31,740,268 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; Menu favorites (`lab/lab-mainmenu-v2.js`, `lab/lab-boot.js`) still wire this as device-only (`servedName: null`) even though the file is now in `examples/` |
| Astra | `examples/astra/Astra.glb` | Served | Yes — `foxxo7d_astra_gndIjvl.blend` | **29,632,116 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; licence not recorded |
| Rahkasa | `examples/rahkasa/Rahkasa.glb` | Served | Yes — `Rahkasa.blend` | **51,012,464 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; licence not recorded |
| Milking machine v1.03 | `examples/props/milking_machine_v1.03.glb` | Served | Yes — `milking_machine_-_v1.03_auMRVjL.blend` | **26,242,976 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; licence not recorded |
| Conduit | `examples/conduit/Conduit.glb` | Served | Not recorded in repo | **44,804,972 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; Menu favorites (`lab/lab-mainmenu-v2.js`, `lab/lab-boot.js`) still wire this as device-only (`servedName: null`) even though the file is now in `examples/`; working export; finished version still owed |
| Melanie Hazelton | `examples/melanie/Melanie.glb` | Served | A Melanie .blend is referenced; file name not recorded | **80,391,596 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; Menu favorites (`lab/lab-mainmenu-v2.js`, `lab/lab-boot.js`) still wire this as device-only (`servedName: null`) even though the file is now in `examples/`; working export; finished version still owed |
| Kasumi | `examples/kasumi/Kasumi.glb` | Served | Yes — `DOA_-_Kasumi.blend` | **45,008,308 B — over Cloudflare Pages' 25 MiB per-file limit**, so it cannot be uploaded by the deploy; Menu favorites (`lab/lab-mainmenu-v2.js`, `lab/lab-boot.js`) still wire this as device-only (`servedName: null`) even though the file is now in `examples/`; working export; finished version still owed |
| Chun-li Summer | `examples/chunli-summer/ChunliSummer.glb` | Served | Not recorded in repo | 18,728,556 B; Menu favorites (`lab/lab-mainmenu-v2.js`, `lab/lab-boot.js`) still wire this as device-only (`servedName: null`) even though the file is now in `examples/`; working export; finished version still owed |
| Warrior (Quaternius, FBX) | `examples/quaternius/Warrior.fbx` | Served (added in `lab/lab.js`, not in `content/models.json`) | n/a — CC0 FBX | CC0 test character with clips |
| Rogue (Quaternius, FBX) | `examples/quaternius/Rogue.fbx` | Served (added in `lab/lab.js`, not in `content/models.json`) | n/a — CC0 FBX | CC0 test character with clips |

## Keeping this file honest

- Change it in the same commit that changes `content/models.json`, a
  menu `FAVORITES` array, or a model file under `examples/`.
- Never mark a model served unless its file is committed at the registry path.
  Never mark it playable unless Play loads it on a fresh install.
