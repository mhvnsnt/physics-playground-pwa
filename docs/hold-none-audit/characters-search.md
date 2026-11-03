# Marie, Chica, Yukigatr — character/model search: NOT FOUND as model files

Plain simple language. This file reports exactly what was checked. Nothing was invented.

## Correction applied

- The character name is **Marie**.
- `teardown-fire-pro` is a Fire Pro Wrestling teardown repo. It is **unrelated** and is
  **NOT** the Marie model. It was not used as a Marie source, and it is SKIPPED-FILES
  in the audit table (commercial-game teardown).
- Marie, Chica, and Yukigatr are treated here as **model/character names only**, not repo names.
  There is no repo named Marie, Chica, or Yukigatr in the 154 list.

## Short answer

**No model file named Marie, Chica, or Yukigatr was found in the 8 focus repos.**

That means: no rig measurement, no phone GLB, no profile, and no menu entry can be honestly
delivered for any of the three from these repos. The template in `pending-models-template.md`
is left blank on purpose — filling it in would be inventing a model.

If Jay has these models somewhere else (a local drive, a phone, a TeraBox/Drive link, a
Blender file that was never pushed), that file itself must be supplied. The repos below
do not contain it.

## The 8 focus repos — what was checked in each

### 1) mhvnsnt/Physics-sandbox-playground-

- Root read: 38 entries. No Marie/Chica/Yukigatr entry.
- Subfolders read: `src/` (16 entries), `src/character/` (pose, rig, runtime),
  `src/interaction/` (InteractionRuntime.ts, apertures, tools),
  `src/physics/` (AbstractRigidBody.tsx, PhysicsBackendRunner.tsx, PhysicsRigGenerator.tsx,
  backend, collision, deformable, jiggle, runtime, simulation-mesh, validation),
  `assets/` (.aistudio, benchmark_cross_runtime.simproj), `unreal-plugin/` (PhysicsSandboxBridge).
- Code search: `Marie repo:mhvnsnt/Physics-sandbox-playground-` = 0,
  `Chica repo:mhvnsnt/Physics-sandbox-playground-` = 0,
  `Yukigatr repo:mhvnsnt/Physics-sandbox-playground-` = 0.
- Result: **not found**.

### 2) mhvnsnt/blend-physics-playground

- Root read: 14 entries. No Marie/Chica/Yukigatr entry.
- Subfolders read: `addons/` (SOURCE.md, blenrig, daz-importer, molecular-plus,
  ragdoll-kitten, vrm-addon, wiggle2-rewrite, wiggle_2_ultimate.py),
  `scripts/` (build_demo_scene.py, build_scarlett_stage.py, setup_jiggle_bones.py),
  `tools/` (FREE-SOURCES.md, bone-physics, character-gen, physics-engines),
  `examples/` (pantera-tail, quaternius), `scenes/` (demo_playground.blend,
  scarlett_playground.blend), `practice/` (7 lab notes, 01-pose through 07-softbody).
- Note: `scarlett_playground.blend` and `build_scarlett_stage.py` are about a stage/scene
  named Scarlett. That is **not** a Marie/Chica/Yukigatr model, and it is not proof a
  Scarlett model file exists either — it is a Blender scene file name.
- Code search: `Marie repo:mhvnsnt/blend-physics-playground` = 0.
- Result: **not found**.

### 3) mhvnsnt/physics-playground-pwa (Physique Lab home base, HEAD 3afe31a80a1bee470fbd55c7bd684e556a3690d8)

