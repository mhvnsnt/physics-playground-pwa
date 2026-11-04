# Wolf rig search — RIGGED Wolf: NOT FOUND

Plain simple language. This file reports exactly what was checked. Nothing was invented.

## Short answer

**No rigged Wolf was found in the repos searched.**

- The two Wolf GLBs Jay already has are static Sketchfab exports, not rigged GLBs:
  - Drive werewolf GLB: 35,225,136 bytes, 24 meshes, 60 nodes, **0 skins, 0 animations**.
  - TeraBox women's GLB: 35,340,484 bytes, 24 meshes, 33 nodes, **0 skins, 0 animations**.
  - 0 skins means no bones/skin weights in the GLB. 0 animations means no motion in the GLB.
  - A Prisma 3D rig Jay mentioned is **not** inside either GLB, because a GLB with 0 skins
    cannot carry that rig. If a Prisma rig exists, it lives somewhere else (a .blend file,
    a Prisma project, or a different export) — it was not found in the repos below.
- That means: to make the Wolf move and jiggle, someone must rig it fresh (in Blender, from
  the static mesh, with a new skeleton and weights) or find a genuinely rigged source file.
  Do not claim the current GLBs are rigged. They are not.

## What "rigged" means here (for the parent)

- Rigged GLB/FBX = the file has bones (skins in GLB terms) and usually animations.
- Rigged Blender file = a `.blend` with an armature, weights, and usually actions.
- A static mesh with only meshes and nodes is a statue. It can be posed only after rigging.

## Places actually searched for a rigged Wolf

Code search (GitHub code search does not index binary GLB/blend files, so these searches
find text mentions only — a rigged binary would NOT show up here, which is why folder
listings were also checked):

- `search_code "wolf user:mhvnsnt"` = **11 hits**, all text mentions, no model file:
  - `mhvnsnt/Bannon` — `docs/game-soul/ghost-of-tsushima.md`, `docs/game-soul/walking-dead-telltale.md`
    (game notes, the word "wolf" in prose).
  - `mhvnsnt/Bannon` — `Off The Top Rope Book 5_ Level 99 Pt. 2.txt`,
    `Off The Top Rope Book 4_ Core Unlocked (1).txt`,
    `Book help idea Off the top rope improvements tips and honest feedback from claude.txt`
    (book text).
  - `mhvnsnt/Bannon` — `scripts/orphan_audit.cjs`, `assets/dialogue/character_lines.json`,
    `unreal/Source/BannonCore/Private/BannonFullRosterManifest.cpp`
    (code/text mentions, not a Wolf model).
  - `mhvnsnt/Bannon` — `box3d-0.1.0/src/core.h`, `box3d-0.1.0/src/CMakeLists.txt`
    (third-party physics sample, "wolf" inside a word or comment).
  - `mhvnsnt/TRIPPEDD-Production-studios-` — `tools/mouthswap-bridge/mouthswap_bridge.py`
    (tool script mention, not a Wolf model).
- `search_code "Wolf repo:mhvnsnt/Bannon"` = 10 hits (same Bannon text mentions above).
- `search_code "wolf repo:mhvnsnt/drive-storage"` = **0**.
- `search_code "wolf repo:mhvnsnt/blend-physics-playground"` = **0**.
- `search_code "wolf repo:mhvnsnt/physics-playground-pwa"` = **0**.
- `search_code "wolf repo:mhvnsnt/Physics-sandbox-playground-"` = **0**.
- `search_code "werewolf user:mhvnsnt"` = **0**.

Folder listings (these DO show binary files by name):

- `mhvnsnt/drive-storage` — `models/` — **50 files**, case-insensitive filename check:
  **no Wolf, no Werewolf**. Files are mostly wrestling GLBs (BANNON, MAIME, Cain Elias,
  Cipher, Onyx corset, etc.) plus props/ring. Full list is in the audit raw data.
- `mhvnsnt/drive-storage` — `animations/` — 100+ FBX fight/dance clips (first 100 listed),
  no Wolf filename in the listing. Animations are clips, not a Wolf model.
- `mhvnsnt/drive-storage` — `drive-archive/models-tripo3d/` — only 6 files:
  3 PNGs, 2 FBX (`Action Idle To Standing Idle.fbx`, `Zombie Dying.fbx`), `modly-main.zip`.
  No Wolf.
- `mhvnsnt/blend-physics-playground` — `addons/`, `scripts/`, `tools/`, `examples/`
  (`pantera-tail`, `quaternius`), `scenes/` (`demo_playground.blend`, `scarlett_playground.blend`),
  `practice/` (7 lab notes). No Wolf file. `pantera-tail` is a tail example name, not a Wolf rig.
- `mhvnsnt/Bannon` — `models/` — only 1 entry: `Models tripo3d` (a folder name, not a Wolf file).
  Bannon root (231 entries) has no Wolf filename.
- `mhvnsnt/scarlett-work-archive`, `mhvnsnt/madelyn-work-archive` — roots have only
  AGENTS.md + WORKING-METHOD.md. No Wolf file can hide there at root.
- `mhvnsnt/google-drive-repo` — root + `docs/` checked. `CN-Gigaleak/` was NOT searched
  for files (excluded material). No Wolf claim is made about that folder.

## Releases

Not verified (same limit as everywhere in this audit: `list_releases` needs parent/root
approval). A rigged Wolf in a release would not have been seen here. Do not claim releases
are empty.

## What to do next (parent)

1. Do NOT wire the two static GLBs as "rigged Wolf". Wire them only as static preview meshes
   if at all, with a clear "static, needs rigging" label.
2. The honest path to an animated, jiggling Wolf is: rig the static mesh fresh in Blender
   (new armature, weights, jiggle bones from `blend-physics-playground/scripts/setup_jiggle_bones.py`
   as a pattern), then export a phone GLB and measure it.
3. If Jay has a Prisma 3D project or a .blend with the Wolf rig, that file itself must be
   supplied — it was not found in any repo searched here.
