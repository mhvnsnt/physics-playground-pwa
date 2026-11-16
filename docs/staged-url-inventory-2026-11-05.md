# Staged URL / on-disk inventory (t38u) — 2026-11-05 America/Chicago

Binding ask: find staged URLs first, land what is on disk, fetch missing only licence-safe one-at-a-time. No invent, no parallel SmutBase, no age-gate bypass, no commercial rips.

## Catalog sources searched (found)
- `docs/all-urls-todo.json` / `.md` — **primary queue**, 200 tracked entries
- `docs/all-downloads-retry-queue.json` / `.md`
- `docs/batch-inventory.json` / `.md` (cited by all-urls-todo sources_checked)
- `docs/missing-favorites-download-queue.md`
- `docs/nsfw-games-catalog-2026-11-03.json` / `.md` + teardowns
- `docs/mocap-library/MASTER-INDEX.json` — 209 study/mocap video rows
- `docs/video-motion-study-15-58.json`, `docs/video-mocap/batch-361-375.json`
- `data/video-study/index.json` (+ v1..v6 folders, INDEX.sqlite)
- `content/models.json`, `content/props.json`, `content/scenes.json`
- `docs/physique-lab-collection-manifest.md`, `docs/COLLECTION.md`, `docs/COLLECTION-EXPANSION-2026-11-02.md`
- `examples/toys/`, `examples/props/`, `content/props/`, `content/scenes/pieces/`, `content/environments/`
- Sibling `/workspace` catalogs (gre-rig, agent-ops forge3d, mcg inventories) — noted, not imported
- `private/` — empty / absent
- No `*sent-url*` filename in-repo; recovered URLs live inside all-urls-todo entries

## all-urls-todo summary
- total_tracked_entries: 200
- by_status: `{'failed': 13, 'not_started': 159, 'landed_repo_metadata': 10, 'partial': 2, 'downloaded_not_menu': 1, 'wired_device_only': 11, 'downloaded_not_wired': 4}`
- downloaded_on_disk_any_form: 28
- not_yet_downloaded: 172
- url_recovered (verbatim): 49 — **never invent the other 151**
- recovered http entries verified now: 49
- URL NOT RECOVERED rows: 151

### Note on glb_rule (outdated for THIS branch)
`counts.glb_repo_landed: 0` and the glb_rule text are **stale relative to `feat/source-first-roster-and-dcc`**. This branch already has playable character GLBs under `examples/` (Qhala, Adri, Kiriko, Pond, roster, …). Distinguish batch-URL queue rows from files already playable here.

### Character / model dirs with GLBs on this branch (41)
- examples/adri/: Adri.glb
- examples/astra/: Astra.glb
- examples/baigo/: Baigo.glb
- examples/biofemale/: BioFemale.glb
- examples/buildabod/: buildabod_phone_clip.glb
- examples/chatur/: Chatur.glb
- examples/chunli-summer/: ChunliSummer.glb
- examples/conduit/: Conduit.glb
- examples/daldri/: Daldri.glb
- examples/environments/: town-square-lot.glb
- examples/essi/: Essi.glb
- examples/goldenthumbs/: goldenthumbs_phone_clip.glb
- examples/jessy/: jessy_phone.glb
- examples/kasumi/: Kasumi.glb
- examples/kiriko/: Kiriko.glb, Kiriko_full.glb
- examples/kirillvolkov/: KirillVolkov.glb
- examples/laezel/: laezel_real.glb
- examples/lestya/: Lestya.glb
- examples/madelyn/: Madelyn.glb
- examples/megami/: Megami.glb
- examples/melanie/: Melanie.glb
- examples/menajerii/: Menajerii.glb
- examples/mrsmith/: MrSmith.glb
- examples/orn/: Orn.glb
- examples/piranha-plant/: PiranhaPlant.glb
- examples/pond/: Pond.glb
- examples/poppy/: Poppy.glb
- examples/props/: candycorn_phone.glb, speculum_phone.glb, cum_geometry_phone.glb, owtbp_phone.glb, htst_variant2_phone.glb, milking_machine_v1.03.glb, fusta_phone.glb, AnalHook_phone.glb
- examples/qhala/: Qhala_complete.glb, Qhala.glb, Qhala_ual_alive.glb
- examples/rahkasa/: Rahkasa.glb
- examples/ryusan/: Ryusan.glb
- examples/scarlett/: Scarlett.glb
- examples/spooki/: spooki_phone.glb
- examples/studio-female/: studio_female_clip.glb
- examples/succubus/: Succubus.glb
- examples/tobi/: Tobi.glb
- examples/toys/: BaseballBat_phone.glb, FloorDildo_phone.glb, HairBrush_phone.glb, HorseDilder_phone.glb, LubeTube_phone.glb, CokeBottle_phone.glb, BenWa_phone.glb, DoubleEnder_phone.glb, MagicWand_phone.glb, Corncob_phone.glb, CokeCan_phone.glb, Sharpie_phone.glb, DoggyDong_phone.glb
- examples/wolf-werewolf/: wolf_werewolf_phone.glb
- examples/wolf-womens/: wolf_womens_phone.glb
- examples/yeahboy/: yeahboy_phone.glb
- … +1 more