- Root read: 23 entries. No Marie/Chica/Yukigatr entry.
- Subfolders read: `lab/` (26 files — lab-touch.js, lab-jiggle.js, lab-softbody.js,
  lab-ragdoll.js, lab-funnel.js, lab-morph.js, lab-glbimport.js, lab-exertion.js,
  lab-bulge.js, lab-moveset.js, lab-face.js, lab-capture.js, lab-save.js, and more),
  `local/` (17 entries — all-models, animation, extra3, five-other-v2, five-other,
  free-makeown-starter-kit, friend-ideas, life-sim-wireup, life-sim, lyra-5.8, lyra-mobile,
  lyra-pattern, pullin, taste-profile.json, top3, touchpad, wireup),
  `local/all-models/` (all-models.test.mjs only), `tools/` (blender5, build-collection-data.py,
  intake_check.py), `content/` (drills, environments, models-data.js, models.json, movesets,
  on-disk-models.json, profiles, props-data.js, props.json, props, scenes-data.js, scenes.json,
  scenes), `content/drills/` (7 lab notes), `content/scenes/` (pieces).
- `content/models/` as a folder does **not** exist (get_file_contents returned "path does
  not point to a file or directory"). Model data lives in `content/models.json` /
  `models-data.js`, not in a `content/models/` folder.
- Code search: `Marie repo:mhvnsnt/physics-playground-pwa` = 0,
  `Chica repo:mhvnsnt/physics-playground-pwa` = 0.
- Result: **not found**.

### 4) mhvnsnt/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-

- Root read: 21 entries. No Marie/Chica/Yukigatr entry.
- Subfolders read: `src/` (App.tsx, components, hooks, index.css, main.tsx, services,
  shaders, store, utils, workers), `src/components/` (AICopilot.tsx, AtmosphericController.tsx,
  BiologicalControllers.tsx, ControlsPanel.tsx, DeformableEnvironment.tsx, HardCylinder.tsx,
  LoadingSpinner.tsx, Scene.tsx, SoftFunnel.tsx, TelemetryHUD.tsx, TelemetryUI.tsx),
  `src/hooks/` (useAutonomicSystem.ts, useVolumetricBulge.ts).
- Code search: `Marie repo:mhvnsnt/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-` = 0.
- Result: **not found**. (This repo is a funnel/rod physics scene, not a character library.)

### 5) mhvnsnt/scarlett-work-archive

- Root read: **only 2 files** — `AGENTS.md` (2,200 bytes) and `WORKING-METHOD.md` (316 bytes).
  No subfolders at root. No model files at root.
- History: only 2 commits, both method statements only:
  - `14ff3decbd1c6843b37df5533f23423f26a4a984` — "Add working method statement" (2026-10-27).
  - `cddbe60b067f9e8e65838a5a66cc6a264a59000c` — "Add AGENTS.md with anti-clobber laws" (2026-10-17).
- Code search: `Marie repo:mhvnsnt/scarlett-work-archive` = 0.
- Result: **not found**. A repo named "scarlett-work-archive" with only method notes does
  not prove a Scarlett model exists, and it certainly does not contain Marie/Chica/Yukigatr.

### 6) mhvnsnt/madelyn-work-archive

- Root read: **only 2 files** — `AGENTS.md` and `WORKING-METHOD.md`. No subfolders at root.
  No model files at root.
- History: only 2 commits, both method statements only:
  - `11133628643c3307f1fceae24c14391dc3810737` — "Add working method statement" (2026-10-27).
  - `8d79ce6eca6af088ae1e0e3314068c40b8e2c857` — "Add AGENTS.md with anti-clobber laws (owner 2026-10-17)" (2026-10-17).
- Code search: `Marie repo:mhvnsnt/madelyn-work-archive` = 0.
- Result: **not found**.

### 7) mhvnsnt/drive-storage

- Root read: `models/`, `animations/`, `audio/`, `docs/`, `drive-archive/`, `tools/`.
- `models/` — **50 files**, case-insensitive filename check: **none** named Marie, Chica,
  Yukigatr, Scarlett, or Madelyn. Contents are mostly wrestling GLBs (BANNON, MAIME,
  Cain Elias, Cipher, Onyx corset, etc.) plus props/ring.
  - Skipped files inside `models/` (do not pull): `john_cena_svr_2006_-_ps2.glb`,
    `wwe2k22_announcer_desk.glb`, `wwe_wrestling_ring.glb` — commercial-game-derived names.
- `animations/` — 100+ FBX fight/dance clips (first 100 listed). No Marie/Chica/Yukigatr
  filename. Clips are motion, not character models.
- `audio/` — 8 files: voice-cipher, voice-narrator, voice-sombra, and one mp3. No character model.
- `docs/` — `DRIVE-STORAGE-INDEX.md`, `NO-DATA-LOSS-RULES.md`. No model file.
- `drive-archive/` — `models-tripo3d/` (6 files: 3 PNGs, 2 FBX, modly-main.zip) and
  `music/` (5 WAVs). No Marie/Chica/Yukigatr.
- `tools/` — `watermark-removal` only.
- Code search: `Marie repo:mhvnsnt/drive-storage` = 0, `Chica repo:mhvnsnt/drive-storage` = 0,
  `Yukigatr repo:mhvnsnt/drive-storage` = 0.
- Result: **not found**.

### 8) mhvnsnt/google-drive-repo

- Root read: only `.github`, `AGENTS.md`, `README.md`, `WORKING-METHOD.md`, `docs/`,
  and `CN-Gigaleak/`.
- `docs/` — only `NO-DATA-LOSS-RULES.md`.
- `CN-Gigaleak/` — **excluded material. Files were NOT pulled from it, and it was not
  used as a model source.** No Marie/Chica/Yukigatr claim is made about that folder.
- Code search: `Marie repo:mhvnsnt/google-drive-repo` = 0, `Chica repo:mhvnsnt/google-drive-repo` = 0.
- Result: **not found** in the usable parts of this repo.

## Wider searches (whole account)

- `search_code "user:mhvnsnt Chica"` = **21 hits**, all in `mhvnsnt/Bannon`, all text
  mentions (book text, code comments, "chica" inside words like "mechanical"). No model file.
  Full list is in `raw/sc_Chica.json`.
- `search_code "user:mhvnsnt Marie"` = **17 hits**, mostly `mhvnsnt/Bannon` text
  (MANIFEST.md, docs/game-soul notes, code comments — "marie" inside words) plus one hit in
  `mhvnsnt/TRIPPEDD-Production-studios-` — `docs/BUILD-MAP-FREE-VERSIONS.md` (a substring
  hit in a doc, not a model file). No model file.
- `search_code "user:mhvnsnt Yukigatr"` = **0 hits**.
- `search_repositories` for Marie / Chica / Yukigatr as repo names = **0** each (from the
  task brief; the 154 list also contains none of those names).

## Limits — what was NOT checked

- **Releases**: NOT verified. `list_releases` needs parent/root approval (`call-tool`).
  A model file sitting only in a release would not have been seen here. Do not claim
  releases are empty — claim only that they were not verified.
- **Branches**: NOT verified (`list_branches` needs the same approval).
- **Binary file contents**: GitHub code search does not index GLB/blend binary contents.
  That is why folder listings by filename were checked instead. A model with an unrelated
  filename (for example, a UUID name like `330f70aa-...glb` in drive-storage/models/)
  cannot be identified as Marie/Chica/Yukigatr from its filename alone. Two such UUID GLBs
  exist in drive-storage/models/; their contents were not downloaded or opened here, so
  no claim is made about what character they show. If Jay thinks one of them IS one of
  these three, that file must be opened and checked by name/content, not assumed.
- **google-drive-repo CN-Gigaleak/**: not searched for files (excluded material).

## Bottom line for the parent

- Marie: NOT FOUND as a model file in the 8 focus repos.
- Chica: NOT FOUND as a model file in the 8 focus repos.
- Yukigatr: NOT FOUND anywhere in the account by code search (0 hits) or in the 8 focus repos.
- Do not create menu entries, profiles, or rig measurements for them until a real file is supplied.