## On-disk toys / props / env (wired this pass)
- examples/toys/*.glb: **13** — BaseballBat, BenWa, CokeBottle, CokeCan, Corncob, DoggyDong, DoubleEnder, FloorDildo, HairBrush, HorseDilder, LubeTube, MagicWand, Sharpie
- examples/props/*.glb: **8** — AnalHook_phone.glb, candycorn_phone.glb, cum_geometry_phone.glb, fusta_phone.glb, htst_variant2_phone.glb, milking_machine_v1.03.glb, owtbp_phone.glb, speculum_phone.glb
- content/props/*.glb: **16** (Poly Haven CC0 furniture)
- content/scenes/pieces/*.glb: **3** — large_castle_door.glb, modular_chainlink_fence.glb, outdoor_table_chair_set_01.glb
- content/environments/*.hdr: **7** — abandoned_games_room_01_1k, alps_field_1k, art_studio_1k, autumn_park_1k, ballroom_1k, blue_photo_studio_1k, brown_photostudio_02_1k

### Wiring landed (t38 + t36/t37)
- `lab/lab-body-loop.js` TOY_CATALOG expanded: +CandyCorn, CumGeometry, Fusta, HTST, MilkingMachine, OWTBP, Speculum (was 14, now 21)
- `lab/lab-menus-v6-world.js` LOT_DRESSING places furniture/pieces/toys into house/cafe/park/stage/ring/town-square; TOWN_HDRI=`autumn_park_1k.hdr`
- Items & Toys window (`kind: items`) — USE consent-gated via interactWithItem
- CAMERA_MODES.viewInspect + `lab/core/viewer-camera.js` (orbit / Y crane / X truck / dolly / Full·Bust·Face·Lower, 48px glass)
- `lab/gameplay-world.js` FURNITURE_PLANS + TOY_SPAWNS mirrors
- SW cache **v62**; perf-boot lab-menus loads viewer-camera.js before menus-v6

## Study / mocap video URLs
- MASTER-INDEX videos: **209** (TRACKED=122, FAILED=87, mp4-on-record=119)
- data/video-study/index.json videos: **6** (local study slots v1–v6)
- Study URLs are for mocap study only — **not** redistributed into the shipping game as ripped clips.

## Next single permitted download (NOT started this pass)
Per `docs/all-urls-todo.json` next_step_order STEP 1 head:
- Ultimate Cum Library v2 `blender_assets.cats.txt` (404 B) @ https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/
- **Blocked here without Jay age-dialog / site download path** — no scrape, no age-gate bypass, no parallel SmutBase.
- Blender alive-render batch still occupying the single DCC slot (Chunli in progress) — do not start a competing download job.

## Adri hair
- `examples/adri/Adri.glb` on disk: **no hair meshes** (MASTER-OWED model-adri-fix).
- Cited source `Adrii_v5.2.blend` / `~/workspace/real-model-demo-v2/_adri/` **not present on this box** after search. No AI fake hair.

_Generated 2026-11-05 11:07  box-local (America/Chicago)._

## Alive-render notes (same pass)

- `examples/qhala/Qhala_ual_alive.glb`: Blender 5.2 glTF import crashed on weight channels where `shape_keys is None`. Stripped weight channels from `QHala_AUTHORED_LIFE_v01` + dropped dedicated shapekey anims (Qhala_complete.glb untouched). Import OK; Idle assigns to `cobra_girl_metarig` with COPY_TRANSFORMS bridge → `qhala_rig` (475 constraints).
- Prior `qhala_ual-alive.mp4` was frozen (mse 0) — re-render queued in `/tmp/batch_alive_rest.sh` (Dance) after Chunli.
- Prior `pond-alive.mp4` used `PondStep` (near-static mse~4); Pond_ual has real `Idle_Loop__retarget_ual` — redo queued.
- Camera bbox now prefers ARMATURE-skinned body meshes; dolly distance increased (avoid scale-macro bust).
- No SmutBase download started (age-gate + DCC slot busy).
